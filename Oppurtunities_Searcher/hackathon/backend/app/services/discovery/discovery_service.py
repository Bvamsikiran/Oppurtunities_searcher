import asyncio
import logging
from typing import List, Dict, Any, AsyncGenerator, Union
from app.services.discovery.providers import (
    BaseProvider,
    OfflineFixtureProvider,
    GitHubProvider,
    DevpostProvider,
    RSSProvider,
    RemoteJSONProvider,
    UnstopProvider,
    HackerEarthProvider,
)
from app.services.discovery.govt_schemes_provider import GovtSchemesProvider

logger = logging.getLogger(__name__)

# Only opportunities matching these keywords pass the domain filter
ENGINEERING_KEYWORDS = {
    "software", "developer", "engineering", "tech", "ai", "ml", "data",
    "python", "java", "web", "app", "cloud", "cyber", "iot", "robotics",
    "open source", "hackathon", "coding", "research", "internship", "fellowship",
    "startup", "stem", "computer", "algorithm", "devops", "blockchain", "api",
    "frontend", "backend", "fullstack", "embedded", "networking", "vlsi",
    "circuit", "signal", "electronics", "mechanic", "cad", "simulation",
    "competition", "grant", "scholarship", "ieee", "acm", "google", "microsoft",
    "amazon", "meta", "github", "unstop", "devpost", "hackerearth"
}

BLOCKED_KEYWORDS = {
    "healthcare", "nursing", "medical", "sales", "insurance", "finance",
    "marketing", "retail", "driver", "delivery", "cleaning", "manual",
    "construction", "trade", "beauty", "fashion", "hospitality"
}


def is_engineering_opportunity(opp: Dict[str, Any]) -> bool:
    text = (
        str(opp.get("title", "")) + " " +
        str(opp.get("description", "")) + " " +
        " ".join(str(t) for t in opp.get("tags", []))
    ).lower()

    if any(kw in text for kw in BLOCKED_KEYWORDS):
        return False
    return any(kw in text for kw in ENGINEERING_KEYWORDS)


class DiscoveryService:
    def __init__(self):
        self.priority_1 = [
            DevpostProvider(),
            UnstopProvider(),
            HackerEarthProvider(),
            RSSProvider("https://devpost.com/hackathons.rss"),
            GovtSchemesProvider()
        ]
        self.priority_2 = [
            GitHubProvider()
        ]
        self.fallback = OfflineFixtureProvider()

    async def discover_all(self) -> AsyncGenerator[Union[str, List[Dict[str, Any]]], None]:
        all_opportunities = []

        async def run_providers(providers: List[BaseProvider]):
            tasks = [p.fetch_opportunities() for p in providers]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for res in results:
                if isinstance(res, list):
                    all_opportunities.extend(res)

        yield "Searching Devpost, Unstop & HackerEarth..."
        await run_providers(self.priority_1)

        yield "Searching GitHub..."
        await run_providers(self.priority_2)

        yield f"Found {len(all_opportunities)} raw opportunities"
        yield "Filtering to engineering domain..."

        # Domain filter: keep only tech/engineering opportunities
        engineering_opps = [o for o in all_opportunities if is_engineering_opportunity(o)]
        logger.info(f"Domain filter: {len(all_opportunities)} → {len(engineering_opps)} engineering opportunities")

        if not engineering_opps:
            logger.warning("All live providers returned 0 engineering results. Using fallback.")
            yield "Using offline fixture fallback..."
            engineering_opps = await self.fallback.fetch_opportunities()

        yield "Removing duplicates"

        unique_opps = {}
        for opp in engineering_opps:
            url = opp.get("url", "").strip()
            title_org = f"{opp.get('title', '')}_{opp.get('organization', '')}".lower()

            if url and url not in unique_opps:
                unique_opps[url] = opp
            elif title_org and title_org not in unique_opps:
                unique_opps[title_org] = opp
            elif opp.get("id") and opp.get("id") not in unique_opps:
                unique_opps[opp.get("id")] = opp

        final_list = list(unique_opps.values())
        logger.info(f"Discovery complete. {len(final_list)} unique engineering opportunities.")
        yield final_list
