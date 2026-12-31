# Template: creative/map-anthem-30s

## Intent

A high-energy, emotionally uplifting **"Country / City / Region in 30 Seconds" musical 3D-map showcase** (`30–42 seconds`, `9:16` vertical). Instead of a spoken lecture, an **original AI-generated pop-folk vocal anthem** (`Lyria 3.5` / `Lyria 3 Clip`, with automatic rhythmic-TTS fallback when offline) carries the viewer from North to South across a **3D-extruded white sculptural map**, popping interlocking **honeycomb hexagon icon clusters**, **glossy teardrop map pins**, **glowing transit lines**, **full-screen seasonal particles** (snow, neon bokeh, blossoms/lotus/leaves), a **waving 3D flag + giant geographic counter** on the chorus, and **1–2 word beat-synced lyric subtitles**.

Use this template when the user asks for:
- *"X in 30 seconds"* / *"Việt Nam trong 30 giây"* / *"Đài Loan trong 30 giây"* / *"Nhật Bản trong 30 giây"* country, province, island, or city showcases.
- Tourism, cultural pride, national/regional overview, or celebratory geography reels driven by music, landmarks, cuisine, and symbols.
- Fast-paced visual-anthem summaries of a place's geography, nature, transit, food, and soul.

## Default settings

- **Duration**: `32–40 seconds` (`~36s` sweet spot; `30s` exact when using `lyria-3-clip-preview`, or `35–42s` trimmed cleanly at the outro cadence when using `lyria-3.5`).
- **Aspect ratio**: `9:16`.
- **Resolution**: `1080×1920`.
- **Frame rate**: `30 fps`.
- **Language (`--language`)**: Matches the language of the user's prompt/source by default (Vietnamese lyrics + subtitles when prompted in Vietnamese; English lyrics + subtitles when prompted in English; or as overridden by `--language`).
- **Audio Mode (Music-First Pipeline)**:
  - **Primary (Vocal Anthem)**: Generate an original `30–40s` vocal song with custom `[Intro] / [Verse 1] / [Pre-Chorus] / [Chorus] / [Bridge] / [Outro]` lyrics using **`lyria-3.5`** (or `lyria-3-clip-preview` for exact `30s`) via `gemini-api music` or the `google-genai` SDK, blending modern anthemic pop drums with 1–2 signature traditional instruments of that place (e.g., *đàn tranh + sáo trúc* for Vietnam, *koto + shamisen* for Japan, *erhu + pipa* for Taiwan, *accordion/strings* for France).
  - **Timestamp Alignment**: Run `gemini-api transcribe -i song.mp3 --format json` (`gemini-3.5-transcribe`) to obtain exact word/phrase timestamps so every 1–2 word subtitle and hexagon pop snaps to the sung vocal!
  - **Offline Fallback (When `lyria-3.5` API is unavailable)**: Automatically synthesize rhythmic poetic lines using **VieNeu-TTS** (`shared.tts_vieneu`, `--speed 1.08`, preset `"Thiện Minh"` or `"Ngọc Linh"`) or `edge-tts` over a programmatic `120 BPM` anthemic folk-pop beat (`build_audio.py`), and disclose the TTS-anthem fallback in the summary.
- **Captions**: **Always-on 1–2 word beat-synced lyric pops** in the lower-middle zone (`y ≈ 1200px`).
- **Export**: MP4, H.264 (`yuv420p`, CRF 18) + AAC stereo audio (`48 kHz`, `192 kbps`).

---

## Art Direction & Visual Architecture (`1080×1920`)

### 1. Base Map & 3D Extruded Hero Slab

1. **Deep Sapphire Bathymetry & Muted Neighbors**:
   - Ocean palette: `#002C53` (abyssal trenches) -> `#003662` -> `#084773` (mid-ocean) -> `#18597B` (continental shelf).
   - Neighboring countries (if visible at frame edges): dark muted satellite olive-green (`#2D4C33`–`#493929`) with zero labels so the hero country commands 100% of attention.
2. **3D Extruded White Sculptural Country Map**:
   - Render the target country/region as a raised 3D architectural slab:
     - **Top surface**: crisp matte snow-white `#ECEEF0`–`#F7F8FA`.
     - **3D extrusion side wall**: `14–20px` downward/rightward bevel in cool slate `#8E99A2`–`#6E7A84` + soft deep-navy drop shadow (`0 22px 38px rgba(0, 18, 42, 0.72)`) onto the ocean floor.
   - **Dynamic Surface Fills**:
     - *Sovereign / Chorus state*: Mask the country's iconic flag motif onto the central landmass (e.g., `#C71D25` crimson sun-disc for Japan; `#DA251D` crimson with `#FFD700` star for Vietnam).
     - *Regional spotlight state*: Highlight the active northern/central/southern province or island group in vivid crimson (`#E22B38`) or warm amber while keeping the rest of the country crisp white.
     - *Seasonal / Pre-Chorus blush*: Tint the entire landmass softly to match the poetic verse (e.g., `#F7A8CB` sakura pink, `#F6D365` golden harvest rice, or `#A1DFC8` emerald highlands).

### 2. Dual Pop-Up Icon Badge System

Never place raw floating PNGs directly on the map; frame every cultural/landmark icon inside one of two tactile badge geometries:

1. **Pointy-Topped Honeycomb Hexagons (`210–250px` diameter)**:
   - Outer colored border (`14px`), crisp inner white pinstripe (`3px`), clean white interior (`#FFFFFF`), and deep drop shadow (`0 16px 32px rgba(0,0,0,0.45)`).
   - **Interlocking Cluster Layouts**:
     - *Single hero hex*: Centered on a feature (e.g., mountain peak in `#1E75E5` blue, high-speed train in `#2AB3E6` cyan) over soft white cloud puffs.
     - *3-Hex Triad (Metropolis Verse)*: 1 top hex + 2 bottom interlocking hexes (e.g., `#F2C21A` gold street food + `#F04E98` pink tower + `#E62E2D` red lantern).
     - *4-Hex Diamond (Cultural Soul Bridge)*: Top (`#F2C21A` gold heritage/warrior), Left (`#23272E` charcoal craft/history), Right (`#F27D16` orange signature dish), Bottom (`#2E944B` green tea/coffee/spirit).
2. **Glossy Teardrop Map Pins (`180–225px` tall)**:
   - Vivid solid pin body (`#4A90E2` ice blue, `#F57C00` sun orange, `#E53935` temple red, `#FBC02D` lucky gold) with a circular `#FFFFFF` inner window framing regional wildlife, guardians, temples, or folk mascots.
   - Tip points accurately to the geographic coordinate on the 3D map.

### 3. Six Environmental & Celebratory FX Layers

1. **Northern / Highland Weather**: Gently falling white snow dots (`35–50` particles) + translucent drifting cloud puffs around high peaks.
2. **Glowing Transit / River Artery**: High-contrast neon path (`4px` `#FFF59D` core + `14px` `#FF3D00` outer glow) shooting rapidly (`stroke-dashoffset` over `1.2s`) between major cities while a train/plane/ship hex badge tracks along it.
3. **Metropolis Neon Bokeh**: `20–30` small glowing cyan/magenta/amber circles pulsing softly around the capital bay/delta during the city-lights line.
4. **Full-Screen Poetic Petals / Leaves**: `35–55` stylized petals/blossoms/leaves drifting diagonally across the entire `1080×1920` viewport during the Pre-Chorus, ending with a `250ms` soft white bloom flash (`rgba(255,255,255,0.65) -> 0`) right on the Chorus downbeat!
5. **Chorus Sovereign Spectacle**:
   - **3D Waving Flag on Flagpole**: Metallic pole with golden finial planted at the capital; flag waves smoothly via sinusoidal displacement.
   - **Rotating Sunburst / Sovereign Rays**: 16–20 semi-transparent rays (`opacity: 0.20` in the flag's primary color) rotating slowly (`8deg/s`) *behind* the 3D white map slab.
   - **Giant Top Counter + Twinkling `+` Sparkles**: ExtraBold `#DB4949` or `#FEE430` counting number (`y ≈ 260–420px`, `108–128px`) above `#FFFFFF` uppercase unit (`ISLANDS`, `KM BỜ BIỂN`, `TỈNH THÀNH`, `YEARS OF HERITAGE`) while crisp white `+` crosses twinkle along coastlines/islands.
6. **Monumental Finale Landmark (`Last 3.5s`)**:
   - A large (`480–580px` wide) iconic national gate/monument rises smoothly center-frame over soft clouds with a warm golden radial halo (`rgba(255, 230, 165, 0.6)`) on the final sustained vocal note.

### 4. Beat-Synced 1–2 Word Lyric Subtitles

- **Placement**: Centered horizontally at `y ≈ 1180–1250px` (consistent anchor point below central map badges).
- **Font**: `Montserrat`, `Plus Jakarta Sans`, `Poppins`, or `Be Vietnam Pro` **ExtraBold / Black** (`62–72px`).
- **Styling**: `#FFFFFF` fill, crisp black stroke (`2.5px` / multi-directional text-shadow `0 4px 14px rgba(0,0,0,0.85)`) so lyrics pop cleanly over ocean, white 3D land, and blossoms alike.
- **Chunking Rule**: Strictly **1 to 3 words** (or **2 to 4 Vietnamese syllables**) per beat! Never show full lyric lines at once. Pop each chunk with `scale(0.86 -> 1.0)` over `110ms`.

---

## 5-Part Songwriting & Visual Blueprint (`~35–38s`)

Write tight, singable, rhyming lyrics (`8–12` lines total, strong trochaic/iambic meter) before generating music:

1. **`[Intro]` (`0.0–1.5s`)**:
   - Signature traditional instrument riff + big drum hit.
   - Visual: 3D extruded country map rises with slight camera tilt (`perspective(1100px) rotateX(14deg)`).
2. **`[Verse 1]` — North-to-South & Modern Pulse (`1.5–13.5s`, 3–4 lines)**:
   - *Line 1 (`1.5–5.5s`)*: Northern frontier to Southern islands/cape (snow/mist + Northern pin -> sunny coast + Southern pin).
   - *Line 2 (`5.5–9.5s`)*: Sacred mountain/river + high-speed rail/artery shooting across the map.
   - *Line 3 (`9.5–13.5s`)*: Bustling capital/metropolis lights -> **3-hexagon triad** pops beat-by-beat.
3. **`[Pre-Chorus]` — Poetic Nature & Atmosphere (`13.5–18.5s`, 1–2 soaring lines)**:
   - Full-screen drifting blossoms/petals + map color blush + 2–3 nature/heritage badges -> dreamy white flash into Chorus!
4. **`[Chorus]` — Anthemic Pride & Signature Number (`18.5–26.5s`, 2 big belting lines)**:
   - *"This is [Place], [iconic epithet]! [Big geographic number] beating as one!"*
   - Visual: Waving 3D flag + rotating sovereign rays + rapid top counter + twinkling `+` coastal sparkles.
5. **`[Bridge]` + `[Outro]` — Cultural Soul & "Take Me Home" (`26.5–37.5s`, 2–3 lines)**:
   - **4-hexagon diamond** pops in (`1 -> 2 -> 3 -> 4`) pairing warrior/history, craft, iconic cuisine, and spiritual drink/art -> 2 folk pins -> monumental glowing heritage gate rises on *"…take me home"* / *"…quê hương ơi"*.

---

## Music Generation & Alignment Workflow

### Step 1 — Generate Vocal Anthem with `lyria-3.5` (Preferred)

Use `gemini-api music` (or `google-genai` `client.interactions.create(model="lyria-3.5", ...)`):

```text
Upbeat, cinematic pop-folk anthem, 122 BPM, soaring clear Female Soprano (or energetic Male Tenor) lead vocals, blending [traditional instruments of the country, e.g., Japanese koto, shamisen, and taiko drums / Vietnamese đàn tranh, bamboo flute, and ceremonial drums] with crisp modern pop percussion, warm bass, and an uplifting stadium chorus. Total duration around 36 seconds, ending on a clean sustained final chord.

Lyrics:

[Intro]
(Instrumental hook)

[Verse 1]
[Line 1: North to South contrast]
[Line 2: Iconic peak + fast transit]
[Line 3: Capital city lights]

[Pre-Chorus]
[Line 4: Slow poetic seasonal/blossom image]

[Chorus]
[Line 5: This is <Country>, <iconic title>]
[Line 6: <Geographic number/stat> beating as one]

[Bridge]
[Line 7: 3 cultural/food/spirit nouns matching the 4-hex diamond]

[Outro]
[Line 8: <Country name>, take me home]
```

### Step 2 — Extract Exact Word Timestamps

Run `gemini-3.5-transcribe` (via `gemini-api transcribe -i assets/music/anthem.mp3 --format srt --out captions.srt` or `--format json`) and inspect the audio waveform envelope in Python (`scipy`/`numpy`) to lock `audio-timing.json` cues to the exact millisecond of each sung word and drum hit!

### Step 3 — Automatic Offline Fallback (If Music API Auth Is Unavailable)

If `gemini-api music` fails due to missing API credentials/quota:
1. Synthesize the rhythmic verse/chorus lines cleanly at `48,000 Hz` using `shared.tts_vieneu` (for Vietnamese) or `edge-tts` (for English).
2. Synthesize an energetic `122 BPM` stereo folk-pop instrumental backing track in `build_audio.py` (plucked pentatonic arpeggios + kick/snare/clap + chorus sub-bass + crash cymbals) ducked cleanly under the vocal.
3. Disclose in the final report that the rhythmic-TTS anthem fallback was used.

---

## Autonomous Production, Audio & Rendering Pipeline

This template executes **100% autonomously** inside **`d:\video-ai\contents\<project-slug>\`** (or **`d:\video-ai\contents\<series-slug>\<project-slug>\`** when `--series` is supplied) from a country/region/city prompt (e.g., `"Việt Nam trong 30 giây"`, `"Taiwan in 30 seconds"`) to a finished `1080×1920` musical MP4:

1. **Autonomous Geographic & Cultural Curation (`source-notes.md` & `script.md`)**:
   - Research and verify exact geographic poles (North-to-South / Highlands-to-Islands), iconic peak/bay, main high-speed transit/river corridor, capital triad (architecture, street atmosphere, cuisine), seasonal blossom/flower symbol, 1 accurate sovereign headline number (islands, km of coastline, provinces, heritage years), 4 cultural-soul symbols, and 1 monumental closing gateway.
   - Author tight, singable 5-part rhyming lyrics (`[Intro]`, `[Verse 1]`, `[Pre-Chorus]`, `[Chorus]`, `[Bridge]`, `[Outro]`) in the target language.
2. **Dual-Mode Autonomous Audio Engine (`edit/build_audio.py` -> `assets/audio_master.wav`, `edit/timing-data.js`)**:
   - **Mode A (Vocal Song via `lyria-3.5`)**: Call `gemini-api music` / `google-genai` (`lyria-3.5` or `lyria-3-clip-preview`), resample output to `48,000 Hz` stereo WAV, and extract word timestamps via `gemini-3.5-transcribe` + waveform onset detection.
   - **Mode B (100% Offline Fallback)**: If music API credentials are unavailable, synthesize rhythmic poetic vocals with `shared.tts_vieneu` (wrapping any English loanwords in `<en>...</en>`) or `edge-tts`, layered over a rich procedural `122 BPM` stereo folk-pop anthem generated in `numpy`/`scipy` (pentatonic plucked lead + kick/snare/clap + chorus bass + cymbal swells + badge-pop chimes).
3. **Self-Contained 3D Extruded Map & Vector Badge Engine (`edit/timeline.html`)**:
   - **3D Extruded Country Slab**: Project real GeoJSON country/province boundaries into SVG and stack 16 vertical bevel offset layers (`dy = 1..16px` in `#8E99A2` + deep ocean drop shadow) beneath the `#F4F6F8` top face over a procedural `#002C53 -> #18597B` sapphire bathymetry canvas (or optional AI bathymetry plate).
   - **Honeycomb Hexagons & Teardrop Pins**: Frame either generated isolated 2.5D icons (`assets/images/`) **or** crisp multi-layered custom SVG cultural illustrations inside double-bordered `<polygon>` hexagons and teardrop pins so production succeeds cleanly online or offline.
   - **Deterministic Beat Choreography**: Drive snow, glowing transit `stroke-dashoffset`, neon bokeh, diagonal petals, chorus white flash, sinusoidal waving 3D flag, rotating sunburst rays, top stat counter, coastal `+` sparkles, and `y ≈ 1200px` 1–2 word ExtraBold lyric pops purely from `window.setFrameTime(t)`.
4. **Two-Pass Render & Self-QA (`edit/render.py`)**:
   - Run `python edit/render.py preview` to inspect keyframe JPEGs (`read_file`) across Intro, Triad, Petals, Chorus Counter, 4-Hex Diamond, and Finale Gate; fix any badge overlap or clipping, then run `python edit/render.py full` (`seek2mp4` via `shared.seek2mp4_renderer.render_video` -> H.264 + AAC 192k -> `exports/<project-slug>.mp4` + cover image `exports/<project-slug>-cover.jpg`), call `shared.series_catalog.register_video_in_catalog(PROJECT_DIR, ...)`, write `qa-report.md`, and re-sync `contents/video-list.md` + `contents/video-list.json`.

---

## Prompt Skeletons for Visual Assets

### 1. Deep ocean bathymetry background plate (Image generation — no text)

```text
Vertical 9:16 top-down cartographic ocean bathymetry background plate of [target region's surrounding sea, with muted dark olive-green neighboring mainland only at the far edge if geographically present].
Ocean style: rich deep sapphire and cobalt marine bathymetry (#002C53 deep ocean trenches, #003A68 mid-ocean, #18597B continental shelf ridges) with realistic underwater topographic shading.
Strict constraints: leave the central ocean clean (the 3D white extruded country map will be composited on top); NO text, NO borders, NO labels, NO clouds, NO compass rose.
```

### 2. Cultural / landmark icon for Hexagon & Map-Pin badges (Image generation — isolated)

```text
Vibrant, clean 2.5D editorial icon illustration of [specific cultural symbol, e.g., Mount Fuji with snow cap / Shinkansen bullet train nose / steaming bowl of ramen / vermilion Torii gate / Khuê Văn Các pavilion / bowl of Vietnamese phở / nón lá & lotus], centered on a pure solid white background (#FFFFFF).
Style: crisp vector-like edges, rich saturated colors, subtle soft studio shading, instantly recognizable at thumbnail size on a mobile screen.
Strict constraints: single isolated object centered with 15% white margin on all sides; NO text, NO letters, NO complex background scenery, NO outer frame.
```

---

## Scene Design Checklist

For every musical bar/section in `storyboard.csv` and `script.md`, specify:
1. **Time range & Song Section** (`Intro`, `Verse 1A–C`, `Pre-Chorus`, `Chorus`, `Bridge`, `Outro`).
2. **Sung Lyric Line & 1–2 Word Subtitle Splits** (with exact beat timestamps).
3. **3D Map State & Camera Transform** (pan/zoom target, highlighted region polygon & color).
4. **Hexagon / Teardrop Pin Pop-Ups** (badge geometry, ring color hex, icon subject, cluster position).
5. **Environmental / Celebratory FX** (snow, glowing rail path, neon bokeh, petals, sunburst rays, waving flag, top stat counter).
6. **Factual Geographic / Cultural Basis** verified in `source-notes.md` (e.g., exact island count, coastline length, regional location accuracy).

## Deliverables

At minimum: `source-notes.md` (verified geographic stats & regional icon mapping), `creative-brief.md`, `script.md` (complete song lyrics + beat-by-beat 1–2 word subtitle table), `storyboard.csv`, `asset-prompts.md`, `sfx-cue-sheet.md`, `captions.srt`, and `edit/` timeline/audio/render scripts. When workspace tools are available, generate the vocal anthem (or rhythmic fallback), align timestamps, and render + QA the `1080×1920` `30 fps` MP4.
