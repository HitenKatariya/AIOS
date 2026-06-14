from enum import Enum
from functools import lru_cache

from openai import AsyncOpenAI

from backend.config import get_settings


class LLMProvider(str, Enum):
    GROQ = "groq"
    OPENROUTER = "openrouter"


class GroqLLM:
    def __init__(self):
        settings = get_settings()
        self.client = AsyncOpenAI(
            api_key=settings.groq_api_key,
            base_url="https://api.groq.com/openai/v1",
        )
        self.model = settings.groq_model

    async def generate(
        self,
        system_prompt: str,
        user_message: str,
        context: str = "",
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
        ]
        if context:
            messages.append({"role": "system", "content": f"Relevant context:\n{context}"})
        messages.append({"role": "user", "content": user_message})

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""


class OpenRouterLLM:
    def __init__(self):
        settings = get_settings()
        self.client = AsyncOpenAI(
            api_key=settings.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
        )
        self.model = settings.openrouter_model

    async def generate(
        self,
        system_prompt: str,
        user_message: str,
        context: str = "",
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
        ]
        if context:
            messages.append({"role": "system", "content": f"Relevant context:\n{context}"})
        messages.append({"role": "user", "content": user_message})

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            extra_headers={
                "HTTP-Referer": "https://github.com/ai-os",
                "X-Title": "AI OS",
            },
        )
        return response.choices[0].message.content or ""


@lru_cache
def get_llm() -> GroqLLM | OpenRouterLLM:
    settings = get_settings()
    if settings.openrouter_api_key:
        return OpenRouterLLM()
    return GroqLLM()


@lru_cache
def get_groq_llm() -> GroqLLM:
    return GroqLLM()


groq_llm = get_groq_llm()
