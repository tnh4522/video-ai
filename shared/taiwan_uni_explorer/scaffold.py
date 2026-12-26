"""Project scaffolder for `taiwan-uni-explorer` videos (eliminates per-project boilerplate)."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional

from .assets import PACKAGE_DIR, SOURCES_IMAGES_ROOT, audit_source_collection, resolve_university_preset
from .render import resolve_dimensions

TEMPLATE_HTML = PACKAGE_DIR / "timeline_template.html"
WORKSPACE_ROOT = PACKAGE_DIR.parents[1]
CONTENTS_ROOT = WORKSPACE_ROOT / "contents"


def slugify_vi(text: str) -> str:
    s = text.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s or "taiwan-uni-video"


def _build_source_notes_template(
    title: str,
    acronym: str,
    acronym2: str,
    intake_label: str,
) -> str:
    school_hdr = f"{acronym} vs {acronym2}" if acronym2 else (acronym or title)
    return f"""# Source Notes — {title}

> **Target University / Topic**: `{school_hdr}`
> **Target Admissions Cycle (Current / Upcoming)**: `{intake_label}`
> **Verification Date**: `YYYY-MM-DD` (cập nhật ngày kiểm tra thực tế từ cổng OIA/OGA chính thức `.edu.tw`)
> **Rule**: Ghi rõ URL nguồn chính thức cho mọi con số học phí, mức trợ cấp, hạn nộp hồ sơ. Nếu lịch kỳ tương lai chưa công bố, ghi rõ kỳ gần nhất làm tham khảo (`Tham khảo kỳ gần nhất — đối chiếu OIA`).

---

## 1. Chi tiết chương trình học bổng theo từng hệ (Scholarships by Degree & Track)

| Hệ / Bậc học | Học bổng Trường (Loại/Hạng, miễn học phí, trợ cấp TWD/tháng, thời hạn, gia hạn GPA) | Học bổng Chính phủ / Ngoài trường (MOE, TaiwanICDF, INTENSE, NSTC/TIGP, HES) | Nguồn chính thức |
| :--- | :--- | :--- | :--- |
| **Cử nhân (`學士 / UG`)** | TBD | TBD (MOE `40k TWD/kỳ` + `15k TWD/th`, tối đa 4 năm; kiểm tra MOFA) | URL |
| **Thạc sĩ (`碩士 / Master`)** | TBD | TBD (MOE `40k TWD/kỳ` + `20k TWD/th`, 2 năm; kiểm tra danh sách ngành liên kết TaiwanICDF / TA-RA) | URL |
| **Tiến sĩ (`博士 / PhD`)** | TBD | TBD (MOE / NSTC / RA Lab / TIGP / TaiwanICDF nếu có) | URL |
| **Hệ đặc biệt (1+4 / INTENSE / Hoa ngữ)** | TBD (ghi rõ có mở hay không; không tự suy đoán) | TBD (INTENSE `新型專班` / HES Hoa ngữ nếu có) | URL |

---

## 2. Ngành học & Các Viện/Khoa tiêu biểu (Colleges, Flagship Majors & Language Matrix)

| Viện / Khoa (`學院 / 系所`) | Ngành mũi nhọn | Bậc đào tạo (`UG / MS / PhD`) | Ngôn ngữ giảng (`全中文 / EMI / Song ngữ`) | Điểm mạnh & Xếp hạng ngành |
| :--- | :--- | :--- | :--- | :--- |
| TBD | TBD | TBD | TBD | TBD |

---

## 3. Kỳ nhập học (Intakes: Fall vs Spring by Degree Level)

| Kỳ nhập học | Bậc mở tuyển | Mốc nộp hồ sơ hiện tại / sắp tới (`{intake_label}`) | Trạng thái | Ghi chú vòng xét (`Đợt 1 / Đợt 2`) |
| :--- | :--- | :--- | :--- | :--- |
| **Kỳ Thu (`秋季班`, tháng 9)** | TBD (Cử nhân / Thạc sĩ / Tiến sĩ) | TBD | Kỳ chính | TBD |
| **Kỳ Xuân (`春季班`, tháng 2)** | TBD (lưu ý nhiều trường chỉ mở Sau ĐH hoặc một số khoa) | TBD | Tùy ngành | TBD |

---

## 4. Ngôn ngữ giảng dạy & Chuẩn đầu vào (Instruction Languages & Requirements)

- **Hệ tiếng Trung (`全中文`)**: Chuẩn `TOCFL` tối thiểu (Band A/B/C: A2 / B1 / B2 / C1), lưu ý ngành đặc thù (Y, Luật, Truyền thông).
- **Hệ tiếng Anh (`EMI / 全英語`)**: Phạm vi ngành mở EMI theo từng bậc + chuẩn `IELTS` / `TOEFL iBT` / `TOEIC` / `CEFR`.
- **Học phí tham khảo (`TWD/kỳ` + quy đổi `~VND`)** & chi phí KTX / sinh hoạt.

---

## 5. Thông tin tuyển sinh hiện tại / tương lai & Hồ sơ ứng tuyển

- **Năm học áp dụng (`ROC AY`)**: `{intake_label}` (công thức: `ROC_AY = năm bắt đầu - 1911`, ví dụ `2026–2027 = 115 AY`, `2027–2028 = 116 AY`).
- **Lệ phí nộp hồ sơ (`Application Fee`)**: TBD (`TWD` / miễn phí nếu có).
- **Hồ sơ cốt lõi**: Học bạ/Bảng điểm GPA, Bằng tốt nghiệp, Kế hoạch học tập (`Study Plan` / đề cương nghiên cứu), Thư giới thiệu, Chứng chỉ ngoại ngữ (`TOCFL`/`IELTS`), Chứng minh tài chính, Phỏng vấn/Portfolio (nếu có).
- **Cổng OIA / Tuyển sinh chính thức**: `https://...edu.tw`

---

## 6. Danh sách URL nguồn đã kiểm chứng

1. ...
"""


def scaffold_project(
    project_slug: str,
    series_name: Optional[str] = "Đại học Đài Loan",
    university: Optional[str] = None,
    university2: Optional[str] = None,
    aspect: str = "9:16",
    duration: float = 75.0,
    base_dir: Optional[Path] = None,
    majors: Optional[List[str]] = None,
    resolution: str = "1080p",
    intake: Optional[str] = None,
) -> Path:
    """Create a clean project workspace with thin wrappers delegating to `shared.taiwan_uni_explorer`."""
    slug = slugify_vi(project_slug)
    root = Path(base_dir) if base_dir is not None else CONTENTS_ROOT
    if series_name:
        project_dir = root / slugify_vi(series_name) / slug
    else:
        project_dir = root / slug

    edit_dir = project_dir / "edit"
    for d in (
        project_dir / "assets" / "images",
        project_dir / "assets" / "voice",
        edit_dir,
        project_dir / "exports",
    ):
        d.mkdir(parents=True, exist_ok=True)

    preset = resolve_university_preset(university) if university else None
    preset2 = resolve_university_preset(university2) if university2 else None
    acronym = preset["acronym"] if preset else (university.upper() if university else "")
    acronym2 = preset2["acronym"] if preset2 else (university2.upper() if university2 else "")
    is_compare = bool(acronym and acronym2)
    cfg_aspect = "9:16" if aspect == "all" else aspect
    resolve_dimensions(cfg_aspect, resolution)

    if is_compare:
        u1_name = preset["vi_name"] if preset else acronym
        u2_name = preset2["vi_name"] if preset2 else acronym2
        same_city = preset and preset2 and preset["city_vi"] == preset2["city_vi"]
        c1_pin = {
            "label": f"{acronym} · {preset['city_vi']}" if preset else acronym,
            "short": acronym if same_city else (preset["city_vi"] if preset else acronym),
            "lon": preset["lon"] if preset else 121.535,
            "lat": preset["lat"] if preset else 25.015,
        }
        c2_pin = {
            "label": f"{acronym2} · {preset2['city_vi']}" if preset2 else acronym2,
            "short": acronym2 if same_city else (preset2["city_vi"] if preset2 else acronym2),
            "lon": preset2["lon"] if preset2 else 120.663,
            "lat": preset2["lat"] if preset2 else 24.185,
        }
        cfg_title = f"Khám phá & So sánh {u1_name} ({acronym}) và {u2_name} ({acronym2})"
        cfg_vi_name = f"{acronym} vs {acronym2}"
        cfg_zh_name = f"{preset['zh_name'] if preset else acronym} · {preset2['zh_name'] if preset2 else acronym2}"
        cfg_en_name = f"{preset['en_name'] if preset else acronym} vs {preset2['en_name'] if preset2 else acronym2}"
        map_cfg: Dict[str, Any] = {
            "kicker": "ĐỐI SÁNH HAI CƠ SỞ",
            "city_vi": preset["city_vi"] if same_city else f"{preset['city_vi'] if preset else ''} & {preset2['city_vi'] if preset2 else ''}".strip(" &"),
            "city_sub": f"{preset['city_zh'] if preset else ''} · {preset2['city_zh'] if preset2 else ''}".strip(" ·"),
            "district": f"{acronym} ({preset['city_vi'] if preset else ''}) vs {acronym2} ({preset2['city_vi'] if preset2 else ''})",
            "lon": c1_pin["lon"],
            "lat": c1_pin["lat"],
            "pins": [c1_pin, c2_pin],
        }
        cover_cfg: Dict[str, Any] = {
            "shot": "cover",
            "kicker": f"{acronym} vs {acronym2}  /  ĐÀI LOAN",
            "big_title": f"{acronym} vs {acronym2}",
            "sub1": u1_name,
            "sub2": u2_name,
            "tagline": "So sánh xếp hạng, học phí & cơ hội học bổng",
            "pills": [],
        }
    else:
        cfg_title = f"Khám phá {preset['vi_name']} ({acronym})" if preset else project_slug
        cfg_vi_name = preset["vi_name"] if preset else ""
        cfg_zh_name = preset["zh_name"] if preset else ""
        cfg_en_name = preset["en_name"] if preset else ""
        map_cfg = {
            "kicker": "CƠ SỞ CHÍNH",
            "city_vi": preset["city_vi"] if preset else "Đài Bắc",
            "city_sub": f"{preset['city_zh']}  /  {preset['city_en']}" if preset else "臺北市  /  Taipei",
            "district": preset["district"] if preset else "",
            "lon": preset["lon"] if preset else 121.535,
            "lat": preset["lat"] if preset else 25.015,
            "pins": preset.get("pins") if preset else None,
        }
        cover_cfg = {
            "shot": "cover",
            "kicker": f"{(preset['city_vi'] if preset else 'ĐÀI LOAN').upper()}  /  {preset.get('founded', '') if preset else ''}".strip(" /"),
            "big_title": acronym or "ĐÀI LOAN",
            "sub1": cfg_vi_name,
            "sub2": "",
            "tagline": "",
            "pills": [],
        }

    intake_label = (intake or "").strip() or "TBD (cập nhật kỳ hiện tại / sắp tới theo OIA)"
    cfg: Dict[str, Any] = {
        "title": cfg_title,
        "series_name": series_name or "",
        "aspect": cfg_aspect,
        "resolution": resolution,
        "duration": duration,
        "voice": "Hải Đăng",
        "speed": 1.10,
        "university": acronym,
        "vi_name": cfg_vi_name,
        "zh_name": cfg_zh_name,
        "en_name": cfg_en_name,
        "acronym": f"{acronym} & {acronym2}" if is_compare else acronym,
        "founded": preset.get("founded", 2026) if preset else 2026,
        "header_sub": f"So sánh Đại học Đài Loan · {acronym} vs {acronym2}" if is_compare else "Khám phá Đại học Đài Loan",
        "map": map_cfg,
        "facts": [
            ["XẾP HẠNG", "TBD", "QS / THE", ""],
            ["HỌC PHÍ THAM KHẢO", "TBD", "TWD/kỳ", "≈ VND"],
            ["HỌC BỔNG", "MOE / Trường", "Miễn học phí", "Trợ cấp sinh hoạt"],
            ["NGÀNH MŨI NHỌN", "Ngành 1 · Ngành 2", "Ngành 3", "Hệ Anh / Hoa ngữ"],
        ],
        "spec_note": "Thông tin bậc học, học phí & tuyển sinh tham khảo theo công bố OIA chính thức.",
        "admissions": {
            "academic_year": intake_label,
            "checked_date": "YYYY-MM-DD",
            "intakes": [
                {
                    "term": "Kỳ Thu (Tháng 9)",
                    "levels": "Cử nhân · Thạc sĩ · Tiến sĩ",
                    "window": "TBD theo OIA",
                    "status": "Kỳ chính",
                },
                {
                    "term": "Kỳ Xuân (Tháng 2)",
                    "levels": "TBD (kiểm tra từng bậc)",
                    "window": "TBD theo OIA",
                    "status": "Tùy ngành",
                },
            ],
            "languages": [
                {
                    "track": "Hệ tiếng Trung",
                    "detail": "Đa số ngành Cử nhân & Sau ĐH",
                    "req": "TOCFL TBD",
                },
                {
                    "track": "Hệ tiếng Anh (EMI)",
                    "detail": "TBD theo ngành mở tuyển",
                    "req": "IELTS / TOEFL TBD",
                },
            ],
            "application_docs": [
                "Học bạ / Bảng điểm",
                "Study Plan",
                "Thư giới thiệu",
                "Chứng chỉ ngoại ngữ",
                "Chứng minh tài chính",
            ],
            "portal": "TBD (cổng OIA chính thức .edu.tw)",
        },
        "scholarships": [
            {
                "level": "CỬ NHÂN",
                "name": "Học bổng Trường & MOE",
                "benefit": "TBD (mức miễn học phí)",
                "stipend": "TBD",
                "note": "TBD (gia hạn GPA / tín chỉ)",
            },
            {
                "level": "THẠC SĨ",
                "name": "Học bổng Trường / MOE / ICDF",
                "benefit": "TBD",
                "stipend": "TBD",
                "note": "TBD",
            },
            {
                "level": "TIẾN SĨ",
                "name": "Học bổng Tiến sĩ / RA / NSTC",
                "benefit": "TBD",
                "stipend": "TBD",
                "note": "TBD",
            },
        ],
        "cover": cover_cfg,
        "closing": {
            "line1": "Ngôi trường phù hợp",
            "line2": "cho hành trình Đài Loan",
            "cta": f"Bạn chọn {acronym} hay {acronym2}? Bình luận bên dưới!" if is_compare else "Bình luận tên trường bạn muốn khám phá!",
        },
    }
    if acronym2:
        cfg["university2"] = acronym2
    if not cfg["map"].get("pins"):
        cfg["map"].pop("pins", None)

    cfg_path = edit_dir / "config.json"
    if not cfg_path.exists():
        cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    shutil.copy2(TEMPLATE_HTML, edit_dir / "timeline.html")

    (edit_dir / "prepare_assets.py").write_text(
        '"""Prepare campus photos, university crest, circular brand logo & geo data."""\n'
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.taiwan_uni_explorer import prepare_project_assets\n\n"
        "PROJECT_DIR = Path(__file__).resolve().parents[1]\n"
        "if __name__ == '__main__':\n"
        "    print(prepare_project_assets(PROJECT_DIR))\n",
        encoding="utf-8",
    )

    (edit_dir / "build_audio.py").write_text(
        '"""Build 48 kHz VieNeu-TTS narration, acoustic underscore, SRT & timing JSON."""\n'
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.taiwan_uni_explorer import build_project_audio\n\n"
        "PROJECT_DIR = Path(__file__).resolve().parents[1]\n"
        "if __name__ == '__main__':\n"
        "    print(build_project_audio(PROJECT_DIR))\n",
        encoding="utf-8",
    )

    (edit_dir / "render.py").write_text(
        '"""Render preview sheets or full MP4 + cover + series catalog sync."""\n'
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.taiwan_uni_explorer.render import main\n\n"
        "if __name__ == '__main__':\n"
        "    main()\n",
        encoding="utf-8",
    )

    (edit_dir / "qualify.py").write_text(
        '"""Run automated FFmpeg decode, contact-sheet, cover & audio QA checks."""\n'
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.taiwan_uni_explorer.qualify import main\n\n"
        "if __name__ == '__main__':\n"
        "    main()\n",
        encoding="utf-8",
    )

    shots_path = edit_dir / "shot-list.json"
    if not shots_path.exists():
        shots_path.write_text("{\n}\n", encoding="utf-8")

    scenes_path = edit_dir / "scenes.json"
    if not scenes_path.exists():
        scenes_path.write_text("[\n]\n", encoding="utf-8")

    notes_path = project_dir / "source-notes.md"
    if not notes_path.exists():
        notes_path.write_text(
            _build_source_notes_template(cfg_title, acronym, acronym2, intake_label),
            encoding="utf-8",
        )

    if acronym:
        audit = audit_source_collection(SOURCES_IMAGES_ROOT / acronym, required_majors=majors)
        print(f"[scaffold] Project: {project_dir}")
        print(f"[scaffold] Source audit ({acronym}): {json.dumps({k: v for k, v in audit.items() if k != 'suitable_photos'}, ensure_ascii=False)}")
        if acronym2:
            audit2 = audit_source_collection(SOURCES_IMAGES_ROOT / acronym2, required_majors=majors)
            print(f"[scaffold] Source audit ({acronym2}): {json.dumps({k: v for k, v in audit2.items() if k != 'suitable_photos'}, ensure_ascii=False)}")
    else:
        print(f"[scaffold] Project: {project_dir} (custom/thematic topic)")

    return project_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a taiwan-uni-explorer project")
    parser.add_argument("--project", required=True, help="Project slug or Vietnamese title")
    parser.add_argument("--series", default="Đại học Đài Loan", help="Series display name (empty string for ungrouped)")
    parser.add_argument("--university", default=None, help="University acronym or name (e.g., NTU, NCKU, NTNU)")
    parser.add_argument("--university2", default=None, help="Optional second university for comparison videos")
    parser.add_argument("--aspect", choices=["9:16", "16:9", "all"], default="9:16")
    parser.add_argument("--resolution", default="1080p", help="FullHD+ output tier: 1080p/fullhd (default), 1440p/2k, 2160p/4k")
    parser.add_argument("--duration", type=float, default=None, help="Target seconds (default: 75 for 9:16, 150 for 16:9)")
    parser.add_argument("--majors", default=None, help="Comma-separated flagship majors to verify in source audit")
    parser.add_argument("--intake", default=None, help="Target current/upcoming intake cycle (e.g., '2026–2027 · 115 AY')")
    args = parser.parse_args()

    dur = args.duration if args.duration is not None else (150.0 if args.aspect == "16:9" else 75.0)
    majors_list = [m.strip() for m in args.majors.split(",") if m.strip()] if args.majors else None
    scaffold_project(
        project_slug=args.project,
        series_name=args.series or None,
        university=args.university,
        university2=args.university2,
        aspect=args.aspect,
        duration=dur,
        majors=majors_list,
        resolution=args.resolution,
        intake=args.intake,
    )


if __name__ == "__main__":
    main()
