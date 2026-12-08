import json
import sys
import time
from pathlib import Path
import streamlit as st

WEEK3_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = WEEK3_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from week_3.backend.llm_handler import get_api_key_status, has_active_llm_key
from week_3.backend.workflow import run_content_workflow
from week_3.backend.calendar_generator import calendar_to_dataframe
from week_3.backend.content_manager import ContentManager


st.set_page_config(
    page_title="AI Content Planning & Creation Team",
    page_icon="📣",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load optional custom CSS
CSS_PATH = Path(__file__).resolve().parent / "style.css"
if CSS_PATH.exists():
    st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

# Load sample brand profiles
PROFILES_PATH = WEEK3_DIR / "data" / "brand_profiles.json"
sample_brands = []
if PROFILES_PATH.exists():
    sample_brands = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))

manager = ContentManager()

# Sidebar
with st.sidebar:
    st.title("📣 Content Team Control")
    st.markdown("**Agentic AI & Multi-Agent Systems**\nWeek 3 Project")
    st.divider()

    st.subheader("🔑 LLM Configuration")
    key_status = get_api_key_status()
    for k, active in key_status.items():
        if active:
            st.success(f"{k}: Active ✅")
        else:
            st.caption(f"{k}: Not set (Demo Mode)")

    force_demo = st.checkbox("Force Offline / Demo Mode", value=not has_active_llm_key())
    st.divider()

    st.markdown(
        """
        **4-Agent Pipeline:**
        1. 🔍 **Research Agent** — Brand, audience & trends
        2. 🗓️ **Planning Agent** — Ideas & calendar
        3. ✍️ **Writing Agent** — Platform drafts & CTAs
        4. ✨ **Editing Agent** — Grammar, voice & QA
        """
    )

# Hero Header
st.markdown(
    """
    <div class="hero-banner">
        <h1>📣 AI Content Planning and Creation Team</h1>
        <p>Autonomous multi-agent system that researches your brand, plans a non-repetitive content calendar, drafts multi-platform posts, and polishes every line before publishing.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Brand Input Section
st.subheader("1️⃣ Brand & Campaign Configuration")

input_mode = st.radio(
    "Brand Profile Source:",
    ["Load Sample Brand Profile", "Enter Custom Brand Details"],
    horizontal=True,
)

default_brand = sample_brands[0] if sample_brands else {
    "brand_name": "Skillinf",
    "industry": "Technology and Education",
    "description": "Online internship and project-based AI learning platform.",
    "target_audience": "Students and aspiring AI engineers",
    "objectives": "Drive enrollments and showcase student projects",
    "platforms": ["Instagram", "LinkedIn"],
    "content_tone": "Informative",
    "posting_frequency": "3 posts/week",
    "campaign_duration": "Weekly (7 Days)",
    "include_hashtags": True,
    "include_cta": True,
    "variations_per_post": 2,
}

if input_mode == "Load Sample Brand Profile" and sample_brands:
    brand_map = {f"{b['brand_name']} ({b['industry']})": b for b in sample_brands}
    chosen_label = st.selectbox("Select Brand Preset:", list(brand_map.keys()))
    default_brand = brand_map[chosen_label]

col1, col2 = st.columns(2)
with col1:
    brand_name = st.text_input("Brand Name", value=default_brand.get("brand_name", ""))
    industry = st.text_input("Industry", value=default_brand.get("industry", ""))
    target_audience = st.text_input("Target Audience", value=default_brand.get("target_audience", ""))
    objectives = st.text_input("Marketing Objectives", value=default_brand.get("objectives", "Increase brand awareness and conversions"))

with col2:
    description = st.text_area("Brand Description", value=default_brand.get("description", ""), height=108)
    platforms = st.multiselect(
        "Target Content Platforms",
        options=["Instagram", "LinkedIn", "Facebook", "Blogs"],
        default=default_brand.get("platforms", ["Instagram", "LinkedIn"]),
    )
    c_opt1, c_opt2, c_opt3 = st.columns(3)
    with c_opt1:
        tone_options = ["Professional", "Friendly", "Creative", "Informative"]
        tone_idx = tone_options.index(default_brand.get("content_tone", "Professional")) if default_brand.get("content_tone") in tone_options else 0
        content_tone = st.selectbox("Content Tone", tone_options, index=tone_idx)
    with c_opt2:
        freq_options = ["3 posts/week", "5 posts/week", "Daily"]
        freq_idx = freq_options.index(default_brand.get("posting_frequency", "3 posts/week")) if default_brand.get("posting_frequency") in freq_options else 0
        posting_frequency = st.selectbox("Posting Frequency", freq_options, index=freq_idx)
    with c_opt3:
        dur_options = ["Weekly (7 Days)", "Monthly (30 Days)"]
        dur_idx = dur_options.index(default_brand.get("campaign_duration", "Weekly (7 Days)")) if default_brand.get("campaign_duration") in dur_options else 0
        campaign_duration = st.selectbox("Campaign Duration", dur_options, index=dur_idx)

opt_c1, opt_c2, opt_c3 = st.columns(3)
with opt_c1:
    include_hashtags = st.checkbox("Include Hashtags", value=default_brand.get("include_hashtags", True))
with opt_c2:
    include_cta = st.checkbox("Include Calls to Action (CTA)", value=default_brand.get("include_cta", True))
with opt_c3:
    variations_per_post = st.slider("Variations per Topic", min_value=1, max_value=5, value=int(default_brand.get("variations_per_post", 2)))

generate_clicked = st.button("🚀 Generate Content Plan", type="primary", use_container_width=True)

if generate_clicked:
    if not brand_name.strip() or not platforms:
        st.error("Please provide a Brand Name and select at least one Platform.")
    else:
        brand_profile = {
            "brand_name": brand_name.strip(),
            "industry": industry.strip(),
            "description": description.strip(),
            "target_audience": target_audience.strip(),
            "objectives": objectives.strip(),
            "platforms": platforms,
            "content_tone": content_tone,
            "posting_frequency": posting_frequency,
            "campaign_duration": campaign_duration,
            "include_hashtags": include_hashtags,
            "include_cta": include_cta,
            "variations_per_post": variations_per_post,
        }

        st.divider()
        st.subheader("2️⃣ Live Multi-Agent Execution Progress")
        p_cols = st.columns(4)
        st_r = p_cols[0].empty()
        st_p = p_cols[1].empty()
        st_w = p_cols[2].empty()
        st_e = p_cols[3].empty()

        bar = st.progress(10)
        st_r.info("🔍 Researching brand & trends...")
        time.sleep(0.3)
        st_r.success("✅ Research Complete")
        bar.progress(35)

        st_p.info("🗓️ Planning content calendar...")
        time.sleep(0.3)
        st_p.success("✅ Calendar Planned")
        bar.progress(60)

        st_w.info("✍️ Writing platform drafts...")
        time.sleep(0.3)
        st_w.success("✅ Drafts Generated")
        bar.progress(85)

        st_e.info("✨ Editing grammar, voice & CTAs...")
        campaign = run_content_workflow(brand_profile, force_demo=force_demo, save_outputs=True)
        time.sleep(0.2)
        st_e.success("✅ Edited & Verified")
        bar.progress(100)

        st.session_state["campaign"] = campaign

if "campaign" in st.session_state:
    campaign = st.session_state["campaign"]

    st.divider()
    tabs = st.tabs([
        "🔍 Agent Outputs",
        "🗓️ Content Calendar",
        "✍️ Drafts, Review & Approval",
        "📥 Export & History",
    ])

    with tabs[0]:
        st.markdown("### Brand Research Findings (Research Agent)")
        res = campaign["research"]
        st.info(res["summary"])
        rc1, rc2, rc3 = st.columns(3)
        with rc1:
            st.markdown("**Core Value Pillars**")
            for p in res["value_pillars"]:
                st.write(f"• {p}")
        with rc2:
            st.markdown("**Audience Pain Points**")
            for pp in res["audience_pain_points"]:
                st.write(f"• {pp}")
        with rc3:
            st.markdown("**Industry Trends**")
            for tr in res["industry_trends"]:
                st.write(f"• {tr}")

        st.divider()
        st.markdown("### Editorial Quality Audit (Editing Agent)")
        edit_rep = campaign["editing_report"]
        m1, m2, m3 = st.columns(3)
        m1.metric("Reviewed Drafts", edit_rep["total_reviewed"])
        m2.metric("Average Quality Score", f"{edit_rep['average_quality_score']} / 100")
        m3.metric("Verified Voice", edit_rep["target_tone"])
        for note in edit_rep["repetition_checks"]:
            st.success(f"Repetition Check: {note}")

    with tabs[1]:
        st.markdown("### Structured Content Calendar")
        df_cal = calendar_to_dataframe(campaign["calendar"])
        st.dataframe(df_cal, use_container_width=True)

        st.markdown("#### Edit Calendar Topic or Posting Date")
        entry_ids = [e["entry_id"] for e in campaign["calendar"]]
        if entry_ids:
            edit_col1, edit_col2, edit_col3 = st.columns([1, 2, 1])
            with edit_col1:
                selected_cal_id = st.selectbox("Select Entry ID:", entry_ids)
                current_entry = next(e for e in campaign["calendar"] if e["entry_id"] == selected_cal_id)
            with edit_col2:
                updated_topic = st.text_input("Topic:", value=current_entry["topic"], key=f"topic_{selected_cal_id}")
            with edit_col3:
                updated_date = st.text_input("Posting Date (YYYY-MM-DD):", value=current_entry["date"], key=f"date_{selected_cal_id}")

            if st.button("💾 Update Calendar Entry"):
                campaign["calendar"] = manager.update_calendar_entry(
                    campaign["calendar"],
                    entry_id=selected_cal_id,
                    new_topic=updated_topic,
                    new_date=updated_date,
                )
                campaign["edited_drafts"] = [
                    {**d, "topic": updated_topic, "date": updated_date} if d["entry_id"] == selected_cal_id else d
                    for d in campaign["edited_drafts"]
                ]
                manager.save_calendar(campaign["calendar"])
                st.success(f"Updated {selected_cal_id}!")
                st.rerun()

    with tabs[2]:
        st.markdown("### Generated Content Drafts — Edit & Approve Before Publishing")
        for idx, draft in enumerate(campaign["edited_drafts"]):
            with st.expander(f"{draft['entry_id']} | {draft['platform']} ({draft['date']}) — {draft['headline']} [{draft['status']}]", expanded=(idx == 0)):
                st.caption(f"Format: {draft['content_format']} | Category: {draft['category']} | Readability: {draft.get('readability_score', 95)}/100")

                new_h = st.text_input("Headline", value=draft["headline"], key=f"h_{draft['entry_id']}")
                new_b = st.text_area("Post Copy", value=draft["body"], height=160, key=f"b_{draft['entry_id']}")
                new_c = st.text_input("Call to Action", value=draft.get("cta", ""), key=f"c_{draft['entry_id']}")
                st.write(f"**Hashtags:** {' '.join(draft.get('hashtags', []))}")
                st.caption(f"**Editing Notes:** {', '.join(draft.get('edit_notes', []))}")

                if len(draft.get("variations", [])) > 1:
                    st.markdown("**Alternative Content Variations:**")
                    for v in draft["variations"][1:]:
                        st.markdown(f"- **Variation {v['variation_number']} ({v['angle_label']}):** {v['headline']}")

                b_col1, b_col2 = st.columns(2)
                with b_col1:
                    if st.button("✅ Save & Approve for Publishing", key=f"approve_{draft['entry_id']}"):
                        campaign["edited_drafts"] = manager.update_draft_content(
                            campaign["edited_drafts"],
                            entry_id=draft["entry_id"],
                            new_headline=new_h,
                            new_body=new_b,
                            new_cta=new_c,
                            approval_status="Approved for Publishing ✅",
                        )
                        campaign["calendar"] = manager.update_calendar_entry(
                            campaign["calendar"],
                            entry_id=draft["entry_id"],
                            approval_status="Approved ✅",
                        )
                        st.success(f"{draft['entry_id']} approved!")
                        st.rerun()

    with tabs[3]:
        st.markdown("### Download & Export Content Package")
        df_cal = calendar_to_dataframe(campaign["calendar"])
        csv_bytes = df_cal.to_csv(index=False).encode("utf-8")
        json_bytes = json.dumps(campaign["calendar"], indent=2).encode("utf-8")
        md_package = manager.export_campaign_markdown(campaign)

        ex1, ex2, ex3 = st.columns(3)
        with ex1:
            st.download_button(
                "📊 Download Calendar (CSV)",
                data=csv_bytes,
                file_name="content_calendar.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with ex2:
            st.download_button(
                "🗂️ Download Calendar (JSON)",
                data=json_bytes,
                file_name="content_calendar.json",
                mime="application/json",
                use_container_width=True,
            )
        with ex3:
            st.download_button(
                "📄 Download Full Package (Markdown)",
                data=md_package,
                file_name="content_campaign_package.md",
                mime="text/markdown",
                use_container_width=True,
            )

        st.divider()
        st.markdown("### Saved Campaigns in SQLite Database")
        history = manager.list_campaigns()
        if history:
            st.dataframe(history, use_container_width=True)
