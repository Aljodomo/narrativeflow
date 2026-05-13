from langchain_core.language_models.chat_models import BaseChatModel


class LLMChat:
    def __init__(self, baseChatModel: BaseChatModel, systemPrompt: str = ""):
        self.baseChatModel = baseChatModel
        self.systemPrompt = systemPrompt

    def run(self, user_prompt: str, system_prompt: str = "") -> str:
        finalSystemPrompt = system_prompt or self.systemPrompt
        response = self.baseChatModel.invoke(
            [
                {"role": "system", "content": finalSystemPrompt},
                {"role": "user", "content": user_prompt},
            ]
        )
        print(f"Total tokens used: {response.usage_metadata['total_tokens']}")
        return response.text

    def stream(self, user_prompt: str, system_prompt: str = ""):
        finalSystemPrompt = system_prompt or self.systemPrompt
        for chunk in self.baseChatModel.stream(
            [
                {"role": "system", "content": finalSystemPrompt},
                {"role": "user", "content": user_prompt},
            ]
        ):
            yield chunk.text

    async def run_async(self, user_prompt: str, system_prompt: str = "") -> str:
        finalSystemPrompt = system_prompt or self.systemPrompt
        response: str = await self.baseChatModel.ainvoke(
            [
                {"role": "system", "content": finalSystemPrompt},
                {"role": "user", "content": user_prompt},
            ]
        )
        return response.text
