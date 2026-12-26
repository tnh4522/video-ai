---
name: taiwan-uni-explorer
description: >-
  End-to-end study-abroad video producer for Taiwanese universities and Taiwan higher-education topics
  (`9:16` vertical Shorts/Reels/TikTok and `16:9` horizontal YouTube/Facebook). Use when the user asks to
  explore, review, or compare universities in Taiwan (NTU, NTNU, NCCU, NTHU, NYCU, NCKU, NTUT, NTUST, SHU, etc.)
  or create Taiwan study-abroad guides (Master's ROI, MOE/ICDF/INTENSE scholarships, admissions, dorms, living costs)
  for Vietnamese audiences in the framed green chalkboard editorial style with `Taiwan Chinese Lab` branding.
---

# Taiwan Uni Explorer (`taiwan-uni-explorer`)

Autonomous production workflow powered by **`shared/taiwan_uni_explorer/`** (`d:\video-ai\shared\taiwan_uni_explorer\`).
Produces `48 kHz` `VieNeu-TTS` narration + `104 BPM` acoustic editorial underscore, deterministic HTML5 Canvas visuals at **FullHD (`1080p`) or higher** (`9:16` `>= 1080×1920` / `16:9` `>= 1920×1080`, plus optional `2K`/`4K`), dedicated `1:1`-safe covers matching export resolution, and full FFmpeg qualification evidence inside `d:\video-ai\contents\[<series-slug>/]<project-slug>\`.

## Core Rules

1. **Zero Boilerplate Duplication**: Always scaffold and execute via `shared.taiwan_uni_explorer` (`scaffold_project`, `prepare_project_assets`, `build_project_audio`, `render_preview`, `render_full`, `qualify_export`) rather than rewriting `coastline.js`, font copying, circular PIL logo masking, or FFmpeg encoding per project.
2. **Verified Current / Upcoming Admissions & Scholarship Dossier**: Always research official `.edu.tw` OIA/OGA portals and Taiwan government portals (`studyintaiwan.org`, `taiwanscholarship.moe.gov.tw`, `icdf.org.tw`, `intense.edu.tw`) for the **current or next upcoming academic cycle** (`ROC_AY = Gregorian_Year - 1911`, e.g., `2026–2027 = 115 AY`, `2027–2028 = 116 AY`). Synthesize all 5 mandatory dimensions into `source-notes.md` AND structured `edit/config.json` (`admissions` + `scholarships`): (a) detailed scholarship programs by degree/track (Cử nhân / Thạc sĩ / Tiến sĩ / hệ đặc biệt 1+4-INTENSE-HES, tách rõ Học bổng Trường vs MOE/TaiwanICDF/NSTC), (b) colleges & flagship majors with degree levels, (c) Fall (`秋季班`) vs Spring (`春季班`) intakes per level, (d) instruction languages (`全中文` vs `EMI / 全英語` vs Song ngữ + `TOCFL`/`IELTS`/`TOEFL` thresholds), and (e) current/upcoming application windows, core documents, fees & official OIA portal. Never fabricate numbers or deadlines (if the upcoming cycle isn't published yet, cite the latest published cycle clearly as reference). Follow [Admissions & Scholarships Research Protocol](./references/admissions-and-scholarships-guide.md).
3. **Mandatory Logo & Flagship-Major Photo Verification**: Every listed flagship major in the 4-tile Spec Sheet MUST have at least one verified photo from the target school in Act 3 (`D:\video-ai\sources\images\<UNI>\`), plus the official school crest (`logo.png`/`logo.svg`) or an explicit `custom_crest` for multi-school/thematic guides (plus optional `logo2` / `university2` for side-by-side university comparisons).
4. **High Visual Variety & Continuous Pacing**: Never repeat 9 identical photo-caption slides in a row. Mix `split_photos`, `split_cards`, `bullets`, `cost_chart`, **`scholarship_tiers`**, **`admissions_board`**, `verdict_matrix`, `feature`, and multi-photo `shots: [...]` rotations across Acts 3–5, and use `"variant": "summary"` -> `"cta"` when Act 6 spans two scenes.
5. **100% Traditional Chinese (`繁體中文`)**: School names, city tags, and Chinese labels MUST use authentic Taiwan Traditional Chinese (e.g., `國立臺灣師範大學`, `臺北市`, `新竹市`, `臺南市`).

## Production Workflow

### 1. Scaffold the Project

```powershell
python -m shared.taiwan_uni_explorer.scaffold --project "<project-slug>" --series "<series-name>" --university "<ACRONYM>" --aspect 9:16 --resolution 1080p --duration 75 --majors "Bán dẫn,Cơ điện,Thiết kế" --intake "2026–2027 · 115 AY"
# For comparison videos, add: --university2 "<ACRONYM2>"
```

- **30 University Presets** (`taiwan_data.json`): `NTU, NTNU, NCCU, NTUST, NTUT, NTHU, NYCU, NCKU, NSYSU, NCU, NCHU, CCU, NDHU, NTPU, TMU, CMU, FCU, SHU, MCU, SCU, FJU, TKU, CYCU, YZU, CGU, KMU, NKUST, NTOU, NCUE, STUST`.
- `scaffold` automatically creates a 5-part `source-notes.md` research dossier template and structured `admissions` + `scholarships` blocks inside `edit/config.json`.
- For dual-university comparisons (*So sánh NTU vs NCKU*, *TMU vs CMU*), pass `--university <U1> --university2 <U2>` to scaffold dual crests, combined `map.pins`, and dual source audits automatically. For thematic study-abroad guides (*Du học Thạc sĩ Đài Loan*), omit `--university` and set `"custom_crest"` + `"map.pins"` in `edit/config.json`.
- For `16:9` horizontal deep-dives, use `--aspect 16:9 --duration 150` (or render both `9:16` and `16:9` from one project using `--aspect all`); pass `--resolution 1080p|2k|4k` (minimum FullHD enforced).

### 2. Autonomous Admissions / Scholarships Research & Audit `sources/images/<UNI>/`

1. **Research & Synthesize Current/Upcoming Official Data** (following [Admissions & Scholarships Research Protocol](./references/admissions-and-scholarships-guide.md)):
   - Query official university `.edu.tw` OIA/OGA Admissions Guidelines, Scholarship Regulations, EMI Program lists, Tuition tables, plus official MOE / TaiwanICDF / INTENSE / Study in Taiwan portals (`search_web` + `browser` subagent for JS/PDF pages).
   - Complete all 5 tables in `source-notes.md` with verification date & direct URLs: (1) **Học bổng chi tiết theo từng hệ** (Cử nhân / Thạc sĩ / Tiến sĩ / hệ đặc biệt 1+4-INTENSE-HES), (2) **Ngành học & Viện/Khoa + bậc/ngôn ngữ**, (3) **Kỳ nhập học** (Kỳ Thu tháng 9 vs Kỳ Xuân tháng 2 theo từng bậc), (4) **Ngôn ngữ giảng dạy & chuẩn đầu vào** (Tiếng Trung `TOCFL` vs `EMI` `IELTS`/`TOEFL`/`TOEIC`), and (5) **Tuyển sinh hiện tại hoặc sắp tới** (năm học `ROC AY`, mốc nộp từng đợt, lệ phí, hồ sơ cốt lõi, cổng OIA chính thức).
   - Write `creative-brief.md` summarizing target audience, narrative angle, and visual plan.
2. Check the `audit_source_collection` output printed by `scaffold` (pass `--majors` or call `audit_source_collection(..., required_majors=[...])`):
   - Trigger the `browser` subagent whenever `has_logo` is `False`, `suitable_count < 10`, or **`uncovered_majors` is non-empty**.
   - Collect official `.edu.tw` / Wikimedia Commons / Study in Taiwan photos (`width >= 600px`, `height >= 340px`), save into `D:\video-ai\sources\images\<UNI>\` with descriptive filenames, record `index.json` metadata (`filename`, `subject`, `source`, `image`, `credit`, `rights`, `width`, `height`), and inspect every chosen photo with `read_file` to verify school identity and focal crop (`fy`).

### 3. Author Script, Storyboard & Structured Scene Data

Write `script.md`, `storyboard.csv`, `sfx-cue-sheet.md`, plus the three declarative files in `edit/`:
- `edit/config.json` — School/topic metadata, `map` coordinates/pins, 4-tile `facts`, verified **`admissions`** (`academic_year`, `intakes`, `languages`, `application_docs`, `portal`), verified **`scholarships`** (per-level tiers), `cover` layout, `closing` CTA (remove all `"TBD"` placeholders).
- `edit/shot-list.json` — Maps shot keys (`hook`, `gate`, `rank`, ...) to image files, Vietnamese captions, focal crop (`fy` and optional `fx`, `0.0–1.0`), and optional `"contain": true`.
- `edit/scenes.json` — Timed 6-Act array (`act` `0..5`, `mode`, `start`, `end`, `vo` / `vo_split`, `captions`, `tag`, `title`, `shot` or `shots`, plus mode-specific payloads `cards` / `card` / `chart` / **`scholarships`** / **`admissions`** / `matrix` / `shot2`). Include at least one `scholarship_tiers` scene (Act 4) and one `admissions_board` scene (Act 5) whenever reviewing a school so viewers see complete, scannable scholarship & admissions data.

See [Visual & Copy Specification](./references/visual-and-copy-spec.md) for exact JSON schemas (11 modes), `9:16` vs `16:9` coordinate rules, and cover `1:1` crop rules.

### 4. Prepare Assets & Synthesize 48 kHz Audio

```powershell
python edit/prepare_assets.py
python edit/build_audio.py
```

- `prepare_assets.py` bundles `SourceSerif4.ttf`, circular-clipped `Taiwan Chinese Lab Logo.png`, auto-trimmed & circle-clipped school crest(s), Taiwan coastline + 11 cities + 30 university presets, resized FullHD+ Base64 photos, and runs `audit_project_storyboard()` preflight checks (shot existence, timeline continuity, photo variety, dense VO / fast captions warnings, `scholarship_tiers` / `admissions_board` payload & zero-TBD validation, plus 5-dimension `admissions_coverage` audit).
- `build_audio.py` re-checks `audit_project_storyboard()`, runs `audit_tts_pronunciation` (`sea-g2p` IPA check -> `edit/tts-audit.json`), synthesizes `VieNeu-TTS` (`"Hải Đăng"`, `speed=1.10`) + `104 BPM` acoustic underscore + map-pin pop, Act 2 card ticks & act-boundary chimes/sweeps -> `assets/audio_master.wav`, `captions.srt`, `edit/timing-data.js`.
- **Gate**: Fix any `[PREFLIGHT ERROR]`, `[TTS WARNINGS]`, or `[TEMPO WARNING]` (`speed > 1.25x`) before rendering full MP4.

### 5. Two-Pass Render & Final Qualification

```powershell
python edit/render.py preview            # or --aspect 16:9 / --aspect all
python edit/render.py full               # renders FullHD (1080p) MP4 + cover + catalog sync (add --resolution 2k|4k for higher tiers)
python edit/qualify.py                   # decodes MP4, verifies FullHD+, generates export-frames.jpg, cover-grid.jpg, _qa_audio/*.wav & qa-metrics.json
```

1. **Preview Inspection (Mandatory)**: Open `edit/_preview_checks/sheet.jpg` and `edit/_preview_checks/cover-grid.jpg` (plus `_preview_checks_16x9/sheet.jpg` when rendering `16:9`) via `read_file` before running `full`. Verify zero text overflow, accurate Taiwan map pin(s), clean photo cropping, and `1:1` cover safe zone.
2. **Final Qualification**: Inspect `edit/export-frames.jpg`, `edit/cover-grid.jpg`, `edit/qa-metrics.json` (`auto_checks_passed: true`), and listen/verify `edit/_qa_audio/*.wav` + `edit/tts-audit.json`. Write `qa-report.md` following [Audio & Qualification Reference](./references/audio-and-qa.md) and [export-qualification.md](../gen-video/references/export-qualification.md), then run:

```powershell
python d:\video-ai\shared\series_catalog.py sync
```
