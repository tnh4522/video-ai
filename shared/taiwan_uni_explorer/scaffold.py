"""Project scaffolder for `taiwan-uni-explorer` videos (eliminates per-project boilerplate)."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import unicodedata
from pathlib import Path
from typing import Any, Dict, Optional

from .assets import PACKAGE_DIR, SOURCES_IMAGES_ROOT, audit_source_collection, resolve_university_preset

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
    cfg: Dict[str, Any] = {
        "title": f"Khám phá {preset['vi_name']} ({acronym})" if preset else project_slug,
        "series_name": series_name or "",
        "aspect": aspect,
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

    # Copy shared timeline_template.html as edit/timeline.html
    shutil.copy2(TEMPLATE_HTML, edit_dir / "timeline.html")

    # Write thin, clean project launcher scripts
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
        '"""Synthesize 48 kHz VieNeu-TTS narration, IPA audit & 104 BPM editorial underscore."""\n'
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
        '"""Two-pass Playwright + FFmpeg renderer (preview / full; 9:16 & 16:9)."""\n'
        "import argparse\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.taiwan_uni_explorer import render_full, render_preview\n\n"
        "PROJECT_DIR = Path(__file__).resolve().parents[1]\n\n"
        "if __name__ == '__main__':\n"
        "    parser = argparse.ArgumentParser()\n"
        '    parser.add_argument("mode", choices=["preview", "full"])\n'
        '    parser.add_argument("--aspect", choices=["9:16", "16:9", "all"], default=None)\n'
        "    args = parser.parse_args()\n"
        '    aspects = ["9:16", "16:9"] if args.aspect == "all" else [args.aspect]\n'
        "    for asp in aspects:\n"
        '        if args.mode == "preview":\n'
        "            render_preview(PROJECT_DIR, aspect=asp)\n"
        "        else:\n"
        "            render_full(PROJECT_DIR, aspect=asp)\n",
        encoding="utf-8",
    )

    (edit_dir / "qualify.py").write_text(
        '"""Decode final MP4 + cover and collect export qualification metrics."""\n'
        "import argparse\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.taiwan_uni_explorer import qualify_export\n\n"
        "PROJECT_DIR = Path(__file__).resolve().parents[1]\n\n"
        "if __name__ == '__main__':\n"
        "    parser = argparse.ArgumentParser()\n"
        '    parser.add_argument("--aspect", choices=["9:16", "16:9"], default=None)\n'
        "    args = parser.parse_args()\n"
        "    qualify_export(PROJECT_DIR, aspect=args.aspect)\n",
        encoding="utf-8",
    )

    if acronym:
        audit = audit_source_collection(SOURCES_IMAGES_ROOT / acronym)
        print(f"Source audit ({acronym}): suitable={audit['suitable_count']}, has_logo={audit['has_logo']}, needs_browser={audit['needs_browser_collection']}")
        if audit["reasons"]:
            print("Audit reasons:", audit["reasons"])

    return project_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a taiwan-uni-explorer project")
    parser.add_argument("--project", required=True, help="Project name or slug")
    parser.add_argument("--series", default="Đại học Đài Loan", help="Series display name (empty for ungrouped)")
    parser.add_argument("--university", default=None, help="University acronym (e.g. NTU, NCKU, NTNU)")
    parser.add_argument("--aspect", choices=["9:16", "16:9"], default="9:16")
    parser.add_argument("--duration", type=float, default=75.0)
    args = parser.parse_args()

    out = scaffold_project(
        project_slug=args.project,
        series_name=args.series or None,
        university=args.university,
        aspect=args.aspect,
        duration=args.duration,
    )
    print("Scaffolded:", out)


if __name__ == "__main__":
    main()
