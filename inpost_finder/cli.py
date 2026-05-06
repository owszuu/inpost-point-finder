import json
from pathlib import Path
from typing import List, Optional

import click
from rich.console import Console
from rich.table import Table

from inpost_finder.api import fetch_points
from inpost_finder.cache import load_json, save_json
from inpost_finder.points import (
    apply_filters,
    format_point_table,
    get_distribution_summary,
    sort_by_distance,
)
from inpost_finder.geo import haversine_distance

console = Console()

DEFAULT_OUTPUT = Path("data/points.json")


@click.group()
def main() -> None:
    """InPost Point Finder: fetch, search, and analyze locker coverage."""
    pass


@main.command()
@click.option("--country", help="Country code to filter points while fetching.")
@click.option("--province", help="Province or region name to filter while fetching.")
@click.option("--page", type=int, default=1, show_default=True, help="Page number to fetch.")
@click.option("--per-page", type=int, default=100, show_default=True, help="Number of points per page.")
@click.option("--pages", type=int, default=1, show_default=True, help="Number of pages to fetch.")
@click.option("--all", "fetch_all", is_flag=True, help="Fetch all available pages for the query.")
@click.option("--output", type=click.Path(), default=str(DEFAULT_OUTPUT), show_default=True, help="Local JSON file path.")
def fetch(country: Optional[str], province: Optional[str], page: int, per_page: int, pages: int, fetch_all: bool, output: str) -> None:
    """Fetch point data from the InPost API and save it locally."""
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if fetch_all:
        pages = None

    console.print(f"Fetching points from API: country={country} province={province}")
    items = []
    count = 0
    for idx, item in enumerate(fetch_points(country=country, province=province, page=page, per_page=per_page, max_pages=pages), start=1):
        items.append(item)
        count += 1
        if count % 500 == 0:
            console.print(f"Downloaded {count} points...")

    save_json({"items": items}, output_path)
    console.print(f"Saved {count} points to [bold]{output_path}[/bold]")


@main.command()
@click.option("--data", type=click.Path(exists=True), required=True, help="Path to cached points JSON file.")
@click.option("--country", help="Filter by country code.")
@click.option("--province", help="Filter by province.")
@click.option("--city", help="Filter by city.")
@click.option("--status", help="Filter by status e.g. Operating.")
@click.option("--function", "functions", multiple=True, help="Required function(s) by name. Repeat for multiple values.")
@click.option("--open-247", is_flag=True, help="Only show 24/7 points.")
@click.option("--easy-access", is_flag=True, help="Only show easy-access lockers.")
@click.option("--location-category", help="Filter by location category.")
@click.option("--type", "types", multiple=True, help="Filter by point type. Repeat for multiple values.")
@click.option("--lat", type=float, help="Latitude for nearest point search.")
@click.option("--lon", type=float, help="Longitude for nearest point search.")
@click.option("--limit", type=int, default=10, show_default=True, help="Maximum number of results.")
def find(data: str, country: Optional[str], province: Optional[str], city: Optional[str], status: Optional[str], functions: List[str], open_247: bool, easy_access: bool, location_category: Optional[str], types: List[str], lat: Optional[float], lon: Optional[float], limit: int) -> None:
    """Search cached point data and optionally rank by proximity."""
    payload = load_json(Path(data))
    items = payload.get("items", [])
    points = apply_filters(
        items,
        country=country,
        province=province,
        city=city,
        status=status,
        functions=list(functions),
        open_247=open_247,
        easy_access=easy_access,
        location_category=location_category,
        types=list(types),
    )

    if lat is not None and lon is not None:
        points = sort_by_distance(points, lat, lon)
    else:
        points = sorted(points, key=lambda item: item.get("name", ""))

    if not points:
        console.print("No points matched the requested filters.")
        raise click.Abort()

    table = format_point_table(points[:limit], reference=(lat, lon) if lat is not None and lon is not None else None)
    console.print(table)


@main.command()
@click.option("--data", type=click.Path(exists=True), required=True, help="Path to cached points JSON file.")
@click.option("--top", type=int, default=10, show_default=True, help="Show top N countries by point count.")
@click.option("--show-functions", is_flag=True, help="Show the top functions across the dataset.")
def stats(data: str, top: int, show_functions: bool) -> None:
    """Show a distribution summary of the cached point data."""
    payload = load_json(Path(data))
    items = payload.get("items", [])
    summary = get_distribution_summary(items)

    country_table = Table(title="Points by Country")
    country_table.add_column("Country")
    country_table.add_column("Count", justify="right")
    for country, count in sorted(summary["by_country"].items(), key=lambda x: x[1], reverse=True)[:top]:
        country_table.add_row(country, str(count))

    console.print(country_table)

    if show_functions:
        function_table = Table(title="Top Supported Functions")
        function_table.add_column("Function")
        function_table.add_column("Count", justify="right")
        for function, count in sorted(summary["by_function"].items(), key=lambda x: x[1], reverse=True)[:top]:
            function_table.add_row(function, str(count))
        console.print(function_table)

    if "easy_access" in summary:
        easy_row = f"Easy access lockers: {summary['easy_access']} / {len(items)}"
        console.print(easy_row)


if __name__ == "__main__":
    main()
