# Template: creative/taiwan-uni-explorer

## Intent

A polished, multi-platform **"Study-Abroad Magazine" university explorer** tailored for **Vietnamese students & parents discovering universities in Taiwan** (`du học Đài Loan`). It blends a warm, sunlit editorial magazine aesthetic with an interactive **Taiwan city/campus locator map**, a structured **4-card quick-fact spec sheet** (Ranking, Tuition, Scholarships, Top Majors), campus & student-life storytelling, and **`Taiwan Chinese Lab`** channel branding.

This template is **100% self-contained and multi-platform native**: from a university name or URL, an agent can research verified facts, write a tailored script, synthesize 48 kHz narration + warm acoustic-editorial underscore, and render either a **vertical `9:16` short (`60–90s`)** for TikTok / Reels / Shorts, a **horizontal `16:9` deep-dive (`120–180s`)** for YouTube / Facebook, or both from the same project folder.

Use this template when the user asks for:
- Exploring or reviewing a specific Taiwanese university (*Khám phá Đại học Quốc lập Đài Loan NTU*, *Review ĐH Thành Công NCKU*, *ĐH Thanh Hoa NTHU*, *ĐH Dương Minh Giao Thông NYCU*, *ĐH Chính Trị NCCU*, *ĐH Khoa học Kỹ thuật Đài Loan NTUST*, etc.).
- Comparing Taiwanese universities, tuition, scholarships, or campus life for Vietnamese international students.

## Default settings (Multi-Platform)

- **Aspect ratio & Duration (`--aspect`, `--duration`)**:
  - **`9:16` (`1080×1920`, Shorts / TikTok / Reels — default)**: `60–90 seconds` (`75s` default). Fast-paced, punchy highlights, stacked vertical magazine cards.
  - **`16:9` (`1920×1080`, YouTube / Facebook)**: `120–180 seconds` (`150s` default). Expanded commentary on admission criteria, dorms, living costs, and neighborhood life using a spacious two-column magazine spread (left: map / campus illustration; right: spec cards & highlights).
  - *Multi-platform tip*: If the user requests both vertical and horizontal outputs in one project, share `source-notes.md` and `assets/` while building separate `edit/build_audio_9x16.py` + `exports/final-9x16.mp4` and `edit/build_audio_16x9.py` + `exports/final-16x9.mp4` (or parameterize `ASPECT` in `timeline.html` & `render.py`).
- **Frame rate**: `30 fps`.
- **Language**: Vietnamese (`vi`) primary narration & copy, displaying the university's official **Traditional Chinese name (`繁體中文`) + English acronym** (e.g., `國立臺灣大學 · NTU`) as authentic magazine metadata.
- **Narration**: Warm, trustworthy senior-mentor / study-abroad guide tone via local **VieNeu-TTS** (`shared.tts_vieneu`, `48 kHz`, default preset `"Hải Đăng"` or `"Trúc Ly"`), `--speed 1.10`.
  - **English Acronyms & Loanwords**: Keep acronyms like `NTU`, `NCKU`, `QS`, `THE`, `TOEIC`, `IELTS`, `TOCFL`, `MRT`, `EMI`, `Lab` pronounced naturally in English (`shared.tts_vieneu` handles ALL-CAPS automatically; wrap mixed-case English words like `<en>campus</en>`, `<en>review</en>` in `<en>...</en>` inside spoken `vo` while keeping clean display text in `captions` and UI).
- **Captions**: Synchronized clean editorial subtitles **ON** (`y ≈ 1510–1635px` on `9:16`; `y ≈ 940–1025px` on `16:9`), automatically suppressed on full-screen spec-table reveals if redundant.
- **Export**: MP4, H.264 (`libx264`, CRF 18, `yuv420p`) + AAC stereo audio (`48 kHz`, `192 kbps`, `+faststart`).

---

## Art Direction — Green Chalkboard Magazine & `Taiwan Chinese Lab` Identity

### 1. Color Palette (Green Chalkboard Base Matching `zh-tw-chalkboard-lesson`)

- **Framed Green Slate Background (`#263D2E` -> `#0F1913`)**:
  - Beveled wooden frame (`18px` on `9:16`, `20px` on `16:9`): `#6B4726` walnut-teak wood + `2px solid #8A5E36` inner highlight + `inset 0 0 28px rgba(0, 0, 0, 0.65)` drop shadow.
  - Matte green chalkboard surface: `radial-gradient(ellipse at 50% 42%, #263D2E 0%, #192B20 62%, #0F1913 100%)` with subtle static SVG `feTurbulence` slate grain (`opacity: 0.055`) and faint `1px` architectural grid hairlines (`rgba(220, 229, 220, 0.04)`).
- **Card & Surface Layers (Dark-Emerald Chalk Glass)**:
  - Primary spec & info card fill: `rgba(13, 27, 19, 0.78)` with `1.5px solid rgba(212, 185, 81, 0.28)` border and soft shadow (`0 14px 36px rgba(0, 0, 0, 0.42)`).
  - Elevated / highlighted card: `rgba(31, 61, 44, 0.88)` with `#D4B951` gold or `#82BD92` mint accent border.
- **High-Contrast Chalk & Editorial Accents**:
  - **Chalk White (`#DCE5DC` / `#F2F6F2`)**: Primary headlines, university names, body copy, and subtitles.
  - **Mustard-Gold / Amber (`#D4B951` / `#E89B3C`)**: Taiwan map pin, scholarship badges, ranking medals, key figures, and section kickers.
  - **Mint-Green Chalk (`#82BD92`)**: Positive pros, campus strengths, and Taiwan landmass highlight (`#2E6B52` fill with `#82BD92` crisp `2px` coastline stroke).
  - **Sky-Blue Chalk (`#6FA4C4`)**: Transit/MRT tags, coastal water tint (`rgba(111, 164, 196, 0.14)`), and language/admission badges.
  - **Coral-Red Chalk (`#DF7370`)**: Honest caveats, trade-offs, and attention callouts.
  - **Muted Slate Text (`#A9B8AD`)**: Secondary metadata and axis labels.

### 2. Typography

- **University Titles & Magazine Section Headers**: Editorial Serif (`'Playfair Display'`, `'Noto Serif'`, `'Cormorant Garamond'`, `serif`) Bold in `#DCE5DC` / `#D4B951`.
- **Traditional Chinese School Name & City Tags**: `'DFKai-SB'` / `'Microsoft JhengHei'` / `'Noto Sans TC'` (100% Traditional Chinese `繁體字`, e.g., `國立成功大學 · 臺南`).
- **UI Cards, Numbers & Subtitles**: `'Be Vietnam Pro'`, `'Inter'`, `'Segoe UI'`, `sans-serif`.

### 3. Mandatory Channel Branding (`Taiwan Chinese Lab`)

- **Official Logo File**: `D:\video-ai\channel\taiwan-chinese-lab\Taiwan Chinese Lab Logo.png` (`1254×1254` RGB emblem with `#FCF7EA` cream outer corners and dark-green brush circle at `46.4%` radius).
- **Circular Clip Rule (Critical)**: Because the source PNG has `#FCF7EA` cream corners outside the green brush ring, **always mask/clip it to a circle (`r = 47%` of width)** via `PIL.Image` and embed as Base64 Data URI in `edit/brand-logo.js` (`window.BRAND_LOGO_URI`) so no square cream corners ever appear on the dark green chalkboard!
- **Persistent Header**:
  - On `9:16` (`1080×1920`): `74×74px` circular emblem at `x = 64px, y = 76px` with `1.5px solid rgba(212, 185, 81, 0.35)` rim + lockup **`Taiwan Chinese Lab`** (`24px` Bold `#DCE5DC`) / **`Khám phá Đại học Đài Loan`** (`18px` Medium `#A9B8AD`).
  - On `16:9` (`1920×1080`): `76×76px` circular emblem at `x = 72px, y = 44px` + lockup beside it.
- **Closing End-Card**: Center a crisp `176×176px` circular emblem on the green chalkboard backdrop alongside the takeaway & comment prompt.

---

## Mandatory Visual Modules (Required in Every Episode)

Every video created with `creative/taiwan-uni-explorer` **must** include these core modules:

### Module 0 — Official University Logo Badge (Mandatory)
- Every episode **must** display the target university's authentic official emblem/logo (`logo.png` / `logo.svg` / `logo.webp` stored inside `D:\video-ai\sources\images\{tên trường đại học}\`):
  - **Clean background framing**: Place the university logo inside a crisp circular or rounded-square ivory/white badge (`#FFFFFF` or `#FCF7EA`, `padding: 10px`, subtle `2px solid #D4B951` ring) so even dark/transparent or white-backed official crests look sharp on the green chalkboard.
  - **Placements**:
    - **Act 1 Hook / Title Card**: Display the university logo prominently beside/above the school's Vietnamese + Traditional Chinese title (`國立臺灣大學 · NTU`) as the school's official crest.
    - **Act 2 Quick-Fact Spec Sheet**: Display a compact `64×64px` school crest badge in the corner of the 4-tile Spec Sheet header.

### Module 1 — Taiwan City & Campus Locator Map (SVG)
- Clean vector silhouette of Taiwan (`#2E6B52` emerald island with `#82BD92` crisp `2px` coastline over subtle `rgba(111, 164, 196, 0.14)` coastal halo on the green chalkboard) showing major city nodes (`臺北 Đài Bắc`, `新北 Tân Bắc`, `桃園 Đào Viên`, `新竹 Tân Trúc`, `臺中 Đài Trung`, `臺南 Đài Nam`, `高雄 Cao Hùng`, `花蓮 Hoa Liên`).
- Animated `#D4B951` / `#E89B3C` amber-gold teardrop pin drops onto the target university's city with concentric pulse rings + a crisp transit/context tag (e.g., *"Quận Đại An, Đài Bắc · Cạnh ga MRT Công Quán"*).

### Module 2 — Quick-Fact Specification Card (Bảng Thẻ Thông Số Nhanh)
A 4-tile editorial grid (2×2 on `9:16`; 4-column or 2×2 right-column panel on `16:9`) appearing cleanly in Act 2:
1. **Xếp hạng (Ranking)**: Verified QS / THE / domestic ranking or tier (e.g., *Top 1 Đài Loan · #68 QS World*).
2. **Học phí tham khảo (Tuition)**: Verified range per semester in `NTD` + approx `VND` (e.g., *~50.000–62.000 NTD/kỳ (~40–50 triệu VNĐ)*).
3. **Học bổng (Scholarships)**: Key options (*Học bổng Chính phủ MOE / ICDF / Miễn học phí + Trợ cấp trường*).
4. **Ngành mũi nhọn (Top Majors)**: 2–4 flagship faculties (*Bán dẫn, AI, Y khoa, Quản trị, Truyền thông...*).

### Module 3 — Visual-First Campus & Student-Life Photo Sequences (`sources/images/`)
- Prioritize **rich, continuous visual storytelling** using as many verified real photos as possible from **`D:\video-ai\sources\images\{tên trường đại học}\`** inside chalkboard-framed photo cards (`border-radius: 24px`, `1.5px solid rgba(212, 185, 81, 0.35)` border, subtle shadow):
  - **Dynamic Multi-Photo Rotation (`3–5s` per photo)**: Rotate through multiple distinct photos within each Act (smooth `350ms` cross-dissolve + alternating slow Ken Burns zoom/pan `1.0 -> 1.07`) so every narrative beat has a fresh visual rather than holding one static image for 20 seconds.
  - **Multi-Photo Layouts**: On `9:16`, use full-width hero photo frames or 2-photo split stacks; on `16:9`, pair a large hero photo on the left with a 2-photo or 3-photo detail strip on the right.
  - Cover all dimensions: **Cảnh quan & Cổng trường**, **Học thuật & Phòng Lab / Thư viện**, **Ký túc xá & Ẩm thực / Đời sống quanh trường**, **Giao thông MRT / Xe đạp & Hoạt động sinh viên**.

---

## Mandatory Local Image Source & High-Volume Autonomous Browser Fetcher

Before building `edit/timeline.html` or rendering any video frames, the agent **must** collect **as many relevant, high-resolution photos of flagship majors, campus, and the neighborhood as possible** into **`D:\video-ai\sources\images\{tên trường đại học}\`**:

1. **Local Folder Lookup (Logo, Campus Photos & Flagship Majors)**:
   - For each university in the episode, confirm the 2–4 majors listed on its Top Majors card from official sources. Inspect the local collection for at least one distinct photo per listed major showing what students study, make, or practise at that university. Verify the subject and university against the source page or caption. A general campus view counts toward the campus collection only.
   - Search `D:\video-ai\sources\images\{tên trường đại học}\` (matching the university's acronym such as `NTU`, `NCKU`, `NTHU`, `NYCU`, `NCCU`, `NTUST`, or Vietnamese/slug name under `D:\video-ai\sources\images\`, case-insensitive) for:
     - **Official University Logo** (`logo.png`, `logo.svg`, `logo.webp`, `logo.jpg`, or filename containing `logo` / `emblem` / `seal`).
     - **Campus & Student-Life Photos** (`.jpg`, `.jpeg`, `.png`, `.webp`).
2. **High-Volume Autonomous Browser Collection (`Mandatory Logo + Target 10–18+ distinct photos`)**:
   - Trigger collection if the official logo is missing, the folder has fewer than 10 suitable photos, or **any listed major lacks a verified photo**, even when the folder already has 18+ images. Reuse verified local assets and download the missing assets into `D:\video-ai\sources\images\{tên trường đại học}\`.
   - Launch the `browser` subagent to collect the missing assets:
     - **Flagship-major photos**: For each uncovered major, search the university's department, teaching facility, lab, or student exhibition pages using the school and program names in Traditional Chinese or English. Download a photo that illustrates the specific field, such as wafer inspection for semiconductors, a teaching simulation for medicine, or a student newsroom for journalism. Record the major, local filename, source page URL, and any required credit in `source-notes.md` so the photo can be verified and reused. If sources yield no suitable photo for a major, record the gap in `qa-report.md` and use a labelled text card for that beat.
     - **Mandatory University Logo (`logo.png` / `logo.svg`)**: Download the official high-res crest/logo from the university's official `.edu.tw` website (header/brand guidelines/CIS page) or `Wikimedia Commons` (`File:..._logo.svg` / `seal.svg`, rendered/saved as clean transparent PNG or SVG) into `D:\video-ai\sources\images\{tên trường đại học}\logo.png` (or `.svg`).
     - **Priority photo sources**: (1) Official university website / campus tour, gallery, OIA international student pages (`*.edu.tw`), (2) `Wikimedia Commons` (`commons.wikimedia.org` university category & sub-categories for buildings, libraries, dorms), (3) `Study in Taiwan` (`studyintaiwan.org`), (4) Taiwan tourism / reputable campus photo blogs & MRT/neighborhood views.
     - **Maximize visual variety across all 6 Acts**:
       1. Main gate, palm/tree boulevards, iconic clock tower / landmark buildings.
       2. Flagship-major activities, libraries, lecture halls, international student center.
       3. Dormitories, campus cafeteria, sports complex, lakes/gardens.
       4. Surrounding neighborhood: nearest MRT station, UBike/campus bikes, nearby night market / student street food.
     - **Post-download verification**: Move/copy all downloaded files into `D:\video-ai\sources\images\{tên trường đại học}\` with clean descriptive filenames, deduplicating identical images and rejecting tiny thumbnails (`< 600px` wide for campus photos) or stock-watermarked images.
   - **Fallback Gate (Only When Browser Is Blocked)**: Only if the browser hits a CAPTCHA/anti-bot wall across sources, pause and provide the user with suggested URLs/search queries to save the university logo and images into `D:\video-ai\sources\images\{tên trường đại học}\`.
3. **Visual Inspection & Beat-by-Beat Mapping**:
   - Visually inspect the university logo and every image in `D:\video-ai\sources\images\{tên trường đại học}\` (`read_file`) to confirm it belongs to the target university (skip any mismatched-school images) and tag what each photo depicts.
   - Map **every sub-beat (`3–5s`)** across Acts 1, 3, 4, 5, and 6 to a distinct verified photo (`object-fit: cover` with smart focal crop for campus photos, or `object-fit: contain` on a dark-emerald pad for charts/infographics) so the video stays visually rich from start to finish.
   - Encode the university logo (`window.UNI_LOGO_URI`) and all selected campus photos (`window.CAMPUS_PHOTOS = [...]`) into `edit/campus-photos.js` as Base64 Data URIs and wait for `img.decode()` inside `window.waitAssetsReady()`.

---

## Responsive Coordinate Blueprint (`9:16` vs `16:9`)

### Layout A — `9:16` Vertical (`1080×1920`)
- **Top Brand Header**: `y = 76–155px` (`x = 64–620px`, clear of top platform status bar).
- **Section Eyebrow + Headline**: `y = 185–375px` (`padding: 0 72px`).
- **Primary Visual Stage (Map / 4-Card Spec Grid / Campus Frame)**: `y = 400–1420px` (`x = 64..1016px`, width `952px`).
- **Synchronized Subtitle Zone**: `y = 1485–1635px` (`padding: 0 100px`, safe above TikTok/Reels/Shorts bottom UI `y > 1680px` and right rail `x > 940px`).

### Layout B — `16:9` Horizontal (`1920×1080`)
- **Top Brand Header**: `y = 44–120px` (`x = 72–720px`).
- **Two-Column Magazine Spread (`y = 150–895px`, `x = 72..1848px`)**:
  - **Left Column (`width: 820px`)**: Taiwan locator map, campus illustration frame, or cost/ranking chart.
  - **Right Column (`width: 890px`)**: Serif headline + 4-tile Quick-Fact Spec Grid, academic highlights, or pros/cons checklist.
- **Synchronized Subtitle Zone**: `y = 935–1025px` centered (`max-width: 1380px`, dark-slate pill `rgba(13, 27, 19, 0.88)` with `1px solid rgba(212, 185, 81, 0.25)` and `#DCE5DC` text for effortless readability).

---

## 6-Act Editorial Narrative Arc

Scale scene durations smoothly to `--duration` (`60–90s` for `9:16`; `120–180s` for `16:9`):

1. **Act 1 — Hook & Location Pin-Drop (`0–12%`)**: Open with one vivid, memorable fact or reputation of the university + official Vietnamese & Traditional Chinese name + animated pin-drop on the Taiwan map.
2. **Act 2 — Quick-Fact Spec Sheet (`12–30%`)**: Reveal the 4 mandatory cards sequentially (**Xếp hạng**, **Học phí tham khảo**, **Học bổng**, **Ngành mũi nhọn**).
3. **Act 3 — Academic Edge & Campus Highlights (`30–54%`)**: Show each listed major's verified photo alongside its Vietnamese name, timed to the corresponding narration in `storyboard.csv`. Use a labelled split layout for majors sharing a short beat. Explain what the pictured activity or facility lets students do.
4. **Act 4 — Student Life, Dorms & Neighborhood (`54–76%`)**: Concrete reality for Vietnamese students (dormitory costs, monthly living budget in that city, MRT/UBike, signature food/night market nearby).
5. **Act 5 — Who Should Apply & Honest Caveats (`76–90%`)**: Language requirements (`TOCFL` / `IELTS`), ideal student profile, and one honest challenge (weather, competitiveness, or cost of living).
6. **Act 6 — `Taiwan Chinese Lab` Takeaway & CTA (`90–100%`)**: One-sentence summary verdict + centered `Taiwan Chinese Lab` emblem + viewer question (*"Bạn muốn mình khám phá trường nào ở Đài Loan tiếp theo?"*).

---

## Autonomous Production, Audio & Rendering Pipeline

This template runs **100% autonomously** inside **`d:\video-ai\contents\<project-slug>\`** (or **`d:\video-ai\contents\<series-slug>\<project-slug>\`** when `--series` is supplied):

1. **Autonomous Fact Verification (`source-notes.md`)**:
   - Research official university facts (location, founding/tier, QS/THE ranking, latest published international tuition in NTD, MOE/school scholarships, flagship colleges, and city living context). Mark approximate figures clearly (`~`) and never invent exact numbers.
2. **Self-Contained 48 kHz Editorial Audio (`edit/build_audio.py`)**:
   - Synthesize narration via `shared.tts_vieneu.build_scene_voices(..., template="creative/taiwan-uni-explorer", speed=1.10)`.
   - Synthesize a warm, uplifting **acoustic-magazine underscore** in Python (`numpy`/`scipy`): bright felt-piano / acoustic-guitar arpeggio + marimba accents + soft shaker (`104 BPM`, ducked `-17 dBFS` under narration).
   - Synthesize clean organic SFX: soft paper page-turn (`0.22s`), map-pin *pop* (`0.10s`), card cascade *tick*, and gentle chime on scholarship/ranking highlights -> export `assets/audio_master.wav`, `captions.srt`, `edit/audio-timing.json`, and `edit/timing-data.js`.
3. **Campus Photos, Map & Responsive Timeline (`edit/timeline.html`)**:
   - **Logo**: Embed circular-clipped `Taiwan Chinese Lab Logo.png` via `edit/brand-logo.js` (`window.BRAND_LOGO_URI`), and embed the target university's official logo via `edit/campus-photos.js` (`window.UNI_LOGO_URI`) inside an ivory-backed badge in Acts 1 & 2.
   - **Taiwan Map & Spec Cards**: Render 100% programmatically in crisp SVG/HTML/CSS driven by `window.setFrameTime(t)` and `window.TIMING_DATA`.
   - **Real Campus Photo Sequences**: Use the collection and beat mapping above to embed the verified major, campus, and student-life photos in `edit/campus-photos.js`. Preserve the storyboard's major-to-photo mapping on both aspect ratios.
   - **Multi-Platform Aspect Switching**: Read `ASPECT` (`"9:16"` or `"16:9"`) from URL query (`?aspect=16:9`) or config so one `timeline.html` renders cleanly at either `1080×1920` or `1920×1080`.
4. **Two-Pass Render & Self-QA (`edit/render.py`)**:
   - Check each Top Majors entry against its Act 3 preview. Confirm the photo, school, and on-screen major match the source notes and that the crop keeps the subject visible. Report any text-only fallback by major.
   - Run `python edit/render.py preview` to inspect 6–8 keyframe JPEGs (`read_file`) verifying map pin accuracy, 4-card spec text fit, `Taiwan Chinese Lab` circular logo clarity, and subtitle safe margins; then run `python edit/render.py full` (6 Chrome workers -> `imageio_ffmpeg` H.264 CRF 18 + AAC 192k -> `exports/<project-slug>.mp4` + `exports/<project-slug>-cover.jpg`), call `shared.series_catalog.register_video_in_catalog(PROJECT_DIR, ...)`, write `qa-report.md`, and re-sync `contents/video-list.md` + `contents/video-list.json`.

---

## Optional Prompt Skeleton for Text-Free Campus Illustration

```text
Clean warm editorial illustration of [iconic campus landmark of the Taiwanese university, e.g., National Taiwan University Royal Palm Boulevard and red-brick library / NCKU Banyan Garden / NTHU lakeside campus], [9:16 vertical OR 16:9 horizontal] composition.
Palette: deep moody forest-emerald atmosphere (#192B20, #2E6B52), warm golden lantern/sunset highlights (#D4B951, #E89B3C), crisp architectural vector-illustration style that blends cleanly inside a dark green chalkboard card.
Strict constraints: NO text, NO Chinese or English signs, NO watermarks, NO distorted faces.
```

## Deliverables

At minimum: `source-notes.md`, `creative-brief.md`, `script.md`, `storyboard.csv`, `sfx-cue-sheet.md`, `captions.srt`, `edit/` (`brand-logo.js`, `build_audio.py`, `audio-timing.json`, `timing-data.js`, `timeline.html`, `render.py`), `exports/final-video.mp4`, and `qa-report.md`.
