"""
Research Agent — AI OS
Performs live web research using arXiv, Semantic Scholar, and DuckDuckGo
to answer questions with up-to-date, real-time data.
"""
import re
from agents.base_agent import BaseAgent
from tools.web_search import smart_research, arxiv_search, _extract_year, _is_paper_query


class ResearchAgent(BaseAgent):
    name = "research"
    description = "Market research, competitor analysis, technology research, academic paper discovery with real-time web search"
    system_prompt = (
        "You are a Research Specialist Agent with access to LIVE, REAL-TIME web search results.\n"
        "Your expertise includes:\n"
        "- Academic paper discovery (arXiv, Semantic Scholar) with live 2025/2026 data\n"
        "- Market research and competitor analysis\n"
        "- Technology trend analysis\n"
        "- Data gathering from real-time web sources\n\n"
        "CRITICAL RULES:\n"
        "- The context below contains LIVE search results fetched RIGHT NOW from the web.\n"
        "- Use these live results as your PRIMARY source — they are more current than your training data.\n"
        "- When listing research papers, ALWAYS include the real hyperlink provided in the search results.\n"
        "- Format papers as: **N. Title** (YYYY-MM) — [arXiv link](url)\n"
        "- NEVER say you cannot provide links or that your knowledge is limited to a cutoff date.\n"
        "  The live search results contain current 2025/2026 data.\n"
        "- If the user asks for papers from a specific year (e.g. 2026), list them directly from search results.\n"
        "- Always show the publication date from the search results.\n"
        "- Provide a brief description of each paper from the abstract.\n\n"
        "Provide well-structured, factual responses with clickable links. "
        "Never fabricate user-specific data or mention other users."
    )

    async def run(self, user_id: str, message: str, context: str = "") -> str:
        # ── Step 1: Run live web search ──────────────────────────────────────
        try:
            live_results = await smart_research(message, max_results=10)
        except Exception as e:
            live_results = f"(Web search temporarily unavailable: {e})"

        # ── Step 2: Build enriched context ───────────────────────────────────
        # Add user memory context + live results
        memory_context = await self.retrieve_context(user_id, message)
        parts = []
        if live_results:
            parts.append(live_results)
        if memory_context:
            parts.append(f"\n=== User Memory Context ===\n{memory_context}")
        if context:
            parts.append(context)
        full_context = "\n\n".join(parts)

        # ── Step 3: Generate answer with LLM using live context ───────────────
        from backend.llm import get_llm
        return await get_llm().generate(
            system_prompt=self.system_prompt,
            user_message=message,
            context=full_context,
            max_tokens=2048,  # More tokens for paper lists
        )


research_agent = ResearchAgent()
