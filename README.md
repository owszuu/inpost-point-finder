# InPost Point Finder

A focused Python CLI and analysis toolkit for discovering InPost parcel lockers and analyzing coverage using the official InPost public API.

## Problem definition

The API returns a broad, paginated catalog of parcel points. The task I chose was to turn that raw data into a practical finder: discover lockers by location, services, 24/7 access, and distance, while also summarizing coverage by country and supported functions.

## What this project is

This repo contains a CLI for:
- fetching InPost point data from `https://api-global-points.easypack24.net/v1/points`
- saving API responses locally for offline querying
- filtering parcel lockers by country, province, city, functions, 24/7 access, and more
- finding the nearest lockers to a location
- generating quick distribution summaries

## Why I built it

I chose a focused smart-finder + distribution-analysis tool because the API is rich and the most useful part is helping users choose a locker by practical criteria.

This solution shows:
- concrete API usage with real data
- a reusable cache layer for efficiency and offline querying
- a filter-first CLI for locker discovery with geographic ranking
- a small, extensible project structure that is easy to extend with reports or UI later

## Quick start

1. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

2. Download points for a country, e.g. Poland:

```bash
python -m inpost_finder.cli fetch --country PL --per-page 100 --pages 5 --output data/points-pl.json
```

3. Find the 10 closest 24/7 lockers in a city:

```bash
python -m inpost_finder.cli find --data data/points-pl.json --country PL --province lubelskie --city Adamów --open-247 --limit 10 --lat 51.740 --lon 22.260
```

4. View coverage statistics:

```bash
python -m inpost_finder.cli stats --data data/points-pl.json --top 10
```

## Commands

- `fetch` — fetch points from the InPost API and save them to a local JSON file
- `find` — filter points and optionally rank by nearest distance
- `stats` — produce a distribution summary from cached point data

## Design decisions

- Python + Click + Rich: chosen for a readable CLI experience and strong standard library support
- Local JSON cache: avoids repeated downloads and makes queries reproducible
- Filter-first search: users can progressively narrow results by location, function, and access criteria
- API-backed and data-driven: the tool uses the API as the primary source but supports offline query once data is cached

## Assumptions

- The API supports filtering by `country`, `province`, and pagination parameters such as `page` and `perPage`
- A local JSON file is a reasonable cache format for a dataset of this size
- The CLI should be useful both for direct discovery and for quick distribution analysis
- Distance ranking is useful when searching from a known latitude/longitude

## Testing

The repository includes a small automated test suite for core behavior. `pytest` is listed in the dependency file, so the same install command prepares the environment for running tests.

Run the tests with:

```bash
python -m pytest
```

Run the included tests with:

```bash
python -m pytest
```

## Next improvements

- add a `report` command for city- or province-level heatmaps
- support live search by API query parameters beyond country/province
- add an interactive web UI or map view
