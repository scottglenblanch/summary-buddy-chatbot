"""
Simple same-domain documentation crawler.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Set
from urllib.parse import urldefrag, urljoin, urlparse

import httpx
from bs4 import BeautifulSoup


@dataclass
class CrawlPage:
    """A crawled HTML page."""

    url: str
    html: str


class WebCrawler:
    """Crawl HTML pages within a single domain."""

    def __init__(self, timeout_seconds: float = 12.0):
        self.timeout_seconds = timeout_seconds

    @staticmethod
    def _normalize_url(raw_url: str) -> str:
        normalized, _ = urldefrag(raw_url.strip())
        return normalized

    @staticmethod
    def _is_http_url(raw_url: str) -> bool:
        parsed = urlparse(raw_url)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)

    @staticmethod
    def _same_domain(root_netloc: str, candidate_url: str) -> bool:
        return urlparse(candidate_url).netloc == root_netloc

    def _extract_links(self, base_url: str, html: str, root_netloc: str) -> List[str]:
        soup = BeautifulSoup(html, "html.parser")
        links: List[str] = []

        for anchor in soup.find_all("a", href=True):
            href = anchor.get("href", "").strip()
            if not href:
                continue

            absolute = self._normalize_url(urljoin(base_url, href))
            if not self._is_http_url(absolute):
                continue
            if not self._same_domain(root_netloc, absolute):
                continue

            links.append(absolute)

        return links

    def crawl(self, root_url: str, max_pages: int = 50) -> List[Dict[str, str]]:
        """
        Crawl up to ``max_pages`` HTML pages under the same domain as ``root_url``.

        Returns a list of dictionaries with ``url`` and ``html``.
        """
        normalized_root = self._normalize_url(root_url)
        if not self._is_http_url(normalized_root):
            raise ValueError("URL must be a valid http(s) URL")

        max_pages = max(1, min(int(max_pages or 50), 50))
        root_netloc = urlparse(normalized_root).netloc

        pages: List[CrawlPage] = []
        queue = deque([normalized_root])
        seen: Set[str] = set()

        headers = {
            "User-Agent": "SummaryBuddyCrawler/1.0 (+https://summary-buddy.local)",
            "Accept": "text/html,application/xhtml+xml",
        }

        with httpx.Client(
            timeout=self.timeout_seconds,
            headers=headers,
            follow_redirects=True,
        ) as client:
            while queue and len(pages) < max_pages:
                current = queue.popleft()
                current = self._normalize_url(current)

                if current in seen:
                    continue
                seen.add(current)

                if not self._same_domain(root_netloc, current):
                    continue

                try:
                    response = client.get(current)
                except Exception:
                    continue

                if response.status_code >= 400:
                    continue

                content_type = (response.headers.get("content-type") or "").lower()
                if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
                    continue

                html = response.text
                pages.append(CrawlPage(url=current, html=html))

                for link in self._extract_links(current, html, root_netloc):
                    if link not in seen:
                        queue.append(link)

        return [{"url": page.url, "html": page.html} for page in pages]
