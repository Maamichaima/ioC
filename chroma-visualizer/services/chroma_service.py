"""Read-only access layer for ChromaDB.

Only these Chroma calls are ever made: heartbeat, list_collections,
get_collection, Collection.count / get / query.  Nothing here creates,
updates, upserts, deletes or resets anything, and no embedding is ever
written back.
"""
from __future__ import annotations

import logging
import os
import shutil
import tempfile
from typing import Any

import chromadb
import numpy as np
from chromadb.config import Settings

log = logging.getLogger("chroma_service")

_SETTINGS = Settings(anonymized_telemetry=False, allow_reset=False)


def _flag(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes")


class ChromaService:
    def __init__(self) -> None:
        self.host = os.getenv("CHROMA_HOST", "").strip()
        self.port = int(os.getenv("CHROMA_PORT", "8000"))
        self.ssl = _flag("CHROMA_SSL", False)
        self.path = os.getenv("CHROMA_PATH", "/data/chroma_src")
        # True: work on a private copy, the original is never opened by Chroma.
        self.snapshot = _flag("CHROMA_SNAPSHOT", True)
        self._client: Any = None
        self._tmp: str | None = None
        self._embedder = None
        self.connect()

    # ------------------------------------------------------------ connection
    @property
    def mode(self) -> str:
        return "http" if self.host else "persistent"

    def describe(self) -> str:
        if self.mode == "http":
            return f"HTTP server {self.host}:{self.port}"
        suffix = " (read-only snapshot)" if self.snapshot else " (direct)"
        return f"PersistentClient {self.path}{suffix}"

    def connect(self) -> None:
        self._release()
        if self.mode == "http":
            self._client = chromadb.HttpClient(
                host=self.host, port=self.port, ssl=self.ssl, settings=_SETTINGS
            )
        else:
            if not os.path.isdir(self.path):
                raise FileNotFoundError(
                    f"CHROMA_PATH '{self.path}' does not exist. Mount your Chroma "
                    "volume there, or set CHROMA_HOST to use a Chroma server."
                )
            path = self.path
            if self.snapshot:
                self._tmp = tempfile.mkdtemp(prefix="chroma_snapshot_")
                path = os.path.join(self._tmp, "db")
                shutil.copytree(self.path, path)
            self._client = chromadb.PersistentClient(path=path, settings=_SETTINGS)
        self._client.heartbeat()

    def _release(self) -> None:
        self._client = None
        try:
            from chromadb.api.shared_system_client import SharedSystemClient
            SharedSystemClient.clear_system_cache()
        except Exception:  # pragma: no cover
            pass
        if self._tmp:
            shutil.rmtree(self._tmp, ignore_errors=True)
            self._tmp = None

    def refresh(self) -> None:
        """Reload the data (a new snapshot, or a new HTTP connection)."""
        self.connect()

    # ------------------------------------------------------------ overview
    def collections(self) -> list[dict]:
        out = []
        for c in self._client.list_collections():
            name = getattr(c, "name", c)
            out.append({"name": name, "count": self._col(name).count()})
        return sorted(out, key=lambda r: r["name"])

    def _col(self, name: str):
        return self._client.get_collection(name)

    def count(self, name: str, where: dict | None = None) -> int:
        if where:
            return len(self._col(name).get(where=where, include=[])["ids"])
        return self._col(name).count()

    def space(self, name: str) -> str:
        col = self._col(name)
        try:
            space = (col.configuration or {}).get("hnsw", {}).get("space")
            if space:
                return space
        except Exception:
            pass
        return (col.metadata or {}).get("hnsw:space", "l2")

    def dimension(self, name: str) -> int | None:
        r = self._col(name).get(limit=1, include=["embeddings"])
        emb = r.get("embeddings")
        if emb is None or len(emb) == 0:
            return None
        return int(len(emb[0]))

    # ------------------------------------------------------------ explorer
    def fetch(self, name: str, limit: int, offset: int = 0,
              where: dict | None = None, embeddings: bool = False,
              ids: list[str] | None = None) -> dict:
        include = ["documents", "metadatas"] + (["embeddings"] if embeddings else [])
        return self._col(name).get(ids=ids, where=where or None,
                                   limit=None if ids else limit,
                                   offset=None if ids else offset,
                                   include=include)

    def metadata_catalog(self, name: str, cap: int = 5000) -> dict[str, list]:
        """metadata key -> distinct primitive values (from at most `cap` records)."""
        metas = self._col(name).get(limit=cap, include=["metadatas"])["metadatas"] or []
        catalog: dict[str, set] = {}
        for m in metas:
            for k, v in (m or {}).items():
                if isinstance(v, (str, int, float, bool)):
                    catalog.setdefault(k, set()).add(v)
        return {k: sorted(v, key=str) for k, v in sorted(catalog.items())}

    def all_ids(self, name: str, cap: int = 2000) -> list[str]:
        return self._col(name).get(limit=cap, include=[])["ids"]

    # ------------------------------------------------------------ search
    def _embed(self, text: str) -> list[float]:
        if self._embedder is None:
            # Same model as all-MiniLM-L6-v2 (ONNX build shipped with chromadb).
            from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
            self._embedder = DefaultEmbeddingFunction()
        return [float(x) for x in self._embedder([text])[0]]

    def search(self, name: str, text: str, k: int = 5,
               where: dict | None = None) -> list[dict]:
        dim = self.dimension(name)
        vec = self._embed(text)
        if dim is not None and dim != len(vec):
            raise ValueError(
                f"Query vector has {len(vec)} dimensions but the collection "
                f"uses {dim}. It was built with a different embedding model."
            )
        res = self._col(name).query(
            query_embeddings=[vec], n_results=k, where=where or None,
            include=["documents", "metadatas", "distances"],
        )
        space = self.space(name)
        rows = []
        for i, doc, meta, dist in zip(res["ids"][0], res["documents"][0],
                                      res["metadatas"][0], res["distances"][0]):
            if space == "cosine":
                sim = 1.0 - dist
            elif space == "ip":
                sim = 1.0 - dist
            else:  # l2 (squared)
                sim = 1.0 / (1.0 + dist)
            rows.append({"id": i, "distance": float(dist), "similarity": float(sim),
                         "document": doc, "metadata": meta})
        return rows

    # ------------------------------------------------------------ embeddings
    def sample_embeddings(self, name: str, limit: int = 1000) -> dict:
        r = self._col(name).get(limit=limit,
                                include=["embeddings", "documents", "metadatas"])
        emb = r.get("embeddings")
        r["embeddings"] = np.asarray(emb, dtype=float) if emb is not None and len(emb) else np.empty((0, 0))
        return r
