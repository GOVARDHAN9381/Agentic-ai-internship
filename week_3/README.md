# Week 3: AI Content Planning and Creation Team

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![CrewAI Framework](https://img.shields.io/badge/CrewAI-1.15.20-orange.svg)](https://crewai.com)
[![Streamlit UI](https://img.shields.io/badge/Streamlit-1.55-red.svg)](https://streamlit.io)
[![Test Suite](https://img.shields.io/badge/Tests-Passing%20(8%2F8)-brightgreen.svg)]()

An advanced multi-agent AI content planning, calendaring, copywriting, and editorial QA platform built with **CrewAI**, **Python**, **Pandas**, **SQLite**, and **Streamlit**.

Developed for **Agentic AI & Multi-Agent Systems — Week 3 Project Guidance**.

---

## 🏗️ System Architecture & Workflow

```
+-----------------------------------------------------------------------------------------+
|                 WEEK 3: AI CONTENT PLANNING AND CREATION WORKFLOW                       |
+-----------------------------------------------------------------------------------------+
                                             |
                        [Brand Name, Industry, Audience, Platforms, Tone]
                                             v
  +-------------------------------------------------------------------------------------+
  | 🔍 1. RESEARCH AGENT (backend/research_agent.py)                                    |
  | Role: Brand & Market Research Strategist                                            |
  | Duties: Analyzes products, target audience pain points, and industry content trends |
  +-------------------------------------------------------------------------------------+
                                             |
                                    [Research Brief]
                                             v
  +-------------------------------------------------------------------------------------+
  | 🗓️ 2. PLANNING AGENT (backend/planning_agent.py + backend/calendar_generator.py)    |
  | Role: Lead Content Strategist & Calendar Planner                                    |
  | Duties: Generates non-repetitive content ideas & weekly/monthly content calendar    |
  +-------------------------------------------------------------------------------------+
                                             |
                              [Structured Content Calendar]
                                             v
  +-------------------------------------------------------------------------------------+
  | ✍️ 3. WRITING AGENT (backend/writing_agent.py)                                      |
  | Role: Senior Multi-Platform Copywriter & Content Creator                            |
  | Duties: Crafts platform-tailored captions, posts, blogs, hashtags, CTAs, variations |
  +-------------------------------------------------------------------------------------+
                                             |
                                 [Multi-Platform Drafts]
                                             v
  +-------------------------------------------------------------------------------------+
  | ✨ 4. EDITING AGENT (backend/editing_agent.py)                                      |
  | Role: Chief Content Editor & Brand Quality Auditor                                  |
  | Duties: Fixes grammar/spelling, ensures brand voice, removes repetition, scores QA  |
  +-------------------------------------------------------------------------------------+
                                             |
                                             v
  +-------------------------------------------------------------------------------------+
  | 📦 CONTENT MANAGER & UI (frontend/app.py + backend/content_manager.py)              |
  | Interactive Calendar Editing • Draft Approval • CSV / JSON / Markdown Export        |
  +-------------------------------------------------------------------------------------+
```

Visual diagram: [`screenshots/content_team_workflow.svg`](screenshots/content_team_workflow.svg)

---

## 📁 Project Structure

```
week_3/
├── frontend/
│   ├── app.py                   # Streamlit UI (Brand Input, Agent Progress, Calendar, Review & Export)
│   └── style.css                # Custom interface styling
├── backend/
│   ├── __init__.py
│   ├── research_agent.py        # Researches brand, audience, and industry trends
│   ├── planning_agent.py        # Creates content strategies & non-repetitive ideas
│   ├── writing_agent.py         # Generates platform-specific drafts, hashtags, CTAs & variations
│   ├── editing_agent.py         # Checks grammar, spelling, brand voice, repetition & readability
│   ├── llm_handler.py           # LLM API integration (OpenAI, Gemini, Groq, Anthropic) + demo fallback
│   ├── workflow.py              # Central 4-agent CrewAI & simulation coordinator
│   ├── calendar_generator.py    # Weekly & monthly calendar generator (DataFrame / Markdown)
│   └── content_manager.py       # SQLite + JSON persistence, manual editing, approval & export
├── data/
│   ├── brand_profiles.json      # Sample brand profiles (Skillinf, NovaStack, ThreadCraft, ApexCode)
│   ├── content_ideas.json       # Generated content ideas
│   └── content_calendar.json    # Planned content schedules
├── outputs/                     # Generated campaign packages (.md)
├── screenshots/
│   ├── content_team_workflow.svg
│   └── execution_trace.md
├── tests/
│   ├── test_cases.md            # Recorded test scenarios & pass/fail matrix
│   └── test_week3_content_team.py # Automated pytest suite
├── main.py                      # CLI runner
├── run_week3.bat / run_week3.sh # Launch scripts
├── requirements.txt
└── README.md
```

---

## 🤖 Agent Responsibilities

1. **Research Agent (`research_agent.py`):** Studies the brand's products/services, industry trends, target audience pain points, and content opportunities per channel.
2. **Planning Agent (`planning_agent.py`):** Categorizes ideas (`Educational`, `Promotional`, `Informative`, `Engaging`), assigns platform-appropriate formats, prevents duplicate topics, and feeds `calendar_generator.py` to build weekly or monthly posting schedules.
3. **Writing Agent (`writing_agent.py`):** Produces platform-specific copy (Instagram, LinkedIn, Facebook, Blogs) calibrated to the chosen tone (`Professional`, `Friendly`, `Creative`, `Informative`), including hashtags, calls to action, and up to 5 non-repetitive content variations per topic.
4. **Editing Agent (`editing_agent.py`):** Corrects grammar and spelling while preserving original meaning, verifies brand voice consistency, detects/eliminates repetition across posts, checks platform fit, strengthens weak CTAs, and assigns a quality score.

---

## 🚀 How to Run

### 1. Launch Interactive Web Interface (Streamlit)
```bash
streamlit run week_3/frontend/app.py
```

### 2. Run via Command-Line Interface (CLI)
```bash
# Generate campaign for a sample brand preset (BRAND-01: Skillinf)
python week_3/main.py --brand-id BRAND-01

# Generate campaigns for all 4 sample brands
python week_3/main.py --all-presets

# Run custom brand campaign
python week_3/main.py --brand-name "TechPulse" --industry "AI & Cloud" --platforms "LinkedIn,Instagram" --tone Professional --variations 3

# Execute the 8-scenario guidance test suite and generate tests/test_cases.md
python week_3/main.py --run-tests
```

### 3. Run Automated Unit & Integration Tests
```bash
python -m pytest week_3/tests -v
```
