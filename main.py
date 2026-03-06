import eel
import json
import os
import requests
import datetime
from modules.quran import load_quran
from modules.reminder import setup_reminders

BASE_URL = "https://api.myquran.id/v2/sholat/jadwal/{id_kota}/{tahun}/{bulan}/{tanggal}"
CHECKLIST_FILE = "checklist.json"
HISTORY_FILE = "history.json"
DZIKIR_FILE = "dzikir.json"

DEFAULT_CHECKLIST = [
    "Sholat Subuh",
    "Sholat Dzuhur",
    "Sholat Ashar",
    "Sholat Maghrib",
    "Sholat Isya",
    "Tilawah Quran",
    "Dzikir Pagi/Petang"
]

# ====== REMINDER ======
@eel.expose
def setup_reminder(jadwal):
    try:
        print("DEBUG setup_reminder dipanggil dengan:", jadwal)
        # Setup reminder untuk setiap waktu sholat
        setup_reminders(jadwal)
        return {"status": True, "msg": "Reminder berhasil diset"}
    except Exception as e:
        print("Error setup_reminder:", e)
        return {"status": False, "msg": str(e)}

# ====== CHECKLIST ======
def save_checklist_func(data):
    with open(CHECKLIST_FILE, "w") as f:
        json.dump(data, f, indent=2)
    return True

def load_checklist_func():
    if not os.path.exists(CHECKLIST_FILE):
        return {}
    with open(CHECKLIST_FILE, "r") as f:
        return json.load(f)

@eel.expose
def load_checklist():
    if not os.path.exists(CHECKLIST_FILE):
        return {}
    with open(CHECKLIST_FILE, "r") as f:
        return json.load(f)

@eel.expose
def save_checklist(data):
    with open(CHECKLIST_FILE, "w") as f:
        json.dump(data, f, indent=4)
    # Save to history for each checked item
    return True

@eel.expose
def update_checklist(item_name, status):
    data = load_checklist()
    data[item_name] = status
    save_checklist_func(data)

    # hanya simpan history untuk item yang berubah
    save_history(item_name, status)
    return True



def load_history_list():
    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r") as f:
            data = json.load(f)

        # jika history.json bukan list, reset
        if not isinstance(data, list):
            return []
        return data

    except:
        return []


def save_history(item, status):
    history = load_history_list()

    history.append({
        "item": item,
        "status": 1 if status else 0,
        "waktu": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    })

    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

@eel.expose
def load_history():
    history_list = load_history_list()
    checklist = load_checklist()
    ibadah_keys = list(checklist.keys()) if checklist else DEFAULT_CHECKLIST
    grouped = {}
    for entry in history_list:
        date = entry["waktu"].split(" ")[0]
        item = entry["item"]
        status = entry["status"]
        if date not in grouped:
            grouped[date] = {k: 0 for k in ibadah_keys}
        if item in grouped[date]:
            grouped[date][item] = status
    # Convert to {date: [merged]}
    result = {}
    for date, merged in grouped.items():
        result[date] = [merged]
    return result



# ====== DZIKIR ======
def init_dzikir():
    """Jika belum ada file dzikir.json, buat default"""
    if not os.path.exists(DZIKIR_FILE):
        dzikir_data = {
            "pagi": [
                "Membaca Ayat Kursi",
                "Membaca 3 Qul (Al-Ikhlas, Al-Falaq, An-Nas)",
                "Dzikir: Subhanallah, Alhamdulillah, Allahu Akbar"
            ],
            "petang": [
                "Membaca Ayat Kursi",
                "Membaca 3 Qul (Al-Ikhlas, Al-Falaq, An-Nas)",
                "Dzikir: Astaghfirullah wa atubu ilaih"
            ]
        }
        with open(DZIKIR_FILE, "w") as f:
            json.dump(dzikir_data, f, indent=2)

@eel.expose
def load_dzikir():
    init_dzikir()
    with open(DZIKIR_FILE, "r") as f:
        return json.load(f)

# ====== JADWAL SHOLAT ======
def get_city_id(city_name):
    try:
        city_name = city_name.lower().strip()
        r = requests.get(f"https://api.myquran.com/v2/sholat/kota/cari/{city_name}")
        data = r.json()
        print("DEBUG get_city_id:", data)
        if data and data.get("status") and data.get("data"):
            return data["data"][0]["id"]
        return None
    except Exception as e:
        print("Error get_city_id:", e)
        return None

@eel.expose
def get_jadwal(city_name):
    try:
        city_id = get_city_id(city_name)
        if not city_id:
            print("Kota tidak ditemukan:", city_name)
            return None

        today = datetime.date.today()
        url = f"https://api.myquran.com/v2/sholat/jadwal/{city_id}/{today.year}/{today.month}/{today.day}"
        print("DEBUG URL:", url)

        r = requests.get(url)
        print("DEBUG raw text:", r.text[:200])

        data = r.json()
        print("DEBUG get_jadwal:", data)

        if data and data.get("status"):
            jadwal = data["data"]["jadwal"]
            return {
                "tanggal": jadwal["tanggal"],
                "subuh": jadwal["subuh"],
                "dzuhur": jadwal["dzuhur"],
                "ashar": jadwal["ashar"],
                "maghrib": jadwal["maghrib"],
                "isya": jadwal["isya"]
            }
        return None
    except Exception as e:
        print("Error get_jadwal:", e)
        return None

@eel.expose
def get_quran():
    return load_quran()

# ====== EEL START ======
eel.init("web")
eel.start("index.html", size=(800,600))
