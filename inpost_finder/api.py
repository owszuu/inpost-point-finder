from __future__ import annotations

import time
from typing import Any, Dict, Generator, Optional

import requests
from requests.exceptions import RequestException

API_BASE = "https://api-global-points.easypack24.net/v1/points"


def fetch_points(
    country: Optional[str] = None,
    province: Optional[str] = None,
    page: int = 1,
    per_page: int = 100,
    max_pages: Optional[int] = 1,
    retry_delay: float = 1.0,
) -> Generator[Dict[str, Any], None, None]:
    """Fetch pages of InPost points from the REST API."""
    session = requests.Session()
    page_number = page
    pages_remaining = max_pages

    while True:
        params = {"page": page_number, "perPage": per_page}
        if country:
            params["country"] = country
        if province:
            params["province"] = province

        try:
            response = session.get(API_BASE, params=params, timeout=20)
            response.raise_for_status()
        except RequestException as exc:
            if retry_delay > 0:
                time.sleep(retry_delay)
                retry_delay = min(retry_delay * 2, 10.0)
                continue
            raise

        payload = response.json()
        items = payload.get("items", [])
        for item in items:
            yield item

        if pages_remaining == 1:
            break
        if pages_remaining is not None:
            pages_remaining -= 1
        page_number += 1
        if page_number > payload.get("total_pages", page_number):
            break
        if not items:
            break
