import asyncio
import logging
from typing import List, Dict, Any, AsyncGenerator, Union
from app.services.discovery.providers import (
    BaseProvider,
    OfflineFixtureProvider,
    GitHubProvider,
    DevpostProvider,
    RSSProvider,
    RemoteJSONProvider
)
from app.services.discovery.govt_schemes_provider import GovtSchemesProvider

logger = logging.getLogger(__name__)

class DiscoveryService:
    def __init__(self):
        # Setup Priority 1
        self.priority_1 = [
            DevpostProvider(),
            RSSProvider("https://devpost.com/hackathons.rss"),
            RemoteJSONProvider("https://raw.githubusercontent.com/Ouckah/Summer2025-Internships/main/README.md"),
            GovtSchemesProvider()
        ]
        
        # Setup Priority 2
        self.priority_2 = [
            GitHubProvider()
        ]
        
        # Priority 3 (Fallback)
        self.fallback = OfflineFixtureProvider()

    async def discover_all(self) -> AsyncGenerator[Union[str, List[Dict[str, Any]]], None]:
        all_opportunities = []
        
        async def run_providers(providers: List[BaseProvider]):
            tasks = []
            for p in providers:
                tasks.append(p.fetch_opportunities())
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for res in results:
                if isinstance(res, list):
                    all_opportunities.extend(res)

        yield "Searching Devpost..."
        yield "Searching RSS feeds..."
        yield "Searching Remote JSON..."
        yield "Searching Govt schemes..."
        await run_providers(self.priority_1)
        
        # Priority 2
        yield "Searching GitHub..."
        await run_providers(self.priority_2)

        yield f"Found {len(all_opportunities)} opportunities"

        # Fallback if empty
        if not all_opportunities:
            logger.warning("All live providers failed or returned 0. Using fallback.")
            yield "Live providers failed. Using Offline Fixture Fallback..."
            all_opportunities = await self.fallback.fetch_opportunities()

        yield "Removing duplicates"

        # Deduplicate using URL, then Title+Org
        unique_opps = {}
        for opp in all_opportunities:
            url = opp.get("url", "").strip()
            title_org = f"{opp.get('title', '')}_{opp.get('organization', '')}".lower()
            
            if url and url not in unique_opps:
                unique_opps[url] = opp
            elif title_org and title_org not in unique_opps:
                unique_opps[title_org] = opp
            elif opp.get("id") and opp.get("id") not in unique_opps:
                unique_opps[opp.get("id")] = opp

        final_list = list(unique_opps.values())
        
        yield "Normalizing"

        logger.info(f"Discovery complete. Collected {len(final_list)} unique opportunities.")
        yield final_list
