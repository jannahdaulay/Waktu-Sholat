import json
import os

def load_quran():
    file_path = os.path.join("web", "alquran.json")
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data
