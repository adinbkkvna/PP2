import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULTS = {
    "sound": True,
    "color": "Mint",
    "difficulty": "Normal"
}
CHOICES = {
    "sound": [True, False],
    "color": ["Mint", "Gold", "Blue", "Coral"],
    "difficulty": ["Easy", "Normal", "Hard"]
}
def read(name, default):
    try:
        text = (ROOT / name).read_text(encoding="utf-8")
        return json.loads(text)
    except (OSError, ValueError):
        return default

def write(name, data):
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=ROOT,
        delete=False
    ) as file:
        temp = Path(file.name)
        try:
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.flush()
            file.close()
            os.replace(temp, ROOT / name)
        finally:
            temp.unlink(missing_ok=True)

def load_settings():
    saved = read("settings.json", {})
    settings = DEFAULTS.copy()
    if isinstance(saved, dict):
        for key, choices in CHOICES.items():
            value = saved.get(key)

            if type(value) is type(choices[0]) and value in choices:
                settings[key] = value
    return settings

def leaderboard():
    rows = read("leaderboard.json", [])
    if not isinstance(rows, list):
        return []
    valid = []
    for row in rows:
        if (
            isinstance(row, dict)
            and isinstance(row.get("name"), str)
            and type(row.get("score")) is int
            and type(row.get("distance")) is int
        ):
            valid.append(row)

    valid.sort(
        key=lambda row: (row["score"], row["distance"]),
        reverse=True
    )
    return valid[:10]

def save_run(name, score, distance):
    rows = leaderboard()
    rows.append({
        "name": name,
        "score": score,
        "distance": distance
    })
    rows.sort(
        key=lambda row: (row["score"], row["distance"]),
        reverse=True
    )
    write("leaderboard.json", rows[:10])