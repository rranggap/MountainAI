import logging
from pathlib import Path

from backend.services.ollama import generate_with_ollama as ask_ai
from backend.services.memory_service import get_style_context, update_memory

logger = logging.getLogger(__name__)

_PROMPTS_DIR: Path = Path(__file__).resolve().parent.parent / "prompts"


def _load_prompt(name: str) -> str:
    """Load a prompt template file by name."""
    prompt_file = _PROMPTS_DIR / name
    if not prompt_file.is_file():
        raise FileNotFoundError(f"Prompt file not found: {prompt_file}")
    return prompt_file.read_text(encoding="utf-8")


def generate_plan(data) -> str:
    base_prompt = _load_prompt("planner.txt")
    full_prompt = (
        f"{base_prompt}\n\n"
        f"Gunung: {data.gunung}\n"
        f"Fokus: {data.fokus}\n"
        f"Gaya: {data.gaya}\n"
        f"Platform: General\n\n"
        f"Buat konten lengkap."
    )
    return ask_ai(full_prompt)


def generate_caption_service(user_input: str) -> str:
    base_prompt = _load_prompt("caption.txt")
    style_context = get_style_context()
    full_prompt = base_prompt.format(style_context=style_context) + f"\n\nInput: {user_input}"

    result = ask_ai(full_prompt)
    update_memory(user_input)
    return result
