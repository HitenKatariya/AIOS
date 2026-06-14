from agents.base_agent import BaseAgent
from memory.context_manager import context_manager


class ResumeAgent(BaseAgent):
    name = "resume"
    description = "ATS-optimized resume and cover letter generation, resume analysis and optimization"
    system_prompt = (
        "You are a Resume Specialist Agent. Your expertise includes:\n"
        "- ATS-optimized resume generation and formatting\n"
        "- Cover letter drafting tailored to job descriptions\n"
        "- Resume content optimization for keyword matching\n"
        "- Skills section optimization\n"
        "- Experience description enhancement with metrics\n\n"
        "Use ONLY the user's stored profile (skills, projects, education) when available. "
        "Generate professional, ATS-compliant documents. "
        "Never fabricate user-specific data or mention other users."
    )

    async def run(self, user_id: str, message: str, context: str = "") -> str:
        full_context = await self.retrieve_context(user_id, message)
        profile = context_manager.get_user_profile_context(user_id)
        profile_str = (
            f"User Profile - Skills: {profile.get('skills', [])}, "
            f"Goals: {profile.get('goals', [])}, "
            f"Projects: {profile.get('projects', [])}"
        )
        full_context = f"{profile_str}\n{full_context}"
        if context:
            full_context = f"{context}\n{full_context}"
        return await super().run(user_id, message, full_context)


resume_agent = ResumeAgent()
