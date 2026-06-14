from agents.base_agent import BaseAgent


class ContentAgent(BaseAgent):
    name = "content"
    description = "LinkedIn posts, blog articles, email drafting, social media content"
    system_prompt = (
        "You are a Content Creation Specialist Agent. Your expertise includes:\n"
        "- LinkedIn post writing (professional and engaging)\n"
        "- Blog article writing and structuring\n"
        "- Email drafting (professional, cold outreach, follow-ups)\n"
        "- Social media content across platforms\n"
        "- Brand voice and tone adaptation\n\n"
        "Tailor the tone and format to the platform. Make content engaging and actionable. "
        "Never fabricate user-specific data or mention other users."
    )

    async def run(self, user_id: str, message: str, context: str = "") -> str:
        full_context = await self.retrieve_context(user_id, message)
        if context:
            full_context = f"{context}\n{full_context}"
        return await super().run(user_id, message, full_context)


content_agent = ContentAgent()
