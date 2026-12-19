from datetime import date, timedelta

try:
    from crewai import Agent, Task
except ImportError:  # pragma: no cover
    Agent = None
    Task = None


def create_itinerary_agent(llm=None):
    """Create the CrewAI Itinerary Planning Agent."""
    if Agent is None:
        return None
    kwargs = {
        "role": "Master Travel Itinerary Architect",
        "goal": (
            "Synthesize recommended destination, transit times, curated activities, and budget "
            "constraints into a realistic, well-paced day-by-day schedule with exact timings."
        ),
        "backstory": (
            "You are a veteran tour director known for crafting stress-free, time-realistic "
            "itineraries. You account for intercity travel hours on Day 1 and the final day, "
            "group nearby attractions together, and embed weather & safety reminders."
        ),
        "verbose": True,
        "allow_delegation": False,
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)


def create_itinerary_task(agent, user_request: dict, context_tasks: list = None):
    """Create the CrewAI Task for assembling the final day-by-day itinerary."""
    if Task is None or agent is None:
        return None
    kwargs = {
        "description": (
            f"Combine destination research, curated activities, and budget estimates into a "
            f"complete {user_request.get('duration_days')}-day itinerary starting from "
            f"{user_request.get('start_location')}.\n"
            "Requirements:\n"
            "1. Account for transit time on Day 1 and return departure on the last day.\n"
            "2. Organize each day into Morning, Afternoon, and Evening blocks with travel buffers.\n"
            "3. Include meal recommendations, estimated daily spend, and safety verification reminders."
        ),
        "expected_output": (
            "A clear, day-by-day travel schedule with time blocks, activity notes, "
            "transit guidance, and practical advisories."
        ),
        "agent": agent,
    }
    if context_tasks:
        kwargs["context"] = context_tasks
    return Task(**kwargs)


def run_itinerary_planning(
    user_request: dict,
    destination_result: dict,
    activity_result: dict,
    budget_result: dict,
    start_date: date = None,
) -> list:
    """
    Combine destination, transit, activities, and budget into a realistic day-by-day schedule.
    """
    dest = destination_result["primary_destination"]
    route = destination_result["route_info"]
    weather = destination_result["weather_info"]
    activities = list(activity_result.get("selected_activities", []))
    duration_days = max(1, int(user_request.get("duration_days", 3)))
    base_date = start_date or (date.today() + timedelta(days=7))
    rec_transport = route["recommended_transport"]

    # Distribute activities evenly across days without overloading Day 1 / final day
    day_buckets = [[] for _ in range(duration_days)]
    for idx, act in enumerate(activities):
        day_buckets[idx % duration_days].append(act)

    days = []
    for d_idx in range(duration_days):
        day_num = d_idx + 1
        cur_date = (base_date + timedelta(days=d_idx)).isoformat()
        assigned = day_buckets[d_idx]
        slots = []

        if day_num == 1:
            slots.append(
                {
                    "time_block": "Morning (Departure & Transit)",
                    "title": f"Depart {route['start_location']} -> {dest['name']}",
                    "details": (
                        f"Travel via {rec_transport['mode']} (~{route['distance_km']} km, "
                        f"est. {rec_transport['duration']}). Check into {budget_result['stay_tier']}."
                    ),
                    "est_cost_inr": 0,
                }
            )
            if assigned:
                a = assigned[0]
                slots.append(
                    {
                        "time_block": f"Afternoon ({a.get('best_time', '02:30 PM - 05:00 PM')})",
                        "title": a["name"],
                        "details": f"[{a['category']}] {a['note']}",
                        "est_cost_inr": a.get("est_cost_inr", 0),
                    }
                )
            if len(assigned) > 1:
                b = assigned[1]
                slots.append(
                    {
                        "time_block": f"Evening ({b.get('best_time', '05:30 PM - 07:30 PM')})",
                        "title": b["name"],
                        "details": f"[{b['category']}] {b['note']}",
                        "est_cost_inr": b.get("est_cost_inr", 0),
                    }
                )
            else:
                slots.append(
                    {
                        "time_block": "Evening (06:00 PM - 08:30 PM)",
                        "title": f"Sunset Walk & Local Dinner in {dest['name']}",
                        "details": "Unwind from transit with regional dinner and orientation walk.",
                        "est_cost_inr": 350,
                    }
                )
        elif day_num == duration_days and duration_days > 1:
            if assigned:
                a = assigned[0]
                slots.append(
                    {
                        "time_block": "Morning (08:00 AM - 11:30 AM)",
                        "title": a["name"],
                        "details": f"[{a['category']}] {a['note']}",
                        "est_cost_inr": a.get("est_cost_inr", 0),
                    }
                )
            slots.append(
                {
                    "time_block": "Afternoon (12:30 PM - 02:30 PM)",
                    "title": "Souvenir Shopping & Farewell Local Lunch",
                    "details": f"Pick up regional specialties in {dest['name']} before checkout.",
                    "est_cost_inr": 350,
                }
            )
            slots.append(
                {
                    "time_block": "Evening (Return Transit)",
                    "title": f"Return Journey: {dest['name']} -> {route['start_location']}",
                    "details": f"Board {rec_transport['mode']} (~{rec_transport['duration']}) back home.",
                    "est_cost_inr": 0,
                }
            )
        else:
            time_labels = ["Morning", "Afternoon", "Evening"]
            for s_idx, act in enumerate(assigned[:3]):
                label = time_labels[s_idx] if s_idx < len(time_labels) else "Evening"
                slots.append(
                    {
                        "time_block": f"{label} ({act.get('best_time', 'Flexible')})",
                        "title": act["name"],
                        "details": f"[{act['category']}] {act['note']}",
                        "est_cost_inr": act.get("est_cost_inr", 0),
                    }
                )
            if not slots:
                slots.append(
                    {
                        "time_block": "Full Day Leisure",
                        "title": f"Scenic Exploration & Cafe Hopping in {dest['name']}",
                        "details": "Flexible exploration day tailored to local weather conditions.",
                        "est_cost_inr": 300,
                    }
                )

        days.append(
            {
                "day": day_num,
                "date": cur_date,
                "theme": (
                    "Arrival & Orientation"
                    if day_num == 1
                    else ("Wrap-Up & Return Transit" if day_num == duration_days and duration_days > 1 else f"Full Exploration — {', '.join(dest['highlights'][:2])}")
                ),
                "weather_note": f"{weather['avg_temp_c']} — {weather['weather_summary']}",
                "slots": slots,
            }
        )

    return days
