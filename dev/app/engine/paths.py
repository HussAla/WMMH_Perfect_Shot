from pathlib import Path


ENGINE_DIR = Path(__file__).resolve().parent
DATA_DIR = ENGINE_DIR / "data"

PROFILES_FILE = DATA_DIR / "profiles.json"
SAVED_GAMES_FILE = DATA_DIR / "saved_games.json"
SETTINGS_FILE = DATA_DIR / "game_settings.ini"
