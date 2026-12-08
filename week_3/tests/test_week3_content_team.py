from pathlib import Path
import pytest

from week_3.backend.research_agent import create_research_agent, run_research_simulation
from week_3.backend.planning_agent import create_planning_agent, run_planning_simulation
from week_3.backend.writing_agent import create_writing_agent, run_writing_simulation
from week_3.backend.editing_agent import (
    create_editing_agent,
    correct_text_mistakes,
    run_editing_simulation,
)
from week_3.backend.calendar_generator import generate_content_calendar, calendar_to_dataframe
from week_3.backend.content_manager import ContentManager
from week_3.backend.workflow import (
    build_content_crew,
    run_content_workflow,
    run_guidance_test_suite,
)


def test_four_crewai_agents_and_tasks_creation():
    brand = {
        "brand_name": "Skillinf",
        "industry": "Technology and Education",
        "description": "AI internship platform",
        "target_audience": "Students",
        "platforms": ["Instagram", "LinkedIn"],
        "content_tone": "Informative",
    }
    crew, agents, tasks = build_content_crew(brand)
    assert crew is not None
    assert len(agents) == 4
    assert len(tasks) == 4
    assert agents[0].role == "Brand & Market Research Strategist"
    assert agents[1].role == "Lead Content Strategist & Calendar Planner"
    assert agents[2].role == "Senior Multi-Platform Copywriter & Content Creator"
    assert agents[3].role == "Chief Content Editor & Brand Quality Auditor"


def test_skillinf_instagram_campaign():
    brand = {
        "brand_name": "Skillinf",
        "industry": "Technology and Education",
        "description": "Online internship and project-based AI learning platform.",
        "target_audience": "Students and aspiring developers",
        "platforms": ["Instagram"],
        "content_tone": "Informative",
        "posting_frequency": "3 posts/week",
        "campaign_duration": "Weekly (7 Days)",
        "include_hashtags": True,
        "include_cta": True,
        "variations_per_post": 1,
    }
    result = run_content_workflow(brand, force_demo=True, save_outputs=False)
    assert result["research"]["domain_key"] == "edtech"
    assert len(result["calendar"]) == 3
    assert all(d["platform"] == "Instagram" for d in result["edited_drafts"])
    assert all(len(d["hashtags"]) > 0 for d in result["edited_drafts"])


def test_clothing_store_facebook_friendly_tone():
    brand = {
        "brand_name": "ThreadCraft Apparel",
        "industry": "E-commerce & Fashion",
        "description": "An online clothing store offering seasonal essentials.",
        "target_audience": "Online shoppers",
        "platforms": ["Facebook"],
        "content_tone": "Friendly",
        "posting_frequency": "3 posts/week",
        "campaign_duration": "Weekly (7 Days)",
        "include_hashtags": True,
        "include_cta": True,
        "variations_per_post": 1,
    }
    result = run_content_workflow(brand, force_demo=True, save_outputs=False)
    assert result["research"]["domain_key"] == "ecommerce_fashion"
    assert any(c["category"] == "Promotional" for c in result["calendar"])
    assert all(d["tone"] == "Friendly" for d in result["edited_drafts"])
    assert all("hey " in d["body"].lower() for d in result["edited_drafts"])


def test_software_company_linkedin_monthly_professional():
    brand = {
        "brand_name": "ApexCode Systems",
        "industry": "Software Development",
        "description": "A software development company specializing in enterprise APIs.",
        "target_audience": "CTOs and VPs of Engineering",
        "platforms": ["LinkedIn"],
        "content_tone": "Professional",
        "posting_frequency": "3 posts/week",
        "campaign_duration": "Monthly (30 Days)",
        "include_hashtags": True,
        "include_cta": True,
        "variations_per_post": 1,
    }
    result = run_content_workflow(brand, force_demo=True, save_outputs=False)
    assert len(result["calendar"]) >= 6
    assert all(d["platform"] == "LinkedIn" for d in result["edited_drafts"])
    assert all(d["tone"] == "Professional" and d["tone_verified"] for d in result["edited_drafts"])


def test_five_non_repetitive_variations():
    brand = {
        "brand_name": "NovaStack Labs",
        "industry": "Technology",
        "description": "A technology company offering AI and web development services.",
        "target_audience": "Startup founders",
        "platforms": ["Instagram"],
        "content_tone": "Creative",
        "posting_frequency": "3 posts/week",
        "campaign_duration": "Weekly (7 Days)",
        "variations_per_post": 5,
    }
    result = run_content_workflow(brand, force_demo=True, save_outputs=False)
    variations = result["edited_drafts"][0]["variations"]
    assert len(variations) == 5
    headlines = {v["headline"] for v in variations}
    assert len(headlines) == 5


def test_editing_agent_grammar_and_spelling_correction():
    flawed = "helo, we is excited to launch teh new AI platfrom that definately helps bussiness acheive goals"
    fixed, fixes = correct_text_mistakes(flawed)
    assert "teh" not in fixed.lower()
    assert "definitely" in fixed.lower()
    assert "business" in fixed.lower()
    assert "achieve" in fixed.lower()
    assert "we are" in fixed.lower()
    assert len(fixes) >= 5


def test_content_manager_edit_approve_and_persistence(tmp_path):
    manager = ContentManager(data_dir=tmp_path)
    brand = {
        "brand_name": "Skillinf",
        "industry": "Education",
        "description": "Tech internships",
        "target_audience": "Students",
        "platforms": ["Instagram"],
        "content_tone": "Informative",
        "posting_frequency": "3 posts/week",
        "campaign_duration": "Weekly (7 Days)",
    }
    result = run_content_workflow(brand, force_demo=True, save_outputs=False)
    updated_cal = manager.update_calendar_entry(
        result["calendar"],
        entry_id="CAL-01",
        new_topic="Updated Custom Topic",
        new_date="2026-12-15",
        approval_status="Approved ✅",
    )
    assert updated_cal[0]["topic"] == "Updated Custom Topic"
    assert updated_cal[0]["date"] == "2026-12-15"
    assert updated_cal[0]["approval_status"] == "Approved ✅"

    row_id = manager.save_campaign_to_db(result)
    assert row_id >= 1
    assert len(manager.list_campaigns()) == 1

    df = calendar_to_dataframe(updated_cal)
    assert len(df) == len(updated_cal)


def test_guidance_test_suite_generation(tmp_path):
    summary = run_guidance_test_suite(output_dir=str(tmp_path))
    assert summary["all_passed"] is True
    assert summary["total_tests"] == 8
    assert (tmp_path / "test_cases.md").exists()
