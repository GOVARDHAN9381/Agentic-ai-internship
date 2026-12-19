from week_4.backend.travel_data import load_activities

try:
    from crewai import Agent, Task
except ImportError:  # pragma: no cover
    Agent = None
    Task = None


def create_activity_agent(llm=None):
    """Create the CrewAI Activity Planning Agent."""
    if Agent is None:
        return None
    kwargs = {
        "role": "Activity & Local Experience Curator",
        "goal": (
            "Select attractions, sightseeing landmarks, food spots, and outdoor experiences "
            "aligned with the traveler's interests, trip duration, and realistic daily pacing."
        ),
        "backstory": (
            "You are a local experience specialist who crafts balanced activity rosters. "
            "You pair iconic landmarks with hidden local cafes and viewpoints while respecting "
            "opening windows and preventing packed, exhausting schedules."
        ),
        "verbose": True,
        "allow_delegation": False,
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)


def create_activity_task(agent, user_request: dict, context_tasks: list = None):
    """Create the CrewAI Task for curating destination activities."""
    if Task is None or agent is None:
        return None
    interests = ", ".join(user_request.get("interests", ["Nature", "Sightseeing"]))
    kwargs = {
        "description": (
            f"Curate an activity plan for a {user_request.get('duration_days')}-day trip focusing on: {interests}.\n"
            "Select sightseeing points, nature/adventure highlights, photography stops, and local food picks "
            "with realistic durations, best visiting times, and estimated ticket/activity costs."
        ),
        "expected_output": (
            "A categorized list of recommended activities, attractions, and dining spots "
            "with best visiting times, durations, and estimated per-person costs."
        ),
        "agent": agent,
    }
    if context_tasks:
        kwargs["context"] = context_tasks
    return Task(**kwargs)


def run_activity_planning(user_request: dict, destination_result: dict) -> dict:
    """
    Curate destination activities matched to user interests and trip duration.
    """
    dest = destination_result["primary_destination"]
    dest_id = dest["id"]
    interests = [i.strip().lower() for i in user_request.get("interests", ["Nature", "Sightseeing"])]
    duration_days = max(1, int(user_request.get("duration_days", 3)))
    excluded = {e.lower() for e in user_request.get("excluded_activities", [])}

    all_activities = load_activities().get(dest_id, [])

    # Score activities by user interest match
    ranked = []
    for act in all_activities:
        if act["name"].lower() in excluded:
            continue
        cat_lower = act.get("category", "").lower()
        match_score = 3 if any(intr in cat_lower or cat_lower in intr for intr in interests) else 1
        ranked.append((match_score, act))

    ranked.sort(key=lambda x: x[0], reverse=True)
    selected = [item[1] for item in ranked]

    # Cap total scheduled activities to avoid itinerary overload (~2-3 per day)
    max_activities = min(len(selected), duration_days * 3)
    if max_activities == 0 and all_activities:
        selected = all_activities[:2]
    else:
        selected = selected[:max_activities]

    # Ensure we always have enough activities for longer trips by adding local leisure/food walks
    day_slot = 1
    while len(selected) < duration_days * 2:
        selected.append(
            {
                "name": f"{dest['name']} Local Market & Evening Food Walk (Day {day_slot})",
                "category": "Food" if "food" in interests else "Sightseeing",
                "best_time": "05:30 PM - 07:30 PM",
                "duration_hours": 2.0,
                "est_cost_inr": 250,
                "note": "Relaxed local neighborhood stroll, souvenir browsing, and regional snacks.",
            }
        )
        day_slot += 1

    total_activity_cost_per_person = sum(a.get("est_cost_inr", 0) for a in selected)

    return {
        "destination_id": dest_id,
        "destination_name": dest["name"],
        "selected_activities": selected,
        "available_activities": [a["name"] for a in all_activities],
        "estimated_activity_cost_per_person_inr": total_activity_cost_per_person,
        "data_source": "Verified Activity Catalog + AI Pacing Selection",
    }
