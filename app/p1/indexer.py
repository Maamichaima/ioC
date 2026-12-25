from .scanner import scan_project
from pathlib import Path
import hashlib
from chunker import Chunker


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
    def __init__(self, root: str, chunker: Chunker, chroma) -> None:
        self.root: str = root
        self.chunker = chunker
        self.emb_model_name = chroma.emb_model_name
        self.collection = chroma.create_collection(
            "chunks",
            {"hnsw:space": "cosine"},
        )
        self.chroma = chroma
        self.chunks = []


    def chunk_all(self):
        root = Path(self.root).resolve()
        self.chunks = []

        for path in scan_project(self.root):
            rel = str(Path(path).resolve().relative_to(root))   # "test.py"
            chunks = self.chunker.chunk(rel, root=str(root))    # needs the root change in chunker.py
            self.chunks.extend(chunks)

        return self.chunks

    def store(self, chunks):
        if not chunks:
            return
        self.collection.upsert( # one for loop is all it needs
            ids=[c["id"] for c in chunks],
            documents=[c["text"] for c in chunks],
            metadatas=[{
                "path": str(c["path"]),
                "name": c["name"],
                "start": c["start"],
                "end": c["end"],
                "hash": hash_text(c["text"] + self.emb_model_name)
            } for c in chunks],
        )

    def sync_file(self, path):
        print(f"syncing {path}")
        # 1. read the file; if it can't be read as text, stop (keep old chunks)
        # text = read_text(path)
        # if text is None:
        #     return

        # # 2. cut it into chunks (each has id, text, hash, lines, kind)
        chunks = self.chunker.chunk(path, self.root)

        for c in chunks:
            record = self.chroma.get_records([c["id"]])

    def delete_res(self, path):
        print(f"deleting {path}")

# if __name__ == "__main__":
#     c = Chunker()
#     index = Indexer("/home/app/p1/test", c)
    # chunks = index.chunk_all()
#     index.store(chunks)

#     print(index.collection.count())
#     print(index.collection.get(where={"path": "test.py"})["ids"])
#     print(index.collection.get(where={"name": "Employee"})["documents"])