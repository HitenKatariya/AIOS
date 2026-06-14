from backend.llm import get_llm
from rag.embedding import embedding_provider
from rag.retriever import rag_retriever
from memory.memory_engine import memory_engine
from memory.context_manager import context_manager


class BaseAgent:
    name: str = "base"
    description: str = ""
    system_prompt: str = ""

    async def retrieve_context(self, user_id: str, query: str) -> str:
        query_embedding = embedding_provider.embed_query(query)
        memories = memory_engine.recall_relevant(user_id, query_embedding, k=3)
        knowledge = rag_retriever.retrieve(query=query, user_id=user_id, k=3)
        parts = [m["document"] for m in memories]
        parts.extend(k["document"] for k in knowledge)
        return "\n".join(parts)

    async def run(self, user_id: str, message: str, context: str = "") -> str:
        return await get_llm().generate(
            system_prompt=self.system_prompt,
            user_message=message,
            context=context,
        )
