import pytest
from week_2.src.agents import (
    create_classification_agent,
    create_response_agent,
    create_review_agent
)

def test_classification_agent_creation():
    agent = create_classification_agent()
    assert agent is not None
    assert agent.role == "Support Triage & Intent Classification Specialist"
    assert "triage" in agent.backstory.lower()
    assert agent.verbose is True

def test_response_agent_creation():
    agent = create_response_agent()
    assert agent is not None
    assert agent.role == "Senior Technical Support & Solutions Specialist"
    assert len(agent.tools) == 3
    assert "solutions engineer" in agent.backstory.lower()

def test_review_agent_creation():
    agent = create_review_agent()
    assert agent is not None
    assert agent.role == "Customer Support QA & Compliance Auditor"
    assert "quality assurance" in agent.backstory.lower()
