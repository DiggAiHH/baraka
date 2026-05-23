#!/usr/bin/env python3
"""BARAKA Geo Shopping Planner — find optimal shopping routes via OpenStreetMap.

Reads the task's buy-list (from frontmatter or CLI), geocodes the home address
via Nominatim, queries Overpass API for nearby shops by product category, and
writes a route JSON for the dashboard shopping view.

Usage:
    python geo-shopping.py --task T-007
    python geo-shopping.py --buylist "Fugensand,Kärcher Reiniger,Schutzbrille"
    python geo-shopping.py --help

Dependencies: Python 3 stdlib only.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlencode

# ── Constants ────────────────────────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
CONFIG_PATH = REPO_ROOT / "config.json"
DASHBOARD_DIR = REPO_ROOT / "dashboard"
PLANNING_DIR = REPO_ROOT / ".planning"

NOMINATIM_ENDPOINT = "https://nominatim.openstreetmap.org/search"
OVERPASS_ENDPOINT = "https://overpass-api.de/api/interpreter"

# Category → Overpass query tags and fallback shop types
CATEGORY_MAP: dict[str, dict] = {
    "baumarkt": {
        "keywords": [
            "fugensand", "pflastersteine", "baustoff", "reinigungsmittel",
            "kärcher", "karcher", "zubehör", "werkzeug", "schutzausrüstung",
            "schutzbrille", "handschuhe", "schlauch", "düse",
        ],
        "shop_types": ["doityourself", "hardware", "trade"],
        "brands": ["Hornbach", "OBI", "Bauhaus", "Toom", "Hellweg"],
        "default_name": "Baumarkt",
    },
    "drogerie": {
        "keywords": ["reiniger", "seife", "pflege", "chemie"],
        "shop_types": ["chemist", "drugstore"],
        "brands": ["dm", "Rossmann", "Müller"],
        "default_name": "Drogerie",
    },
    "garten": {
        "keywords": ["pflanze", "erde", "dünger", "sam", "blume", "garten"],
        "shop_types": ["garden_centre", "florist"],
        "brands": ["Dehner", "Pflanzen-Kölle"],
        "default_name": "Gartencenter",
    },
    "allgemein": {
        "keywords": [],
        "shop_types": ["general", "department_store"],
        "brands": [],
        "default_name": "Geschäft",
    },
}

# Rough price estimates (EUR min, max) by item keyword
PRICE_MAP: dict[str, tuple[float, float]] = {
    "fugensand": (3.5, 8.0),
    "schutzbrille": (2.5, 8.0),
    "handschuhe": (1.5, 5.0),
    "reiniger": (4.0, 12.0),
    "schlauch": (8.0, 25.0),
    "düse": (5.0, 15.0),
    "pflanze": (2.0, 15.0),
    "erde": (3.0, 6.0),
    "dünger": (4.0, 10.0),
}


# ── Helpers ──────────────────────────────────────────────────────────────────


def load_config() -> dict:
    """Load config.json or return empty dict on failure."""
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {}


def save_config(config: dict) -> None:
    """Write config.json atomically."""
    tmp = CONFIG_PATH.with_suffix(".tmp")
    try:
        tmp.write_text(
            json.dumps(config, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        tmp.replace(CONFIG_PATH)
    except OSError:
        if tmp.exists():
            tmp.unlink()
        raise


def parse_simple_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML-like frontmatter."""
    meta: dict[str, str] = {}
    if not text.startswith("---"):
        return meta, text
    end = text.find("\n---", 3)
    if end == -1:
        return meta, text
    front = text[3:end]
    body = text[end + 4 :]
    for raw in front.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip().strip('"').strip("'")
    return meta, body


def extract_buylist_from_task(task_id: str) -> list[str]:
    """Scan task markdown for a frontmatter 'buylist' or checklist items."""
    if not PLANNING_DIR.exists():
        return []
    for path in PLANNING_DIR.rglob(f"{task_id}.md"):
        content = path.read_text(encoding="utf-8")
        meta, _ = parse_simple_frontmatter(content)
        if "buylist" in meta:
            return [i.strip() for i in meta["buylist"].split(",") if i.strip()]
        # Fallback: look for unchecked items in Einkaufsliste section
        in_buy = False
        items: list[str] = []
        for line in content.splitlines():
            if re.search(r"^#+\s*einkaufsliste", line, re.IGNORECASE):
                in_buy = True
                continue
            if in_buy:
                if line.startswith("#") and not re.search(r"einkaufsliste", line, re.IGNORECASE):
                    break
                m = re.match(r"^[\s]*-\s*(?:\[([ xX])\]\s*)?(.+)$", line)
                if m:
                    items.append(m.group(2).strip())
        return items
    return []


def geocode_address(plz: str, strasse: str) -> tuple[float, float] | None:
    """Geocode a German address via Nominatim. Returns (lat, lon) or None."""
    query = f"{strasse}, {plz}, Germany"
    url = f"{NOMINATIM_ENDPOINT}?{urlencode({'q': query, 'format': 'json', 'limit': '1'})}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "BARAKA-GeoShopping/1.0 (local home project)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception as exc:
        print(f"Geocoding failed: {exc}", file=sys.stderr)
    return None


def get_home_location(config: dict) -> tuple[float, float] | None:
    """Return home (lat, lon), geocoding if necessary and caching result."""
    home = config.get("home_location", {})
    lat = home.get("lat")
    lon = home.get("lon")
    if lat is not None and lon is not None:
        return float(lat), float(lon)

    plz = home.get("postleitzahl")
    strasse = home.get("strasse")
    if not plz or not strasse:
        return None

    print(f"Geocoding {strasse}, {plz} …")
    coords = geocode_address(plz, strasse)
    if coords:
        home["lat"] = coords[0]
        home["lon"] = coords[1]
        config["home_location"] = home
        save_config(config)
        print(f"Cached lat={coords[0]:.5f}, lon={coords[1]:.5f}")
    return coords


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in kilometres."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def categorize_item(name: str) -> str:
    """Map an item name to a shopping category key."""
    lowered = name.lower()
    for cat_key, cat_data in CATEGORY_MAP.items():
        if cat_key == "allgemein":
            continue
        for kw in cat_data["keywords"]:
            if kw in lowered:
                return cat_key
    return "allgemein"


def estimate_price(name: str) -> tuple[float, float]:
    """Return (min, max) estimated EUR price for an item."""
    lowered = name.lower()
    for kw, (mn, mx) in PRICE_MAP.items():
        if kw in lowered:
            return mn, mx
    return 2.0, 10.0


def build_overpass_query(
    lat: float, lon: float, radius_m: int, shop_types: list[str]
) -> str:
    """Build an Overpass QL query for shop nodes/ways near a point."""
    shop_filters = "".join(f'["shop"~"{st}"];' for st in shop_types)
    # Also match named brands if known
    query = f"""
[out:json][timeout:25];
(
  node["shop"~"{'|'.join(shop_types)}"](around:{radius_m},{lat},{lon});
  way["shop"~"{'|'.join(shop_types)}"](around:{radius_m},{lat},{lon});
);
out center 20;
"""
    return query


def query_overpass(overpass_ql: str) -> list[dict]:
    """Execute an Overpass API query and return a list of result elements."""
    data = urlencode({"data": overpass_ql}).encode("utf-8")
    req = urllib.request.Request(
        OVERPASS_ENDPOINT,
        data=data,
        headers={"User-Agent": "BARAKA-GeoShopping/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result.get("elements", [])
    except Exception as exc:
        print(f"Overpass query failed: {exc}", file=sys.stderr)
        return []


def elements_to_shops(elements: list[dict]) -> list[dict]:
    """Normalize Overpass elements to shop dicts."""
    shops: list[dict] = []
    seen: set[str] = set()
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name", "Unbekannter Shop")
        key = name.lower() + "|" + tags.get("addr:street", "")
        if key in seen:
            continue
        seen.add(key)

        lat = el.get("lat")
        lon = el.get("lon")
        if lat is None and "center" in el:
            lat = el["center"].get("lat")
            lon = el["center"].get("lon")
        if lat is None or lon is None:
            continue

        addr_parts = [
            tags.get("addr:street", ""),
            tags.get("addr:housenumber", ""),
            tags.get("addr:postcode", ""),
            tags.get("addr:city", ""),
        ]
        address = ", ".join(p for p in addr_parts if p) or "Adresse unbekannt"

        shops.append(
            {
                "name": name,
                "address": address,
                "lat": float(lat),
                "lon": float(lon),
                "shop_type": tags.get("shop", "unknown"),
            }
        )
    return shops


def build_route(
    home: tuple[float, float],
    items: list[str],
    radius_m: int = 15000,
) -> dict:
    """Build a shopping route JSON from items and home location."""
    lat, lon = home
    route: list[dict] = []
    tradeoffs: list[dict] = []
    assigned_items: dict[str, list[str]] = {}  # shop_key -> items

    for item in items:
        cat = categorize_item(item)
        cat_data = CATEGORY_MAP[cat]
        price_min, price_max = estimate_price(item)

        # Query Overpass for this category
        overpass_ql = build_overpass_query(lat, lon, radius_m, cat_data["shop_types"])
        elements = query_overpass(overpass_ql)
        shops = elements_to_shops(elements)

        if not shops:
            # Fallback: try baumarkt for anything
            if cat != "baumarkt":
                fallback_ql = build_overpass_query(
                    lat, lon, radius_m, CATEGORY_MAP["baumarkt"]["shop_types"]
                )
                shops = elements_to_shops(query_overpass(fallback_ql))

        # Sort by distance from home
        for shop in shops:
            shop["distance_km"] = round(
                haversine(lat, lon, shop["lat"], shop["lon"]), 1
            )
        shops.sort(key=lambda s: s["distance_km"])

        # Pick nearest and cheapest options for trade-off analysis
        nearest = shops[0] if shops else None
        # Cheaper heuristic: prefer larger chains (assumed better prices)
        cheaper = None
        for shop in shops[1:]:
            if any(b.lower() in shop["name"].lower() for b in cat_data["brands"]):
                if not cheaper or shop["distance_km"] < cheaper["distance_km"]:
                    cheaper = shop

        chosen = nearest
        if chosen:
            shop_key = f"{chosen['name']}|{chosen['lat']:.5f},{chosen['lon']:.5f}"
            if shop_key not in assigned_items:
                assigned_items[shop_key] = []
                route.append(
                    {
                        "stop": len(route) + 1,
                        "shop_name": chosen["name"],
                        "address": chosen["address"],
                        "lat": chosen["lat"],
                        "lon": chosen["lon"],
                        "distance_km": chosen["distance_km"],
                        "items": [],
                        "total_estimated_min": 0.0,
                        "total_estimated_max": 0.0,
                    }
                )
            assigned_items[shop_key].append(item)
            # Add item to route stop
            for stop in route:
                if stop["shop_name"] == chosen["name"] and math.isclose(
                    stop["lat"], chosen["lat"], rel_tol=1e-5
                ):
                    stop["items"].append(
                        {
                            "name": item,
                            "estimated_price_eur": [price_min, price_max],
                            "aisle_hint": None,
                        }
                    )
                    stop["total_estimated_min"] += price_min
                    stop["total_estimated_max"] += price_max

        if nearest and cheaper and cheaper["name"] != nearest["name"]:
            tradeoffs.append(
                {
                    "item": item,
                    "cheaper_option": {
                        "shop_name": cheaper["name"],
                        "distance_km": cheaper["distance_km"],
                    },
                    "nearer_option": {
                        "shop_name": nearest["name"],
                        "distance_km": nearest["distance_km"],
                    },
                    "recommendation": f"{nearest['name']} ist näher. {cheaper['name']} ist {cheaper['distance_km'] - nearest['distance_km']:.1f} km weiter, möglicherweise günstiger.",
                }
            )
        elif nearest:
            tradeoffs.append(
                {
                    "item": item,
                    "cheaper_option": None,
                    "nearer_option": {
                        "shop_name": nearest["name"],
                        "distance_km": nearest["distance_km"],
                    },
                    "recommendation": f"{nearest['name']} ist die nächste Option ({nearest['distance_km']} km).",
                }
            )

    # Re-number stops and round prices
    for i, stop in enumerate(route):
        stop["stop"] = i + 1
        stop["total_estimated_min"] = round(stop["total_estimated_min"], 2)
        stop["total_estimated_max"] = round(stop["total_estimated_max"], 2)

    return {
        "task_id": "",
        "home": {"lat": lat, "lon": lon},
        "generated_at": datetime.now().isoformat(),
        "route": route,
        "tradeoffs": tradeoffs,
    }


def print_route_table(route_data: dict) -> None:
    """Print a formatted text table to stdout."""
    print("\n=== BARAKA Einkaufsroute ===\n")
    print(f"Generiert: {route_data['generated_at']}")
    print(f"Home: {route_data['home']['lat']:.5f}, {route_data['home']['lon']:.5f}\n")

    if not route_data["route"]:
        print("Keine Route gefunden.")
        return

    print(f"{'Stop':<6} {'Shop':<25} {'Entf.':<8} {'Artikel':<30} {'Preis €':<15}")
    print("-" * 90)
    for stop in route_data["route"]:
        items_str = ", ".join(i["name"] for i in stop["items"])
        price_str = f"{stop['total_estimated_min']:.2f} – {stop['total_estimated_max']:.2f}"
        print(
            f"{stop['stop']:<6} {stop['shop_name'][:24]:<25} {stop['distance_km']:<8} {items_str[:29]:<30} {price_str:<15}"
        )

    print("\n--- Trade-offs ---")
    for to in route_data["tradeoffs"]:
        print(f"• {to['item']}: {to['recommendation']}")


# ── Main ─────────────────────────────────────────────────────────────────────


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="geo-shopping.py",
        description="Plan optimal shopping routes via OpenStreetMap.",
    )
    group = parser.add_mutually_required_group = parser.add_mutually_exclusive_group(
        required=True
    )
    group.add_argument("--task", help="Task ID (e.g. T-007) to read buylist from")
    group.add_argument(
        "--buylist", help='Comma-separated shopping list (e.g. "Fugensand,Reiniger")'
    )
    parser.add_argument(
        "--radius", type=int, default=15000, help="Search radius in metres (default: 15000)"
    )
    args = parser.parse_args(argv)

    config = load_config()
    home = get_home_location(config)
    if not home:
        print(
            "ERROR: Home location not configured. Set postleitzahl + strasse in config.json",
            file=sys.stderr,
        )
        return 1

    # Resolve item list
    if args.task:
        items = extract_buylist_from_task(args.task)
        if not items:
            print(
                f"Warning: No buylist found for {args.task}. Using task ID as fallback.",
                file=sys.stderr,
            )
            items = [args.task]
        task_id = args.task
    else:
        items = [i.strip() for i in args.buylist.split(",") if i.strip()]
        task_id = "custom"

    if not items:
        print("ERROR: Empty shopping list.", file=sys.stderr)
        return 1

    print(f"Planning route for {len(items)} item(s) from home {home[0]:.4f}, {home[1]:.4f} …")
    route_data = build_route(home, items, radius_m=args.radius)
    route_data["task_id"] = task_id

    # Write JSON
    out_path = DASHBOARD_DIR / f"shopping-route-{task_id}.json"
    try:
        DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(route_data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"\nRoute written: {out_path}")
    except OSError as exc:
        print(f"ERROR writing route JSON: {exc}", file=sys.stderr)
        return 1

    print_route_table(route_data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
