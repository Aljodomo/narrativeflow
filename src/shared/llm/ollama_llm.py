from langchain_ollama import ChatOllama


def invoke_llm(
    system_prompt: str,
    user_prompt: str,
) -> str:

    model_name = "gemma4:e4b"

    llm = ChatOllama(
        model=model_name,
    )

    response = llm.invoke(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
    )
    return response.content.strip()
