from .scanner import scan_project
from pathlib import Path
import hashlib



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
    def __init__(self, path: str, chunker, chroma) -> None:
        self.path: str = path
        self.chunker = chunker
        self.emb_model_name = chroma.emb_model_name
        self.collection = chroma.create_collection(
            "chunks",
            {"hnsw:space": "cosine"},
        )
        self.chunks = []


    def chunk_all(self):
        root = Path(self.path).resolve()
        self.chunks = []

        for path in scan_project(self.path):
            rel = str(Path(path).resolve().relative_to(root))   # "test.py"
            chunks = self.chunker.chunk(rel, root=str(root))    # needs the root change in chunker.py
            self.chunks.extend(chunks)

        return self.chunks

    def store(self, chunks):
        if not chunks:
            return
        self.collection.upsert(
            ids=[c["id"] for c in chunks],
            documents=[c["text"] for c in chunks],
            metadatas=[{
                "path": str(c["path"]),                 # str, not PosixPath
                "name": c["name"],
                "start": c["start"],
                "end": c["end"],
                "hash": hash_text(c["text"] + self.emb_model_name)
            } for c in chunks],
        )

    # def sync_file(path):
    #     # 1. read the file; if it can't be read as text, stop (keep old chunks)
    #     text = read_text(path)
    #     if text is None:
    #         return

    #     # 2. cut it into chunks (each has id, text, hash, lines, kind)
    #     chunks = chunker.chunk_file(path, text)

    #     # 3. what does the store already have for this file?
    #     existing = store.get_by_path(path)          # {id: hash}

    #     # 4. remove chunks that no longer exist (function deleted or renamed)
    #     new_ids = {c.id for c in chunks}
    #     stale = [i for i in existing if i not in new_ids]
    #     store.delete(ids=stale)

    #     # 5. keep only new or edited chunks
    #     todo = [c for c in chunks if existing.get(c.id) != c.hash]

    #     # 6. embed those in one batch, then upsert
    #     if todo:
    #         vectors = embedder.embed([c.text for c in todo])
    #         store.upsert(todo, vectors)

    #     # 7. report counts: added, updated, removed, unchanged


# if __name__ == "__main__":
#     c = Chunker()
#     index = Indexer("/home/app/p1/test", c)
    # chunks = index.chunk_all()
#     index.store(chunks)

#     print(index.collection.count())
#     print(index.collection.get(where={"path": "test.py"})["ids"])
#     print(index.collection.get(where={"name": "Employee"})["documents"])