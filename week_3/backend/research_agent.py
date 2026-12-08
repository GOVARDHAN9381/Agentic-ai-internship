import json
from crewai import Agent, Task
from crewai.tools import tool


@tool("Brand & Industry Trend Research Tool")
def brand_trend_research_tool(brand_query: str) -> str:
    """
    Researches a brand's industry landscape, target audience interests,
    high-performing content formats, and trending themes for multi-channel campaigns.
    """
    q = brand_query.strip()
    insights = {
        "query": q,
        "trending_themes": [
            "Behind-the-scenes authenticity & transparent storytelling",
            "Actionable educational micro-guides and carousels",
            "Customer success proof points and measurable outcomes",
            "Interactive community polls and problem-solving threads",
        ],
        "audience_drivers": [
            "Clarity on value proposition within the first 3 seconds",
            "Practical tips that solve immediate pain points",
            "Consistent, recognizable brand voice across channels",
        ],
    }
    return json.dumps(insights, indent=2)


def create_research_agent(llm=None) -> Agent:
    """Create the CrewAI Research Agent for brand, audience, and industry trend analysis."""
    kwargs = {
        "role": "Brand & Market Research Strategist",
        "goal": (
            "Thoroughly research the brand's products, services, target audience, marketing "
            "objectives, and industry trends to uncover high-impact content opportunities."
        ),
        "backstory": (
            "You are a seasoned digital market researcher and audience intelligence analyst. "
            "You excel at dissecting brand positioning, identifying what resonates with target "
            "demographics across Instagram, LinkedIn, Facebook, and Blogs, and surfacing fresh "
            "content angles that drive organic engagement."
        ),
        "verbose": True,
        "allow_delegation": False,
        "tools": [brand_trend_research_tool],
    }
    if llm:
        kwargs["llm"] = llm
    return Agent(**kwargs)


def create_research_task(agent: Agent, brand_profile: dict) -> Task:
    """Create the CrewAI Task for researching a brand profile."""
    platforms = ", ".join(brand_profile.get("platforms", ["Instagram", "LinkedIn"]))
    return Task(
        description=(
            f"Conduct comprehensive brand and audience research for:\n"
            f"- Brand Name: {brand_profile.get('brand_name')}\n"
            f"- Industry: {brand_profile.get('industry')}\n"
            f"- Description: {brand_profile.get('description')}\n"
            f"- Target Audience: {brand_profile.get('target_audience')}\n"
            f"- Marketing Objectives: {brand_profile.get('objectives', 'Brand awareness and lead generation')}\n"
            f"- Target Platforms: {platforms}\n\n"
            "Deliver:\n"
            "1. Brand positioning & core value pillars.\n"
            "2. Target audience persona pain points & frequently discussed topics.\n"
            "3. Platform-specific industry trends & content opportunities.\n"
            "4. Organized research findings ready for the Planning Agent."
        ),
        expected_output=(
            "A structured Brand Research Brief detailing value pillars, audience pain points, "
            "industry trends, and recommended content opportunities per platform."
        ),
        agent=agent,
    )


def run_research_simulation(brand_profile: dict) -> dict:
    """
    Deterministic, domain-aware research engine for offline/demo execution and testing.
    """
    name = brand_profile.get("brand_name", "Brand")
    industry = brand_profile.get("industry", "Technology")
    desc = brand_profile.get("description", "")
    audience = brand_profile.get("target_audience", "Professionals and enthusiasts")
    platforms = brand_profile.get("platforms", ["Instagram", "LinkedIn"])
    objectives = brand_profile.get("objectives", "Increase engagement, trust, and conversions")

    combined = f"{name} {industry} {desc}".lower()

    if any(k in combined for k in ["clothing", "fashion", "apparel", "store", "boutique", "wear"]):
        domain_key = "ecommerce_fashion"
        trends = [
            "Seasonal capsule wardrobe styling reels & lookbooks",
            "User-generated customer outfit spotlights & fit reviews",
            "Fabric quality transparency & sustainable sourcing stories",
            "Limited-time flash drops, bundle offers, and styling checklists",
        ]
        pain_points = [
            "Uncertainty around sizing, fit, and fabric comfort when shopping online",
            "Desire for versatile outfits that transition from work to weekend",
            "Finding trustworthy style inspiration without high luxury markups",
        ]
        pillars = ["Seasonal Style Guides", "Product Spotlights & Craft", "Promotional Drops", "Customer Community"]
    elif any(k in combined for k in ["skillinf", "education", "edtech", "internship", "learning", "course"]):
        domain_key = "edtech"
        trends = [
            "Project-based learning roadmaps & real-world portfolio walkthroughs",
            "AI & multi-agent career skill breakdowns for students and grads",
            "Quick-win coding tutorials, cheat sheets, and mentor Q&As",
            "Student transformation stories and internship completion showcases",
        ]
        pain_points = [
            "Bridging the gap between academic theory and industry-ready portfolios",
            "Knowing which AI and software engineering skills employers value most",
            "Staying motivated through structured weekly learning milestones",
        ]
        pillars = ["Practical Tutorials", "Career & Internship Insights", "Student Spotlights", "Tech Trend Breakdowns"]
    elif any(k in combined for k in ["software", "ai", "web development", "saas", "engineering", "cloud", "tech"]):
        domain_key = "tech_software"
        trends = [
            "Agentic AI automation architectures and real ROI case studies",
            "Web performance optimization, API security, and modern UI/UX patterns",
            "Behind-the-scenes engineering sprints and build-in-public teardowns",
            "Technical thought leadership on scalability, cloud cost, and DevOps",
        ]
        pain_points = [
            "Slow legacy workflows and manual operational bottlenecks",
            "Choosing reliable, scalable software partners without hidden tech debt",
            "Demonstrating measurable ROI from AI and web modernization initiatives",
        ]
        pillars = ["AI & Engineering Deep Dives", "Client Solution Case Studies", "Product Innovation", "Leadership Insights"]
    else:
        domain_key = "general_business"
        trends = [
            "Value-first educational explainers addressing core customer questions",
            "Behind-the-brand storytelling and team culture highlights",
            "Data-backed industry insights and actionable how-to checklists",
            "Promotional spotlights paired with verified customer testimonials",
        ]
        pain_points = [
            "Evaluating trustworthy solutions in a crowded marketplace",
            "Understanding practical benefits and time-to-value",
        ]
        pillars = ["Educational Value", "Brand Storytelling", "Product & Service Highlights", "Community Engagement"]

    return {
        "brand_name": name,
        "industry": industry,
        "domain_key": domain_key,
        "target_audience": audience,
        "objectives": objectives,
        "platforms": platforms,
        "value_pillars": pillars,
        "audience_pain_points": pain_points,
        "industry_trends": trends,
        "summary": (
            f"Research completed for {name} ({industry}). Identified {len(pillars)} core content pillars, "
            f"{len(trends)} active industry trends tailored to {audience}, across {', '.join(platforms)}."
        ),
    }
