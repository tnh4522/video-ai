# Visual, Layout & JSON Schema Specification

## 1. Visual System & Typography

- **Chalkboard Backdrop (`timeline_template.html`)**:
  - Walnut-teak wood bevel (`#755336` outer, `#94714c` inner bevel) framing a radial matte green slate gradient (`#2b4837 -> #1a3227 -> #102219`) with faint architectural grid lines and deterministic slate grain.
- **Palette Tokens**:
  - `ink`: `#eff1e2` (chalk white headlines & body)
  - `dim`: `#b6c8bb` (secondary labels, credits, inactive progress steps)
  - `gold`: `#e8c670` (Taiwan map pin, active cards, callout headlines, accent numbers)
  - `mint`: `#acd8ae` (positive strengths, pros column, Taiwan coastline `#8ec39b` over `#34624b`)
  - `blue`: `#aad0da` (Traditional Chinese city tags, EMI/language cards, coastal halo)
  - `coral`: `#f3a38d` (honest caveats, cons column, challenge callouts)
- **Fonts (100% Offline-Safe)**:
  - **Serif Headlines & Big Numbers**: `Editorial` (`edit/fonts/SourceSerif4.ttf`, bundled in `shared/taiwan_uni_explorer/resources/` — complete Vietnamese diacritic coverage).
  - **UI Body & Captions**: `"Segoe UI", "Microsoft JhengHei", sans-serif`.
  - **Traditional Chinese (`繁體中文`)**: `"Microsoft JhengHei", "DFKai-SB", "Arial Unicode MS", sans-serif`.

## 2. Responsive Layout Blueprints

### Layout A — `9:16` Vertical (tối thiểu FullHD `1080×1920`; hỗ trợ `2K`/`4K`, `60–90s`, default `75s`)
- **Top Brand Header (`y = 73..180`)**: Circular-clipped `76×76` `Taiwan Chinese Lab` logo at `(66, 73)` + lockup + right-aligned `台灣中文研究室`.
- **Stage (`y = 192..1452`, `x = 65..1015`)**: Section eyebrow (`y=244`), serif headline (`y=354`), photos/map/cards.
- **Subtitle Pill (`y_center = 1552`)**: `x = 92..920` (`width = 828`, center `506`) — intentionally shifted left of `x = 940` so TikTok/Reels/Shorts right-rail icons never cover text. Auto-scales cleanly if 3 lines are needed.
- **Photo Credit & 6-Act Bar**: Credit at `y = 1682` (tracks active sub-shot when `shots: [...]` rotates); 6-act bar at `y = 1740..1785`.

### Layout B — `16:9` Horizontal (tối thiểu FullHD `1920×1080`; hỗ trợ `2K`/`4K`, `120–180s`, default `150s`)
- **Top Brand Header (`y = 38..130`)**: Circular `72×72` logo at `(64, 38)` + lockup + right-aligned `school zh_name · 台灣中文研究室`.
- **Two-Column Spread (`y = 148..880`)**:
  - **Left Column (`x = 64..924`, `w = 860`)**: Hero photo(s), rotating `shots` sequence, split photos, or context photo + spec/takeaway card.
  - **Right Column (`x = 960..1856`, `w = 896`)**: Section headline + Taiwan locator map, 2×2 Spec Grid, comparison cards, 3–4 row bullets, animated `cost_chart` bars, or 2-column Pros/Cons matrix.
- **Subtitle Pill (`y_center = 944`, `w = 1260`)** + **Compact 6-Act Bar (`y = 1016..1050`)** + right-aligned credit (`x = 1856, y = 1044`).

## 3. Cover Composition & `1:1` Grid Safe Zone

- **9:16 Cover (`1080×1920`)**: Shorts/TikTok/Reels grid crops to the center `1080×1080` square (`y = 420..1500`).
  - Keep hero campus focal zone (`y = 420..985`), university crest(s), location kicker, large gold acronym/hook title (`big_title`), Vietnamese name (`sub1`, `sub2`), concise `tagline`, and keyword `pills` strictly inside `y = 420..1470`.
  - Secondary Traditional Chinese name (`zh_name`) and photo credit sit cleanly below `y = 1574`.
- **16:9 Cover (`1920×1080`)**: Two-column YouTube thumbnail — left `920×840` hero campus photo + crest(s); right `854×840` emerald card with kicker, `152px` gold title, Vietnamese name, tagline, and 3 highlight pills.

## 4. Declarative File Schemas (`edit/`)

### `edit/config.json`

```json
{
  "title": "Khám phá Đại học Sư phạm Quốc lập Đài Loan (NTNU)",
  "series_name": "Đại học Đài Loan",
  "aspect": "9:16",
  "duration": 75.0,
  "voice": "Hải Đăng",
  "speed": 1.10,
  "university": "NTNU",
  "vi_name": "Đại học Sư phạm Quốc lập Đài Loan",
  "zh_name": "國立臺灣師範大學",
  "en_name": "National Taiwan Normal University",
  "acronym": "NTNU",
  "founded": 1922,
  "header_sub": "Khám phá Đại học Đài Loan",
  "map": {
    "kicker": "CƠ SỞ HÒA BÌNH",
    "city_vi": "Đài Bắc",
    "city_sub": "臺北市  /  Taipei",
    "district": "Quận Đại An · Ga Cổ Đình & Đài Điện",
    "lon": 121.528,
    "lat": 25.026
  },
  "facts": [
    ["QS THẾ GIỚI", "#27 Giáo dục", "Châu Á #80 · Thế giới #423", "Mạnh nhất Sư phạm"],
    ["HỌC PHÍ CỬ NHÂN", "47.180–55.200", "TWD/kỳ · tùy ngành", "≈ 38–44 triệu VND"],
    ["HỌC BỔNG NTNU", "Miễn học phí", "Năm đầu Cử nhân/Thạc sĩ", "Tiến sĩ tối đa 3 năm"],
    ["NGÀNH MŨI NHỌN", "Giáo dục · MTC", "Âm nhạc & Mỹ thuật", "Hệ Anh & Hoa ngữ"]
  ],
  "spec_note": "Bậc cử nhân quốc tế · Học phí & tuyển sinh theo công bố OIA chính thức",
  "admissions": {
    "academic_year": "2026–2027 · 115 AY",
    "checked_date": "2026-08-15",
    "intakes": [
      {
        "term": "Kỳ Thu (Tháng 9)",
        "levels": "Cử nhân · Thạc sĩ · Tiến sĩ",
        "window": "Đợt 1: 10–12 · Đợt 2: 01–03",
        "status": "Kỳ chính"
      },
      {
        "term": "Kỳ Xuân (Tháng 2)",
        "levels": "Thạc sĩ · Tiến sĩ (tùy khoa)",
        "window": "Tháng 08 – 10 hằng năm",
        "status": "Tùy ngành"
      }
    ],
    "languages": [
      {
        "track": "Hệ tiếng Trung",
        "detail": "Đa số ngành Cử nhân & Sau ĐH",
        "req": "TOCFL A2–B2"
      },
      {
        "track": "Hệ tiếng Anh (EMI)",
        "detail": "Giáo dục, Quản trị, Khoa học, Quốc tế",
        "req": "IELTS 5.5–6.5+"
      }
    ],
    "application_docs": ["Học bạ / Bảng điểm", "Study Plan", "2 Thư giới thiệu", "Chứng chỉ ngoại ngữ", "Tài chính"],
    "portal": "Cổng OIA chính thức: bds.oia.ntnu.edu.tw"
  },
  "scholarships": [
    {
      "level": "CỬ NHÂN",
      "name": "Học bổng Tân sinh viên & MOE",
      "benefit": "Miễn học phí năm 1 · Xét gia hạn GPA",
      "stipend": "MOE +15k TWD/th",
      "note": "Tự động xét cùng hồ sơ nhập học"
    },
    {
      "level": "THẠC SĨ",
      "name": "Học bổng Sau ĐH & ICDF",
      "benefit": "Miễn học phí + hỗ trợ KTX ưu tiên",
      "stipend": "10–20k TWD/th",
      "note": "MOE 20k/th · ICDF toàn phần ngành liên kết"
    },
    {
      "level": "TIẾN SĨ",
      "name": "Học bổng Tiến sĩ & RA Lab",
      "benefit": "Miễn học phí tối đa 3 năm",
      "stipend": "15–25k TWD/th",
      "note": "Kết hợp trợ giảng TA / trợ lý NSTC"
    }
  ],
  "cover": {
    "shot": "cover",
    "fy": 0.44,
    "kicker": "HÒA BÌNH · ĐÀI BẮC  /  1922",
    "big_title": "Đài Sư Đại",
    "sub1": "Đại học Sư phạm Quốc lập",
    "sub2": "Đài Loan  ·  NTNU",
    "tagline": "Top 27 Giáo dục · Cái nôi tiếng Trung Đài Loan",
    "pills": ["#27 QS Giáo dục", "47–55k TWD/kỳ", "MTC Hoa ngữ"]
  },
  "closing": {
    "line1": "Giáo dục, ngôn ngữ & nghệ thuật",
    "line2": "giữa lòng Đài Bắc",
    "cta": "Bạn muốn mình khám phá trường nào tiếp theo?"
  }
}
```

- **Multi-campus / multi-city maps**: Add `"pins": [{"label": "...", "short": "Tân Trúc", "lon": 120.997, "lat": 24.787}, ...]` inside `"map"` (generated automatically when `--university2` is passed to `scaffold`). When `pins.length > 1`, mini callout badges with anti-overlap tag placement + dashed gold route arcs connect pins and colliding city labels declutter automatically.
- **Comparison episodes**: Pass `--university <U1> --university2 <U2>` (or set `"university"` + `"university2"` / `"logo"` + `"logo2"`) to display both university crests side by side in `opener`, `spec` (`9:16` & `16:9`), `closing` summary, and `cover`, with merged photo credits across `shot` & `shot2`.
- **Thematic guides without a single school logo**: Omit `"university"` / `"logo"` and set `"custom_crest": {"hanzi": "碩士", "subtitle": "TAIWAN MASTER"}`.

### `edit/shot-list.json`
Maps each shot key to `[filename, caption_label, focal_y]` (or `{"file": "...", "label": "...", "fy": 0.45, "fx": 0.5, "contain": false, "credit": "..."}`). Paths resolve under `sources/images/<UNI>/` or `sources/images/` (e.g. `"NYCU/nano-cleanroom.jpg"`). Use `"contain": true` for infographics, posters, or charts that must not be cropped, and `"fx"` to frame wide landscape photos cleanly inside vertical split slots.

### `edit/scenes.json` — Supported Scene Modes (11 Modes)

Every scene supports: `id`, `act` (`0..5`), `mode`, `start`, `end`, `vo` (or `vo_split`), `captions` (`[line1, line2]`), `caption_mode` (`"ON"` or `"OFF"`), `tag`, `title`, and `shot` **or `shots: ["p1", "p2", ...]`** (auto-rotates every `shot_duration` or equally across the scene with `0.35s` cross-dissolve and dynamic label/credit updates).

| `mode` | Recommended Acts | Extra Scene Fields | Visual Layout |
| :--- | :--- | :--- | :--- |
| `opener` | Act 1 (`act: 0`) | Optional `shot2`, `badge1`, `badge2`, `overlay_title` + `overlay_sub`, or `banner: {title, sub}` | Hero photo (or 2-photo split) + crest(s) + Taiwan Locator Map |
| `spec` | Act 2 (`act: 1`) | `active_fact` (`0..3` or `[2, 3]` / `active_fact_mid`), optional `spec_note` | 4-tile Quick-Fact Grid + crest(s) + context photo(s) |
| `feature` | Act 3–5 | `callout` (auto-wraps up to 2 lines), `note`, optional `highlights: [...]` (`16:9`) | Hero photo(s) + label + serif callout + wrapped note |
| `split_photos` | Act 3–4 | `shot2`, `badge1`, `badge2`, `callout`, `note` | Dual side-by-side framed photos + dual labels + takeaway |
| `split_cards` | Act 3–5 | `cards: {accent, leftTitle, leftBig, leftSub, rightTitle, rightBig, rightSub, foot}` | Context photo(s) + 2 side-by-side comparison chalk cards |
| `bullets` | Act 3–5 | `card: {accent, heading, rows: [[key, detail], ...]}` (3–4 rows) | Context photo(s) + 3–4 row structured chalkboard breakdown |
| `cost_chart` | Act 3–4 | `chart: {heading, unit, accent, total_label, total_value, items: [{label, value, display, color, note}]}` | Context photo(s) + animated horizontal bar breakdown + total bar |
| `scholarship_tiers` | Act 4 (`act: 3`) | `scholarships: {heading, badge, accent, foot, tiers: [{level, name, benefit, stipend, note, color}]}` (falls back to `config.scholarships`; 2–5 rows) | Context photo(s) + per-degree/track color-coded scholarship breakdown board with stipend pills |
| `admissions_board` | Act 5 (`act: 4`) | `admissions: {term_badge, heading, accent, intakes: [{term, levels, window, status, color}], languages: [{track, detail, req, color}], docs, portal}` (falls back to `config.admissions`) | Context photo(s) + current/upcoming Academic Year badge, Fall/Spring intake windows, Chinese vs EMI language cards, core documents & OIA portal |
| `verdict_matrix` | Act 5 (`act: 4`) | `matrix: {pros_title, pros: [...], cons_title, cons: [...], takeaway_label, takeaway}` | Compact photo(s) + Mint Pros vs Coral Cons + Gold takeaway bar |
| `closing` | Act 6 (`act: 5`) | Optional `variant: "summary" \| "cta"`, `line1`, `line2`, `sub`, `note` | `"summary"`: hero photo + school verdict card; `"cta"`: centered `176×176` `Taiwan Chinese Lab` logo + pulsing CTA pill |
