# Week 4: AI Travel Planning Multi-Agent System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Multi-Agent](https://img.shields.io/badge/Agents-4%20Coordinated%20Agents-purple.svg)]()
[![Frontend](https://img.shields.io/badge/Frontend-HTML%20%2B%20CSS%20%2B%20JS-0284c7.svg)]()
[![Test Suite](https://img.shields.io/badge/Tests-Passing%20(7%2F7)-brightgreen.svg)]()

An advanced personalized travel planning system built with a **4-agent coordinated workflow** (`Destination Recommendation Agent` → `Activity Planning Agent` → `Budget Planning Agent` → `Itinerary Planning Agent`), an interactive HTML/CSS/JavaScript web interface backed by Python REST APIs, SQLite persistence, and downloadable Markdown/JSON itineraries.

Developed for **Agentic AI & Multi-Agent Systems — Week 4 Project Guidance**.

---

## 🏗️ Multi-Agent Workflow Architecture

```
+-----------------------------------------------------------------------------------------+
|                   WEEK 4: AI TRAVEL PLANNING MULTI-AGENT PIPELINE                       |
+-----------------------------------------------------------------------------------------+
                                             |
         [Start Location, Preference, Budget (₹), Duration, Travelers, Interests]
                                             v
  +-------------------------------------------------------------------------------------+
  | 📍 1. DESTINATION RECOMMENDATION AGENT (backend/destination_agent.py)               |
  | • Matches destination preference, interests, transit time, and budget feasibility   |
  | • Proposes affordable nearby alternatives when budget is constrained                |
  +-------------------------------------------------------------------------------------+
                                             |
                                             v
  +-------------------------------------------------------------------------------------+
  | 🎯 2. ACTIVITY PLANNING AGENT (backend/activity_agent.py)                           |
  | • Curates sightseeing, nature/adventure, food, shopping & photography spots         |
  | • Respects daily pacing and user-excluded activities                                |
  +-------------------------------------------------------------------------------------+
                                             |
                                             v
  +-------------------------------------------------------------------------------------+
  | 💰 3. BUDGET PLANNING AGENT (backend/budget_agent.py)                               |
  | • Estimates roundtrip transit, stay, meals, entry tickets, local transit & ~8% buff |
  | • Explicitly tags prices as estimates & surfaces cost-optimization tips             |
  +-------------------------------------------------------------------------------------+
                                             |
                                             v
  +-------------------------------------------------------------------------------------+
  | 🗓️ 4. ITINERARY PLANNING AGENT (backend/itinerary_agent.py)                         |
  | • Generates day-by-day timed schedule accounting for arrival & return transit       |
  | • Attaches seasonal weather notes and local safety advisories                       |
  +-------------------------------------------------------------------------------------+
```

Visual diagram: [`screenshots/travel_planner_workflow.svg`](screenshots/travel_planner_workflow.svg)

---

## 📁 Project Structure

```
week_4/
├── frontend/
│   ├── index.html                  # Interactive travel planner UI & quick presets
│   ├── style.css                   # Responsive dark theme & print-friendly styles
│   └── script.js                   # REST API client, edit/regenerate & MD/JSON downloads
├── backend/
│   ├── __init__.py
│   ├── app.py                      # Flask / HTTP REST API + static frontend server
│   ├── destination_agent.py        # Destination Recommendation Agent
│   ├── activity_agent.py           # Activity Planning Agent
│   ├── budget_agent.py             # Budget Planning Agent
│   ├── itinerary_agent.py          # Itinerary Planning Agent
│   ├── travel_data.py              # Verified transit/weather catalog + estimate labeling
│   ├── llm_handler.py              # LLM & CrewAI integration + offline fallback
│   └── workflow.py                 # Central 4-agent pipeline, SQLite history & test runner
├── data/
│   ├── destinations.json           # Verified regional destination catalog
│   ├── activities.json             # Curated attractions, food & timing metadata
│   └── sample_itineraries.json     # Generated sample itineraries
├── outputs/                        # Exported sample trip reports (.md)
├── screenshots/
│   ├── travel_planner_workflow.svg
│   └── execution_trace.md
├── tests/
│   ├── test_cases.md               # Recorded 6 guidance test scenarios
│   └── test_week4_travel_planner.py # Automated unit & integration tests
├── main.py                         # CLI entry point
├── run_week4.bat / run_week4.sh
├── requirements.txt
└── README.md
```

---

## 🚀 How to Run

### 1. Launch Interactive Web Application
```bash
python week_4/main.py --serve
# Then open http://127.0.0.1:5004 in your browser
```

### 2. Run via Command-Line Interface (CLI)
```bash
# Example from guidance: Coimbatore -> Hill Stations, ₹10,000, 3 days
python week_4/main.py --start Coimbatore --preference "Hill Stations" --budget 10000 --duration 3 --interests "Nature,Sightseeing,Photography"

# Run all 6 guidance test scenarios and generate tests/test_cases.md
python week_4/main.py --run-tests
```

### 3. Run Automated Tests
```bash
python -m unittest discover -s week_4/tests -p "test_*.py" -v
```
