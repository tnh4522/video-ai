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


def scaffold_project(
    project_slug: str,
    series_name: Optional[str] = "Đại học Đài Loan",
    university: Optional[str] = None,
    aspect: str = "9:16",
    duration: float = 75.0,
    base_dir: Optional[Path] = None,
    majors: Optional[List[str]] = None,
    resolution: str = "1080p",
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
    acronym = preset["acronym"] if preset else (university.upper() if university else "")
    cfg_aspect = "9:16" if aspect == "all" else aspect
    resolve_dimensions(cfg_aspect, resolution)
    cfg: Dict[str, Any] = {
        "title": f"Khám phá {preset['vi_name']} ({acronym})" if preset else project_slug,
        "series_name": series_name or "",
        "aspect": cfg_aspect,
        "resolution": resolution,
        "duration": duration,
        "voice": "Hải Đăng",
        "speed": 1.10,
        "university": acronym,
        "vi_name": preset["vi_name"] if preset else "",
        "zh_name": preset["zh_name"] if preset else "",
        "en_name": preset["en_name"] if preset else "",
        "acronym": acronym,
        "founded": preset.get("founded", 2026) if preset else 2026,
        "header_sub": "Khám phá Đại học Đài Loan",
        "map": {
            "kicker": "CƠ SỞ CHÍNH",
            "city_vi": preset["city_vi"] if preset else "Đài Bắc",
            "city_sub": f"{preset['city_zh']}  /  {preset['city_en']}" if preset else "臺北市  /  Taipei",
            "district": preset["district"] if preset else "",
            "lon": preset["lon"] if preset else 121.535,
            "lat": preset["lat"] if preset else 25.015,
            "pins": preset.get("pins") if preset else None,
        },
        "facts": [
            ["XẾP HẠNG", "TBD", "QS / THE", ""],
            ["HỌC PHÍ THAM KHẢO", "TBD", "TWD/kỳ", "≈ VND"],
            ["HỌC BỔNG", "MOE / Trường", "Miễn học phí", "Trợ cấp sinh hoạt"],
            ["NGÀNH MŨI NHỌN", "Ngành 1 · Ngành 2", "Ngành 3", ""],
        ],
        "spec_note": "Thông tin bậc học & học phí tham khảo theo công bố chính thức.",
        "cover": {
            "shot": "cover",
            "kicker": f"{(preset['city_vi'] if preset else 'ĐÀI LOAN').upper()}  /  {preset.get('founded', '') if preset else ''}".strip(" /"),
            "big_title": acronym or "ĐÀI LOAN",
            "sub1": preset["vi_name"] if preset else "",
            "sub2": "",
            "tagline": "",
            "pills": [],
        },
        "closing": {
            "line1": "Ngôi trường phù hợp",
            "line2": "cho hành trình Đài Loan",
            "cta": "Bình luận tên trường bạn muốn khám phá!",
        },
    }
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

    if acronym:
        audit = audit_source_collection(SOURCES_IMAGES_ROOT / acronym, required_majors=majors)
        print(f"[scaffold] Project: {project_dir}")
        print(f"[scaffold] Source audit ({acronym}): {json.dumps({k: v for k, v in audit.items() if k != 'suitable_photos'}, ensure_ascii=False)}")
    else:
        print(f"[scaffold] Project: {project_dir} (custom/thematic topic)")

    return project_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a taiwan-uni-explorer project")
    parser.add_argument("--project", required=True, help="Project slug or Vietnamese title")
    parser.add_argument("--series", default="Đại học Đài Loan", help="Series display name (empty string for ungrouped)")
    parser.add_argument("--university", default=None, help="University acronym or name (e.g., NTU, NCKU, NTNU)")
    parser.add_argument("--aspect", choices=["9:16", "16:9", "all"], default="9:16")
    parser.add_argument("--resolution", default="1080p", help="FullHD+ output tier: 1080p/fullhd (default), 1440p/2k, 2160p/4k")
    parser.add_argument("--duration", type=float, default=None, help="Target seconds (default: 75 for 9:16, 150 for 16:9)")
    parser.add_argument("--majors", default=None, help="Comma-separated flagship majors to verify in source audit")
    args = parser.parse_args()

    dur = args.duration if args.duration is not None else (150.0 if args.aspect == "16:9" else 75.0)
    majors_list = [m.strip() for m in args.majors.split(",") if m.strip()] if args.majors else None
    scaffold_project(
        project_slug=args.project,
        series_name=args.series or None,
        university=args.university,
        aspect=args.aspect,
        duration=dur,
        majors=majors_list,
        resolution=args.resolution,
    )


if __name__ == "__main__":
    main()
