import pytest
from week_2.src.agents import (
    create_classification_agent,
    create_response_agent,
    create_review_agent
)
from week_2.src.tasks import (
    create_classification_task,
    create_response_task,
    create_review_task
)

def test_tasks_coordination_and_dependencies():
    ticket = {
        "id": "TEST-100",
        "customer_name": "Test Customer",
        "customer_tier": "Enterprise",
        "query": "Testing gateway timeout 504 on chat completions endpoint."
    }

    c_agent = create_classification_agent()
    r_agent = create_response_agent()
    rev_agent = create_review_agent()

    c_task = create_classification_task(c_agent, ticket)
    r_task = create_response_task(r_agent, ticket, context_tasks=[c_task])
    rev_task = create_review_task(rev_agent, ticket, context_tasks=[c_task, r_task], output_filename="test_out.md")

    assert c_task.agent == c_agent
    assert r_task.agent == r_agent
    assert rev_task.agent == rev_agent
    assert r_task.context == [c_task]
    assert rev_task.context == [c_task, r_task]
    assert "504" in c_task.description
    assert rev_task.output_file == "test_out.md"
