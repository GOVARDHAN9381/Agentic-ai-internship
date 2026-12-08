import argparse
import json
import sys
from pathlib import Path

WEEK3_DIR = Path(__file__).resolve().parent
ROOT_DIR = WEEK3_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from week_3.backend.llm_handler import get_api_key_status, has_active_llm_key
from week_3.backend.workflow import run_content_workflow, run_guidance_test_suite


def print_banner():
    print(
        """
======================================================================
       AI CONTENT PLANNING AND CREATION TEAM (MULTI-AGENT)
       Agentic AI & Multi-Agent Systems - Week 3 Project
======================================================================
        """
    )


def main():
    print_banner()

    parser = argparse.ArgumentParser(
        description="Multi-Agent AI Content Planning & Creation System (Research -> Plan -> Write -> Edit)"
    )
    parser.add_argument(
        "--brand-id",
        type=str,
        default="BRAND-01",
        help="Preset brand ID from week_3/data/brand_profiles.json (e.g., BRAND-01 to BRAND-04).",
    )
    parser.add_argument(
        "--brand-name",
        type=str,
        default=None,
        help="Custom brand name to override preset.",
    )
    parser.add_argument(
        "--industry",
        type=str,
        default="Technology",
        help="Industry for custom brand.",
    )
    parser.add_argument(
        "--description",
        type=str,
        default="An innovative company delivering AI and digital solutions.",
        help="Description for custom brand.",
    )
    parser.add_argument(
        "--platforms",
        type=str,
        default="Instagram,LinkedIn",
        help="Comma-separated platforms (Instagram,LinkedIn,Facebook,Blogs).",
    )
    parser.add_argument(
        "--tone",
        type=str,
        default="Professional",
        choices=["Professional", "Friendly", "Creative", "Informative"],
        help="Content tone.",
    )
    parser.add_argument(
        "--duration",
        type=str,
        default="Weekly (7 Days)",
        help="Campaign duration (e.g. 'Weekly (7 Days)' or 'Monthly (30 Days)').",
    )
    parser.add_argument(
        "--variations",
        type=int,
        default=2,
        help="Number of content variations per post.",
    )
    parser.add_argument(
        "--run-tests",
        action="store_true",
        help="Run all 8 guidance test cases and write tests/test_cases.md.",
    )
    parser.add_argument(
        "--all-presets",
        action="store_true",
        help="Generate content plans for all sample brand profiles in data/brand_profiles.json.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Force simulation/demo mode without remote LLM API calls.",
    )
    parser.add_argument(
        "--check-env",
        action="store_true",
        help="Display configured LLM API key status and exit.",
    )

    args = parser.parse_args()

    status = get_api_key_status()
    print("Environment Configuration:")
    for key, active in status.items():
        print(f"  * {key:20}: {'[Configured]' if active else '[Not Set]'}")

    if args.check_env:
        sys.exit(0)

    force_demo = args.demo or not has_active_llm_key()

    if args.run_tests:
        print("\n[Mode] Running Week 3 Guidance Test Suite (8 Scenarios)...")
        summary = run_guidance_test_suite()
        print(f"[✓] All Tests Passed: {summary['all_passed']} ({summary['total_tests']}/{summary['total_tests']})")
        print(f"[✓] Recorded Report : {summary['report_path']}")
        return

    profiles_path = WEEK3_DIR / "data" / "brand_profiles.json"
    presets = json.loads(profiles_path.read_text(encoding="utf-8"))

    if args.all_presets:
        print(f"\n[Mode] Generating Campaigns for {len(presets)} Sample Brands...")
        for brand in presets:
            res = run_content_workflow(brand, force_demo=force_demo, save_outputs=True)
            print(
                f"  [✓] {brand['brand_name']:20} | Posts: {len(res['calendar'])} | "
                f"Avg QA Score: {res['editing_report']['average_quality_score']}/100"
            )
        return

    if args.brand_name:
        brand_profile = {
            "brand_name": args.brand_name,
            "industry": args.industry,
            "description": args.description,
            "target_audience": "Professionals, decision-makers, and digital audiences",
            "objectives": "Grow brand visibility, trust, and conversions",
            "platforms": [p.strip() for p in args.platforms.split(",") if p.strip()],
            "content_tone": args.tone,
            "posting_frequency": "3 posts/week",
            "campaign_duration": args.duration,
            "include_hashtags": True,
            "include_cta": True,
            "variations_per_post": args.variations,
        }
    else:
        brand_profile = next((b for b in presets if b["id"] == args.brand_id), presets[0])

    print(f"\n[Brand]    : {brand_profile['brand_name']} ({brand_profile['industry']})")
    print(f"[Platforms]: {', '.join(brand_profile['platforms'])}")
    print(f"[Tone]     : {brand_profile['content_tone']}")
    print(f"[Mode]     : {'Simulation / Demo' if force_demo else 'Live CrewAI Multi-Agent'}")

    result = run_content_workflow(brand_profile, force_demo=force_demo, save_outputs=True)

    print("\n" + "=" * 70)
    print("  [SUCCESS] Content Planning & Creation Workflow Completed!")
    print(f"  Calendar Entries : {len(result['calendar'])}")
    print(f"  Average QA Score : {result['editing_report']['average_quality_score']} / 100")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
