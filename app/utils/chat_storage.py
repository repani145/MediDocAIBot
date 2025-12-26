# utils/chat_storage.py
import os
import json

CHAT_DIR = "media/chats"
os.makedirs(CHAT_DIR, exist_ok=True)


def _chat_file_path(collection_name):
    safe_name = collection_name.replace("/", "_")
    return os.path.join(CHAT_DIR, f"{safe_name}.json")


def load_chat(collection_name):
    path = _chat_file_path(collection_name)
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_chat(collection_name, chat_history):
    path = _chat_file_path(collection_name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(chat_history, f, indent=2)
