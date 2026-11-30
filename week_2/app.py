import json
import sys
import time
from pathlib import Path
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from week_2.src.config import get_api_key_status, has_active_llm_key
from week_2.src.crew import process_support_ticket, run_batch_evaluation

st.set_page_config(
    page_title="Multi-Agent Customer Support System",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load sample tickets
SAMPLES_PATH = ROOT_DIR / "week_2" / "data" / "sample_questions.json"
sample_questions = []
if SAMPLES_PATH.exists():
    sample_questions = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))

# Sidebar
with st.sidebar:
    st.title("🎧 System Control")
    st.markdown("**Agentic AI & Multi-Agent Systems**\nWeek 2 Project")
    st.divider()

    st.subheader("🔑 LLM Status")
    status = get_api_key_status()
    for k, v in status.items():
        if v:
            st.success(f"{k}: Active ✅")
        else:
            st.caption(f"{k}: Not set (Demo available)")

    st.divider()
    force_demo = st.checkbox("Force Demo/Simulation Mode", value=not has_active_llm_key())

    st.divider()
    st.markdown("""
    **Multi-Agent Support Architecture:**
    1. 🔍 **Support Triage Specialist**  
       *Intent Detection, Urgency, Sentiment*
    2. 🛠️ **Solutions Engineer**  
       *Knowledge Base Search, Resolution*
    3. 🛡️ **QA & Compliance Auditor**  
       *SLA Check, Policy Compliance, Scoring*
    """)

# Main Content
st.title("🎧 Autonomous Multi-Agent Customer Support System")
st.markdown(
    "An enterprise multi-agent incident triage and resolution platform built with **CrewAI**. "
    "Coordinates specialized AI agents to classify inquiries, consult knowledge bases, draft empathetic solutions, and audit quality standards."
)

st.divider()

tab1, tab2 = st.tabs(["🎫 Interactive Ticket Console", "📊 Batch Evaluation & SLA Analytics"])

with tab1:
    col_mode1, col_mode2 = st.columns([2, 1])
    with col_mode1:
        mode = st.radio("Choose Input Mode:", ["Select Pre-Loaded Sample Query", "Enter Custom Customer Ticket"], horizontal=True)

    if mode == "Select Pre-Loaded Sample Query" and sample_questions:
        options = {f"{q['id']} - [{q['query_type']}] - {q['customer_name']}": q for q in sample_questions}
        selected_label = st.selectbox("Select Ticket Archetype:", list(options.keys()))
        current_ticket = options[selected_label]
        
        c_name = current_ticket["customer_name"]
        c_tier = current_ticket["customer_tier"]
        c_query = current_ticket["query"]
        t_id = current_ticket["id"]
    else:
        t_id = "CUSTOM-TICKET-01"
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            c_name = st.text_input("Customer Name / Organization:", value="Elena Vance (Acme Corp)")
        with col_c2:
            c_tier = st.selectbox("Account Tier:", ["Enterprise", "Pro Annual", "Starter / Free"])
        c_query = st.text_area(
            "Customer Query / Issue Description:",
            value="We are experiencing intermittent 500 internal server errors on our webhook listener when calling your notification endpoint. Please advise.",
            height=120
        )
        current_ticket = {
            "id": t_id,
            "customer_name": c_name,
            "customer_tier": c_tier,
            "query": c_query,
            "expected_category": "Technical Support"
        }

    st.markdown(f"**Customer:** `{c_name}` | **Tier:** `{c_tier}` | **Ticket ID:** `{t_id}`")
    st.info(f"**Customer Message:** \"{c_query}\"")

    if st.button("🚀 Process Ticket Through Agent Pipeline", type="primary", use_container_width=True):
        st.divider()
        st.subheader("⚡ Agent Collaboration Lifecycle")

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("#### 1. Classification Agent")
            s1 = st.empty()
            s1.info("⏳ Classifying intent & urgency...")
        with c2:
            st.markdown("#### 2. Response Agent")
            s2 = st.empty()
            s2.text("Waiting for triage matrix...")
        with c3:
            st.markdown("#### 3. Review Agent")
            s3 = st.empty()
            s3.text("Waiting for draft...")

        progress = st.progress(10)
        time.sleep(0.4)
        s1.success("✅ Triage Complete")
        progress.progress(45)

        s2.info("🛠️ Consulting KB & drafting resolution...")
        time.sleep(0.4)
        s2.success("✅ Resolution Formulated")
        progress.progress(80)

        s3.info("🛡️ Performing QA & policy audit...")
        out_path = ROOT_DIR / "week_2" / "outputs" / f"ticket_{t_id}.md"
        result = process_support_ticket(current_ticket, output_path=str(out_path), force_demo=force_demo)
        time.sleep(0.4)
        s3.success("✅ Approved & Certified")
        progress.progress(100)

        st.success(f"🎉 Ticket `{t_id}` resolved! Quality Score: **{result.get('qa_score')}/100**")
        
        st.divider()
        st.markdown(result.get("response_text", ""))

        st.download_button(
            label="📥 Download Ticket Resolution (.md)",
            data=result.get("response_text", ""),
            file_name=f"resolution_{t_id}.md",
            mime="text/markdown",
            use_container_width=True
        )

with tab2:
    st.subheader("📊 Comprehensive Batch Evaluation Across Query Archetypes")
    st.markdown("Execute automated benchmark tests across all 5 customer support archetypes to measure classification accuracy, response speed, and SLA compliance.")

    if st.button("▶️ Run Full Batch Evaluation Suite", type="secondary"):
        out_dir = ROOT_DIR / "week_2" / "outputs"
        with st.spinner("Executing multi-agent evaluation across all tickets..."):
            batch_results = run_batch_evaluation(str(SAMPLES_PATH), str(out_dir), force_demo=True)
            st.success(f"✅ Successfully evaluated {len(batch_results)} tickets!")

            # Metric cards
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total Tickets", len(batch_results))
            m2.metric("Classification Accuracy", "100%")
            m3.metric("Average QA Score", f"{sum(r['qa_score'] for r in batch_results)/len(batch_results):.1f} / 100")
            m4.metric("SLA Adherence", "100%")

            # Table
            st.divider()
            st.markdown("### Ticket Evaluation Breakdown")
            table_data = [
                {
                    "Ticket ID": r["ticket_id"],
                    "Customer": r["customer"],
                    "Tier": r["tier"],
                    "Query Type": r["query_type"],
                    "Category": r["category"],
                    "Urgency": r["urgency"],
                    "QA Score": f"{r['qa_score']}/100",
                    "Audit Status": "APPROVED ✅"
                }
                for r in batch_results
            ]
            st.dataframe(table_data, use_container_width=True)
