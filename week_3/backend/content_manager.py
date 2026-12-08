import json
import sqlite3
from datetime import datetime
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DATA_DIR / "content_hub.db"


class ContentManager:
    """
    Manages persistence, manual editing, approval workflows, and exports
    for brand profiles, content ideas, content calendars, and polished drafts.
    """

    def __init__(self, data_dir: Path = None):
        self.data_dir = Path(data_dir) if data_dir else DATA_DIR
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.data_dir / "content_hub.db"
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS campaigns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    brand_name TEXT NOT NULL,
                    industry TEXT,
                    platforms TEXT,
                    tone TEXT,
                    created_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save_ideas(self, ideas: list, filename: str = "content_ideas.json") -> Path:
        path = self.data_dir / filename
        path.write_text(json.dumps(ideas, indent=2), encoding="utf-8")
        return path

    def save_calendar(self, calendar_entries: list, filename: str = "content_calendar.json") -> Path:
        path = self.data_dir / filename
        path.write_text(json.dumps(calendar_entries, indent=2), encoding="utf-8")
        return path

    def save_campaign_to_db(self, campaign_result: dict) -> int:
        brand = campaign_result.get("brand_profile", {})
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO campaigns (brand_name, industry, platforms, tone, created_at, payload_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    brand.get("brand_name", "Unknown"),
                    brand.get("industry", ""),
                    ", ".join(brand.get("platforms", [])),
                    brand.get("content_tone", "Professional"),
                    datetime.now().isoformat(timespec="seconds"),
                    json.dumps(campaign_result),
                ),
            )
            conn.commit()
            return cursor.lastrowid

    def list_campaigns(self) -> list:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT id, brand_name, industry, platforms, tone, created_at FROM campaigns ORDER BY id DESC"
            ).fetchall()
        return [
            {
                "id": r[0],
                "brand_name": r[1],
                "industry": r[2],
                "platforms": r[3],
                "tone": r[4],
                "created_at": r[5],
            }
            for r in rows
        ]

    @staticmethod
    def update_calendar_entry(
        calendar_entries: list,
        entry_id: str,
        new_topic: str = None,
        new_date: str = None,
        approval_status: str = None,
    ) -> list:
        """Allow users to manually edit topics, posting dates, or approval status."""
        updated = []
        for entry in calendar_entries:
            item = dict(entry)
            if item.get("entry_id") == entry_id:
                if new_topic is not None and new_topic.strip():
                    item["topic"] = new_topic.strip()
                if new_date is not None and new_date.strip():
                    item["date"] = new_date.strip()
                    try:
                        dt = datetime.fromisoformat(item["date"])
                        item["day_name"] = dt.strftime("%A")
                    except ValueError:
                        pass
                if approval_status is not None:
                    item["approval_status"] = approval_status
            updated.append(item)
        return updated

    @staticmethod
    def update_draft_content(
        drafts: list,
        entry_id: str,
        new_headline: str = None,
        new_body: str = None,
        new_cta: str = None,
        approval_status: str = None,
    ) -> list:
        """Allow manual editing and approval of generated drafts before publishing."""
        updated = []
        for draft in drafts:
            item = dict(draft)
            if item.get("entry_id") == entry_id:
                if new_headline is not None:
                    item["headline"] = new_headline
                if new_body is not None:
                    item["body"] = new_body
                if new_cta is not None:
                    item["cta"] = new_cta
                if approval_status is not None:
                    item["status"] = approval_status
            updated.append(item)
        return updated

    @staticmethod
    def export_campaign_markdown(campaign_result: dict) -> str:
        """Render the complete multi-agent output as a downloadable Markdown package."""
        brand = campaign_result.get("brand_profile", {})
        research = campaign_result.get("research", {})
        cal_md = campaign_result.get("calendar_markdown", "")
        drafts = campaign_result.get("edited_drafts", [])
        edit_rep = campaign_result.get("editing_report", {})

        sections = [
            f"# AI Content Plan & Creation Package: {brand.get('brand_name', 'Brand')}",
            f"**Industry:** {brand.get('industry')}  ",
            f"**Target Audience:** {brand.get('target_audience')}  ",
            f"**Platforms:** {', '.join(brand.get('platforms', []))}  ",
            f"**Content Tone:** {brand.get('content_tone', 'Professional')}  ",
            f"**Duration & Frequency:** {brand.get('campaign_duration')} ({brand.get('posting_frequency')})  ",
            "",
            "---",
            "",
            "## 1. Brand & Market Research (Research Agent)",
            research.get("summary", ""),
            "",
            "**Core Value Pillars:**",
        ]
        for p in research.get("value_pillars", []):
            sections.append(f"- {p}")

        sections.append("\n**Industry Trends:**")
        for t in research.get("industry_trends", []):
            sections.append(f"- {t}")

        sections.extend([
            "",
            "---",
            "",
            "## 2. Structured Content Calendar (Planning Agent)",
            cal_md,
            "",
            "---",
            "",
            "## 3. Polished Content Drafts (Writing & Editing Agents)",
        ])

        for d in drafts:
            tags = " ".join(d.get("hashtags", []))
            sections.extend([
                f"### {d['entry_id']} — {d['platform']} ({d['date']}) | {d['content_format']}",
                f"**Topic:** {d['topic']}  ",
                f"**Status:** {d.get('status')} | **Readability Score:** {d.get('readability_score', 95)}/100",
                "",
                f"#### {d['headline']}",
                "",
                d["body"],
                "",
            ])
            if d.get("cta"):
                sections.append(f"**Call to Action:** {d['cta']}  ")
            if tags:
                sections.append(f"**Hashtags:** {tags}  ")
            if len(d.get("variations", [])) > 1:
                sections.append("\n**Additional Variations:**")
                for v in d["variations"][1:]:
                    sections.append(f"- **Variation {v['variation_number']} ({v['angle_label']}):** {v['headline']}")
            sections.append("\n---")

        sections.extend([
            "",
            "## 4. Editorial QA Summary (Editing Agent)",
            f"- **Total Pieces Reviewed:** {edit_rep.get('total_reviewed', len(drafts))}",
            f"- **Average Quality Score:** {edit_rep.get('average_quality_score', 95)} / 100",
            f"- **Brand Voice Verified:** {edit_rep.get('target_tone')}",
        ])
        for note in edit_rep.get("repetition_checks", []):
            sections.append(f"- **Repetition Check:** {note}")

        return "\n".join(sections)
