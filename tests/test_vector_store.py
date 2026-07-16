from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService

embedder = EmbeddingService()

store = VectorStoreService()

chunks = [

    "Salary credited 50000",

    "Electricity Bill 3500",

    "ATM Withdrawal 2000"

]

embeddings = embedder.create_embeddings(

    chunks

)

store.add_chunks(

    employee_id="EMP001",

    embeddings=embeddings,

    chunks=chunks,

    statement_id=1

)

query = embedder.create_embedding(

    "How much salary was credited?"

)

results = store.search(

    "EMP001",

    query,

    top_k=2

)

print(results)