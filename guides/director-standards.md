# Director Standards — Standar Kreatif & Visual Channel

Dokumen ini berisi standar produksi yang sudah di-ACC langsung oleh Creative Director (user). Setiap poin di sini wajib diikuti di semua episode dan akan terus diperbarui setiap kali ada peningkatan baru yang di-ACC.

---

## 1. Penggunaan Aset & Pose Karakter (Cerdas, Tidak Memaksa)
- **Boleh reuse aset lama** jika memang benar-benar cocok dengan konteks adegan.
- **Dilarang mengulang aset terlalu sering** dalam satu video hingga terasa monoton (contoh: memakai pose yang sama 3 kali dalam 1 video pendek).
- **Dilarang memaksakan aset yang tidak cocok** ke dalam visual (contoh: menempel sprite karakter yang sudah membawa gambar kasur 2D di atas kasur 3D, atau memakai pose berdiri kaku untuk adegan aksi).
- Jika stok aset belum ada yang pas untuk beat tertentu, **wajib buat/generate aset atau pose baru** yang konsisten dengan karakter utama (`turnaround-model-sheet.png` & `facial-expression -matrix.png`).

## 2. BGM Harus Kontekstual Sesuai Mood Episode
- **Dilarang memakai 1 file BGM yang sama terus-menerus** di semua episode (misalnya terus-menerus memakai *Scheming Weasel* padahal tidak cocok dengan suasana cerita).
- Pilih atau siapkan BGM yang sesuai dengan nuansa topik dan emosi naskah (misal: nuansa malam/tenang/lo-fi lembut untuk cerita tidur & relaksasi, nuansa misteri/eksplorasi ringan untuk sains/luar angkasa, dll.).

## 3. Environment & Background Variatif, Kreatif, dan Sesuai Konteks
- **Background harus variatif, kreatif, dan kontekstual** mengikuti isi pembahasan di setiap beat—hindari latar hitam kosong atau terus-menerus memakai 1 ruangan yang sama.
- Jika naskah membahas tempat atau konsep tertentu, **bangun set dunianya secara nyata** (contoh: bahas tidur di Mars → set bernuansa permukaan/kubah Mars; bahas riset lab → set laboratorium sungguhan; bahas panas di bantal → set visual thermal / cutaway serat bantal).

## 4. Karakter Harus Ekspresif & Tidak Monoton
- Hindari karakter yang hanya diam, kaku, atau cuma melayang naik-turun sehingga terasa membosankan (*boring*).
- Hidupkan karakter lewat **perubahan ekspresi wajah yang jelas** mengikuti intonasi VO, gerak tubuh/reaksi yang terasa bernyawa (squash-stretch, geleng/angguk, kaget, lega), dan interaksi langsung dengan prop di sekitarnya.

## 5. Gerbang "Asset & Look-Dev Approval" Sebelum Coding Full
Sebelum masuk ke coding animasi penuh untuk sebuah episode, wajib setor terlebih dahulu ke Creative Director untuk di-ACC:
1. **Paket Aset Baru Episode** (pose karakter custom yang dibutuhkan, prop/environment baru sesuai konteks beat).
2. **Pilihan Mood BGM** yang cocok dengan episode (bisa pakai generator `scripts/bgm_synth.py` + campuran SFX lokal & `scripts/sfx_synth.py`).
3. **1–2 Hero Frame Uji** untuk mengecek komposisi, ekspresi karakter, dan kecocokan visual keseluruhan.

Baru lanjut produksi animasi lengkap & render penuh setelah Creative Director memberikan ACC.

## 6. Pustaka Aset Bertumbuh & Iterasi Panel per Konten
- **Standar Look-Dev Terkunci:** Gaya visual komposit 2.5D bold-ink cel-shaded + sprite pose custom cutout bersih (seperti yang di-ACC pada Look-Dev Episode 4) menjadi benchmark kualitas.
- **Iterasi Berkelanjutan:** Visual tiap script/konten baru harus terus berkembang dan berubah. Boleh memanfaatkan kembali panel/aset yang sudah pernah dibuat di pustaka untuk suasana yang memang cocok, **namun wajib selalu membuat panel/aset baru untuk setiap suasana atau konteks baru** yang belum ada di pustaka.

## 7. Konsistensi Desain Karakter Ketat (Zero Off-Model)
- Setiap pose karakter custom hasil generate wajib **100% on-model** terhadap `turnaround-model-sheet.png` dan `facial-expression -matrix.png` (badan marshmallow/telur satu-kesatuan tanpa leher terpisah, mata minimalis hitam polos/kurva sederhana tanpa sclera anime, topi tidur biru + pom-pom, piyama biru **2 kancing**, garis tinta hitam tegas).
- Jika hasil generate melenceng dari model asli, **wajib ditolak/dihapus dan direvisi** — jangan pernah dipaksakan masuk ke video.

## 8. Alur Generate Aset Mode Gratis (Hemat Kuota + Prompt Siap-Pakai)
- Selalu pakai **`image-generator` bawaan Antigravity** (gratis) terlebih dahulu untuk 2–3 aset baru yang paling krusial per episode.
- Jika masih butuh aset tambahan atau kuota bawaan sedang cooldown, **langsung setor prompt siap-pakai (style-locked + file referensi yang wajib dilampirkan)** agar Creative Director bisa generate dan kirim langsung di chat untuk di-cutout & dipasang otomatis.

---

## Log Pembaruan Standar
- **v1.3 (2026-11-27):** Tambah Aturan 8 (Alur Generate Aset Mode Gratis: utamakan bawaan Antigravity + langsung drop prompt siap-pakai jika butuh tambahan/cooldown).
- **v1.2 (2026-11-27):** Tambah Aturan 7 (Zero Off-Model Character Consistency — wajib tolak/revisi pose generate yang melenceng dari model sheet asli).
- **v1.1 (2026-11-27):** Tambah Aturan 6 (pustaka aset bertumbuh + iterasi panel baru per suasana baru) & mengunci ACC Look-Dev 2.5D bold-ink serta BGM synth (`bgm_synth.py`) + SFX campuran lokal/synth.
- **v1.0 (2026-11-27):** Standar awal dikunci berdasarkan review Episode 4 (Aturan 1–5: pemakaian aset tidak memaksa, variasi BGM kontekstual, environment kreatif sesuai topik, karakter ekspresif, dan gerbang Asset & Look-Dev Approval).
