from datetime import date, timedelta
import pandas as pd


def calculate_post_count(duration: str, frequency: str) -> int:
    """Determine number of calendar entries from campaign duration and posting frequency."""
    is_monthly = "month" in duration.lower() or "30" in duration.lower()
    freq_lower = frequency.lower()

    if "daily" in freq_lower or "7" in freq_lower:
        return 12 if is_monthly else 7
    if "5" in freq_lower:
        return 10 if is_monthly else 5
    if "3" in freq_lower:
        return 8 if is_monthly else 3
    if "2" in freq_lower:
        return 6 if is_monthly else 2
    return 8 if is_monthly else 4


def generate_content_calendar(
    brand_profile: dict,
    content_ideas: list,
    start_date: date = None,
) -> list:
    """
    Create a structured weekly or monthly content calendar linking dates,
    platforms, content types, and unique topics from the Planning Agent.
    """
    base_date = start_date or date.today()
    duration = brand_profile.get("campaign_duration", "Weekly (7 Days)")
    frequency = brand_profile.get("posting_frequency", "3 posts/week")
    is_monthly = "month" in duration.lower() or "30" in duration.lower()

    total_slots = min(len(content_ideas), calculate_post_count(duration, frequency))
    if total_slots == 0:
        return []

    span_days = 28 if is_monthly else 7
    step_days = max(1, span_days // max(1, total_slots))

    calendar_entries = []
    for idx in range(total_slots):
        idea = content_ideas[idx]
        post_date = base_date + timedelta(days=idx * step_days)
        calendar_entries.append(
            {
                "entry_id": f"CAL-{idx + 1:02d}",
                "idea_id": idea.get("idea_id", f"IDEA-{idx + 1:02d}"),
                "date": post_date.isoformat(),
                "day_name": post_date.strftime("%A"),
                "platform": idea["platform"],
                "category": idea["category"],
                "content_format": idea["content_format"],
                "topic": idea["topic"],
                "angle": idea.get("angle", ""),
                "tone": brand_profile.get("content_tone", "Professional"),
                "approval_status": "Pending Review",
            }
        )

    return calendar_entries


def calendar_to_dataframe(calendar_entries: list) -> pd.DataFrame:
    """Convert calendar entries to a clean Pandas DataFrame for UI & CSV export."""
    if not calendar_entries:
        return pd.DataFrame(
            columns=["Entry ID", "Date", "Day", "Platform", "Topic", "Content Type", "Category", "Status"]
        )

    rows = [
        {
            "Entry ID": e["entry_id"],
            "Date": e["date"],
            "Day": e["day_name"],
            "Platform": e["platform"],
            "Topic": e["topic"],
            "Content Type": e["content_format"],
            "Category": e["category"],
            "Status": e.get("approval_status", "Pending Review"),
        }
        for e in calendar_entries
    ]
    return pd.DataFrame(rows)


def calendar_to_markdown(calendar_entries: list) -> str:
    """Render the content calendar as a Markdown table."""
    if not calendar_entries:
        return "_No calendar entries generated._"

    lines = [
        "| Entry ID | Posting Date | Day | Platform | Content Type | Category | Topic | Status |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for e in calendar_entries:
        lines.append(
            f"| **{e['entry_id']}** | {e['date']} | {e['day_name']} | {e['platform']} | "
            f"{e['content_format']} | {e['category']} | {e['topic']} | {e.get('approval_status', 'Pending Review')} |"
        )
    return "\n".join(lines)
