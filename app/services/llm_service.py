from groq import Groq

from app.core.config import settings


class LLMService:
    """
    Production-grade LLM service using Groq API.
    
    Features:
    - Lazy client initialization
    - Structured message formatting (system + user roles)
    - Low temperature (0.1) to minimize hallucination
    - Configurable max_tokens for response length control
    """

    def __init__(self):
        self.client = None
        self.model = settings.GROQ_MODEL

    def get_client(self):
        """Lazy load Groq client to save resources."""
        if self.client is None:
            print("=" * 60)
            print("Loading Groq Client...")
            print("=" * 60)

            self.client = Groq(
                api_key=settings.GROQ_API_KEY
            )

            print("=" * 60)
            print("Groq Client Loaded")
            print("=" * 60)

        return self.client

    def generate(self, prompt: str) -> str:
        """
        Generate LLM response with anti-hallucination configuration.
        
        Args:
            prompt: Full prompt including system instructions and user question
            
        Returns:
            Generated response text from LLM
        """
        client = self.get_client()

        # Split prompt into system and user parts for better grounding
        # PromptService structures prompts with clear USER QUESTION separator
        parts = prompt.split("USER QUESTION")
        
        if len(parts) == 2:
            system_part = parts[0].strip()
            user_part = parts[1].strip()
        else:
            # Fallback if separator not found
            system_part = (
                "You are FinAssist AI, a banking statement assistant. "
                "Answer ONLY from the provided bank statement context. "
                "Never invent data. If unavailable say: "
                "'I don't have that information in your uploaded statements.'"
            )
            user_part = prompt

        try:
            response = client.chat.completions.create(
                model=self.model,
                temperature=0.1,  # Low temperature reduces hallucination
                max_tokens=1500,  # Sufficient for detailed banking responses
                top_p=0.9,        # Nucleus sampling for focused output
                messages=[
                    {
                        "role": "system", 
                        "content": system_part
                    },
                    {
                        "role": "user", 
                        "content": user_part
                    },
                ],
            )
            
            answer = response.choices[0].message.content.strip()
            
            # Log token usage for monitoring
            if hasattr(response, 'usage'):
                print(f"[LLM] Tokens - Prompt: {response.usage.prompt_tokens}, "
                      f"Completion: {response.usage.completion_tokens}, "
                      f"Total: {response.usage.total_tokens}")
            
            return answer
            
        except Exception as e:
            print(f"[ERROR] LLM generation failed: {str(e)}")
            return "I'm sorry, I encountered an error processing your request. Please try again."