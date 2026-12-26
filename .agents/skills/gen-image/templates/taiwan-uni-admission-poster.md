# Template: `taiwan-uni-admission-poster`

Flagship study-abroad admissions infographic template for **Taiwan Chinese Lab (`台灣中文研究室`)**, powered by `shared/taiwan_uni_poster/`.

## 1. Visual Identity & Brand Tokens

Derived directly from `channel/taiwan-chinese-lab/Taiwan Chinese Lab Logo.png` and `Taiwan Chinese Learning Banner.png`:

| Token | Hex | Usage |
| :--- | :--- | :--- |
| Warm Ivory Paper | `#FCF6EA` / `#FFFDF8` | Poster backdrop & card surface |
| Deep Taiwan Pine | `#1B4231` / `#224E3B` | Brand title, hero kicker, card headers, primary timeline pills, bottom foreground hill |
| Sage Olive | `#587D5B` / `#819E72` | `台灣中文研究室` badge, Card 2 checkmarks, secondary pill, mid rolling hill |
| Soft Celadon Tint | `#E5EFE2` / `#EEF4EC` | Tuition / misc sub-banners, dormitory strip |
| Warm Persimmon | `#D9621C` / `#E57227` | Highlighted university name, key numbers (`300`, `25.000`, `≥ 6.0`), enrollment timeline pills, numbered badges `1–4` |
| Brand Apricot | `#ED9B4C` / `#FBE2A4` | Plum blossoms, megaphone accents, `2027` year card, scholarship box |

- **Typography**: `Be Vietnam Pro` (Vietnamese UI/infographic primary, tabular numerals) + `Noto Sans TC` (authentic Taiwan Traditional Chinese `繁體中文`).
- **Resolution**: Logical width `1200px` × auto-calibrated height (`~1260–1420px`) exported at `2×` Retina → **`2400 × ~2520–2840 px` PNG**.

## 2. Declarative Schema (`edit/poster-data.json`)

### Inline Rich-Text Syntax
Inside `requirements_card.items`, `fees_card.scholarship`, `fees_card.dorm.value`, `majors_card.groups[].majors`, and `majors_card.quota_box`:
- `**text**` → warm persimmon bold highlight (`<span class="hi">`)
- `==text==` → deep pine bold (`<span class="strong">`)
- `~~text~~` → subtle muted secondary note (`<span class="muted">`)
- `\n` → clean line break (`<br />`, useful to prevent 1-word orphans!)

### Full JSON Example (Verified STUST Hệ 1+4 2027)

```json
{
  "output_filename": "stust-he-1-4-2027-taiwan-chinese-lab.png",
  "announcement_badge": "THÔNG BÁO TUYỂN SINH",
  "brand": {
    "name": "TAIWAN CHINESE LAB",
    "zh_name": "台灣中文研究室",
    "tagline": "Tiếng Trung Phồn thể & Du học Đài Loan",
    "motto": "Learn Chinese. Live Taiwan.",
    "footer_cta": "@taiwanchineselab · Cập nhật du học & học bổng Đài Loan",
    "logo_path": "channel/taiwan-chinese-lab/Taiwan Chinese Lab Logo.png"
  },
  "university": {
    "acronym": "STUST",
    "vi_name": "Đại học Khoa học Kỹ thuật Nam Đài",
    "vi_prefix": "ĐẠI HỌC KHOA HỌC KỸ THUẬT",
    "vi_highlight": "NAM ĐÀI",
    "zh_name": "南臺科技大學",
    "address": "Đường Nam Đài, quận Vĩnh Khang, TP. Đài Nam, Đài Loan"
  },
  "summary_pills": [
    {
      "style": "pine",
      "icon": "cap",
      "title": "Hệ 1+4",
      "subtitle": "1 năm tiếng Trung + 4 năm cử nhân"
    },
    {
      "style": "sage",
      "icon": "calendar",
      "title": "Kỳ thu – Kỳ xuân",
      "subtitle": "Nhập học 09/2027 hoặc 02/2028"
    },
    {
      "style": "gold",
      "icon": "none",
      "title": "2027",
      "subtitle": "Năm tuyển sinh"
    }
  ],
  "majors_card": {
    "title": "NGÀNH & CHỈ TIÊU TUYỂN SINH",
    "quota_box": {
      "number": "300",
      "title": "chỉ tiêu sinh viên quốc tế · 10 ngành",
      "subtitle": "Chương trình giảng dạy bằng tiếng Trung"
    },
    "groups": [
      {
        "name": "Khối Kỹ thuật",
        "count": "6 ngành",
        "majors": "Cơ khí (Sản xuất thông minh) · Điện (Điều khiển & vi mạch) · Bán dẫn & Quang điện · Điện tử · Kỹ thuật máy tính · Kỹ thuật Hóa học & Vật liệu"
      },
      {
        "name": "Sức khỏe thông minh",
        "count": "1 ngành",
        "majors": "Công nghệ Sinh học & Thực phẩm"
      },
      {
        "name": "Thương mại – Quản lý",
        "count": "3 ngành",
        "majors": "Quản trị Nhà hàng – Khách sạn · Marketing & Logistics ·\nQuản trị Thông tin"
      }
    ]
  },
  "requirements_card": {
    "title": "ĐIỀU KIỆN GHI DANH",
    "items": [
      "Tốt nghiệp **THPT**, điểm trung bình mỗi năm **≥ 6.0**",
      "**Không cần** chứng chỉ tiếng Trung khi nộp hồ sơ",
      "Chứng minh tài chính **≥ 4.000 USD** ~~(≈ 120.000 Đài tệ)~~",
      "Xét hồ sơ **50% + phỏng vấn 50%**, phí báo danh ==500 Đài tệ==",
      "Hết năm tiếng (720 giờ) phải đạt **TOCFL A2**, không đạt bị thôi học · Đạt ==B1== trước khi hết năm nhất",
      "Nghỉ không phép ==45 giờ/kỳ== có thể bị thôi học"
    ]
  },
  "fees_card": {
    "title": "HỌC PHÍ · KTX · TẠP PHÍ",
    "highlight_box": {
      "label": "NĂM HỌC TIẾNG – MỖI HỌC KỲ",
      "value": "25.000 Đài tệ",
      "note": "(gồm giáo trình + 1 lần thi TOCFL)"
    },
    "tuition_section_title": "4 NĂM CỬ NHÂN – HỌC PHÍ + TẠP PHÍ / HỌC KỲ",
    "tuition_rows": [
      { "label": "Khối Kỹ thuật (6 ngành)", "amount": "55.270" },
      { "label": "Công nghệ Sinh học & Thực phẩm", "amount": "55.270" },
      { "label": "Quản trị Thông tin", "amount": "55.270" },
      { "label": "Nhà hàng – Khách sạn · Marketing & Logistics", "amount": "48.135" }
    ],
    "scholarship": [
      "Đạt A2 vào ĐH: **10.000** · đạt B1 trước năm 2: **5.000**",
      "Top 20% lớp (HK2–HK8): **giảm 50% học phí**"
    ],
    "dorm": {
      "label": "Ký túc xá",
      "value": "Phòng 4 người: **12.500** / kỳ"
    },
    "misc_section_title": "TẠP PHÍ",
    "misc_fees": [
      { "label": "BH y tế (trước khi có NHI)", "value": "500 / tháng" },
      { "label": "BH y tế toàn dân (NHI)", "value": "826 / tháng" },
      { "label": "Bảo hiểm bình an", "value": "410 / kỳ" },
      { "label": "Lab ngôn ngữ (năm nhất)", "value": "500 / kỳ" },
      { "label": "Máy tính & mạng (năm 1–3)", "value": "900 / kỳ" },
      { "label": "Rời KTX trước 1 năm", "value": "Phạt 1/3 tiền phòng", "warn": true }
    ],
    "footnote": "* Đơn vị: Đài tệ (NTD) · Mức phí năm học 2027–2028, có thể điều chỉnh hằng năm"
  },
  "timeline_card": {
    "title": "TIMELINE TUYỂN SINH",
    "steps": [
      { "date": "15/01 – 15/05/2027", "term": "Kỳ thu", "action": "Nộp hồ sơ", "highlight": false },
      { "date": "Trước 16/07/2027", "term": "Kỳ thu", "action": "Kết quả", "highlight": false },
      { "date": "Giữa 09/2027", "term": "Kỳ thu", "action": "Nhập học", "highlight": true },
      { "date": "16/08 – 31/10/2027", "term": "Kỳ xuân", "action": "Nộp hồ sơ", "highlight": false },
      { "date": "Trước 30/12/2027", "term": "Kỳ xuân", "action": "Kết quả", "highlight": false },
      { "date": "Giữa 02/2028", "term": "Kỳ xuân", "action": "Nhập học", "highlight": true }
    ]
  },
  "layout": {
    "aspect": "auto"
  }
}
```

## 3. Adapting Cleanly by Program System (`Hệ học`)

| Hệ đào tạo | `summary_pills[0]` | `majors_card.quota_box` | `fees_card.highlight_box` | `timeline_card.steps` |
| :--- | :--- | :--- | :--- | :--- |
| **Hệ 1+4** (`國際專修部`) | `Hệ 1+4` / `1 năm tiếng Trung + 4 năm cử nhân` | Tổng chỉ tiêu + số ngành (nếu công bố) | `NĂM HỌC TIẾNG – MỖI HỌC KỲ` (NTD + giáo trình/TOCFL) | 3 mốc (1 kỳ) hoặc 6 mốc (Thu + Xuân) |
| **Hệ Cử nhân tự túc / Chính quy** | `Hệ Cử nhân` / `4 năm cử nhân · Hoa ngữ / EMI` | Số viện/ngành mở tuyển (VD: `42+` ngành hoặc bỏ nếu trường không ấn định tổng chỉ tiêu) | `null` (ẩn hộp năm tiếng để bảng học phí chính nổi bật ngay đầu thẻ 3) | 3–4 mốc (Nộp HS → Phỏng vấn/Bổ sung → Kết quả → Nhập học) |
| **Hệ Thạc sĩ / Tiến sĩ** | `Hệ Thạc sĩ` / `2 năm · Chương trình EMI & Hoa ngữ` | Số chương trình Thạc sĩ/Tiến sĩ mở cho SV quốc tế | Tùy chọn: `HỌC BỔNG TRƯỜNG / NSTC` nếu có gói nổi bật, hoặc `null` | 3–5 mốc (Đợt 1 / Đợt 2 / Kết quả / Nhập học) |
| **Hệ INTENSE / Chuyên ban Quốc tế** | `Hệ INTENSE` / `Học bổng Chính phủ + Doanh nghiệp` | Số chỉ tiêu liên kết doanh nghiệp + ngành mũi nhọn | `TRỢ CẤP DOANH NGHIỆP` (VD: `10.000 NTD/tháng`) | 3–4 mốc thực tế theo thông báo |
| **Hệ Ngôn ngữ** (`華語中心`) | `Hệ Ngôn ngữ` / `4 kỳ/năm · 15 giờ/tuần` | Số cấp độ & quy mô lớp (VD: `8–12` học viên/lớp) | `HỌC PHÍ / QUÝ (3 THÁNG)` | 4 mốc cho 4 kỳ Xuân / Hạ / Thu / Đông |

## 4. Honest Handling of Missing or Unreleased Official Data

- **Future intake not published yet**: If the user requests e.g. `Kỳ thu 2028` before the university publishes its 117學年度 brochure, research the latest official brochure (`116學年度 / 2027`), fill real verified dates/fees, explicitly annotate `timeline_card.title` or `fees_card.footnote` with `Tham khảo năm học ... — cập nhật khi trường công bố chính thức`, and tell the user transparently.
- **Variable fees / unlisted misc fees**: Never guess a specific NTD figure if the school publishes a range (write verified range e.g. `47.180 – 55.200` or `Theo tín chỉ: 1.560/TC`). Omit optional sub-blocks (`highlight_box`, `dorm`) rather than filling fake numbers.
- **Column balance**: Keep `majors_card` (3–4 groups) + `requirements_card` (5–6 concise bullets) roughly equal in vertical height to `fees_card` so neither column has awkward whitespace.
