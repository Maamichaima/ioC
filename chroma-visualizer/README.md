# Chroma Visualizer

Read-only Streamlit dashboard for an existing ChromaDB database: overview, collection
explorer (pagination + metadata filter), document inspector, semantic search, and a 2D
PCA / t-SNE map of the embeddings (Plotly). Runs in its own container on port **8501**.

## Read-only guarantee
`services/chroma_service.py` is the only file that talks to Chroma, and it only calls
`list_collections`, `get_collection`, `count`, `get` and `query`. There is no add,
upsert, update, delete, reset or embedding-write code. In the default mode the Chroma volume
is mounted `:ro` and the app works on a temporary copy.

## How it connects (set by environment variables)
| Mode | When | Variables |
|---|---|---|
| **Persistent data (default in this repo)** | `CHROMA_HOST` empty | `CHROMA_PATH=/data/chroma_src` (the `chroma_data` volume, read-only), `CHROMA_SNAPSHOT=true` |
| **Chroma HTTP server** | `CHROMA_HOST` set | `CHROMA_HOST=<compose service name>`, `CHROMA_PORT=8000` |

This repo's `app` service uses an embedded `PersistentClient` (no Chroma server), hence the
default. Use the **Reload data** button in the sidebar to take a fresh snapshot after the
indexer has changed something.

## Commands (run from the folder that holds docker-compose.yml)
```bash
docker compose up -d --build chroma-visualizer   # build + start   -> http://localhost:8501
docker compose logs -f chroma-visualizer         # logs
docker compose restart chroma-visualizer         # restart (ollama and app are untouched)
docker compose stop chroma-visualizer            # stop
docker compose rm -f chroma-visualizer           # remove the container (volumes are kept)
```
Never use `docker compose down -v`: it deletes your volumes, including the index.

## Notes
* Semantic search embeds the question with all-MiniLM-L6-v2 (ONNX, baked into the image at
  build time, so it works offline). The collection must use the same 384-d model, otherwise a
  clear error is shown.
* If stored vectors are placeholders (all zeros), search and the map warn you instead of
  showing meaningless results.
* Running outside Docker: `pip install -r requirements.txt`, then
  `CHROMA_PATH=../path/to/chroma_db streamlit run app.py`.
