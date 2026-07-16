from app.services.retrieval_service import (
    RetrievalService
)

service = RetrievalService()

results = service.retrieve(

    employee_id="EMP001",

    question="What is my salary?",

    top_k=3

)

print()

for item in results:

    print("=" * 60)

    print(item["score"])

    print()

    print(item["metadata"]["chunk"])

    print()