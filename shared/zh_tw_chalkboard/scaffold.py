"""Project scaffolder for `learning/zh-tw-chalkboard-lesson` (zero per-project boilerplate)."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any, Dict, Optional

from shared.taiwan_uni_explorer.render import resolve_dimensions
from shared.taiwan_uni_explorer.scaffold import slugify_vi

PACKAGE_DIR = Path(__file__).resolve().parent
TEMPLATE_HTML = PACKAGE_DIR / "timeline_template.html"
WORKSPACE_ROOT = PACKAGE_DIR.parents[1]
CONTENTS_ROOT = WORKSPACE_ROOT / "contents"


def scaffold_project(
    project_slug: str,
    series_name: Optional[str] = "Tiếng Trung giao tiếp mỗi ngày",
    aspect: str = "9:16",
    resolution: str = "1080p",
    duration: float = 120.0,
    voice: str = "Hải Đăng",
    zh_voice: str = "zh-TW-HsiaoChenNeural",
    base_dir: Optional[Path] = None,
) -> Path:
    """Create a declarative `zh-tw-chalkboard-lesson` project with thin wrappers."""
    slug = slugify_vi(project_slug)
    root = Path(base_dir) if base_dir is not None else CONTENTS_ROOT
    project_dir = (root / slugify_vi(series_name) / slug) if series_name else (root / slug)

    edit_dir = project_dir / "edit"
    for d in (
        project_dir / "assets" / "strokes",
        project_dir / "assets" / "voice",
        project_dir / "assets" / "sfx",
        edit_dir,
        project_dir / "exports",
    ):
        d.mkdir(parents=True, exist_ok=True)

    cfg_aspect = "9:16" if aspect == "all" else aspect
    resolve_dimensions(cfg_aspect, resolution)

    starter: Dict[str, Any] = {
        "title": f"{project_slug} — Taiwan Chinese Lab",
        "series_name": series_name or "",
        "aspect": cfg_aspect,
        "resolution": resolution,
        "duration": duration,
        "voice": voice,
        "zh_voice": zh_voice,
        "cover": {
            "badge": "台灣華語 · Giao tiếp chuẩn Đài",
            "top_pill": "ĐỪNG CHỈ NÓI SÁCH VỞ!",
            "title_gold": project_slug.upper(),
            "title_white": "CHUẨN NGƯỜI ĐÀI",
            "hero_hanzi": "你好！",
            "hero_sub": "ní hǎo! · Taiwan Chinese Lab",
            "pills": [],
            "footer_tag": "Learn Chinese. Live Taiwan.",
        },
        "scenes": {},
        "sequence": [],
    }
    lesson_path = edit_dir / "lesson.json"
    if not lesson_path.exists():
        lesson_path.write_text(json.dumps(starter, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    shutil.copy2(TEMPLATE_HTML, edit_dir / "timeline.html")

    (edit_dir / "prepare_assets.py").write_text(
        '"""Build circular brand logo, fetch Traditional Chinese stroke JSONs & run lesson preflight."""\n'
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.zh_tw_chalkboard import prepare_project_assets\n\n"
        "PROJECT_DIR = Path(__file__).resolve().parents[1]\n"
        "if __name__ == '__main__':\n"
        "    print(prepare_project_assets(PROJECT_DIR))\n",
        encoding="utf-8",
    )

    (edit_dir / "build_audio.py").write_text(
        '"""Build 48 kHz dual-TTS mix (VieNeu + zh-TW), 108 BPM classroom groove, SFX & SRT."""\n'
        "import sys\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.zh_tw_chalkboard import build_project_audio\n\n"
        "PROJECT_DIR = Path(__file__).resolve().parents[1]\n"
        "if __name__ == '__main__':\n"
        "    print(build_project_audio(PROJECT_DIR))\n",
        encoding="utf-8",
    )

    (edit_dir / "render.py").write_text(
        '"""Render preview sheets or FullHD+ MP4 + cover + series catalog sync."""\n'
        "import sys\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.zh_tw_chalkboard.render import main\n\n"
        "if __name__ == '__main__':\n"
        "    main()\n",
        encoding="utf-8",
    )

    (edit_dir / "qualify.py").write_text(
        '"""Run FullHD+ FFmpeg decode, Traditional check, contact-sheet, cover & audio QA."""\n'
        "import sys\n"
        'sys.path.insert(0, r"d:\\video-ai")\n'
        "from shared.zh_tw_chalkboard.qualify import main\n\n"
        "if __name__ == '__main__':\n"
        "    main()\n",
        encoding="utf-8",
    )

    print(f"[scaffold] Chalkboard lesson workspace: {project_dir}")
    return project_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a learning/zh-tw-chalkboard-lesson project")
    parser.add_argument("--project", required=True, help="Project slug or Vietnamese title")
    parser.add_argument("--series", default="Tiếng Trung giao tiếp mỗi ngày", help="Series display name")
    parser.add_argument("--aspect", choices=["9:16", "16:9", "all"], default="9:16")
    parser.add_argument("--resolution", default="1080p", help="FullHD+ tier: 1080p/fullhd (default), 2k/1440p, 4k/2160p")
    parser.add_argument("--duration", type=float, default=120.0)
    parser.add_argument("--voice", default="Hải Đăng")
    parser.add_argument("--zh-voice", default="zh-TW-HsiaoChenNeural")
    args = parser.parse_args()

    scaffold_project(
        project_slug=args.project,
        series_name=args.series or None,
        aspect=args.aspect,
        resolution=args.resolution,
        duration=args.duration,
        voice=args.voice,
        zh_voice=args.zh_voice,
    )


if __name__ == "__main__":
    main()
