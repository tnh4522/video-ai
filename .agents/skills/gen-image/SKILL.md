---
name: gen-image
description: >-
  Generate high-resolution editorial posters and infographics for Taiwan Chinese Lab from minimal user inputs
  (e.g., university name, study program/system, and intake term) with autonomous official fact-checking,
  zero-fabrication verification, deterministic HTML/CSS + seek2mp4 Electron 2x Retina rendering, and mandatory visual QA.
  Use for /gen-image or requests to create Taiwan university admissions posters or infographics.
---

# gen-image

Create publication-ready, high-DPI (`>= 2400px` wide, 2× Retina) editorial posters and infographics from minimal inputs (such as **tên trường + hệ học + kỳ học**). Treat this as an autonomous **research → verify → structure → render → visually qualify** production workflow. Never fabricate statistics, tuition numbers, quotas, or admission dates, and never mark a poster ready without visually inspecting the rendered PNG.

## Invocation

Recognize commands in this form or equivalent natural Vietnamese/English requests:

`/gen-image [--template <template-name>] [--channel <channel-slug>] [--aspect auto|4:5|1:1|9:16] [--contact "<text>"] <source>`

### Examples

- `/gen-image STUST, Hệ 1+4, Kỳ thu - Kỳ xuân 2027`
- `/gen-image Đại học Quốc lập Thành Công (NCKU), hệ Thạc sĩ, Kỳ thu 2027`
- `/gen-image --template taiwan-uni-admission-poster --contact "Inbox Fanpage / Zalo 09xx" "NTUST, Hệ Cử nhân, Kỳ thu 2027"`
- `Tạo poster tuyển sinh Đại học Phùng Giáp (FCU) hệ 1+4 kỳ thu 2027 cho Taiwan Chinese Lab`

### Option Parsing

- `--template`: template identifier. Defaults automatically to `taiwan-uni-admission-poster` whenever the request mentions a Taiwanese university, admissions (`tuyển sinh`), study system (`Hệ 1+4`, `Cử nhân`, `Thạc sĩ`, `Tiến sĩ`, `INTENSE`, `Chuyên ban`, `Ngôn ngữ`), or intake term (`Kỳ thu`, `Kỳ xuân`, `năm 2027/2028`).
- `--channel`: brand profile under `channel/<slug>/`. Default: `taiwan-chinese-lab` (`Taiwan Chinese Lab` / `台灣中文研究室`).
- `--aspect`: `auto` (default — auto-calibrates poster height around `1200 × ~1260–1380` logical px → `2400 × ~2520–2760` physical px at 2× Retina so there is zero clipping and zero blank gap), `4:5` (`2400×3000`), `1:1` (`2400×2400`), or `9:16` (`2400×4268`).
- `--contact`: optional custom footer call-to-action / hotline / Zalo / website replacing the default `@taiwanchineselab` CTA on the bottom-right footer bar.
- `--output` / `--project`: optional project folder slug under `d:\video-ai\contents\posters\<project-slug>\`. Default: auto-generated ASCII kebab-case slug `<acronym>-<program>-<term>`.

## Template Registry

Load the matching template guide from `templates/`:
- `taiwan-uni-admission-poster` (`templates/taiwan-uni-admission-poster.md`; aliases: `uni-poster`, `tuyen-sinh-dai-loan`, `admission-poster`, `poster-tuyen-sinh`): Powered by **`shared/taiwan_uni_poster/`**. Flagship warm-ivory (`#FCF6EA`), deep Taiwan pine (`#224E3B`), sage olive (`#587D5B`), and warm persimmon-apricot (`#D9621C` / `#ED9B4C`) editorial admissions infographic matching `Taiwan Chinese Lab Logo.png` and `Taiwan Chinese Learning Banner.png`. Features circular `Taiwan Chinese Lab` brand lockup, official university crest + authentic Traditional Chinese name, 3 key-highlight summary pills, 4 numbered structured cards (*1. Ngành & Chỉ tiêu*, *2. Điều kiện ghi danh*, *3. Học phí · KTX · Tạp phí*, *4. Timeline tuyển sinh* for 3–6 milestones), bespoke flat-editorial campus illustration vignette, signature layered pine-and-sage rolling hills, and auto-calibrated 2× Retina export.

## Core Non-Negotiable Rules

1. **Zero Fabrication — Official Fact Verification First**:
   - Every quota, department list, GPA/language threshold, financial proof, application fee, tuition table, scholarship rule, dorm rate, insurance/misc fee, and admission timeline date MUST be researched from official university `.edu.tw` sources (`招生簡章` / OIA / International Foundation Program / Office of Academic Affairs / Student Affairs) and documented with URLs in `source-notes.md`.
   - **Never invent missing numbers.** If a university does not publish a fixed total international quota, omit the fake quota number or show verified scope (e.g. `10 khoa · EMI & Hoa ngữ`). If the requested future intake cycle (e.g. Fall 2028) has not been officially published yet, research the latest published official brochure, explicitly label it as reference (`Tham khảo lịch năm học ... — chờ thông báo chính thức`), and disclose that clearly to the user.
2. **100% Taiwan Traditional Chinese (`繁體中文`)**:
   - School names (`南臺科技大學`, `國立臺灣大學`, `國立成功大學`), city names (`臺南市`, `臺北市`), and brand titles (`台灣中文研究室`) MUST use authentic Taiwan Traditional Chinese — zero Simplified Chinese characters (`FORBIDDEN_SIMPLIFIED` gate enforced automatically by `shared/taiwan_uni_poster/assets.py`).
3. **Mandatory Official School Logo Verification**:
   - Always locate or download the school's real official crest/logo (`logo.svg` or high-res transparent `logo.png`) into `d:\video-ai\sources\images\<ACRONYM>\` (check if it already exists there first!) and visually inspect it via `read_file` (or via the rendered poster) to confirm it matches the exact university. Never use a placeholder icon when the real logo is publicly obtainable from Wikimedia Commons or the school's `.edu.tw` website.
4. **Zero Boilerplate Duplication**:
   - Always scaffold, render, and qualify via **`shared.taiwan_uni_poster`** rather than hand-coding HTML/CSS from scratch for every school.
5. **Mandatory Visual QA via `read_file`**:
   - Never rely solely on script exit codes. Always open `exports/<project-slug>.png` with `read_file(MediaResolution="high")` and verify every visual & factual gate in [poster-qualification.md](references/poster-qualification.md).

## Autonomous 5-Phase Production Workflow

### Phase 1 — Parse Input & Scaffold Project

1. Extract the three core inputs from the user's request (infer reasonable defaults only when unambiguous; ask a concise question only if the university name itself is missing):
   - **Trường (`university`)**: e.g., `STUST`, `NCKU`, `NTUST`, `NTNU`, `FCU`, `Đại học Phùng Giáp`, etc.
   - **Hệ đào tạo (`program`)**: e.g., `Hệ 1+4`, `Hệ Cử nhân`, `Hệ Thạc sĩ`, `Hệ Tiến sĩ`, `Hệ INTENSE / Chuyên ban Quốc tế`, `Hệ Ngôn ngữ`.
   - **Kỳ học / Năm (`term`)**: e.g., `Kỳ thu 2027`, `Kỳ xuân 2028`, `Kỳ thu – Kỳ xuân 2027`.
2. Run the zero-boilerplate scaffolder:
   ```powershell
   python -m shared.taiwan_uni_poster scaffold --university "<UNI>" --program "<PROGRAM>" --term "<TERM>" [--contact "<CTA>"]
   ```
   This creates `d:\video-ai\contents\posters\<project-slug>\` with `source-notes.md`, `edit/poster-data.json`, `edit/render.py`, and `edit/qualify.py`, and prints whether the school preset and official logo (`sources/images/<ACRONYM>/logo.*`) already exist.

### Phase 2 — Autonomous Official Research & Asset Collection

1. **Search official Taiwanese university sources** (`search_web` targeting `site:<uni>.edu.tw`, `招生簡章`, `國際專修部` / `International Foundation Program` / `International Admissions` / `學雜費收費標準` / `宿舍收費` / `外國學生獎學金`):
   - **School identity**: Official Traditional Chinese name (checking `臺` vs `台`), Vietnamese standard name, English name, acronym, and exact campus address (street/district/city).
   - **Card 1 — Ngành & Chỉ tiêu**: Exact open departments/colleges for that specific system (`1+4`, Bachelor, Master, etc.), teaching language (`Tiếng Trung` / `Tiếng Anh (EMI)` / `Song ngữ`), and verified quota (only if officially stated).
   - **Card 2 — Điều kiện ghi danh**: Diploma/GPA minimum, language requirement (`TOCFL` / `IELTS` / `TOEFL` or *"Không cần chứng chỉ khi nộp hồ sơ"* for 1+4), financial statement requirement (`USD` / `NTD`), application fee (`NTD`), selection method (document review / interview weights), and mandatory in-program rules (e.g., 720h Mandarin & TOCFL A2/B1 progression for 1+4).
   - **Card 3 — Học phí · KTX · Tạp phí**:
     - Language-year fee per semester (for Hệ 1+4) or special program highlight box (omit `highlight_box` if standard Cử nhân/Thạc sĩ).
     - Semester tuition + miscellaneous fees by college/department group in `NTD`.
     - Official school scholarships (tuition waivers, stipends, TOCFL bonus, top-% merit).
     - On-campus dorm room type & cost per semester (`NTD`).
     - Mandatory fees: pre-NHI medical insurance (`NTD/tháng`), Taiwan NHI (`826 NTD/tháng` standard student rate — verify latest), student safety insurance (`學生平安保險`), computer/internet fee, language lab fee, or key dorm penalty rules.
   - **Card 4 — Timeline tuyển sinh**: Official application period(s), review/interview window if distinct, admission result date(s), and enrollment/semester start month(s) for the requested term(s).
2. **Document every verified figure & official URL in `source-notes.md`**. Never leave placeholder URLs.
3. **Verify official school logo**: If `sources/images/<ACRONYM>/logo.svg` or `logo.png` is missing, locate the official SVG/PNG crest on Wikimedia Commons (`File:<UNI>_logo.svg` / `.png`) or the school's official `.edu.tw` site and save it to `d:\video-ai\sources\images\<ACRONYM>\logo.svg` (or `logo.png`).
4. *(Optional)* **Custom campus illustration**: By default, `shared/taiwan_uni_poster/resources/campus-vignette-clean.png` provides the cohesive flat-editorial Taiwan campus illustration. Only generate a new school-specific vignette into `assets/campus-vignette.png` via `image-generator` if the user explicitly asks for custom campus artwork.

### Phase 3 — Author `edit/poster-data.json`

Read [taiwan-uni-admission-poster.md](templates/taiwan-uni-admission-poster.md) for the complete JSON schema, inline markup tokens (`**orange**`, `==pine==`, `~~muted~~`), and program-specific layout guidelines. Populate `edit/poster-data.json` cleanly with zero placeholders, balanced column density, and crisp Vietnamese phrasing without orphan 1-word lines.

### Phase 4 — Render High-DPI Poster & Run Automated QA

```powershell
python edit/render.py             # or: python -m shared.taiwan_uni_poster render --project "<PROJECT_DIR>" [--aspect auto|4:5|1:1|9:16]
python edit/qualify.py            # or: python -m shared.taiwan_uni_poster qualify --project "<PROJECT_DIR>"
```

- `render.py` runs preflight checks (`audit_poster_data`), builds `edit/poster.html`, auto-calibrates poster height in `seek2mp4`'s offscreen Electron runtime (`shared/seek2mp4_renderer.py`) so Card 4 floats cleanly above the rolling hills, and exports `exports/<project-slug>-<channel>.png` at **2× Retina (`>= 2400px` wide)**.
- `qualify.py` verifies PNG integrity, `>= 2400px` width, `Be Vietnam Pro` & `Noto Sans TC` font loading, zero Simplified Chinese characters, zero card/hero overflow, zero vignette/timeline overlap, zero Card 4/hills overlap, and writes `edit/qa-metrics.json`.
- **Gate**: Fix every `[PREFLIGHT ERROR]` or `[ERR]` before moving to visual QA.

### Phase 5 — Mandatory Visual Inspection, Repair & Delivery

Follow [poster-qualification.md](references/poster-qualification.md):
1. Inspect `exports/<project-slug>-<channel>.png` via `read_file(MediaResolution="high")`.
2. Check Vietnamese diacritic spacing, zero orphan lines, column balance (Card 1+2 vs Card 3), logo crispness, timeline pill fit, vignette clearance, footer legibility, and 100% factual match with `source-notes.md`.
3. If any visual or copy issue is spotted, update `edit/poster-data.json` (or `source-notes.md`), re-run `edit/render.py` + `edit/qualify.py`, and re-inspect via `read_file` until **PASS**.
4. Write `qa-report.md` inside the project directory summarizing verified sources, dimensions, and QA verdict.
5. Stage a copy of the final PNG in the conversation artifact directory if presenting an inline preview, and provide clickable `file:///` links to the exported PNG, `poster-data.json`, `poster.html`, and `source-notes.md`.

## Output Structure

All generated poster projects live inside the gitignored `contents/posters/` directory:

```text
d:\video-ai\contents\posters\<project-slug>\
├── source-notes.md               # Verified facts & official .edu.tw source URLs
├── qa-report.md                  # Final visual + factual QA verdict
├── assets\                       # Circular brand logo, school logo, transparent campus vignette
├── edit\
│   ├── poster-data.json          # Single source of truth (editable declarative JSON)
│   ├── poster.html               # Compiled self-contained HTML/CSS poster
│   ├── render.py                 # Zero-boilerplate render wrapper
│   ├── qualify.py                # Zero-boilerplate QA wrapper
│   ├── render-metrics.json       # Measured DOM geometry & loaded fonts
│   └── qa-metrics.json           # Automated pass/fail QA results
└── exports\
    └── <project-slug>-taiwan-chinese-lab.png   # Final 2x Retina PNG (>= 2400px wide)
```
