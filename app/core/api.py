"""HTTP API for the dashboard (Part 1: status, files, file content, live events)."""
import asyncio
import json
import os
from collections import Counter
from pathlib import Path
from .ollama import Ollama

from p2.generate import Generate

from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from p1.scanner import is_ignored, scan_project

def create_app(indexer, ollama: Ollama, events = None, static_dir: str = "dashboard") -> FastAPI:
    """Build the app around objects created once in main.py (one client per process)."""
    app = FastAPI(title="Inception-of-Context")
    root = Path(indexer.root).resolve()
    collection = indexer.collection

    def rel_path(p) -> str:
        return str(Path(p).resolve().relative_to(root))

    def chunk_counts() -> Counter:
        res = collection.get(include=["metadatas"])
        return Counter(m["path"] for m in res["metadatas"])

    # ---- Overview: status cards -------------------------------------------
    @app.get("/status")
    def status():
        return {
            "chunks": collection.count(),
            "target": str(root),
            "chroma": f"http://{os.getenv('CHROMA_HOST', 'chroma')}:{os.getenv('CHROMA_PORT', '8000')}",
            "embedding_model": indexer.emb_model_name,
            "ask_model": os.getenv("ASK_MODEL", "qwen2.5:3b"),
            "code_model": os.getenv("CODE_MODEL", "qwen2.5-coder:3b"),
            "ollama_url": os.getenv("OLLAMA_URL", "http://ollama:11434"),
        }

    # ---- Overview: indexed files (list from disk, counts from Chroma) ------
    @app.get("/files")
    def files():
        counts = chunk_counts()
        paths = sorted(rel_path(p) for p in scan_project(indexer.root))
        return [{"path": p, "chunks": counts.get(p, 0)} for p in paths]

    # ---- Files tab: content + chunk boundaries -----------------------------
    @app.get("/file")
    def file(path: str = Query(..., description="path relative to the target project")):
        full = (root / path).resolve()
        if not full.is_relative_to(root):                  # blocks ../../etc/passwd
            raise HTTPException(400, "path is outside the target project")
        rel = str(full.relative_to(root))
        # if is_ignored(rel) or not full.is_file():
        #     raise HTTPException(404, "file not found")

        data = full.read_bytes()
        content = data.decode("utf-8", errors="replace")
        res = collection.get(where={"path": rel}, include=["metadatas"])
        chunks = sorted(
            (
                {"id": i, "name": m["name"], "start": m["start"], "end": m["end"]}
                for i, m in zip(res["ids"], res["metadatas"])
            ),
            key=lambda c: c["start"],
        )
        return {
            "path": rel,
            "content": content,
            "lines": content.count("\n") + 1,
            "bytes": len(data),
            "chunks": chunks,
        }

    # ---- Live activity feed (Server-Sent Events) ---------------------------
    @app.get("/events")
    async def stream():
        def sse(event: dict) -> str:
            return f"data: {json.dumps(event)}\n\n"

        async def generator():
            queue, token, backlog = events.subscribe()
            try:
                for event in backlog:                       # replay recent activity
                    yield sse(event)
                while True:
                    try:
                        yield sse(await asyncio.wait_for(queue.get(), timeout=15))
                    except asyncio.TimeoutError:
                        yield ": keep-alive\n\n"            # keeps proxies from closing the stream
            finally:
                events.unsubscribe(token)

        return StreamingResponse(
            generator(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.post("/context")
    def retrieve_context(
        query: str = Body(..., min_length=1),
        top_k: int = Body(5, ge=1, le=20),
    ):
        total = collection.count()
        if total == 0:
            return []
        res = collection.query(
            query_texts=[query],
            n_results=min(top_k, total),
            include=["documents", "distances", "metadatas"],
        )
        return [
            {"id": i, "path": m["path"], "name": m["name"],
            "start": m["start"], "end": m["end"],
            "text": doc, "score": round(1 - dist, 4)}
            for i, doc, dist, m in zip(res["ids"][0], res["documents"][0],
                                    res["distances"][0], res["metadatas"][0])
        ]

    @app.post("/ask")
    async def ask(
        question: str = Body(..., min_length=1),
        top_k: int = Body(5, ge=1, le=20),
    ):
        return Generate(collection, question, ollama, top_k)

    # ---- Dashboard files: mounted last so the routes above win -------------
    if os.path.isdir(static_dir):
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="dashboard")

    return app