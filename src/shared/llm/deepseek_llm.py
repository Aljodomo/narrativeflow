import os
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv

load_dotenv()

llm = ChatDeepSeek(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    temperature=0.9,
    model="deepseek-v4-pro",
    # model="deepseek-v4-flash",
    reasoning_effort="medium",
    # `high`, `low`, `medium`, `max`, `xhigh`
    # model_kwargs={"reasoning_effort": "low"},
    max_tokens=20000,
)


def invoke_llm(system_prompt: str, user_prompt: str) -> str:
    response = llm.invoke(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
    )
    return response.content.strip()
