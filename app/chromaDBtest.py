
import chromadb

from chromadb import HttpClient
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

ollama_ef = OllamaEmbeddingFunction(
    url="http://ollama:11434",
    model_name="all-minilm:l6-v2",
)

# Connect to ChromaDB container
client = chromadb.HttpClient(
    host="chroma",
    port=8000
)

# Create a collection (similar to a table)
collection = client.get_or_create_collection(
    name="employeessss",
    embedding_function=ollama_ef
)


# Insert data (similar to INSERT INTO)
collection.add(
    ids=["id1", "id2", "id3"],
    documents=["lorem ipsum...", "doc2", "doc3"],
    # embeddings=["lorem ipsum...", "doc2", "doc3"]
    # metadatas=[{"chapter": 3, "verse": 16}, {"chapter": 3, "verse": 5}, {"chapter": 29, "verse": 11}],
)

# # Retrieve all data (similar to SELECT *)
# results = collection.get()

# print("IDs:", results["ids"])
# print("Names:", results["documents"])

collections = client.list_collections()
print(collections)

