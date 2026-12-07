import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETTINGS_FILE = ROOT / "settings.json"
LEADERBOARD_FILE = ROOT / "leaderboard.json"

DEFAULT_SETTINGS = {"sound": True, "car_color": "Blue", "difficulty": "Normal"}

def _read_json(path, default):
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return data
    except (OSError, json.JSONDecodeError):
        return default.copy() if isinstance(default, dict) else list(default)

def load_settings():
    settings = _read_json(SETTINGS_FILE, DEFAULT_SETTINGS)
    if not isinstance(settings, dict):
        settings = DEFAULT_SETTINGS.copy()
    for key, value in DEFAULT_SETTINGS.items():
        settings.setdefault(key, value)
    if settings["car_color"] not in ("Blue", "Red", "Green", "Yellow"):
        settings["car_color"] = "Blue"
    if settings["difficulty"] not in ("Easy", "Normal", "Hard"):
        settings["difficulty"] = "Normal"
    settings["sound"] = bool(settings["sound"])
    return settings

def save_settings(settings):
    with SETTINGS_FILE.open("w", encoding="utf-8") as file:
        json.dump(settings, file, ensure_ascii=False, indent=2)

def load_leaderboard():
    data = _read_json(LEADERBOARD_FILE, [])
    return data if isinstance(data, list) else []

def add_score(record):
    scores = load_leaderboard()
    scores.append(record)
    scores.sort(key=lambda item: (int(item.get("score", 0)), float(item.get("distance", 0))), reverse=True)
    scores = scores[:10]
    with LEADERBOARD_FILE.open("w", encoding="utf-8") as file:
        json.dump(scores, file, ensure_ascii=False, indent=2)
    return scores
