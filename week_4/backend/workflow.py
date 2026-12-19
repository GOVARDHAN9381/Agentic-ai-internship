import json
import sqlite3
import time
from datetime import date, datetime
from pathlib import Path

from week_4.backend.llm_handler import (
    get_configured_llm,
    has_active_llm_key,
    is_crewai_available,
)
from week_4.backend.destination_agent import (
    create_destination_agent,
    create_destination_task,
    run_destination_recommendation,
)
from week_4.backend.activity_agent import (
    create_activity_agent,
    create_activity_task,
    run_activity_planning,
)
from week_4.backend.budget_agent import (
    create_budget_agent,
    create_budget_task,
    run_budget_planning,
)
from week_4.backend.itinerary_agent import (
    create_itinerary_agent,
    create_itinerary_task,
    run_itinerary_planning,
)


WEEK4_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = WEEK4_DIR / "data"
OUTPUTS_DIR = WEEK4_DIR / "outputs"


def _save_trip_history(plan: dict, db_path: Path = None) -> int:
    """Persist generated itinerary summary in SQLite without storing personal credentials."""
    target_db = db_path or (DATA_DIR / "travel_history.db")
    target_db.parent.mkdir(parents=True, exist_ok=True)
    req = plan["user_request"]
    dest = plan["destination_recommendation"]["primary_destination"]
    budget = plan["budget_plan"]

    with sqlite3.connect(target_db) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS trips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_location TEXT,
                destination_name TEXT,
                duration_days INTEGER,
                target_budget_inr INTEGER,
                estimated_cost_inr INTEGER,
                created_at TEXT,
                plan_json TEXT
            )
            """
        )
        cur = conn.execute(
            """
            INSERT INTO trips (
                start_location, destination_name, duration_days,
                target_budget_inr, estimated_cost_inr, created_at, plan_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                req.get("start_location"),
                dest.get("name"),
                req.get("duration_days"),
                budget.get("target_budget_inr"),
                budget.get("total_estimated_inr"),
                datetime.now().isoformat(timespec="seconds"),
                json.dumps(plan),
            ),
        )
        conn.commit()
        return cur.lastrowid


def list_trip_history(db_path: Path = None) -> list:
    target_db = db_path or (DATA_DIR / "travel_history.db")
    if not target_db.exists():
        return []
    with sqlite3.connect(target_db) as conn:
        rows = conn.execute(
            "SELECT id, start_location, destination_name, duration_days, target_budget_inr, estimated_cost_inr, created_at FROM trips ORDER BY id DESC LIMIT 20"
        ).fetchall()
    return [
        {
            "id": r[0],
            "start_location": r[1],
            "destination_name": r[2],
            "duration_days": r[3],
            "target_budget_inr": r[4],
            "estimated_cost_inr": r[5],
            "created_at": r[6],
        }
        for r in rows
    ]


def build_travel_crew(user_request: dict):
    """
    Construct the 4-agent CrewAI pipeline:
    Destination Agent -> Activity Agent -> Budget Agent -> Itinerary Agent
    """
    if not is_crewai_available():
        return None, (), ()

    from crewai import Crew, Process

    llm = get_configured_llm(temperature=0.5)
    dest_agent = create_destination_agent(llm=llm)
    act_agent = create_activity_agent(llm=llm)
    bud_agent = create_budget_agent(llm=llm)
    itin_agent = create_itinerary_agent(llm=llm)

    t_dest = create_destination_task(dest_agent, user_request)
    t_act = create_activity_task(act_agent, user_request, context_tasks=[t_dest])
    t_bud = create_budget_task(bud_agent, user_request, context_tasks=[t_dest, t_act])
    t_itin = create_itinerary_task(itin_agent, user_request, context_tasks=[t_dest, t_act, t_bud])

    crew = Crew(
        agents=[dest_agent, act_agent, bud_agent, itin_agent],
        tasks=[t_dest, t_act, t_bud, t_itin],
        process=Process.sequential,
        verbose=True,
    )
    return crew, (dest_agent, act_agent, bud_agent, itin_agent), (t_dest, t_act, t_bud, t_itin)


def export_itinerary_markdown(plan: dict) -> str:
    """Format the full multi-agent travel plan into a clean, downloadable Markdown document."""
    req = plan["user_request"]
    dest_rec = plan["destination_recommendation"]
    dest = dest_rec["primary_destination"]
    route = dest_rec["route_info"]
    weather = dest_rec["weather_info"]
    budget = plan["budget_plan"]
    itinerary = plan["itinerary"]

    lines = [
        f"# Personalized Travel Plan: {dest['name']} ({dest['state']})",
        "",
        f"**Origin:** {req.get('start_location')} | **Duration:** {req.get('duration_days')} Days | "
        f"**Travelers:** {req.get('travelers', 1)} | **Target Budget:** ₹{req.get('budget_inr'):,}  ",
        f"**Preference:** {req.get('preference')} | **Interests:** {', '.join(req.get('interests', []))}  ",
        f"**Pipeline Mode:** {plan.get('execution_mode')}  ",
        "",
        "---",
        "",
        "## 1. Destination Recommendation & Travel Information",
        f"- **Selected Destination:** {dest['name']} ({', '.join(dest['categories'])})",
        f"- **Distance & Travel Time:** {route['distance_km']} km (~{route['estimated_travel_hours']} hours) — *{route['data_source']}*",
        f"- **Recommended Transport:** {route['recommended_transport']['mode']} (Est. Roundtrip: ₹{route['recommended_transport']['roundtrip_inr']:,}/person)",
        f"- **Seasonal Weather:** {weather['avg_temp_c']} — {weather['weather_summary']} (*{weather['data_source']}*)",
        f"- **Safety & Advisory:** {weather['safety_advisory']}",
    ]

    if dest_rec.get("budget_warning"):
        lines.extend(["", f"> ⚠️ **Budget Notice:** {dest_rec['budget_warning']}"])

    if dest_rec.get("alternatives"):
        lines.append("\n**Alternative Destinations Considered:**")
        for alt in dest_rec["alternatives"]:
            status = "Within Budget ✅" if alt["within_budget"] else "Over Budget ⚠️"
            lines.append(
                f"- **{alt['name']}** ({alt['state']}) — ~{alt['distance_km']} km ({alt['travel_hours']}h) | "
                f"Est. from ₹{alt['estimated_min_cost_inr']:,} ({status})"
            )

    lines.extend([
        "",
        "---",
        "",
        "## 2. Estimated Budget Breakdown",
        f"*Disclaimer: {budget['disclaimer']}*",
        "",
        "| Expense Category | Details | Estimated Cost (INR) |",
        "| :--- | :--- | ---: |",
    ])
    for row in budget["breakdown"]:
        lines.append(f"| {row['category']} | {row['details']} | ₹{row['estimated_inr']:,} |")

    lines.append(f"| **Total Estimated Cost** | **{budget['stay_tier']}** | **₹{budget['total_estimated_inr']:,}** |")
    lines.append("")
    for tip in budget["optimization_tips"]:
        lines.append(f"- {tip}")

    lines.extend(["", "---", "", "## 3. Day-by-Day Itinerary"])
    for day in itinerary:
        lines.extend([
            f"### Day {day['day']} ({day['date']}) — {day['theme']}",
            f"*Weather Forecast Note:* {day['weather_note']}",
            "",
        ])
        for slot in day["slots"]:
            cost_str = f" *(Est. ₹{slot['est_cost_inr']:,})*" if slot.get("est_cost_inr", 0) > 0 else ""
            lines.append(f"- **{slot['time_block']} — {slot['title']}**{cost_str}: {slot['details']}")
        lines.append("")

    return "\n".join(lines)


def run_travel_workflow(
    user_request: dict,
    force_demo: bool = False,
    save_outputs: bool = True,
    start_date: date = None,
) -> dict:
    """
    Execute the sequential 4-agent travel planning pipeline:
    User Preferences -> Destination Agent -> Activity Agent -> Budget Agent -> Itinerary Agent
    """
    normalized_request = {
        "start_location": user_request.get("start_location", "Coimbatore"),
        "preference": user_request.get("preference", "Hill Stations"),
        "budget_inr": int(user_request.get("budget_inr", 10000)),
        "duration_days": max(1, int(user_request.get("duration_days", 3))),
        "travelers": max(1, int(user_request.get("travelers", 1))),
        "interests": user_request.get("interests") or ["Nature", "Sightseeing", "Photography"],
        "transport_preference": user_request.get("transport_preference", "Any"),
        "selected_destination_id": user_request.get("selected_destination_id"),
        "excluded_activities": user_request.get("excluded_activities", []),
    }

    # Agent 1: Destination Recommendation Agent
    dest_result = run_destination_recommendation(normalized_request)

    # Agent 2: Activity Planning Agent
    act_result = run_activity_planning(normalized_request, dest_result)

    # Agent 3: Budget Planning Agent
    budget_result = run_budget_planning(normalized_request, dest_result, act_result)

    # Agent 4: Itinerary Planning Agent
    itinerary = run_itinerary_planning(
        normalized_request,
        dest_result,
        act_result,
        budget_result,
        start_date=start_date,
    )

    execution_mode = "Multi-Agent Pipeline (Verified Catalog + AI Estimator)"
    live_crew_transcript = None

    if not force_demo and has_active_llm_key() and is_crewai_available():
        try:
            crew, _, _ = build_travel_crew(normalized_request)
            if crew is not None:
                live_crew_transcript = str(crew.kickoff())
                execution_mode = "Live CrewAI LLM Multi-Agent Pipeline"
        except Exception as exc:
            live_crew_transcript = f"Fallback to structured pipeline after live LLM notice: {exc}"

    plan = {
        "user_request": normalized_request,
        "execution_mode": execution_mode,
        "agent_trace": [
            {
                "agent": "1. Destination Recommendation Agent",
                "status": "Completed",
                "summary": (
                    f"Recommended {dest_result['primary_destination']['name']} "
                    f"({dest_result['route_info']['distance_km']} km from {normalized_request['start_location']})"
                ),
            },
            {
                "agent": "2. Activity Planning Agent",
                "status": "Completed",
                "summary": f"Curated {len(act_result['selected_activities'])} activities matching {', '.join(normalized_request['interests'])}",
            },
            {
                "agent": "3. Budget Planning Agent",
                "status": "Completed",
                "summary": (
                    f"Estimated total ₹{budget_result['total_estimated_inr']:,} vs. target ₹{normalized_request['budget_inr']:,} "
                    f"({'Within Budget' if budget_result['within_budget'] else 'Adjustment Suggested'})"
                ),
            },
            {
                "agent": "4. Itinerary Planning Agent",
                "status": "Completed",
                "summary": f"Generated {len(itinerary)}-day timed schedule with weather & safety advisories",
            },
        ],
        "destination_recommendation": dest_result,
        "activity_plan": act_result,
        "budget_plan": budget_result,
        "itinerary": itinerary,
        "live_crew_transcript": live_crew_transcript,
    }

    plan["markdown_export"] = export_itinerary_markdown(plan)

    if save_outputs:
        _save_trip_history(plan)
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
        safe_dest = "".join(
            ch if ch.isalnum() else "_" for ch in dest_result["primary_destination"]["name"].lower()
        ).strip("_")
        (OUTPUTS_DIR / f"trip_{safe_dest}_{normalized_request['duration_days']}d.md").write_text(
            plan["markdown_export"],
            encoding="utf-8",
        )

    return plan


def run_guidance_test_suite(output_dir: str = None) -> dict:
    """
    Execute all 6 sample test cases from the Week 4 guidance table and record results in tests/test_cases.md.
    """
    cases = [
        (
            "TC-01",
            "₹10,000, 3 days, nature and sightseeing (Coimbatore -> Hill stations)",
            {
                "start_location": "Coimbatore",
                "preference": "Hill Stations",
                "budget_inr": 10000,
                "duration_days": 3,
                "travelers": 1,
                "interests": ["Nature", "Sightseeing", "Photography"],
            },
            lambda r: r["budget_plan"]["within_budget"] and len(r["itinerary"]) == 3,
        ),
        (
            "TC-02",
            "₹25,000, 5 days, adventure and trekking",
            {
                "start_location": "Coimbatore",
                "preference": "Adventure",
                "budget_inr": 25000,
                "duration_days": 5,
                "travelers": 1,
                "interests": ["Adventure", "Trekking", "Nature"],
            },
            lambda r: r["budget_plan"]["within_budget"] and len(r["itinerary"]) == 5,
        ),
        (
            "TC-03",
            "₹5,000, 2 days, from Coimbatore",
            {
                "start_location": "Coimbatore",
                "preference": "Hill Stations",
                "budget_inr": 5000,
                "duration_days": 2,
                "travelers": 1,
                "interests": ["Nature", "Photography"],
            },
            lambda r: (
                r["destination_recommendation"]["route_info"]["distance_km"] <= 200
                and r["budget_plan"]["within_budget"]
                and len(r["itinerary"]) == 2
            ),
        ),
        (
            "TC-04",
            "₹15,000, 4 days, beaches and food",
            {
                "start_location": "Coimbatore",
                "preference": "Beaches",
                "budget_inr": 15000,
                "duration_days": 4,
                "travelers": 1,
                "interests": ["Beaches", "Food", "Photography"],
            },
            lambda r: (
                "Beaches" in r["destination_recommendation"]["primary_destination"]["categories"]
                and len(r["itinerary"]) == 4
                and r["budget_plan"]["within_budget"]
            ),
        ),
        (
            "TC-05",
            "Very low budget (₹2,000), expensive/distant preference (5 days)",
            {
                "start_location": "Coimbatore",
                "preference": "Adventure",
                "budget_inr": 2000,
                "duration_days": 5,
                "travelers": 1,
                "interests": ["Adventure", "Trekking"],
                "selected_destination_id": "DEST-RISHIKESH",
            },
            lambda r: (
                not r["budget_plan"]["within_budget"]
                and bool(r["destination_recommendation"]["budget_warning"])
                and len(r["budget_plan"]["optimization_tips"]) >= 3
            ),
        ),
    ]

    recorded = []
    for tid, desc, req, check_fn in cases:
        res = run_travel_workflow(req, force_demo=True, save_outputs=False)
        passed = bool(check_fn(res))
        recorded.append((tid, desc, req, res, passed))

    # TC-06: Duration changed from 3 to 5 days -> regenerated itinerary for 5 days
    req_3d = dict(cases[0][2])
    req_5d = dict(req_3d)
    req_5d["duration_days"] = 5
    res_3d = run_travel_workflow(req_3d, force_demo=True, save_outputs=False)
    res_5d = run_travel_workflow(req_5d, force_demo=True, save_outputs=False)
    p6 = len(res_3d["itinerary"]) == 3 and len(res_5d["itinerary"]) == 5
    recorded.append(("TC-06", "Duration changed from 3 to 5 days (Regenerate)", req_5d, res_5d, p6))

    # Write tests/test_cases.md
    lines = [
        "# Week 4: AI Travel Planning Multi-Agent System — Test Cases & Results",
        "",
        f"**Execution Timestamp:** {time.strftime('%Y-%m-%d %H:%M:%S')}  ",
        "**Test Scope:** Budget Feasibility, Origin Distance, Multi-Interest Matching, Low-Budget Warnings, and Plan Regeneration",
        "",
        "## 1. Sample Test Table",
        "",
        "| Test ID | Input Scenario | Primary Destination | Est. Cost vs Budget | Itinerary Days | Result |",
        "| :--- | :--- | :--- | :--- | :---: | :---: |",
    ]

    for tid, desc, req, res, passed in recorded:
        dest_name = res["destination_recommendation"]["primary_destination"]["name"]
        est = res["budget_plan"]["total_estimated_inr"]
        tgt = req["budget_inr"]
        days_cnt = len(res["itinerary"])
        status = "PASS ✅" if passed else "FAIL ❌"
        lines.append(
            f"| **{tid}** | {desc} | {dest_name} | ₹{est:,} / ₹{tgt:,} | {days_cnt} Days | **{status}** |"
        )

    lines.extend(["", "---", "", "## 2. Detailed Case Outputs", ""])
    for tid, desc, req, res, _ in recorded:
        dest = res["destination_recommendation"]["primary_destination"]
        bud = res["budget_plan"]
        lines.extend([
            f"### {tid}: {desc}",
            f"- **Recommended Destination:** {dest['name']} ({dest['state']})",
            f"- **Route & Transit:** {res['destination_recommendation']['route_info']['distance_km']} km via {res['destination_recommendation']['route_info']['recommended_transport']['mode']}",
            f"- **Estimated Cost:** ₹{bud['total_estimated_inr']:,} (Target: ₹{req['budget_inr']:,}) — {'Within Budget' if bud['within_budget'] else 'Over Budget (Alternatives Provided)'}",
            f"- **First Optimization Note:** {bud['optimization_tips'][0]}",
            "",
        ])

    target_dir = Path(output_dir) if output_dir else (WEEK4_DIR / "tests")
    target_dir.mkdir(parents=True, exist_ok=True)
    report_path = target_dir / "test_cases.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")

    # Save sample_itineraries.json with 3 flagship itineraries
    sample_file = DATA_DIR / "sample_itineraries.json"
    sample_payload = [
        {
            "sample_id": recorded[0][0],
            "scenario": recorded[0][1],
            "destination": recorded[0][3]["destination_recommendation"]["primary_destination"]["name"],
            "estimated_cost_inr": recorded[0][3]["budget_plan"]["total_estimated_inr"],
            "itinerary": recorded[0][3]["itinerary"],
        },
        {
            "sample_id": recorded[1][0],
            "scenario": recorded[1][1],
            "destination": recorded[1][3]["destination_recommendation"]["primary_destination"]["name"],
            "estimated_cost_inr": recorded[1][3]["budget_plan"]["total_estimated_inr"],
            "itinerary": recorded[1][3]["itinerary"],
        },
        {
            "sample_id": recorded[3][0],
            "scenario": recorded[3][1],
            "destination": recorded[3][3]["destination_recommendation"]["primary_destination"]["name"],
            "estimated_cost_inr": recorded[3][3]["budget_plan"]["total_estimated_inr"],
            "itinerary": recorded[3][3]["itinerary"],
        },
    ]
    sample_file.write_text(json.dumps(sample_payload, indent=2), encoding="utf-8")

    return {
        "all_passed": all(r[4] for r in recorded),
        "total_tests": len(recorded),
        "report_path": str(report_path),
    }
