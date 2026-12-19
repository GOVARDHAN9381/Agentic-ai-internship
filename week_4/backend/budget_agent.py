try:
    from crewai import Agent, Task
except ImportError:  # pragma: no cover
    Agent = None
    Task = None


def create_budget_agent(llm=None):
    """Create the CrewAI Budget Planning Agent."""
    if Agent is None:
        return None
    kwargs = {
        "role": "Travel Budget & Cost Optimization Specialist",
        "goal": (
            "Estimate transport, accommodation, food, activity, and contingency expenses, "
            "label all figures clearly as estimates, and propose budget optimizations if costs exceed limits."
        ),
        "backstory": (
            "You are a pragmatic travel finance planner who helps travelers stretch every rupee "
            "without sacrificing safety or core experiences. You distinguish verified base fares "
            "from variable estimates and flag budget gaps early with practical alternatives."
        ),
        "verbose": True,
        "allow_delegation": False,
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)


def create_budget_task(agent, user_request: dict, context_tasks: list = None):
    """Create the CrewAI Task for estimating trip budget and cost allocation."""
    if Task is None or agent is None:
        return None
    kwargs = {
        "description": (
            f"Build an itemized expense estimate for {user_request.get('travelers', 1)} traveler(s) "
            f"over {user_request.get('duration_days')} days within a target budget of "
            f"INR {user_request.get('budget_inr')}.\n"
            "Break down: Intercity Transport, Accommodation, Meals/Food, Activities & Entry Tickets, "
            "Local Transit, and 10% Contingency Extras. Clearly mark all prices as estimates."
        ),
        "expected_output": (
            "An itemized Budget Breakdown Table, budget compliance status, savings tips, "
            "and affordable adjustments if total estimates exceed the user's budget."
        ),
        "agent": agent,
    }
    if context_tasks:
        kwargs["context"] = context_tasks
    return Task(**kwargs)


def run_budget_planning(
    user_request: dict,
    destination_result: dict,
    activity_result: dict,
) -> dict:
    """
    Calculate itemized travel cost estimates and evaluate budget feasibility.
    All prices are explicitly tagged as estimates.
    """
    dest = destination_result["primary_destination"]
    route = destination_result["route_info"]
    daily_costs = dest.get("estimated_daily_cost_inr", {})

    budget_inr = int(user_request.get("budget_inr", 10000))
    duration_days = max(1, int(user_request.get("duration_days", 3)))
    travelers = max(1, int(user_request.get("travelers", 1)))
    nights = max(1, duration_days - 1)
    rooms = max(1, (travelers + 1) // 2)

    # Choose stay tier based on per-day available headroom
    per_day_budget = budget_inr / duration_days
    use_mid_stay = per_day_budget >= (daily_costs.get("mid_stay", 2400) * rooms + 2000)

    stay_rate = daily_costs.get("mid_stay" if use_mid_stay else "budget_stay", 1100)
    stay_tier = "Mid-Range Hotel / Boutique Stay" if use_mid_stay else "Budget Homestay / Hostel"

    intercity_transport = route["recommended_transport"]["roundtrip_inr"] * travelers
    accommodation = stay_rate * nights * rooms
    food = daily_costs.get("food_per_day", 550) * duration_days * travelers
    local_transport = daily_costs.get("local_transport_per_day", 450) * duration_days * rooms
    activities_cost = activity_result.get("estimated_activity_cost_per_person_inr", 600) * travelers

    subtotal = intercity_transport + accommodation + food + local_transport + activities_cost
    contingency = round(subtotal * 0.08)
    total_estimated = subtotal + contingency

    remaining = budget_inr - total_estimated
    within_budget = remaining >= 0

    optimization_tips = []
    if not within_budget:
        shortfall = abs(remaining)
        optimization_tips = [
            f"Estimated total (₹{total_estimated:,}) exceeds your ₹{budget_inr:,} budget by ₹{shortfall:,}.",
            "Switch intercity travel to overnight state bus or sleeper train to save 30-55% on transit.",
            "Choose shared dormitory hostels or homestays to trim accommodation by ~₹400-₹700/night.",
            f"Consider shortening trip by 1 day or selecting an affordable nearby destination like {destination_result['alternatives'][0]['name'] if destination_result.get('alternatives') else 'a closer hill/heritage town'}.",
        ]
    else:
        optimization_tips = [
            f"Comfortably within your ₹{budget_inr:,} budget with an estimated buffer of ₹{remaining:,}.",
            "Book intercity train/bus tickets 2 weeks early to lock in lower fares.",
            "All listed costs are estimates; verify live hotel and entry-ticket prices prior to booking.",
        ]

    breakdown = [
        {
            "category": "Intercity Transport (Roundtrip)",
            "details": f"{route['recommended_transport']['mode']} x {travelers} traveler(s)",
            "estimated_inr": intercity_transport,
            "is_estimate": True,
        },
        {
            "category": "Accommodation",
            "details": f"{stay_tier} ({nights} night(s), {rooms} room(s))",
            "estimated_inr": accommodation,
            "is_estimate": True,
        },
        {
            "category": "Meals & Local Food",
            "details": f"₹{daily_costs.get('food_per_day', 550)}/day x {duration_days} days x {travelers}",
            "estimated_inr": food,
            "is_estimate": True,
        },
        {
            "category": "Activities & Entry Tickets",
            "details": f"{len(activity_result.get('selected_activities', []))} planned experiences",
            "estimated_inr": activities_cost,
            "is_estimate": True,
        },
        {
            "category": "Local Transit (Autos/Rentals/Buses)",
            "details": f"₹{daily_costs.get('local_transport_per_day', 450)}/day x {duration_days} days",
            "estimated_inr": local_transport,
            "is_estimate": True,
        },
        {
            "category": "Contingency & Miscellaneous (~8%)",
            "details": "Buffer for tips, water, emergencies, or fare fluctuations",
            "estimated_inr": contingency,
            "is_estimate": True,
        },
    ]

    return {
        "target_budget_inr": budget_inr,
        "total_estimated_inr": total_estimated,
        "remaining_buffer_inr": remaining,
        "within_budget": within_budget,
        "stay_tier": stay_tier,
        "breakdown": breakdown,
        "optimization_tips": optimization_tips,
        "disclaimer": "All prices are AI/catalog estimates based on typical seasonal rates and are not confirmed live vendor quotes.",
    }
