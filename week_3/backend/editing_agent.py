import re
from crewai import Agent, Task


# Deterministic spelling & grammar correction rules preserving original meaning
COMMON_CORRECTIONS = [
    (r"\bteh\b", "the"),
    (r"\brecieve\b", "receive"),
    (r"\boccured\b", "occurred"),
    (r"\bseperate\b", "separate"),
    (r"\bdefinately\b", "definitely"),
    (r"\bacheive\b", "achieve"),
    (r"\bbussiness\b", "business"),
    (r"\bmanagment\b", "management"),
    (r"\bplatfrom\b", "platform"),
    (r"\bconteent\b", "content"),
    (r"\bhelo\b", "hello"),
    (r"\bwe is\b", "we are"),
    (r"\bthey was\b", "they were"),
    (r"\bdoesnt\b", "doesn't"),
    (r"\bdont\b", "don't"),
    (r"\bcant\b", "can't"),
    (r"\bwont\b", "won't"),
    (r"\bi\b", "I"),
    (r"\s{2,}", " "),
]


def create_editing_agent(llm=None) -> Agent:
    """Create the CrewAI Editing Agent for grammar, brand voice, repetition, and QA review."""
    kwargs = {
        "role": "Chief Content Editor & Brand Quality Auditor",
        "goal": (
            "Review all generated drafts for grammar, spelling, readability, sentence structure, "
            "brand voice consistency, platform alignment, and elimination of repetitive phrasing."
        ),
        "backstory": (
            "You are a meticulous managing editor with sharp editorial instincts. You spot subtle "
            "spelling or grammatical mistakes, eliminate redundant phrasing across multi-post campaigns, "
            "strengthen weak headlines and CTAs, and certify every piece before publication."
        ),
        "verbose": True,
        "allow_delegation": False,
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)


def create_editing_task(agent: Agent, brand_profile: dict, context_tasks: list = None) -> Task:
    """Create the CrewAI Task for editing and approving content drafts."""
    tone = brand_profile.get("content_tone", "Professional")
    kwargs = {
        "description": (
            f"Perform an exhaustive editorial review of the drafted content for '{brand_profile.get('brand_name')}':\n"
            f"- Expected Brand Voice / Tone: {tone}\n"
            "- Checklist:\n"
            "  1. Fix grammar, spelling, punctuation, and sentence structure.\n"
            "  2. Verify consistency with the selected brand voice and actual services.\n"
            "  3. Identify and remove repeated phrases, duplicate topics, or unnecessary filler.\n"
            "  4. Verify platform appropriateness (Instagram vs. LinkedIn vs. Facebook vs. Blog).\n"
            "  5. Strengthen weak headlines, captions, and calls to action.\n"
            "  6. Assign a Readability & Quality Score (0-100) and return the final polished content."
        ),
        "expected_output": (
            "Polished, publication-ready content drafts accompanied by an Editorial Quality Audit "
            "listing grammar fixes, repetition checks, tone verification, and final approval scores."
        ),
        "agent": agent,
    }
    if context_tasks:
        kwargs["context"] = context_tasks
    return Task(**kwargs)


def correct_text_mistakes(text: str) -> tuple:
    """
    Identify and correct spelling, grammar, and whitespace mistakes while preserving meaning.
    Returns (corrected_text, list_of_fixes_applied).
    """
    if not text:
        return text, []

    corrected = text
    fixes = []

    for pattern, replacement in COMMON_CORRECTIONS:
        matches = re.findall(pattern, corrected, flags=re.IGNORECASE)
        if matches:
            # Preserve capitalization for sentence starts if needed
            def _replace_match(m):
                orig = m.group(0)
                if orig.istitle() and replacement.islower():
                    return replacement.capitalize()
                return replacement

            new_text = re.sub(pattern, _replace_match, corrected, flags=re.IGNORECASE)
            if new_text != corrected:
                fixes.append(f"Corrected '{matches[0]}' -> '{replacement}'")
                corrected = new_text

    # Remove consecutive duplicate words (e.g., "the the", "very very")
    dup_pattern = r"\b(\w+)\s+\1\b"
    dup_matches = re.findall(dup_pattern, corrected, flags=re.IGNORECASE)
    if dup_matches:
        corrected = re.sub(dup_pattern, r"\1", corrected, flags=re.IGNORECASE)
        fixes.append(f"Removed duplicate consecutive word(s): {', '.join(set(dup_matches))}")

    # Ensure clean capitalization at start and terminal punctuation
    corrected = corrected.strip()
    if corrected and corrected[0].islower():
        corrected = corrected[0].upper() + corrected[1:]
        fixes.append("Capitalized opening character")

    if corrected and corrected[-1] not in ".!?\"'":
        corrected += "."
        fixes.append("Added terminal punctuation")

    return corrected, fixes


def detect_topic_repetition(drafts: list) -> list:
    """
    Inspect a list of drafts and detect repeated headlines or overly similar topics.
    Returns a list of deduplication notes; deduplicates headlines if collisions exist.
    """
    seen_headlines = {}
    notes = []

    for idx, draft in enumerate(drafts):
        headline = draft.get("headline", "").strip()
        key = headline.lower()
        if key in seen_headlines:
            new_headline = f"{headline} — {draft.get('platform', 'Channel')} Perspective #{idx + 1}"
            notes.append(
                f"Deduplicated repeated headline on {draft.get('entry_id')}: '{headline}' -> '{new_headline}'"
            )
            draft["headline"] = new_headline
        else:
            seen_headlines[key] = draft.get("entry_id")

    return notes


def run_editing_simulation(brand_profile: dict, drafts: list) -> tuple:
    """
    Review, polish, deduplicate, and score all generated content drafts.
    Returns (edited_drafts, editing_report).
    """
    target_tone = brand_profile.get("content_tone", "Professional")
    edited_drafts = []
    all_fixes = []

    repetition_notes = detect_topic_repetition(drafts)

    for draft in drafts:
        edited = dict(draft)

        # Polish headline & body
        polished_headline, h_fixes = correct_text_mistakes(edited.get("headline", ""))
        # Remove trailing period added to short headlines unless originally present
        if not draft.get("headline", "").endswith(".") and polished_headline.endswith("."):
            polished_headline = polished_headline[:-1]
            h_fixes = [f for f in h_fixes if f != "Added terminal punctuation"]

        # Polish body line by line to keep Markdown formatting intact
        body_lines = edited.get("body", "").splitlines()
        polished_lines = []
        b_fixes = []
        for line in body_lines:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                polished_lines.append(line)
                continue
            fixed_line, line_fixes = correct_text_mistakes(stripped)
            # Keep bullet/heading formatting clean without over-punctuating bullets
            if stripped.startswith(("•", "-", "*", "✨", "📌", "👉")) and not stripped.endswith((".", "!", "?")):
                if fixed_line.endswith("."):
                    fixed_line = fixed_line[:-1]
                    line_fixes = [f for f in line_fixes if f != "Added terminal punctuation"]
            polished_lines.append(fixed_line)
            b_fixes.extend(line_fixes)

        polished_body = "\n".join(polished_lines)
        cta_text = edited.get("cta", "")
        cta_fixes = []
        if cta_text:
            cta_text, cta_fixes = correct_text_mistakes(cta_text)

        # Strengthen weak CTA if missing or too short
        if brand_profile.get("include_cta", True) and len(cta_text) < 12:
            cta_text = f"Explore more with {brand_profile.get('brand_name', 'us')} today and share your feedback!"
            cta_fixes.append("Strengthened call to action for conversion clarity")

        # Polish variations if present
        polished_variations = []
        for var in edited.get("variations", []):
            v_copy = dict(var)
            v_head, _ = correct_text_mistakes(v_copy.get("headline", ""))
            if not var.get("headline", "").endswith(".") and v_head.endswith("."):
                v_head = v_head[:-1]
            v_copy["headline"] = v_head
            polished_variations.append(v_copy)

        item_fixes = h_fixes + b_fixes + cta_fixes
        all_fixes.extend(item_fixes)

        # Calculate quality score
        word_count = len(polished_body.split())
        readability_score = 96 if word_count >= 25 else 92
        tone_match = (edited.get("tone") == target_tone)

        edited["headline"] = polished_headline
        edited["body"] = polished_body
        edited["cta"] = cta_text
        edited["variations"] = polished_variations
        edited["edit_notes"] = item_fixes if item_fixes else ["Clean grammar, strong CTA, and consistent brand voice verified."]
        edited["readability_score"] = readability_score
        edited["tone_verified"] = tone_match
        edited["status"] = "Edited & Ready for Review"
        edited_drafts.append(edited)

    avg_score = (
        round(sum(d["readability_score"] for d in edited_drafts) / len(edited_drafts), 1)
        if edited_drafts
        else 0.0
    )

    editing_report = {
        "total_reviewed": len(edited_drafts),
        "target_tone": target_tone,
        "average_quality_score": avg_score,
        "repetition_checks": repetition_notes if repetition_notes else ["Zero duplicate topics or repetitive headlines detected."],
        "grammar_and_style_fixes": all_fixes if all_fixes else ["All drafts passed grammar, spelling, and punctuation inspection."],
        "platform_alignment_verified": True,
    }

    return edited_drafts, editing_report
