import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv(*_args, **_kwargs):
        return False

WEEK4_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = WEEK4_DIR.parent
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

os.environ["CREWAI_TELEMETRY_OPT_OUT"] = "true"
os.environ["OTEL_SDK_DISABLED"] = "true"

load_dotenv(ROOT_DIR / ".env")
load_dotenv(WEEK4_DIR / ".env")


def get_api_key_status() -> dict:
    """Return boolean availability of supported cloud LLM and travel API keys."""
    return {
        "OPENAI_API_KEY": bool(os.getenv("OPENAI_API_KEY")),
        "GEMINI_API_KEY": bool(os.getenv("GEMINI_API_KEY")),
        "GROQ_API_KEY": bool(os.getenv("GROQ_API_KEY")),
        "ANTHROPIC_API_KEY": bool(os.getenv("ANTHROPIC_API_KEY")),
        "OPENWEATHER_API_KEY": bool(os.getenv("OPENWEATHER_API_KEY")),
        "GOOGLE_MAPS_API_KEY": bool(os.getenv("GOOGLE_MAPS_API_KEY")),
    }


def has_active_llm_key() -> bool:
    """Return True if at least one LLM provider API key is configured."""
    status = get_api_key_status()
    return any(
        status[k]
        for k in ("OPENAI_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY", "ANTHROPIC_API_KEY")
    )


def is_crewai_available() -> bool:
    """Check whether CrewAI is importable in the active Python environment."""
    try:
        import crewai  # noqa: F401
        return True
    except ImportError:
        return False


def get_configured_llm(temperature: float = 0.5):
    """Instantiate a CrewAI LLM instance when keys and CrewAI are available."""
    if not has_active_llm_key() or not is_crewai_available():
        return None

    try:
        from crewai import LLM

        if os.getenv("OPENAI_API_KEY"):
            return LLM(model=os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini"), temperature=temperature)
        if os.getenv("GEMINI_API_KEY"):
            return LLM(
                model=os.getenv("MODEL", "gemini/gemini-1.5-flash"),
                temperature=temperature,
                api_key=os.getenv("GEMINI_API_KEY"),
            )
        if os.getenv("GROQ_API_KEY"):
            return LLM(
                model=os.getenv("MODEL", "groq/llama-3.1-70b-versatile"),
                temperature=temperature,
                api_key=os.getenv("GROQ_API_KEY"),
            )
        if os.getenv("ANTHROPIC_API_KEY"):
            return LLM(
                model=os.getenv("MODEL", "anthropic/claude-3-5-sonnet-20241022"),
                temperature=temperature,
                api_key=os.getenv("ANTHROPIC_API_KEY"),
            )
    except Exception as exc:
        print(f"[LLM Handler Warning] Remote LLM unavailable ({exc}). Using local multi-agent engine.")
    return None
