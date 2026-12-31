from sentence_transformers import SentenceTransformer
from config.settings import settings
import numpy as np

class EmbeddingService:
    def __init__(self):
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
    
    def get_embedding(self, text: str) -> np.ndarray:
        return self.model.encode(text)

    def get_embeddings(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts)
    
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        # Assuming vectors are 1D arrays
        dot_product = np.dot(vec1, vec2)
        norm_a = np.linalg.norm(vec1)
        norm_b = np.linalg.norm(vec2)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(dot_product / (norm_a * norm_b))

embedding_service = EmbeddingService()
