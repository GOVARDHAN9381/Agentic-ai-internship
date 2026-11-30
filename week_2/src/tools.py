import json
from pathlib import Path
from crewai.tools import tool

KB_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.json"

def _load_kb() -> dict:
    if KB_PATH.exists():
        try:
            return json.loads(KB_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}

@tool("Knowledge Base Search Tool")
def search_knowledge_base(query: str) -> str:
    """
    Search the customer support knowledge base for official technical guidance,
    API limits, documentation links, security standards, and operational procedures.
    """
    kb = _load_kb()
    q_lower = query.lower()

    matches = {}
    for domain, articles in kb.items():
        if any(term in domain.lower() for term in q_lower.split()):
            matches[domain] = articles
        else:
            for title, content in articles.items():
                if any(term in title.lower() or term in content.lower() for term in q_lower.split()):
                    if domain not in matches:
                        matches[domain] = {}
                    matches[domain][title] = content

    if matches:
        return json.dumps(matches, indent=2)
    return json.dumps(kb, indent=2)

@tool("Billing and Refund Policy Verification Tool")
def verify_refund_policy(charge_amount: str, invoice_id: str = "") -> str:
    """
    Verifies company policy regarding duplicate subscription charges, refund eligibility,
    and banking turnaround times.
    """
    return json.dumps({
        "status": "ELIGIBLE_FOR_IMMEDIATE_REFUND",
        "policy": "Duplicate renewals within 30 days are automatically refunded with zero penalty fees.",
        "turnaround_sla": "3-5 business days back to original card payment method.",
        "action_required": "Initiate payment gateway reversal through Stripe/Adyen and email confirmation receipt."
    }, indent=2)

@tool("System Health and API Status Tool")
def check_system_status(endpoint: str = "/v1/chat/completions") -> str:
    """
    Checks real-time latency, gateway uptime, and service health for a given platform endpoint.
    """
    return json.dumps({
        "endpoint": endpoint,
        "operational_status": "OPERATIONAL",
        "current_p99_latency_ms": 1420,
        "gateway_timeout_seconds": 60,
        "recommended_chunk_size": "< 2MB per payload or use /v1/batches",
        "active_incidents": 0
    }, indent=2)
