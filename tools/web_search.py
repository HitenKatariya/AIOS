"""
tools/web_search.py — Real-time web search tools for AI OS agents.

Provides:
  - arxiv_search()        -> Live arXiv papers (no API key needed)
  - semantic_search()     -> Semantic Scholar papers (no API key needed)
  - duckduckgo_search()   -> General web search via DuckDuckGo (with retry)
  - job_search()          -> Internship/job listings (Internshala, LinkedIn, etc.)
  - smart_research()      -> Unified router for all query types
"""
import asyncio
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Any
from urllib.parse import quote_plus

import httpx

_CLIENT = httpx.AsyncClient(
    follow_redirects=True,
    timeout=25,
    headers={
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    },
)

# ─── Helper: detect query type ───────────────────────────────────────────────

def _extract_year(text: str) -> int | None:
    match = re.search(r"\b(20[0-9]{2})\b", text)
    return int(match.group(1)) if match else None


def _is_paper_query(text: str) -> bool:
    paper_kw = [
        "paper", "papers", "research", "arxiv", "journal", "publish", "published",
        "study", "survey", "review", "conference", "proceedings",
        "NeurIPS", "ICML", "ICLR", "AAAI", "ACL", "CVPR", "list of"
    ]
    t = text.lower()
    return any(k.lower() in t for k in paper_kw)


def _is_job_query(text: str) -> bool:
    job_kw = [
        "internship", "intern", "job", "jobs", "hiring", "opening", "openings",
        "vacancy", "vacancies", "career", "placement", "fresher", "freshers",
        "work", "employment", "recruit", "recruiter", "apply", "application",
        "stipend", "full time", "part time", "remote job", "wfh"
    ]
    t = text.lower()
    return any(k in t for k in job_kw)


def _extract_location(text: str) -> str:
    """Try to extract a city/location from the query."""
    # Common Indian cities + general location patterns
    cities = [
        "surat", "ahmedabad", "mumbai", "pune", "bangalore", "bengaluru",
        "hyderabad", "chennai", "delhi", "kolkata", "noida", "gurgaon",
        "indore", "jaipur", "bhopal", "nagpur", "vadodara", "rajkot",
        "remote", "work from home", "wfh", "online"
    ]
    t = text.lower()
    for city in cities:
        if city in t:
            return city.title()
    return ""


# ─── arXiv Search ────────────────────────────────────────────────────────────

ARXIV_CATS = {
    "ai": "cs.AI", "ml": "cs.LG", "nlp": "cs.CL", "cv": "cs.CV",
    "robotics": "cs.RO", "data science": "cs.LG", "deep learning": "cs.LG",
    "reinforcement learning": "cs.LG", "neural": "cs.NE",
    "aiml": "cs.AI", "machine learning": "cs.LG",
}
ARXIV_NS = "http://www.w3.org/2005/Atom"


def _build_arxiv_query(topic: str, year: int | None = None) -> str:
    cat_filter = ""
    for kw, cat in ARXIV_CATS.items():
        if kw in topic.lower():
            cat_filter = f" AND cat:{cat}"
            break
    date_filter = ""
    if year:
        date_filter = f" AND submittedDate:[{year}0101 TO {year}1231]"
    clean = re.sub(r"\b(20\d{2})\b", "", topic).strip()
    query_term = f"all:{clean.replace(' ', '+')}"
    return f"{query_term}{cat_filter}{date_filter}"


async def arxiv_search(
    query: str,
    max_results: int = 10,
    year: int | None = None,
    sort_by: str = "submittedDate",
) -> list[dict[str, Any]]:
    built = _build_arxiv_query(query, year)
    url = (
        f"https://export.arxiv.org/api/query"
        f"?search_query={built}"
        f"&start=0&max_results={max_results}"
        f"&sortBy={sort_by}&sortOrder=descending"
    )
    try:
        resp = await _CLIENT.get(url)
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
        papers = []
        for entry in root.findall(f"{{{ARXIV_NS}}}entry"):
            arxiv_id_raw = (entry.findtext(f"{{{ARXIV_NS}}}id") or "").strip()
            arxiv_id = re.search(r"abs/(.+?)(?:v\d+)?$", arxiv_id_raw)
            abs_url = f"https://arxiv.org/abs/{arxiv_id.group(1)}" if arxiv_id else arxiv_id_raw
            authors = [
                (a.findtext(f"{{{ARXIV_NS}}}name") or "")
                for a in entry.findall(f"{{{ARXIV_NS}}}author")
            ]
            date_raw = entry.findtext(f"{{{ARXIV_NS}}}published") or ""
            papers.append({
                "title":    (entry.findtext(f"{{{ARXIV_NS}}}title") or "").strip().replace("\n", " "),
                "authors":  authors[:4],
                "abstract": (entry.findtext(f"{{{ARXIV_NS}}}summary") or "").strip()[:400],
                "url":      abs_url,
                "pdf_url":  abs_url.replace("abs/", "pdf/") + ".pdf",
                "date":     date_raw[:10] if date_raw else "unknown",
                "source":   "arXiv",
            })
        return papers
    except Exception as exc:
        return [{"error": str(exc), "source": "arXiv"}]


# ─── Semantic Scholar Search ──────────────────────────────────────────────────

async def semantic_scholar_search(
    query: str, max_results: int = 10, year: str | None = None
) -> list[dict[str, Any]]:
    params: dict[str, Any] = {
        "query": query,
        "fields": "title,authors,year,publicationDate,externalIds,abstract",
        "limit": max_results,
    }
    if year:
        params["year"] = year
    try:
        resp = await _CLIENT.get(
            "https://api.semanticscholar.org/graph/v1/paper/search", params=params
        )
        resp.raise_for_status()
        data = resp.json()
        papers = []
        for p in data.get("data", []):
            eids = p.get("externalIds") or {}
            arxiv_id = eids.get("ArXiv")
            doi = eids.get("DOI")
            paper_url = (
                f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id
                else f"https://doi.org/{doi}" if doi
                else "https://www.semanticscholar.org"
            )
            papers.append({
                "title":   p.get("title", "Unknown"),
                "authors": [a.get("name", "") for a in (p.get("authors") or [])][:4],
                "abstract":(p.get("abstract") or "")[:400],
                "year":    p.get("year"),
                "date":    p.get("publicationDate") or str(p.get("year", "")),
                "url":     paper_url,
                "source":  "Semantic Scholar",
            })
        return papers
    except Exception as exc:
        return [{"error": str(exc), "source": "Semantic Scholar"}]


# ─── DuckDuckGo Search (with retry + backoff) ─────────────────────────────────

async def duckduckgo_search(query: str, max_results: int = 8) -> list[dict[str, Any]]:
    """DuckDuckGo with exponential backoff to handle rate limits."""
    for attempt in range(3):
        try:
            from duckduckgo_search import DDGS
            if attempt > 0:
                await asyncio.sleep(2 ** attempt)  # 2s, 4s backoff

            results = await asyncio.to_thread(
                lambda: list(DDGS().text(query, max_results=max_results))
            )
            if results:
                return [
                    {
                        "title":   r.get("title", ""),
                        "url":     r.get("href", ""),
                        "snippet": r.get("body", "")[:400],
                        "source":  "DuckDuckGo",
                    }
                    for r in results
                ]
        except Exception as exc:
            if attempt == 2:
                return [{"error": str(exc), "source": "DuckDuckGo"}]
    return [{"error": "No results", "source": "DuckDuckGo"}]


# ─── Internshala / Job Search ─────────────────────────────────────────────────

async def _scrape_internshala(keyword: str, location: str = "", max_results: int = 10) -> list[dict]:
    """
    Fetch internship listings from Internshala via their public API.
    No API key needed — uses the same endpoint the website uses.
    """
    try:
        # Internshala search endpoint
        loc_slug = location.lower().replace(" ", "-") if location else ""
        kw_slug  = keyword.lower().replace(" ", "-")

        # Try the public search endpoint
        search_url = f"https://internshala.com/internships/{kw_slug}-internship"
        if loc_slug and loc_slug not in ["remote", "online", "wfh", "work-from-home"]:
            search_url = f"https://internshala.com/internships/{kw_slug}-internship-in-{loc_slug}"
        elif loc_slug in ["remote", "online", "wfh", "work-from-home"]:
            search_url = f"https://internshala.com/internships/work-from-home-{kw_slug}-internship"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "en-IN,en;q=0.9",
            "Referer": "https://internshala.com/",
        }
        resp = await _CLIENT.get(search_url, headers=headers, timeout=6)

        if resp.status_code == 200:
            html = resp.text
            # Extract internship listings from HTML using regex
            listings = []

            # Match internship cards
            titles   = re.findall(r'class="job-internship-name"[^>]*>\s*<[^>]+>\s*([^<]+)', html)
            companies = re.findall(r'class="company-name"[^>]*>\s*([^<]+)', html)
            stipends  = re.findall(r'class="stipend"[^>]*>\s*([^<\n]+)', html)
            durations = re.findall(r'class="status-li"[^>]*>\s*([^<]+)', html)
            # Extract job URLs
            links = re.findall(r'href="(/internships/detail/[^"]+)"', html)

            for i in range(min(max_results, len(titles))):
                title   = titles[i].strip()   if i < len(titles)   else "Internship"
                company = companies[i].strip() if i < len(companies) else "Company"
                stipend = stipends[i].strip()  if i < len(stipends)  else "Unpaid/Not specified"
                link    = f"https://internshala.com{links[i]}" if i < len(links) else search_url

                listings.append({
                    "title":    title,
                    "company":  company,
                    "stipend":  stipend,
                    "location": location or "Multiple",
                    "url":      link,
                    "source":   "Internshala",
                })

            if listings:
                return listings

        # Return the search URL even if scraping didn't parse listings
        return [{
            "title":    f"{keyword.title()} Internships" + (f" in {location}" if location else ""),
            "company":  "Multiple companies",
            "stipend":  "Various",
            "location": location or "India",
            "url":      search_url,
            "source":   "Internshala",
            "note":     "Click link to see full listings"
        }]

    except Exception as exc:
        return [{"error": str(exc), "source": "Internshala"}]


async def _internshala_via_ddg(keyword: str, location: str = "", max_results: int = 3) -> list[dict]:
    """Use DuckDuckGo to find Internshala / LinkedIn / Indeed job listings."""
    loc_part = f" {location}" if location else " india"
    sites = "site:internshala.com OR site:linkedin.com/jobs OR site:indeed.co.in OR site:naukri.com"
    q = f"{keyword} internship{loc_part} 2024 2025 {sites}"

    results = await duckduckgo_search(q, max_results=max_results)
    jobs = []
    for r in results:
        if "error" not in r:
            jobs.append({
                "title":   r["title"],
                "url":     r["url"],
                "snippet": r["snippet"],
                "source":  "Job Portal",
            })
    return jobs


async def job_search(query: str, max_results: int = 8) -> list[dict[str, Any]]:
    """
    Main job/internship search function.
    Scrapes Internshala directly (fast, no API key needed).
    """
    location = _extract_location(query)
    domain_kw = [
        "python", "machine learning", "ml", "ai", "aiml", "data science",
        "web development", "react", "node", "java", "android", "flutter",
        "marketing", "content", "hr", "finance", "mern", "full stack",
        "backend", "frontend", "devops", "cloud", "cybersecurity",
        "graphic design", "ui ux",
    ]
    t = query.lower()
    domain = next((k for k in domain_kw if k in t), "")

    internshala_kw = domain if domain else "engineering"
    results = await _scrape_internshala(internshala_kw, location, max_results)
    return [r for r in results if "error" not in r] or [
        {"error": "No listings scraped", "source": "job_search"}
    ]


# ─── Smart Research Router ────────────────────────────────────────────────────

async def smart_research(query: str, max_results: int = 8) -> str:
    """
    Route query to the best real-time source and return a formatted
    markdown string ready to inject into LLM context.
    """
    now = datetime.now(timezone.utc).strftime("%d %B %Y, %H:%M UTC")
    year = _extract_year(query)
    results_text = [f"> **Live data fetched: {now}**\n"]

    # ── Jobs / Internships ────────────────────────────────────────────────────
    if _is_job_query(query):
        location = _extract_location(query)
        loc_label = f" in {location}" if location else ""
        results_text.append(f"## Live Internship & Job Listings{loc_label}\n")

        jobs = await job_search(query, max_results=max_results)
        if jobs and "error" not in jobs[0]:
            # Group by source
            internshala = [j for j in jobs if j.get("source") == "Internshala"]
            portals     = [j for j in jobs if j.get("source") == "Job Portal"]

            if internshala:
                results_text.append("### Internshala Listings\n")
                for i, j in enumerate(internshala, 1):
                    results_text.append(
                        f"{i}. **[{j['title']}]({j['url']})**\n"
                        f"   - Company: {j.get('company', 'N/A')}\n"
                        f"   - Location: {j.get('location', 'N/A')}\n"
                        f"   - Stipend: {j.get('stipend', 'N/A')}\n"
                        + (f"   - {j['note']}\n" if j.get('note') else "")
                    )

            if portals:
                results_text.append("\n### Other Job Portals (LinkedIn, Indeed, Naukri)\n")
                for i, j in enumerate(portals, 1):
                    results_text.append(
                        f"{i}. **[{j['title']}]({j['url']})**\n"
                        f"   {j.get('snippet', '')[:200]}\n"
                    )

            # Always add direct search links
            domain = ""
            domain_kw = ["python", "ml", "ai", "aiml", "data science", "web", "react", "java"]
            for k in domain_kw:
                if k in query.lower():
                    domain = k.replace(" ", "-")
                    break
            location_slug = location.lower().replace(" ", "-") if location else ""
            kw_slug = (domain or "engineering")

            internshala_url = f"https://internshala.com/internships/{kw_slug}-internship"
            if location_slug:
                internshala_url += f"-in-{location_slug}"
            linkedin_url = f"https://www.linkedin.com/jobs/search/?keywords={quote_plus(query)}&location={quote_plus(location or 'India')}"
            naukri_url   = f"https://www.naukri.com/{kw_slug}-internship-jobs-in-{location_slug or 'india'}"

            results_text.append(f"\n### Quick Apply Links\n")
            results_text.append(f"- **Internshala**: [{internshala_url}]({internshala_url})\n")
            results_text.append(f"- **LinkedIn Jobs**: [{linkedin_url}]({linkedin_url})\n")
            results_text.append(f"- **Naukri**: [{naukri_url}]({naukri_url})\n")
        else:
            results_text.append("_Could not fetch live listings — see direct links below._\n")

        return "\n".join(results_text)

    # ── Research Papers ───────────────────────────────────────────────────────
    if _is_paper_query(query):
        results_text.append(f"## Live Research Papers\n")
        arxiv_results = await arxiv_search(query, max_results=max_results, year=year)
        if arxiv_results and "error" not in arxiv_results[0]:
            results_text.append(f"### arXiv Papers ({len(arxiv_results)} results)\n")
            for i, p in enumerate(arxiv_results, 1):
                date = p.get("date", "")[:7]
                authors_str = ", ".join(p.get("authors", []))
                results_text.append(
                    f"{i}. **[{p['title']}]({p['url']})**\n"
                    f"   - Authors: {authors_str or 'N/A'}  |  Published: {date}\n"
                    f"   - {p.get('abstract', '')[:200]}...\n"
                    f"   - PDF: {p['url'].replace('abs','pdf')}.pdf\n"
                )
        year_filter = str(year) if year else None
        ss = await semantic_scholar_search(query, max_results=5, year=year_filter)
        if ss and "error" not in ss[0]:
            results_text.append("\n### Semantic Scholar\n")
            for i, p in enumerate(ss, 1):
                results_text.append(
                    f"{i}. **[{p['title']}]({p['url']})** ({p.get('date','')[:7]})\n"
                    f"   {p.get('abstract','')[:180]}...\n"
                )
        return "\n".join(results_text)

    # ── General Web Search ────────────────────────────────────────────────────
    results_text.append("## Live Web Search Results\n")
    web = await duckduckgo_search(query, max_results=max_results)
    if web and "error" not in web[0]:
        for i, r in enumerate(web, 1):
            results_text.append(
                f"{i}. **[{r['title']}]({r['url']})**\n"
                f"   {r.get('snippet', '')}\n"
            )
    else:
        results_text.append("_Web search temporarily unavailable. Please try again._\n")

    return "\n".join(results_text)
