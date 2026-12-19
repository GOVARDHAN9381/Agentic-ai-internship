# Agentic AI & Multi-Agent Systems Internship

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![CrewAI Framework](https://img.shields.io/badge/CrewAI-1.15.20-orange.svg)](https://crewai.com)
[![Streamlit UI](https://img.shields.io/badge/Streamlit-1.55-red.svg)](https://streamlit.io)
[![Test Suite](https://img.shields.io/badge/Tests-Passing%20(21%2F21)-brightgreen.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub Profile](https://img.shields.io/badge/GitHub-GOVARDHAN9381-181717.svg)](https://github.com/GOVARDHAN9381)

Welcome to the **Agentic AI & Multi-Agent Systems** internship portfolio repository. This repository hosts autonomous multi-agent systems designed, implemented, and benchmarked using the **CrewAI** orchestration framework.

---

## 📚 Curriculum Projects Overview

```
Agentic-ai-internship/
├── week_1/                       # Week 1: AI Research and Report Generator
│   ├── src/                      # Research, Writer, and Reviewer Agents
│   ├── outputs/                  # Executive Research Reports (Agentic AI, Quantum Computing)
│   ├── tests/                    # Unit and integration test suite
│   ├── main.py / app.py          # CLI & Streamlit Web Dashboard
│   └── README.md                 # Week 1 Detailed Documentation
│
├── week_2/                       # Week 2: Multi-Agent Customer Support System
│   ├── data/                     # 5 Sample Query Archetypes & Knowledge Base
│   ├── src/                      # Classification, Response, and QA Review Agents
│   ├── outputs/                  # Test Results, Benchmarks & Final Engineering Report
│   ├── tests/                    # Unit & Query Type Integration Tests
│   ├── main.py / app.py          # CLI (Batch/Single) & Streamlit Ticket Dashboard
│   └── README.md                 # Week 2 Detailed Documentation
│
├── week_3/                       # Week 3: AI Content Planning and Creation Team
│   ├── backend/                  # Research, Planning, Writing & Editing Agents + Calendar & Manager
│   ├── frontend/                 # Streamlit Content Studio UI & custom CSS
│   ├── data/                     # Sample Brand Profiles, Content Ideas & Content Calendars
│   ├── outputs/                  # Generated Multi-Platform Campaign Packages
│   ├── screenshots/              # Architecture Diagram & Execution Trace
│   ├── tests/                    # Recorded Test Cases (test_cases.md) & Automated Pytest Suite
│   ├── main.py                   # CLI Runner (--brand-id, --all-presets, --run-tests)
│   └── README.md                 # Week 3 Detailed Documentation
│
├── week_4/                       # Week 4: AI Travel Planning Multi-Agent System
│   ├── backend/                  # Destination, Activity, Budget & Itinerary Agents + REST API
│   ├── frontend/                 # Interactive HTML / CSS / JS Travel Planner UI
│   ├── data/                     # Verified Destinations, Activities & Sample Itineraries
│   ├── outputs/                  # Generated Trip Reports (.md)
│   ├── screenshots/              # Architecture Diagram & Execution Trace
│   ├── tests/                    # Recorded Test Cases (test_cases.md) & Automated Unit Tests
│   ├── main.py                   # CLI Runner & Web Server Launcher (--serve, --run-tests)
│   └── README.md                 # Week 4 Detailed Documentation
│
├── run_week1.bat / run_week2.bat / run_week3.bat / run_week4.bat # Windows launchers
├── requirements.txt              # Consolidated dependencies
└── README.md                     # Master Portfolio Documentation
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
* **Benchmark Highlights:** **100.0%** classification accuracy, **97.2 / 100** average QA score, **100.0%** SLA & policy adherence.
* **Key Deliverables:** CLI (`week_2/main.py --batch`), Streamlit Interactive Support Console (`week_2/app.py`), [Batch Test Report](week_2/outputs/test_results.md), [Executive Engineering Report](week_2/outputs/final_customer_support_report.md).

---

### 📣 [Week 3: AI Content Planning and Creation Team](week_3/README.md)
* **Objective:** Build an advanced multi-agent AI content planning, calendaring, copywriting, and editorial QA system supporting brand profiles, multiple platforms (Instagram, LinkedIn, Facebook, Blogs), customizable tones, non-repetitive content variations, and interactive approval/export.
* **Agent Team:**
  1. 🔍 **Research Agent (`research_agent.py`):** Researches brand identity, products, target audience pain points, and industry trends.
  2. 🗓️ **Planning Agent (`planning_agent.py` + `calendar_generator.py`):** Generates unique, non-repetitive content ideas and structured weekly/monthly content calendars.
  3. ✍️ **Writing Agent (`writing_agent.py`):** Crafts platform-specific captions, posts, headlines, blogs, hashtags, CTAs, and up to 5 distinct content variations per topic.
  4. ✨ **Editing Agent (`editing_agent.py`):** Fixes grammar/spelling while preserving meaning, verifies brand voice consistency, eliminates repetition, and scores editorial quality.
* **Key Deliverables:** Streamlit Content Studio (`week_3/frontend/app.py`), CLI (`week_3/main.py`), [Recorded Test Cases (`test_cases.md`)](week_3/tests/test_cases.md), [Sample Brand Profiles](week_3/data/brand_profiles.json), and generated campaign outputs in `week_3/outputs/`.

---

### 🧭 [Week 4: AI Travel Planning Multi-Agent System](week_4/README.md)
* **Objective:** Build an end-to-end personalized travel planner powered by 4 coordinated AI agents that match destinations to user preferences and budget, curate activities, estimate itemized expenses, generate timed day-by-day itineraries, and let users edit and regenerate plans.
* **Agent Team:**
  1. 📍 **Destination Recommendation Agent (`destination_agent.py`):** Matches destinations to preferences, interests, distance, and budget; flags low-budget limits and proposes affordable alternatives.
  2. 🎯 **Activity Planning Agent (`activity_agent.py`):** Curates sightseeing, nature/trekking, beaches, food, shopping, and photography spots with pacing and durations.
  3. 💰 **Budget Planning Agent (`budget_agent.py`):** Estimates intercity transit, accommodation, meals, tickets, local transit, and ~8% contingency with explicit estimate disclaimers.
  4. 🗓️ **Itinerary Planning Agent (`itinerary_agent.py`):** Builds day-by-day timed schedules accounting for transit hours, weather, and safety advisories.
* **Key Deliverables:** Interactive HTML/CSS/JS Frontend + REST API (`week_4/frontend/`, `week_4/backend/app.py`), CLI (`week_4/main.py`), [Recorded Test Cases (`test_cases.md`)](week_4/tests/test_cases.md), [Sample Itineraries](week_4/data/sample_itineraries.json), and generated trip plans in `week_4/outputs/`.

---

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/GOVARDHAN9381/Agentic-ai-internship.git
cd Agentic-ai-internship
```

### 2. Environment Setup
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. API Key Configuration (Optional)
All three weeks include built-in **Simulation & Offline Demo Modes** that run immediately without paid API keys. To connect live cloud LLMs, copy `.env.example` to `.env` and add your API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, or `ANTHROPIC_API_KEY`).

---

## 💻 How to Run

### Week 1 (Research & Report Generator)
```bash
python week_1/main.py --topic "Autonomous Agent Architecture in 2026"
streamlit run week_1/app.py
```

### Week 2 (Customer Support System)
```bash
python week_2/main.py --batch
streamlit run week_2/app.py
```

### Week 3 (AI Content Planning & Creation Team)
```bash
# Run interactive Streamlit Studio
streamlit run week_3/frontend/app.py

# Run 8-scenario test suite and generate week_3/tests/test_cases.md
python week_3/main.py --run-tests

# Generate campaigns for all sample brands
python week_3/main.py --all-presets
```

### Week 4 (AI Travel Planning Multi-Agent System)
```bash
# Start web server (HTML/CSS/JS UI + REST API at http://127.0.0.1:5004)
python week_4/main.py --serve

# Run 6-scenario test table and generate week_4/tests/test_cases.md
python week_4/main.py --run-tests

# Generate a custom trip plan via CLI
python week_4/main.py --start Coimbatore --preference "Hill Stations" --budget 10000 --duration 3 --interests "Nature,Sightseeing,Photography"
```

---

## 🧪 Automated Test Suite

Run Week 4 unit & integration tests:

```bash
python -m unittest discover -s week_4/tests -p "test_*.py" -v
```

*(Weeks 1–3 additionally include 21 pytest tests in `week_1/tests`, `week_2/tests`, and `week_3/tests`.)*

---

## 👨‍💻 Author & Submission Details

* **Student / Engineer:** Govardhan
* **GitHub Profile:** [@GOVARDHAN9381](https://github.com/GOVARDHAN9381)
* **Repository:** [GOVARDHAN9381/Agentic-ai-internship](https://github.com/GOVARDHAN9381/Agentic-ai-internship)
* **Program:** Agentic AI & Multi-Agent Systems Internship (Skillinf)
* **Deliverables:** Week 1, Week 2, Week 3 & Week 4 Complete Implementations
