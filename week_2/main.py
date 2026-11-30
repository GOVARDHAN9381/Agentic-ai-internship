import argparse
import json
import sys
from pathlib import Path

# Add project root to path for imports
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from week_2.src.config import get_api_key_status, has_active_llm_key
from week_2.src.crew import process_support_ticket, run_batch_evaluation

def print_banner():
    banner = """
======================================================================
       MULTI-AGENT CUSTOMER SUPPORT & RESOLUTION SYSTEM               
       Agentic AI & Multi-Agent Systems - Week 2 Project              
======================================================================
    """
    print(banner)

def main():
    print_banner()

    parser = argparse.ArgumentParser(
        description="Autonomous Multi-Agent Customer Support System (Triage -> Response -> QA Audit)"
    )
    parser.add_argument(
        "--batch",
        action="store_true",
        help="Run batch test suite across all prepared sample customer support queries."
    )
    parser.add_argument(
        "--ticket-id",
        type=str,
        default="TICKET-101",
        help="Specific ticket ID to process from data/sample_questions.json (e.g., TICKET-101, TICKET-102)."
    )
    parser.add_argument(
        "--custom-query",
        type=str,
        default=None,
        help="Custom customer query text to process directly."
    )
    parser.add_argument(
        "--customer-name",
        type=str,
        default="Enterprise Client",
        help="Name of the customer for custom query."
    )
    parser.add_argument(
        "--customer-tier",
        type=str,
        default="Enterprise",
        choices=["Enterprise", "Pro", "Free"],
        help="Account tier of the customer."
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="week_2/outputs",
        help="Directory to save test results and response markdown files."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Force simulation mode without connecting to external LLM APIs."
    )
    parser.add_argument(
        "--check-env",
        action="store_true",
        help="Check configured LLM API keys and exit."
    )

    args = parser.parse_args()

    status = get_api_key_status()
    print("Environment Configuration:")
    for key, active in status.items():
        state = "[Configured]" if active else "[Not Set]"
        print(f"  * {key:20}: {state}")

    if args.check_env:
        sys.exit(0)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    force_demo = args.demo or not has_active_llm_key()

    if args.batch:
        samples_file = Path("week_2/data/sample_questions.json")
        print(f"\n[Mode] Running Batch Evaluation from: {samples_file}")
        run_batch_evaluation(str(samples_file), str(out_dir), force_demo=force_demo)
        return

    # Single Ticket Execution
    if args.custom_query:
        ticket_data = {
            "id": "CUSTOM-TICKET-01",
            "customer_name": args.customer_name,
            "customer_tier": args.customer_tier,
            "query": args.custom_query,
            "expected_category": "Technical Support"
        }
    else:
        samples_file = Path("week_2/data/sample_questions.json")
        questions = json.loads(samples_file.read_text(encoding="utf-8"))
        ticket_data = next((q for q in questions if q["id"] == args.ticket_id), questions[0])

    print(f"\n[Processing Ticket] : {ticket_data['id']}")
    print(f"[Customer]          : {ticket_data['customer_name']} ({ticket_data['customer_tier']})")
    print(f"[Query]             : {ticket_data['query']}")
    print(f"[Mode]              : {'Simulation / Demo' if force_demo else 'Live LLM Multi-Agent'}")

    out_file = out_dir / f"response_{ticket_data['id']}.md"
    result = process_support_ticket(ticket_data, output_path=str(out_file), force_demo=force_demo)

    print("\n" + "="*75)
    print("  [SUCCESS] Customer Support Multi-Agent Pipeline Completed!")
    print(f"  Category: {result.get('category')} | QA Score: {result.get('qa_score')}/100")
    print(f"  Saved to: {out_file.resolve()}")
    print("="*75 + "\n")

if __name__ == "__main__":
    main()
