import argparse
import sys
from pathlib import Path

WEEK4_DIR = Path(__file__).resolve().parent
ROOT_DIR = WEEK4_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from week_4.backend.app import serve
from week_4.backend.llm_handler import get_api_key_status, has_active_llm_key
from week_4.backend.workflow import run_guidance_test_suite, run_travel_workflow


def print_banner():
    print(
        """
======================================================================
       AI TRAVEL PLANNING MULTI-AGENT SYSTEM
       Agentic AI & Multi-Agent Systems - Week 4 Project
======================================================================
        """
    )


def main():
    print_banner()

    parser = argparse.ArgumentParser(
        description="Multi-Agent AI Travel Planner (Destination -> Activity -> Budget -> Itinerary)"
    )
    parser.add_argument("--start", type=str, default="Coimbatore", help="Starting city")
    parser.add_argument("--preference", type=str, default="Hill Stations", help="Destination preference")
    parser.add_argument("--budget", type=int, default=10000, help="Target budget in INR")
    parser.add_argument("--duration", type=int, default=3, help="Trip duration in days")
    parser.add_argument("--travelers", type=int, default=1, help="Number of travelers")
    parser.add_argument(
        "--interests",
        type=str,
        default="Nature,Sightseeing,Photography",
        help="Comma-separated travel interests",
    )
    parser.add_argument("--run-tests", action="store_true", help="Execute all 6 guidance test cases")
    parser.add_argument("--serve", action="store_true", help="Start the web server (frontend + REST API)")
    parser.add_argument("--port", type=int, default=5004, help="Web server port")
    parser.add_argument("--demo", action="store_true", help="Force offline multi-agent simulation")
    parser.add_argument("--check-env", action="store_true", help="Print configured API keys and exit")

    args = parser.parse_args()

    status = get_api_key_status()
    print("Environment Configuration:")
    for key, active in status.items():
        print(f"  * {key:22}: {'[Configured]' if active else '[Not Set]'}")

    if args.check_env:
        sys.exit(0)

    if args.serve:
        serve(port=args.port)
        return

    if args.run_tests:
        print("\n[Mode] Running Week 4 Guidance Test Suite (6 Scenarios)...")
        summary = run_guidance_test_suite()
        print(f"[✓] All Tests Passed: {summary['all_passed']} ({summary['total_tests']}/{summary['total_tests']})")
        print(f"[✓] Recorded Report : {summary['report_path']}")
        return

    force_demo = args.demo or not has_active_llm_key()
    request_payload = {
        "start_location": args.start,
        "preference": args.preference,
        "budget_inr": args.budget,
        "duration_days": args.duration,
        "travelers": args.travelers,
        "interests": [i.strip() for i in args.interests.split(",") if i.strip()],
    }

    plan = run_travel_workflow(request_payload, force_demo=force_demo, save_outputs=True)
    dest = plan["destination_recommendation"]["primary_destination"]
    bud = plan["budget_plan"]

    print("\n" + "=" * 70)
    print(f"  Destination : {dest['name']} ({dest['state']})")
    print(f"  Duration    : {args.duration} Days | Travelers: {args.travelers}")
    print(f"  Est. Cost   : INR {bud['total_estimated_inr']:,} (Target: INR {args.budget:,})")
    print(f"  Budget Fit  : {'Within Budget' if bud['within_budget'] else 'Exceeds Budget - See Alternatives'}")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
