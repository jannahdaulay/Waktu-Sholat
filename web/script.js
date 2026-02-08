// web/script.js
// Frontend JS: berkomunikasi dengan Python melalui eel

// daftar item checklist default
const defaultChecklist = [
  "Sholat Subuh",
  "Sholat Dzuhur",
  "Sholat Ashar",
  "Sholat Maghrib",
  "Sholat Isya",
  "Tilawah Quran",
  "Dzikir Pagi/Petang"
];

const cityInput = document.getElementById("cityInput");
const btnFetch = document.getElementById("btnFetch");
const jadwalText = document.getElementById("jadwalText");
const checklistItems = document.getElementById("checklistItems");
const btnSaveChecklist = document.getElementById("btnSaveChecklist");
const adzanAudio = document.getElementById("adzanAudio");

// tampilkan checklist (load dari python)
function renderChecklist(saved = {}) {
  checklistItems.innerHTML = "";
  defaultChecklist.forEach(item => {
    const checked = saved[item] === 1;
    const id = item.replace(/\s+/g, "_");

    const wrapper = document.createElement("label");
    wrapper.innerHTML = `
      <input type="checkbox" id="${id}" ${checked ? "checked": ""}/>
      <span>${item}</span>
    `;

    // UPDATE: setiap checkbox langsung tersimpan ke history + checklist.json
    const checkbox = wrapper.querySelector("input");
    checkbox.addEventListener("change", e => {
      const status = e.target.checked ? 1 : 0;
      eel.update_checklist(item, status)();
    });

    checklistItems.appendChild(wrapper);
  });
}



// ambil checklist yang tersimpan (panggil Python)
eel.load_checklist()( (data) => {
  renderChecklist(data || {});
});

// klik tombol ambil jadwal
btnFetch.addEventListener("click", async () => {
  const kota = cityInput.value.trim() || "Medan";
  jadwalText.textContent = "Mengambil jadwal...";
  try {
    const jadwal = await eel.get_jadwal(kota)(); // panggil Python
    if (!jadwal) {
      jadwalText.textContent = "Kota tidak ditemukan atau error API.";
      return;
    }
    // tampilkan jadwal
    let text = `Kota: ${kota}\nTanggal: ${jadwal.tanggal}\n\n`;
    // tampilkan susunan jam sholat
    ["subuh","dzuhur","ashar","maghrib","isya"].forEach(k=>{
      if (jadwal[k]) text += `${k.charAt(0).toUpperCase()+k.slice(1)} : ${jadwal[k]}\n`;
    });
    jadwalText.textContent = text;

    // inform python untuk setup reminder
    eel.setup_reminder(jadwal)();

  } catch (err) {
    jadwalText.textContent = "Terjadi error: " + err;
  }
});

// simpan checklist: ambil nilai dari checkbox dan kirim ke python
btnSaveChecklist.addEventListener("click", () => {
  defaultChecklist.forEach(item => {
    const id = item.replace(/\s+/g, "_");
    const el = document.getElementById(id);
    const status = el && el.checked ? 1 : 0;

    eel.update_checklist(item, status); 
  });

  alert("Checklist berhasil diperbarui!");
});


function simpanChecklist() {
    const checkboxes = document.querySelectorAll('input[name="ibadah"]:checked');
    const data = [];
    checkboxes.forEach(cb => data.push(cb.value));

    eel.save_checklist(data)(function(response) {
        alert("Checklist berhasil disimpan!");
    });
}


// Fungsi yang dipanggil Python saat waktu sholat tiba
// harus diexpose ke eel: eel.expose(notifySholat) di js
async function notifySholat(sholatName) {
  // browser notification
  if (Notification.permission === "granted") {
    new Notification("Waktu Sholat", { body: `Sudah masuk waktu ${sholatName}. Ayo sholat!` });
  } else {
    try { await Notification.requestPermission(); } catch(e){}
  }
  // tampil popup sederhana
  alert(`Waktu ${sholatName}! Jangan lupa sholat 😊`);
  // mainkan adzan (jika ada)
  try { adzanAudio.play(); } catch(e){ console.log("Audio play error", e); }
}
eel.expose(notifySholat);
