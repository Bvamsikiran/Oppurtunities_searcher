import asyncio
import time
from app.services.discovery.discovery_service import DiscoveryService

async def main():
    service = DiscoveryService()
    start = time.time()
    
    print("Testing DiscoveryService...")
    total_raw = 0
    async for item in service.discover_all():
        if isinstance(item, str):
            print("PROGRESS:", item)
        else:
            final_list = item
            print(f"\nFinal deduplicated count: {len(final_list)}")
            
            # Count by provider
            counts = {}
            for opp in final_list:
                p = opp.get("provider", "Unknown")
                counts[p] = counts.get(p, 0) + 1
            print("Breakdown by provider:", counts)

    print(f"Total time taken: {time.time() - start:.2f}s")

if __name__ == "__main__":
    asyncio.run(main())
