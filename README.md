# Agentic AI & Multi-Agent Systems Internship

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![CrewAI Framework](https://img.shields.io/badge/CrewAI-1.15.20-orange.svg)](https://crewai.com)
[![Streamlit UI](https://img.shields.io/badge/Streamlit-1.55-red.svg)](https://streamlit.io)
[![Test Suite](https://img.shields.io/badge/Tests-Passing%20(13%2F13)-brightgreen.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub Profile](https://img.shields.io/badge/GitHub-GOVARDHAN9381-181717.svg)](https://github.com/GOVARDHAN9381)

Welcome to the **Agentic AI & Multi-Agent Systems** internship portfolio repository. This repository hosts autonomous multi-agent systems designed, implemented, and benchmarked using the **CrewAI** orchestration framework.

---

## 📚 Curriculum Projects Overview

```
Agentic-ai-internship/
├── week_1/                     # Week 1: AI Research and Report Generator
│   ├── src/                    # Research, Writer, and Reviewer Agents
│   ├── outputs/                # Executive Research Reports (Agentic AI, Quantum Computing)
│   ├── tests/                  # Unit and integration test suite
│   ├── main.py / app.py        # CLI & Streamlit Web Dashboard
│   └── README.md               # Week 1 Detailed Documentation
│
├── week_2/                     # Week 2: Multi-Agent Customer Support System
│   ├── data/                   # 5 Sample Query Archetypes & Knowledge Base
│   ├── src/                    # Classification, Response, and QA Review Agents
│   ├── outputs/                # Test Results, Benchmarks & Final Engineering Report
│   ├── tests/                  # Unit & Query Type Integration Tests
│   ├── main.py / app.py        # CLI (Batch/Single) & Streamlit Ticket Dashboard
│   └── README.md               # Week 2 Detailed Documentation
│
├── run_week1.bat / run_week2.bat # One-click launch scripts for Windows
├── requirements.txt            # Consolidated dependencies
└── README.md                   # Master Portfolio Documentation
```

---

## 🚀 Projects Summary

### 🔬 [Week 1: AI Research and Report Generator](week_1/README.md)
* **Objective:** Build an autonomous multi-agent pipeline that conducts deep-dive technical research on any topic, synthesizes findings into structured technical drafts, and conducts rigorous editorial QA sign-offs.
* **Agent Team:**
  1. 🔍 **Senior Research Analyst:** Gathers domain insights, architectural blueprints, and industry adoption metrics using custom search tools.
  2. ✍️ **Lead Technical Content Writer:** Authors structured Markdown reports with executive summaries, comparative benchmarks, and use-case breakdowns.
  3. 📋 **Chief Editor & QA Specialist:** Fact-checks claims, assesses readability, enforces formatting standards, and attaches a formal QA certification.
* **Key Deliverables:** CLI (`week_1/main.py`), Streamlit Web UI (`week_1/app.py`), [Sample Report 1: Agentic AI Systems in 2026](week_1/outputs/sample_report_agentic_ai.md), [Sample Report 2: Quantum Computing](week_1/outputs/sample_report_quantum_computing.md).

---

### 🎧 [Week 2: Multi-Agent Customer Support System](week_2/README.md)
* **Objective:** Design and evaluate a multi-agent customer support incident resolution system that classifies incoming queries across multiple categories, generates empathetic step-by-step solutions with domain tools, and performs compliance audits.
* **Agent Team:**
  1. 🔍 **Support Triage Specialist (Classification Agent):** Classifies intent (Technical, Billing, Account Security, Product, General), determines urgency (Critical-Low), tracks sentiment, and extracts entities.
  2. 🛠️ **Solutions Specialist (Response Agent):** Consults official knowledge bases and policy tools to formulate clear resolutions, code workarounds, and proactive timelines.
  3. 🛡️ **QA & Compliance Auditor (Review Agent):** Enforces data privacy (GDPR/SOC 2), ensures zero security bypasses on MFA queries, calculates QA scores (0-100), and issues sign-off certificates.
* **Benchmark Highlights:**
  * **Classification Accuracy:** **100.0%** across all 5 customer support archetypes.
  * **Average QA Quality Score:** **97.2 / 100**.
  * **SLA & Policy Adherence:** **100.0%**.
* **Key Deliverables:** CLI (`week_2/main.py --batch`), Streamlit Interactive Support Console (`week_2/app.py`), [Batch Test Report](week_2/outputs/test_results.md), [Executive Engineering Report](week_2/outputs/final_customer_support_report.md).

---

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/GOVARDHAN9381/Agentic-ai-internship.git
cd Agentic-ai-internship
```

### 2. Environment Setup
```bash
# Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. API Key Configuration (Optional)
The platform includes built-in high-fidelity **Simulation & Offline Demo Modes** that run immediately out-of-the-box without requiring paid API keys!

To connect live cloud LLMs, copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Supports OpenAI (`gpt-4o-mini`), Google Gemini (`gemini-1.5-flash`), Groq (`llama-3.1-70b`), and Anthropic (`claude-3-5-sonnet`).

---

## 💻 How to Run

### Running Week 1 (Research & Report Generator)
```bash
# Run CLI
python week_1/main.py --topic "Autonomous Agent Architecture in 2026"

# Run Interactive Web UI
streamlit run week_1/app.py
```

### Running Week 2 (Customer Support System)
```bash
# Run Automated Batch Benchmark Suite Across All 5 Query Archetypes
python week_2/main.py --batch

# Process a Specific Ticket
python week_2/main.py --ticket-id TICKET-101

# Process a Custom Customer Query
python week_2/main.py --custom-query "Getting 504 timeouts on /v1/chat/completions" --customer-tier Enterprise

# Run Interactive Web Console
streamlit run week_2/app.py
```

---

## 🧪 Comprehensive Automated Test Suite

Run the full automated test suite covering all Week 1 and Week 2 agents, tasks, and integration flows:

```bash
python -m pytest week_1/tests week_2/tests -v
```

**Result: 13 / 13 Tests Passing (100% Pass Rate)**

```
week_1/tests/test_week1_agents.py::test_research_agent_creation PASSED   [  7%]
week_1/tests/test_week1_agents.py::test_writer_agent_creation PASSED     [ 15%]
week_1/tests/test_week1_agents.py::test_reviewer_agent_creation PASSED   [ 23%]
week_1/tests/test_week1_crew.py::test_build_crew PASSED                  [ 30%]
week_1/tests/test_week1_crew.py::test_run_simulation_pipeline PASSED     [ 38%]
week_1/tests/test_week1_tasks.py::test_tasks_creation_and_dependencies PASSED [ 46%]
week_2/tests/test_week2_agents.py::test_classification_agent_creation PASSED [ 53%]
week_2/tests/test_week2_agents.py::test_response_agent_creation PASSED   [ 61%]
week_2/tests/test_week2_agents.py::test_review_agent_creation PASSED     [ 69%]
week_2/tests/test_week2_queries.py::test_process_technical_support_ticket PASSED [ 76%]
week_2/tests/test_week2_queries.py::test_process_billing_ticket PASSED   [ 84%]
week_2/tests/test_week2_queries.py::test_batch_evaluation_flow PASSED    [ 92%]
week_2/tests/test_week2_tasks.py::test_tasks_coordination_and_dependencies PASSED [100%]
```

---

## 👨‍💻 Author & Submission Details

* **Student / Engineer:** Govardhan
* **GitHub Profile:** [@GOVARDHAN9381](https://github.com/GOVARDHAN9381)
* **Repository:** [GOVARDHAN9381/Agentic-ai-internship](https://github.com/GOVARDHAN9381/Agentic-ai-internship)
* **Program:** Agentic AI & Multi-Agent Systems Internship (Skillinf)
* **Deliverables:** Week 1 & Week 2 Complete Implementations
