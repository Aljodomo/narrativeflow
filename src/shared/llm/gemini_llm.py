import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()


def gemini_chat(
    use_pro: bool = False,
) -> ChatGoogleGenerativeAI:
    model_name = "gemini-3.0-pro-preview" if use_pro else "gemini-3-flash-preview"

    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0.0,
        max_output_tokens=20000,
    )
