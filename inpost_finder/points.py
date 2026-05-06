from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from rich.table import Table

from inpost_finder.geo import haversine_distance


def normalize(value: Optional[str]) -> str:
    return (value or "").strip().lower()


def matches(value: Optional[str], pattern: Optional[str]) -> bool:
    if pattern is None:
        return True
    return normalize(pattern) in normalize(value)


def apply_filters(
    items: Sequence[Dict[str, Any]],
    country: Optional[str] = None,
    province: Optional[str] = None,
    city: Optional[str] = None,
    status: Optional[str] = None,
    functions: Optional[List[str]] = None,
    open_247: bool = False,
    easy_access: bool = False,
    location_category: Optional[str] = None,
    types: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    functions = [normalize(f) for f in functions or []]
    types = [normalize(t) for t in types or []]

    result = []
    for item in items:
        if country and normalize(item.get("country")) != normalize(country):
            continue
        if province and not matches(item.get("address_details", {}).get("province"), province):
            continue
        if city and not matches(item.get("address_details", {}).get("city"), city):
            continue
        if status and normalize(item.get("status")) != normalize(status):
            continue
        if location_category and not matches(item.get("location_category"), location_category):
            continue
        if open_247 and normalize(item.get("opening_hours")) != "24/7":
            continue
        if easy_access and not item.get("easy_access_zone", False):
            continue
        if functions:
            item_functions = [normalize(value) for value in item.get("functions", [])]
            if not all(func in item_functions for func in functions):
                continue
        if types:
            item_types = [normalize(value) for value in item.get("type", [])]
            if not all(point_type in item_types for point_type in types):
                continue
        result.append(item)
    return result


def sort_by_distance(items: List[Dict[str, Any]], lat: float, lon: float) -> List[Dict[str, Any]]:
    def distance(point: Dict[str, Any]) -> float:
        location = point.get("location", {})
        return haversine_distance(lat, lon, location.get("latitude", 0.0), location.get("longitude", 0.0))

    sorted_items = sorted(items, key=distance)
    for item in sorted_items:
        item["_distance_km"] = distance(item)
    return sorted_items


def format_address(item: Dict[str, Any]) -> str:
    address = item.get("address", {})
    line1 = address.get("line1") or ""
    line2 = address.get("line2") or ""
    return ", ".join(part for part in [line1, line2] if part)


def format_point_table(items: Sequence[Dict[str, Any]], reference: Optional[Tuple[float, float]] = None) -> Table:
    table = Table(show_lines=False)
    table.add_column("Name", style="bold")
    table.add_column("Country")
    table.add_column("Address")
    table.add_column("Status")
    table.add_column("Opening Hours")
    table.add_column("Functions")
    if reference is not None:
        table.add_column("Distance (km)", justify="right")

    for item in items:
        row = [
            item.get("name", "-"),
            item.get("country", "-"),
            format_address(item),
            item.get("status", "-"),
            item.get("opening_hours", "-"),
            ", ".join(item.get("functions", [])[:3]) or "-",
        ]
        if reference is not None:
            distance = item.get("_distance_km")
            row.append(f"{distance:.2f}" if distance is not None else "-")
        table.add_row(*row)
    return table


def get_distribution_summary(items: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    by_country: Dict[str, int] = {}
    by_function: Dict[str, int] = {}
    easy_access = 0

    for item in items:
        country = item.get("country") or "unknown"
        by_country[country] = by_country.get(country, 0) + 1

        for function in item.get("functions", []):
            by_function[function] = by_function.get(function, 0) + 1

        if item.get("easy_access_zone"):
            easy_access += 1

    return {
        "by_country": by_country,
        "by_function": by_function,
        "easy_access": easy_access,
    }
