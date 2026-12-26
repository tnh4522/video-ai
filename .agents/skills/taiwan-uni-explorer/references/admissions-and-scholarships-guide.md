# Admissions, Scholarships, Majors & Language Research Protocol

> **Scope**: Mandatory research, verification, and synthesis protocol for every video produced with `--template creative/taiwan-uni-explorer`. Ensures the AI agent retrieves **current or upcoming** official admissions and scholarship data directly from Taiwan university & government portals rather than relying on outdated memory.

---

## 1. Dynamic Academic-Year Anchor & Zero-Fabrication Rule

1. **Check the current date first** and determine the active or next upcoming intake cycles:
   - **Taiwan ROC Academic Year (`民國學年度`) Formula**: `ROC_AY = Gregorian_Start_Year - 1911`
     - Example: Academic Year `2026–2027` = **`115 學年度` (`115 AY`)** (`Fall 2026` Sept + `Spring 2027` Feb).
     - Example: Academic Year `2027–2028` = **`116 學年度` (`116 AY`)** (`Fall 2027` Sept + `Spring 2028` Feb).
   - **Target Priority**: Always prioritize the **currently open admissions cycle** OR the **next upcoming Fall (`秋季班`) / Spring (`春季班`) cycle**. Never treat 2022–2024 archived brochures as current when a newer official guideline (`外國學生入學簡章` / `International Student Admission Guidelines`) exists.
2. **Zero-Fabrication & Transparent Fallback**:
   - Never guess deadlines, monthly stipends, tuition numbers, or claim a school offers `TaiwanICDF`, `INTENSE`, or `1+4` without checking an official source.
   - If the upcoming cycle's exact calendar is not yet published on the university's OIA/OGA site, cite the **latest published cycle** clearly as a reference (`Tham khảo lịch kỳ gần nhất [năm] — lịch kỳ tới chưa công bố chính thức; đối chiếu cổng OIA`) and mark the status badge as `"Sắp mở / Tham khảo"`.

---

## 2. Official Source Priority & Query Playbook

Run `search_web` first, then open official `.edu.tw` guidelines/PDFs (via `browser` subagent when pages are JS-rendered or host interactive program tables):

1. **Tier 1 — Target University Official Portals (`*.edu.tw`)**:
   - Office of International Affairs (`OIA` / `OGA` / `國際事務處`) admissions portal & current Admission Guidelines PDF (`外國學生申請入學簡章`).
   - Official International Student Scholarship Regulations (`外國學生獎學金辦法`).
   - Official Degree / Department Program Matrix (filtering by Undergraduate / Master / PhD and **EMI / English-taught** vs **Chinese-taught**).
   - Office of Academic Affairs / Cashier Division Tuition & Miscellaneous Fees (`學雜費收費標準`).
2. **Tier 2 — Official Taiwan Government & Scholarship Portals**:
   - **Study in Taiwan (FICHET / MOE)**: `studyintaiwan.org` (program search by degree, language, scholarship).
   - **MOE Taiwan Scholarship & Huayu Enrichment Scholarship (HES)**: `taiwanscholarship.moe.gov.tw` & Taipei Economic and Cultural Office in Vietnam (`TECO Hà Nội` / `TP.HCM`).
   - **TaiwanICDF Higher Education Scholarship**: `icdf.org.tw` — **strictly verify** whether the target university AND specific degree program appear on the current partner list.
   - **INTENSE Program (`新型專班`)**: `intense.edu.tw` / school OIA announcements — **verify** whether the school runs active Vietnam/SEA corporate-sponsored tracks.
   - **NSTC / Academia Sinica TIGP**: `tigp.sinica.edu.tw` (for partnered PhD tracks).

### Recommended Search Queries per University

Replace `<domain>` with the university's official domain (e.g., `ntu.edu.tw`, `ncku.edu.tw`, `tmu.edu.tw`):

- `site:<domain> "International Student" admission guidelines Fall Spring 2026 OR 2027`
- `site:<domain> "外國學生" 招生簡章 115 OR 116`
- `site:<domain> international student scholarship undergraduate master PhD stipend waiver`
- `site:<domain> English-taught degree programs EMI undergraduate master PhD`
- `site:<domain> tuition fees international students per semester TWD`
- `site:<domain> "INTENSE" OR "新型專班" OR "1+4" international`
- `site:icdf.org.tw "<University English Name>" scholarship programs`

---

## 3. Mandatory 5-Part Dossier in `source-notes.md`

Before writing `script.md` or `edit/scenes.json`, record all five verified sections inside `source-notes.md` (with `checked_date` and direct source URLs for every claim):

### Part A — Chi tiết chương trình học bổng theo từng hệ (`Scholarships by Degree & Track`)

Separate **University Scholarships (`Học bổng Trường`)** vs **Government / External Scholarships (`Học bổng Chính phủ & Doanh nghiệp`)**, and break down by **degree level**:

| Hệ / Bậc học | Học bổng Trường (Loại/Hạng, mức miễn, trợ cấp TWD/tháng, thời hạn, điều kiện gia hạn) | Học bổng Chính phủ / Bên thứ ba áp dụng |
| :--- | :--- | :--- |
| **Cử nhân (`學士 / UG`)** | Miễn 100%/50% học phí (Type A/B/C), hỗ trợ KTX, trợ cấp sinh hoạt (nếu có), điều kiện GPA & tín chỉ duy trì từng năm | Học bổng MOE (`40.000 TWD/kỳ` + `15.000 TWD/tháng`, tối đa 4 năm); MOFA (nếu đủ chuẩn) |
| **Thạc sĩ (`碩士 / Master`)** | Miễn học phí + trợ cấp `TWD/tháng` (thường 1–2 năm), học bổng khoa/viện, trợ giảng `TA` / trợ lý nghiên cứu `RA` | MOE (`40.000 TWD/kỳ` + `20.000 TWD/tháng`, 2 năm); **TaiwanICDF** (*chỉ ghi nếu trường/ngành nằm trong danh sách liên kết hiện hành*) |
| **Tiến sĩ (`博士 / PhD`)** | Miễn học phí + trợ cấp `TWD/tháng` (thường 3–4 năm), quỹ Lab / giáo sư, trợ lý nghiên cứu `RA` | MOE (`20.000 TWD/tháng`, 4 năm); NSTC / **TIGP** (nếu liên kết Academia Sinica); TaiwanICDF (nếu có) |
| **Hệ đặc biệt (*nếu trường có*)** | `Hệ 1+4` (1 năm dự bị Hoa ngữ + 4 năm Cử nhân), `Hệ INTENSE / 新型專班` (chính phủ + doanh nghiệp tài trợ), Song bằng | Học bổng Hoa ngữ `HES` (nếu trường có trung tâm Hoa ngữ trực thuộc, ví dụ MTC của NTNU) |

> **Critical Detail**: Explicitly note whether the university scholarship is **auto-considered** with the admission application (tick a box in the portal) or requires a **separate form/recommendation**, and state any **non-stacking rule** (students usually cannot hold MOE/ICDF and University tuition waivers simultaneously).

### Part B — Ngành học & Viện/Khoa tiêu biểu (`Colleges, Flagship Majors & Degree Matrix`)

- List the university's real colleges (`學院`) and **3–6 flagship majors** relevant to Vietnamese applicants.
- For each major/group, verify:
  - **Bậc đào tạo (`Degree Levels`)**: Cử nhân / Thạc sĩ / Tiến sĩ.
  - **Ngôn ngữ giảng dạy (`Instruction Language`)**: `全中文` (Tiếng Trung), `EMI / 全英語` (Tiếng Anh), hoặc `Song ngữ`.
  - **Điểm mạnh thực tế**: Xếp hạng ngành (QS/THE by Subject + năm), phòng lab/bệnh viện/doanh nghiệp liên kết, tỷ lệ thực tập.

### Part C — Kỳ nhập học (`Intakes / Semesters`)

Always separate **Kỳ Thu (`秋季班`, tháng 9)** vs **Kỳ Xuân (`春季班`, tháng 2)** by degree level — this is a frequent mistake in Taiwan study-abroad content:
- Many national universities in Taiwan open **Cử nhân (`UG`) ONLY in Fall (`秋季班`)**, while **Thạc sĩ & Tiến sĩ (`Master/PhD`)** open in **both Fall and Spring (`春季班`)** (sometimes only selected departments in Spring).
- Verify whether the university has **1 round or 2+ rounds** (`Đợt 1 / Round 1`, `Đợt 2 / Round 2`) for Fall admission, and note which round is recommended for scholarship applicants (often Round 1 / earlier rounds for MOE or ICDF deadlines!).

### Part D — Ngôn ngữ giảng dạy & Yêu cầu đầu vào (`Instruction Languages & Proficiency`)

Record verified baseline thresholds (and note stricter departmental exceptions like Medicine, Law, or Journalism):
- **Hệ tiếng Trung (`全中文`)**: Minimum `TOCFL` level (`A2` / `B1` / `B2` / `C1` — specify Taiwan `TOCFL`, clarifying `Band A/B/C`).
- **Hệ tiếng Anh (`EMI / 全英語`)**: Minimum `IELTS` / `TOEFL iBT` / `TOEIC` / `CEFR` (`B1` / `B2`), plus scope of EMI programs (e.g., all-English undergraduate tracks vs mostly graduate EMI).
- **Lộ trình bổ sung**: Whether the school accepts conditional admission, offers an affiliated Mandarin Center, or runs `1+4` / bilingual tracks.

### Part E — Thông tin tuyển sinh hiện tại / tương lai (`Current / Upcoming Admissions`)

Record:
- **Năm học mục tiêu (`Academic Year`)**: e.g., `2026–2027 (115 AY)` or `2027–2028 (116 AY)`.
- **Mốc thời gian nộp hồ sơ**: Exact open–close dates per round (Fall Round 1, Fall Round 2, Spring), plus approximate result announcement month.
- **Lệ phí nộp hồ sơ (`Application Fee`)**: Exact `TWD` / `USD` (or fee waiver conditions if applicable).
- **Hồ sơ cốt lõi**: Học bạ/Bảng điểm (`GPA` khuyến nghị), Bằng tốt nghiệp, Kế hoạch học tập (`Study Plan` / `Research Proposal`), `2` Thư giới thiệu, Chứng chỉ ngoại ngữ (`TOCFL`/`IELTS`/`TOEFL`), Chứng minh tài chính (`Financial Statement`), Phỏng vấn/Portfolio (nếu ngành đặc thù).
- **Cổng nộp hồ sơ chính thức (`Official Portal`)**: Exact verified `.edu.tw` OIA/Admissions domain.

---

## 4. Mapping Researched Facts into `edit/config.json` & `edit/scenes.json`

### Populate Structured Metadata in `edit/config.json`
Fill `"admissions"` and `"scholarships"` in `edit/config.json` (scaffolded automatically by `scaffold.py`) — remove all `"TBD"` placeholders before rendering so `audit_project_storyboard()` confirms full 5-dimension coverage.

### Recommended Act Integration (No Clutter, High Value)

#### For `9:16` Vertical Shorts / Reels / TikTok (`75–90s`, 10–13 scenes)
Keep narration crisp (`<= 4.8 words/s`) while letting structured chalkboard cards carry scannable specifics:
- **Act 1 (`opener`, 1–2 scenes)**: Hook + Taiwan Locator Map.
- **Act 2 (`spec`, 2–3 scenes)**: 4-tile Quick Facts (`Xếp hạng`, `Học phí TWD & VND`, `Học bổng nổi bật`, `Ngành mũi nhọn + Hệ ngôn ngữ`).
- **Act 3 (`feature` / `split_photos` / `bullets`, 2–3 scenes)**: Flagship Majors & Colleges + verified major photos + EMI vs Chinese-taught highlights.
- **Act 4 (`scholarship_tiers` + optional `cost_chart` / `split_cards`, 2 scenes)**: Dedicated **`scholarship_tiers`** scene breaking down Cử nhân / Thạc sĩ / Tiến sĩ / Chính phủ-Đặc biệt with real waivers & monthly stipends!
- **Act 5 (`admissions_board` + `verdict_matrix`, 2 scenes)**: Dedicated **`admissions_board`** scene showing current/upcoming Academic Year badge, Fall vs Spring intakes & windows, Chinese vs EMI language thresholds (`TOCFL`/`IELTS`), core documents, and official OIA portal — followed by honest `verdict_matrix`.
- **Act 6 (`closing`, 1–2 scenes)**: Summary verdict + `Taiwan Chinese Lab` CTA.

#### For `16:9` Horizontal YouTube / Facebook Deep-Dive (`150–180s`, 14–18 scenes)
Expand Acts 3–5 to give viewers an actionable admissions handbook:
- Dedicate separate scenes to **Colleges & Flagship Majors + Language Matrix**, **Detailed `scholarship_tiers` (University vs MOE/ICDF/INTENSE/RA)**, **Tuition & Living `cost_chart`**, **Full `admissions_board` (Round 1/2 Fall & Spring + TOCFL/IELTS + Documents + Portal)**, and **Honest `verdict_matrix`**.

#### For Dual-University Comparisons (`--university <U1> --university2 <U2>`)
- Use `scholarship_tiers` to compare scholarship packages across both schools by degree level (e.g., `TMU CỬ NHÂN`, `CMU CỬ NHÂN`, `SAU ĐH TMU`, `SAU ĐH CMU`) or use `split_cards` + `scholarship_tiers` so viewers immediately see which school offers stronger stipends at their target level.
- Use `admissions_board` to show both schools' Fall/Spring windows, EMI vs Chinese tracks, and official OIA domains side by side.
