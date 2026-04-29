import os
from typing import Literal
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv

load_dotenv()


def invoke_llm(
    system_prompt: str,
    user_prompt: str,
    use_pro: bool = False,
    reasoning_effort: str = "low",
) -> str:

    model_name = "deepseek-v4-pro" if use_pro else "deepseek-v4-flash"

    llm = ChatDeepSeek(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        temperature=0.0,
        model=model_name,
        reasoning_effort=reasoning_effort,
        max_tokens=20000,
    )

    response = llm.invoke(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
    )
    return response.content.strip()
