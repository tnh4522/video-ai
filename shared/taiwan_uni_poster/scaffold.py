"""Zero-boilerplate project scaffolder for `/gen-image` university admission posters."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, Optional

from shared.taiwan_uni_poster.assets import (
    DEFAULT_CHANNEL_DIR,
    WORKSPACE_ROOT,
    find_university_preset,
    resolve_university_logo,
    slugify_ascii,
    split_vi_university_name,
)


def _infer_program_defaults(program: str) -> Dict[str, Any]:
    p = str(program or "Hệ 1+4").strip()
    low = slugify_ascii(p)
    if "1-4" in low or "1+4" in p.lower() or "du-bi" in low:
        return {
            "pill_title": "Hệ 1+4",
            "pill_sub": "1 năm tiếng Trung + 4 năm cử nhân",
            "has_lang_year": True,
            "tuition_title": "4 NĂM CỬ NHÂN – HỌC PHÍ + TẠP PHÍ / HỌC KỲ",
        }
    if "thac-si" in low or "master" in low:
        return {
            "pill_title": "Hệ Thạc sĩ",
            "pill_sub": "2 năm Thạc sĩ · Tiếng Trung / Tiếng Anh",
            "has_lang_year": False,
            "tuition_title": "BẬC THẠC SĨ – HỌC PHÍ + TẠP PHÍ / HỌC KỲ",
        }
    if "tien-si" in low or "phd" in low:
        return {
            "pill_title": "Hệ Tiến sĩ",
            "pill_sub": "3–5 năm nghiên cứu · Học bổng trường",
            "has_lang_year": False,
            "tuition_title": "BẬC TIẾN SĨ – HỌC PHÍ + TẠP PHÍ / HỌC KỲ",
        }
    if "intense" in low or "chuyen-ban" in low or "vua-hoc" in low:
        return {
            "pill_title": p,
            "pill_sub": "Chương trình liên kết doanh nghiệp Đài Loan",
            "has_lang_year": False,
            "tuition_title": "HỌC PHÍ & HỖ TRỢ DOANH NGHIỆP / HỌC KỲ",
        }
    if "ngon-ngu" in low or "tieng-trung" in low or "hoa-ngu" in low:
        return {
            "pill_title": "Hệ Ngôn ngữ",
            "pill_sub": "Khóa tiếng Trung Phồn thể tại trường",
            "has_lang_year": False,
            "tuition_title": "HỌC PHÍ KHÓA HOA NGỮ / QUÝ (3 THÁNG)",
        }
    return {
        "pill_title": p or "Hệ Cử nhân",
        "pill_sub": "4 năm Cử nhân chính quy",
        "has_lang_year": False,
        "tuition_title": "BẬC CỬ NHÂN – HỌC PHÍ + TẠP PHÍ / HỌC KỲ",
    }


def _infer_year_from_term(term: str) -> str:
    m = re.search(r"(20\d{2})", str(term or ""))
    return m.group(1) if m else "2027"


def scaffold_poster_project(
    university: str,
    program: str = "Hệ 1+4",
    term: str = "Kỳ thu 2027",
    project_slug: Optional[str] = None,
    channel: str = "taiwan-chinese-lab",
    contact: Optional[str] = None,
) -> Path:
    """Create `contents/posters/<project-slug>/` with `source-notes.md`, `edit/poster-data.json`, and scripts."""
    preset = find_university_preset(university)
    acr = (preset["acronym"] if preset else re.sub(r"[^A-Za-z0-9]", "", university).upper()[:8]) or "UNI"
    vi_name = preset["vi_name"] if preset else university
    zh_name = preset["zh_name"] if preset else "[điền tên Phồn thể 繁體中文]"
    address = (
        preset["district"]
        if preset and "Đài Loan" in str(preset.get("district", ""))
        else (
            f"{preset['district']}, {preset['city_vi']}, Đài Loan"
            if preset
            else "[điền địa chỉ chính xác tại Đài Loan]"
        )
    )
    vi_prefix, vi_highlight = split_vi_university_name(vi_name)

    prog_meta = _infer_program_defaults(program)
    year = _infer_year_from_term(term)

    slug = project_slug or slugify_ascii(f"{acr}-{program}-{term}")
    project_dir = WORKSPACE_ROOT / "contents" / "posters" / slug
    (project_dir / "edit").mkdir(parents=True, exist_ok=True)
    (project_dir / "assets").mkdir(parents=True, exist_ok=True)
    (project_dir / "exports").mkdir(parents=True, exist_ok=True)

    footer_cta = (
        contact.strip()
        if contact and contact.strip()
        else "@taiwanchineselab · Cập nhật du học & học bổng Đài Loan"
    )

    data: Dict[str, Any] = {
        "output_filename": f"{slug}-{slugify_ascii(channel)}.png",
        "announcement_badge": "THÔNG BÁO TUYỂN SINH",
        "brand": {
            "name": "TAIWAN CHINESE LAB",
            "zh_name": "台灣中文研究室",
            "tagline": "Tiếng Trung Phồn thể & Du học Đài Loan",
            "motto": "Learn Chinese. Live Taiwan.",
            "footer_cta": footer_cta,
            "logo_path": str((DEFAULT_CHANNEL_DIR / "Taiwan Chinese Lab Logo.png").relative_to(WORKSPACE_ROOT)).replace("\\", "/"),
        },
        "university": {
            "acronym": acr,
            "vi_name": vi_name,
            "vi_prefix": vi_prefix,
            "vi_highlight": vi_highlight,
            "zh_name": zh_name,
            "address": address,
        },
        "summary_pills": [
            {"style": "pine", "icon": "cap", "title": prog_meta["pill_title"], "subtitle": prog_meta["pill_sub"]},
            {"style": "sage", "icon": "calendar", "title": term, "subtitle": "[điền thời gian nhập học thực tế]"},
            {"style": "gold", "icon": "none", "title": year, "subtitle": "Năm tuyển sinh"},
        ],
        "majors_card": {
            "title": "NGÀNH & CHỈ TIÊU TUYỂN SINH",
            "quota_box": {
                "number": "[điền số chỉ tiêu hoặc số khoa/ngành]",
                "title": "[điền tóm tắt chỉ tiêu / số ngành thực tế]",
                "subtitle": "[điền ngôn ngữ giảng dạy: Tiếng Trung / EMI Tiếng Anh]",
            },
            "groups": [
                {
                    "name": "[điền khối ngành 1]",
                    "count": "[X ngành]",
                    "majors": "[điền danh sách ngành thực tế từ thông báo tuyển sinh]",
                }
            ],
        },
        "requirements_card": {
            "title": "ĐIỀU KIỆN GHI DANH",
            "items": [
                "Tốt nghiệp **[điền bằng cấp]**, điểm TB **[điền GPA thực tế]**",
                "Yêu cầu ngoại ngữ: **[điền TOCFL / IELTS thực tế]**",
                "Chứng minh tài chính **[điền số tiền thực tế]**",
                "Phí báo danh ==[điền phí thực tế]== · Hình thức xét tuyển: **[điền hồ sơ/phỏng vấn]**",
            ],
        },
        "fees_card": {
            "title": "HỌC PHÍ · KTX · TẠP PHÍ",
            "highlight_box": (
                {
                    "label": "NĂM HỌC TIẾNG – MỖI HỌC KỲ",
                    "value": "[điền mức học phí thực tế] Đài tệ",
                    "note": "([điền ghi chú giáo trình/TOCFL nếu có])",
                }
                if prog_meta["has_lang_year"]
                else None
            ),
            "tuition_section_title": prog_meta["tuition_title"],
            "tuition_rows": [
                {"label": "[điền khối ngành 1]", "amount": "[điền NTD]"},
                {"label": "[điền khối ngành 2]", "amount": "[điền NTD]"},
            ],
            "scholarship": [
                "Học bổng trường: **[điền điều kiện & mức miễn giảm thực tế]**",
            ],
            "dorm": {
                "label": "Ký túc xá",
                "value": "[điền loại phòng]: **[điền NTD]** / kỳ",
            },
            "misc_section_title": "TẠP PHÍ",
            "misc_fees": [
                {"label": "BH y tế (trước khi có NHI)", "value": "[điền NTD] / tháng"},
                {"label": "BH y tế toàn dân (NHI)", "value": "826 / tháng"},
                {"label": "Bảo hiểm bình an", "value": "[điền NTD] / kỳ"},
                {"label": "Phí máy tính & mạng", "value": "[điền NTD] / kỳ"},
            ],
            "footnote": f"* Đơn vị: Đài tệ (NTD) · Tham khảo theo công bố chính thức năm học {year}–{int(year) + 1}, có thể điều chỉnh hằng năm",
        },
        "timeline_card": {
            "title": "TIMELINE TUYỂN SINH",
            "steps": [
                {"date": "[điền ngày nộp HS]", "term": term, "action": "Nộp hồ sơ", "highlight": False},
                {"date": "[điền ngày kết quả]", "term": term, "action": "Kết quả", "highlight": False},
                {"date": "[điền ngày nhập học]", "term": term, "action": "Nhập học", "highlight": True},
            ],
        },
        "layout": {
            "aspect": "auto",
        },
    }

    (project_dir / "edit" / "poster-data.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    source_notes = f"""# Source Notes — {vi_name} ({acr}) | {program} | {term}

> **Quy tắc bắt buộc:** Mọi số liệu về chỉ tiêu, ngành học, điều kiện, học phí, học bổng, KTX, tạp phí và lịch tuyển sinh trên poster PHẢI được đối chiếu từ nguồn chính thức (`.edu.tw`, thông báo tuyển sinh / 招生簡章) và ghi URL bên dưới. Tuyệt đối không tự bịa số liệu.

## 1. Thông tin trường
- **Tên tiếng Việt:** {vi_name}
- **Tên Phồn thể (繁體中文):** {zh_name}
- **Viết tắt:** {acr}
- **Địa chỉ:** {address}
- **Hệ đào tạo:** {program}
- **Kỳ học / Năm tuyển sinh:** {term}

## 2. Nguồn chính thức đã xác minh (URLs)
- Thông báo tuyển sinh (`招生簡章` / OIA): `[điền URL chính thức .edu.tw]`
- Biểu phí học phí & tạp phí (`學雜費收費標準`): `[điền URL chính thức .edu.tw]`
- Học bổng & Ký túc xá (`獎學金 / 宿舍`): `[điền URL chính thức .edu.tw]`
- Logo chính thức của trường: `[điền URL Wikimedia hoặc .edu.tw]`

## 3. Ghi chú đối chiếu số liệu
- Ngành & chỉ tiêu:
- Điều kiện ghi danh:
- Học phí, học bổng, KTX, tạp phí:
- Mốc thời gian tuyển sinh (ghi rõ nếu dùng lịch năm học gần nhất làm tham khảo khi trường chưa công bố kỳ mới):
"""
    (project_dir / "source-notes.md").write_text(source_notes, encoding="utf-8")

    (project_dir / "edit" / "render.py").write_text(
        '"""Render poster PNG for this project using shared.taiwan_uni_poster."""\n'
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.taiwan_uni_poster.render import render_poster\n\n"
        "PROJECT_DIR = Path(__file__).resolve().parents[1]\n\n"
        'if __name__ == "__main__":\n'
        "    aspect = sys.argv[1] if len(sys.argv) > 1 else 'auto'\n"
        "    render_poster(PROJECT_DIR, aspect=aspect)\n",
        encoding="utf-8",
    )

    (project_dir / "edit" / "qualify.py").write_text(
        '"""Qualify rendered poster PNG for this project."""\n'
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.taiwan_uni_poster.qualify import qualify_poster\n\n"
        "PROJECT_DIR = Path(__file__).resolve().parents[1]\n\n"
        'if __name__ == "__main__":\n'
        "    res = qualify_poster(PROJECT_DIR)\n"
        '    if not res["auto_checks_passed"]:\n'
        "        raise SystemExit(1)\n",
        encoding="utf-8",
    )

    logo_found = resolve_university_logo(data, project_dir)
    print(f"Scaffolded poster project: {project_dir}")
    print(f"  Preset matched: {bool(preset)} ({acr} / {zh_name})")
    print(f"  Official logo : {logo_found if logo_found else f'MISSING -> save to sources/images/{acr}/logo.svg or logo.png'}")
    return project_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a Taiwan university admissions poster project.")
    parser.add_argument("--university", required=True, help="Acronym or name (e.g. STUST, NCKU, NTUST)")
    parser.add_argument("--program", default="Hệ 1+4", help="Program/system (e.g. 'Hệ 1+4', 'Hệ Cử nhân', 'Hệ Thạc sĩ')")
    parser.add_argument("--term", default="Kỳ thu 2027", help="Intake term (e.g. 'Kỳ thu - Kỳ xuân 2027', 'Kỳ thu 2027')")
    parser.add_argument("--project", default=None, help="Optional custom project slug")
    parser.add_argument("--channel", default="taiwan-chinese-lab", help="Brand channel slug")
    parser.add_argument("--contact", default=None, help="Optional custom footer CTA / hotline / Zalo")
    args = parser.parse_args()
    scaffold_poster_project(
        university=args.university,
        program=args.program,
        term=args.term,
        project_slug=args.project,
        channel=args.channel,
        contact=args.contact,
    )


if __name__ == "__main__":
    main()
