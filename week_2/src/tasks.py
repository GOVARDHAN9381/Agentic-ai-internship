import json
from crewai import Task, Agent

def create_classification_task(agent: Agent, ticket_data: dict) -> Task:
    """
    Task 1: Ticket Triage and Intent Classification
    Assigned to the Support Triage Specialist.
    """
    query_text = ticket_data.get("query", "")
    customer_name = ticket_data.get("customer_name", "Valued Customer")
    customer_tier = ticket_data.get("customer_tier", "Standard")

    return Task(
        description=(
            f"Analyze the following incoming customer ticket:\n"
            f"- Customer: {customer_name}\n"
            f"- Account Tier: {customer_tier}\n"
            f"- Message Content: \"{query_text}\"\n\n"
            "Your triage assignment:\n"
            "1. Classify the inquiry into one of: 'Technical Support', 'Billing & Refund', 'Product & Security', 'Account Security', 'General & Onboarding'.\n"
            "2. Determine the Urgency Level: 'Critical', 'High', 'Medium', or 'Low' (consider customer tier and business impact).\n"
            "3. Assess Customer Sentiment (e.g. Frustrated, Panicked, Inquisitive, Neutral).\n"
            "4. Extract critical technical and financial entities (e.g. status codes, API endpoints, invoice numbers, amounts, dates).\n"
            "5. Formulate concise routing instructions for the Response Agent.\n"
            "Provide your findings in a structured Markdown Triage Summary."
        ),
        expected_output=(
            "A structured Triage Assessment with Category, Urgency, Sentiment, Extracted Entities, "
            "and Actionable Guidance for the response specialist."
        ),
        agent=agent
    )

def create_response_task(agent: Agent, ticket_data: dict, context_tasks: list = None) -> Task:
    """
    Task 2: Solution & Response Formulation
    Assigned to the Senior Technical Support & Solutions Specialist.
    """
    query_text = ticket_data.get("query", "")
    customer_name = ticket_data.get("customer_name", "Valued Customer")
    customer_tier = ticket_data.get("customer_tier", "Standard")

    task_kwargs = {
        "description": (
            f"Formulate a definitive resolution for {customer_name} ({customer_tier} Tier) based on their ticket:\n"
            f"Query: \"{query_text}\"\n\n"
            "Guidelines:\n"
            "1. Address the customer respectfully and empathetically, acknowledging their tier and urgency.\n"
            "2. Utilize the Knowledge Base Search Tool, Refund Verification Tool, or System Status Tool to ensure 100% technical and policy accuracy.\n"
            "3. Provide clear, structured, step-by-step instructions or direct resolutions.\n"
            "4. Offer proactive workarounds and timeline expectations (e.g. refund processing time, SLA response commitments).\n"
            "5. Ensure the tone is calm, reassuring, and professional."
        ),
        "expected_output": (
            "A complete, empathetic, publication-ready customer support reply containing an empathetic greeting, "
            "clear diagnostic/policy explanation, numbered resolution steps, and next actions."
        ),
        "agent": agent
    }
    if context_tasks:
        task_kwargs["context"] = context_tasks
    return Task(**task_kwargs)

def create_review_task(agent: Agent, ticket_data: dict, context_tasks: list = None, output_filename: str = None) -> Task:
    """
    Task 3: Quality Assurance, Policy Audit, and Final Sign-Off
    Assigned to the Support QA & Compliance Auditor.
    """
    task_kwargs = {
        "description": (
            "Audit the drafted customer response against the triage evaluation and enterprise support standards:\n"
            "1. Tone & Empathy Check: Does the response de-escalate tension and appropriately match the customer's sentiment?\n"
            "2. Policy & Security Adherence: Are refund terms accurate? Does it safeguard sensitive credentials (e.g. not bypassing security on MFA)?\n"
            "3. Actionability & Clarity: Are instructions unambiguous and easy for the customer to follow?\n"
            "4. Calculate a Quality Audit Score from 1 to 100.\n"
            "5. Append an official 'QA & Compliance Audit Certificate' block summarizing the audit metrics.\n"
            "Deliver the final verified customer response."
        ),
        "expected_output": (
            "The final polished customer response followed by a formal QA Audit Block with Quality Score (1-100), "
            "SLA Compliance Status, and Auditor Sign-Off."
        ),
        "agent": agent
    }
    if context_tasks:
        task_kwargs["context"] = context_tasks
    if output_filename:
        task_kwargs["output_file"] = output_filename
    return Task(**task_kwargs)
