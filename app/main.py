from core.chroma import Chroma
from core.api import create_app
from core.events import EventBus
from core.ollama import Ollama

from p1.chunker import Chunker
from p1.index import Indexer
from p1.watcher import Watcher

import uvicorn

if __name__ == "__main__":
    project_path = "/home/demo"

    events = EventBus()
    chroma = Chroma()
    ollama = Ollama()

    chunker = Chunker()
    indexer = Indexer(root=project_path, chunker=chunker, chroma=chroma, events=events)

    chunks = indexer.index_all()
    print("chunking done")
    indexer.store(chunks)
    print("storing done")

    watcher = Watcher(project_path, indexer)
    print("debounce and worker part")
    watcher.start()

    app = create_app(indexer, ollama, events)
    uvicorn.run(app, host="0.0.0.0", port=8888)
