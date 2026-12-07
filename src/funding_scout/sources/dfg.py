"""DFG (German Research Foundation) source: RSS feed plus detail pages."""

from __future__ import annotations

import re
import time
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup
from loguru import logger

from funding_scout.sources.base import FundingCall, FundingSource

FEED_URL = "https://www.dfg.de/service/rss/de/323556/feed.rss"
HEADERS = {"User-Agent": "Mozilla/5.0"}


def _parse_feed(xml_bytes: bytes) -> list[tuple[str, str]]:
    """Return (title, link) for every item in the RSS feed."""
    items = []
    for item in ET.fromstring(xml_bytes).findall("./channel/item"):
        title = item.findtext("title")
        link = item.findtext("link")
        if title and link:
            items.append((title.strip(), link.strip()))
    return items


def _extract_text(html: str) -> str | None:
    """Keep only the main content: no menus, footer or cookie banner."""
    main = BeautifulSoup(html, "html.parser").find("main", id="main-content")
    if main is None:
        return None
    text = re.sub(r"\s+", " ", main.get_text(" ", strip=True)).strip()
    return text or None


class DFGSource(FundingSource):
    name = "dfg"

    def __init__(self, feed_url: str = FEED_URL, max_items: int | None = None) -> None:
        self.feed_url = feed_url
        self.max_items = max_items

    def fetch(self) -> list[FundingCall]:
        response = requests.get(self.feed_url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        items = _parse_feed(response.content)[: self.max_items]
        logger.info(f"DFG feed: {len(items)} items")

        calls = []
        for title, link in items:
            page = requests.get(link, headers=HEADERS, timeout=30)
            if not page.ok:
                logger.warning(f"Skipping {link}: HTTP {page.status_code}")
                continue
            calls.append(
                FundingCall(
                    call_id="dfg-" + link.rstrip("/").split("/")[-1],
                    title=title,
                    source=self.name,
                    description=_extract_text(page.text),
                    url=link,
                    language="de",  # default; some pages are English
                )
            )
            time.sleep(0.5)  # be polite to the DFG server

        logger.info(f"{len(calls)} DFG calls")
        return calls
