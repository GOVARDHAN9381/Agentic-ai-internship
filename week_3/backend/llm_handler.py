import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Ensure cache directory exists for CrewAI credentials on Windows
WEEK3_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = WEEK3_DIR.parent
CACHE_DIR = ROOT_DIR / ".cache" / "localappdata"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

if sys.platform == "win32":
    current_localappdata = os.environ.get("LOCALAPPDATA", "")
    if not current_localappdata or "AppData\\Local" in current_localappdata:
        try:
            test_dir = Path(current_localappdata) / "test_write_check"
            test_dir.mkdir(parents=True, exist_ok=True)
            test_dir.rmdir()
        except (PermissionError, OSError):
            os.environ["LOCALAPPDATA"] = str(CACHE_DIR)

# Disable CrewAI telemetry and OpenTelemetry tracing prompts
os.environ["CREWAI_TELEMETRY_OPT_OUT"] = "true"
os.environ["OTEL_SDK_DISABLED"] = "true"

# Load environment variables from root or week_3 .env
load_dotenv(ROOT_DIR / ".env")
load_dotenv(WEEK3_DIR / ".env")


def get_api_key_status() -> dict:
    """Return boolean availability of supported cloud LLM API keys."""
    return {
        "OPENAI_API_KEY": bool(os.getenv("OPENAI_API_KEY")),
        "GEMINI_API_KEY": bool(os.getenv("GEMINI_API_KEY")),
        "GROQ_API_KEY": bool(os.getenv("GROQ_API_KEY")),
        "ANTHROPIC_API_KEY": bool(os.getenv("ANTHROPIC_API_KEY")),
    }


def has_active_llm_key() -> bool:
    """Return True if at least one LLM provider API key is configured."""
    return any(get_api_key_status().values())


def get_configured_llm(temperature: float = 0.6):
    """
    Instantiate and return a CrewAI LLM object based on configured environment keys.
    Returns None when running in offline/demo mode.
    """
    if not has_active_llm_key():
        return None

    try:
        from crewai import LLM

        if os.getenv("OPENAI_API_KEY"):
            model_name = os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini")
            return LLM(model=model_name, temperature=temperature)
        if os.getenv("GEMINI_API_KEY"):
            model_name = os.getenv("MODEL", "gemini/gemini-1.5-flash")
            return LLM(model=model_name, temperature=temperature, api_key=os.getenv("GEMINI_API_KEY"))
        if os.getenv("GROQ_API_KEY"):
            model_name = os.getenv("MODEL", "groq/llama-3.1-70b-versatile")
            return LLM(model=model_name, temperature=temperature, api_key=os.getenv("GROQ_API_KEY"))
        if os.getenv("ANTHROPIC_API_KEY"):
            model_name = os.getenv("MODEL", "anthropic/claude-3-5-sonnet-20241022")
            return LLM(model=model_name, temperature=temperature, api_key=os.getenv("ANTHROPIC_API_KEY"))
    except Exception as exc:
        print(f"[LLM Handler Warning] Unable to initialize remote LLM ({exc}). Using local simulation mode.")
    return None
