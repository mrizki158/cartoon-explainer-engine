---
trigger: always_on
description: Visual, caption, framing, and SFX style guide for 2D YouTube Shorts explainer videos in this workspace.
---

# Channel 2D Explainer Style Guide (YouTube Shorts 9:16)

Apply these visual and editing defaults to all 2D explainer Shorts (`1080x1920`, `30fps`) in this workspace unless a prompt explicitly overrides them.

## 1. Caption / Subtitle Style (`@remotion/captions`)
- **No background box:** Use clean, borderless burned-in text with a **very thick black outer stroke** (`paintOrder: "stroke fill"`, `14px–16px` `#0B0F1A` stroke) plus a solid dark drop shadow (`0 8px 0 #0B0F1A`) for instant legibility over any background.
- **Typography:** Heavy geometric **ALL-CAPS** sans-serif (`Poppins` weight `900`, `70px–78px`, tight `1.08` line-height).
- **Short punchy chunks:** Split narration into **1–4 words per chunk** (max 2 lines), never long multi-clause sentences.
- **Two-color contrast:** Setup/context words in crisp **white (`#FFFFFF`)**, primary emphasis noun/verb/number in **bright yellow-gold (`#FACC15`)** (or soft crimson `#FCA5A5` for danger beats).
- **Safe-area position:** Horizontally centered in the **lower-center safe zone** (`bottom: 320px–350px`, i.e., ~72%–82% height), safely above YouTube Shorts' bottom title/Subscribe overlay and clear of the right-side Like/Comment rail (`left: 88px, right: 124px`).

## 2. 9:16 Safe-Area Framing & Layout
- **Top ~15% (`0–280px`):** Keep visually open/clean (sky, wall, space) for YouTube Shorts top controls and breathing room.
- **Middle ~55% (`280–1320px`):** Dedicated primary visual stage for the character and **1 clear infographic/prop per beat**—avoid stacking multiple heavy dark boxes on screen at once.
- **Lower-center (`1350–1600px`):** Dedicated caption zone—never place the character's face or crucial labels inside this zone.
- **Bottom ~15% (`1620–1920px`):** Kept free of critical text/UI due to YouTube Shorts chrome.

## 3. Visual Pacing & Props
- **One visual idea every 2–4 seconds:** Swap character expression/pose or introduce a single crisp graphic prop tightly synced to each spoken phrase.
- **High-clarity infographic props:** Pill number badges (`10 KG`, `15 M`), bold `ON/OFF` toggle switches, downward arrows/chevrons with short motion lines, debunking red `X` stamps, and clean bold-ink charts.
- **Outlines:** Match diagram/prop ink stroke weight (`6px–9px` `#0B0F1A`) to the character sheet's bold black outlines so sprites and vector graphics feel native to the same world.

## 4. Audio & SFX Sync
- **Voiceover:** `1.0` volume; composition duration always synced to actual VO length + clean ending breath/fade.
- **BGM:** Subtle `0.08–0.11` volume underneath VO with smooth fade-in/out.
- **SFX:** Sync exact entrance frames—`bubble 1.mp3` for card/badge/character pop-ups, `slidewoosh.MP3` / `wosh1.MP3` for shot transitions, `UI Notification.MP3` for toggles/calming states, and semantic SFX (`dataload`, `failure`, `getreward`, `system alert`, `ceeday-huh`) for matching visual beats.
