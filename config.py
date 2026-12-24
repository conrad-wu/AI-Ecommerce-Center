import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from modules.app_paths import PROJECT_ROOT, is_frozen


def _env_candidates():
    """Yield possible .env locations in priority order, without duplicates.

    Packaged builds are often launched from a shortcut with an unrelated
    working directory, so the executable directory is checked first. In
    development the current working directory and project root are the
    useful locations.
    """
    candidates = []
    if is_frozen():
        candidates.append(Path(sys.executable).resolve().parent / '.env')
    candidates.append(Path.cwd() / '.env')
    candidates.append(PROJECT_ROOT / '.env')

    seen = set()
    for candidate in candidates:
        key = str(candidate)
        if key not in seen:
            seen.add(key)
            yield candidate


for _env_path in _env_candidates():
    if _env_path.is_file():
        # Existing process environment variables always take precedence.
        load_dotenv(dotenv_path=_env_path, override=False)

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4.1-mini')
