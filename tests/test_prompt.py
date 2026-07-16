from app.services.prompt_service import PromptService

service = PromptService()

chunks = [

    {
        "metadata": {

            "chunk":
            "Payroll Deposit 694.81"

        }
    },

    {
        "metadata": {

            "chunk":
            "Opening Balance 0.55"

        }
    }

]

prompt = service.build_prompt(

    question="What is my salary?",

    retrieved_chunks=chunks

)

print(prompt)