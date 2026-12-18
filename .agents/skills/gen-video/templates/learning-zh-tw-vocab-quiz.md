# Template: learning/zh-tw-vocab-quiz

## Intent

A high-retention, loopable **active-recall flashcard quiz** short-form video (`Reels / Shorts / TikTok`) designed specifically for **Vietnamese learners studying Traditional Chinese (Tiếng Trung Phồn Thể — 繁體中文 / chuẩn Đài Loan / TOCFL / giao tiếp – công sở)**.

Built around a crisp `4.25s Quiz -> 3.25s Answer` active-recall cycle, each card challenges the viewer with a spoken Vietnamese meaning + a 1-character Traditional Chinese hint during a 3-second ticking countdown, then chimes and reveals the full Traditional Chinese word, Pinyin, part of speech, Sino-Vietnamese root (*Âm Hán Việt*), contextual Traditional Chinese sentence + Vietnamese translation, and two crisp `zh-TW` native-style pronunciations.

Use this template when the user asks for:
- Daily Traditional Chinese vocabulary videos (*từ vựng tiếng Trung phồn thể mỗi ngày*, *TOCFL Band A/B/C*, *tiếng Trung giao tiếp / công sở / nhà máy / du học Đài Loan*).
- Interactive flashcard, quiz, or "guess the word in 3 seconds" (`Thử đoán xem!`) language-learning shorts.
- Converting a topic, word list, dialogue, or article into a structured set of Traditional Chinese vocabulary drills.

## Default settings

- **Word count & Duration**:
  - Default: **5 words** per video = **`~37.5 seconds`** (`~7.5s` per word: `4.25s` Quiz + `3.25s–3.50s` Reveal; zero intro/outro fluff for seamless replay loops).
  - If `--duration` is explicitly supplied, scale word count cleanly at `~7.5s/word` (e.g., `30s` -> 4 words; `45s` -> 6 words; `60s` -> 8 words; `75s` -> 10 words).
- **Aspect ratio**: `9:16`.
- **Resolution**: `1080×1920`.
- **Frame rate**: `30 fps` (for silky progress-bar sweep and crisp UI state transitions).
- **Script standard**: **100% Traditional Chinese (`繁體中文` — Taiwan MOE standard `教育部標準字體`)**. Never mix Simplified characters (`简体字`).
- **Voices (Dual-TTS Pipeline)**:
  - **Vietnamese prompt (`0.0s` of each word)**: Local **VieNeu-TTS** (`shared.tts_vieneu`, `48 kHz`, preset `"Hải Đăng"` or `"Trúc Ly"`, `--speed 1.05`–`1.10` for crisp single-term clarity).
  - **Traditional Chinese pronunciation (Reveal phase ×2)**: Taiwan Mandarin **`zh-TW`** neural voice via `edge-tts` — default **`zh-TW-HsiaoChenNeural`** (Female, clear Taiwan standard) or **`zh-TW-YunJheNeural`** (Male, Taiwan standard), resampled cleanly to `48,000 Hz` stereo to match the master timeline. Pronounce the target word **twice** (`Word` -> `0.65s pause` -> `Word`) at natural learning speed (`rate="-4%"` to `"+0%"` so tones 1–4 are crystal clear!).
- **Captions**: Off (all learning text is structured inside the center flashcard UI).
- **Export**: MP4, H.264 (`yuv420p`, CRF 18) + AAC stereo audio (`48 kHz`, `192 kbps`).

---

## Linguistic & Pedagogical Rules (Strict QA)

1. **Zero Simplified Character Leakage (`繁體字` Only)**:
   - Audit every single character in both the target vocabulary and the example sentence.
   - Watch out for frequent traps:
     - Write `續約` (not `续约`), `延長` (not `延长`), `終止` (not `终止`), `暫停` (not `暂停`).
     - Write `裡` or `裏` (not `里` for "inside"), `發` / `髮` (not merged `发`), `後` (not `后` for "after"), `麵` (not `面` for "noodles"), `臺` / `台灣` consistently, `應該` (not `应该`), `讓` (not `让`), `點` (not `点`).
   - Prefer authentic **Taiwan Mandarin (`台灣華語 / TOCFL`)** lexical choices when Mainland and Taiwan terms differ (e.g., `專案` for project, `資訊` for information, `品質` for quality, `軟體` for software, `捷運` for metro, `計程車` for taxi — or note regional usage if relevant).

2. **Quiz Hint Formula (`THỬ ĐOÁN XEM!`)**:
   - **Multi-character words (`≥ 2` Hanzi — standard case)**: Show the **1st Traditional character** + full-width blank underscore slots (`＿`) for the remaining characters, separated by a thin space:
     - 2 characters (`續約`) -> `續 ＿`
     - 3 characters (`來不及`) -> `來 ＿ ＿`
     - 4 characters (`一舉兩得`) -> `一 ＿ ＿ ＿`
   - **Single-character words (`1` Hanzi, e.g., `簽` *qiān*)**: Show 1 blank character slot followed by the initial Pinyin letter + underscores in parentheses:
     - 1 character (`簽`) -> `＿ (q___)`

3. **Reveal Phonetic + Grammar + Sino-Vietnamese Formula**:
   - Format on one clean, balanced metadata row right below the target word:
     `[Pinyin with tone marks]  ·  ([từ loại tiếng Việt])  ·  [[Âm Hán Việt]]`
   - Examples:
     - `xùyuē  ·  (động từ)  ·  [tục ước]`
     - `yáncháng  ·  (động từ)  ·  [diên trường]`
     - `zhōngzhǐ  ·  (động từ)  ·  [chung chỉ]`
     - `dàoqī  ·  (động từ)  ·  [đáo kỳ]`
     - `zàntíng  ·  (động từ)  ·  [tạm đình]`
   - Follow standard Pinyin orthography with accurate diacritics (`ā á ǎ à`, `ē é ě è`, `ī í ǐ ì`, `ō ó ǒ ò`, `ū úǔ ù`, `ǖ ǘ ǚ ǜ`) and Taiwan `國語` readings (e.g., `期` in `到期` -> `dàoqī` / note Taiwan colloquial `qí` only if teaching spoken variants; keep TOCFL dictionary reading consistent between Pinyin and TTS).

4. **Contextual Example Sentence + Compact Vietnamese Translation**:
   - **Line 1 (Traditional Chinese)**: Practical, natural everyday/workplace sentence (`8–16` characters ideal so it fits cleanly on 1–2 lines) using Traditional punctuation (`。`, `，`, `？`). Highlight the exact target word inside the sentence in **Electric Blue (`#3580FA`)**.
   - **Line 2 (Vietnamese Translation)**: Concise, natural Vietnamese translation right below in smaller muted silver text (`#CBD5E1`) so learners immediately grasp sentence grammar and collocations.

---

## Art Direction & Exact Pixel Layout (`1080×1920`)

### 1. Color Palette

- **Background B-Roll Grade**: Desaturated warm-olive cinematic filter (`filter: saturate(0.36) contrast(0.96) brightness(0.76)`) + subtle radial dark vignette (`rgba(10, 12, 20, 0.28)`).
- **Topic Pill Gradient**: `linear-gradient(90deg, #2F7CF6 0%, #9CA078 52%, #F4B41A 100%)` with crisp `#FFFFFF` text.
- **Glassmorphic Cards (Header & Main Card)**:
  - Fill: `rgba(24, 24, 38, 0.86)` (`#181826` at `86%` opacity) + `backdrop-filter: blur(14px)`.
  - Border: `1.5px solid rgba(255, 255, 255, 0.09)`.
  - Shadow: `0 20px 50px rgba(0, 0, 0, 0.45)`.
- **Primary Vietnamese Text & Headers**: Pure white `#FFFFFF`.
- **Target Hanzi & Keyword Highlight**: Vibrant Electric Blue `#3580FA`.
- **Countdown Digit & Timer Accent**: Warm Amber-Gold `#FBB514`.
- **Progress Bar Active Fill**: `linear-gradient(90deg, #3580FA 0%, #FBB514 100%)` over track `rgba(255, 255, 255, 0.14)`.
- **Phonetic / Metadata Row**: Cool Slate-Grey `#9CA3AF` (with Sino-Vietnamese `[...]` optionally tinted soft warm sand `#D6C7A9` or `#B6C2D9`).
- **Vietnamese Example Translation**: Soft Silver `#CBD5E1`.
- **Bottom Counter Pill**: `rgba(12, 12, 18, 0.90)` with `#FFFFFF` label (`Từ 1/5` or `Word 1/5`).

### 2. Typography Stack (Offline Windows + Web Safe)

- **Vietnamese & UI Sans-Serif**: `'Be Vietnam Pro'`, `'Inter'`, `'Segoe UI'`, `sans-serif`.
- **Traditional Chinese (`繁體中文`)**: `'Noto Sans TC'`, `'Microsoft JhengHei'` (`微軟正黑體`, built into Windows as `msjh.ttc` / `msjhbd.ttc`), `'PingFang TC'`, `sans-serif` (or `'DFKai-SB'` / `'Noto Serif TC'` only if a calligraphic brush look is explicitly requested; default to bold geometric sans-serif `'Microsoft JhengHei'` / `'Noto Sans TC'` to match the modern app-card aesthetic and maximize stroke clarity on mobile).
- **Pinyin Diacritics**: `'Inter'`, `'Segoe UI'`, `'Noto Sans'`, `sans-serif` (verify tone marks over `ǖ/ǚ` render cleanly).

### 3. Vertical Coordinate Blueprint (`1080×1920`)

Keep all UI elements locked to these exact coordinates across every word so transitions feel rock-solid:

1. **Top Topic Pill**:
   - Center X: `540px`, Top Y: `330px`, Height: `68px`, Padding: `0 44px`, Radius: `999px`.
   - Copy format: Bilingual or Vietnamese topic tag, e.g., `Quản lý Hợp đồng · 合約管理` (`28–30px` Bold `#FFFFFF`).

2. **Status Header Card**:
   - Center X: `540px`, Top Y: `486px`, Min-Width: `565px` (`padding: 24px 48px`), Radius: `28px`.
   - **State A (`QUIZ`)**:
     - Row 1: `THỬ ĐOÁN XEM!` (`36px` ExtraBold uppercase `#FFFFFF`, letter-spacing `0.03em`).
     - Row 2 (`margin-top: 14px`): Circular flag badges `🇻🇳` (`42×42px`) + `→` (`28px` `#CBD5E1`) + `🇹🇼` (`42×42px`) rendered via clean SVG circles (never rely on OS emoji font fallback, as Windows Chromium renders country flag emojis as two-letter codes `VN`/`TW` unless drawn with inline SVG!).
   - **State B (`REVEAL`)**:
     - Single centered row (`height: 108px`): `ĐÁP ÁN CHÍNH XÁC!` (`36px` ExtraBold uppercase `#FFFFFF`).

3. **Main Flashcard (`width: 948px`, `left: 66px`, `top: 704px`, `height: 646px`, `border-radius: 40px`)**:
   - **State A (`QUIZ`, `0.00s – 4.25s` of word slot)**:
     - `y_local = 145px`: Vietnamese meaning (`gia hạn`), `62px` Bold `#FFFFFF`.
     - `y_local = 315px`: Traditional Chinese Hint (`續 ＿`), `84px` Bold `#3580FA`, letter-spacing `0.12em`.
     - `y_local = 465px` (visible during `t_local = 0.95s .. 3.95s`): Countdown digit `3` (`0.95–1.95s`) -> `2` (`1.95–2.95s`) -> `1` (`2.95–3.95s`), `76px` ExtraBold `#FBB514`.
     - `y_local = 555px` (visible during `t_local = 0.95s .. 4.15s`): Centered progress track (`width: 680px`, `height: 14px`, `border-radius: 999px`); inner gradient bar width animates linearly from `100%` at `0.95s` to `0%` at `3.95s`.
   - **State B (`REVEAL`, `4.25s – 7.50s` of word slot)**:
     - `y_local = 105px`: Vietnamese meaning (`gia hạn`), `54px` Bold `#FFFFFF`.
     - `y_local = 235px`: Full Traditional Chinese Word (`續約`), `96px` ExtraBold `#3580FA`, letter-spacing `0.08em`.
     - `y_local = 345px`: `xùyuē  ·  (động từ)  ·  [tục ước]`, `33px` Medium `#9CA3AF`.
     - `y_local = 455px`: Traditional Chinese example sentence (`我們需要在合約到期前` + `<span class="hl">續約</span>` + `。`), `40px` SemiBold `#F8FAFC` (`line-height: 1.38`, `padding: 0 54px`).
     - `y_local = 545px`: Vietnamese translation (`Chúng ta cần gia hạn trước khi hợp đồng hết hạn.`), `28px` Regular `#CBD5E1` (`padding: 0 60px`).

4. **Bottom Word Counter Pill**:
   - Center X: `540px`, Top Y: `1668px`, Height: `54px`, Padding: `0 34px`, Radius: `999px`.
   - Text: `Từ 1/5` .. `Từ 5/5` (or `Word 1/5` .. `Word 5/5`), `26px` SemiBold `#FFFFFF`.

---

## Per-Word Micro-Timeline & Motion Choreography (`7.50s` Standard Slot)

Repeat this exact, addictive heartbeat for every word `i = 1..N` (offset `T0 = (i - 1) * 7.50s`, or dynamically adjusted if a word + 2x reading needs `7.6–7.8s`):

- **`T0 + 0.00s` — Card Reset & Vietnamese Prompt**:
  - Header enters `THỬ ĐOÁN XEM!` (`🇻🇳 → 🇹🇼`); bottom pill increments to `Từ i/N`.
  - Vietnamese meaning + `#3580FA` Hanzi hint fade/slide in (`translateY(10px -> 0)`, `180ms` ease-out).
  - **Audio**: VieNeu-TTS speaks the Vietnamese prompt immediately (`T0 + 0.08s`, duration `~0.55–0.85s`).
- **`T0 + 0.95s` — 3-Second Active Recall Countdown**:
  - Gold `3` pops in (`scale 1.18 -> 1.0`, `140ms`) and the `680px` blue-gold progress bar appears at `100%` width.
  - **`T0 + 0.95s .. T0 + 3.95s`**:
    - Progress bar shrinks smoothly (`linear`) from `100% -> 0%`.
    - Number flips `3` (`0.95s`) -> `2` (`1.95s`) -> `1` (`2.95s`), each with a subtle `1.15 -> 1.0` scale pulse.
    - **Audio**: Crisp mechanical stopwatch ticking (`8 ticks/sec` or `4 double-ticks/sec`, subtle wood/watch transient at `-16 dBFS`) runs continuously from `0.95s` to `3.95s`, then stops cleanly for `0.30s` of anticipation silence (`3.95s–4.25s`).
- **`T0 + 4.25s` — Answer Reveal & 2× Taiwan Mandarin Pronunciation**:
  - Header switches cleanly to compact `ĐÁP ÁN CHÍNH XÁC!`.
  - Main card content cross-pops (`scale 0.96 -> 1.0`, `200ms` cubic-bezier `(0.22, 1, 0.36, 1)`) into the full Traditional Chinese word (`#3580FA`), Pinyin + POS + `[Hán Việt]`, and bilingual example sentence.
  - **Audio**:
    - `T0 + 4.25s`: Bright pleasant two-tone bell/correct chime (*Ding!*, `~0.45s`, `-12 dBFS`, never harsh).
    - `T0 + 4.45s`: **1st `zh-TW` pronunciation** of the target word (clear, unhurried).
    - `~0.65s` clean pause after 1st reading finishes.
    - **2nd `zh-TW` pronunciation** of the target word, leaving `~0.45s` of breathing room before `T0 + 7.50s` flips to the next word!

---

## Sound Design & Dual-TTS Implementation Recipe

1. **No distracting music required (Focus-first audio mix)**:
   - **Crisp silence + rhythmic clock ticks + rewarding bell chime + crystal-clear voices** maximizes learner focus and pronunciation clarity! If ambient background music is requested, keep it below `-28 dBFS` with zero percussion so it never masks Mandarin sibilants (`x, q, j, zh, ch, sh, z, c, s`) or tone contours.
2. **Vietnamese Prompt Audio (`shared.tts_vieneu`)**:
   - Synthesize each Vietnamese prompt (`"gia hạn"`, `"mở rộng"`, ...) at `48,000 Hz` using `synth_voice(vi_text, voice="Hải Đăng", speed=1.05)` (wrap any English loanword inside a prompt in `<en>...</en>` for authentic pronunciation).
3. **Taiwan Mandarin `zh-TW` Target Word Audio (`edge-tts`)**:
   - Synthesize each Traditional Chinese word (`"續約"`, `"延長"`, ...) using `edge_tts.Communicate(zh_word, voice="zh-TW-HsiaoChenNeural", rate="-5%")` (or `"zh-TW-YunJheNeural"`), decode to `48,000 Hz` float32 via `imageio_ffmpeg`, trim leading/trailing silence, normalize peak to `0.78` (`~-2.1 dBFS`), and place **two copies** in the Reveal window separated by `0.65s`!
4. **Synthesized Precision SFX (`48,000 Hz` NumPy/SciPy)**:
   - **Stopwatch tick (`0.95s–3.95s`)**: Short `6ms` filtered impulse (`bandpass 1800–4500 Hz`) alternating primary/secondary tick (`8 Hz` cadence = 24 crisp ticks over 3.0 seconds).
   - **Correct reveal chime (`4.25s`)**: Clean harmonic bell dyad (`C6 1046.5 Hz` -> `G6 1568.0 Hz` staggered by `55ms`, exponential decay `0.55s`, soft sine + 2nd overtone).

---

## Autonomous Production, Audio & Rendering Pipeline

This template operates **100% autonomously** inside **`d:\video-ai\contents\<project-slug>\`** (or **`d:\video-ai\contents\<series-slug>\<project-slug>\`** when `--series` is supplied) from a bare vocabulary topic (e.g., `"5 từ vựng tiếng Trung phồn thể chủ đề Phỏng vấn"`) or pasted word list to a verified `1080×1920` MP4:

1. **Autonomous Lexical Curation & Simplified-Character Gate (`source-notes.md`)**:
   - Curate `N` high-utility Taiwan Mandarin (`台灣華語 / TOCFL`) words matching the topic (default `N = 5` for `~37.5s`; scale at `~7.5s/word` if `--duration` specifies otherwise) and populate all 8 columns (VI prompt, Traditional Hanzi, `續 ＿` hint, Pinyin, POS, `[Âm Hán Việt]`, Traditional Chinese sentence + VI translation).
   - Run an automated Python character validation check (using `opencc` `s2tw` comparison if installed, or explicit Simplified-codepoint blocklist) in `edit/build_audio.py` so zero Simplified characters can ever slip into production.
2. **Self-Contained Dual-TTS & Precision SFX Engine (`edit/build_audio.py` -> `assets/audio_master.wav`, `edit/timing-data.js`)**:
   - Synthesize Vietnamese prompts locally at `48,000 Hz` via `shared.tts_vieneu.synth_voice`.
   - Synthesize Taiwan Mandarin `zh-TW` pronunciations via `edge-tts` (`zh-TW-HsiaoChenNeural` or `zh-TW-YunJheNeural`), decode/resample to `48,000 Hz` via `imageio_ffmpeg`, trim silence, and place 2 readings (`0.65s` apart) per Reveal window, dynamically extending any word slot from `7.50s` to `7.80s` if a 3–4 character word needs extra breathing room.
   - Synthesize the `8 Hz` bandpass stopwatch ticks (`0.95s–3.95s`) and `C6 -> G6` harmonic reveal chime (`4.25s`) directly in `numpy`/`scipy`, exporting `assets/audio_master.wav`, `captions.srt`, `edit/audio-timing.json`, and `edit/timing-data.js`.
3. **Dual-Path Scenic Background & Deterministic Glass UI (`edit/timeline.html`)**:
   - **Background layer**: Use 2–3 generated text-free aerial Taiwan/East Asian scenic plates (`assets/images/`) with slow Ken Burns drift + `filter: saturate(0.36) contrast(0.96) brightness(0.76)` when an image generator is available, **or** render a 100% self-contained procedural Canvas/SVG atmospheric misty-mountain & terraced-valley parallax backdrop (`feTurbulence` mist + desaturated olive-slate dusk gradient) when offline.
   - **Foreground UI**: Render the blue-amber Topic Pill, frosted Status Card, inline SVG `🇻🇳 → 🇹🇼` circular flags, frosted Main Card, `'Microsoft JhengHei'` / `'Noto Sans TC'` `#3580FA` Hanzi, `#FBB514` countdown, shrinking gradient progress bar, and bottom `Từ i/N` pill deterministically from `window.setFrameTime(t)`.
4. **Two-Pass Render & Self-QA (`edit/render.py`)**:
   - Run `python edit/render.py preview` to inspect Quiz (`t = 2.0s`) and Reveal (`t = 5.5s`) sample frames (`read_file`), verifying Traditional glyph shapes, SVG flag rendering, Pinyin diacritics, and example sentence wrapping; then run `python edit/render.py full` (6 Chrome workers -> `imageio_ffmpeg` H.264 CRF 18 + AAC 192k -> `exports/<project-slug>.mp4` + flashcard cover `exports/<project-slug>-cover.jpg`), call `shared.series_catalog.register_video_in_catalog(PROJECT_DIR, ...)`, write `qa-report.md`, and re-sync `contents/video-list.md` + `contents/video-list.json`.

---

## Prompt Skeleton for Background Scenic Plates (Image/Video AI — No Text)

```text
Vertical 9:16 high-angle aerial drone photograph of [e.g., historic hillside town rooftops and misty green mountains in northern Taiwan / terraced green tea plantations rolling across foggy hills in Nantou / quiet traditional tiled rooftops and tree-lined avenues from high above].
Visual mood: calm, cinematic, atmospheric daylight with soft natural shadows, muted earthy film grading, low saturation, restful composition with even texture across the frame so dark frosted UI cards placed in the center remain effortless to read.
Strict constraints: NO text, NO billboards, NO neon signs, NO giant characters, NO lens flare, NO people looking at camera, NO watermarks.
```

---

## Vocabulary Selection & Word-Table Checklist

When creating `source-notes.md` and `script.md`, build a verified vocabulary table with **all 8 columns** checked before rendering:

| # | Nghĩa tiếng Việt (VI Prompt) | Từ Phồn Thể (`繁體`) | Hint (`THỬ ĐOÁN XEM!`) | Pinyin (`國語`) | Từ loại | Âm Hán Việt | Câu ví dụ Phồn Thể + Dịch tiếng Việt |
| :- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | gia hạn (hợp đồng) | `續約` | `續 ＿` | `xùyuē` | `(động từ)` | `[tục ước]` | `我們需要在合約到期前**續約**。` / *Chúng ta cần gia hạn trước khi hợp đồng hết hạn.* |
| 2 | kéo dài, mở rộng | `延長` | `延 ＿` | `yáncháng` | `(động từ)` | `[diên trường]` | `公司決定**延長**報名期限。` / *Công ty quyết định kéo dài thời hạn đăng ký.* |
| 3 | chấm dứt | `終止` | `終 ＿` | `zhōngzhǐ` | `(động từ)` | `[chung chỉ]` | `雙方可以隨時**終止**這份協議。` / *Hai bên có thể chấm dứt thỏa thuận này bất cứ lúc nào.* |
| 4 | hết hạn, đáo hạn | `到期` | `到 ＿` | `dàoqī` | `(động từ)` | `[đáo kỳ]` | `這個優惠活動月底就會**到期**。` / *Chương trình ưu đãi này cuối tháng sẽ hết hạn.* |
| 5 | tạm dừng | `暫停` | `暫 ＿` | `zàntíng` | `(động từ)` | `[tạm đình]` | `因為經費問題，他們只好**暫停**計畫。` / *Vì vấn đề kinh phí, họ đành tạm dừng kế hoạch.* |

Quality checks before final export:
- Every Chinese character in `Từ Phồn Thể`, `Hint`, and `Câu ví dụ` is 100% Traditional (`繁體`), rendered in `'Microsoft JhengHei'` or `'Noto Sans TC'`.
- `🇻🇳 → 🇹🇼` flags are crisp inline SVGs (never broken `VN`/`TW` text letters).
- Progress bar reaches `0%` cleanly right as countdown `1` finishes, followed by the chime and 2× unclipped `zh-TW` readings.
- Target word highlight inside the Chinese example sentence matches `#3580FA`.

## Deliverables

At minimum: `source-notes.md` (verified 8-column Traditional Chinese vocabulary table), `creative-brief.md`, `script.md`, `storyboard.csv`, `asset-prompts.md`, `sfx-cue-sheet.md`, `captions.srt` (bilingual study captions for platform upload), and timeline/render code. When workspace rendering tools (`Playwright` + `FFmpeg` + `VieNeu-TTS` + `edge-tts`) are available, generate, mux, and QA the complete `1080×1920` MP4.
