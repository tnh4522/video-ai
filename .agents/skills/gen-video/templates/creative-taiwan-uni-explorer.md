# Template: creative/taiwan-uni-explorer

> **Canonical Skill & Shared Engine**: This template is powered by the **`taiwan-uni-explorer`** skill ([`.agents/skills/taiwan-uni-explorer/SKILL.md`](../../taiwan-uni-explorer/SKILL.md)) and the reusable Python/Canvas engine at **`d:\video-ai\shared\taiwan_uni_explorer\`**. Read the skill's references for exact JSON schemas and qualification gates.

## Intent

A polished, multi-platform **"Study-Abroad Chalkboard Magazine"** video template tailored for **Vietnamese students & parents discovering universities and study-abroad paths in Taiwan** (`du học Đài Loan`). It blends a warm green chalkboard editorial aesthetic with an animated **Taiwan city/campus locator map**, a structured **4-card quick-fact spec sheet** (Ranking, Tuition, Scholarships, Top Majors), **autonomous current/upcoming admissions & per-degree scholarship synthesis**, rich visual storytelling across **11 layout modes** (including dedicated **`scholarship_tiers`** and **`admissions_board`** chalkboards) + multi-photo rotations using verified real campus & major photos, and **`Taiwan Chinese Lab`** branding.

Use this template when the user asks for:
- Exploring or reviewing a specific Taiwanese university (*NTU, NCKU, NTHU, NYCU, NCCU, NTNU, NTUT, NTUST, SHU, NSYSU, NCU, NCHU, CCU, MCU, FCU, TMU, ...*).
- Comparing two Taiwanese universities (*NTU vs NCKU*, *NTUST vs NTUT*) or producing thematic Taiwan study-abroad explainers (*Du học Thạc sĩ Đài Loan*, *Săn học bổng MOE / ICDF / INTENSE*, tuition & living budgets).

## Default settings (Multi-Platform)

- **Aspect ratio & Resolution (`--aspect`, `--resolution`, `--duration`)**:
  - **Mandatory Minimum**: All exported MP4s and covers MUST be **FullHD (`1080p`) or higher** (supports `--resolution fullhd|1080p` default, `2k|1440p`, `4k|2160p`; sub-FullHD outputs fail QA).
  - **`9:16` (`>= 1080×1920`, Shorts / TikTok / Reels — default)**: `60–90s` (`75s` default). Single-column stacked chalkboard cards, `x = 92..920` subtitle pill keeping TikTok/Shorts right-rail safe margins.
  - **`16:9` (`>= 1920×1080`, YouTube / Facebook)**: `120–180s` (`150s` default). Spacious two-column magazine spread (left: hero photo(s) / rotating photo reel / takeaway; right: Taiwan locator map, 2×2 spec sheet, comparison cards, 3–4 row breakdowns, animated `cost_chart` bars, or Pros/Cons matrix) with centered bottom subtitles.
  - **Dual-platform rendering**: One `edit/timeline.html` (`?aspect=9:16` / `?aspect=16:9`) renders both via `python edit/render.py full --aspect all`.
- **Frame rate**: `30 fps`.
- **Language**: Vietnamese (`vi`) narration & copy paired with authentic **100% Traditional Chinese (`繁體中文`)** school & city names (e.g., `國立臺灣師範大學 · NTNU`).
- **Narration**: Warm senior-mentor tone via **VieNeu-TTS** (`shared.tts_vieneu`, `48 kHz`, default `"Hải Đăng"`), `--speed 1.10`.
  - `shared/tts_vieneu.py` automatically normalizes 55+ Taiwanese university, scholarship & admissions acronyms (`NTU`, `NTNU`, `NCCU`, `NTHU`, `NYCU`, `NTUT`, `NTUST`, `NCKU`, `SHU`, `MCU`, `QS`, `THE`, `MOE`, `MOFA`, `ICDF`, `TaiwanICDF`, `NSTC`, `TIGP`, `INTENSE`, `OIA`, `OGA`, `EMI`, `MTC`, `GPA`, `ARC`, `TOCFL`, `IELTS`, `TOEFL iBT`, `TOEIC`, `CEFR`, `TA`, `RA`, `IMBA`, `GMBA`, `Taipei Tech`, `Taiwan Tech`, `YouBike`, `UBike`). Wrap ambiguous lowercase English words (`<en>chip</en>`, `<en>lab</en>`, `<en>mic</en>`) in `<en>...</en>` inside spoken `vo` while keeping clean display text in `captions` and UI.
- **Export**: `exports/<project-slug>.mp4` (H.264 via `seek2mp4` Direct NVENC/QuickSync/AMF or `libx264`, `yuv420p` + AAC `48 kHz`, `192 kbps`, `+faststart`) + `exports/<project-slug>-cover.jpg` (`1:1` center-crop grid-safe on `9:16`).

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

## Mandatory Modules & 11 Scene Modes

1. **Module 0 — Official University Crest(s) / Custom Vector Crest**:
   - Displays the school's `logo.png`/`logo.svg` (trimmed & circle-clipped cleanly inside an ivory `#faf7e9` badge with `#e8c670` gold ring in Acts 1 & 2 across both `9:16` and `16:9`, supporting `logo2` / `university2` side-by-side for comparisons or auto-generated SVG `custom_crest` for thematic guides).
2. **Module 1 — Smart Taiwan Locator Map (`coastline.js` + `taiwan_data.json`)**:
   - Renders the 61-point Natural Earth Taiwan coastline with coastal halo, automatic city label decluttering across 11 cities (`臺北`, `新北`, `基隆`, `桃園`, `新竹`, `臺中`, `彰化`, `嘉義`, `臺南`, `高雄`, `花蓮`), **30 pre-configured university coordinates** (including `CMU`, `STUST`), multi-pin callout badges with **automatic tag-box collision avoidance + dashed gold inter-city connector arcs**, and animated gold pulse rings.
3. **Module 2 — 4-Tile Quick-Fact Spec Sheet (`mode: "spec"`)**:
   - **Xếp hạng**, **Học phí tham khảo**, **Học bổng**, **Ngành mũi nhọn** — sequential reveal with smooth highlight transition (`active_fact: [a, b]` / `active_fact_mid`) and photo caption overlay in Act 2 across both `9:16` and `16:9`.
4. **Module 3 — High-Variety Visual Storytelling & Multi-Photo Rotation (`shots: [...]`) Across Acts 3–5**:
   Any photo-bearing mode supports `fx` / `fy` focal framing (`0.0–1.0`), `contain: true`, `shot: "key"` or **`shots: ["key1", "key2", ...]`** (rotating smoothly every `3–5s` with `0.35s` cross-dissolve, alternating Ken Burns zoom/pan centered on `(fx, fy)`, and live merged credit sync including `shot + shot2` dual-photo splits):
   - `opener`: Hero photo (or 2-photo split hook) + crest(s) + title overlay + Taiwan Locator Map.
   - `feature`: Hero photo(s) (`cover` with smart `fx`/`fy`, or `contain` for charts/posters) + label + auto-wrapping gold serif callout + wrapped note.
   - `split_photos`: Side-by-side dual photos (`shot` + `shot2`) with dynamic-width badge pills + dual photo labels + deduplicated dual credits + unified takeaway.
   - `split_cards`: Context photo(s) + 2 side-by-side comparison cards (e.g., *MOE vs ICDF*, *EMI vs Mandarin*, *Dorm vs Off-campus*).
   - `bullets`: Context photo(s) + structured 3–4 row staggered breakdown card (auto-sized so multi-line details never clip).
   - `cost_chart`: Context photo(s) + animated horizontal chalkboard bar chart (`TWD/tháng` or tuition comparison + total summary bar, keeping item `note` sub-labels visible cleanly even on 4–5 row charts).
   - **`scholarship_tiers`**: Context photo(s) + structured **per-degree/track scholarship board** (`CỬ NHÂN` / `THẠC SĨ` / `TIẾN SĨ` / `ĐẶC BIỆT-CHÍNH PHỦ`) displaying color-coded level pills, tuition waivers, monthly stipend highlights (`TWD/tháng`), renewal rules, and academic-year badge (automatically falls back to `config.scholarships`).
   - **`admissions_board`**: Context photo(s) + structured **current/upcoming admissions board** displaying the target Academic Year pill (`TUYỂN SINH 2026–2027 · 115 AY`), **Fall (`秋季班`) vs Spring (`春季班`) intake windows & degree scope**, **Instruction Language tracks (`Tiếng Trung / TOCFL` vs `EMI / IELTS-TOEFL`)**, core application documents, and official OIA portal (automatically falls back to `config.admissions`).
   - `verdict_matrix`: Compact photo(s) + auto-fit Mint `"PHÙ HỢP KHI"` vs Coral `"CẦN CÂN NHẮC"` 2-column matrix + wrapping Gold decision strip.
   - `closing`: Progressive Act 6 (`variant: "summary"` hero verdict card -> `variant: "cta"` centered `176×176` `Taiwan Chinese Lab` logo + pulsing CTA pill).

---

## Mandatory Autonomous Research & Synthesis (Current / Upcoming Cycle)

Before writing `script.md` or `edit/scenes.json`, the AI agent MUST query official university `.edu.tw` OIA/OGA portals (`search_web` + `browser` subagent) and Taiwan government portals (`studyintaiwan.org`, `taiwanscholarship.moe.gov.tw`, `icdf.org.tw`, `intense.edu.tw`) following [`admissions-and-scholarships-guide.md`](../../taiwan-uni-explorer/references/admissions-and-scholarships-guide.md), and synthesize all 5 verified dimensions into `source-notes.md` and `edit/config.json`:
1. **Chi tiết học bổng theo từng hệ**: Cử nhân (`學士`), Thạc sĩ (`碩士`), Tiến sĩ (`博士`), và hệ đặc biệt nếu có (`1+4`, `INTENSE / 新型專班`, Hoa ngữ `HES`) — tách rõ Học bổng Trường (loại/hạng, miễn học phí, trợ cấp `TWD/tháng`, thời hạn, điều kiện gia hạn GPA) vs Học bổng Chính phủ (`MOE`, `TaiwanICDF` chỉ khi ngành có liên kết, `NSTC/TIGP`, `TA/RA`).
2. **Ngành học & Viện/Khoa tiêu biểu**: Tên viện/khoa thực tế, ngành mũi nhọn, bậc đào tạo và ngôn ngữ giảng tương ứng.
3. **Kỳ nhập học (`秋季班` Kỳ Thu tháng 9 vs `春季班` Kỳ Xuân tháng 2)**: Ghi rõ bậc nào mở Kỳ Thu, bậc nào mở Kỳ Xuân, số đợt nộp hồ sơ (`Đợt 1 / Đợt 2`).
4. **Ngôn ngữ giảng dạy & chuẩn đầu vào**: Tỷ lệ / phạm vi **Hệ tiếng Trung (`全中文`)** vs **Hệ tiếng Anh (`EMI / 全英語`)** vs **Song ngữ**, cùng mốc chứng chỉ (`TOCFL A2–C1`, `IELTS` / `TOEFL iBT` / `TOEIC`).
5. **Thông tin tuyển sinh hiện tại hoặc tương lai (`ROC_AY = năm - 1911`)**: Mốc mở–đóng đơn của kỳ hiện tại / kế tiếp (nếu kỳ tương lai chưa công bố chính thức, ghi rõ tham khảo kỳ gần nhất + cảnh báo đối chiếu cổng OIA, **tuyệt đối không bịa ngày**), lệ phí, hồ sơ cốt lõi và cổng OIA `.edu.tw` chính thức.

---

## Mandatory Local Image Audit & Browser Collection

Before running `prepare_project_assets`, verify `D:\video-ai\sources\images\<UNI>\` via `audit_source_collection(..., required_majors=[...])`:
1. Confirm official university logo exists (`logo.png`/`logo.svg`) and `>= 10` high-res photos (`width >= 600px`, `height >= 340px`).
2. Confirm **every flagship major listed in the Spec Sheet has at least one verified photo from that university** (`uncovered_majors: []`) showing students studying, researching, or building in that field.
3. If the logo is missing, `< 10` suitable photos exist locally, or `uncovered_majors` is non-empty, launch the `browser` subagent to collect from official `.edu.tw` / Wikimedia Commons / Study in Taiwan sources and update `index.json` (`filename`, `subject`, `source`, `image`, `credit`, `rights`, `width`, `height`), then visually verify with `read_file`.

---

## Autonomous Production Commands (Zero Boilerplate)

```powershell
# 1. Scaffold thin project inside contents/[<series-slug>/]<project-slug>/ (also creates 5-part source-notes.md & admissions/scholarships config)
# Add --university2 <ACRONYM2> for dual-university comparison videos; --resolution 1080p|2k|4k (FullHD minimum)
python -m shared.taiwan_uni_explorer.scaffold --project "<slug>" --series "<series-name>" --university "<ACRONYM>" --aspect 9:16 --resolution 1080p --duration 75 --majors "Ngành 1,Ngành 2,Ngành 3" --intake "2026–2027 · 115 AY"

# 2. Write source-notes.md, script.md, storyboard.csv, edit/config.json, edit/shot-list.json, edit/scenes.json
# 3. Bundle assets, run preflight storyboard audit & synthesize 48 kHz audio + IPA pronunciation audit
python edit/prepare_assets.py
python edit/build_audio.py

# 4. Preview & inspect edit/_preview_checks/sheet.jpg + cover-grid.jpg before full render
python edit/render.py preview            # add --aspect 16:9 or --aspect all, --resolution 1080p|2k|4k
python edit/render.py full               # renders FullHD+ MP4 + cover + registers in contents/video-list
python edit/qualify.py                   # decodes MP4, verifies FullHD+, generates export-frames.jpg, cover-grid.jpg, _qa_audio/*.wav & qa-metrics.json
```

Finish by inspecting `edit/export-frames.jpg`, `edit/cover-grid.jpg`, `edit/tts-audit.json`, `edit/qa-metrics.json` (`auto_checks_passed: true`), and `edit/_qa_audio/*.wav`, writing `qa-report.md`, and running `python d:\video-ai\shared\series_catalog.py sync`.

## Deliverables

`source-notes.md`, `creative-brief.md`, `script.md`, `storyboard.csv`, `sfx-cue-sheet.md`, `captions.srt`, `edit/` (`config.json`, `shot-list.json`, `scenes.json`, `prepare_assets.py`, `build_audio.py`, `timeline.html`, `render.py`, `qualify.py`, `audio-timing.json`, `timing-data.js`, `tts-audit.json`, `qa-metrics.json`), `exports/<project-slug>.mp4`, `exports/<project-slug>-cover.jpg`, and `qa-report.md`.
