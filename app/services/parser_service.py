import json

from groq import Groq

from app.core.config import settings


class ParserService:

    def __init__(self):

        self.client = None

    def get_client(self):

        if not settings.GROQ_API_KEY:

            raise ValueError("GROQ_API_KEY is required to parse bank statements")

        if self.client is None:

            print("Loading Groq Client...")

            self.client = Groq(
                api_key=settings.GROQ_API_KEY
            )

        return self.client

    def parse_statement(

        self,

        raw_text: str

    ):

        prompt = f"""
You are an expert banking statement parser.

Convert the following bank statement into valid JSON.

Extract:

- bank_name
- account_holder
- account_number
- statement_period
- opening_balance
- closing_balance

transactions:

[
    {{
        "date":"",
        "description":"",
        "debit":0,
        "credit":0,
        "balance":0
    }}
]

Return ONLY valid JSON.

Bank Statement:

{raw_text}
"""

        response = self.get_client().chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Return strict JSON only. Do not include markdown.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0,
            response_format={"type": "json_object"},
        )

        answer = response.choices[0].message.content
        print("========== GROQ RESPONSE ==========")
        print(answer)
        print("===================================")

# -----------------------------
# Remove Markdown
# -----------------------------

        answer = answer.replace("```json","")

        answer = answer.replace("```","")

        answer = answer.strip()

        print("========== CLEAN JSON ==========")

        print(answer)

        print("===============================")

        try:
            statement = json.loads(answer)
        except json.JSONDecodeError as e:
            print("JSON Parsing Error:", e)
            raise ValueError("LLM returned invalid JSON.")

        return self.validate_json(statement)
   
    def validate_json(

    self,

    statement

):

      defaults = {

        "bank_name": "",

        "account_holder": "",

        "account_number": "",

        "statement_period": "",

        "opening_balance": 0,

        "closing_balance": 0,

        "transactions": []

    }

      for key, value in defaults.items():

         if key not in statement:

             statement[key] = value

      return statement
