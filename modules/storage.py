
import json
from pathlib import Path
from datetime import datetime
import uuid


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

NOTES_FILE = DATA_DIR / "notes.json"
CHAT_FILE = DATA_DIR / "chat_history.json"


def ensure_data_folder():
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_json(file_path, default):
    ensure_data_folder()

    if not file_path.exists():
        return default

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return default


def save_json(file_path, data):
    ensure_data_folder()

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


# -----------------------------
# NOTES
# -----------------------------

def get_notes():
    return load_json(NOTES_FILE, [])


def add_note(title, content):
    notes = get_notes()

    note = {
        "id": str(uuid.uuid4()),
        "title": title,
        "content": content,
        "created_at": datetime.now().strftime(
            "%Y-%m-%d %H:%M"
        )
    }

    notes.append(note)
    save_json(NOTES_FILE, notes)

    return note


def delete_note(note_id):
    notes = get_notes()

    notes = [
        note for note in notes
        if note["id"] != note_id
    ]

    save_json(NOTES_FILE, notes)


# -----------------------------
# CHAT HISTORY
# -----------------------------

def get_chat_history():
    return load_json(CHAT_FILE, [])


def save_chat_history(messages):
    save_json(CHAT_FILE, messages)


def clear_chat_history():
    save_chat_history([])
