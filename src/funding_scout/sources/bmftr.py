"""BMFTR source: a curated CSV of announcement URLs.

The BMFTR search form is blocked by robots.txt, so we do not scrape it.
Single announcement pages are allowed, with a crawl delay.
"""

from __future__ import annotations

import csv
import re
import time
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from loguru import logger

from funding_scout.sources.base import FundingCall, FundingSource

HEADERS = {"User-Agent": "Mozilla/5.0"}
DEFAULT_CRAWL_DELAY = 30
DEFAULT_SEED_FILE = Path(__file__).resolve().parents[3] / "data" / "bmftr_calls.csv"


def _read_seed_file(path: Path) -> list[tuple[str, str | None]]:
    """Return (url, deadline) for every row; the deadline may be empty."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = csv.DictReader(f)
        return [
            (row["url"].strip(), (row.get("deadline") or "").strip() or None)
            for row in rows
            if (row.get("url") or "").strip()
        ]


def _extract_title(soup: BeautifulSoup) -> str | None:
    """First good candidate: meta description, og:title, then <title>."""
    for attrs in ({"name": "description"}, {"property": "og:title"}):
        tag = soup.find("meta", attrs=attrs)
        if tag and tag.get("content", "").strip():
            return re.sub(r"\s+", " ", tag["content"]).strip()
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return None


def _extract_text(soup: BeautifulSoup) -> str | None:
    """Main content without menus, footer or cookie banner."""
    root = soup.find("main") or soup.body
    if root is None:
        return None
    for tag in root(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    for tag in root.select('[class*="cookie"]'):
        tag.decompose()
    text = re.sub(r"\s+", " ", root.get_text(" ", strip=True)).strip()
    return text or None


class BMFTRSource(FundingSource):
    name = "bmftr"

    def __init__(self, seed_file: Path = DEFAULT_SEED_FILE, max_items: int | None = None) -> None:
        self.seed_file = Path(seed_file)
        self.max_items = max_items

    def fetch(self) -> list[FundingCall]:
        rows = _read_seed_file(self.seed_file)[: self.max_items]
        if not rows:
            return []

        parts = urlparse(rows[0][0])
        robots = RobotFileParser()
        robots_response = requests.get(
            f"{parts.scheme}://{parts.netloc}/robots.txt", headers=HEADERS, timeout=30
        )
        robots.parse(robots_response.text.splitlines())
        delay = robots.crawl_delay("*") or DEFAULT_CRAWL_DELAY
        logger.info(f"BMFTR: {len(rows)} URLs, crawl delay {delay}s")

        calls = []
        for index, (url, deadline) in enumerate(rows):
            if not robots.can_fetch("*", url):
                logger.warning(f"Blocked by robots.txt, skipping: {url}")
                continue
            if index > 0:
                time.sleep(delay)  # respect the site's crawl delay
            page = requests.get(url, headers=HEADERS, timeout=30)
            if not page.ok:
                logger.warning(f"Skipping {url}: HTTP {page.status_code}")
                continue
            soup = BeautifulSoup(page.text, "html.parser")
            title = _extract_title(soup)
            if not title:
                logger.warning(f"No title found, skipping: {url}")
                continue
            calls.append(
                FundingCall(
                    call_id="bmftr-" + Path(urlparse(url).path).stem,
                    title=title,
                    source=self.name,
                    description=_extract_text(soup),
                    deadline=deadline,
                    url=url,
                    language="de",
                )
            )

        logger.info(f"{len(calls)} BMFTR calls")
        return calls
