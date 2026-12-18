# Template: creative/free-style-sfx

## Intent

A polished, modern **editorial technology & concept explainer** (`45–90 seconds`, `9:16` vertical) combining dark-navy glassmorphic UI surfaces, kinetic sans-serif typography, clean vector diagrams, animated data visualizations, conversational narration, ambient electronic underscore, and synchronized micro-SFX.

This template is **100% self-contained and autonomous**: an agent given a short topic, pasted notes, or an article URL can independently research facts, structure a 5-act script, synthesize 48 kHz narration + procedural electronic music/SFX, render crisp `1080×1920` programmatic UI/motion graphics (optionally enhanced with text-free AI concept stills), self-check preview frames, and deliver a verified MP4.

Use this template for:
- Technology, AI, software engineering, cybersecurity, science, productivity, finance, and modern concept explainers.
- Article summaries, product breakdowns, myth-vs-reality explainers, and structured thought-leadership shorts.

## Default settings

- **Duration**: `45–90 seconds` (`60s` default unless source complexity or `--duration` specifies otherwise).
- **Aspect ratio**: `9:16` (`1080×1920` master; adaptable to `16:9` `1920×1080` or `1:1` `1080×1080`).
- **Frame rate**: `30 fps`.
- **Language**: Source language / user's language (`vi` or `en`).
- **Narration**: One clear, confident, conversational narrator.
  - For Vietnamese (`vi`) & bilingual EN–VI: local **VieNeu-TTS** (`shared.tts_vieneu`, `48 kHz` native ONNX) with preset `"Hải Đăng"` by default (alternatives: `"Trúc Ly"`, `"Mai Anh"`, `"Minh Đức"`, `"Adam"`).
  - **English Technical Terms in Vietnamese Narration**: Ensure ALL-CAPS terms (`AI`, `API`, `GPU`, `LLM`, `RAM`, `CODE`, `APP`) and lowercase English words (`prompt`, `token`, `cache`, `<en>hi</en>`, `<en>file</en>`) are pronounced authentically in English (wrap ambiguous lowercase English words in `<en>...</en>` inside spoken `vo` while keeping clean text in `captions` and UI cards).
- **Speaking speed (`--speed`)**: `1.10` (`1.10x` default; customizable via `--speed`).
- **Captions**: Synchronized lower-zone subtitles **ON** (`y ≈ 1500–1630px`), styled cleanly inside safe margins.
- **Export**: MP4, H.264 (`libx264`, CRF 18, `yuv420p`) + AAC stereo audio (`48 kHz`, `192 kbps`, `+faststart`).

---

## Art Direction & Exact Coordinate Grid (`1080×1920`)

### 1. Color System

- **Base Canvas**: `#07111F` (deep midnight navy) with subtle slow-drifting radial ambient glows (`rgba(40, 215, 197, 0.10)` teal top-right + `rgba(167, 139, 250, 0.10)` violet bottom-left) and faint `1px` architectural dot/grid texture (`rgba(167, 180, 199, 0.05)`).
- **Surface Layers (Glassmorphic Panels & Cards)**:
  - Primary card fill: `rgba(11, 23, 40, 0.86)` (`#0B1728`) + `backdrop-filter: blur(14px)`.
  - Elevated card / active node: `#17243A` with `1.5px solid rgba(40, 215, 197, 0.24)` border and `0 20px 48px rgba(2, 6, 14, 0.55)` shadow.
- **Semantic Accents**:
  - **Primary Concept / Positive / Highlight Teal**: `#28D7C5` (with soft glow `rgba(40, 215, 197, 0.28)`).
  - **Secondary System / Synthesis Violet**: `#A78BFA`.
  - **Warning / Failure / Myth Coral-Amber**: `#FF6B6B` (error/hallucination/bottleneck) and `#F59E0B` (caution).
- **Typography Colors**:
  - Primary headline & hero figures: `#F4F7FB`.
  - Supporting copy & axis labels: `#A7B4C7`.
  - Muted metadata / kickers: `#6E8098`.

### 2. Typography & Safe-Area Layout (`1080×1920`)

- **Font Stack**: `'Be Vietnam Pro'`, `'Inter'`, `'Plus Jakarta Sans'`, `'Segoe UI'`, `sans-serif`; monospace code/tokens in `'JetBrains Mono'`, `'Cascadia Code'`, `'Consolas'`, `monospace`.
- **Vertical Layout Zones**:
  1. **Top Safe Margin (`0–160px`)**: Keep clear of essential copy.
  2. **Eyebrow / Section Kicker (`y = 185–235px`)**: Pill chip or tracked uppercase tag (`22–26px` SemiBold `#28D7C5`, `letter-spacing: 0.14em`, `background: rgba(40, 215, 197, 0.10)`, `border-radius: 999px`).
  3. **Scene Headline (`y = 265–450px`, `padding: 0 84px`)**: `52–68px` ExtraBold `#F4F7FB`, 1–2 short lines (`line-height: 1.22`), highlighting **only 1–3 decisive words** in `#28D7C5` or `#A78BFA`.
  4. **Primary Visual Stage (`y = 490–1410px`, `x = 76..1004`, width `928px`)**: Holds exactly **one** focal diagram, UI card stack, comparison matrix, or chart per scene — generous negative space, `24–32px` card corner radius.
  5. **Synchronized Caption Zone (`y = 1490–1635px`, `padding: 0 110px`)**: 1–2 short lines (`38–42px` SemiBold `#F4F7FB`) over a subtle rounded dark pill (`rgba(7, 17, 31, 0.78)`) or crisp drop-shadow, staying clear of the right-side social icon rail (`x > 940px`) and bottom platform chrome (`y > 1680px`).

---

## Ten Self-Contained Programmatic Scene Modules

Construct any 45–90s storyboard from 8–14 scenes using these modular visual components (100% buildable in HTML/CSS/SVG without requiring external assets):

1. **Paradox Hook Title Card**: Oversized 2-line question/statement + animated `#28D7C5` underline stroke + floating translucent status chip (`?` / alert badge).
2. **Split Contrast Panel (`Myth vs. Reality` / `Before vs. After`)**: Two stacked or side-by-side rounded cards — top/left muted `#FF6B6B` problem state vs. bottom/right glowing `#28D7C5` true mechanism.
3. **Sequential 3-Node Pipeline**: Three connected rounded nodes (`Input -> Mechanism -> Output`) where animated teal signal dots travel along SVG connector paths in sync with speech.
4. **Hero Metric Counter + Single-Insight Chart**: Giant counting numeral (`0 -> 94%`, `72–110px` ExtraBold `#28D7C5`) paired with a clean horizontal bar comparison or SVG ring gauge animating only the key delta.
5. **Illustrative Interface / Prompt-Response Mockup**: Clean dark-mode chat, search, or code window (explicitly styled as illustrative UI) showing a concrete prompt, token stream, or system state.
6. **Layered Architecture Stack**: 3–4 horizontal glass cards cascading into place (`16px` vertical stagger) to break down components or layers of a system.
7. **Probability / Token Branch Tree**: Central stem splitting via curved Bezier SVG paths into 3 weighted candidate pills (e.g., `0.74`, `0.18`, `0.08`) to explain decision/prediction logic.
8. **Cause-and-Effect Warning Card**: Highlighting a real-world failure mode, risk, or trade-off with a restrained `#FF6B6B` / `#F59E0B` pulse border and concise takeaway badge.
9. **3-Point Actionable Checklist**: Three crisp rows sliding in sequentially with `#28D7C5` circular checkmarks (`✓`) and bold 3–5 word rules.
10. **Memorable Synthesis End-Card**: Distills the entire video into one crystalline 1-sentence mental model inside a glowing teal-violet bordered card for clean loop closure.

---

## Motion Language

- **Headlines**: Fade `0 -> 1` + upward slide `16px -> 0` over `380ms` (`cubic-bezier(0.22, 1, 0.36, 1)`).
- **Keywords**: Smooth color sweep or SVG underline draw (`stroke-dashoffset` over `350ms`).
- **UI Cards & Chips**: Staggered entrance (`120ms` apart), `translateY(20px -> 0)` + `scale(0.97 -> 1.0)` over `400ms`.
- **Diagrams & Charts**: Progressive line-draw (`stroke-dashoffset`) and interpolated bar/arc fill driven strictly by frame time `t`.
- **Transitions**: Crisp `280–380ms` opacity/slide cross-cuts between scenes; keep background ambient glows moving continuously so cuts feel seamless.
- **Avoid**: Bouncy cartoon overshoot, chaotic particle storms, spinning 3D text, or glitch filters.

---

## Autonomous Content & Narrative Recipe

Given *any* user topic, pasted text, or URL, autonomously execute this 5-Act editorial arc (scaled proportionally to target `--duration`, keeping scenes `3.5–7.5s` each):

1. **Act 1 — Counter-Intuitive Hook (`0–8%`, 1 scene)**: Open immediately with a surprising contrast, concrete failure scenario, or sharp question supported by facts. Zero channel intros.
2. **Act 2 — Why It Matters / The Core Problem (`8–22%`, 1–2 scenes)**: Define the stakes or misconception in plain everyday language.
3. **Act 3 — Step-by-Step Mechanism (`22–65%`, 3–5 scenes)**: Break the core explanation into 3–4 visual beats (one concept + one diagram module per scene).
4. **Act 4 — Concrete Example or Practical Rule (`65–88%`, 2–3 scenes)**: Show a real-world case, comparison, or 3-step actionable checklist.
5. **Act 5 — Crystalline Takeaway (`88–100%`, 1 scene)**: Close with one memorable concluding sentence and `0.8s` of poised visual breathing room.

---

## Autonomous Production, Audio & Rendering Pipeline

Execute the entire production locally inside **`d:\video-ai\contents\<project-slug>\`** (or **`d:\video-ai\contents\<series-slug>\<project-slug>\`** when `--series` is supplied; never place generated content folders directly in the workspace root) with zero reliance on external music files or manual video editors:

### 1. Self-Contained 48 kHz Audio Engine (`edit/build_audio.py`)
- **Voice-over**: Call `shared.tts_vieneu.build_scene_voices(scenes=SCENES, voice_dir=VOICE_DIR, total_duration=TOTAL_DURATION, template="creative/free-style-sfx", speed=1.10)` to generate per-scene `48,000 Hz` WAVs, `narration_track`, and exact `timing_records`.
- **Procedural Ambient Electronic Bed (`numpy` / `scipy`)**: Synthesize a clean stereo ambient electronic underscore directly in Python — warm low-passed detuned sine/triangle minor-9th chord pad (`cutoff ~650 Hz`) + subtle `100 BPM` soft sub-pulse, ducked `-18 dBFS` beneath speech.
- **Procedural Micro-SFX Library (`48,000 Hz`)**: Synthesize and place timecoded transients synced to `SCENES` visual events:
  - *UI click / tick*: `8ms` band-passed impulse (`2.2–5 kHz`, `-17 dBFS`) on badge/check reveals.
  - *Card pop*: `65ms` pitch-dropping sine (`320 -> 140 Hz`, `-15 dBFS`) on panel arrivals.
  - *Transition whoosh*: `260ms` swept bandpass noise (`400 -> 1800 -> 500 Hz`, `-18 dBFS`) on act transitions.
  - *Key reveal impact*: `380ms` soft sub-bass thump (`90 -> 42 Hz` exponential decay, `-14 dBFS`) + gentle high harmonic shimmer (`-20 dBFS`).
- **Outputs**: Write `assets/audio_master.wav` (peak-limited to `-1.0 dBFS`), `captions.srt`, `edit/audio-timing.json`, and `edit/timing-data.js` (`window.TIMING_DATA = ...`).

### 2. Deterministic Visual Timeline (`edit/timeline.html`)
- Build a standalone `1080×1920` HTML5 document loading `edit/timing-data.js`.
- Expose `window.waitAssetsReady()` (resolving once fonts and any optional local images finish loading) and `window.setFrameTime(t)` (computing active scene index, entrance/exit easing `0..1`, counter values, SVG `stroke-dashoffset`, and active subtitle purely from `t` in seconds).
- If AI image generation is available and helpful for 1–2 conceptual metaphors, generate clean **text-free** dark-navy editorial illustrations into `assets/images/` and frame them inside glassmorphic cards; otherwise render 100% crisp SVG/CSS vector diagrams.

### 3. Two-Pass Render & Visual Self-QA (`edit/render.py`)
1. **Preview Pass (`python edit/render.py preview`)**: Launch headless Chrome (`Playwright`, `viewport={"width": 1080, "height": 1920}`, `device_scale_factor=1`) on `timeline.html?render=1`, capture 6–8 key timestamps into `edit/_preview_checks/`, and inspect every sample frame (`read_file`) to fix any text overflow, low contrast, or card overlap.
2. **Full Render Pass (`python edit/render.py full`)**: Capture all `TOTAL_FRAMES = int(DURATION * 30)` frames across 6 parallel Chrome tabs, mux frames + `assets/audio_master.wav` via `imageio_ffmpeg` (`-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart`) into `exports/<project-slug>.mp4` and a dedicated cover thumbnail `exports/<project-slug>-cover.jpg`, remove temporary `_frames/`, call `shared.series_catalog.register_video_in_catalog(PROJECT_DIR, ...)`, inspect the final MP4, write `qa-report.md`, and re-sync `contents/video-list.md` + `contents/video-list.json`.

---

## Optional Prompt Skeleton for Text-Free Concept Illustration

Use **only** when a scene benefits from an illustrative metaphor plate inside a card (never ask an image model to render UI text or labels):

```text
Minimalist vertical 9:16 editorial vector-3D concept illustration on a deep midnight navy background (#07111F).
Subject: [single clean visual metaphor for the concept, e.g., glowing translucent neural network nodes filtering signal beams].
Palette: deep navy (#07111F, #0B1728), luminous cyan-teal (#28D7C5), restrained soft violet (#A78BFA), crisp studio rim lighting, generous dark negative space around edges.
Strict constraints: NO text, NO letters, NO numbers, NO fake UI screenshots, NO logos, NO clutter.
```

## Scene Design Checklist & Deliverables

Verify every scene in `script.md` and `storyboard.csv` specifies: time range, narrative act, chosen UI/diagram module, eyebrow + exact 1–2 line headline, spoken `vo` (with `<en>...</en>` tags where needed), display `captions`, deterministic motion, SFX cue, and verified source fact. Deliver the full project package (`source-notes.md`, `creative-brief.md`, `script.md`, `storyboard.csv`, `sfx-cue-sheet.md`, `captions.srt`, `edit/`, `exports/<project-slug>.mp4` and a dedicated cover thumbnail `exports/<project-slug>-cover.jpg`, and `qa-report.md`).
