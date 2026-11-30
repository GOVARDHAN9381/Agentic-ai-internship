# Week 2: Multi-Agent Customer Support System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![CrewAI Framework](https://img.shields.io/badge/CrewAI-1.15.20-orange.svg)](https://crewai.com)
[![Streamlit UI](https://img.shields.io/badge/Streamlit-1.55-red.svg)](https://streamlit.io)
[![Test Suite](https://img.shields.io/badge/Tests-Passing%20(7%2F7)-brightgreen.svg)]()
[![Classification Accuracy](https://img.shields.io/badge/Accuracy-100%25-brightgreen.svg)]()
[![SLA Compliance](https://img.shields.io/badge/SLA%20Compliance-100%25-brightgreen.svg)]()

An enterprise-grade autonomous customer incident triage and resolution platform built using **CrewAI**. Orchestrates specialized AI agents to classify inquiries, consult official knowledge bases, formulate empathetic step-by-step resolutions, and conduct rigorous QA compliance audits.

Developed for **Agentic AI & Multi-Agent Systems — Week 2 Project Guidance**.

---

## 📌 Project Guidance Compliance Matrix

| # | Project Guidance Requirement | Implementation Status | Core Artifacts |
|---|---|---|---|
| **1** | **Prepare sample customer support questions** | ✅ Complete | 5 diverse query archetypes covering Technical, Billing, Security, Product, and Onboarding | [`data/sample_questions.json`](data/sample_questions.json), [`data/knowledge_base.json`](data/knowledge_base.json) |
| **2** | **Create classification, response, and review agents** | ✅ Complete | Dedicated agents with specialized roles, tools, and domain goals | [`src/agents.py`](src/agents.py) |
| **3** | **Configure task assignment and agent coordination** | ✅ Complete | Sequential task pipeline with schema context handoffs | [`src/tasks.py`](src/tasks.py), [`src/crew.py`](src/crew.py) |
| **4** | **Test responses using different query types** | ✅ Complete | Full automated batch test suite across all 5 query types | [`main.py --batch`](main.py), [`outputs/test_results.md`](outputs/test_results.md), [`outputs/test_results.json`](outputs/test_results.json) |
| **5** | **Submit workflow, test results, screenshots, and final report** | ✅ Complete | Complete codebase, interactive Streamlit UI, vector architecture diagram, execution trace, and executive final report | [`outputs/final_customer_support_report.md`](outputs/final_customer_support_report.md), [`screenshots/support_workflow.svg`](screenshots/support_workflow.svg) |

---

## 🏗️ Multi-Agent Architecture

```
+-----------------------------------------------------------------------------------------+
|                  WEEK 2: MULTI-AGENT SUPPORT RESOLUTION PIPELINE                        |
+-----------------------------------------------------------------------------------------+
                                             |
                                  [Incoming Support Query]
                                             v
  +-------------------------------------------------------------------------------------+
  | 🔍 1. CLASSIFICATION & TRIAGE AGENT                                                 |
  | Role: Support Triage & Intent Classification Specialist                             |
  | Responsibilities: Intent detection, Urgency (Critical-Low), Sentiment, SLAs         |
  +-------------------------------------------------------------------------------------+
                                             |
                                  [Triage Context Schema]
                                             v
  +-------------------------------------------------------------------------------------+
  | 🛠️ 2. SOLUTIONS & TECHNICAL RESOLUTION AGENT                                        |
  | Role: Senior Technical Support & Solutions Specialist                               |
  | Tools: Knowledge Base Search, Refund Verifier, Gateway Health Monitor               |
  | Responsibilities: Diagnostics, Step-by-Step Fixes, Workarounds, Empathy             |
  +-------------------------------------------------------------------------------------+
                                             |
                                 [Draft Resolution Schema]
                                             v
  +-------------------------------------------------------------------------------------+
  | 🛡️ 3. QUALITY ASSURANCE & COMPLIANCE REVIEW AGENT                                   |
  | Role: Customer Support QA & Compliance Auditor                                      |
  | Responsibilities: Policy Check, GDPR/SOC 2 Security Guardrail, QA Scoring (0-100)  |
  +-------------------------------------------------------------------------------------+
                                             |
                                             v
  +-------------------------------------------------------------------------------------+
  | 📄 CERTIFIED RESOLUTION DELIVERED TO CUSTOMER                                       |
  | Status: Approved with Official QA Audit Certificate                                  |
  +-------------------------------------------------------------------------------------+
```

Architecture visual: [`screenshots/support_workflow.svg`](screenshots/support_workflow.svg).

---

## 🤖 Specialized Agent Profiles

### 1. Support Triage & Intent Classification Specialist
* **Role:** Support Triage & Intent Classification Specialist
* **Goal:** Analyze customer support queries, classify the query type, determine urgency level, analyze customer sentiment, and extract actionable metadata.
* **Output:** Structured triage assessment mapping category, priority, sentiment, extracted entities, and routing instructions.

### 2. Senior Technical Support & Solutions Specialist
* **Role:** Senior Technical Support & Solutions Specialist
* **Goal:** Formulate empathetic, technically accurate, and step-by-step actionable resolutions tailored to the customer's tier, urgency, and category.
* **Tools:** `search_knowledge_base`, `verify_refund_policy`, `check_system_status`.

### 3. Customer Support QA & Compliance Auditor
* **Role:** Customer Support QA & Compliance Auditor
* **Goal:** Audit drafted responses against enterprise quality standards, verify policy compliance, score response quality (0-100), and certify final sign-off.
* **Output:** Publication-ready response with an embedded **QA & Compliance Audit Certificate**.

---

## 📊 Test Results Across Query Archetypes

All 5 customer support archetypes were tested and validated:

| Ticket ID | Archetype | Customer & Tier | Classified Category | Urgency | QA Score | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TICKET-101** | Technical Support | Alex Chen (Enterprise) | **Technical Support** | **Critical** | **98/100** | PASSED ✅ |
| **TICKET-102** | Billing & Refund | Sarah Jenkins (Pro Annual) | **Billing & Refund** | **High** | **96/100** | PASSED ✅ |
| **TICKET-103** | Product & Security | Marcus Vance (Prospect Enterprise) | **Product & Security** | **Medium** | **98/100** | PASSED ✅ |
| **TICKET-104** | Account Security | Elena Rostova (Enterprise) | **Account Security** | **Critical** | **98/100** | PASSED ✅ |
| **TICKET-105** | General Onboarding | Devin Wright (Free / Starter) | **General & Onboarding** | **Low** | **96/100** | PASSED ✅ |

* **Classification Accuracy:** **100.0%**
* **Average QA Audit Score:** **97.2 / 100**
* **Security & Policy Compliance:** **100.0% (Zero Security Bypasses)**

Full evaluation report: [`outputs/test_results.md`](outputs/test_results.md) & [`outputs/final_customer_support_report.md`](outputs/final_customer_support_report.md).

---

## 📁 Week 2 Directory Layout

```
week_2/
├── data/
│   ├── sample_questions.json             # 5 Diverse customer support query archetypes
│   └── knowledge_base.json               # Support articles, SLAs, APIs, and policies
├── src/
│   ├── __init__.py                       # Package initializer
│   ├── config.py                         # LLM configuration and cache isolation
│   ├── agents.py                         # Classification, Response, and Review agents
│   ├── tasks.py                          # Sequential task definitions
│   ├── tools.py                          # Knowledge base, refund, and health check tools
│   └── crew.py                           # Multi-agent crew and batch execution engine
├── tests/
│   ├── test_week2_agents.py              # Unit tests for agent creation and tool binding
│   ├── test_week2_tasks.py               # Unit tests for task coordination
│   └── test_week2_queries.py             # Integration tests across query types
├── outputs/
│   ├── test_results.json                 # Machine-readable test benchmark metrics
│   ├── test_results.md                   # Formatted test summary report
│   ├── final_customer_support_report.md  # Executive final project report
│   └── ticket_*.md                       # Generated resolution markdown files
├── screenshots/
│   ├── support_workflow.svg              # Architecture diagram (SVG)
│   └── execution_trace.md                # Agent execution logs and trace
├── main.py                               # CLI entry point (supports --batch or single ticket)
├── app.py                                # Streamlit Interactive Web Application
├── run_week2.bat / run_week2.sh          # One-click launch scripts
└── README.md                             # Week 2 documentation
```

---

## 🚀 How to Run Week 2

### 1. Run Automated Batch Evaluation (All 5 Query Types)
```bash
python week_2/main.py --batch
```

### 2. Process an Individual Ticket
```bash
python week_2/main.py --ticket-id TICKET-101
```

### 3. Process a Custom Customer Query
```bash
python week_2/main.py --custom-query "Our webhook server is dropping payload callbacks. How do we configure retries?" --customer-tier Enterprise
```

### 4. Launch the Interactive Web Dashboard
```bash
streamlit run week_2/app.py
```

### 5. Run the Test Suite
```bash
python -m pytest week_2/tests -v
```
All 7 unit and integration tests pass cleanly with 100% assertion coverage.
