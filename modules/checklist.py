import eel
import json
import os

CHECKLIST_FILE = "checklist.json"

# Fungsi asli (logic simpan dan load)
def save_checklist_func(data):
    with open(CHECKLIST_FILE, "w") as f:
        json.dump(data, f, indent=2)
    return True

def load_checklist_func():
    if not os.path.exists(CHECKLIST_FILE):
        return {}
    with open(CHECKLIST_FILE, "r") as f:
        return json.load(f)

# Fungsi yang diexpose ke JS
@eel.expose
def save_checklist(data):
    return save_checklist_func(data)

@eel.expose
def load_checklist():
    return load_checklist_func()
