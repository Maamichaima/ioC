from core.store import Chroma
from p1.chunker import Chunker
from p1.indexer import Indexer
from p1.watcher import Watcher

if __name__ == "__main__":
    project_path = "/home/demo"

    chroma = Chroma()
    chunker = Chunker()
    indexer = Indexer(root=project_path, chunker=chunker, chroma=chroma)

    chunks = indexer.chunk_all()
    print("chunking done")
    indexer.store(chunks)
    print("storing done")

    watcher = Watcher(project_path, indexer)
    print("debounce and worker part")
    watcher.start()


while True:
    pass