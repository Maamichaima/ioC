from .scanner import scan_project
from pathlib import Path
import hashlib
from .chunker import Chunker


DIM = 384

def print_chunks(chunks):
    print("\n" + "=" * 80)
    print(f"TOTAL CHUNKS: {len(chunks)}")
    print("=" * 80)

    for i, chunk in enumerate(chunks, start=1):
        print(f"\n{'─' * 80}")
        print(f"CHUNK #{i}")
        print(f"{'─' * 80}")

        print(f"ID       : {chunk['id']}")
        print(f"FILE     : {chunk['path']}")
        print(f"NAME     : {chunk['name']}")
        print(f"LINES    : {chunk['start']} - {chunk['end']}")

        print("\nTEXT:")
        print("┌" + "─" * 78 + "┐")

        for line in chunk["text"].splitlines():
            print(f"│ {line}")

        print("└" + "─" * 78 + "┘")

    print("\n" + "=" * 80)
    print("END OF CHUNKS")
    print("=" * 80)


def hash_text(text: str) -> str:
    text = text.replace("\r\n", "\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

class Indexer:
    def __init__(self, root, chunker: Chunker, chroma, events):
        self.root = root
        self.chunker = chunker
        self.chroma = chroma
        self.emb_model_name = chroma.emb_model_name
        self.collection = chroma.create_collection("chunks", {"hnsw:space": "cosine"})
        self.events = events

    def _hash(self, text):
        return hash_text(text + self.emb_model_name)

    def _metadata(self, c):
        return {"path": str(c["path"]), "name": c["name"],
                "start": c["start"], "end": c["end"], "hash": c["hash"]}

    def _stored(self, path):
        res = self.collection.get(where={"path": str(path)}, include=["metadatas"])
        return dict(zip(res["ids"], res["metadatas"]))          # {id: metadata}

    def store(self, chunks):
        if not chunks:
            return
        self.collection.upsert(
            ids=[c["id"] for c in chunks],
            documents=[c["text"] for c in chunks],
            metadatas=[self._metadata(c) for c in chunks],
        )

    def sync_file(self, path, booting = False):
        try:
            chunks = self.chunker.chunk(path, self.root)
        except (OSError, UnicodeDecodeError) as e:
            print(f"cannot read {path}: {e}")
            return

        for c in chunks:
            c["hash"] = self._hash(c["text"])

        existing = self._stored(path)

        new_ids = {c["id"] for c in chunks}
        stale = [i for i in existing if i not in new_ids]
        if stale:
            self.collection.delete(ids=stale)

        to_embed, moved = [], []
        for c in chunks:
            old = existing.get(c["id"])
            if old is None or old["hash"] != c["hash"]:
                to_embed.append(c)
            elif (old["start"], old["end"]) != (c["start"], c["end"]):
                moved.append(c)

        self.store(to_embed)
        if moved and not booting:
            self.collection.update(ids=[c["id"] for c in moved],
                                   metadatas=[self._metadata(c) for c in moved])

        if self.events and not booting:
            self.events.publish("synced", path=path, added=len(to_embed),
                                moved=len(moved), removed=len(stale))

    def delete_file(self, path):
        self.collection.delete(where={"path": path})             # a single file
        # prefix = path.rstrip("/") + "/"                          # a folder
        # res = self.collection.get(include=["metadatas"])
        # ids = [i for i, m in zip(res["ids"], res["metadatas"]) if m["path"].startswith(prefix)]
        # if ids:
        #     self.collection.delete(ids=ids)
        if self.events:
            self.events.publish("deleted", path=path)

    def index_all(self):
        root = Path(self.root).resolve()
        seen = set()
        for path in scan_project(self.root):
            rel = str(Path(path).resolve().relative_to(root))
            seen.add(rel)
            self.sync_file(rel, True)

        # files deleted while the app was off
        res = self.collection.get(include=["metadatas"])
        for gone in {m["path"] for m in res["metadatas"]} - seen:
            self.delete_file(gone)