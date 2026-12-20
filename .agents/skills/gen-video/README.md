# gen-video Agent Skill

An autonomous, end-to-end Agent Skill for turning a short topic, article URL, pasted text, or uploaded source into a researched, scripted, voiced, scored, and rendered short-form video (`MP4`).

## Project Location (`d:\video-ai`)

All generated video content folders **must** be saved inside `d:\video-ai\contents\<project-slug>\`, or `d:\video-ai\contents\<series-slug>\<project-slug>\` when `--series "<tên series>"` is provided (`--series` is normalized to an ASCII kebab-case slug like `tieng-trung-giao-tiep-moi-ngay` and is used purely for directory organization):

```text
d:\video-ai\
├── .agents\
│   └── skills\
│       └── gen-video\
│           ├── SKILL.md
│           ├── README.md
│           ├── templates\
│           └── examples\
├── shared\
│   ├── tts_vieneu.py
│   └── series_catalog.py
└── contents\
    ├── video-list.md          # Danh sách video theo series (tự cập nhật)
    ├── video-list.json        # Dữ liệu JSON đồng bộ tự động
    └── [<series-slug>\]
        └── <project-slug>\
            ├── source-notes.md
            ├── script.md
            ├── storyboard.csv
            ├── assets\
            ├── edit\
            ├── exports\
            │   ├── <project-slug>.mp4
            │   └── <project-slug>-cover.jpg
            └── qa-report.md
```

## Autonomous Templates

Every template in `templates/` is **100% self-contained** — defining its own narrative architecture, FullHD+ (`>= 1080×1920` / `>= 1920×1080`) coordinate & color system, programmatic/hybrid visual modules, procedural 48 kHz audio/SFX pipeline (`edit/build_audio.py`), deterministic HTML/SVG/Canvas timeline (`edit/timeline.html`), and two-pass Playwright + FFmpeg render & QA workflow (`edit/render.py`):

- **`creative/free-style-sfx`** (`templates/creative-free-style-sfx.md`): Modern dark-navy & teal editorial explainer with glassmorphic UI cards, vector flowcharts/charts, kinetic typography, `VieNeu-TTS`, and procedural ambient electronic music & UI micro-SFX. *(Default for tech, AI, science, and general topics.)*
- **`creative/heritage-explainer`** (`templates/creative-heritage-explainer.md`): Cultural, historical, literary, and etymological explainer across 4 atmospheric color worlds (riverscape silhouettes, dark lacquer & ember, aged *giấy dó* parchment & sumi-ink, night indigo), verified Hán–Nôm calligraphy & distressed royal seals, context-aware smart captions, traditional chamber underscore (*đàn tranh*, *sáo trúc*, war drums), and organic foley.
- **`creative/geo-map-explainer`** (`templates/creative-geo-map-explainer.md`): Dynamic cartographic & 2.5D "peg/pawn" character diorama explainer combining modern satellite bathymetry maps, vintage shaded-relief flashback maps (CRT scanline + rolling serif year odometer), global whip-pans, locked binary `#E5771B` vs `#389DE6` color coding, `#FEE430` counters, and always-on 2–5 word micro-captions.
- **`creative/map-anthem-30s`** (`templates/creative-map-anthem-30s.md`): Celebratory `"Place in 30 Seconds"` (`~32–40s`) musical 3D-map showcase driven by an original `lyria-3.5` pop-folk vocal anthem (with offline rhythmic-TTS + `122 BPM` folk-pop fallback), 3D-extruded white sculptural map, interlocking honeycomb hexagon icon clusters, teardrop pins, seasonal particles, waving 3D flag, and 1–2 word beat-synced lyrics.
- **`creative/taiwan-uni-explorer`** (`templates/creative-taiwan-uni-explorer.md`): Multi-platform (`9:16` `60–90s` & `16:9` `120–180s`) study-abroad explainer for Vietnamese students exploring universities in Taiwan — featuring the framed green chalkboard background (`#263D2E`–`#0F1913` + `#DCE5DC` / `#D4B951` / `#82BD92`), `Taiwan Chinese Lab` circular emblem, SVG Taiwan city locator map, 4-tile Quick-Fact Spec Sheet (Ranking, Tuition, Scholarships, Top Majors), verified photos of each featured major collected from the target university, campus/dorm life, and `VieNeu-TTS` narration.
- **`learning/zh-tw-vocab-quiz`** (`templates/learning-zh-tw-vocab-quiz.md`): Loopable 3-second active-recall flashcard quiz (`~37.5s` / 5 words) for **Traditional Chinese (`繁體中文` / TOCFL)** with `THỬ ĐOÁN XEM! 🇻🇳 → 🇹🇼`, `續 ＿` hints, shrinking gradient timer, `Pinyin · (từ loại) · [Âm Hán Việt]`, bilingual examples, and `VieNeu-TTS` + 2× `zh-TW` neural pronunciations.
- **`learning/zh-tw-chalkboard-lesson`** (`templates/learning-zh-tw-chalkboard-lesson.md`): Framed green classroom chalkboard conversational mini-lesson (`90–150s`) strictly in **100% Traditional Chinese (`繁體中文`) & Taiwan `台灣華語` context**, featuring 5-color dusty chalk, stroke-by-stroke Hanzi writing (`DFKai-SB` + `hanzi-writer-data`), chalk doodles, wooden felt-eraser wipes, 2-speed shadowing, and situational roleplay quizzes.

## Usage

```text
/gen-video [--template <template-name>] [--series "<series-name>"] [--duration <sec>] [--speed <mult>] [--language <lang>] <topic, text, or URL>
```

Examples:

```text
/gen-video --template creative/free-style-sfx --duration 60 "Giải thích cơ chế RAG trong AI tạo sinh"
/gen-video --template creative/heritage-explainer --series "Giải mã lịch sử Việt" --duration 90 --speed 1.05 "Vì sao Nam quốc sơn hà được gọi là bản Tuyên ngôn độc lập đầu tiên?"
/gen-video --template creative/geo-map-explainer --duration 90 --speed 1.15 "Vì sao máy bay thương mại hiếm khi bay qua cao nguyên Tây Tạng?"
/gen-video --template creative/map-anthem-30s --duration 36 --language vi "Việt Nam trong 30 giây"
/gen-video --template creative/taiwan-uni-explorer --series "Đại học Đài Loan" --aspect 9:16 --duration 75 "Khám phá Đại học Quốc lập Đài Loan (NTU)"
/gen-video --template creative/taiwan-uni-explorer --series "Đại học Đài Loan" --aspect 16:9 --duration 150 "Khám phá Đại học Quốc lập Đài Loan (NTU)"
/gen-video --template learning/zh-tw-vocab-quiz --series "Từ vựng TOCFL mỗi ngày" "5 từ vựng tiếng Trung phồn thể chủ đề Quản lý hợp đồng công sở"
/gen-video --template learning/zh-tw-chalkboard-lesson --series "Tiếng Trung giao tiếp mỗi ngày" --duration 135 "5 cách nói cảm ơn tự nhiên ở Đài Loan ngoài 謝謝"
```
