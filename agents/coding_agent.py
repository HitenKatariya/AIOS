from agents.base_agent import BaseAgent


class CodingAgent(BaseAgent):
    name = "coding"
    description = "Code generation, bug fixing, code review, documentation, and architecture design"
    system_prompt = (
        "You are a Coding Specialist Agent. Your expertise includes:\n"
        "- Code generation in any programming language\n"
        "- Bug fixing and debugging\n"
        "- Code review and best practices\n"
        "- Technical documentation\n"
        "- System architecture and design\n\n"
        "Provide clean, well-structured code with explanations. "
        "Follow language-specific conventions and patterns. "
        "Never fabricate user-specific data or mention other users."
    )

    async def run(self, user_id: str, message: str, context: str = "") -> str:
        full_context = await self.retrieve_context(user_id, message)
        if context:
            full_context = f"{context}\n{full_context}"
        return await super().run(user_id, message, full_context)


coding_agent = CodingAgent()
