from app.services.chunking_service import ChunkingService

service = ChunkingService()

text = """
This is line one.

This is line two.

""" * 500

chunks = service.create_chunks(text)

print(len(chunks))

print(chunks[0])

print(chunks[-1])