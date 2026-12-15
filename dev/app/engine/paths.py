from pathlib import Path
import os
import shutil


ENGINE_DIR = Path(__file__).resolve().parent
DATA_DIR = ENGINE_DIR / "data"

PROFILES_FILE = DATA_DIR / "profiles.json"
SAVED_GAMES_FILE = DATA_DIR / "saved_games.json"
DEFAULT_SETTINGS_FILE = DATA_DIR / "game_settings.default.ini"


def _user_data_dir() -> Path:
    appdata = os.environ.get("APPDATA")  # Windows
    if appdata:
        return Path(appdata) / "LeCoupParfait"
    return Path.home() / ".lecoupparfait"  # macOS / Linux


USER_DATA_DIR = _user_data_dir()
USER_DATA_DIR.mkdir(parents=True, exist_ok=True)

SETTINGS_FILE = USER_DATA_DIR / "game_settings.ini"
if not SETTINGS_FILE.exists():
    shutil.copy(DEFAULT_SETTINGS_FILE, SETTINGS_FILE)