# Cartoon Explainer Engine (2.5D Vertical 9:16)

Engine produksi video explainer kartun **2.5D vertikal 9:16** (`1080×1920`, `30 fps`) untuk **YouTube Shorts, Instagram Reels, dan TikTok** — ditenagai **Remotion (React + TypeScript)** dan **Python Audio/Visual Pipeline**.

Dirancang khusus agar bisa langsung dikendalikan oleh AI Coding Agent (**Antigravity, Claude Code, Cursor, OpenCode**) hanya dengan copy-paste 1 file: **[`MASTER-PROMPT.md`](./MASTER-PROMPT.md)** — atau ikuti panduan lengkap langkah demi langkah untuk manusia di **[`PANDUAN-INSTALASI-WORKFLOW.md`](./PANDUAN-INSTALASI-WORKFLOW.md)**.

---

## Fitur Utama
- **Zero Editing Manual:** Animasi, transisi, kamera zoom, partikel, dan caption Poppins 900 ALL-CAPS dikendalikan penuh lewat kode TypeScript.
- **Word-Level VO Alignment (`scripts/align_vo.py`):** Menyejajarkan rekaman voice-over lokal per kata ke frame 30 fps memakai Whisper.
- **BGM & SFX Prosedural 100% Bebas Hak Cipta:**
  - `scripts/bgm_synth.py` — 6 mood BGM stereo 48 kHz (`cozy-night`, `curious-science`, `space-ambient`, `mystery-chill`, `rainy-lofi`, `predawn-clock`).
  - `scripts/sfx_synth.py` — Generator SFX fisik & UI murni Python tanpa dependensi eksternal.
- **Auto Chroma-Green Cutout (`scripts/cutout_sprite.py`):** Menghapus latar `#00FF00`, kantong hijau di dalam celah tangan/objek, dan membersihkan *green spill* di tepi garis tinta.
- **QC Zona Aman Otomatis (`scripts/sheet.py --zona`):** Membuat lembar kontak 10 frame lengkap dengan overlay zona merah/oranye UI YouTube Shorts & Reels sebelum render penuh.
- **Audio Mastering Broadcast (`scripts/master_audio.py`):** Normalisasi 2-pass otomatis ke **`-14.0 LUFS / -1.5 dBTP`** dengan salin video *lossless* (tanpa re-encode ulang).
- **Gemini Style-Lock Guides (`guides/`):** Panduan kunci gaya visual 2.5D & template karakter on-model agar semua aset gambar konsisten dalam satu seri.

---

## Instalasi Cepat (3 Langkah)

### Prasyarat
- **Node.js** `20.19+` atau `22+`
- **Python** `3.10+`
- **FFmpeg & FFprobe** (tersedia di `PATH`)

### Langkah 1 — Clone & Install
```bash
git clone https://github.com/mrizki158/cartoon-explainer-engine.git
cd cartoon-explainer-engine
npm install
pip install -r requirements.txt
```

### Langkah 2 — Generate Starter SFX & Cek Preview
```bash
# Buat paket SFX prosedural bebas hak cipta
python scripts/sfx_synth.py --all

# Verifikasi TypeScript & ESLint (harus 0 error)
npm run lint

# (Opsional) Buka preview interaktif di browser
npm run dev
```

### Langkah 3 — Mulai Produksi dengan AI Agent
1. Buka **[`MASTER-PROMPT.md`](./MASTER-PROMPT.md)**.
2. Copy-paste isinya ke **Antigravity, Claude Code, Cursor, atau OpenCode** di dalam folder repo ini.
3. Ikuti panduan agen dari pemilihan ide → naskah → upload VO → generate visual Gemini → QC 10 frame → render penuh MP4 `-14 LUFS`!

---

## Struktur Folder

```text
cartoon-explainer-engine/
├── MASTER-PROMPT.md                 # Master prompt lengkap siap paste ke AI coding agent
├── PANDUAN-INSTALASI-WORKFLOW.md    # Panduan instalasi & workflow harian lengkap (untuk manusia)
├── guides/
│   ├── visual-style-generator.md    # Style-lock Gemini untuk background & cutaway 2.5D
│   ├── character-cheatsheet-template.md # Template lock desain karakter maskot 100% on-model
│   ├── director-standards.md        # 8 standar kualitas kreatif & visual
│   └── channel-style.md             # Spesifikasi caption, safe-area 9:16, & pacing
├── scripts/
│   ├── align_vo.py                  # Alignment kata VO -> JSON frame 30fps
│   ├── bgm_synth.py                 # Generator BGM prosedural 6 mood
│   ├── sfx_synth.py                 # Generator SFX prosedural
│   ├── cutout_sprite.py             # Auto cutout background #00FF00 + anti-halo
│   ├── sheet.py                     # Contact sheet QC + overlay zona aman (--zona)
│   ├── master_audio.py              # Mastering loudness -14 LUFS (lossless video)
│   └── make_lookdev_sheet.py        # Pembuat panel Look-Dev 4 kotak
├── src/
│   ├── theme.ts                     # Font Poppins 900 + palet warna standar
│   ├── components/
│   │   └── ExplainerPrimitives.tsx  # BoldCaption, SafeTopPill, ReactionBubble, FloatingZzz
│   └── episodes/
│       └── ep-template/             # Template komposisi siap duplikasi
└── public/assets/                   # Folder kerja lokal (VO, BGM, SFX, aset per episode)
```

---

## Perintah Penting Harian

```bash
# Cek daftar mood BGM yang tersedia
python scripts/bgm_synth.py --list

# Buat BGM baru 65 detik
python scripts/bgm_synth.py --mood rainy-lofi --duration 65 --out public/assets/bgm/bgm_ep1.wav

# Potong background hijau (#00FF00) dari pose hasil generate
python scripts/cutout_sprite.py raw_pose.jpg public/assets/episodes/ep1/poses/pose_kaget.png

# Alignment VO lokal ke JSON timestamp per kata
python scripts/align_vo.py public/assets/voiceover/ep1.wav --out out/ep1-words.json

# Buat contact sheet QC zona aman 9:16
python scripts/sheet.py out/ep1-previews --zona

# Mastering audio MP4 mentah ke -14 LUFS
python scripts/master_audio.py out/ep1-raw.mp4 siap-upload/01-ep1/01-video-9x16.mp4
```

---

## Lisensi
**[Creator License — Dilarang Jual Ulang](./LICENSE)** © 2026 [mrizki158](https://github.com/mrizki158/cartoon-explainer-engine).
- **Boleh:** Dipakai gratis untuk belajar & membuat video konten channel kamu sendiri (termasuk video yang dimonetisasi di YouTube/TikTok/Reels).
- **Dilarang keras:** Menjual ulang, mengemas ulang jadi produk digital/kursus berbayar, atau mendistribusikan ulang engine & `MASTER-PROMPT.md` ini secara komersial tanpa izin tertulis pemilik hak cipta.
