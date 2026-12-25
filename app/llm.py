import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY=os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

def get_groq_client():
    """
    Create and return a Groq client.
    """

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Check your .env file."
        )
    return Groq(api_key=GROQ_API_KEY)

def generate_response(question: str) -> str:
    """
    send a question to Groq and return the LLM rsponse.
    """

    client=get_groq_client()

    response=client.chat.completions.create(
       model=GROQ_MODEL,
       messages=[
        {
            "role":"system",
            "content":(
               "you are a helpful AI assistant"
               "Specialized in technical topics."
         )
        },
        {
             "role":"user",
             "content":question
        }
    ],
    temperature=0.3,
    max_tokens=500
    )
    return response.choices[0].message.content