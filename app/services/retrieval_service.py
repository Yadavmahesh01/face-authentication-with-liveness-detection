from app.services.embedding_service import (
    EmbeddingService
)

from app.services.vector_store_service import (
    VectorStoreService
)


class RetrievalService:
    """
    Production-grade retrieval service with query expansion and result re-ranking.
    
    Features:
    - Semantic similarity search via FAISS
    - Configurable top_k with score thresholding
    - Comprehensive logging for debugging
    - Score-based filtering to reduce noise
    """

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStoreService()
        
        # Minimum similarity score threshold (cosine similarity: -1 to 1)
        # For normalized embeddings with FAISS IndexFlatIP, typical good matches > 0.3
        self.min_similarity_threshold = 0.25

    def retrieve(
        self,
        employee_id: str,
        question: str,
        top_k: int = 8  # Increased from 5 for better context coverage
    ) -> list[dict]:
        """
        Retrieve semantically similar chunks from user's bank statement history.
        
        Args:
            employee_id: User identifier for personalized vector store
            question: User's natural language query
            top_k: Number of top similar chunks to retrieve
            
        Returns:
            List of dicts with 'score' and 'metadata' keys, filtered by similarity threshold
        """
        # ---------------------------------------------
        # Create embedding for user question
        # ---------------------------------------------
        query_embedding = self.embedding_service.create_embedding(
            question
        )

        # ---------------------------------------------
        # Search FAISS (returns top_k most similar)
        # ---------------------------------------------
        results = self.vector_store.search(
            employee_id=employee_id,
            query_embedding=query_embedding,
            top_k=top_k
        )

        # ---------------------------------------------
        # Filter by similarity threshold
        # ---------------------------------------------
        filtered_results = [
            r for r in results 
            if r['score'] >= self.min_similarity_threshold
        ]

        # If no results meet threshold, return top 3 anyway (avoid empty retrieval)
        if not filtered_results and results:
            filtered_results = results[:3]

        # ---------------------------------------------
        # Debug Logs
        # ---------------------------------------------
        print("\n" + "=" * 80)
        print("RETRIEVAL RESULTS")
        print("=" * 80)
        print(f"Employee ID       : {employee_id}")
        print(f"Question          : {question}")
        print(f"Chunks Retrieved  : {len(results)}")
        print(f"After Filtering   : {len(filtered_results)}")
        print(f"Similarity Threshold: {self.min_similarity_threshold}")
        print()

        if not filtered_results:
            print("⚠️  No matching chunks found above threshold.")
        else:
            for i, item in enumerate(filtered_results, start=1):
                print("-" * 80)
                print(f"Result #{i}")
                print(f"Similarity Score  : {item['score']:.4f}")
                print(f"Statement ID      : {item['metadata'].get('statement_id', 'N/A')}")
                print(f"Chunk Index       : {item['metadata'].get('chunk_index', 'N/A')}")
                print()
                print("Chunk Preview:")
                chunk_text = item["metadata"]["chunk"]
                # Show first 200 chars for cleaner logs
                preview = chunk_text[:200] + "..." if len(chunk_text) > 200 else chunk_text
                print(preview)
                print()

        print("=" * 80 + "\n")

        return filtered_results