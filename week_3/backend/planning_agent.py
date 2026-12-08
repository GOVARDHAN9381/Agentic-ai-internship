from crewai import Agent, Task


CONTENT_CATEGORIES = ["Educational", "Promotional", "Informative", "Engaging"]

PLATFORM_FORMAT_MAP = {
    "Instagram": ["Carousel Post", "Reel Script", "Visual Story", "Single Graphic Post"],
    "LinkedIn": ["Thought Leadership Article", "Industry Carousel", "Case Study Post", "Technical Breakdown"],
    "Facebook": ["Product Spotlight", "Promotional Offer", "Community Poll", "Customer Story"],
    "Blogs": ["Long-Form How-To Guide", "Industry Deep Dive", "Listicle & Best Practices", "Case Study"],
}


def create_planning_agent(llm=None) -> Agent:
    """Create the CrewAI Planning Agent for content strategy and idea generation."""
    kwargs = {
        "role": "Lead Content Strategist & Calendar Planner",
        "goal": (
            "Analyze brand research findings to generate diverse, non-repetitive content ideas "
            "categorized by intent and organized into a structured content calendar."
        ),
        "backstory": (
            "You are a strategic content director who turns market research into cohesive, "
            "high-converting editorial roadmaps. You carefully balance educational, promotional, "
            "informative, and engaging themes across platforms while eliminating topic duplication."
        ),
        "verbose": True,
        "allow_delegation": False,
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)


def create_planning_task(agent: Agent, brand_profile: dict, context_tasks: list = None) -> Task:
    """Create the CrewAI Task for building a non-repetitive content strategy and calendar."""
    platforms = ", ".join(brand_profile.get("platforms", ["Instagram", "LinkedIn"]))
    duration = brand_profile.get("campaign_duration", "Weekly (7 Days)")
    frequency = brand_profile.get("posting_frequency", "3 posts/week")
    tone = brand_profile.get("content_tone", "Professional")

    kwargs = {
        "description": (
            f"Using the Research Brief for '{brand_profile.get('brand_name')}', build a structured content plan:\n"
            f"- Platforms: {platforms}\n"
            f"- Campaign Duration: {duration}\n"
            f"- Posting Frequency: {frequency}\n"
            f"- Desired Tone: {tone}\n\n"
            "Requirements:\n"
            "1. Generate distinct, non-repetitive content ideas aligned with the target audience.\n"
            "2. Categorize each idea into Educational, Promotional, Informative, or Engaging.\n"
            "3. Specify posting date/day, platform, topic, and content format.\n"
            "4. Ensure zero duplicate topics across the schedule."
        ),
        "expected_output": (
            "A structured content strategy and calendar table listing Day/Date, Platform, "
            "Content Category, Content Format, and Unique Topic."
        ),
        "agent": agent,
    }
    if context_tasks:
        kwargs["context"] = context_tasks
    return Task(**kwargs)


def _build_domain_topic_bank(research_findings: dict) -> list:
    """Generate a rich bank of non-repetitive topic blueprints tailored to the brand domain."""
    name = research_findings.get("brand_name", "Our Brand")
    domain_key = research_findings.get("domain_key", "general_business")
    desc = research_findings.get("summary", "")

    if domain_key == "ecommerce_fashion":
        return [
            {
                "topic": f"5 Effortless Ways to Style {name}'s New Season Essentials",
                "category": "Educational",
                "angle": "Mix-and-match capsule styling tips for work-to-weekend wear",
            },
            {
                "topic": f"Flash Weekend Showcase: Best-Selling Silhouettes at {name}",
                "category": "Promotional",
                "angle": "Highlight customer-favorite pieces with limited-time bundle savings",
            },
            {
                "topic": f"Inside Our Fabrics: How {name} Balances Breathability & Durability",
                "category": "Informative",
                "angle": "Transparent look at stitching, material quality, and care longevity",
            },
            {
                "topic": "This or That Wardrobe Poll: Classic Neutrals vs. Bold Prints",
                "category": "Engaging",
                "angle": "Interactive community vote driving comments and preferences",
            },
            {
                "topic": f"Customer Fit Spotlight: Real Stories & Reviews from {name} Shoppers",
                "category": "Promotional",
                "angle": "Social proof showcasing fit confidence across diverse body types",
            },
            {
                "topic": "3 Care Tips to Make Your Favorite Outfits Last Twice as Long",
                "category": "Educational",
                "angle": "Practical garment care guide building long-term customer trust",
            },
            {
                "topic": f"Weekend Ready: Complete Outfit Checklist for Effortless Comfort",
                "category": "Engaging",
                "angle": "Saveable checklist encouraging shares and direct product exploration",
            },
        ]

    if domain_key == "edtech":
        return [
            {
                "topic": f"How {name} Prepares Learners for Real-World Agentic AI Careers",
                "category": "Informative",
                "angle": "Bridge from foundational concepts to production multi-agent portfolios",
            },
            {
                "topic": "Step-by-Step Roadmap: Building Your First Multi-Agent Workflow in Python",
                "category": "Educational",
                "angle": "Actionable 4-step breakdown learners can bookmark and practice today",
            },
            {
                "topic": f"Student Spotlight: From Classroom Theory to Live GitHub Projects with {name}",
                "category": "Engaging",
                "angle": "Celebrating learner milestones and hands-on internship outcomes",
            },
            {
                "topic": f"Enroll Now: Hands-On Tech & AI Internship Tracks at {name}",
                "category": "Promotional",
                "angle": "Highlight guided mentorship, real project reviews, and career readiness",
            },
            {
                "topic": "Top 5 Prompt Engineering & Agent Design Habits Employers Look For",
                "category": "Educational",
                "angle": "Practical industry checklist for aspiring AI engineers",
            },
            {
                "topic": "Poll: Which AI Skill Are You Mastering Next — CrewAI, RAG, or Fine-Tuning?",
                "category": "Engaging",
                "angle": "Community conversation starter for students and developers",
            },
            {
                "topic": f"Inside {name}'s Project Guidance Framework: Why Build-First Learning Works",
                "category": "Informative",
                "angle": "Explain the pedagogy behind weekly real-world project deliverables",
            },
        ]

    if domain_key == "tech_software":
        return [
            {
                "topic": f"How {name} Automates Complex Workflows Using AI & Modern Web Architecture",
                "category": "Informative",
                "angle": "Architecture overview showing measurable speed and reliability gains",
            },
            {
                "topic": "5 Signs Your Legacy Web App Needs an AI-Ready Architecture Upgrade",
                "category": "Educational",
                "angle": "Diagnostic checklist for CTOs, product managers, and engineering teams",
            },
            {
                "topic": f"Client Impact Story: Cutting Operational Turnaround by 60% with {name}",
                "category": "Promotional",
                "angle": "Outcome-driven case study with clear business metrics and CTA",
            },
            {
                "topic": "Engineering Deep Dive: Designing Resilient APIs & Multi-Agent Pipelines",
                "category": "Educational",
                "angle": "Technical patterns for fault tolerance, observability, and clean handoffs",
            },
            {
                "topic": "Debate: Monolithic Prompts vs. Specialized Multi-Agent Systems in Production",
                "category": "Engaging",
                "angle": "Thought-provoking comparison inviting developer and architect feedback",
            },
            {
                "topic": f"Book a Technical Architecture Discovery Session with {name}",
                "category": "Promotional",
                "angle": "Consultative offer for custom AI integration and full-stack web delivery",
            },
            {
                "topic": "2026 Engineering Benchmark: Security, Latency, and Scalability Best Practices",
                "category": "Informative",
                "angle": "Executive summary of production standards for modern digital products",
            },
        ]

    return [
        {
            "topic": f"Unlocking Better Outcomes: What Sets {name} Apart",
            "category": "Informative",
            "angle": f"Clear overview of {name}'s core value proposition ({desc[:80]})",
        },
        {
            "topic": f"5 Actionable Tips Every Customer Should Know from {name}",
            "category": "Educational",
            "angle": "Practical advice solving common audience challenges",
        },
        {
            "topic": f"Special Spotlight: Start Your Journey with {name} Today",
            "category": "Promotional",
            "angle": "Direct offer highlighting key benefits and easy onboarding",
        },
        {
            "topic": "Community Q&A: What Is Your Biggest Challenge This Month?",
            "category": "Engaging",
            "angle": "Interactive post inviting audience comments and dialogue",
        },
        {
            "topic": f"Behind the Scenes at {name}: How We Deliver Consistent Quality",
            "category": "Informative",
            "angle": "Humanizing team story showcasing process and dedication",
        },
        {
            "topic": "Quick-Start Checklist for Achieving Faster Results",
            "category": "Educational",
            "angle": "Saveable guide tailored to audience goals",
        },
    ]


def run_planning_simulation(
    brand_profile: dict,
    research_findings: dict,
    num_ideas: int = 6,
) -> list:
    """
    Generate unique, non-repetitive, platform-mapped content ideas based on brand research.
    """
    platforms = brand_profile.get("platforms") or ["Instagram", "LinkedIn"]
    topic_bank = _build_domain_topic_bank(research_findings)

    ideas = []
    seen_topics = set()
    for idx in range(num_ideas):
        blueprint = topic_bank[idx % len(topic_bank)]
        platform = platforms[idx % len(platforms)]
        formats = PLATFORM_FORMAT_MAP.get(platform, ["Social Post"])
        fmt = formats[idx % len(formats)]

        topic_title = blueprint["topic"]
        if topic_title.lower() in seen_topics:
            topic_title = f"{topic_title} ({platform} Edition #{idx + 1})"
        seen_topics.add(topic_title.lower())

        ideas.append(
            {
                "idea_id": f"IDEA-{idx + 1:02d}",
                "platform": platform,
                "category": blueprint["category"],
                "content_format": fmt,
                "topic": topic_title,
                "angle": blueprint["angle"],
                "tone": brand_profile.get("content_tone", "Professional"),
            }
        )

    return ideas
