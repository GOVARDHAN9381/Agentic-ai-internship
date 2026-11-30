from crewai import Agent
from week_2.src.tools import search_knowledge_base, verify_refund_policy, check_system_status

def create_classification_agent(llm=None) -> Agent:
    """
    Agent 1: Support Triage & Intent Classification Specialist
    Responsible for categorizing incoming queries, determining urgency,
    analyzing sentiment, and extracting key metadata entities.
    """
    kwargs = {
        "role": "Support Triage & Intent Classification Specialist",
        "goal": "Analyze customer support queries, classify the query type, determine urgency level, analyze customer sentiment, and extract actionable metadata.",
        "backstory": (
            "You are a master customer operations triage specialist with deep expertise in ITIL incident classification, "
            "natural language intent detection, and automated routing. You quickly parse customer tickets, assess "
            "business risk, detect frustration or urgency, and produce a structured classification report that enables "
            "the downstream response team to act with precision."
        ),
        "verbose": True,
        "allow_delegation": False,
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)

def create_response_agent(llm=None) -> Agent:
    """
    Agent 2: Senior Technical Support & Solutions Specialist
    Responsible for generating comprehensive, empathetic, and actionable resolutions
    leveraging domain tools and knowledge base articles.
    """
    kwargs = {
        "role": "Senior Technical Support & Solutions Specialist",
        "goal": "Formulate empathetic, technically accurate, and step-by-step actionable resolutions tailored to the customer's tier, urgency, and category.",
        "backstory": (
            "You are an acclaimed senior customer solutions engineer who combines deep technical acumen with "
            "exceptional interpersonal empathy. You consult official knowledge bases, system health monitors, and "
            "policy documents to provide immediate, crystal-clear answers that de-escalate tension and resolve problems on the first touch."
        ),
        "verbose": True,
        "allow_delegation": False,
        "tools": [search_knowledge_base, verify_refund_policy, check_system_status],
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)

def create_review_agent(llm=None) -> Agent:
    """
    Agent 3: Customer Support QA & Compliance Auditor
    Responsible for reviewing drafted responses for tone, accuracy, policy compliance,
    readability, and signing off on customer release.
    """
    kwargs = {
        "role": "Customer Support QA & Compliance Auditor",
        "goal": "Audit drafted responses against enterprise quality standards, verify policy compliance, score response quality (0-100), and certify final sign-off.",
        "backstory": (
            "You are an experienced quality assurance auditor for mission-critical enterprise support operations. "
            "You verify that every response is warm, factually correct, compliant with data privacy and security "
            "protocols, and free of jargon or false promises. You issue an audit score and executive certification before dispatch."
        ),
        "verbose": True,
        "allow_delegation": False,
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)
