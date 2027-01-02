from chromadb import HttpClient
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

class Chroma:
    def __init__(self, emb_model_url="http://ollama:11434", emb_model_name="all-minilm:l6-v2"):
        self.ollama_ef = OllamaEmbeddingFunction(
            url=emb_model_url,
            model_name=emb_model_name,
        )

        self.client = HttpClient(host="chroma", port=8000)
        self.emb_model_name = emb_model_name

    def create_collection(self, collection_name: str, metadata):
        self.chunks_collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.ollama_ef,
            metadata=metadata                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           
        )

        return self.chunks_collection

    def get_record(self, record_id):
        # records = self.chunks_collection.get([record_id])
        # if not records.is_empy
        return self.chunks_collection.get(record_id)

    def delete_records(self, record_ids):
        return self.chunks_collection.delete(record_ids)



