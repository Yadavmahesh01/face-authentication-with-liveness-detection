from app.services.llm_service import (

    LLMService

)

service = LLMService()

answer = service.generate(

    "Say Hello."

)

print(answer)