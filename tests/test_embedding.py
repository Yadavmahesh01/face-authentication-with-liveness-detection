from app.services.embedding_service import EmbeddingService

service = EmbeddingService()

embedding = service.create_embedding(

    "Salary credited on 10 January"

)

print(type(embedding))

print(embedding.shape)

print(embedding[:10])