# Example Autonomous Invocations

Every invocation below creates its project folder inside **`contents/<project-slug>/`** (or **`contents/<series-slug>/<project-slug>/`** when `--series` is supplied — slugified to ASCII kebab-case purely for directory grouping) and runs end-to-end without requiring external reference videos, stock audio, or manual timeline editors — producing verified research notes, script, storyboard, synthesized `48 kHz` master audio (`edit/build_audio.py`), deterministic HTML/SVG/Canvas timeline (`edit/timeline.html`), two-pass Playwright + FFmpeg render (`edit/render.py` -> `exports/final-video.mp4`), and `qa-report.md`.

## 1. Tech / Modern Editorial (`creative/free-style-sfx`)

```text
/gen-video --template creative/free-style-sfx --duration 60 "Giải thích vì sao mô hình AI bị ảo giác và 3 cách kiểm soát"
```

Autonomous deliverables:
- Fact-checked `source-notes.md` & 5-act `script.md` (`--speed 1.10`, `<en>...</en>` tags on ambiguous English loanwords).
- Programmatic `1080×1920` dark-navy/teal glassmorphic UI cards, probability branch tree, and 3-rule checklist in `edit/timeline.html`.
- `48 kHz` `VieNeu-TTS` narration (`"Hải Đăng"`) + procedural ambient electronic synth bed & UI micro-SFX (`edit/build_audio.py`).
- Preview-checked and rendered `exports/final-video.mp4` + `qa-report.md`.

## 2. History / Literature / Etymology (`creative/heritage-explainer`)

```text
/gen-video --template creative/heritage-explainer --duration 90 "Giải mã quốc hiệu Đại Cồ Việt thời Đinh Tiên Hoàng"
```

Autonomous deliverables:
- Chronicle-verified `source-notes.md` separating historical records from scholarly hypotheses.
- 7-act `"Nhưng khoan…"` script alternating across 4 atmospheric color worlds (riverscape silhouettes, dark lacquer artifacts, aged *giấy dó* parchment maps/timelines, and comparative dynasty steles) with context-aware smart captions.
- Verified Unicode Hán–Nôm calligraphy & distressed SVG royal seals + procedural chamber underscore (*đàn tranh*, *sáo trúc*, war drums) & organic foley.
- Preview-checked and rendered `exports/final-video.mp4` + `qa-report.md`.

## 3. Geography / Infrastructure / Path-Dependence (`creative/geo-map-explainer`)

```text
/gen-video --template creative/geo-map-explainer --duration 90 "Vì sao đường sắt Tây Ban Nha và Pháp từng lệch khổ ray suốt hơn một thế kỷ?"
```

Autonomous deliverables:
- Verified geographic measurements, dates, economic lock-in data, and modern gauge-changer mechanics.
- 7-act path-dependence script with 2–5 word always-on centered micro-captions.
- Real GeoJSON/SVG cartography switching between Modern Satellite Bathymetry and Vintage Shaded-Relief skins (via CRT scanline + rolling serif year odometer), locked `#E5771B` vs `#389DE6` binary color coding, `#FEE430` counters, and modular SVG 2.5D peg-character cutaways.
- `48 kHz` `VieNeu-TTS` narration + procedural `114 BPM` investigative marimba/pizzicato ostinato & cartographic foley -> `exports/final-video.mp4`.

## 4. Musical 3D Map Anthem — "Place in 30 Seconds" (`creative/map-anthem-30s`)

```text
/gen-video --template creative/map-anthem-30s --duration 36 --language vi "Việt Nam trong 30 giây"
```

Autonomous deliverables:
- Verified North-to-South landmarks, high-speed corridor, capital triad, seasonal flower motif, sovereign headline counter, 4-icon cultural diamond, and monumental closing gateway.
- Original 5-part rhyming lyrics synthesized into a vocal anthem via `lyria-3.5` + `gemini-3.5-transcribe` beat alignment (or automatic offline `VieNeu-TTS` + procedural `122 BPM` folk-pop anthem fallback).
- 16-layer 3D-extruded white sculptural country map over sapphire bathymetry, interlocking honeycomb hexagons, teardrop pins, seasonal particles, waving 3D flag, and 1–2 word beat-synced ExtraBold lyrics -> `exports/final-video.mp4`.

## 5. Traditional Chinese Vocabulary Quiz (`learning/zh-tw-vocab-quiz`)

```text
/gen-video --template learning/zh-tw-vocab-quiz "5 từ vựng tiếng Trung phồn thể chủ đề Quản lý hợp đồng công sở"
```

Autonomous deliverables:
- Automated Simplified-character gate verifying 100% Taiwan MOE Traditional (`繁體中文`) across an 8-column lexical table (`VI prompt`, `Từ Phồn Thể`, `續 ＿` hint, `Pinyin`, `từ loại`, `[Âm Hán Việt]`, Traditional sentence + VI translation).
- Loopable `~37.5s` (`5 × 7.5s`) glassmorphic flashcard timeline (`THỬ ĐOÁN XEM! 🇻🇳 → 🇹🇼` 3s countdown -> chime + `ĐÁP ÁN CHÍNH XÁC!`) over desaturated Taiwan scenic plates or procedural misty-mountain parallax.
- Dual-TTS `48 kHz` audio (`VieNeu-TTS` VI prompt + 2× `zh-TW-HsiaoChenNeural` readings + procedural `8 Hz` stopwatch ticks & harmonic chime) -> `exports/final-video.mp4`.

## 6. Chalkboard Conversational Traditional Chinese Lesson (`learning/zh-tw-chalkboard-lesson`)

```text
/gen-video --template learning/zh-tw-chalkboard-lesson --series "Tiếng Trung giao tiếp mỗi ngày" --duration 135 "5 cách nói cảm ơn tự nhiên ở Đài Loan mà không phải lúc nào cũng 謝謝"
```
*(Saved to `d:\video-ai\contents\tieng-trung-giao-tiep-moi-ngay\<project-slug>\`.)*

Autonomous deliverables:
- 100% Traditional Chinese (`繁體中文`) & Taiwan `台灣華語` 7-act lesson script (textbook trap -> micro-tip -> 5 situational expressions + polite bonus -> 2-speed shadowing -> roleplay `3-2-1` quizzes -> CTA).
- Automated circular-masked `Taiwan Chinese Lab` logo embedding (`D:\video-ai\channel\taiwan-chinese-lab\Taiwan Chinese Lab Logo.png` -> `edit/brand-logo.js`, persistent top-left chalkboard header + Act 7 closing badge) and `hanzi-writer-data` stroke pre-fetcher (`edit/fetch_strokes.py` -> `edit/stroke-data.js`, with built-in `'DFKai-SB'` progressive chalk-mask offline fallback) on a `1080×1920` framed green chalkboard with 5-color dusty chalk, stick-figure doodles, and 3-pass wooden felt-eraser wipes.
- Contrasting dual voices (`VieNeu-TTS` Vietnamese teacher + `zh-TW-HsiaoChenNeural` model speaker) + procedural `108 BPM` acoustic classroom groove & chalk/eraser foley -> `exports/final-video.mp4`.

## 7. Taiwan University Explorer — Multi-Platform (`creative/taiwan-uni-explorer`)

```text
# Short-form vertical (Shorts / TikTok / Reels):
/gen-video --template creative/taiwan-uni-explorer --series "Đại học Đài Loan" --aspect 9:16 --duration 75 "Khám phá Đại học Quốc lập Thành Công (NCKU)"

# Long-form horizontal (YouTube / Facebook):
/gen-video --template creative/taiwan-uni-explorer --series "Đại học Đài Loan" --aspect 16:9 --duration 150 "Khám phá Đại học Quốc lập Thành Công (NCKU)"
```

Autonomous deliverables:
- Fact-verified `source-notes.md` covering campus location, QS/THE tier, published NTD tuition range, MOE/ICDF/university scholarships, flagship faculties, dorm/living costs, and admission context.
- 6-act study-abroad magazine script (`script.md`) adapted cleanly to `9:16` (`1080×1920`) or `16:9` (`1920×1080`) responsive grids inside `edit/timeline.html`.
- Framed green chalkboard UI (`#263D2E`–`#0F1913` slate inside `#6B4726` wood border, `#DCE5DC` chalk white, `#D4B951`/`#E89B3C` gold, `#82BD92` mint) with circular-clipped `Taiwan Chinese Lab` branding (`edit/brand-logo.js`), the official university crest (`logo.png`/`logo.svg`), animated SVG Taiwan city locator map (`臺南 Đài Nam`), 4-tile Quick-Fact Spec Sheet, and high-variety `3–5s` photo sequences (targeting 10–18+ distinct photos of flagship majors, campus, dorms, and the neighborhood) inspected & embedded from `D:\video-ai\sources\images\NCKU\` (automatically collected via the `browser` subagent from official `.edu.tw` / Wikimedia Commons / Study in Taiwan sources whenever the logo is missing, fewer than 10 suitable photos are present locally, or any listed major lacks a verified NCKU photo for its academic segment).
- `48 kHz` `VieNeu-TTS` narration (`"Hải Đăng"`) + procedural `104 BPM` acoustic-magazine underscore & tactile page-turn/map-pin SFX -> `exports/final-video.mp4` + `qa-report.md`.
