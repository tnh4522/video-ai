# Template: creative/geo-map-explainer

## Intent

A high-retention **cartographic & 2.5D toy-diorama explainer** engineered for vertical short-form (`60–100 seconds`, `9:16`). It explains **real-world geographical quirks, infrastructure anomalies, borders, trade routes, engineering history, geopolitics, and economic path-dependence** by combining dynamic 2.5D maps, dual-era cartographic skins (modern satellite bathymetry vs. vintage shaded-relief atlas), charming soft-shaded "peg/pawn" character cutaways, bold yellow metric callouts, and rapid 2–5 word always-on subtitles.

Use this template when the subject involves:
- Geographical mysteries, unusual borders, split systems, or regional contrasts (*"Why X runs on two systems"*, *"Why this border looks like this"*, *"Why planes/ships avoid Y"*).
- Infrastructure, energy grids, railways, canals, subsea cables, urban planning, or supply chains.
- Historical accidents and **path dependence** — how a small decision 50–150 years ago locked in a massive modern quirk.
- Geopolitics, economics, demographics, or natural-disaster stress tests anchored in real places.

## Default settings

- **Duration**: 60–100 seconds (`75–95s` is ideal for Present Anomaly -> Historical Origin -> Crisis Stress-Test -> Callback Loop; `45–60s` for single-mechanism map stories).
- **Aspect ratio**: `9:16`.
- **Resolution**: `1080×1920` (master export).
- **Frame rate**: `30 fps`.
- **Language**: Source / user language (works equally well in English or Vietnamese; keep spoken sentences crisp, concrete, and jargon-free).
- **Narration**: Brisk, curious, slightly wry documentary storyteller; default playback speed `--speed 1.10` (`1.10x`, customizable e.g. `1.10x–1.15x` via `--speed`). For Vietnamese (`vi`), use **VieNeu-TTS** (`shared.tts_vieneu`) at 48 kHz with preset `"Hải Đăng"` by default (or `"Minh Đức"`, `"Trúc Ly"`, `"Thùy Dung"` when requested).
- **Captions**: **Always-on micro-chunk subtitles** (1 short centered line of 2–5 words per beat, synced tightly to speech).
- **Export**: MP4, H.264 (`yuv420p`, CRF 18) + AAC stereo audio (`48 kHz`, `192 kbps`).

---

## Art direction

### 1. Dual-Era Cartographic System + Cutaway Stages

The visual world alternates between **two map skins** (signaling Present vs. Past instantly without labels) punctuated every 20–30 seconds by **2.5D Toy-Stage Cutaways**:

#### Map Skin 1 — Modern Satellite Bathymetry (Present-Day Reality & Stress Tests)
- **Deep Ocean Bathymetry**: `#052C40` (abyssal trenches) -> `#07384F` -> `#093B53` -> `#0C4763` (open sea).
- **Coastal Shelf Rim Glow**: `#2E6073` -> `#518990` -> `#5E95A7` soft luminous halo hugging coastlines and islands so dark landmasses pop off the ocean.
- **Satellite Terrain**: Realistic dark olive-forest & mountain shaded relief (`#30301B` base greens, `#5A533E` highland ridges) with crisp `1.5–2px` white/cyan coastline strokes when highlighting regions.
- **Glowing Boundary / Network Lines**: `#FFF5D6` bright cream-white core (`3–4px`) with `12–20px` outer bloom in `#E5771B` or `#FEE430`.

#### Map Skin 2 — Vintage Shaded-Relief Atlas (Historical Origin Flashbacks)
- **Vintage Slate-Sage Sea**: `#556161` -> `#5D6E70` -> `#6C7775` (flat matte paper/atlas feel, subtle vignette).
- **Sepia Hillshade Terrain**: `#82715C` -> `#887863` -> `#938B7B` -> `#B29F86` warm monochrome embossed topography with dark etched coastlines (`#3A3D3B`).
- **Period Cartographic Typography**: Wide-tracked uppercase serif labels on water and territories (`S E A   O F   J A P A N`, `P A C I F I C   O C E A N`, historical exonyms where authentic).

#### Cutaway Diorama Stages (Humanizing Decisions & Consequences)
- Flat 2D architectural cross-sections with soft linear/radial lighting gradients and subtle floor perspective:
  - *Industrial / Victorian Hall*: `#734133` brick walls, `#6B4E37`–`#815E45` wood floorboards, `#CDD6D0` tall arched windows casting diagonal warm sunbeams (`rgba(255, 240, 200, 0.14)`).
  - *Institution / Parliament Chamber*: Tiered rows of silhouetted spectators in foreground (`#1E1B1B`), speaker podium in center; shift room palette (`#6B3F25` warm mahogany -> `#58574F` cracked post-war grey) via match-cut to show era changes instantly.
  - *Modern Urban Night Scene*: `#0D0E1A`–`#191C2D` night sky, `#33364A`–`#3B4261` flat geometric apartment towers, `#F8E4AC` warm glowing window rectangles that can toggle off (`#1E2030`) during blackouts/shocks.

#### Semantic Color Coding (Strict Consistency Rule)
- **System A (Warm Pole)**: `#E5771B` (neon-amber badge/line glow) + `#BC7832` (`55%` opacity territory fill).
- **System B (Cool Pole)**: `#389DE6` (electric-blue badge/line glow) + `#416B9A` (`55%` opacity territory fill).
- **Metric & Landmark Yellow**: `#FEE430` (all primary numbers, distances, capacities, population counts, and modern italic sea/river labels).
- **Hook / Crisis Red**: `#AB2129` (bold symbolic hook graphic) and `#FF7860` (negative delta badges like `-1/3`, fault cracks, hazard markers).

---

### 2. Signature 2.5D "Peg / Pawn" Character & Sprite System

Keep characters deliberately **simplified, iconic, and board-game tactile** — never uncanny realistic humans:

1. **Peg / Pawn Character Anatomy**:
   - **Torso**: Rounded bell / pawn / capsule silhouette with a flat bottom base (slides or pops onto maps and floors like a wooden game piece; no legs required).
   - **Head**: Clean circle/oval with soft radial 2.5D shading, subtle rosy cheek ovals (`rgba(235, 130, 120, 0.35)`), simple dark dot eyes (plus optional round wire glasses), and stubby pill-shaped arms that pivot at the shoulder (`±35deg`) to point or hold props.
   - **3 Expressive Mouth States** (swap cleanly on audio beats):
     - *Neutral / congenial smile*: small curved stroke.
     - *Speaking / curious*: small dark circle/oval.
     - *Comic shock / disaster / huge bill*: tall vertical dark-maroon rectangle/capsule (`height: 28px`) with simultaneous upward jump (`12px`)!
   - **Costume Coding**: Differentiate factions instantly via hats and color-matched suits (e.g., bowler hat + mustache vs. straw boater + glasses; blue hardhat vs. orange hardhat; white-shirt salaryman with tie).

2. **Tactile Map Sprites**:
   - Use crisp 2.5D front-elevation vector icons (`90–220px` wide) with soft drop-shadows placed directly over map regions:
     - Red-brick factories with smokestacks & glowing yellow arched windows.
     - Rotating spoked dynamo/turbine wheels with numeric plates (`[50]`, `[60]`) and miniature national flags.
     - Household/everyday object probes (e.g., a wall power socket pulsing concentric colored rings right over a territory).
     - Industrial substations (`60⇄50`), lattice pylons, lightning bolts, construction cranes, stylized wave crests, flying wax-sealed envelopes, and grids of tiny white person-pictograms (`40+` silhouettes) for population scale.

---

### 3. Three-Tier Typography & Always-On Micro-Captions

Never put paragraphs, bullet lists, or long headlines on the canvas. Use only three typographic elements:

1. **Tier 1 — Era & Date Stamps (Engraved Editorial Serif)**:
   - Font: `Playfair Display`, `Cormorant Garamond`, or `Newsreader` SemiBold (`84–112px` at `1080×1920`), `#FFFFFF` or `#F7F2E7` with `0 4px 16px rgba(0,0,0,0.55)` drop shadow.
   - Use exclusively for chronological anchors (`1890s`, `1895`, `1897`, `1939`, `1945`, `1965`, `March 2011`).
   - Animate major flashbacks as a **vertical rolling odometer** (`2025 -> 1960 -> 1890`).

2. **Tier 2 — Quantitative Callouts & Map Labels (Bold Geometric Sans)**:
   - Font: `Inter`, `Plus Jakarta Sans`, or `Montserrat` ExtraBold (`56–82px` for hero metrics; `30–40px` for secondary units/labels).
   - **Numbers always count or pop**: `25 mi -> 140 mi` (`#FEE430`) stacked above `40 km -> 225 km` (`#FFFFFF`); `16 million -> 40 million+`; `1.9 GW -> 2.1 GW`; fraction callouts (`1/20`, `-1/3`).
   - **Hydrography & Landmarks**: Bold italic `#FEE430` (`Sea of Japan`, `Pacific Ocean`, `Fuji River`) with dark shadow; city names in bold italic `#FFFFFF` (`Tokyo`, `Osaka`).

3. **Tier 3 — Always-On Micro-Chunk Subtitles (Narrative Carrier)**:
   - **Visibility**: **Always ON** from `00:00` to final frame (because scenes have no long display headlines).
   - **Chunk length**: Strictly **2 to 5 words** (or **4 to 8 Vietnamese syllables**) on a **single line** — never multi-sentence blocks! Cut every `0.8–1.6s` on natural phrase boundaries.
   - **Placement & Styling (`1080×1920`)**: Centered horizontally at `y ≈ 1380–1450px` (safe above Shorts/Reels UI), `Inter` or `Be Vietnam Pro` SemiBold `44–50px`, `#FFFFFF`, `1.5px` dark stroke + soft drop shadow (`0 3px 10px rgba(0,0,0,0.85)`) so it reads effortlessly over both bright land and dark ocean without needing a heavy background box.

---

## Reusable Scene & Camera Modules

Construct a 60–100s video from 12–18 brisk scenes using these signature building blocks:

1. **Symbolic Morph Map Hook (`0–5s`)**:
   - Open directly on a 2.5D pitched satellite map. Morph an iconic symbol (e.g., national flag circle, coin, plug, road sign) into the anomalous geographic boundary, pop `? ? ?` badges, and stage two peg characters physically failing to cross/connect across the line.

2. **Dual-Pole Object Probe (`5–11s`)**:
   - Pan to Side A (tint land `#BC7832`, place everyday object sprite pulsing `#E5771B` rings + metric badge), then pan to Side B (tint land `#416B9A`, pulse `#389DE6` rings + contrasting badge).

3. **Regional Zoom-Out Proof (`11–14s`)**:
   - Pull camera back to neighboring countries, popping uniform single-standard labels on each neighbor to prove the protagonist country's split is uniquely weird.

4. **Coast-to-Coast Ruler Callout (`14–18s`)**:
   - Draw a crisp white measurement line across the choke point while an oversized `#FEE430` distance counter rolls up to the final figure (with metric/imperial subtitle).

5. **CRT Scanline + Odometer Time-Rewind (`18–21s`)**:
   - Overlay subtle horizontal analog scanlines (`opacity: 0.25`), roll a large serif year counter backward, and cross-dissolve from Satellite Bathymetry to Vintage Shaded-Relief Atlas.

6. **Global Whip-Pan Supplier / Origin Hop (`26–38s`)**:
   - Place Character A on City A -> directional motion-blur whip-pan (`400ms` fast exponential ease) across continents to Foreign Country A (highlighted in System A color with animated machine + flag) -> whip-pan back -> repeat for City B to Foreign Country B in System B color (optionally firing a flying letter/ship sprite along the arc).

7. **2.5D Character Rationale Cutaway (`38–46s`)**:
   - Cut inside a period room: Character A proudly shows off Machine A -> short horizontal pan across a dividing pillar to Character B showing off Machine B -> wide shot showing why the incompatibility seemed harmless at first (e.g., both lightbulbs glow `=`).

8. **Network Contagion & Chokepoint Collision (`46–54s`)**:
   - Back on the vintage map, animate System A and System B territory polygons and glowing arterial lines expanding toward each other until they collide with a bright spark at a named geographic landmark (river, mountain pass, strait).

9. **Same-Camera Era Match-Cut (`54–63s`)**:
   - Stage opposing faction characters in an institutional room (`Year 1`), then hard-cut ONLY the room's wear/palette and clothing to `Year 2` (e.g., pre-war wood -> post-war rubble) before dropping an oversized cost/obstacle prop (`¥¥¥` / `$$$` scroll) that makes both characters gasp.

10. **Crisis Stress-Test & Bottleneck Sequence (`71–88s`)**:
    - Strike one side of the modern map with a visual shock (tsunami waves, drought, blockade, spike) + coral `-1/3` badge -> show abundant energy/supply icons surging on the healthy side -> choke them down to a trickle (`1/20`) at the border converters -> cut to a human-scale night scene (e.g., apartment windows clicking dark behind a stunned citizen).

11. **Full-Circle Toy Callback Outro (`90–98s`)**:
    - Briefly note modern mitigation upgrades (`2.1 GW -> 3 GW` + crane icons), then pull back to the full split country and pop the original 19th/20th-century peg characters back onto their cities holding witty visual props (e.g., shopping bags with foreign flags + white radial emphasis lines) to land a memorable one-line causal summary.

---

## Motion & Camera Kinetics

This style relies on **continuous spatial energy** — no frame ever sits completely frozen:

- **2.5D Map Camera Drift**: Apply subtle CSS/Canvas 3D perspective (`perspective(1100px) rotateX(14deg–22deg)`) on wide shots with a continuous `2%–4%` slow zoom or drift.
- **Whip-Pan Transitions**: Move between distant regions on the same world map via fast `350–450ms` cubic-bezier `(0.65, 0, 0.35, 1)` camera translations paired with directional horizontal/diagonal motion blur (`feGaussianBlur` along movement axis).
- **Sprite Pop-In Physics**: Characters, factories, converter stations, and flags scale from `0 -> 1.12 -> 1.0` over `240ms` (`cubic-bezier(0.34, 1.56, 0.64, 1)`) anchored at their bottom base.
- **Territory & Grid Growth**: Use SVG clip-path radial/polygon expansion (`800–1400ms`) paired with `stroke-dashoffset` glowing transmission arteries.
- **Radial Emphasis Bursts**: When highlighting upgrades or punchline characters, fire 8–12 short white radial lines outward (`scale 0.6 -> 1.25`, fade `1 -> 0` over `500ms`).

---

## Narrative recipe (The "Path-Dependence" 7-Act Loop)

Write in **short, concrete, active-voice clauses** (replace abstract nouns with physical actions: *"the power in the wall pulses 50 times a second"*, *"two cities went shopping in two different countries"*):

1. **Act 1 — The Invisible Line / Quirky Fact (`0–6s`)**: Drop straight onto the map. Show a bizarre present-day physical reality with zero intro fluff.
2. **Act 2 — Binary Contrast & Global Proof (`6–18s`)**: Contrast Side A vs. Side B with tangible numbers, zoom out to prove nowhere else does this, and pose the core *"How did this happen?"* question.
3. **Act 3 — Rewind to Innocent Origins (`18–38s`)**: Jump back in time (vintage map). Show two independent actors making completely reasonable, separate choices (`City A -> Supplier A`, `City B -> Supplier B`).
4. **Act 4 — Why Nobody Stopped It (`38–46s`)**: Use a playful character cutaway to show why the mismatch didn't matter at small scale.
5. **Act 5 — Expansion, Collision & Lock-In (`46–63s`)**: Grow both networks until they collide; show failed attempts to standardize when switching costs became astronomical.
6. **Act 6 — Patchwork Fix vs. Real-World Crisis (`63–88s`)**: Introduce the engineering workaround, then hit it with a major historical crisis to expose the hidden vulnerability and human cost.
7. **Act 7 — Modern Status & Deadpan Callback (`88–98s`)**: Acknowledge modern upgrades, confirm the quirk still exists today, and close with a witty one-sentence callback to Act 3.

---

## Sound design recipe

1. **Voice-over (`-14 LUFS`)**:
   - Crisp, energetic, conversational delivery; tight editing between sentences (`100–200ms` gaps) so momentum never sags, pausing `350ms` only before the time-machine question and the final punchline.
2. **Underscore (Ducked `-16dB` under VO)**:
   - Plucky investigative marimba / pizzicato strings / muted felt-piano ostinato (`108–120 BPM`).
   - Shift texture by act: curious minimal pulse (Hook) -> playful clockwork bounce (1890s origin comedy) -> tense low synth/cello drone (crisis stress-test) -> clean rhythmic button stop on the final word.
3. **Tactile & Cartographic SFX Cue Palette**:
   - **Map whip-pan**: Fast airy low-mid whoosh (`0.35s`) synced to camera throws.
   - **Time rewind**: Brief CRT static buzz + rapid mechanical reel/odometer clicks (`0.8s`).
   - **Sprite / character arrival**: Soft wooden/bubble *pop* (`0.12s`), pitched slightly differently for multiple items in a row.
   - **System pulses & networks**: Distinct pitched electrical hums (`50 Hz` vs `60 Hz`), rising power-line buzz during territory spread, sharp spark/zap on collision.
   - **Cutaway foley**: Mechanical wheel ratchet, lightbulb *ting!*, paper bill unfurl + comic vocal gasp, seismic low rumble + wave splash, heavy circuit-breaker *clunk* on blackouts.

---

## Autonomous Production, Audio & Rendering Pipeline

This template operates **100% autonomously** inside **`d:\video-ai\contents\<project-slug>\`** (or **`d:\video-ai\contents\<series-slug>\<project-slug>\`** when `--series` is supplied) from a raw geographical/infrastructure prompt to a verified `1080×1920` MP4 without needing external reference videos, stock audio, or manual GIS editors:

1. **Autonomous Geographic & Historical Fact Engine (`source-notes.md`)**:
   - Verify exact coordinates, distances (km/mi), capacities, historical dates, and causal chain before writing the 7-act script. Split spoken narration (`vo`, wrapping ambiguous short English loanwords in `<en>...</en>` for `VieNeu-TTS`) into crisp 2–5 word single-line `captions`.
2. **Self-Contained Cartographic & Peg-Character Engine (`edit/timeline.html`)**:
   - **Real Geography Layers**: Bundle real GeoJSON / Natural Earth vector country & province polygons (fetched via Python prep script or high-res SVG coastline paths) projected onto a `2048×2048+` virtual map stage so 2.5D perspective tilts (`perspective(1100px) rotateX(16deg)`) and deep camera zooms stay razor-sharp. Pair with clean text-free AI terrain plates when available, **or** render 100% procedural SVG/Canvas bathymetry (`#052C40 -> #0C4763` + `#5E95A7` `feGaussianBlur` coastal shelf glow + `#30301B` procedural `feTurbulence` relief) and vintage atlas skins (`#5D6E70` sea + `#938B7B` sepia hillshade) directly in code!
   - **Modular SVG Peg-Pawn & Sprite Library**: Render all peg/pawn characters (spherical shaded head, 3 swappable mouth states, period hats/suits, pivoting pill arms), factories, spinning dynamos, flags, substations, waves, and nighttime apartment window-blackout stages as crisp parametric SVG components.
   - **Deterministic Camera & Overlays**: Drive all whip-pans (with directional SVG `<feGaussianBlur stdDeviation="X,0">`), CRT scanline + rolling serif year odometers, `#E5771B` vs `#389DE6` territory growth, `#FEE430` counters, and `y ≈ 1410px` micro-captions purely from `window.setFrameTime(t)` and `window.TIMING_DATA`.
3. **Self-Contained 48 kHz Audio & Foley Synthesis (`edit/build_audio.py`)**:
   - Synthesize brisk narration via `shared.tts_vieneu.build_scene_voices(..., template="creative/geo-map-explainer", speed=1.10)`.
   - Synthesize a `114 BPM` investigative marimba / pizzicato ostinato (`fundamental + 4th harmonic` woody mallet decay) shifting texture across present-day, flashback comedy, and crisis acts (`-16 dBFS` under voice), plus timecoded whip-pan airy whooshes, CRT static + odometer clicks, bubble pops, pitched system hums, and breaker clunks -> export `assets/audio_master.wav`, `captions.srt`, `edit/audio-timing.json`, and `edit/timing-data.js`.
4. **Two-Pass Render & Self-QA (`edit/render.py`)**:
   - Run `python edit/render.py preview` to inspect 6–8 sample frames (`read_file`) checking map label legibility, binary color consistency, and micro-caption framing; fix any layout issue, then run `python edit/render.py full` (6 Chrome workers -> `imageio_ffmpeg` H.264 CRF 18 + AAC 192k -> `exports/<project-slug>.mp4` + cover image `exports/<project-slug>-cover.jpg`), call `shared.series_catalog.register_video_in_catalog(PROJECT_DIR, ...)`, write `qa-report.md`, and re-sync `contents/video-list.md` + `contents/video-list.json`.

---

## Prompt skeletons

### 1. Modern satellite bathymetry base map plate (Image generation — no text)

```text
Top-down clean geographic satellite relief and ocean bathymetry map of [target country/region, e.g., Japan and surrounding East Asian coastline], vertical cartographic plate.
Ocean style: deep rich marine blue bathymetry (#052C40 in deep trenches, #093B53 mid-ocean) with a smooth luminous cyan-teal continental shelf glow (#2E6073 to #5E95A7) hugging all coastlines.
Land style: crisp natural satellite shaded-relief topography with dark olive-green forests (#30301B) and subtle brown mountain ridge shadows.
Lighting: clean overhead cartographic hillshade, razor-sharp coastlines.
Strict constraints: NO text, NO city names, NO borders, NO grid lines, NO clouds, NO compass rose, NO UI elements.
```

### 2. Vintage 1890s shaded-relief atlas base plate (Image generation — no text)

```text
Top-down vintage 19th-century physical relief atlas map of [target country/region], vertical cartographic background plate.
Ocean style: flat muted slate-sage grey-teal paper tone (#5D6E70 to #6C7775) with subtle aged atlas vignette near edges.
Land style: monochrome warm sepia-tan 3D hillshade terrain (#82715C to #988672) with finely etched dark charcoal coastlines (#3A3D3B) and major rivers.
Style: authentic historical relief cartography, matte paper texture, high topographic clarity.
Strict constraints: NO text, NO printed words, NO latitude/longitude grid, NO compass rose, NO modern icons.
```

### 3. 2.5D architectural cutaway stage backdrop (Image generation — no text)

```text
Flat front-facing 2D editorial vector illustration of [e.g., an 1890s red-brick industrial power hall interior with tall arched paned windows and warm wooden floorboards / a tiered wooden parliament chamber with red carpet / a nighttime urban street crosswalk in front of dark-blue apartment buildings with glowing warm yellow rectangular windows], vertical 9:16 background stage.
Style: clean geometric vector art with soft 2.5D gradient shading, diagonal warm light beams, charming minimalist infographic aesthetic (Vox / Kurzgesagt / TooManyTabs style).
Composition: uncluttered open stage floor in the lower-middle third reserved for simplified pawn-style characters.
Strict constraints: NO characters, NO text, NO signage letters, NO realistic 3D rendering, NO clutter.
```

### 4. Peg / pawn character or mechanical sprite sheet (SVG or clean isolated PNG)

```text
Minimalist 2.5D soft-shaded vector board-game pawn character, front-facing, isolated on a solid neutral background.
Character: [e.g., 1890s Tokyo industrialist with black bowler hat, neat mustache, dark navy suit, red tie, and gold pocket-watch chain].
Proportions: spherical head with rosy cheeks and simple black dot eyes, bell-shaped legless pawn torso with a flat base, stubby rounded pill arms.
Style: smooth radial gradient shading, clean crisp edges, playful editorial infographic toy aesthetic.
Strict constraints: NO background scenery, NO text, NO legs/feet, NO realistic facial wrinkles.
```

---

## Scene design checklist

For every scene in `storyboard.csv` and `script.md`, specify:
1. **Time range & Narrative Act** (Acts 1–7).
2. **Environment Mode** (`Satellite Map`, `Vintage Relief Map`, or `2.5D Cutaway Stage`).
3. **Camera Action** (`2.5D pitched drift`, `zoom-in`, `zoom-out`, `motion-blur whip-pan to [target]`, or `locked cutaway match-cut`).
4. **Binary Color State** (which elements carry System A `#E5771B` vs. System B `#389DE6`, plus `#FEE430` metrics).
5. **Map Overlays / Sprites / Peg Character States** (exact icons, flags, mouth state, and animations).
6. **On-Map Labels & Counters** (exact serif year stamp, `#FEE430` counting metric, and landmark labels).
7. **Micro-Caption Chunks** (exact 2–5 word single-line subtitle splits synced to voice-over).
8. **Voice-over & Foley/Music Cues** (whip-pan whooshes, pops, electrical/mechanical foley).
9. **Factual Source Claim** verified in `source-notes.md`.

## Deliverables

At minimum: `source-notes.md`, `creative-brief.md`, `script.md` (with 2–5 word micro-caption chunks), `storyboard.csv`, `asset-prompts.md`, `sfx-cue-sheet.md`, `captions.srt`, and timeline/assembly code. When workspace rendering tools (HTML/SVG/Canvas timeline + Playwright + FFmpeg + TTS/SFX) are available, deliver and QA the rendered `1080×1920` MP4.
