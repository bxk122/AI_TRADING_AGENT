from functools import lru_cache
from pathlib import Path

TEMPLATES_DIR = Path(__file__).resolve().parent


def load_prompt(name: str) -> str:
    prompt_path = TEMPLATES_DIR / f"{name}.md"
    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt template not found: {prompt_path}")
    return prompt_path.read_text(encoding="utf-8").strip()


@lru_cache
def get_prompt(name: str) -> str:
    return load_prompt(name)


def render_prompt(name: str, **kwargs: str) -> str:
    template = get_prompt(name)
    return template.format(**kwargs)
