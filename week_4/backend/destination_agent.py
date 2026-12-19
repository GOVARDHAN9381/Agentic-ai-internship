from week_4.backend.travel_data import (
    load_destinations,
    get_travel_route_info,
    get_weather_and_advisory,
)

try:
    from crewai import Agent, Task
except ImportError:  # pragma: no cover
    Agent = None
    Task = None


def create_destination_agent(llm=None):
    """Create the CrewAI Destination Recommendation Agent."""
    if Agent is None:
        return None
    kwargs = {
        "role": "Destination Recommendation Strategist",
        "goal": (
            "Evaluate user origin, travel preferences, interests, trip duration, and budget "
            "to recommend the best-fitting destinations and affordable alternatives."
        ),
        "backstory": (
            "You are an expert travel geographer and route analyst specializing in personalized "
            "regional and domestic trip discovery. You balance scenic value, seasonal weather, "
            "transit time from the traveler's origin, and realistic cost constraints."
        ),
        "verbose": True,
        "allow_delegation": False,
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)


def create_destination_task(agent, user_request: dict):
    """Create the CrewAI Task for recommending destinations."""
    if Task is None or agent is None:
        return None
    interests = ", ".join(user_request.get("interests", ["Nature", "Sightseeing"]))
    return Task(
        description=(
            f"Recommend top travel destinations for:\n"
            f"- Start Location: {user_request.get('start_location')}\n"
            f"- Destination Preference: {user_request.get('preference')}\n"
            f"- Total Budget: INR {user_request.get('budget_inr')}\n"
            f"- Duration: {user_request.get('duration_days')} days\n"
            f"- Travelers: {user_request.get('travelers', 1)}\n"
            f"- Interests: {interests}\n\n"
            "Return the top primary destination plus up to 2 alternative options, "
            "noting distance, travel time, weather, and budget feasibility."
        ),
        expected_output=(
            "A structured Destination Recommendation Brief with primary selection, "
            "alternatives, distance/transit summary, and budget fit assessment."
        ),
        agent=agent,
    )


def _estimate_min_trip_cost(dest: dict, start_location: str, duration_days: int, travelers: int, transport_pref: str) -> int:
    route = get_travel_route_info(dest, start_location, transport_pref)
    transit_cost = route["recommended_transport"]["roundtrip_inr"] * travelers
    costs = dest.get("estimated_daily_cost_inr", {})
    nights = max(1, duration_days - 1)
    rooms = max(1, (travelers + 1) // 2)
    stay_cost = costs.get("budget_stay", 1000) * nights * rooms
    food_cost = costs.get("food_per_day", 500) * duration_days * travelers
    local_cost = costs.get("local_transport_per_day", 450) * duration_days * rooms
    return transit_cost + stay_cost + food_cost + local_cost


def run_destination_recommendation(user_request: dict) -> dict:
    """
    Match destinations to user preferences, interests, origin distance, and budget.
    Supports explicit destination override when user edits/regenerates.
    """
    catalog = load_destinations()
    start_location = user_request.get("start_location", "Coimbatore")
    preference = user_request.get("preference", "Hill Stations").strip()
    interests = [i.strip() for i in user_request.get("interests", ["Nature", "Sightseeing"]) if i.strip()]
    budget_inr = int(user_request.get("budget_inr", 10000))
    duration_days = max(1, int(user_request.get("duration_days", 3)))
    travelers = max(1, int(user_request.get("travelers", 1)))
    transport_pref = user_request.get("transport_preference", "Any")
    forced_dest_id = user_request.get("selected_destination_id")

    scored = []
    for dest in catalog:
        cats_lower = [c.lower() for c in dest.get("categories", [])]
        pref_lower = preference.lower()

        pref_score = 40 if any(pref_lower in c or c in pref_lower for c in cats_lower) else 10
        interest_hits = sum(1 for intr in interests if any(intr.lower() in c or c in intr.lower() for c in cats_lower))
        interest_score = interest_hits * 15

        est_min = _estimate_min_trip_cost(dest, start_location, duration_days, travelers, transport_pref)
        route = get_travel_route_info(dest, start_location, transport_pref)
        weather = get_weather_and_advisory(dest)

        within_budget = est_min <= budget_inr
        budget_score = 25 if within_budget else max(-30, 15 - int(((est_min - budget_inr) / max(1, budget_inr)) * 40))

        # Prefer realistic transit time for short trips (2-3 days)
        transit_penalty = 0
        if duration_days <= 3 and route["estimated_travel_hours"] > 10:
            transit_penalty = -35
        elif route["estimated_travel_hours"] <= 5:
            transit_penalty = 12

        total_score = pref_score + interest_score + budget_score + transit_penalty

        scored.append(
            {
                "destination": dest,
                "score": total_score,
                "estimated_min_cost_inr": est_min,
                "within_budget": within_budget,
                "route": route,
                "weather": weather,
            }
        )

    scored.sort(key=lambda x: x["score"], reverse=True)

    # Check if user explicitly selected a destination during Edit & Regenerate
    primary_entry = scored[0]
    if forced_dest_id:
        match = next((s for s in scored if s["destination"]["id"] == forced_dest_id), None)
        if match:
            primary_entry = match

    # Find affordable alternatives if budget is tight
    affordable_alternatives = [
        {
            "id": s["destination"]["id"],
            "name": s["destination"]["name"],
            "state": s["destination"]["state"],
            "estimated_min_cost_inr": s["estimated_min_cost_inr"],
            "distance_km": s["route"]["distance_km"],
            "travel_hours": s["route"]["estimated_travel_hours"],
            "within_budget": s["within_budget"],
            "categories": s["destination"]["categories"],
        }
        for s in scored
        if s["destination"]["id"] != primary_entry["destination"]["id"]
    ][:3]

    budget_warning = None
    if not primary_entry["within_budget"]:
        cheapest = min(scored, key=lambda s: s["estimated_min_cost_inr"])
        budget_warning = (
            f"Requested budget (₹{budget_inr:,}) is lower than the estimated minimum cost for "
            f"{primary_entry['destination']['name']} (approx. ₹{primary_entry['estimated_min_cost_inr']:,} for {duration_days} days). "
            f"Consider shortening duration, choosing bus/train transit, or switching to {cheapest['destination']['name']} "
            f"(estimated from ₹{cheapest['estimated_min_cost_inr']:,})."
        )

    return {
        "primary_destination": primary_entry["destination"],
        "route_info": primary_entry["route"],
        "weather_info": primary_entry["weather"],
        "estimated_min_cost_inr": primary_entry["estimated_min_cost_inr"],
        "within_budget": primary_entry["within_budget"],
        "budget_warning": budget_warning,
        "alternatives": affordable_alternatives,
        "all_destination_options": [
            {"id": s["destination"]["id"], "name": s["destination"]["name"], "est_min_cost_inr": s["estimated_min_cost_inr"]}
            for s in scored
        ],
    }
