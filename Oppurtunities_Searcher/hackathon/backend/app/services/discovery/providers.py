import abc
from typing import List, Dict, Any
import json
import os
import asyncio
import logging
import httpx
import feedparser
from datetime import datetime

logger = logging.getLogger(__name__)

class BaseProvider(abc.ABC):
    def __init__(self, name: str):
        self.name = name

    async def fetch_opportunities(self) -> List[Dict[str, Any]]:
        for attempt in range(2): # 1 retry max (total 2 attempts)
            try:
                # Add a global 10-second timeout to any fetch
                results = await asyncio.wait_for(self._fetch_impl(), timeout=10.0)
                
                normalized = []
                for res in results:
                    norm = self._normalize(res)
                    # Add required metadata
                    norm["provider"] = self.name
                    norm["last_updated"] = datetime.now().isoformat()
                    normalized.append(norm)
                return normalized
            except Exception as e:
                logger.warning(f"{self.name} attempt {attempt + 1} failed: {e}")
                if attempt == 1:
                    logger.error(f"{self.name} exhausted retries. Returning [].")
                    return []
        return []

    @abc.abstractmethod
    async def _fetch_impl(self) -> List[Dict[str, Any]]:
        pass

    @abc.abstractmethod
    def _normalize(self, raw: Any) -> Dict[str, Any]:
        """Normalize raw data into the standard schema."""
        pass


class OfflineFixtureProvider(BaseProvider):
    def __init__(self, fixture_path: str = None):
        super().__init__("OfflineFixture")
        if fixture_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            self.fixture_path = os.path.join(base_dir, "fixtures", "opportunities.json")
        else:
            self.fixture_path = fixture_path

    async def _fetch_impl(self) -> List[Dict[str, Any]]:
        await asyncio.sleep(0.5)
        with open(self.fixture_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _normalize(self, raw: Any) -> Dict[str, Any]:
        return {
            "id": str(raw.get("id", "")),
            "title": raw.get("title", "Unknown"),
            "organization": raw.get("organization", "Unknown"),
            "description": raw.get("description", ""),
            "location": raw.get("location", "Remote"),
            "type": raw.get("type", "Internship"),
            "deadline": raw.get("deadline", ""),
            "url": raw.get("url", ""),
            "source": raw.get("source", "Offline Fixture"),
            "skills": raw.get("skills", []),
            "tags": raw.get("tags", [])
        }


class RemoteJSONProvider(BaseProvider):
    def __init__(self, url: str):
        super().__init__("RemoteJSON")
        self.url = url

    async def _fetch_impl(self) -> List[Dict[str, Any]]:
        async with httpx.AsyncClient() as client:
            resp = await client.get(self.url, follow_redirects=True)
            resp.raise_for_status()
            return resp.json()

    def _normalize(self, raw: Any) -> Dict[str, Any]:
        return {
            "id": str(raw.get("id", str(hash(raw.get("title", ""))))),
            "title": raw.get("title", "Unknown"),
            "organization": raw.get("organization", "Unknown"),
            "description": raw.get("description", ""),
            "location": raw.get("location", "Remote"),
            "type": raw.get("type", "Internship"),
            "deadline": raw.get("deadline", ""),
            "url": raw.get("url", ""),
            "source": "Remote JSON",
            "skills": raw.get("skills", []),
            "tags": raw.get("tags", [])
        }


class RSSProvider(BaseProvider):
    def __init__(self, feed_url: str):
        super().__init__("RSS")
        self.feed_url = feed_url

    async def _fetch_impl(self) -> List[Dict[str, Any]]:
        # feedparser is synchronous, but fast enough for network I/O if we offload it
        def fetch_sync():
            return feedparser.parse(self.feed_url)
        
        loop = asyncio.get_event_loop()
        feed = await loop.run_in_executor(None, fetch_sync)
        return feed.entries

    def _normalize(self, raw: Any) -> Dict[str, Any]:
        return {
            "id": str(raw.get("id", raw.get("link", ""))),
            "title": raw.get("title", "Unknown"),
            "organization": "Unknown (RSS)",
            "description": raw.get("summary", ""),
            "location": "Remote",
            "type": "Hackathon/Event",
            "deadline": "2027-12-31", # placeholder
            "url": raw.get("link", ""),
            "source": self.feed_url,
            "skills": [],
            "tags": []
        }


class DevpostProvider(BaseProvider):
    def __init__(self):
        super().__init__("Devpost")

    async def _fetch_impl(self) -> List[Dict[str, Any]]:
        # Using Devpost JSON endpoint
        async with httpx.AsyncClient() as client:
            resp = await client.get("https://devpost.com/api/hackathons")
            resp.raise_for_status()
            data = resp.json()
            return data.get("hackathons", [])

    def _normalize(self, raw: Any) -> Dict[str, Any]:
        return {
            "id": str(raw.get("id", raw.get("url", ""))),
            "title": raw.get("title", "Unknown"),
            "organization": raw.get("organization_name", "Devpost"),
            "description": raw.get("description", ""),
            "location": raw.get("location", "Remote"),
            "type": "Hackathon",
            "deadline": raw.get("submission_period_dates", ""),
            "url": raw.get("url", ""),
            "source": "Devpost",
            "skills": [],
            "tags": raw.get("themes", [])
        }


class GitHubProvider(BaseProvider):
    def __init__(self):
        super().__init__("GitHub")

    async def _fetch_impl(self) -> List[Dict[str, Any]]:
        # GitHub search for topics
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://api.github.com/search/repositories?q=topic:internships+topic:summer-2027",
                headers={"Accept": "application/vnd.github.v3+json"}
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("items", [])

    def _normalize(self, raw: Any) -> Dict[str, Any]:
        return {
            "id": str(raw.get("id", "")),
            "title": raw.get("name", "Unknown Repo"),
            "organization": raw.get("owner", {}).get("login", "Unknown"),
            "description": raw.get("description", ""),
            "location": "Remote",
            "type": "Internship List",
            "deadline": "",
            "url": raw.get("html_url", ""),
            "source": "GitHub",
            "skills": raw.get("language") and [raw.get("language")] or [],
            "tags": raw.get("topics", [])
        }


class UnstopProvider(BaseProvider):
    """Fetches hackathons/competitions from Unstop."""
    def __init__(self):
        super().__init__("Unstop")

    async def _fetch_impl(self) -> List[Dict[str, Any]]:
        async with httpx.AsyncClient(timeout=9.0) as client:
            resp = await client.get(
                "https://unstop.com/api/public/opportunity/search-result",
                params={"opportunity": "hackathon,competition,internship", "per_page": 20, "page": 1},
                headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"}
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("data", {}).get("data", [])

    def _normalize(self, raw: Any) -> Dict[str, Any]:
        return {
            "id": str(raw.get("id", "")),
            "title": raw.get("title", "Unknown"),
            "organization": raw.get("organisation_name", "Unstop"),
            "description": str(raw.get("short_description", ""))[:300],
            "location": "Remote" if raw.get("is_online") else "India",
            "type": raw.get("type", "Competition"),
            "deadline": raw.get("end_date", raw.get("deadLine", "2027-12-31")),
            "url": f"https://unstop.com/{raw.get('public_url', '')}",
            "source": "Unstop",
            "skills": [],
            "tags": ["engineering", "student", raw.get("type", "competition")]
        }


class HackerEarthProvider(BaseProvider):
    """Fetches coding challenges from HackerEarth via RSS."""
    def __init__(self):
        super().__init__("HackerEarth")

    async def _fetch_impl(self) -> List[Dict[str, Any]]:
        def fetch_sync():
            return feedparser.parse("https://www.hackerearth.com/challenges/feeds/")
        loop = asyncio.get_event_loop()
        feed = await loop.run_in_executor(None, fetch_sync)
        return feed.entries

    def _normalize(self, raw: Any) -> Dict[str, Any]:
        return {
            "id": str(raw.get("id", raw.get("link", ""))),
            "title": raw.get("title", "Unknown"),
            "organization": "HackerEarth",
            "description": str(raw.get("summary", ""))[:300],
            "location": "Remote",
            "type": "Hackathon/Challenge",
            "deadline": "2027-12-31",
            "url": raw.get("link", ""),
            "source": "HackerEarth",
            "skills": [],
            "tags": ["hackathon", "coding", "engineering"]
        }
