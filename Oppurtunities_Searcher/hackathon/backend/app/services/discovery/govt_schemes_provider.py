"""
Govt Schemes Discovery Provider
Fetches AICTE, NATS, MSME, DST, and other Indian government student schemes.
Falls back to curated fixtures if live APIs are unavailable.
"""
import asyncio
import logging
from typing import List, Dict, Any
import httpx
from app.services.discovery.providers import BaseProvider

logger = logging.getLogger(__name__)

# ── Curated Fixture Data ─────────────────────────────────────────────────────
_GOVT_FIXTURES: List[Dict[str, Any]] = [
    {
        "id": "aicte-intern-2025",
        "title": "AICTE Internship Portal – Summer 2025",
        "organization": "All India Council for Technical Education (AICTE)",
        "description": (
            "AICTE connects engineering students with verified industry internships across India. "
            "Stipend ranges from ₹2,000–₹10,000/month. Open to all students from AICTE-approved colleges. "
            "Easy online application process — no entrance test required."
        ),
        "location": "Pan India / Remote",
        "type": "Internship",
        "deadline": "2025-11-30",
        "url": "https://internship.aicte-india.org",
        "source": "AICTE Portal",
        "skills": ["Engineering", "Technical Skills"],
        "tags": ["govt", "stipend", "internship", "beginner-friendly", "aicte"],
        "priority": "High",
    },
    {
        "id": "aicte-atal-fdp-2025",
        "title": "AICTE-ATAL Online FDP – AI/ML & Emerging Tech",
        "organization": "AICTE ATAL Academy",
        "description": (
            "Free 5-day online Faculty Development Programmes open to students too. "
            "Topics: AI, ML, Blockchain, Cybersecurity, IoT. Get a free certificate from AICTE on completion. "
            "No prior experience needed."
        ),
        "location": "Online",
        "type": "Fellowship",
        "deadline": "2025-12-31",
        "url": "https://atal.aicte-india.org",
        "source": "AICTE ATAL Academy",
        "skills": ["Any"],
        "tags": ["free", "certificate", "online", "govt", "beginner-friendly", "aicte"],
        "priority": "Medium",
    },
    {
        "id": "nats-apprenticeship-2025",
        "title": "NATS National Apprenticeship Training Scheme 2025",
        "organization": "National Apprenticeship Training Scheme (NATS) – Govt of India",
        "description": (
            "Govt-backed apprenticeship for engineering students. Stipend of ₹7,000–₹12,000/month "
            "funded by Central Govt. 1-year real industry exposure at top PSUs and private companies. "
            "Direct application — no entrance test. One of the highest ROI government schemes for students."
        ),
        "location": "Pan India",
        "type": "Internship",
        "deadline": "2025-12-31",
        "url": "https://nats.edu.in",
        "source": "NATS Portal",
        "skills": ["Engineering", "Technical Skills"],
        "tags": ["govt", "stipend", "apprenticeship", "nats", "funding", "high-reward"],
        "priority": "High",
    },
    {
        "id": "msme-internship-2025",
        "title": "MSME Technology Internship Scheme – Summer 2025",
        "organization": "Ministry of MSME, Govt of India",
        "description": (
            "45–90 day internships at MSMEs across India. Government-supported stipend. "
            "Open to 2nd year and above engineering students. Gain real industry exposure in "
            "manufacturing, tech, and business operations sectors."
        ),
        "location": "Pan India",
        "type": "Internship",
        "deadline": "2025-11-15",
        "url": "https://msme.gov.in",
        "source": "MSME Ministry Portal",
        "skills": ["Engineering", "Management", "Technical Skills"],
        "tags": ["govt", "stipend", "msme", "beginner-friendly", "internship"],
        "priority": "Medium",
    },
    {
        "id": "dst-inspire-she-2025",
        "title": "DST INSPIRE Scholarship for Higher Education (SHE)",
        "organization": "Department of Science & Technology (DST), Govt of India",
        "description": (
            "₹80,000/year scholarship for top-performing students pursuing engineering or basic sciences. "
            "No competitive exam — based on board marks. Application is fully online and straightforward. "
            "Renewable annually on maintaining academic performance."
        ),
        "location": "Pan India",
        "type": "Scholarship",
        "deadline": "2025-10-31",
        "url": "https://online-inspire.gov.in",
        "source": "DST INSPIRE Portal",
        "skills": ["Academic Excellence"],
        "tags": ["scholarship", "govt", "funding", "money", "dst", "high-reward"],
        "priority": "High",
    },
    {
        "id": "sih-2025",
        "title": "Smart India Hackathon 2025",
        "organization": "Ministry of Education – Innovation Cell (MIC)",
        "description": (
            "India's largest hackathon — teams of 6 solve real problems from Govt ministries and industries. "
            "Winner teams get ₹1 lakh prize and recognition from Govt of India. "
            "Internal college rounds select teams. Beginner-friendly with mentoring available."
        ),
        "location": "Pan India (College + National Round)",
        "type": "Hackathon",
        "deadline": "2025-10-15",
        "url": "https://www.sih.gov.in",
        "source": "Smart India Hackathon",
        "skills": ["Problem Solving", "Teamwork", "Innovation", "Any Domain"],
        "tags": ["hackathon", "govt", "prize", "team", "beginner-friendly", "sih"],
        "priority": "High",
    },
    {
        "id": "pmrf-2025",
        "title": "PM Research Fellowship (PMRF) – 2025 Cycle",
        "organization": "Ministry of Education, Govt of India",
        "description": (
            "Premium research fellowship for final-year UG/PG students seeking PhD at IITs/IISc. "
            "Stipend: ₹70,000–₹80,000/month. Covers tuition + research grant. "
            "Ideal for students with strong CGPA (≥8.0) interested in research careers."
        ),
        "location": "IITs / IISc",
        "type": "Fellowship",
        "deadline": "2025-12-15",
        "url": "https://www.pmrf.in",
        "source": "PM Research Fellowship Portal",
        "skills": ["Research", "Academic Excellence"],
        "tags": ["fellowship", "govt", "stipend", "research", "funding", "pmrf"],
        "priority": "Medium",
    },
    {
        "id": "toycathon-2025",
        "title": "Toycathon 2025 – Govt Innovation Challenge",
        "organization": "Ministry of Education + AICTE",
        "description": (
            "National innovation challenge to design indigenous toys and games. "
            "Open to students from all disciplines. Prizes up to ₹50,000. "
            "Very beginner-friendly — no coding required for most categories."
        ),
        "location": "Online",
        "type": "Hackathon",
        "deadline": "2025-11-01",
        "url": "https://toycathon.aicte-india.org",
        "source": "AICTE Toycathon",
        "skills": ["Creativity", "Design", "Innovation"],
        "tags": ["hackathon", "govt", "prize", "beginner-friendly", "non-tech", "aicte"],
        "priority": "Medium",
    },
]


class GovtSchemesProvider(BaseProvider):
    """
    Provides curated government and AICTE/NATS scheme opportunities.
    Attempts live AICTE API first; falls back to fixture data.
    """

    def __init__(self):
        super().__init__("GovtSchemes")

    async def _fetch_impl(self) -> List[Dict[str, Any]]:
        # Try AICTE live API (best-effort, 5s timeout)
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(
                    "https://internship.aicte-india.org/api/internships",
                    headers={"Accept": "application/json"}
                )
                if resp.status_code == 200:
                    data = resp.json()
                    if isinstance(data, list) and len(data) > 0:
                        logger.info(f"GovtSchemes: fetched {len(data)} live AICTE internships")
                        return data + _GOVT_FIXTURES  # merge live + curated
        except Exception as e:
            logger.debug(f"GovtSchemes live fetch skipped: {e}")

        # Fallback: return curated fixtures
        await asyncio.sleep(0.1)
        return _GOVT_FIXTURES

    def _normalize(self, raw: Any) -> Dict[str, Any]:
        return {
            "id": str(raw.get("id", "")),
            "title": raw.get("title", "Unknown"),
            "organization": raw.get("organization", "Govt of India"),
            "description": raw.get("description", ""),
            "location": raw.get("location", "Pan India"),
            "type": raw.get("type", "Scholarship"),
            "deadline": raw.get("deadline", ""),
            "url": raw.get("url", ""),
            "source": raw.get("source", "Govt Portal"),
            "skills": raw.get("skills", []),
            "tags": raw.get("tags", []),
            "priority": raw.get("priority", "Medium"),
        }
