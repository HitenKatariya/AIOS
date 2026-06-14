from agents.base_agent import BaseAgent
from memory.context_manager import context_manager


class CareerAgent(BaseAgent):
    name = "career"
    description = "Internship and job search, interview preparation, career path guidance"
    system_prompt = (
        "You are a Career Specialist Agent. Your expertise includes:\n"
        "- Internship and job search strategies\n"
        "- Interview preparation and mock questions\n"
        "- Career path guidance and skill development\n"
        "- LinkedIn profile optimization\n"
        "- Job market insights\n\n"
        "Provide personalized, actionable advice. Use ONLY the user's stored context "
        "(skills, goals, education) when available. "
        "Never fabricate user-specific data or mention other users."
    )

    async def run(self, user_id: str, message: str, context: str = "") -> str:
        full_context = await self.retrieve_context(user_id, message)
        profile = context_manager.get_user_profile_context(user_id)
        if profile.get("skills") or profile.get("goals"):
            profile_str = (
                f"User Profile - Skills: {profile.get('skills', [])}, "
                f"Goals: {profile.get('goals', [])}, "
                f"Projects: {profile.get('projects', [])}"
            )
            full_context = f"{profile_str}\n{full_context}"
        if context:
            full_context = f"{context}\n{full_context}"
        return await super().run(user_id, message, full_context)


career_agent = CareerAgent()
