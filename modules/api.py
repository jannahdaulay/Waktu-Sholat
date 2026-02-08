# modules/api.py
import requests
from datetime import datetime

def get_jadwal_sholat(kota_name="Medan"):
    """
    Cari kota dan ambil jadwal sholat hari ini dari MyQuran API.
    Kembalikan dict jadwal (atau None jika gagal).
    """
    try:
        # 1) cari ID kota
        url_search = f"https://api.myquran.com/v2/sholat/kota/cari/{kota_name}"
        res = requests.get(url_search, timeout=10).json()
        if not res.get("data"):
            return None

        kota_id = res["data"][0]["id"]

        # 2) ambil jadwal hari ini
        today = datetime.now().strftime("%Y/%m/%d")
        url_jadwal = f"https://api.myquran.com/v2/sholat/jadwal/{kota_id}/{today}"
        res2 = requests.get(url_jadwal, timeout=10).json()
        if not res2.get("data"):
            return None

        return res2["data"]["jadwal"]
    except Exception as e:
        print("Error get_jadwal_sholat:", e)
        return None
