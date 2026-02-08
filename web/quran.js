// Load semua surah
fetch("https://equran.id/api/surat")
    .then(res => res.json())
    .then(data => tampilkanDaftarSurah(data));

function tampilkanDaftarSurah(surahList) {
    let container = document.getElementById("surah-list");
    container.innerHTML = "";

    surahList.forEach(surah => {
        let div = document.createElement("div");
        div.className = "surah-item";
        div.innerHTML = `
            <div style="font-size:18px; font-weight:600;">${surah.nama_latin}</div>
            <div style="font-size:14px; color:#64748b;">(${surah.nama})</div>
        `;
        div.onclick = () => bukaSurah(surah.nomor);
        container.appendChild(div);
    });
}

// Buka 1 surah
function bukaSurah(no) {
    fetch(`https://equran.id/api/surat/${no}`)
        .then(res => res.json())
        .then(data => tampilkanAyat(data));
}

function tampilkanAyat(data) {
    document.getElementById("surah-list").style.display = "none";
    document.getElementById("ayat-view").style.display = "block";

    document.getElementById("surah-title").innerText =
        `${data.nama_latin} (${data.nama})`;

    let ayatContainer = document.getElementById("ayat-container");
    ayatContainer.innerHTML = "";

    data.ayat.forEach(a => {
        let div = document.createElement("div");
        div.className = "ayat-item";
        div.innerHTML = `
            <p class="arabic">${a.ar}</p>
            <p class="latin">${a.tr}</p>
            <p class="translation">${a.idn}</p>
        `;
        ayatContainer.appendChild(div);
    });
}

function backToList() {
    document.getElementById("ayat-view").style.display = "none";
    document.getElementById("surah-list").style.display = "grid";
}
