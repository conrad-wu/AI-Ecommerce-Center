import os
import sys
from pathlib import Path


APP_NAME = 'AI Ecommerce Center'
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def is_frozen() -> bool:
    """Return True when running from a PyInstaller-style bundle."""
    return bool(getattr(sys, 'frozen', False))


def resource_path(*parts: str) -> Path:
    """Return a read-only bundled resource path.

    In development this is relative to the project root. In a PyInstaller
    bundle it is relative to the temporary extraction directory, where
    ``--add-data`` files are placed.
    """
    base = Path(getattr(sys, '_MEIPASS', PROJECT_ROOT))
    return base.joinpath(*parts)


def user_data_dir() -> Path:
    """Return a persistent per-user directory for writable application data."""
    override = os.getenv('AI_ECOMMERCE_CENTER_DATA_DIR')
    if override:
        return Path(override).expanduser()

    if sys.platform.startswith('win'):
        base = Path(os.getenv('APPDATA') or Path.home() / 'AppData' / 'Roaming')
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library' / 'Application Support'
    else:
        base = Path(os.getenv('XDG_DATA_HOME') or Path.home() / '.local' / 'share')

    return base / APP_NAME


def database_path() -> Path:
    """Return the SQLite path, keeping the legacy development location.

    Packaged builds must not write beside ``__file__``: PyInstaller one-file
    builds extract to a temporary directory that disappears after exit.
    """
    if is_frozen():
        return user_data_dir() / 'products.db'
    return PROJECT_ROOT / 'data' / 'products.db'
