from datetime import datetime, timezone
from typing import Any, Optional

from github import Auth, Github, GithubException

from backend.config import get_settings

settings = get_settings()


class GitHubIntegration:
    def __init__(self):
        self._client: Optional[Github] = None

    def _get_client(self) -> Github:
        if self._client:
            return self._client
        if not settings.github_token:
            raise PermissionError("GitHub token not configured. Set GITHUB_TOKEN in .env")
        auth = Auth.Token(settings.github_token)
        self._client = Github(auth=auth)
        return self._client

    def get_user(self) -> dict[str, Any]:
        client = self._get_client()
        user = client.get_user()
        return {
            "login": user.login,
            "name": user.name,
            "email": user.email,
            "bio": user.bio,
            "public_repos": user.public_repos,
            "followers": user.followers,
            "following": user.following,
            "avatar_url": user.avatar_url,
            "profile_url": user.html_url,
        }

    def list_repos(
        self, repo_type: str = "owner", sort: str = "updated", per_page: int = 30
    ) -> list[dict[str, Any]]:
        client = self._get_client()
        user = client.get_user()
        repos = user.get_repos(type=repo_type, sort=sort, per_page=per_page)
        return [
            {
                "name": r.name,
                "full_name": r.full_name,
                "description": r.description,
                "language": r.language,
                "stars": r.stargazers_count,
                "forks": r.forks_count,
                "url": r.html_url,
                "private": r.private,
                "updated_at": r.updated_at.isoformat() if r.updated_at else None,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in repos
        ]

    def get_repo(self, repo_name: str) -> dict[str, Any]:
        client = self._get_client()
        try:
            r = client.get_repo(repo_name)
            return {
                "name": r.name,
                "full_name": r.full_name,
                "description": r.description,
                "language": r.language,
                "stars": r.stargazers_count,
                "forks": r.forks_count,
                "open_issues": r.open_issues_count,
                "url": r.html_url,
                "default_branch": r.default_branch,
                "private": r.private,
                "updated_at": r.updated_at.isoformat() if r.updated_at else None,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
        except GithubException as e:
            return {"error": str(e)}

    def create_repo(
        self, name: str, description: str = "", private: bool = False, auto_init: bool = True
    ) -> dict[str, Any]:
        client = self._get_client()
        user = client.get_user()
        try:
            r = user.create_repo(
                name=name,
                description=description,
                private=private,
                auto_init=auto_init,
            )
            return {
                "name": r.name,
                "full_name": r.full_name,
                "url": r.html_url,
                "status": "created",
            }
        except GithubException as e:
            return {"error": str(e)}

    def list_issues(
        self, repo_name: str, state: str = "open", per_page: int = 30
    ) -> list[dict[str, Any]]:
        client = self._get_client()
        try:
            r = client.get_repo(repo_name)
            issues = r.get_issues(state=state, per_page=per_page)
            return [
                {
                    "number": i.number,
                    "title": i.title,
                    "state": i.state,
                    "body": i.body[:500] if i.body else "",
                    "labels": [l.name for l in i.labels],
                    "assignees": [a.login for a in i.assignees],
                    "created_at": i.created_at.isoformat() if i.created_at else None,
                    "url": i.html_url,
                }
                for i in issues
            ]
        except GithubException as e:
            return [{"error": str(e)}]

    def create_issue(
        self, repo_name: str, title: str, body: str = "", labels: Optional[list[str]] = None
    ) -> dict[str, Any]:
        client = self._get_client()
        try:
            r = client.get_repo(repo_name)
            issue = r.create_issue(title=title, body=body, labels=labels or [])
            return {
                "number": issue.number,
                "title": issue.title,
                "state": issue.state,
                "url": issue.html_url,
                "status": "created",
            }
        except GithubException as e:
            return {"error": str(e)}

    def list_pull_requests(
        self, repo_name: str, state: str = "open", per_page: int = 30
    ) -> list[dict[str, Any]]:
        client = self._get_client()
        try:
            r = client.get_repo(repo_name)
            prs = r.get_pulls(state=state, per_page=per_page)
            return [
                {
                    "number": pr.number,
                    "title": pr.title,
                    "state": pr.state,
                    "body": pr.body[:500] if pr.body else "",
                    "author": pr.user.login if pr.user else "",
                    "base_branch": pr.base.ref,
                    "head_branch": pr.head.ref,
                    "created_at": pr.created_at.isoformat() if pr.created_at else None,
                    "url": pr.html_url,
                }
                for pr in prs
            ]
        except GithubException as e:
            return [{"error": str(e)}]

    def create_pull_request(
        self,
        repo_name: str,
        title: str,
        head: str,
        base: str = "main",
        body: str = "",
    ) -> dict[str, Any]:
        client = self._get_client()
        try:
            r = client.get_repo(repo_name)
            pr = r.create_pull(title=title, head=head, base=base, body=body)
            return {
                "number": pr.number,
                "title": pr.title,
                "state": pr.state,
                "url": pr.html_url,
                "status": "created",
            }
        except GithubException as e:
            return {"error": str(e)}

    def list_branches(self, repo_name: str) -> list[dict[str, Any]]:
        client = self._get_client()
        try:
            r = client.get_repo(repo_name)
            branches = r.get_branches()
            return [
                {
                    "name": b.name,
                    "commit_sha": b.commit.sha,
                    "protected": b.protected,
                }
                for b in branches
            ]
        except GithubException as e:
            return [{"error": str(e)}]

    def get_readme(self, repo_name: str) -> dict[str, Any]:
        client = self._get_client()
        try:
            r = client.get_repo(repo_name)
            readme = r.get_readme()
            return {
                "name": readme.name,
                "content": readme.decoded_content.decode("utf-8", errors="replace")[:5000],
                "url": readme.html_url,
            }
        except GithubException as e:
            return {"error": str(e)}


github_integration = GitHubIntegration()
