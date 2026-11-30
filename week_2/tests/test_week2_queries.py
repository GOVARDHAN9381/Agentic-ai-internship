import pytest
from pathlib import Path
from week_2.src.crew import process_support_ticket, run_batch_evaluation

def test_process_technical_support_ticket(tmp_path):
    ticket = {
        "id": "TICKET-TEST-TECH",
        "customer_name": "Dev Lead",
        "customer_tier": "Enterprise",
        "query": "Encountering 504 Gateway Timeout on /v1/chat/completions with 3MB payloads.",
        "expected_category": "Technical Support"
    }
    out_file = tmp_path / "tech_res.md"
    res = process_support_ticket(ticket, output_path=str(out_file), force_demo=True)
    assert res is not None
    assert res["category"] == "Technical Support"
    assert res["urgency"] == "Critical"
    assert res["qa_score"] >= 90
    assert out_file.exists()
    assert "stream=True" in out_file.read_text(encoding="utf-8")

def test_process_billing_ticket(tmp_path):
    ticket = {
        "id": "TICKET-TEST-BILL",
        "customer_name": "Finance Admin",
        "customer_tier": "Pro Annual",
        "query": "Duplicate charge of $199 on our statement for invoice #INV-88231 and #INV-88232. Please refund.",
        "expected_category": "Billing & Refund"
    }
    out_file = tmp_path / "bill_res.md"
    res = process_support_ticket(ticket, output_path=str(out_file), force_demo=True)
    assert res is not None
    assert res["category"] == "Billing & Refund"
    assert res["qa_score"] >= 90
    assert "Refund Processed" in out_file.read_text(encoding="utf-8")

def test_batch_evaluation_flow(tmp_path):
    sample_path = Path("week_2/data/sample_questions.json")
    results = run_batch_evaluation(str(sample_path), str(tmp_path), force_demo=True)
    assert len(results) == 5
    assert all(r["approved"] is True for r in results)
    assert (tmp_path / "test_results.json").exists()
    assert (tmp_path / "test_results.md").exists()
