# Template: creative/heritage-explainer

## Intent

A cinematic, editorial short-form explainer tailored for **history, literature, etymology, cultural heritage, classical texts, dynastic stories, and national/folk memory**. Instead of cold SaaS UI cards, it combines atmospheric flat-vector silhouette dioramas, aged parchment cartography, classical calligraphy/Hán–Nôm glyphs, distressed royal seals (*ấn triện*), symmetrical comparative tablets, literary serif typography, traditional chamber instrumentation, and tactile foley/SFX.

Use this template when the subject involves:
- Historical events, figures, uprisings, battles, or geopolitical shifts.
- Classical literature, poetry, proclamations, idioms, or etymology (*giải mã chữ nghĩa, điển tích*).
- Cultural traditions, philosophy, religion, architecture, or book/chronicle excerpts.
- Explanatory storytelling that benefits from gravitas, warmth, and scholarly clarity rather than tech-product UI.

## Default settings

- **Duration**: 60–95 seconds (75–90 seconds is ideal for two-layer historical/literary breakdowns; 45–60 seconds for single-concept stories).
- **Aspect ratio**: `9:16`.
- **Resolution**: `1080×1920` (master export).
- **Frame rate**: `30 fps`.
- **Language**: Vietnamese by default (or source/user language), supporting dual-script scholarly annotations (e.g., Quốc ngữ + Hán–Nôm / classical script when historically relevant).
- **Narration**: Composed, resonant storyteller voice (warm baritone or expressive alto); default playback speed `--speed 1.10` (`1.10x`, with optional `1.0x` per-scene override on solemn opening/closing poetry) and deliberate pauses before twists and classical quotes. For Vietnamese (`vi`), use **VieNeu-TTS** (`shared.tts_vieneu`) at 48 kHz with preset `"Thiện Minh"` by default (or `"Thiền Tâm Đức"`, `"Ngọc Linh"`, `"Thái Sơn"`, `"Quang Sơn"` when requested).
- **Captions**: **Context-aware smart captions** (enabled on diagram/map/timeline scenes; suppressed on scenes where the main serif display text already shows the exact spoken line).
- **Export**: MP4, H.264 (`yuv420p`, CRF 18) + AAC stereo audio (`48 kHz`, `192 kbps`).

---

## Art direction

### 1. Four-World Color System

Unlike single-background tech explainers, `creative/heritage-explainer` moves intentionally across **four complementary atmospheric worlds** according to narrative function:

#### World A — Dawn / Dusk Riverscape (Bookends & Heroic Dioramas)
- Deep foreground silhouette / riverbank: `#0F0F14`, `#1A171C`, `#221621`
- Midground layered mountains / pagodas: `#352126`, `#4B2F30`, `#5C4539`, `#7F4D44`
- Horizon sunset / dawn glow: `#976953`, `#C87D52`, `#E89B54`
- Use for: Poetic opening, heroic historical action (e.g., uprisings, voyages, battles), and proud thematic closing + blurred CTA card.

#### World B — Dark Lacquer & Ember (Artifacts, Paradoxes & Symmetrical Comparisons)
- Mahogany / charcoal base: `#0A0405`, `#100606`, `#160806`
- Radial center glow (warm walnut or deep crimson): `#2F1C10`, `#361910`, `#38130D`
- Ambient texture: subtle vignette + sparse, slow-drifting golden dust motes (`rgba(251, 202, 116, 0.18)`).
- Use for: Scroll/book reveals, `"Nhưng khoan…"` paradox hooks, structural thesis splits, and symmetrical dynasty/concept comparisons.

#### World C — Aged Parchment & Sumi-Ink (Maps, Timelines & Folk Memory)
- Aged *giấy dó* / rice-paper ground: `#E5CFA6`, `#E2D4B9`, `#D7C299`
- Layered ink-wash mountains / terrain shading: `#93846B`, `#796B53`, `#5F5547`, `#504236`
- Muted celadon-slate water (for maps): `#5B5442`, `#6E7368` with fine hand-drawn wave arcs.
- Faint giant background watermark glyph (`5–8%` opacity in `#8C755B`).
- Use for: Historical cartography, multi-date timelines, royal seal progressions, and folkloric/lexical accumulation.

#### World D — Celestial Night Indigo (Etymology, Sacred Aura & Irony)
- Deep night indigo gradient: `#090911` -> `#1D1E37` -> `#2D2C4C`
- Volumetric light burst: soft radial golden rays (`rgba(251, 202, 116, 0.22)`) behind a central symbol/character.
- Use for: Etymological breakdowns, philosophical ideals, or dramatic reversals where an exalted concept is subverted.

#### Semantic Accent Palette (Consistent Across All Worlds)
- **Imperial Gold** (`#FBCA74` bright, `#E6C47A` standard, `#B49954` metallic button): canonical titles, timelines, arrows, sovereign dignity, key highlighted phrases.
- **Vermilion / Cinnabar Red** (`#D62E12`): focal conflict glyphs, hand-drawn circles, strike-through slashes, battle banners, invasion arrows.
- **Royal Seal Crimson** (`#C93A17`): square/rectangular *ấn triện* stamps with distressed ink texture and off-white carved script.
- **Parchment Ivory** (`#F5ECD8` / `#EFE4CE`): primary serif headline and quote text on dark worlds.
- **Ink Espresso** (`#23170F` / `#3A281C`): primary serif headline and label text on parchment worlds.
- **Comparative Dual-Tone**: Crimson-gold lacquer (`#7A2118` + `#E6C47A` trim) vs. Cool Slate-Blue (`#2B3E52` + `#A8B8C8` trim) when contrasting home/protagonist lineage against external/counterpart lineage.

---

### 2. Typography & Dual-Script Hierarchy

1. **Primary Display & Literary Quotes (Serif)**:
   - Use a high-contrast editorial serif with full Vietnamese diacritic support (`Noto Serif`, `Playfair Display`, `Cormorant Garamond`, or `Newsreader`).
   - Sizing (at `1080×1920`): `52–72px` bold/semibold for headlines; `44–56px` regular/medium for multi-line poetry or chronicle quotes; line-height `1.32–1.42`.
   - Keep line breaks poetic and phrase-based (never orphan a single word at the end of a quote).

2. **Eyebrow / Kicker Markers (`── LABEL ──`)**:
   - Placed in the upper third (`y ≈ 180–260px`) to frame context before the main visual/headline.
   - Format: uppercase sans-serif or small-caps serif (`22–26px`, letter-spacing `0.18em–0.25em`), flanked symmetrically by thin `40–70px` horizontal hairlines (`1.5px` solid gold `#C8A96A` or crimson `#C93A17`).
   - Examples: `── SỬ CŨ CHÉP ──`, `── TẦNG THỨ NHẤT ──`, `── TƯƠNG TRUYỀN BÀ NÓI ──`, `── NGHE KỸ CÂU NÀY ──`.

3. **Monumental Glyphs, Calligraphy & Seals**:
   - When the subject involves East Asian / Vietnamese history or etymology, use authentic classical serif/calligraphy fonts (`Noto Serif TC`, `KaiTi`, `Ma Shan Zheng`) at `160–340px` as sculptural centerpieces, tablet inscriptions, or faint background watermarks.
   - Pair every classical character with a clear Quốc ngữ reading + concise gloss underneath (e.g., `明` -> `MINH` -> `日 mặt trời + 月 mặt trăng = ánh sáng`).
   - **Strict accuracy rule**: Never ask an AI image generator to draw Hán–Nôm or Vietnamese text. Render all characters, seals, and labels programmatically (HTML/CSS/SVG/Canvas) using verified Unicode strings.

4. **Smart Captioning Rule (Anti-Clutter Principle)**:
   - **Mode OFF (Quote-Driven Scenes)**: When the spoken narration is already rendered verbatim as the centerpiece quote, hook question, or climax statement on screen, **hide the bottom subtitle** so the viewer's eye stays on the main typography.
   - **Mode ON (Diagram-Driven Scenes)**: When the screen holds maps, timelines, glyph splits, counters, or tablet grids while narration explains nuance, render clean 1–2 line subtitles in the lower safe zone (`y ≈ 1540–1680px`, `Be Vietnam Pro` or `Inter`, `40–44px` medium, `#FFFFFF` with `0 3px 12px rgba(0,0,0,0.85)` shadow).

---

## Reusable Scene Archetypes (Visual Vocabulary)

Build each storyboard by combining 8–14 shots chosen from these proven modules:

1. **Poetic Landscape Bookend**:
   - Flat-vector layered sunset/dawn landscape (pagoda/village/mountains/river reflection + subtle drifting birds or swaying reeds).
   - Eyebrow attribution at top + 2-line canonical quote revealing phrase-by-phrase. Re-use at the end of the video for thematic closure.

2. **Sacred Artifact Spotlight**:
   - Hanging scroll (*trục cuốn* with brocade borders and wooden rollers), thread-bound historical chronicle (*sách cổ đóng chỉ*) beside a flickering wax candle, bronze drum, or stone stele centered over a dark radial glow.

3. **The `"Nhưng khoan…"` Zoom & Paradox Hook**:
   - Camera pushes into the artifact; an animated vermilion stroke circles a single surprising word/symbol.
   - Background blurs (`blur(10px)` + dark overlay) while a crisp serif question appears at top and a side-by-side `Concept A ? Concept B` visual contrast illuminates below.

4. **Glyph Split & Span Roadmap**:
   - One giant centerpiece symbol/word splits smoothly left and right into `Layer 1` and `Layer 2`.
   - Below, a horizontal golden timeline bar draws between two endpoints (`Era 1 ●────── span label ──────● Era 2`).

5. **Aged Parchment Cartography**:
   - Hand-drawn coastline separating warm parchment land from celadon-slate sea with subtle wave lines.
   - Color-tinted regions fade in with dual-script labels; a curved vermilion arrow (`stroke-dashoffset` animation) traces migration, rule, trade, or campaign direction into the target territory.

6. **Heroic Silhouette Diorama**:
   - High-contrast black foreground cliff/figure (warrior, scholar, ship, war elephant) silhouetted against golden-hour mountain rays, accented **only** by saturated vermilion flags/details and dynamic environmental silhouettes (waves, ships, mythical beast).
   - Multi-line quote builds cumulatively in the upper sky space.

7. **Consequence Counter & Horizon Procession**:
   - Large animated serif numeral at top (`0 -> 1.000+`) with eyebrow context, paired with a silhouette frieze of people/ships/artifacts moving slowly across the lower horizon.

8. **Lexical Echo -> Crystallized Stamp**:
   - Small, low-opacity phrases fade in at staggered coordinates across a misty parchment canvas (representing oral tradition / spreading rumor across time), then collapse/converge into a single bold crimson title with subtle ember particles.

9. **Etymological Breakdown -> Strike-Through -> Dual-Target Tree**:
   - Sub-beat A: Giant radiant glyph + component formula (`Part 1 + Part 2 = Meaning`).
   - Sub-beat B: Sharp diagonal vermilion slash crosses out the faded old glyph as the true/subversive glyph slams over it.
   - Sub-beat C: Two curved golden arrows branch downward from the central glyph to two miniature icon badges summarizing the dual meaning.

10. **Symmetrical Comparative Matrix + Outlier Slam**:
    - Two parallel horizontal rows of 3–4 arched tablets or badges (`── ĐẠI VIỆT ──` in crimson-gold vs. `── PHƯƠNG BẮC ──` in slate-blue), appearing rhythmically one-by-one on spoken beats, linked by `══ ĐƯỢC KỂ NGANG HÀNG ══`.
    - Row shifts left to expose an empty dashed `[ ? ]` slot; camera punches in (`1.0 -> 1.18x`) as a crooked, distressed red seal stamp (`rotate(-5deg)`) slams onto `[ ? ]`.

11. **Blurred Landscape Poll & Funnel End-Card**:
    - Opening landscape blurred (`blur(14px)`) and darkened (`rgba(12, 6, 8, 0.55)`) with floating gold dust.
    - Reflective viewer question + 2 numbered rounded option pills (`① OPTION A`, `② OPTION B`) + `── VIẾT VÀO BÌNH LUẬN NHÉ ──`.
    - Optional metallic-gold pill CTA (`▶ XEM VIDEO ĐẦY ĐỦ`) + animated downward chevrons (`︾`) above the bottom platform UI margin (`y ≈ 1380–1580px`).

---

## Motion language

Keep motion dignified, deliberate, and synced to spoken phrasing:

- **Serif quote lines**: Fade `0 -> 1` + upward drift `14px -> 0` over `450–600ms` (`cubic-bezier(0.22, 1, 0.36, 1)`), staggered line-by-line with narration.
- **Hand-drawn circle / arrow / timeline**: SVG `stroke-dashoffset` draw over `400–700ms` with ease-out; arrow tip appears at `90%` path completion.
- **Royal seal / outlier stamp slam**: Scale `1.85 -> 1.0` over `180ms` (`cubic-bezier(0.16, 1, 0.3, 1)`), slight rotation (`-3deg` to `-6deg`), micro screen-nudge (`2–3px` for `80ms`), and subtle crimson dust puff.
- **Glyph split**: Single centered glyph duplicates and translates horizontally to `±220px` over `550ms` (`easeInOutCubic`).
- **Tablet sequence**: Sequential upward rise (`20px -> 0` + fade `300ms`) locked tightly to each listed name in the voice-over.
- **Environmental life**: Continuous subtle motion in diorama scenes — water shimmer, slow cloud/mist drift, gently waving banners, flickering candle flame (`scaleY` oscillation), and sparse rising embers (`15–30` particles max, never noisy).
- **Transitions**: `350–500ms` cross-dissolves or dip-to-dark-ember between thematic worlds; crisp zoom-blur transition when diving inside an artifact (`00:08` style); punch-in cut on dramatic slams.
- **Avoid**: Bouncy cartoon springs, neon cyberpunk glows, glitch effects, fast TikTok whip-spins, or spinning 3D text.

---

## Narrative recipe (The "Micro-Anomaly" 7-Act Arc)

Structure scripts around an intriguing question hidden inside something familiar (target `75–90s`, scale proportionally for `60s`):

1. **Act 1 — Canonical Resonance (`0–8s`)**: Open with an iconic quote, scene, or revered cultural work. Establish beauty and authority immediately.
2. **Act 2 — The `"Nhưng khoan…"` Pivot (`8–12s`)**: Interrupt with a sharp observation or paradox about *one specific word, title, date, or detail* that most people overlook.
3. **Act 3 — Structural Blueprint (`12–16s`)**: Promise a crisp, structured answer (e.g., *"Đằng sau chữ ấy là hai tầng nghĩa, cách nhau hơn 1.000 năm"*).
4. **Act 4 — Layer 1: Historical Roots & Lived Drama (`16–45s`)**: Ground the first layer in geography (map), written record (chronicle quote), human defiance/action (heroic diorama), and lasting folk memory.
5. **Act 5 — Layer 2: Hidden Backstory & Synthesis (`45–65s`)**: Reveal the second, lesser-known political/etymological origin (timeline + seals), expose the irony (strike-through), and tie both layers together (*"Một chữ, trúng hai đích"*).
6. **Act 6 — Textual Climax & Proud Takeaway (`65–85s`)**: Cue close listening (*"Nghe kỹ câu này:"*), visualize the climax passage through symmetrical architecture + a visceral rule-breaking punchline, then return to the opening landscape for a resonant one-sentence takeaway.
7. **Act 7 — Reflective Poll & CTA (`85–90s`)**: Turn the two layers into a genuine viewer debate question with numbered pills `(1)` / `(2)` and comment/full-video CTA.

---

## Sound design recipe

Build three balanced audio layers:

### 1. Voice-over (Primary anchor, `-14 LUFS` integrated target)
- Clear, warm, unhurried narration via `shared.tts_vieneu` (default preset `"Thiện Minh"`, `--speed 1.10`, with optional per-scene `"speed": 1.0` on solemn opening/closing poetry). Wrap any ambiguous short English loanwords in `<en>...</en>` inside spoken `vo` while keeping clean display text.
- Leave `300–500ms` of breath/silence before `"Nhưng khoan…"`, before classical quotes, and right before the final stamp slam (`vo_split` in `shared.tts_vieneu`).

### 2. Musical Underscore (Ducked `-14dB` to `-18dB` under speech)
- **Instrumentation**: Traditional East Asian / Vietnamese chamber palette — plucked zither (*đàn tranh* / guzheng), expressive bamboo flute (*sáo trúc*), warm low cello or *đàn bầu* sustain, and restrained ceremonial percussion.
- **Dynamic arc**:
  - *Opening*: Lyrical, spacious zither + flute motif.
  - *Hook (`"Nhưng khoan…"`) *: Brief music drop / single suspended note.
  - *Investigation (Layers 1 & 2)*: Steady, understated rhythmic pulse; heroic drum swell during battle/uprising diorama.
  - *Climax & Bookend*: Proud, full melodic resolution fading gently under the final poll card.

### 3. Synchronized Foley & Symbolic SFX Palette
Use crisp, tactile organic sounds rather than synthetic UI beeps:
- **Scroll unroll / paper turn**: Crisp rice-paper unfurl (`0.4s`) on scroll, map, or book entrances.
- **Brush stroke / circle draw**: Textured ink-brush swoosh (`0.35s`) when drawing circles, underlines, or map arrows.
- **Royal seal stamp (`[吳王]`, `[吳]`)**: Heavy wood-on-parchment or stone *THUD* (`0.25s` with subtle low sub-bass tail).
- **Imperial tablet cadence**: Distinct resonant wooden/stone *CLACK* synced to each dynasty/item in a comparative list (e.g., 4 beats for *Triệu–Đinh–Lý–Trần*, 4 beats for *Hán–Đường–Tống–Nguyên*).
- **Heroic diorama foley**: Distant war drum, banner cloth snap in wind, ocean wave crash, and restrained blade ring/slash on martial metaphors.
- **Strike-through / reversal**: Sharp bamboo/blade whoosh + muted impact when crossing out a glyph.
- **Ambient shimmer**: Soft metallic wind-chime or harmonic bell on golden etymology reveals.

---

## Autonomous Production, Audio & Rendering Pipeline

This template is **100% self-contained** — always create the project folder inside **`d:\video-ai\contents\<project-slug>\`** (or **`d:\video-ai\contents\<series-slug>\<project-slug>\`** when `--series` is supplied; never in the workspace root) so an agent can produce a complete broadcast-ready historical/literary video from a bare prompt without external reference clips, external MP3s, or mandatory image APIs:

1. **Autonomous Historical & Textual Verification (`source-notes.md`)**:
   - Separate verified chronicle/literary facts (exact dates, dynasty names, original Hán–Nôm characters, verbatim quotes) from scholarly hypotheses (`── CÓ GIẢI THÍCH CHO RẰNG ──`). Never fabricate historical quotes or characters.
2. **Dual-Path Visual Generation (Hybrid AI Plates OR 100% Programmatic SVG/Canvas)**:
   - **Programmatic overlays (Always in `edit/timeline.html`)**: All Vietnamese serif typography (`Noto Serif` / `Playfair Display`), eyebrows (`── ... ──`), verified Unicode Hán–Nôm glyphs (`Noto Serif TC`, `DFKai-SB`, `PMingLiU`), distressed SVG royal seals (`feTurbulence` displacement mask), parchment map territories + curved arrows, comparative imperial steles (`4 vs 4` + crooked stamp), counters, smart captions, and end-card poll pills.
   - **Background worlds**: Use text-free AI plates (prompts below) when an image generator is available, **or** render 100% self-contained procedural SVG/CSS worlds directly in `timeline.html` (layered bezier mountain/pagoda/war-elephant silhouettes over sunset gradients + water-ripple SVG lines for *World A*; radial mahogany vignette + drifting canvas gold dust motes + vector scroll/stab-bound book & animated flickering candle for *World B*; `#E5CFA6` *giấy dó* parchment + `feTurbulence` paper grain + layered ink-wash mountains for *World C*; `#090911 -> #2D2C4C` night indigo + rotating golden conic-gradient light rays for *World D*).
3. **Self-Contained 48 kHz Chamber & Foley Synthesis (`edit/build_audio.py`)**:
   - Synthesize narration via `shared.tts_vieneu.build_scene_voices(..., template="creative/heritage-explainer", speed=1.10)`.
   - Synthesize procedural traditional chamber underscore in Python (`numpy` / `scipy`): Karplus-Strong / harmonic-decay plucked pentatonic zither (*đàn tranh* in D/G pentatonic), breathy vibrato sine-overtone bamboo flute (*sáo trúc*), low warm drone, and restrained low-tom ceremonial war-drum swells ducked `-16 dBFS` under voice.
   - Synthesize timecoded foley transients: paper/scroll unfurl (filtered noise envelope), ink-brush circle swoosh, heavy seal stamp *THUD* (`65 Hz` sub-punch + wood transient), 4-beat wooden tablet *CLACK* (`900–1600 Hz` woody resonance), blade slash, and harmonic shimmer -> output `assets/audio_master.wav`, `captions.srt`, `edit/audio-timing.json`, and `edit/timing-data.js`.
4. **Two-Pass Deterministic Render & Self-QA (`edit/render.py`)**:
   - Drive all animations deterministically via `window.waitAssetsReady()` and `window.setFrameTime(t)`.
   - Run `python edit/render.py preview` to inspect 6–8 keyframe JPEGs (`read_file`) verifying Hán–Nôm glyph legibility, smart-caption suppression on verbatim quote scenes, and safe margins (`top 0–150px`, `right 940–1080px`, `bottom 1680–1920px`), then run `python edit/render.py full` (6 Chrome workers -> `imageio_ffmpeg` H.264 CRF 18 + AAC 192k -> `exports/<project-slug>.mp4` + cover image `exports/<project-slug>-cover.jpg`), call `shared.series_catalog.register_video_in_catalog(PROJECT_DIR, ...)`, write `qa-report.md`, and re-sync `contents/video-list.md` + `contents/video-list.json`.

---

## Prompt skeletons

### 1. Atmospheric silhouette landscape / diorama (Image generation — no text)

```text
Vertical 9:16 editorial flat-vector historical illustration, stylized Vietnamese heritage aesthetic.
Subject: [e.g., peaceful ancient Dai Viet riverside village with multi-tiered pagoda tower and wooden houses / silhouette of female general on a war elephant atop a dark coastal cliff with crimson battle flags and wooden warships on the sea].
Palette: deep plum-charcoal foreground silhouettes (#1A171C), layered dusty umber and muted violet-brown karst mountains (#5C4539, #7F4D44), warm golden-amber sunset rays (#D88B4B) reflecting on calm rippling water, saturated vermilion red accents (#D62E12) only on [flags/details].
Composition: generous clean sky space in the upper 45% of the frame reserved for typography; strong horizon silhouette in the middle-lower third; subtle dark vignette at top and bottom.
Style: refined 2D vector art with subtle paper grain and atmospheric light haze, calm and dignified.
Strict constraints: NO text, NO letters, NO Chinese characters, NO watermarks, NO modern buildings, NO 3D plastic rendering.
```

### 2. Historical artifact still-life on dark lacquer (Image generation — no text)

```text
Vertical 9:16 minimalist editorial background for a historical documentary short.
Subject: [e.g., a traditional East Asian indigo-blue thread-bound chronicle book resting at a slight angle beside a single lit cream wax candle / a blank aged rice-paper vertical hanging scroll with dark blue brocade borders and wooden rollers].
Environment: deep espresso-mahogany dark backdrop (#100606 to #2F1C10) with a soft warm radial candlelight glow in the center and subtle wood-grain wave texture below.
Composition: centered subject in the middle-lower area with clean negative space above and below for editorial serif typography.
Strict constraints: leave book title slip / scroll paper completely blank (text will be composited in post); NO generated letters, NO random symbols, NO clutter.
```

### 3. Aged parchment & ink-wash backdrop (Image generation — no text)

```text
Vertical 9:16 aged East Asian rice-paper (giấy dó) background texture for a historical explainer.
Visuals: warm vintage parchment tone (#E5CFA6 to #D7C299) in the upper and middle 75% of the frame, with minimalist layered sumi-ink karst mountain silhouettes (#796B53 to #504236) rising softly along the bottom edge and a subtle dark vignette around the corners.
Mood: scholarly, timeless, clean, generous open space for maps, timelines, and calligraphy overlays.
Strict constraints: NO text, NO characters, NO stamps, NO creases that obscure legibility.
```

### 4. Subtle environmental motion (Image-to-Video)

```text
Animate this 2D historical illustration with restrained, dignified ambient motion.
Keep the camera locked (or apply an imperceptible 3% slow push-in) and preserve every silhouette, color, and proportion exactly.
Motion: [gentle golden water ripples on the river, two tiny birds gliding slowly across the sky, foreground reeds swaying softly / crimson battle flags fluttering in coastal wind and stylized white sea waves rolling below].
Duration: [4-6] seconds, smooth continuous feel.
No morphing silhouettes, no new characters, no text, no camera shake, no flashy particle explosions.
```

---

## Scene design checklist

For every scene in `storyboard.csv` and `script.md`, explicitly specify:
1. **Time range & Narrative Act** (which of the 7 acts it serves).
2. **Color World** (`World A: Riverscape`, `World B: Dark Lacquer`, `World C: Parchment`, or `World D: Night Indigo`).
3. **Scene Archetype** (from the 11 modules above).
4. **Eyebrow (`── ... ──`) & Display Serif Text** (exact Vietnamese spelling & line breaks).
5. **Classical Glyph / Seal / Map Annotations** (exact verified characters + Quốc ngữ gloss, if applicable).
6. **Caption Mode** (`OFF — quote is main display` vs. `ON — exact bottom subtitle text`).
7. **Voice-over Line** (exact spoken script with pause cues `[pause 0.3s]`).
8. **Motion & SFX Cues** (exact draw/slam/clack/furl action synced to timestamp).
9. **Historical / Textual Source Claim** supporting the scene.

## Deliverables

At minimum: `source-notes.md`, `creative-brief.md`, `script.md` (with dual-script & smart-caption flags), `storyboard.csv`, `asset-prompts.md`, `sfx-cue-sheet.md`, `captions.srt`, and assembly code/instructions. When rendering tools (e.g., HTML/SVG timeline + headless Chromium/Playwright + FFmpeg + TTS/SFX synthesis) are available in the workspace, produce and QA the full `1080×1920` MP4 export.
