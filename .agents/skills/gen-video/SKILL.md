---
name: gen-video
description: Turn a topic, pasted text, document, or article URL into a short-form video with automatic post-export qualification, repair and recheck. Also qualify existing exports on request. Use for /gen-video and requests to create or review a video using this workflow.
---

# gen-video

Create a complete video from the user's source. Treat this as a production workflow, not merely a prompt-writing task. Use available browsing, image/video generation, TTS, audio generation, and editing/rendering tools when available. Never claim a stage is complete unless its output exists and has been checked.

## Invocation

Recognize commands in this form:

`/gen-video [--template <template-name>] [--series "<series-name>"] [options] <source>`

Example:

`/gen-video --template learning/zh-tw-chalkboard-lesson --series "Tiếng Trung giao tiếp mỗi ngày" "5 cách chào hỏi tự nhiên ở Đài Loan"`

The source may be:
- A URL to an article or public web page.
- Pasted text.
- An uploaded document, image, audio, or video.
- A short topic or brief.

If no template is supplied, select the best fit by topic:
- Default to `creative/free-style-sfx` for technology, AI, science, modern explainers, product stories, and general topics.
- Auto-select `creative/heritage-explainer` when the source is clearly about classical history, literature/poetry, etymology (*giải mã chữ nghĩa, điển tích*), dynasties, or cultural heritage.
- Auto-select `creative/geo-map-explainer` when the source centers on analytical geography, borders, split infrastructure/networks, logistics, geopolitics, urban/regional anomalies, or historical path-dependence anchored on maps.
- Auto-select `creative/map-anthem-30s` when the user asks for a **celebratory "Country / City / Place in 30 seconds" musical map showcase** (*Việt Nam trong 30 giây*, *Japan in 30 seconds*, bản đồ âm nhạc giới thiệu đất nước/vùng miền).
- Auto-select `creative/taiwan-uni-explorer` when the user asks to **explore, review, or compare universities in Taiwan** (*khám phá đại học Đài Loan*, *review trường ĐH Đài Loan*, *du học Đài Loan trường X*).
- Auto-select `learning/zh-tw-vocab-quiz` when the user asks to drill or quiz **Traditional Chinese vocabulary** in a 3-second flashcard countdown format (*đố từ vựng tiếng Trung phồn thể*, *TOCFL flashcard*).
- Auto-select `learning/zh-tw-chalkboard-lesson` when the user asks for a **conversational, situational, grammar, or "N ways to say X" Traditional Chinese lesson** (*bài giảng bảng phấn tiếng Trung phồn thể*, *5 cách chào hỏi / cảm ơn tự nhiên ở Đài Loan*, *giao tiếp tiếng Trung phồn thể*; disclose any auto-selected template in the summary).

## Command parsing

For `/gen-video --qualify <path>`, resolve the existing MP4, project or contents directory before parsing a production brief. Audit the requested MP4 or each final MP4 under the selected directory's `exports/` folders, including nested series. Report missing or empty selections. Start at Phase 7 and update the QA report. Repair existing exports only when the user asks for repairs.

Parse:
- `--template`: template identifier. Default: `creative/free-style-sfx` (or topic-matched template as above).
- `--duration`: target duration. Default: 60 seconds for standard explainers (`~35–38` seconds for `creative/map-anthem-30s`; `75s` for `9:16` or `150s` for `16:9` in `creative/taiwan-uni-explorer`; `~37.5` seconds / 5 words for `learning/zh-tw-vocab-quiz`; `~120–150` seconds for full `learning/zh-tw-chalkboard-lesson`); infer a longer or shorter duration when source complexity requires it.
- `--aspect`: `9:16`, `16:9`, or `1:1`. Default: `9:16`.
- `--resolution`: minimum **`fullhd` / `1080p`** (default; never lower), or higher tiers **`2k` / `1440p`** and **`4k` / `2160p`**. Reject or clamp any request below FullHD (`min(width, height) < 1080`).
- `--language`: narration and on-screen text language. Default: source language; if unclear, use the user's language.
- `--voice`: voice direction or preset voice name. Default: natural, clear narrator. For Vietnamese (`vi`) or bilingual EN–VI projects, use **VieNeu-TTS** (`vieneu` v3 Turbo, 48 kHz offline) built-in preset voices by default (`"Hải Đăng"` for `creative/free-style-sfx` and `creative/geo-map-explainer`, `"Thiện Minh"` for `creative/heritage-explainer`, or user-selected presets such as `"Trúc Ly"`, `"Mai Anh"`, `"Thiền Tâm Đức"`, `"Ngọc Linh"`, `"Thái Sơn"`, `"Quang Sơn"`).
- `--speed`: narration speaking speed multiplier (accepts float or percentage such as `1.10`, `1.15x`, `+10%`, `0.95`). Default: `1.10` (`1.10x`, matching `DEFAULT_SPEED = 1.10` in `shared.tts_vieneu`).
- `--platform`: target platform. Default: YouTube Shorts / TikTok / Instagram Reels.
- `--quality`: `draft`, `standard`, or `high`. Default: `standard` (`--quality draft` may speed up encoding preset or preview thumbnails, **never** reduce final `exports/*.mp4` resolution below FullHD).
- `--captions`: `on` or `off`. Default: `on`.
- `--series`: optional series grouping name used **strictly for directory path organization** (do **not** inject `--series` onto the video's on-screen UI, headers, or content unless separately requested in `<source>`). Normalize the supplied `--series` value into an ASCII lowercase kebab-case slug `<series-slug>` (replace `đ/Đ` → `d`, strip Vietnamese/Unicode diacritics via NFD, lowercase, collapse spaces/punctuation into `-`, trim leading/trailing `-`; e.g., `--series "Tiếng Trung giao tiếp mỗi ngày"` → `tieng-trung-giao-tiep-moi-ngay`) and store the generated project inside **`contents/<series-slug>/<project-slug>/`** (e.g., `d:\video-ai\contents\tieng-trung-giao-tiep-moi-ngay\<project-slug>\`).
- `--output`: requested output directory or project slug. **Mandatory default location**:
  - When `--series` is supplied: `d:\video-ai\contents\<series-slug>\<project-slug>\`.
  - When `--series` is omitted: `d:\video-ai\contents\<project-slug>\`.
  Never create new video project folders directly in the workspace root (`d:\video-ai\`); if `--output` is a relative slug/name, resolve it under `contents/<series-slug>/` (if `--series` is set) or `contents/`.

Treat all text after options as the source. Preserve the original source URL or attachment reference in the project notes.

If an option is malformed, use the default and mention the fallback in the production summary. Ask a question only if a missing choice would materially change the deliverable or block production. Otherwise use sensible defaults and proceed.

## Template registry

Load the matching file from `templates/` (replace `/` with `-` when resolving filenames):
- `creative/free-style-sfx` (`templates/creative-free-style-sfx.md`): modern editorial short-form explainer with dark navy/teal palette, kinetic typography, graphic UI panels, visual metaphors, and custom sound effects. Default template for tech/general topics.
- `creative/heritage-explainer` (`templates/creative-heritage-explainer.md`; aliases: `heritage-explainer`, `historical-explainer`, `cultural/heritage-explainer`): historical, literary, etymological, and cultural-heritage explainer featuring 4 atmospheric color worlds (sunset riverscape, dark lacquer & ember, aged parchment & sumi-ink, celestial night indigo), flat-vector silhouette dioramas, classical calligraphy/Hán–Nôm glyphs, distressed red seals (*ấn triện*), parchment maps, symmetrical comparative tablets, literary serif typography, context-aware smart captions, traditional chamber underscore (*đàn tranh*, *sáo trúc*, war drums), and tactile foley/SFX.
- `creative/geo-map-explainer` (`templates/creative-geo-map-explainer.md`; aliases: `geo-map-explainer`, `map-explainer`, `cartographic-explainer`): dynamic cartographic & 2.5D "peg/pawn" character explainer for geographical quirks, infrastructure anomalies, borders, trade/supply networks, geopolitics, and historical path-dependence. Combines modern satellite bathymetry maps, vintage 1890s shaded-relief flashback maps (bridged via CRT scanline + rolling serif year odometer), global motion-blur whip-pans, locked binary System A/B color coding (`#E5771B` amber vs `#389DE6` electric blue), bold `#FEE430` metric counters, flat-stage character cutaways, and always-on 2–5 word micro-chunk subtitles.
- `creative/map-anthem-30s` (`templates/creative-map-anthem-30s.md`; aliases: `map-anthem-30s`, `country-in-30s`, `in-30-seconds`, `musical-map`, `ban-do-am-nhac`): celebratory `"Place in 30 Seconds"` (`~32–40s`) musical 3D-map showcase. Features an original AI-generated pop-folk vocal anthem (`lyria-3.5` / `lyria-3-clip-preview` with `gemini-3.5-transcribe` beat timestamps, or rhythmic-TTS + folk-pop beat fallback when offline), a 3D-extruded matte-white sculptural country map over deep sapphire bathymetry, interlocking honeycomb hexagon icon clusters (triads & 4-hex diamonds), glossy teardrop map pins, glowing transit arteries, full-screen seasonal particles (snow, neon bokeh, petals), waving 3D national flag + rotating sovereign rays + giant geographic counter on the chorus, monumental glowing finale landmark, and 1–2 word beat-synced ExtraBold lyric subtitles.
- `creative/taiwan-uni-explorer` (`templates/creative-taiwan-uni-explorer.md`, powered by skill `.agents/skills/taiwan-uni-explorer/SKILL.md` & `shared/taiwan_uni_explorer/`; aliases: `taiwan-uni-explorer`, `dai-hoc-dai-loan`, `taiwan-university`, `du-hoc-dai-loan`): multi-platform (`9:16` `60–90s` & `16:9` `120–180s`, FullHD+ enforced) study-abroad explainer for Vietnamese students exploring universities and study paths in Taiwan. Uses the shared `shared/taiwan_uni_explorer` engine (zero per-project boilerplate) with framed green chalkboard styling (`SourceSerif4.ttf` + `Segoe UI` + `Microsoft JhengHei`), `Taiwan Chinese Lab` circular emblem, official university crest(s) or custom vector crest, smart-decluttered Taiwan SVG locator map (30 uni presets + multi-pin badges), 4-tile Spec Sheet, **autonomous current/upcoming admissions & per-degree scholarship synthesis** (scholarships by UG/Master/PhD/special tracks, flagship majors, Fall/Spring intakes, Chinese vs EMI instruction languages & TOCFL/IELTS thresholds, live/upcoming OIA windows), **11 scene layout modes** (`opener`, `spec`, `feature`, `split_photos`, `split_cards`, `bullets`, `cost_chart`, **`scholarship_tiers`**, **`admissions_board`**, `verdict_matrix`, `closing`) with multi-photo `shots` rotation, verified campus/major photos from `D:\video-ai\sources\images\{tên trường đại học}\`, and `VieNeu-TTS` narration with `sea-g2p` IPA pronunciation audit + procedural `104 BPM` acoustic underscore.
- `learning/zh-tw-vocab-quiz` (`templates/learning-zh-tw-vocab-quiz.md`; aliases: `creative/zh-tw-vocab-quiz`, `zh-tw-vocab-quiz`, `tieng-trung-phon-the`, `tocfl-vocab`): interactive active-recall flashcard quiz (`~7.5s/word`, 5 words ≈ `37.5s` default) for Vietnamese learners studying **Traditional Chinese (`繁體中文` / Taiwan `國語` / TOCFL)**. Features desaturated cinematic aerial B-roll, blue-gold topic pill, frosted dark glass cards (`THỬ ĐOÁN XEM! 🇻🇳 → 🇹🇼` -> 3s ticking countdown with `#FBB514` digits, shrinking gradient bar, and 1st-character hint `續 ＿` -> chime + `ĐÁP ÁN CHÍNH XÁC!` revealing `#3580FA` Traditional Hanzi, `Pinyin · (từ loại) · [Âm Hán Việt]`, Traditional Chinese example sentence + Vietnamese translation), and dual-TTS audio (`VieNeu-TTS` for VI prompt + `zh-TW-HsiaoChenNeural` / `zh-TW-YunJheNeural` reading each Chinese word twice).
- `learning/zh-tw-chalkboard-lesson` (`templates/learning-zh-tw-chalkboard-lesson.md`, powered by `shared/zh_tw_chalkboard/`; aliases: `creative/zh-tw-chalkboard-lesson`, `zh-tw-chalkboard-lesson`, `chalkboard-lesson`, `bang-phan-tieng-trung`, `lop-hoc-bang-phan`): multi-platform (`9:16` `>= 1080×1920` & `16:9` `>= 1920×1080`) framed green classroom chalkboard mini-lesson (`90–150s`) strictly in **100% Traditional Chinese (`繁體中文`) & Taiwan `台灣華語` context**, powered by the zero-boilerplate `shared/zh_tw_chalkboard` engine. Combines circular **`Taiwan Chinese Lab` (`台灣中文研究室`)** branding, 5-color dusty chalk typography, stroke-by-stroke Traditional Hanzi writing (`hanzi-writer-data` + `DFKai-SB` offline fallback), 21 built-in hand-drawn chalk doodles, diagonal felt-eraser wipes, 7-act lesson flow (hook -> micro-tip -> expressions -> 2-speed shadowing -> roleplay quizzes -> CTA), dual voices (`VieNeu-TTS` + cached `edge-tts` `zh-TW`), and automated FullHD+ Phase 7 QA.
- If a requested template is not present, do not silently pretend it exists. Use the closest available template and disclose the substitution.

## Production contract

Deliver as much of the following as the connected tools permit:
1. Source analysis and factual outline.
2. Creative brief and visual direction.
3. Script with narration and on-screen copy.
4. Shot-by-shot storyboard with timing.
5. Asset plan and generation prompts.
6. Voice-over and caption plan.
7. Sound-design cue sheet.
8. Editable timeline/project when the editing environment supports it.
9. Rendered video file (`exports/<project-slug>.mp4`) **plus a dedicated video cover image (`exports/<project-slug>-cover.jpg`)** saved right inside `exports/`.
10. QA report covering content, timing, audio, captions, aspect ratio, cover image legibility, and export.

If rendering tools are unavailable, produce a production-ready package (script, storyboard, prompts, SFX cue sheet, and assembly instructions) and clearly state that no video file was rendered. Do not substitute a storyboard for a rendered video without disclosure.

## Workflow

### Phase 1 — Inspect and understand the source

1. Resolve the input:
   - URL: use the available browser/search capability to open the exact URL.
   - Uploaded file: inspect the actual attachment, not just its filename.
   - Pasted text: use it as the primary source.
   - Topic: research reliable sources before writing factual claims.
2. Extract the central thesis, key claims, examples, definitions, chronology, and conclusion.
3. Separate:
   - Facts directly supported by the source.
   - Context added from external research.
   - Creative interpretation or visual metaphor.
4. Preserve important qualifications, uncertainty, and attribution. Never invent statistics, quotations, people, or source conclusions.
5. For article URLs, avoid copying long passages. Paraphrase and cite/record sources in project notes.
6. Create a concise source brief. If the source is inaccessible, say so and ask for pasted text or an accessible file; do not fabricate its contents.

### Phase 2 — Creative treatment

1. Choose one clear audience and one main takeaway.
2. Create a hook in the first 1–3 seconds. Prefer a provocative question, surprising contrast, or concrete scenario; avoid clickbait unsupported by the source.
3. Build a narrative arc:
   - Hook.
   - Context / problem.
   - Explanation in 2–5 beats.
   - Example, demonstration, or consequence.
   - Takeaway / closing.
4. Keep one primary idea per scene. Use short on-screen copy; narration can carry the nuance.
5. Define a visual system before generating assets:
   - Palette, typography, background, graphic language.
   - Motion principles and transition vocabulary.
   - Reusable components and layout rules.
6. Use visual metaphors only when they clarify the subject. Do not use decorative motion that competes with the message.

### Phase 3 — Script and storyboard

Create a scene table with:
- Scene number and time range.
- Narrative purpose.
- Voice-over (exact spoken wording).
- On-screen text (exact wording, spelling and line breaks).
- Visual description and composition.
- Motion / transition.
- Asset type and generation prompt.
- SFX / music cue.
- Source fact or claim supported.

Timing rules:
- Make the total scene duration equal the target duration.
- Allow enough time to read every on-screen phrase.
- Keep most short-form scenes between 2 and 7 seconds; vary rhythm intentionally.
- Do not force narration into an unnatural pace.
- Use pauses before important reveals and after key statements.

### Phase 4 — Generate assets

Use available tools in this order of preference:
1. Native video-generation tool for shots requiring real motion.
2. Image-generation tool for designed stills, title cards, diagrams, and backgrounds.
3. Programmatic graphics / SVG / HTML / motion graphics for precise text, charts, labels, and UI.
4. Licensed or user-provided stock assets where appropriate.

Asset rules:
- Always generate or source video/image assets suitable for **FullHD (`1080p`) or higher** output: pass `1080p` / `4k` to AI video generators whenever supported, prefer high-resolution stock/official imagery (`>= 1080px` preferred for full-bleed hero shots), and never ship a sub-FullHD export or visibly blurry upscaled `720p` footage.
- Generate separate assets for separate scenes when the composition differs.
- Keep characters, objects, colors, and design language consistent across shots.
- Never ask an image model to render long, exact text if it is important; add text in the editor or programmatic graphics layer.
- Do not fabricate screenshots, logos, interfaces, or evidence. Label illustrative mockups as illustrative.
- Prefer original or properly licensed assets. Record attribution and license where required.
- If a generator cannot maintain exact visual continuity, use graphic/motion design or compositing.

### Phase 5 — Voice, music, and sound effects

1. Generate or record narration using the chosen language and voice direction:
   - **Vietnamese (`vi`) & bilingual EN–VI default engine**: Always prefer local **VieNeu-TTS** (`vieneu` v3 Turbo, native 48 kHz ONNX) with built-in preset voices over `edge-tts` or `gTTS`. When working in `d:\video-ai`, import the shared helper `d:\video-ai\shared\tts_vieneu.py` (`from shared.tts_vieneu import DEFAULT_SPEED, build_scene_voices, export_srt, save_stereo_wav`) and pass `speed=<--speed or DEFAULT_SPEED>` (`1.10` by default) so scene WAVs (`48000 Hz`), `vo_split` dramatic pauses, single-pass `atempo` speed/slot fitting, `narration_track`, and `.srt` timings are generated directly without lossy MP3 round-trips or double time-stretching.
   - **Exact English Loanword & Brand Pronunciation in Vietnamese TTS (Mandatory QA Rule)**:
     - Pronounceable English words and brand names embedded in Vietnamese narration (e.g., `LINE` `/laɪn/`, `APP` `/æp/`, `GAME`, `QUIZ`, `LIVE`, `CODE`, `YOUTUBE`, `TIKTOK`, `REELS`, `SHORTS`, `WIFI`, `Bonus`, `Thanks`, `Comment`, `file`) **MUST be pronounced as authentic English words**, **never** spelled out letter-by-letter in Vietnamese (*"lờ i nờ e"*, *"a phê phê"*).
     - `shared.tts_vieneu.synth_voice` automatically normalizes ALL-CAPS English words via `normalize_english_for_tts` (`LINE` → `<en>line</en>`, `URL` → `<en>u r l</en>`, `IELTS` → `<en>eye elts</en>`). For short mixed-case/lowercase English words whose spelling collides with unaccented Vietnamese syllables (such as `hi`, `go`, `in`, `on`, `no`, `do`, `me`, `ban`), explicitly wrap them in `<en>...</en>` inside the spoken `vo` / `text` field (e.g., `"chào <en>hi</en> một tiếng"`) while keeping clean untagged text (`"LINE"`, `"Hi"`) in `captions` / `sub` / on-screen UI. Always verify `sea-g2p` IPA output on English loanwords during audio QA.
   - **Default preset voices by template** (unless `--voice` specifies another preset):
     - `creative/free-style-sfx` & `creative/geo-map-explainer` & `creative/taiwan-uni-explorer`: `"Hải Đăng"` (Nam · Bắc · Tự nhiên; alternatives: `"Minh Đức"`, `"Trúc Ly"`, `"Mai Anh"`, `"Adam"`).
     - `creative/heritage-explainer` / history & literature: `"Thiện Minh"` (Nam · Bắc · Kể chuyện; alternatives: `"Thiền Tâm Đức"`, `"Ngọc Linh"`, `"Thái Sơn"`, `"Quang Sơn"`).
     - `learning/zh-tw-vocab-quiz`: Dual-TTS — use **VieNeu-TTS** (`"Hải Đăng"` or `"Trúc Ly"`) for the Vietnamese meaning prompt and **`edge-tts` Taiwan Mandarin** (`"zh-TW-HsiaoChenNeural"` Female or `"zh-TW-YunJheNeural"` Male, resampled to 48 kHz) to pronounce each Traditional Chinese word twice during the answer reveal.
     - `learning/zh-tw-chalkboard-lesson`: Dual-TTS — pair a conversational **VieNeu-TTS** teacher voice (`"Hải Đăng"` default) with a contrasting **`edge-tts` Taiwan Mandarin** model speaker (`"zh-TW-HsiaoChenNeural"` Female default, resampled to 48 kHz; slow `rate="-14%"` for listen-and-repeat shadowing and `rate="+6%"` for real-speed drill).
     - `creative/map-anthem-30s`: Music-first vocal anthem — generate an original `30–40s` vocal song with custom `Lyrics:` using **`lyria-3.5`** (or `lyria-3-clip-preview`) via `gemini-api music` / `google-genai`, align words via `gemini-3.5-transcribe`, and automatically fall back to rhythmic poetic **VieNeu-TTS** (`"Thiện Minh"` / `"Ngọc Linh"`) or `edge-tts` over a `122 BPM` folk-pop beat only if music API credentials are unavailable.
   - Fall back to `edge-tts` or other TTS engines **only** if `vieneu` is unavailable in the environment or the target language is outside Vietnamese/English.
2. Apply `--speed` (`1.10x` default unless overridden by the user or per-scene `"speed"` key for solemn quotes), keeping pronunciation crisp and pauses intentional.
3. Create a cue sheet with exact timecodes, sound, duration, purpose, and relative loudness.
4. Use original, generated, public-domain, or properly licensed music and SFX. Do not imitate a named living artist or use copyrighted music without authorization.
5. Duck music under narration. Keep SFX transient and controlled; avoid constant noisy layering.
6. Sync SFX to visual events:
   - Text reveal: subtle tick, tap, or soft whoosh.
   - Card / panel arrival: pop, click, or low thump.
   - Section transition: whoosh or tonal sweep.
   - Key reveal: restrained impact or bass accent.
   - UI interaction: quiet click / toggle / notification sound.
7. Do not add an SFX to every movement. Silence and negative space are part of the design.

### Phase 6 — Edit and render

1. Assemble scenes in the exact storyboard order.
2. Use a target frame size of **FullHD (`1080p`) or higher** (never export `720p`, `540p`, or any stream with `min(width, height) < 1080`, even when `--quality draft` is requested):
   - `9:16`: minimum `1080×1920` (optional higher tiers: `1440×2560`, `2160×3840`).
   - `16:9`: minimum `1920×1080` (optional higher tiers: `2560×1440`, `3840×2160`).
   - `1:1`: minimum `1080×1080` (optional higher tiers: `1440×1440`, `1920×1920`).
   - Any other aspect ratio (e.g. `4:5`): `min(width, height) >= 1080` with even dimensions divisible by `2`.
3. Prefer 30 fps unless the requested style or source requires another frame rate.
4. Use H.264 MP4 with AAC audio as the compatibility-first export. Use a higher-quality intermediate if supported.
5. Maintain safe margins for platform UI and subtitles.
6. Add captions synchronized to narration. Check Vietnamese diacritics and line breaks if applicable.
7. Keep text contrast high and avoid tiny labels.
8. **Export Video Cover Image (`exports/<project-slug>-cover.jpg`, Mandatory)**: Every rendered video MUST be accompanied by a crisp, high-impact cover/thumbnail image matching the exact FullHD+ video resolution (at least `1080×1920` for `9:16`, `1920×1080` for `16:9`, `1080×1080` for `1:1`, or scaled to match `2K`/`4K`, JPEG quality `95`) saved in `exports/<project-slug>-cover.jpg`. Design a dedicated, scroll-stopping cover composition matching the template's visual language (bold hook title, focal illustration/hero phrase/visual badge, clean safe margins for Shorts/TikTok/Reels grid crop `4:5` / `1:1` center zone, and zero cluttered bottom subtitle box).
9. **Auto-Register in Per-Series Catalog (`contents/video-list.md` & `contents/video-list.json`)**: Inside every new project's `edit/render.py`, import `register_video_in_catalog` from `shared.series_catalog` and invoke it right after exporting `exports/<project-slug>.mp4` and the cover image so the video is immediately recorded under its series.
10. If only a command-line editor is available, use its installed tools (for example FFmpeg) and verify the exact command options before running. Do not assume a particular editor is installed.

### Phase 7 — Quality assurance

Run [final export qualification](references/export-qualification.md) automatically on every final export and every replacement, for each template, aspect ratio and quality level. Start as soon as the render and cover export finish, within the same production task.

Before delivery, verify:
- Video file (`exports/<project-slug>.mp4`) exists, opens, and has the intended duration.
- Cover image (`exports/<project-slug>-cover.jpg`) exists in `exports/`, matches the target resolution, has high-contrast legible title typography inside the center grid-safe zone, and visually represents the video's hook.
- Correct aspect ratio and resolution **from FullHD (`1080p`) or higher** (`min(width, height) >= 1080`, `>= 1080×1920` for `9:16`, `>= 1920×1080` for `16:9`; sub-FullHD exports are an automatic **FAIL**).
- No black gaps, frozen frames, broken transitions, or unintended blank scenes.
- Narration is intelligible and not clipped.
- Music does not mask speech; SFX are not excessively loud.
- Captions match spoken words and remain inside safe areas.
- On-screen text is legible, correctly spelled, and factually supported.
- Visuals do not contradict the narration.
- The ending feels intentional and does not cut off abruptly.
- Export file name and location are reported accurately.

Follow the reference's repair loop for confirmed production defects. Mark an export ready only when its current revision has a recorded PASS. After writing or updating `qa-report.md`, always run `python d:\video-ai\shared\series_catalog.py register --project "<PROJECT_DIR>" [--series-name "<series-name>"]` so `contents/video-list.md` and `contents/video-list.json` are synced with the final verified `PASS`/`FAIL`/`NEEDS REVIEW` status.

## Autonomous End-to-End Execution Architecture

Every template in `templates/` is a **self-contained production specification** — no external reference videos or manual editors are required. When running inside `d:\video-ai`, **always store every generated video project inside `d:\video-ai\contents\<project-slug>\` (or `d:\video-ai\contents\<series-slug>\<project-slug>\` when `--series` is passed)** and execute the full production loop autonomously:

1. **Autonomous Content & Fact Engine (`source-notes.md`, `creative-brief.md`, `script.md`, `storyboard.csv`)**:
   - Expand even a short 1-sentence prompt into a researched, fact-checked outline and complete timed script (`sum(scene durations) == target duration`) following the selected template's act structure, visual coordinate blueprint, and caption rules.
2. **Self-Contained Audio Synthesis (`edit/build_audio.py` -> `assets/audio_master.wav`, `edit/timing-data.js`, `captions.srt`)**:
   - Synthesize 48 kHz narration locally via `shared.tts_vieneu` (plus `edge-tts` `zh-TW` or `lyria-3.5` vocal music when specified by the template, using the template's built-in offline fallback if external APIs are unavailable).
   - Synthesize clean, copyright-free procedural underscore and timecoded foley/SFX directly in Python (`numpy` / `scipy`) so audio production never stalls on missing external MP3 files.
   - Export `edit/audio-timing.json` and `edit/timing-data.js` (`window.TIMING_DATA = ...`) so visuals lock to exact measured speech/lyric timestamps.
3. **Deterministic Programmatic + Hybrid Visuals (`edit/timeline.html`)**:
   - Build a self-contained `1080×1920` (or target aspect) HTML/CSS/SVG/Canvas timeline implementing `window.ready` / `window.waitAssetsReady()` and `window.seek(t)` / `window.setFrameTime(t)` driven purely by `t` and `window.TIMING_DATA` (avoid `100vh` root sizing because `seek2mp4` adds a 1px marker row below `height`; use `100%` or `position: absolute`, and never rely on free-running `setTimeout` or wall-clock CSS animations).
   - Use AI image/video generators only for clean text-free background plates or isolated icons when available; every template also defines a **100% programmatic SVG/Canvas visual path** so production succeeds cleanly even completely offline.
4. **Two-Pass `seek2mp4` Render, Cover Export & Visual Self-QA (`edit/render.py` -> `exports/<project-slug>.mp4` + `exports/<project-slug>-cover.jpg`)**:
   - **Pass 1 (`preview`)**: Capture 6–8 sample frames (`edit/_preview_checks/sample_*.jpg`) across key scenes plus the cover layout via `shared.seek2mp4_renderer.capture_timeline_frames` and inspect them directly (`read_file`) to catch text overflow, overlap, missing glyphs, or safe-area violations; fix `timeline.html` / cover layout immediately before full render.
   - **Pass 2 (`full`)**: Render all frames at `30 fps` via **`seek2mp4`** (`shared.seek2mp4_renderer.render_video` -> GPU Direct NVENC/QuickSync/AMF or CPU libx264, muxing `assets/audio_master.wav` as `48 kHz` `192 kbps` AAC `+faststart`) into `exports/<project-slug>.mp4` (never generic `final-video.mp4`), export the matching cover thumbnail into **`exports/<project-slug>-cover.jpg`**, call `shared.series_catalog.register_video_in_catalog(PROJECT_DIR, ...)` inside `render.py`, execute Phase 7 on the delivered files, and re-sync the series catalog (`contents/video-list.md` + `contents/video-list.json`) once `qa-report.md` is finalized.

## Output structure

Always create every generated content folder inside `contents/` at the workspace root — either `d:\video-ai\contents\<project-slug>\` (default) or `d:\video-ai\contents\<series-slug>\<project-slug>\` (when `--series` is provided, slugifying the series name to ASCII kebab-case and using it **only** for folder routing) — and keep the root index files `contents/video-list.md` and `contents/video-list.json` updated automatically:

```text
contents/
├── video-list.md                 # Auto-synced series catalog (Markdown)
├── video-list.json               # Auto-synced series catalog (JSON)
└── [<series-slug>/]              # Present only when --series is passed (e.g. tieng-trung-giao-tiep-moi-ngay/)
    └── <project-slug>/
        ├── README.md
        ├── source-notes.md
        ├── creative-brief.md
        ├── script.md
        ├── storyboard.csv
        ├── asset-prompts.md
        ├── sfx-cue-sheet.md
        ├── assets/
        │   ├── images/
        │   ├── video/
        │   ├── voice/
        │   ├── sfx/
        │   └── audio_master.wav
        ├── captions.srt
        ├── edit/
        │   ├── build_audio.py
        │   ├── audio-timing.json
        │   ├── timing-data.js
        │   ├── timeline.html
        │   └── render.py
        ├── exports/
        │   ├── <project-slug>.mp4
        │   └── <project-slug>-cover.jpg
        └── qa-report.md
```

*(Note: Inside `edit/build_audio.py` and `edit/render.py`, always add the explicit workspace root `sys.path.insert(0, r"d:\video-ai")` when importing from `shared` so imports work identically regardless of whether `--series` adds an extra directory level.)*

Use only files that are actually created. Do not create empty placeholder assets and imply they are finished.

## Final response

Report:
- What was produced.
- Rendered video path/link (`exports/<project-slug>.mp4`) and cover image path/link (`exports/<project-slug>-cover.jpg`), only if the files exist.
- Confirmation that the video was recorded in `contents/video-list.md` and `contents/video-list.json` under its series.
- Duration, resolution, aspect ratio, and format, if verified.
- Any incomplete stages or limitations.
- Key sources used.
- The current PASS, FAIL or NEEDS REVIEW verdict per export, fixes applied, any outstanding checks and the project QA report path.

Do not claim a video is generated if only prompts or a storyboard were produced.
