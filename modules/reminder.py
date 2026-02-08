# modules/reminder.py
import schedule
import time
import threading
import eel

def _notify_js(sholat_name):
    """
    Panggil fungsi JS yang diexpose oleh frontend untuk menampilkan notifikasi & suara.
    Pastikan eel sudah berjalan.
    """
    try:
        # panggil fungsi JS: notifySholat(sholat_name)
        eel.notifySholat(sholat_name)()  # note: () to actually call
    except Exception as e:
        print("Gagal memanggil JS notify:", e)

def setup_reminders(jadwal):
    """
    Jadwalkan reminder untuk Subuh, Dzuhur, Ashar, Maghrib, Isya.
    jadwal = dict returned from API (keys lowercase)
    """
    # hapus schedule sebelumnya (jika ada)
    schedule.clear()

    for nama in ["subuh", "dzuhur", "ashar", "maghrib", "isya"]:
        waktu = jadwal.get(nama)
        if not waktu:
            continue
        # waktu format "HH:MM"
        def make_job(nama_display):
            return lambda: _notify_js(nama_display)

        job = make_job(nama.capitalize())
        schedule.every().day.at(waktu).do(job)

    # jalankan scheduler di thread
    def run():
        while True:
            schedule.run_pending()
            time.sleep(20)

    t = threading.Thread(target=run, daemon=True)
    t.start()
