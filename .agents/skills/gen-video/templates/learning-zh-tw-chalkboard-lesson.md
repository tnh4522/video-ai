# Template: learning/zh-tw-chalkboard-lesson

## Intent

An engaging, classroom-style **conversational Traditional Chinese mini-lesson** (`90–155 seconds`, `9:16` vertical) set entirely on a **framed green chalkboard** with animated stroke-by-stroke Traditional Hanzi writing, dusty pastel chalk typography, minimalist stick-figure doodles, wooden felt-eraser transitions, two-speed shadowing drills, and real-life situational quizzes.

**Strict Mandate**: This template uses **100% Traditional Chinese (`繁體中文` — Taiwan MOE standard `教育部標準字體`)** and **authentic Taiwan Mandarin (`台灣華語 / 國語`) cultural & spoken context** (`người Đài`, `ở Đài Loan`, Taiwan workplace/daily life, `zh-TW` voices). Never output Simplified Chinese characters (`简体字`) or Mainland-only slang unless explicitly contrasting it.

Use this template when the user asks for:
- Conversational / situational Traditional Chinese lessons (*5 cách chào hỏi tự nhiên ở Đài Loan*, *cách nói cảm ơn / xin lỗi không sách vở*, *tiếng Trung giao tiếp văn phòng / nhà hàng / mua sắm ở Đài Loan*).
- Grammar, tone-sandhi, or common textbook-mistake breakdowns (*tại sao không nên nói...*, *phân biệt A và B trong tiếng Trung phồn thể*).
- Multi-part daily learning series (*Chuỗi 30 ngày học giao tiếp Phồn thể*) combining explanation + listen-and-repeat shadowing + mini roleplay quizzes.

## Default settings

- **Duration**: `90–150 seconds` (`120–150s` for a full 5-phrase lesson + Bonus + 2-speed shadowing + 2 quizzes; `60–90s` for a compact 3–4 phrase lesson + shadowing + 1 quiz).
- **Aspect ratio & Resolution (`--aspect`, `--resolution`)**: Supports **`9:16`** (default, Shorts/Reels/TikTok — minimum **`1080×1920`**) AND **`16:9`** (YouTube/Facebook two-column chalkboard spread — minimum **`1920×1080`**), plus `2k`/`1440p` and `4k`/`2160p` via `shared/zh_tw_chalkboard/` (`fullhd`/`1080p` minimum enforced; sub-FullHD exports fail QA).
- **Frame rate**: `30 fps`.
- **Export**: MP4, H.264 (`seek2mp4` Direct NVENC/QuickSync/AMF or `libx264`, `yuv420p`) + AAC stereo audio (`48 kHz`, `192 kbps`, `+faststart`) + dedicated cover (`exports/<slug>-cover.jpg`, `1:1` safe-zone `y = 420..1500` on `9:16`).
- **Script & Cultural Standard**: **100% Traditional Chinese (`繁體中文`)** + **Taiwan daily-life framing (`台灣華語`)**.
- **Dual-Voice Pedagogical Cast**:
  - **Host / Teacher (Vietnamese)**: Local **VieNeu-TTS** (`shared.tts_vieneu`, `48 kHz`, default `"Hải Đăng"` Nam tự nhiên, `--speed 1.10`) — warm, witty, approachable older-sibling tone (`"Nghe nè:"`, `"Đoán nghĩa nha!"`, `"Tốc độ thật nè!"`).
  - **Native Model Speaker (Taiwan Mandarin `zh-TW`)**: Contrasting gender voice via `edge-tts` — default **`zh-TW-HsiaoChenNeural`** (Female, bright & clear Taiwan Mandarin; or `"zh-TW-YunJheNeural"` Male if the Vietnamese host uses female preset `"Trúc Ly"` / `"Ngọc Linh"`). Keeping Host and Model voices in contrasting timbres lets the learner's ear instantly separate *Vietnamese explanation* from *Chinese pronunciation*!
- **Captions**: **Synchronized Vietnamese bottom subtitles ON** during Vietnamese host speech; automatically hidden during standalone `zh-TW` pronunciation moments so viewers focus on the Hanzi strokes & Pinyin.
- **Export & Cover**: Rendered MP4 + cover thumbnail at matching FullHD+ resolution via `shared/zh_tw_chalkboard/render.py`.

---

## Art Direction — The Green Classroom Chalkboard (`1080×1920`)

### 1. Chalkboard Surface & Wooden Frame

1. **Beveled Wooden Frame (`0..1080 × 0..1920`, `18px` border thickness)**:
   - Base walnut-teak wood: `#6B4726`
   - Inner bevel highlight: `2px solid #8A5E36`
   - Inner board drop-shadow: `inset 0 0 28px rgba(0, 0, 0, 0.65)`
2. **Matte Green Slate Canvas (`18..1062 × 18..1902`)**:
   - Radial slate gradient: `radial-gradient(ellipse at 50% 42%, #263D2E 0%, #192B20 62%, #0F1913 100%)`.
   - Chalkboard surface realism: Overlay a subtle static SVG `feTurbulence` noise layer (`opacity: 0.055`) plus 2–3 ultra-faint diagonal chalk-wipe smudges (`rgba(210, 221, 210, 0.025)`) so the surface looks tactile rather than flat CSS green.
3. **Mandatory Channel Branding — `Taiwan Chinese Lab` (`台灣中文研究室`)**:
   - **Official Logo File**: `D:\video-ai\channel\taiwan-chinese-lab\Taiwan Chinese Lab Logo.png` (`1254×1254` RGB emblem featuring open book, Taiwan silhouette, Taipei 101 `"A"`, `"TAIWAN CHINESE LAB"`, `"台灣中文研究室"`, and `"Learn Chinese. Live Taiwan."` inside a circular dark-green brush ring at `46.4%` radius over `#FCF7EA` cream paper).
   - **Circular Clip Rule (Critical)**: Because the source PNG is square RGB with `#FCF7EA` cream corners outside the green brush ring, **always mask/clip it to a circle of radius `47.0%` of image width** (`border-radius: 50%` / Canvas `ctx.arc(...)` clip / PIL circular alpha mask at `r = 590px` on `1254×1254`) so no square cream corners ever appear on the dark green chalkboard!
   - **Placement A — Persistent Top-Left Brand Header (`y < 165px`, never wiped by the wooden eraser)**:
     - Circular logo badge: `80×80px` at `x = 64px, y = 62px` (center `(104, 102)`), with subtle drop shadow (`0 4px 12px rgba(0, 0, 0, 0.45)`) and delicate chalk-gold rim (`1.5px solid rgba(212, 185, 81, 0.35)`).
     - Chalk brand lockup right beside the badge (`x = 160px`):
       - Top line (`y = 92px`): **`Taiwan Chinese Lab`** (`28px` Bold `#DCE5DC`, tracking `0.02em`).
       - Sub line (`y = 124px`): **`台灣中文研究室  ·  繁體華語`** (`22px` Medium `'DFKai-SB'` / `'Noto Sans TC'` in `#A9B8AD`).
     - Start all erasable lesson section headers at `y ≥ 205px` so the wooden eraser wipe (`y = 185..1520px`) never erases or overlaps the top-left brand header.
   - **Placement B — Act 7 Closing Brand Sign-Off**:
     - On the final Act 7 CTA screen, display a larger circular-clipped `Taiwan Chinese Lab Logo.png` badge (`164×164px` diameter, centered at `x = 540px, y = 295px`) above the comment prompt so viewers can clearly read the full emblem and motto *"Learn Chinese. Live Taiwan."*.

### 2. Five-Color Dusty Chalk Palette

All text, strokes, and doodles use desaturated, slightly dusty chalk tones (add subtle text-shadow `0 0 2px rgba(255,255,255,0.18)` or SVG chalk filter — never saturated RGB neon):

- **Chalk White (`#DCE5DC` / `#D2DDD2`)**:
  - Monumental Traditional Hanzi characters, neutral Vietnamese body text, stick-figure & object doodles, speech bubbles, bottom subtitles.
- **Mustard-Gold Chalk (`#D4B951`)**:
  - Section headers (`Câu đầu tiên ai cũng học`, `Mẹo nhỏ: biến điệu`, `Cách 1`..`Cách 5`, `Bonus: kính trọng hơn`, `Ôn nhanh – nghe chậm, đọc theo`, `Câu đố số 1`), wavy chalk underlines, all Pinyin lines (`nǐ hǎo`, `zǎo'ān`), `3 - 2 - 1` quiz countdowns, and golden quiz answer reveals.
- **Coral-Red Chalk (`#DF7370`)**:
  - Social faux-pas warnings, humorous real-life subtext, curiosity hooks, question prompts, and hand-drawn highlight ovals (`...hơi xa cách?!`, `Với bạn thân → khách sáo!`, `chỉ hỏi thăm, không mời ăn đâu`, `→ sắp bị nhờ vả!`, `Nói gì?`, `Tốc độ thật!`).
- **Sky-Blue Chalk (`#6FA4C4`)**:
  - Arrows (`→`), tone-contour curves (`∨ + ∨`), numbered list markers (`1..5`), cross-language equivalents (`≈ long time no see`).
- **Mint-Green Chalk (`#82BD92`)**:
  - Positive usage validations (`Lịch sự – gặp lần đầu ✓`, `1 chữ là đủ!`).

### 3. Typography & Traditional Stroke Standard

- **Traditional Hanzi (`繁體字`)**:
  - Primary calligraphic font: **`'DFKai-SB'` (`標楷體`, pre-installed on Windows as `kaiu.ttf`)** or `'Noto Serif TC'` (`110–156px` for single/featured phrases; `78–92px` in 5-row review lists). `標楷體` matches official Taiwan MOE handwriting stroke shapes!
  - For stroke-by-stroke animation, fetch verified Traditional character stroke paths/medians from **`hanzi-writer-data`** (`https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0/<char>.json`, cached locally in `<project>/assets/strokes/<char>.json` before rendering so headless Chromium runs 100% offline and deterministically at `setFrameTime(t)`!).
- **Vietnamese Headers, Notes & Pinyin**:
  - Clean humanist rounded/geometric sans-serif with full Vietnamese & Pinyin diacritic support (`'Be Vietnam Pro'`, `'Nunito'`, `'Inter'`, `'Segoe UI'`).
  - Sizing (`1080×1920`): Section header `46–54px` SemiBold (`#D4B951`); Pinyin `54–66px` Bold (`#D4B951`); board notes `38–44px` Medium; bottom subtitle `36–40px` Medium (`#DCE5DC`) at `y ≈ 1540–1630px`.

---

## Signature Chalkboard Animations & Props

1. **Stroke-by-Stroke Hanzi Chalk Drawing**:
   - Animate each stroke sequentially along its median path (`~0.10–0.16s` per stroke; total phrase write time `0.7–1.4s`) synced right as the `zh-TW` voice pronounces the phrase!
   - Render a tiny bright chalk-dust nib (`circle r="5px" fill="#FFFFFF" opacity="0.85"`) at the active stroke's leading point.

2. **Chalk-Nib Typewriter Reveal (Vietnamese & Pinyin)**:
   - Reveal board text left-to-right (`30–45 chars/sec`) with a tiny trailing chalk dot (`•`) at the active character index while active, disappearing once the line finishes.

3. **Wooden Felt-Eraser Wipe Transition (`0.55s`)**:
   - Use 3–4 times per video to clear a full board between major sections (e.g., after Roadmap, after `Cách 5`, after `Ôn nhanh`, before `CTA`).
   - Prop design: Flat-vector wooden block (`180×100px`, `#A67442` wood top + `#E8E6DF` cream felt bottom, `border-radius: 10px`, `rotate(-14deg)`).
   - Motion: Sweeps across the board in 3 quick diagonal passes (`top-left -> mid-right -> mid-left -> bottom-right`), expanding a clean board mask behind its path so old chalk disappears underneath the eraser!

4. **Minimalist White-Chalk Doodles (`stroke-width: 4.5px`, `stroke-linecap: round`)**:
   - Keep illustrations effortlessly charming and classroom-authentic — **simple hand-drawn white chalk line art**, never pasted clipart or realistic photos:
     - Two stick figures + speech bubble (`Xin chào!`) for social distance hooks.
     - Tone-contour arcs (`∨` dipping 3rd tone in `#6FA4C4`, `／` rising 2nd tone in `#DF7370`).
     - Contextual micro-doodles (`90–140px`): steaming rice bowl (`吃飽沒？` / `吃飯了嗎？`), LINE chat bubble (`在嗎？`), coffee cup, bowing/hand-wave figure, or sweat-smile emoji face (`😅` drawn in chalk lines!).
     - Hand-drawn chalk oval (`stroke-dashoffset` over `300ms`) circling key characters (`您`), active speed-drill rows (`1..5`), or series progress (`Ngày 3/30`).
     - Multi-color chalk-dot confetti (`25–35` tiny pastel chalk flecks in `#D4B951`, `#DF7370`, `#6FA4C4`, `#82BD92` bursting outward on quiz answer reveals!).

---

## 7-Act Pedagogical Blueprint ("Lớp Học Bảng Phấn")

Target `120–150s` for the full 5-item + drill + quiz experience (for `60–90s` requests, use 3 items + 1-pass review + 1 quiz):

### Act 1 — The Textbook Trap Hook (`0–18s`)
- Start with the textbook word/phrase every beginner knows (e.g., `你好`, `謝謝`, `對不起`, `再見`).
- Draw stick-figure context showing why using it rigidly with Taiwanese friends/colleagues feels stiff or unnatural (`...hơi xa cách?!` + a vivid everyday analogy like *"giống như sáng nào gặp đứa bạn thân cũng bắt tay trịnh trọng vậy!"*).
- Cue `"Nghe nè:"` -> stroke-write the textbook phrase + `zh-TW` audio -> contrast green check (`Lịch sự – gặp lần đầu ✓`) vs. coral warning (`Với bạn thân → khách sáo!`).

### Act 2 — Quick Pronunciation / Grammar Micro-Tip (`18–25s`)
- Share one bite-sized phonetic or Taiwan-usage secret tied to the hook word (e.g., `3 + 3 → 2 + 3` tone sandhi, `不 bù → bú` before 4th tone in `不見 bú jiàn` / `不用 bú yòng`, or Taiwan soft sentence-final particles `喔 / 啦 / 耶`).

### Act 3 — Roadmap + Curiosity Open Loop (`25–30s`)
- Pose the guiding question: *"Vậy người Đài chào nhau tự nhiên thế nào?"*
- Write large gold **`5 cách`** + coral open-loop teaser (*"Cách 5 dân văn phòng Đài Loan nhắn LINE mỗi ngày luôn!"*) -> **Wooden Eraser Wipe #1**.

### Act 4 — Core Situational Expressions (`Cách 1..5` + Optional `Bonus`, `30–105s`)
- Dedicate `10–15s` per expression using a consistent **4-beat teaching rhythm**:
  1. **Situation Header** (`#D4B951`): e.g., `Cách 1: thân mật nhất`, `Cách 2: chào buổi sáng`, `Cách 3: người Việt nghe quen liền`, `Cách 4: lâu ngày gặp lại`, `Cách 5: khi nhắn LINE`.
  2. **Listen Cue (`"Nghe nè:"` / `"Nghe thử đoán nghĩa nha!"`)**: Brief pause -> **`zh-TW` voice speaks** while Traditional Hanzi writes stroke-by-stroke + gold Pinyin appears.
  3. **Meaning & Practical Rule**: Vietnamese meaning + concise shortcut (`1 chữ là đủ!`, `+ hỏi thăm: 最近怎麼樣？`).
  4. **Cultural / Witty Subtext (`#DF7370`)**: Memorable real-life note (`chỉ hỏi thăm thôi, không mời ăn đâu!`, `nhận tin này là biết sắp bị nhờ vả!`).
- **Optional `Bonus` (`10–12s`)**: Wipe board -> show polite workplace/elder upgrade (e.g., `你 → 您` circled in gold chalk for bosses/clients).

### Act 5 — Two-Speed Active Shadowing (`Ôn nhanh`, `105–127s`)
- **Eraser Wipe** -> Header: `Ôn nhanh – nghe chậm, đọc theo`.
- **Pass 1 (Slow Shadowing)**: Build numbered list `1..5` down the board (`[blue index]  [white Traditional Hanzi]  [gold Pinyin · short gloss]`). Play each `zh-TW` clip at `rate="-12%"` followed by a **`1.1–1.3s` learner repeat gap**!
- **Pass 2 (`Tốc độ thật!`)**: Header flips to coral `Tốc độ thật!`. Hand-drawn coral chalk oval jumps rapidly from row `1` -> `5` as `zh-TW` plays each phrase at natural conversational speed (`rate="+5%"`)!

### Act 6 — Situational Roleplay Mini-Quiz (`Câu đố số 1 & 2`, `127–148s`)
- **Eraser Wipe** -> Present 1–2 concrete Taiwan daily scenarios:
  - Example: *"Sáng thứ Hai bước vào văn phòng ở Đài Bắc, gặp đồng nghiệp người Đài... Nói gì?"*
- Count down **`3 → 2 → 1`** in large gold chalk (`0.75s` per beat).
- Reveal answer in large gold Traditional Hanzi + Pinyin + `zh-TW` audio + multi-color chalk confetti burst!

### Act 7 — Brand Sign-Off, Comment Question, Series Tracker & Next Teaser (`148–155s`)
- **Eraser Wipe** (clears main board `y ≥ 185px` while keeping the top-left header intact) -> Reveal the centered `164×164px` circular **`Taiwan Chinese Lab`** logo emblem (`y_center = 295px`) + ask viewers to comment their favorite expression (`Comment câu bạn thích nhất bên dưới nha!`; if speaking `"Taiwan Chinese Lab"` in Vietnamese narration, wrap `<en>Taiwan Chinese Lab</en>` in spoken `vo`).
- Optional circled series badge (`Ngày X/30` if part of a series) + coral teaser for the next topic (`Video sau: 5 cách nói cảm ơn ở Đài Loan không chỉ có 謝謝!`).

---

## Taiwan Mandarin (`台灣華語`) Authenticity Checklist

Before finalizing `script.md`, verify:
1. **100% Traditional Characters (`繁體字`)**: Every character on the chalkboard AND in `hanzi-writer-data` stroke files is Traditional (e.g., `飯, 嗎, 見, 麼, 樣, 謝, 對, 裡, 發, 點, 讓, 師, 體`).
2. **Taiwan Lexical & Cultural Naturalness**:
   - Refer to native speakers naturally as *người Đài / ở Đài Loan / bạn bè bản xứ* (avoid saying *Trung Quốc* while displaying Traditional characters & `zh-TW` accents).
   - Prefer authentic Taiwan everyday phrasing (`早安` / `早`, `吃飽沒？` / `吃飯了嗎？`, `好久不見`, `最近怎麼樣？`, `不好意思`, `麻煩你了`, messaging via `LINE`).
   - Verify tone-sandhi Pinyin matches spoken audio (e.g., `不見` -> `bú jiàn`, `不好` -> `bù hǎo`, `你好` -> spoken `ní hǎo`).

---

## Sound Design & Audio Mixing Recipe (`48,000 Hz`)

1. **Vietnamese Host (`shared.tts_vieneu`)**:
   - Synthesize conversational Vietnamese segments with `VieNeu-TTS` (`"Hải Đăng"` at `speed=1.10`, peak `-2.5 dBFS`). Keep transitions brisk and warm.
   - **English Loanwords (`LINE`, `Bonus`, `Thanks`, `Comment`, `file`, `Hi`, ...)**: Ensure all English words in Vietnamese narration are pronounced with exact English phonetics (`LINE` → `<en>line</en>` `/laɪn/`, never spelled *"lờ i nờ e"* in Vietnamese!). `shared.tts_vieneu.synth_voice` handles ALL-CAPS words like `LINE` automatically via `normalize_english_for_tts`; wrap any ambiguous short English words (`<en>hi</en>`) in `<en>...</en>` in the spoken `text` field while keeping clean `LINE` / `Hi` in `sub` captions and chalkboard graphics.
2. **Taiwan Mandarin Model Clips (`edge-tts` `zh-TW`)**:
   - Synthesize Chinese phrases with `zh-TW-HsiaoChenNeural` (or `zh-TW-YunJheNeural`):
     - Teaching & Quiz reveals: `rate="-4%"` (clear, natural).
     - Shadowing Pass 1 (`Nghe chậm`): `rate="-14%"`.
     - Shadowing Pass 2 (`Tốc độ thật`): `rate="+6%"`.
   - Resample all clips to `48,000 Hz`, normalize cleanly to match host loudness (`-2.2 dBFS`), and leave `0.25s` clean breath before and after each Chinese clip.
3. **Light Acoustic Classroom Groove (Ducked `-19 dBFS`)**:
   - Warm, cheerful plucked acoustic guitar / ukulele / marimba + light shaker rhythm (`~108 BPM`) that keeps energy lively during silent learner-shadowing gaps without ever masking Mandarin consonants (`zh/ch/sh`, `j/q/x`, `z/c/s`).
4. **Tactile Chalkboard Foley (`-15` to `-18 dBFS`)**:
   - **Chalk stroke writing**: Soft dry band-passed noise (`2200–5500 Hz`) with micro-amplitude modulation synced to active Hanzi stroke drawing.
   - **Eraser wipe**: 3 soft felt-on-slate *swish* bursts (`600–1800 Hz`, `0.5s` total).
   - **Chalk circle / arrow / check**: Short crisp chalk *tap-zip* (`0.18s`).
   - **Quiz countdown & reveal**: 3 soft woodblock ticks (`3 - 2 - 1`) -> bright cheerful chime + gentle confetti pop!

---

## Autonomous Production, Audio & Rendering Pipeline (`shared/zh_tw_chalkboard/`)

This template is powered by the reusable engine at **`d:\video-ai\shared\zh_tw_chalkboard\`** (zero per-project boilerplate, requiring zero external AI image generation or stock audio). Always scaffold and produce projects inside **`d:\video-ai\contents\[<series-slug>/]<project-slug>\`**:

```powershell
# 1. Scaffold thin project with starter `edit/lesson.json` & wrappers
python -m shared.zh_tw_chalkboard.scaffold --project "<slug>" --series "<series-name>" --aspect 9:16 --resolution 1080p --duration 120

# 2. Populate edit/lesson.json (scenes + sequence + cover), plus source-notes.md, script.md, storyboard.csv
#    Supported scene modes: hook, compare_roadmap, roadmap, phrase, bonus, shadow_list, quiz, cta
#    21 built-in hand-drawn chalk doodles: stick_pair, speech_bubble, tone_compare, thumbs_up, star_burst,
#    tea_cup, noodle_bowl, coffee_cup, umbrella_heart, outfit_shirt, line_chat, clock_watch, phone_call,
#    office_desk, wallet_coins, bow_apology, lightbulb, hand_wave, confused_face, check_cross, gift_box.
python edit/prepare_assets.py   # Strict Simplified-char gate, circular brand-logo.js, stroke-data.js + DFKai-SB offline fallback
python edit/build_audio.py      # 48 kHz VieNeu-TTS + cached edge-tts zh-TW + 108 BPM groove + chalk foley + preflight tempo gate (<=1.25x)

# 3. Preview, FullHD+ Parallel Render & Automated Phase 7 QA
python edit/render.py preview   # add --aspect 16:9 or --aspect all, --resolution 1080p|2k|4k
python edit/render.py full      # seek2mp4 GPU/CPU render -> MP4 + cover + auto-registers contents/video-list
python edit/qualify.py          # FFmpeg -xerror decode, FullHD+ check, export-frames.jpg, cover-grid.jpg, _qa_audio/*.wav, SRT & audio corr
```

### Declarative `edit/lesson.json` Schema
- **Top-level**: `title`, `series_name`, `aspect` (`"9:16"` / `"16:9"`), `resolution` (`"1080p"` / `"2k"` / `"4k"`), `duration`, `voice` (`"Hải Đăng"`), `zh_voice` (`"zh-TW-HsiaoChenNeural"`), `cover` (`badge`, `top_pill`, `title_gold`, `title_white`, `hero_hanzi`, `hero_sub`, `pills`: `[{zh, vi, color}]`, `footer_tag`), `scenes`, `sequence`.
- **`scenes` modes**:
  - `hook` / `phrase` / `bonus`: `badge`, `headline`, `doodle`, `doodle_opts`, `zh_id`, `hanzi`, `pinyin_gloss`, `ok_note`/`note1`, `warn_note`/`note2`, `note1_color`, `note2_color`, `note_event`, `warn_event`, `warn_oval`/`oval_note`.
  - `compare_roadmap` / `roadmap`: `badge`, `headline`, `left`/`right` (`{zh, sub, color, oval}`), `arrow`, `hero_title`, `hero_sub`, `teaser`.
  - `shadow_list`: `badge`, `headline`, `headline_fast`, `fast_intro_id`, `rows: [{r, zh, py, vi, slow_id, fast_id}]`.
  - `quiz`: `badge`, `headline`, `doodle`, `prompt_lines`, `question`, `cd_id`, `ans_id`, `answer_hanzi`, `answer_sub`.
  - `cta`: `badge`, `question`, `summary_line`, `cta_pill`, `follow_line`, `sub_line`, `series_badge`, `next_teaser`.
- **`sequence` items**: `{"type": "pause", "scene", "dur"}`, `{"type": "vi", "id", "scene", "text", "sub", "mark", "post_gap"}`, `{"type": "zh", "id", "scene", "text", "hanzi", "rate", "write_strokes", "pass", "row", "quiz_reveal", "post_gap"}`, `{"type": "wipe", "id", "from_scene", "to_scene"}`, `{"type": "countdown", "id", "scene", "beat_dur"}`.

1. **Strict Traditional-Character & Preflight Gate (`audit_lesson_preflight`)**: Validates `edit/lesson.json` (`~350+` unambiguous Simplified-only characters forbidden, `audit_tts_pronunciation()` on every Vietnamese line, `< FullHD` resolution rejected, scene references & `w/s` tempo budget checked BEFORE synthesis).
2. **Self-Contained Brand Logo & Stroke Cache (`prepare_assets.py`)**: Embeds circular-clipped `Taiwan Chinese Lab Logo.png` (`r = 0.47 * width`) via `edit/brand-logo.js`, caches `hanzi-writer-data@2.0` stroke JSONs in `assets/strokes/`, and falls back smoothly to progressive diagonal `'DFKai-SB'` (`標楷體`) chalk-mask strokes offline.
3. **Dual-Voice & Classroom Audio (`build_audio.py`)**: Pairs `"Hải Đăng"` (`VieNeu-TTS`) with cached `zh-TW-HsiaoChenNeural` / `zh-TW-YunJheNeural` (`edge-tts` resampled to `48 kHz`, `-4%` teach/quiz, `-14%` slow shadowing with `1.1–1.3s` repeat gap, `+6%` fast hop), keeps VI tempo `<= 1.25x` (`[TEMPO WARNING]` if exceeded), ducks `108 BPM` acoustic groove, and synthesizes tactile chalk/eraser/woodblock/chime foley.
4. **Preview, Multi-Aspect Render & Full Qualification**: Inspect `edit/_preview_checks/sheet.jpg` and `cover-grid.jpg` via `read_file`, render FullHD+ MP4 & cover, run `edit/qualify.py`, listen to `edit/_qa_audio/*.wav`, inspect `edit/export-frames.jpg` + `edit/qa-metrics.json` (`auto_checks_passed: true`, `fullhd_or_higher: true`), write `qa-report.md`, and run `python d:\video-ai\shared\series_catalog.py sync`.

## Deliverables

`source-notes.md`, `creative-brief.md`, `script.md`, `storyboard.csv`, `sfx-cue-sheet.md`, `captions.srt`, `edit/` (`lesson.json`, `prepare_assets.py`, `build_audio.py`, `timeline.html`, `render.py`, `qualify.py`, `audio-timing.json`, `timing-data.js`, `tts-audit.json`, `qa-metrics.json`), `exports/<project-slug>.mp4`, `exports/<project-slug>-cover.jpg`, and `qa-report.md`.
