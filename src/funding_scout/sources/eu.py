"""EU Funding & Tenders Portal source."""

from __future__ import annotations

import json
import re

import requests
from loguru import logger

from funding_scout.sources.base import FundingCall, FundingSource

API_URL = "https://api.tech.ec.europa.eu/search-api/prod/rest/search"
TOPIC_DETAILS_URL = (
    "https://ec.europa.eu/info/funding-tenders/opportunities/data/topicDetails/{}.json"
)
STATUS = {"31094501": "forthcoming", "31094502": "open"}

DEFAULT_SEARCH_TERMS = [
    # road traffic monitoring
    "road traffic",
    "traffic management",
    "intelligent transport systems",
    "connected and automated mobility",
    "road safety",
    "urban mobility",
    "transport infrastructure monitoring",
    # disaster management with remote sensing
    "flood",
    "wildfire",
    "disaster resilience",
    "earth observation",
    "copernicus",
]


def _first(metadata: dict, key: str) -> str | None:
    """The API returns lists; take the first value."""
    value = metadata.get(key)
    return value[0] if value else None


def _clean_html(text: str | None) -> str | None:
    if not text:
        return None
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


class EUSource(FundingSource):
    name = "eu_portal"

    def __init__(self, search_terms: list[str] | None = None, page_size: int = 20) -> None:
        self.search_terms = search_terms or DEFAULT_SEARCH_TERMS
        self.page_size = page_size

    def _search(self, text: str) -> list[dict]:
        """Open and forthcoming grant calls that match a search text."""
        query = {
            "bool": {
                "must": [
                    {"terms": {"type": ["1", "2"]}},  # grants only
                    {"terms": {"status": list(STATUS)}},  # forthcoming, open
                ]
            }
        }
        response = requests.post(
            API_URL,
            params={"apiKey": "SEDIA", "text": text, "pageSize": self.page_size, "pageNumber": 1},
            files={
                "query": ("blob", json.dumps(query), "application/json"),
                "languages": ("blob", json.dumps(["en"]), "application/json"),
            },
            timeout=30,
        )
        response.raise_for_status()
        return response.json().get("results", [])

    @staticmethod
    def _fetch_description(call_id: str) -> str | None:
        """Full call text (expected outcome, scope) from the topic details page."""
        response = requests.get(TOPIC_DETAILS_URL.format(call_id.lower()), timeout=30)
        if not response.ok:
            return None
        return response.json().get("TopicDetails", {}).get("description")

    def fetch(self) -> list[FundingCall]:
        calls: dict[str, FundingCall] = {}
        for term in self.search_terms:
            results = self._search(term)
            logger.info(f"'{term}': {len(results)} results")
            for result in results:
                m = result.get("metadata", {})
                call_id = _first(m, "identifier")
                title = _first(m, "title")
                if not call_id or not title or call_id in calls:
                    continue  # skip incomplete rows and duplicates
                deadline_raw = _first(m, "deadlineDate")
                calls[call_id] = FundingCall(
                    call_id=call_id,
                    title=title,
                    source=self.name,
                    deadline=deadline_raw[:10] if deadline_raw else None,
                    status=STATUS.get(_first(m, "status") or "", "other"),
                    url=result.get("url"),
                    search_term=term,
                )

        for call in calls.values():
            call.description = _clean_html(self._fetch_description(call.call_id))

        logger.info(f"{len(calls)} unique EU calls")
        return list(calls.values())
