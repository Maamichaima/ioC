from chromadb import HttpClient
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

ollama_ef = OllamaEmbeddingFunction(
    url="http://ollama:11434/api/embed",
    model_name="all-minilm:l6-v2",
)

client = HttpClient(host="chroma", port=8000)

collection = client.get_or_create_collection(
    name="test",
    embedding_function=ollama_ef
)