# Panduan Instalasi & Workflow Produksi — Cartoon Explainer Engine (2.5D 9:16)

> **Untuk siapa panduan ini?**
> Panduan lengkap bahasa santai untuk kamu (manusia/kreator) yang ingin memasang dan menjalankan **Cartoon Explainer Engine** dari nol sampai menghasilkan video vertikal **9:16 (`1080×1920`, `30 fps`, `-14 LUFS`)** siap-upload ke YouTube Shorts, Instagram Reels, dan TikTok.
>
> *(Jika kamu ingin AI langsung mengerjakan semuanya otomatis, cukup copy-paste [`MASTER-PROMPT.md`](./MASTER-PROMPT.md) ke chat AI kamu!)*

---

## Gambaran Besar Alur Kerja (Dari Nol Sampai Siap Upload)

```text
[1. Pilih Ide] ──▶ [2. Naskah VO 60-70 dtk] ──▶ [3. Rekam VO + Alignment Kata]
                                                          │
[6. QC 10 Frame Zona Aman] ◀── [5. Coding Remotion] ◀── [4. Aset Gemini + BGM Synth]
            │
            ▼
[7. Full Render H.264] ──▶ [8. Mastering -14 LUFS] ──▶ [Folder siap-upload/ 4 File]
```

**Estimasi waktu per episode (setelah setup awal):** ±15–25 menit total dari ide sampai MP4 final!

---

## BAGIAN 1: INSTALASI AWAL (Cukup Dilakukan 1 Kali)

### 1.1 Pasang 4 Aplikasi Wajib (Semua Gratis)

| Aplikasi | Versi Minimal | Cara Install Cepat |
|---|---|---|
| **Git** | Terbaru | Windows: `winget install Git.Git` / macOS: `brew install git` |
| **Node.js** | `20.19+` atau `22 LTS` | Download di [nodejs.org](https://nodejs.org) atau `winget install OpenJS.NodeJS.LTS` |
| **Python** | `3.10+` | Download di [python.org](https://www.python.org) *(centang "Add Python to PATH" saat install!)* |
| **FFmpeg** | Terbaru | Windows: `winget install Gyan.FFmpeg` / macOS: `brew install ffmpeg` |

Setelah selesai install, **tutup lalu buka ulang terminal/PowerShell**, lalu cek semuanya terdeteksi:
```bash
git --version
node --version
python --version
ffmpeg -version
```

---

### 1.2 Pilih Cara Install Engine (Otomatis vs Manual)

#### Opsi A — Cara Paling Cepat (Otomatis Lewat AI Agent) ⭐ *Direkomendasikan*
1. Buka aplikasi AI coding kamu (**Antigravity, Claude Code, Cursor, Windsurf, atau OpenCode**).
2. Buat folder kosong di komputer, buka di aplikasi AI tersebut.
3. Upload atau copy-paste seluruh isi file **[`MASTER-PROMPT.md`](./MASTER-PROMPT.md)** ke chat.
4. AI akan otomatis meng-clone repo, menginstal dependensi Node.js + Python, membuat paket SFX gratis, mengecek `lint`, lalu langsung menyapa untuk mulai bikin video pertamamu!

#### Opsi B — Cara Manual Lewat Terminal

**Windows (PowerShell):**
```powershell
git clone https://github.com/mrizki158/cartoon-explainer-engine.git
cd cartoon-explainer-engine
npm.cmd install
python -m pip install -r requirements.txt
python scripts/sfx_synth.py --all
npm.cmd run lint
```

**macOS / Linux (Terminal):**
```bash
git clone https://github.com/mrizki158/cartoon-explainer-engine.git
cd cartoon-explainer-engine
npm install
python3 -m pip install -r requirements.txt
python3 scripts/sfx_synth.py --all
npm run lint
```

Jika perintah terakhir (`lint`) selesai **tanpa pesan error**, artinya engine 100% siap dipakai!
Kamu bisa langsung tes preview template bawaan di browser dengan:
```bash
npm run dev
```
*(Di Windows PowerShell gunakan `npm.cmd run dev`.)*

---

## BAGIAN 2: SETUP 2 CHAT GEMINI GRATIS (Cukup 1 Kali di Awal)

Agar seluruh gambar latar dan pose karakter kamu **100% konsisten dalam satu seri** (tidak berubah-ubah bentuk tiap episode), siapkan 2 sesi chat (atau 2 **Gem**) terpisah di [gemini.google.com](https://gemini.google.com):

### Chat 1 — `Character Cheatsheet Generator` (Khusus Pose Maskot)
1. Buka [`guides/character-cheatsheet-template.md`](./guides/character-cheatsheet-template.md).
2. Ubah bagian deskripsi anatomi maskot sesuai desain karakter channel-mu (bentuk badan, pakaian, topi/rambut, gaya wajah minimalis).
3. Paste ke chat Gemini baru. Generate dulu 1 lembar **Turnaround Model Sheet** sampai kamu cocok, lalu kunci gambar itu di chat tersebut.
4. Setiap butuh pose baru, generate selalu di atas **latar hijau neon solid `#00FF00`** tanpa bayangan lantai agar script `cutout_sprite.py` bisa memotongnya bersih otomatis!

### Chat 2 — `Visual Style Generator` (Khusus Background & Cutaway 2.5D)
1. Buka [`guides/visual-style-generator.md`](./guides/visual-style-generator.md).
2. Upload atau copy-paste bagian **MASTER STYLE LOCK** ke chat Gemini baru.
3. Setelah Gemini membalas *"Style locked"*, simpan chat ini. Semua background ruangan 2.5D, cutaway anatomi, dan diagram sains nanti digenerate di sini (**0 teks, 0 karakter, rasio 9:16**).

---

## BAGIAN 3: WORKFLOW PRODUKSI HARIAN PER EPISODE (8 LANGKAH)

Ikuti urutan ini setiap kali membuat episode baru (baik dibantu AI Agent maupun manual):

### Langkah 1 — Pilih Ide Konten & Riset Singkat
- Pilih topik yang langsung bikin orang berhenti *scroll* (kebiasaan sehari-hari yang ternyata punya *plot twist* sains).
- Pastikan klaim/angka fakta punya minimal 1–2 sumber ilmiah atau referensi nyata.

### Langkah 2 — Tulis & ACC Naskah VO Storyteller
- Target ideal Shorts/Reels: **150–175 kata** (±60–70 detik dengan kecepatan bicara santai ~2,5 kata/detik).
- **Tanpa basa-basi** (*"Halo guys..."*), langsung masuk paradoks di kalimat pertama.
- Gunakan kalimat pendek 8–14 kata yang enak diucapkan lisan, tutup dengan penutup melingkar + 1 kalimat CTA follow/komentar.

### Langkah 3 — Rekam VO Lokal & Alignment Kata (30 fps)
1. Rekam suara sendiri (pakai HP/mic biasa di ruangan sepi, tanpa BGM) atau ekspor audio VO bersih format `.wav`/`.mp3`.
2. Simpan ke `public/assets/voiceover/ep1-topik.wav`.
3. Jalankan alignment kata otomatis (pertama kali akan mengunduh model Whisper kecil ~150 MB secara otomatis):
   ```bash
   python scripts/align_vo.py public/assets/voiceover/ep1-topik.wav --out out/ep1-words.json
   ```
4. Catat `totalFrames` dari output. Durasi komposisi Remotion = `totalFrames + 25` frame.

### Langkah 4 — Siapkan BGM Kontekstual & Aset Visual Baru
1. **Generate BGM gratis sesuai mood episode** (jangan pakai 1 BGM yang sama terus untuk semua episode!):
   ```bash
   python scripts/bgm_synth.py --list
   python scripts/bgm_synth.py --mood rainy-lofi --duration 72 --out public/assets/bgm/bgm_ep1.wav
   ```
   *(6 mood bawaan: `cozy-night`, `curious-science`, `space-ambient`, `mystery-chill`, `rainy-lofi`, `predawn-clock`.)*
2. **Generate 2–3 background 9:16** di Chat Gemini `Visual Style Generator` → simpan ke `public/assets/episodes/ep1/backgrounds/`.
3. **Generate 2 pose karakter baru** berlatar `#00FF00` di Chat Gemini `Character Cheatsheet Generator`, lalu potong background hijaunya:
   ```bash
   python scripts/cutout_sprite.py pose_mentah.jpg public/assets/episodes/ep1/poses/pose_baru.png
   ```
   **Cek hasil PNG cutout-nya:** pastikan tidak ada garis hijau tersisa dan karakter 100% sesuai model asli (*Zero Off-Model*).

### Langkah 5 — Susun Animasi di Remotion (`src/episodes/ep1/`)
1. Duplikasi folder `src/episodes/ep-template/` menjadi `src/episodes/ep1-topik/`.
2. Gunakan komponen siap pakai dari `src/components/ExplainerPrimitives.tsx`:
   - `BoldCaption` — Caption Poppins 900 ALL-CAPS (`*emas*`, `~merah muda~`, `^cyan^`), 1–4 kata per beat, sinkron dengan `out/ep1-words.json`.
   - `SafeTopPill` — Pill judul/status atas (otomatis aman di bawah UI atas Shorts).
   - `ReactionBubble` — Gelembung reaksi wajah di pojok aman.
   - `FloatingZzz` — Animasi huruf Z mengambang.
3. Daftarkan `<Composition id="Episode1-Topik" ... />` di `src/Root.tsx`.
4. Cek kode bebas error & bundle:
   ```bash
   npm run lint
   npx remotion bundle src/index.ts --out-dir=out/ep1-bundle
   ```

### Langkah 6 — Wajib QC 10 Frame Zona Aman (Sebelum Full Render!)
Jangan langsung full render! Render dulu **10 frame kunci** perwakilan tiap shot (wajib `--muted`):
```bash
npx remotion render out/ep1-bundle Episode1-Topik out/ep1-previews --sequence --image-format=png --frames=90,250,440,650,880,1120,1350,1580,1790,1960 --muted
python scripts/sheet.py out/ep1-previews --zona
```
Buka `out/ep1-previews/_zona.jpg` dan cek:
- **Zona Merah (atas & bawah):** Harus kosong dari teks/judul/pill penting.
- **Zona Oranye (rail kanan):** Bebas dari badge/bubble karena akan tertutup tombol Like & Comment.
- **Zona Hijau (bawah-tengah):** Semua caption terbaca tegas, tidak terpotong, bebas typo.
- **Karakter & Visual:** 0 pose melenceng, 0 halo hijau, tidak ada sprite kasur 2D menumpuk aneh di atas latar kamar.

### Langkah 7 — Full Render H.264 & Audio Mastering `-14 LUFS`
Setelah QC 10 frame lulus 100%, render video penuh:
```bash
npx remotion render out/ep1-bundle Episode1-Topik out/ep1-raw.mp4 --codec=h264 --crf=18
```
Lanjut normalisasi loudness standar YouTube Shorts / Reels / TikTok (`-14.0 LUFS / -1.5 dBTP`, video disalin *lossless* tanpa turun kualitas):
```bash
mkdir -p siap-upload/01-ep1-topik
python scripts/master_audio.py out/ep1-raw.mp4 siap-upload/01-ep1-topik/01-video-9x16.mp4
cp out/ep1-previews/_zona.jpg siap-upload/01-ep1-topik/02-qc-zona.jpg
```

### Langkah 8 — Lengkapi Paket Upload & Tonton Final
Lengkapi folder `siap-upload/01-ep1-topik/` dengan:
1. `01-video-9x16.mp4` — Master video H.264 + audio `-14 LUFS`
2. `02-qc-zona.jpg` — Bukti QC 10 frame zona aman
3. `03-caption-upload.md` — 3 opsi judul Shorts, caption IG/TikTok, deskripsi YouTube + referensi ilmiah
4. `04-checklist-qc.md` — Spesifikasi teknis + angka Before/After LUFS & dBTP

> **Wajib sebelum upload:** Tonton dan dengarkan langsung `01-video-9x16.mp4` dari awal sampai akhir untuk memastikan keseimbangan suara VO, BGM, dan SFX sudah nyaman di telinga!

---

## BAGIAN 4: TROUBLESHOOTING (SOLUSI MASALAH UMUM)

| Masalah | Penyebab | Solusi Cepat |
|---|---|---|
| PowerShell error `running scripts is disabled` saat ketik `npm` / `npx` | Execution Policy Windows | Gunakan **`npm.cmd`** dan **`npx.cmd`** (contoh: `npm.cmd run lint`). |
| `ffmpeg is not recognized` | FFmpeg belum masuk PATH | Jalankan `winget install Gyan.FFmpeg` lalu **restart** PowerShell / VS Code. |
| Error `EBUSY: resource busy or locked, rename '...remotion-in-progress'` tepat setelah render 100% di Windows | File sedang dipindai singkat oleh Windows Defender | **JANGAN render ulang!** File `*.remotion-in-progress` adalah MP4 final yang 100% utuh — cukup ganti namanya jadi `out/ep1-raw.mp4`. |
| Render `--frames=...` error `EINVAL` | Flag audio bentrok dengan frame loncat-loncat | Selalu tambahkan **`--muted`** saat render preview `--frames=...`. |
| Masih ada warna hijau di sela-sela tangan sprite | Warna latar Gemini sedikit melenceng dari `#00FF00` | Pastikan prompt mencantumkan `pure solid flat neon chroma green background (#00FF00), zero shadow`, lalu jalankan ulang `cutout_sprite.py`. |
| Suara video terlalu pelan di YouTube/TikTok | Video mentah belum di-mastering | Pastikan selalu upload file dari **`siap-upload/.../01-video-9x16.mp4`** (hasil `master_audio.py`), bukan `out/...-raw.mp4`. |

---

> **Lisensi & Hak Cipta:** © 2026 `mrizki158` ([github.com/mrizki158/cartoon-explainer-engine](https://github.com/mrizki158/cartoon-explainer-engine)) — **Creator License (Dilarang Jual Ulang)**. Gratis digunakan untuk belajar dan memproduksi video konten pribadi/channel sendiri; **dilarang keras diperjualbelikan ulang** sebagai produk digital, paket template, atau kursus berbayar tanpa izin tertulis pemilik hak cipta.
