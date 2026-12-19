# Template: creative/taiwan-uni-explorer

> **Canonical Skill & Shared Engine**: This template is powered by the **`taiwan-uni-explorer`** skill ([`.agents/skills/taiwan-uni-explorer/SKILL.md`](../../taiwan-uni-explorer/SKILL.md)) and the reusable Python/Canvas engine at **`d:\video-ai\shared\taiwan_uni_explorer\`**. Read the skill's references for exact JSON schemas and qualification gates.

## Intent

A polished, multi-platform **"Study-Abroad Chalkboard Magazine"** video template tailored for **Vietnamese students & parents discovering universities and study-abroad paths in Taiwan** (`du học Đài Loan`). It blends a warm green chalkboard editorial aesthetic with an animated **Taiwan city/campus locator map**, a structured **4-card quick-fact spec sheet** (Ranking, Tuition, Scholarships, Top Majors), rich visual storytelling across 8 layout modes using verified real campus & major photos, and **`Taiwan Chinese Lab`** branding.

Use this template when the user asks for:
- Exploring or reviewing a specific Taiwanese university (*NTU, NCKU, NTHU, NYCU, NCCU, NTNU, NTUT, NTUST, NSYSU, NCU, ...*).
- Comparing Taiwanese universities or producing thematic Taiwan study-abroad explainers (*Du học Thạc sĩ Đài Loan*, *Săn học bổng MOE / ICDF / INTENSE*, tuition & living budgets).

## Default settings (Multi-Platform)

- **Aspect ratio & Duration (`--aspect`, `--duration`)**:
  - **`9:16` (`1080×1920`, Shorts / TikTok / Reels — default)**: `60–90s` (`75s` default). Single-column stacked chalkboard cards, `x = 92..920` subtitle pill keeping TikTok/Shorts right-rail safe margins.
  - **`16:9` (`1920×1080`, YouTube / Facebook)**: `120–180s` (`150s` default). Spacious two-column magazine spread (left: hero photo(s) / context photo + takeaway; right: Taiwan locator map, 2×2 spec sheet, comparison cards, 3-row breakdowns, or Pros/Cons matrix) with centered bottom subtitles.
  - **Dual-platform rendering**: One `edit/timeline.html` (`?aspect=9:16` / `?aspect=16:9`) renders both via `python edit/render.py full --aspect all`.
- **Frame rate**: `30 fps`.
- **Language**: Vietnamese (`vi`) narration & copy paired with authentic **100% Traditional Chinese (`繁體中文`)** school & city names (e.g., `國立臺灣師範大學 · NTNU`).
- **Narration**: Warm senior-mentor tone via **VieNeu-TTS** (`shared.tts_vieneu`, `48 kHz`, default `"Hải Đăng"`), `--speed 1.10`.
  - `shared/tts_vieneu.py` automatically normalizes Taiwanese university & scholarship acronyms (`NTU`, `NTNU`, `NCCU`, `NTHU`, `NYCU`, `NTUT`, `NTUST`, `NCKU`, `QS`, `THE`, `MOE`, `ICDF`, `EMI`, `MTC`, `GPA`, `ARC`, `TOCFL`, `IELTS`, `YouBike`, `UBike`). Wrap ambiguous lowercase English words (`<en>chip</en>`, `<en>lab</en>`, `<en>mic</en>`) in `<en>...</en>` inside spoken `vo` while keeping clean display text in `captions` and UI.
- **Export**: `exports/<project-slug>.mp4` (H.264 `libx264`, CRF 18, `bt709`, `yuv420p` + AAC `48 kHz`, `192 kbps`, `+faststart`) + `exports/<project-slug>-cover.jpg` (`1:1` center-crop grid-safe on `9:16`).

---

## Art Direction & Offline Typography

- **Framed Green Slate Canvas**:
  - Walnut-teak wooden bevel (`#755336` outer / `#94714c` inner bevel) around radial matte slate (`#2b4837 -> #1a3227 -> #102219`) with faint architectural grid lines and deterministic slate grain.
- **Palette Tokens**:
  - Chalk White `#eff1e2` · Muted Slate `#b6c8bb` · Mustard-Gold `#e8c670` · Mint-Green `#acd8ae` · Sky-Blue `#aad0da` · Coral-Red `#f3a38d`.
- **Offline-Safe Fonts** (bundled automatically by `shared.taiwan_uni_explorer.prepare_project_assets`):
  - **Serif Headlines & Key Figures**: `Editorial` (`edit/fonts/SourceSerif4.ttf` — full Vietnamese diacritics).
  - **UI & Subtitles**: `'Segoe UI', 'Microsoft JhengHei', sans-serif`.
  - **Traditional Chinese**: `'Microsoft JhengHei', 'DFKai-SB', sans-serif`.
- **Channel Branding (`Taiwan Chinese Lab`)**:
  - `shared.taiwan_uni_explorer.assets.build_brand_logo_uri()` clips `D:\video-ai\channel\taiwan-chinese-lab\Taiwan Chinese Lab Logo.png` to an anti-aliased circle (`r = 47%`) as `window.BRAND_LOGO_URI` — placed at top-left header and centered `176×176px` in Act 6.

---

## Mandatory Modules & 8 Scene Modes

1. **Module 0 — Official University Crest / Custom Vector Crest**:
   - Displays the school's `logo.png`/`logo.svg` inside an ivory `#faf7e9` badge with `#e8c670` gold ring in Acts 1 & 2 (or auto-generates a crisp vector SVG crest from `config.custom_crest` for thematic guides).
2. **Module 1 — Smart Taiwan Locator Map (`coastline.js` + `taiwan_data.json`)**:
   - Renders the 61-point Natural Earth Taiwan coastline with coastal halo, smart city label decluttering (auto-hides `新北` when targeting Taipei metro to prevent overlap), single-pin or multi-pin campus drops, and animated gold pulse rings.
3. **Module 2 — 4-Tile Quick-Fact Spec Sheet (`mode: "spec"`)**:
   - **Xếp hạng**, **Học phí tham khảo**, **Học bổng**, **Ngành mũi nhọn** — sequential reveal synced with context photo strip.
4. **Module 3 — High-Variety Visual Storytelling Across Acts 3–5**:
   Mix these declarative `mode` layouts in `edit/scenes.json` instead of repeating identical slides:
   - `opener`: Hero photo or 2-photo split hook + crest + title overlay + Taiwan Locator Map.
   - `feature`: Hero photo (`cover` with smart `fy`, or `contain` for charts/posters) + caption + gold serif callout + wrapped note.
   - `split_photos`: Side-by-side dual photos (`shot` + `shot2`) with badge overlays + unified takeaway.
   - `split_cards`: Context photo + 2 side-by-side comparison cards (e.g., *MOE vs ICDF*, *EMI vs Mandarin*, *Dorm vs Off-campus*).
   - `bullets`: Context photo + structured 3-row breakdown card (e.g., *Admission Docs*, *Lab Pressure*, *Part-time Work / ARC*).
   - `verdict_matrix`: Compact photo + Mint `"PHÙ HỢP KHI"` vs Coral `"CẦN CÂN NHẮC"` 2-column matrix + Gold decision strip.
   - `closing`: Campus photo + centered `176×176` `Taiwan Chinese Lab` logo + subtle pulsing CTA pill.

---

## Mandatory Local Image Audit & Browser Collection

Before running `prepare_project_assets`, verify `D:\video-ai\sources\images\<UNI>\` via `audit_source_collection`:
1. Confirm official university logo exists (`logo.png`/`logo.svg`) and `>= 10` high-res photos (`width >= 600px`).
2. Confirm **every flagship major listed in the Spec Sheet has at least one verified photo from that university** showing students studying, researching, or building in that field.
3. If the logo is missing, `< 10` suitable photos exist locally, or any listed major lacks a verified photo, launch the `browser` subagent to collect from official `.edu.tw` / Wikimedia Commons / Study in Taiwan sources and update `index.json` (`filename`, `subject`, `source`, `image`, `credit`, `rights`, `width`, `height`), then visually verify with `read_file`.

---

## Autonomous Production Commands (Zero Boilerplate)

```powershell
# 1. Scaffold thin project inside contents/[<series-slug>/]<project-slug>/
python -m shared.taiwan_uni_explorer.scaffold --project "<slug>" --series "<series-name>" --university "<ACRONYM>" --aspect 9:16 --duration 75

# 2. Write source-notes.md, script.md, storyboard.csv, edit/config.json, edit/shot-list.json, edit/scenes.json
# 3. Bundle assets & synthesize 48 kHz audio + IPA pronunciation audit
python edit/prepare_assets.py
python edit/build_audio.py

# 4. Preview & inspect edit/_preview_checks/sheet.jpg + cover-grid.jpg before full render
python edit/render.py preview            # add --aspect 16:9 or --aspect all for landscape
python edit/render.py full               # renders MP4 + cover + registers in contents/video-list
python edit/qualify.py                   # decodes MP4, generates export-frames.jpg, cover-grid.jpg, _qa_audio/*.wav & qa-metrics.json
```

Finish by inspecting `edit/export-frames.jpg`, `edit/cover-grid.jpg`, `edit/tts-audit.json`, `edit/_qa_audio/*.wav`, writing `qa-report.md`, and running `python d:\video-ai\shared\series_catalog.py sync`.

## Deliverables

`source-notes.md`, `creative-brief.md`, `script.md`, `storyboard.csv`, `sfx-cue-sheet.md`, `captions.srt`, `edit/` (`config.json`, `shot-list.json`, `scenes.json`, `prepare_assets.py`, `build_audio.py`, `timeline.html`, `render.py`, `qualify.py`, `audio-timing.json`, `timing-data.js`, `tts-audit.json`, `qa-metrics.json`), `exports/<project-slug>.mp4`, `exports/<project-slug>-cover.jpg`, and `qa-report.md`.
