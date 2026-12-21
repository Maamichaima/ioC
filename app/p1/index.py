from scanner import scan_project
from chunker import Chunker

from pathlib import Path

import chromadb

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


def load_model_embedder():
    """all-MiniLM-L6-v2, downloaded once, then works offline."""
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer("all-MiniLM-L6-v2")
    return lambda texts: model.encode(texts, normalize_embeddings=True).tolist()

class Index:
    def __init__(self, path: str, chunker, DB_path=None) -> None:
        # self.embeding_model = load_model_embedder()
        self.path: str = path
        self.chunker = chunker
        self.DB_path: str = DB_path
        self.client = chromadb.PersistentClient(path=self.DB_path)
        self.collection = self.client.get_or_create_collection(
            "chunks",
            embedding_function=None,                  # no hidden model download
            metadata={"hnsw:space": "cosine"},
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
            embeddings=[[0.0] * DIM for _ in chunks],   # placeholder until real embeddings
            metadatas=[{
                "path": str(c["path"]),                 # str, not PosixPath
                "name": c["name"],
                "start": c["start"],
                "end": c["end"],
                "embedded": False,
            } for c in chunks],
        )


if __name__ == "__main__":
    c = Chunker()
    index = Index("./test/", c, "../chroma_db/")
    chunks = index.chunk_all()
    index.store(chunks)

    print(index.collection.count())
    print(index.collection.get(where={"path": "test.py"})["ids"])
    print(index.collection.get(where={"name": "Employee"})["documents"])