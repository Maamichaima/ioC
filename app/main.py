from core.store import Chroma
from p1.chunker import Chunker
from p1.indexer import Indexer

if __name__ == "__main__":
    project_path = "/home/demo"
    chorma = Chroma()
    chunker = Chunker()
    indexer = Indexer(path=project_path, chunker=chunker, chroma=chorma)
    chunks = indexer.chunk_all()
    print("chunking done")
    indexer.store(chunks)
    print("storing done")


while True:
    pass