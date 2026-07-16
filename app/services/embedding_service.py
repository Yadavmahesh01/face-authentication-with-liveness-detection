import os
import numpy as np

IS_VERCEL = "VERCEL" in os.environ

if IS_VERCEL:
    class EmbeddingService:
        """Mock Embedding Service for Vercel Serverless environment."""
        def __init__(self):
            print("[EmbeddingService] Running on VERCEL — Mock Mode enabled (no SentenceTransformers).")
            self.model = None

        def get_model(self):
            return None

        def create_embedding(self, text: str):
            # Return a mock 384-dimensional vector (dimension of BGE-small)
            return np.zeros(384, dtype=np.float32)

        def create_embeddings(self, texts: list):
            return [self.create_embedding(t) for t in texts]
else:
    from sentence_transformers import SentenceTransformer

    class EmbeddingService:
        def __init__(self):
            self.model = None

        # -----------------------------------------
        # Lazy Loading
        # -----------------------------------------
        def get_model(self):
            if self.model is None:
                print("=" * 60)
                print("Loading BGE Embedding Model...")
                print("=" * 60)
                self.model = SentenceTransformer(
                    "BAAI/bge-small-en-v1.5"
                )
                print("=" * 60)
                print("Embedding Model Loaded")
                print("=" * 60)
            return self.model

        # -----------------------------------------
        # Single embedding
        # -----------------------------------------
        def create_embedding(self, text: str):
            model = self.get_model()
            embedding = model.encode(
                text,
                normalize_embeddings=True
            )
            return embedding

        # -----------------------------------------
        # Batch embeddings
        # -----------------------------------------
        def create_embeddings(self, texts: list):
            model = self.get_model()
            embeddings = model.encode(
                texts,
                normalize_embeddings=True,
                show_progress_bar=True
            )
            return embeddings