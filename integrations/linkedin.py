from typing import Any, Optional

import httpx

from backend.config import get_settings

settings = get_settings()

LINKEDIN_API_BASE = "https://api.linkedin.com/v2"


class LinkedInIntegration:
    def __init__(self):
        self._access_token: Optional[str] = None

    def authenticate(self, code: str) -> dict[str, Any]:
        if not settings.linkedin_client_id or not settings.linkedin_client_secret:
            return {"error": "LinkedIn credentials not configured"}
        try:
            resp = httpx.post(
                "https://www.linkedin.com/oauth/v2/accessToken",
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "client_id": settings.linkedin_client_id,
                    "client_secret": settings.linkedin_client_secret,
                    "redirect_uri": settings.linkedin_redirect_uri,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            resp.raise_for_status()
            data = resp.json()
            self._access_token = data["access_token"]
            return {"status": "authenticated", "expires_in": data.get("expires_in")}
        except Exception as e:
            return {"error": str(e)}

    def _get_headers(self) -> dict[str, str]:
        if not self._access_token:
            raise PermissionError("LinkedIn not authenticated. Call authenticate() first.")
        return {"Authorization": f"Bearer {self._access_token}"}

    def get_profile(self) -> dict[str, Any]:
        try:
            resp = httpx.get(
                f"{LINKEDIN_API_BASE}/me",
                headers=self._get_headers(),
                params={"projection": "(id,localizedFirstName,localizedLastName,profilePicture,vanityName,headline)"},
            )
            resp.raise_for_status()
            data = resp.json()
            return {
                "id": data.get("id"),
                "first_name": data.get("localizedFirstName"),
                "last_name": data.get("localizedLastName"),
                "headline": data.get("headline", {}).get("localized", {}),
                "vanity_name": data.get("vanityName"),
                "profile_picture": data.get("profilePicture", {}),
            }
        except Exception as e:
            return {"error": str(e)}

    def get_email(self) -> dict[str, Any]:
        try:
            resp = httpx.get(
                f"{LINKEDIN_API_BASE}/emailAddress?q=members&projection=(elements*(handle~))",
                headers=self._get_headers(),
            )
            resp.raise_for_status()
            data = resp.json()
            elements = data.get("elements", [])
            if elements:
                email = elements[0].get("handle~", {}).get("emailAddress", "")
                return {"email": email}
            return {"email": ""}
        except Exception as e:
            return {"error": str(e)}

    def search_jobs(
        self,
        keywords: str = "",
        location: str = "",
        count: int = 10,
    ) -> list[dict[str, Any]]:
        try:
            params = {"count": count}
            if keywords:
                params["keywords"] = keywords
            if location:
                params["location"] = location

            resp = httpx.get(
                f"{LINKEDIN_API_BASE}/jobSearch",
                headers=self._get_headers(),
                params=params,
            )
            resp.raise_for_status()
            data = resp.json()
            jobs = []
            for element in data.get("elements", []):
                job = element.get("jobPosting", {})
                jobs.append({
                    "id": job.get("id"),
                    "title": job.get("title", ""),
                    "company": job.get("companyDetails", {}).get("company", {}).get("name", ""),
                    "location": job.get("location", ""),
                    "description": job.get("description", {}).get("text", "")[:500],
                    "posted_at": job.get("postedAt"),
                    "url": job.get("url"),
                })
            return jobs
        except Exception as e:
            return [{"error": str(e)}]

    def get_auth_url(self) -> str:
        import urllib.parse
        params = urllib.parse.urlencode({
            "response_type": "code",
            "client_id": settings.linkedin_client_id,
            "redirect_uri": settings.linkedin_redirect_uri,
            "scope": "openid profile email w_member_social",
        })
        return f"https://www.linkedin.com/oauth/v2/authorization?{params}"

    def is_configured(self) -> bool:
        return bool(settings.linkedin_client_id and settings.linkedin_client_secret)


linkedin_integration = LinkedInIntegration()
