from crewai import Agent, Task


TONE_PROFILES = {
    "Professional": {
        "opener": "In today's competitive landscape,",
        "voice_note": "Authoritative, precise, executive-ready, and data-conscious.",
        "cta_style": "Connect with our team to explore structured implementation.",
    },
    "Friendly": {
        "opener": "Hey there! Ever wondered how",
        "voice_note": "Warm, conversational, approachable, and encouraging.",
        "cta_style": "Drop your thoughts below or message us anytime—we'd love to chat!",
    },
    "Creative": {
        "opener": "Imagine transforming the ordinary into",
        "voice_note": "Vivid, imaginative, story-driven, and bold.",
        "cta_style": "Ready to reimagine what's possible? Tap the link and dive in.",
    },
    "Informative": {
        "opener": "Here is a clear breakdown of",
        "voice_note": "Objective, educational, structured, and insight-rich.",
        "cta_style": "Bookmark this guide and share it with a colleague who will find it useful.",
    },
}


def create_writing_agent(llm=None) -> Agent:
    """Create the CrewAI Writing Agent for platform-specific content drafting."""
    kwargs = {
        "role": "Senior Multi-Platform Copywriter & Content Creator",
        "goal": (
            "Transform planned content calendar topics into compelling, platform-tailored posts, "
            "captions, headlines, blog drafts, hashtags, and calls to action in the exact brand voice."
        ),
        "backstory": (
            "You are a versatile brand copywriter skilled in tailoring messaging across Instagram, "
            "LinkedIn, Facebook, and long-form Blogs. You adapt effortlessly between professional, "
            "friendly, creative, and informative tones while ensuring every variation stays fresh and on-brand."
        ),
        "verbose": True,
        "allow_delegation": False,
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)


def create_writing_task(agent: Agent, brand_profile: dict, context_tasks: list = None) -> Task:
    """Create the CrewAI Task for drafting content from the calendar."""
    tone = brand_profile.get("content_tone", "Professional")
    include_hashtags = brand_profile.get("include_hashtags", True)
    include_cta = brand_profile.get("include_cta", True)
    variations = brand_profile.get("variations_per_post", 1)

    kwargs = {
        "description": (
            f"Using the planned content calendar for '{brand_profile.get('brand_name')}', write complete drafts:\n"
            f"- Brand Description: {brand_profile.get('description')}\n"
            f"- Content Tone: {tone}\n"
            f"- Include Hashtags: {include_hashtags}\n"
            f"- Include Calls to Action (CTA): {include_cta}\n"
            f"- Variations per topic: {variations}\n\n"
            "For every calendar entry produce:\n"
            "1. Attention-grabbing Headline / Hook tailored to the platform.\n"
            "2. Body Copy aligned with the brand's actual products/services and chosen tone.\n"
            "3. Relevant Hashtags and a clear Call to Action (when enabled).\n"
            "4. Distinct angles for each requested variation with zero copy-paste repetition."
        ),
        "expected_output": (
            "Complete platform-specific content drafts containing Headlines, Body Copy, "
            "Hashtags, CTAs, and distinct variations mapped to each calendar entry."
        ),
        "agent": agent,
    }
    if context_tasks:
        kwargs["context"] = context_tasks
    return Task(**kwargs)


def _generate_hashtags(brand_profile: dict, platform: str, category: str) -> list:
    """Build clean, relevant hashtags for the brand and platform."""
    brand_tag = "".join(ch for ch in brand_profile.get("brand_name", "Brand") if ch.isalnum())
    industry_words = [
        "".join(ch for ch in w if ch.isalnum())
        for w in brand_profile.get("industry", "Tech").split()
        if len(w) > 2
    ]
    base_tags = [f"#{brand_tag}"] + [f"#{w}" for w in industry_words[:2]]

    domain_tags = []
    desc_l = f"{brand_profile.get('industry', '')} {brand_profile.get('description', '')}".lower()
    if any(k in desc_l for k in ["clothing", "fashion", "apparel", "store"]):
        domain_tags = ["#StyleGuide", "#OOTD", "#ShopOnline", "#WardrobeEssentials"]
    elif any(k in desc_l for k in ["education", "skillinf", "learning", "internship"]):
        domain_tags = ["#AgenticAI", "#CareerGrowth", "#TechSkills", "#LearnByBuilding"]
    elif any(k in desc_l for k in ["ai", "software", "web", "tech"]):
        domain_tags = ["#AgenticAI", "#SoftwareEngineering", "#WebDevelopment", "#DigitalInnovation"]
    else:
        domain_tags = ["#ContentStrategy", "#BrandGrowth", f"#{category}"]

    all_tags = []
    for t in base_tags + domain_tags:
        if t not in all_tags:
            all_tags.append(t)

    limit = 3 if platform == "LinkedIn" else 5
    return all_tags[:limit]


def _compose_platform_body(
    brand_profile: dict,
    entry: dict,
    variation_index: int = 0,
) -> dict:
    """Compose a tone-aware, platform-tailored draft for a single calendar item and variation."""
    brand = brand_profile.get("brand_name", "Our Brand")
    desc = brand_profile.get("description", "delivering quality solutions")
    audience = brand_profile.get("target_audience", "our community")
    tone = brand_profile.get("content_tone", "Professional")
    platform = entry.get("platform", "Instagram")
    topic = entry.get("topic", "Brand Spotlight")
    angle = entry.get("angle", "Practical insights for our audience")
    category = entry.get("category", "Informative")
    include_hashtags = brand_profile.get("include_hashtags", True)
    include_cta = brand_profile.get("include_cta", True)

    tone_cfg = TONE_PROFILES.get(tone, TONE_PROFILES["Professional"])

    # Distinct framing hooks so multiple variations for the same topic never repeat
    variation_angles = [
        ("Key Takeaway", f"Spotlight on practical execution for {audience}"),
        ("Story & Impact", f"Real-world transformation enabled by {brand}"),
        ("Myth vs. Reality", f"Clearing up common misconceptions around {topic.split(':')[0]}"),
        ("Quick Checklist", f"3 actionable steps you can apply today"),
        ("Future Outlook", f"Why forward-thinking teams prioritize this right now"),
    ]
    angle_label, angle_focus = variation_angles[variation_index % len(variation_angles)]

    # Tone-calibrated headlines and copy
    if tone == "Friendly":
        headline = f"{topic} — Let's Break It Down Together!" if variation_index == 0 else f"{angle_label}: {topic}"
        intro = f"Hey {audience}! We know navigating {desc.lower().rstrip('.')} can feel overwhelming, so here's a warm, simple take on {angle.lower()}."
        cta = f"Which tip resonated most with you? Drop a comment below or say hello to the {brand} team!"
    elif tone == "Creative":
        headline = f"Reimagine {topic}" if variation_index == 0 else f"{angle_label} | {topic}"
        intro = f"What if {audience} could turn everyday challenges into standout wins? At {brand}, we craft {desc.lower().rstrip('.')} with {angle_focus.lower()}."
        cta = f"Step into what's next with {brand}—save this post and spark a fresh conversation."
    elif tone == "Informative":
        headline = f"Guide: {topic}" if variation_index == 0 else f"[{angle_label}] {topic}"
        intro = f"Understanding {topic.lower()} starts with clarity. Designed for {audience}, {brand} focuses on {desc.lower().rstrip('.')}—highlighting {angle.lower()}."
        cta = f"Save this breakdown for reference and explore our full resource hub at {brand}."
    else:  # Professional
        headline = topic if variation_index == 0 else f"{topic} — {angle_label}"
        intro = f"For {audience}, strategic execution matters. At {brand}, our focus on {desc.lower().rstrip('.')} empowers teams through {angle.lower()}."
        cta = f"Partner with {brand} to elevate your roadmap. Reach out to schedule a consultation or learn more."

    # Platform formatting rules
    if platform == "Instagram":
        body = (
            f"{intro}\n\n"
            f"✨ Focus ({angle_label}): {angle_focus}\n"
            f"📌 What to remember:\n"
            f"• Align every action with clear audience outcomes\n"
            f"• Keep quality and consistency at the center\n"
            f"• Measure progress and iterate every week"
        )
    elif platform == "LinkedIn":
        body = (
            f"{intro}\n\n"
            f"Key Perspective ({angle_label}):\n"
            f"Organizations and professionals seeking measurable impact look beyond surface trends. "
            f"By focusing on {angle_focus.lower()}, {brand} helps {audience} achieve sustainable results.\n\n"
            f"3 Takeaways:\n"
            f"1. Anchor strategy in verified audience needs.\n"
            f"2. Standardize workflows for reliable quality.\n"
            f"3. Iterate continuously using real feedback."
        )
    elif platform == "Facebook":
        body = (
            f"{intro}\n\n"
            f"👉 {angle_label}: {angle_focus}\n"
            f"Whether you are discovering {brand} for the first time or already part of our community, "
            f"we built this with {audience} in mind!"
        )
    else:  # Blogs or other long-form
        body = (
            f"### {headline}\n\n"
            f"{intro}\n\n"
            f"#### Why {angle_label} Matters\n"
            f"{angle_focus}. When {audience} evaluate solutions in this space, clarity and execution make the difference.\n\n"
            f"#### Actionable Framework\n"
            f"- **Audit Current State:** Benchmark where gaps exist today.\n"
            f"- **Apply Best Practices:** Leverage {brand}'s approach to {desc.lower().rstrip('.')}.\n"
            f"- **Review & Optimize:** Track engagement and refine over time."
        )

    hashtags = _generate_hashtags(brand_profile, platform, category) if include_hashtags else []
    cta_final = cta if include_cta else ""

    return {
        "variation_number": variation_index + 1,
        "angle_label": angle_label,
        "headline": headline,
        "body": body,
        "hashtags": hashtags,
        "cta": cta_final,
        "tone": tone,
        "platform": platform,
    }


def run_writing_simulation(brand_profile: dict, calendar_entries: list) -> list:
    """
    Generate drafts (including optional multiple variations) for each calendar entry.
    """
    variations_count = max(1, int(brand_profile.get("variations_per_post", 1)))
    drafts = []

    for entry in calendar_entries:
        variations = [
            _compose_platform_body(brand_profile, entry, variation_index=v)
            for v in range(variations_count)
        ]
        primary = variations[0]
        drafts.append(
            {
                "entry_id": entry["entry_id"],
                "date": entry["date"],
                "platform": entry["platform"],
                "category": entry["category"],
                "content_format": entry["content_format"],
                "topic": entry["topic"],
                "headline": primary["headline"],
                "body": primary["body"],
                "hashtags": primary["hashtags"],
                "cta": primary["cta"],
                "tone": brand_profile.get("content_tone", "Professional"),
                "variations": variations,
                "status": "Drafted",
            }
        )

    return drafts
