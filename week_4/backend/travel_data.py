import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_destinations() -> list:
    """Load verified destination catalog from data/destinations.json."""
    path = DATA_DIR / "destinations.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def load_activities() -> dict:
    """Load curated destination activities from data/activities.json."""
    path = DATA_DIR / "activities.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def get_travel_route_info(destination: dict, start_location: str, transport_pref: str = "Any") -> dict:
    """
    Retrieve distance, estimated travel time, and transport options from start_location.
    Explicitly labels Verified Data vs. AI/Heuristic Estimates.
    """
    distances = destination.get("distance_from", {})
    matched_key = None
    for city in distances:
        if city.lower() == start_location.strip().lower():
            matched_key = city
            break

    if matched_key:
        info = distances[matched_key]
        options = list(info.get("transport_options", []))
        selected = options[0] if options else {"mode": "Intercity Bus / Train", "roundtrip_inr": 800, "duration": "4h 00m"}

        if transport_pref and transport_pref.lower() != "any":
            for opt in options:
                if transport_pref.lower() in opt["mode"].lower():
                    selected = opt
                    break

        return {
            "start_location": matched_key,
            "distance_km": info["km"],
            "estimated_travel_hours": info["hours"],
            "transport_options": options,
            "recommended_transport": selected,
            "data_source": "Verified Travel Catalog (Distance & Transit Matrix)",
        }

    # Fallback heuristic estimate when origin city is not pre-indexed
    base_cost = 1800 if transport_pref.lower() in ("bus", "train", "any") else 4500
    return {
        "start_location": start_location.strip() or "Origin City",
        "distance_km": 320,
        "estimated_travel_hours": 6.5,
        "transport_options": [
            {"mode": "Express Train / Interstate Bus", "roundtrip_inr": base_cost, "duration": "6h 30m"},
            {"mode": "Outstation Cab / Car", "roundtrip_inr": base_cost * 3, "duration": "5h 45m"},
        ],
        "recommended_transport": {"mode": "Express Train / Interstate Bus", "roundtrip_inr": base_cost, "duration": "6h 30m"},
        "data_source": "AI / Heuristic Estimate (Origin not in verified local matrix; verify live fares)",
    }


def get_weather_and_advisory(destination: dict) -> dict:
    """Return seasonal weather summary and travel safety advisory with explicit source labeling."""
    return {
        "best_season": destination.get("best_season", "October to March"),
        "avg_temp_c": destination.get("avg_temp_c", "18°C - 28°C"),
        "weather_summary": destination.get("weather_summary", "Pleasant travel conditions"),
        "safety_advisory": destination.get(
            "safety_advisory",
            "Verify local weather advisories, entry permits, and attraction opening hours before departure.",
        ),
        "data_source": "Verified Seasonal Profile (Verify live forecast via OpenWeather/IMD before departure)",
    }
