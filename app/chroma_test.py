from chromadb import HttpClient
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

ollama_ef = OllamaEmbeddingFunction(
    url="http://ollama:11434",
    model_name="all-minilm:l6-v2",
)

client = HttpClient(host="chroma", port=8000)

collection = client.get_or_create_collection(
    name="test2",
    embedding_function=ollama_ef                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   
)

collection.add(
    ids=["id1", "id2", "id3"],
    documents=["lorem ipsum...", "doc2", "doc3"],
)

# http://localhost:8000/api/v2/tenants/default_tenant/databases/default_database/collections == return all the collections


# curl -X POST "http://localhost:8000/api/v2/tenants/default_tenant/databases/default_database/collections/39c4e7cc-7227-432a-9657-12b12db40a11/get" \
#   -H "Content-Type: application/json" \
#   -d '{
#     "limit": 10,
#     "offset": 0,
#     "include": ["documents", "metadatas", "embeddings"]
#   }'             == returns record of a specific collection             