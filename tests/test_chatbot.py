from app.services.retrieval_service import RetrievalService
from app.services.prompt_service import PromptService
from app.services.llm_service import LLMService


class ChatbotService:

    def __init__(self):

        self.retrieval_service = RetrievalService()

        self.prompt_service = PromptService()

        self.llm_service = LLMService()


    def ask(

        self,

        employee_id: str,

        question: str

    ) -> dict:

        # ----------------------------------
        # Retrieve Relevant Chunks
        # ----------------------------------

        retrieved_chunks = self.retrieval_service.retrieve(

            employee_id=employee_id,

            question=question,

            top_k=5

        )

        if not retrieved_chunks:

            return {

                "success": False,

                "answer": "No relevant information found in your uploaded bank statements."

            }

        # ----------------------------------
        # Build Prompt
        # ----------------------------------

        prompt = self.prompt_service.build_prompt(

            question=question,

            retrieved_chunks=retrieved_chunks

        )

        # ----------------------------------
        # Ask Groq
        # ----------------------------------

        answer = self.llm_service.generate(

            prompt

        )

        # ----------------------------------
        # Return
        # ----------------------------------

        return {

            "success": True,

            "answer": answer,

            "sources": [

                item["metadata"]

                for item in retrieved_chunks

            ]

        }