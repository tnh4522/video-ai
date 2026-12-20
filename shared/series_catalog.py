"""Automatic per-series catalog manager for generated videos under ``d:\\video-ai\\contents``.

Maintains synchronized ``contents/video-list.md`` (human-readable Markdown grouped
by series) and ``contents/video-list.json`` (machine-readable index).

Usage inside ``edit/render.py`` or ``edit/qualify.py``::

    import sys
    from pathlib import Path

    sys.path.insert(0, r"d:\\video-ai")
    from shared.series_catalog import register_video_in_catalog

    register_video_in_catalog(
        PROJECT_DIR,
        series_name="Đại học Đài Loan",
        template="creative/taiwan-uni-explorer",
    )

CLI usage::

    python d:\\video-ai\\shared\\series_catalog.py sync
    python d:\\video-ai\\shared\\series_catalog.py register --project "d:\\video-ai\\contents\\dai-hoc-dai-loan\\kham-pha-taipei-tech-ntut"
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import imageio_ffmpeg

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTENTS_DIR = WORKSPACE_ROOT / "contents"
UNGROUPED_SERIES_SLUG = "_ungrouped"

DEFAULT_SERIES_NAMES: Dict[str, str] = {
    "bi-kip-song-sot-cho-nguoi-moi-sang-dai-loan": "Bí kíp sống sót cho người mới sang Đài Loan",
    "dai-hoc-dai-loan": "Đại học Đài Loan",
    "du-hoc-dai-loan": "Du học Đài Loan",
    "noi-nhu-nguoi-dai-loan": "Nói như người Đài Loan",
    "tieng-trung-de-nham": "Tiếng Trung dễ nhầm",
    "tieng-trung-giao-tiep-moi-ngay": "Tiếng Trung giao tiếp mỗi ngày",
    UNGROUPED_SERIES_SLUG: "Video lẻ (chưa phân series)",
}

PROJECT_MARKER_DIRS = ("exports", "edit", "assets")
PROJECT_MARKER_FILES = ("script.md", "qa-report.md", "source-notes.md", "storyboard.csv")

KNOWN_TEMPLATES = (
    "creative/free-style-sfx",
    "creative/heritage-explainer",
    "creative/geo-map-explainer",
    "creative/map-anthem-30s",
    "creative/taiwan-uni-explorer",
    "learning/zh-tw-vocab-quiz",
    "learning/zh-tw-chalkboard-lesson",
)


def _is_project_dir(path: Path) -> bool:
    if not path.is_dir():
        return False
    return any((path / d).is_dir() for d in PROJECT_MARKER_DIRS) or any(
        (path / f).is_file() for f in PROJECT_MARKER_FILES
    )


def _humanize_slug(slug: str) -> str:
    if slug in DEFAULT_SERIES_NAMES:
        return DEFAULT_SERIES_NAMES[slug]
    return slug.replace("-", " ").replace("_", " ").strip().capitalize()


def _extract_title(project_dir: Path, fallback: str) -> str:
    readme = project_dir / "README.md"
    if readme.is_file():
        for line in readme.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if s.startswith("# "):
                return s[2:].strip().replace("`", "")
    brief = project_dir / "creative-brief.md"
    if brief.is_file():
        for line in brief.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if s.startswith("# "):
                return s[2:].strip().replace("`", "")
    return fallback


def _extract_template(project_dir: Path) -> str:
    candidates = [
        project_dir / "README.md",
        project_dir / "qa-report.md",
        project_dir / "creative-brief.md",
        project_dir / "edit" / "build_audio.py",
    ]
    for path in candidates:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for tpl in KNOWN_TEMPLATES:
            if tpl in text:
                return tpl
    return ""


def _extract_series_display_name(project_dir: Path, series_slug: str) -> str:
    if series_slug in DEFAULT_SERIES_NAMES:
        return DEFAULT_SERIES_NAMES[series_slug]
    for fname in ("README.md", "creative-brief.md"):
        fpath = project_dir / fname
        if not fpath.is_file():
            continue
        text = fpath.read_text(encoding="utf-8", errors="ignore")
        # e.g. `- **Series:** `dai-hoc-dai-loan` (*Đại học Đài Loan*)`
        m = re.search(r"\*\*Series:?\*\*[^\n]*?\(\*([^*]+)\*\)", text)
        if m:
            return m.group(1).strip()
    return _humanize_slug(series_slug)


def _extract_qa_status(project_dir: Path, has_mp4: bool) -> str:
    if not has_mp4:
        return "CHƯA CÓ MP4"
    qa_path = project_dir / "qa-report.md"
    if not qa_path.is_file():
        return "CHƯA QA"
    text = qa_path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()

    # 1. Highest priority: latest dated qualification heading (`## Kiểm định ... · PASS|FAIL|NEEDS REVIEW`)
    dated_verdicts: List[str] = []
    for line in lines:
        s = line.strip()
        if s.startswith("##"):
            m = re.search(r"\b(PASS|FAIL|NEEDS REVIEW)\b", s)
            if m:
                dated_verdicts.append(m.group(1))
    if dated_verdicts:
        return dated_verdicts[-1]

    # 2. Check structured verdict table rows for the MP4 video
    for line in lines:
        if ".mp4" in line or "Video MP4" in line:
            m = re.search(r"\*\*(PASS|FAIL|NEEDS REVIEW)\*\*|\b(PASS|FAIL|NEEDS REVIEW)\b", line)
            if m:
                return m.group(1) or m.group(2)

    # 3. Check explicit verdict labels in document
    explicit = re.findall(
        r"(?:Verdict|Trạng thái|Kết luận|Overall)[^\n]{0,40}\b(PASS|FAIL|NEEDS REVIEW)\b",
        text,
        flags=re.IGNORECASE,
    )
    if explicit:
        return explicit[-1].upper()

    # 4. Fallback: scan for FAIL / NEEDS REVIEW / PASS keywords
    if re.search(r"\bFAIL\b", text):
        return "FAIL"
    if re.search(r"\bNEEDS REVIEW\b", text):
        return "NEEDS REVIEW"
    if re.search(r"\bPASS\b", text):
        return "PASS"
    return "ĐÃ QA"


def _is_fullhd_or_higher(width: int, height: int, aspect: str) -> bool:
    if min(width, height) < 1080:
        return False
    if aspect == "9:16":
        return width >= 1080 and height >= 1920
    if aspect == "16:9":
        return width >= 1920 and height >= 1080
    return True


def _probe_mp4_meta(mp4_path: Path) -> Dict[str, Any]:
    """Read actual resolution, FullHD compliance, aspect, fps, and duration using bundled FFmpeg."""
    info: Dict[str, Any] = {
        "duration_sec": None,
        "resolution": "",
        "fullhd_or_higher": None,
        "aspect": "",
        "fps": None,
        "size_mb": round(mp4_path.stat().st_size / (1024 * 1024), 2),
    }
    try:
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        proc = subprocess.run(
            [ffmpeg_exe, "-hide_banner", "-i", str(mp4_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
        )
        stderr = proc.stderr or ""
        m_dur = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", stderr)
        if m_dur:
            hh, mm, ss = int(m_dur.group(1)), int(m_dur.group(2)), float(m_dur.group(3))
            info["duration_sec"] = round(hh * 3600 + mm * 60 + ss, 2)

        m_vid = re.search(r"Video:.*?,\s*(\d{3,5})x(\d{3,5})", stderr)
        if m_vid:
            w, h = int(m_vid.group(1)), int(m_vid.group(2))
            info["resolution"] = f"{w}×{h}"
            if w * 16 == h * 9:
                info["aspect"] = "9:16"
            elif w * 9 == h * 16:
                info["aspect"] = "16:9"
            elif w == h:
                info["aspect"] = "1:1"
            else:
                info["aspect"] = f"{w}:{h}"
            info["fullhd_or_higher"] = _is_fullhd_or_higher(w, h, info["aspect"])

        m_fps = re.search(r"(\d+(?:\.\d+)?)\s*fps", stderr)
        if m_fps:
            fps_val = float(m_fps.group(1))
            info["fps"] = int(fps_val) if fps_val.is_integer() else round(fps_val, 2)
    except Exception:
        pass
    return info


def _find_exports(project_dir: Path) -> Tuple[Optional[Path], Optional[Path]]:
    exports_dir = project_dir / "exports"
    if not exports_dir.is_dir():
        return None, None
    mp4s = sorted(exports_dir.glob("*.mp4"))
    preferred_mp4 = exports_dir / f"{project_dir.name}.mp4"
    mp4_path = preferred_mp4 if preferred_mp4.is_file() else (mp4s[0] if mp4s else None)

    covers = sorted(exports_dir.glob("*-cover.jpg"))
    preferred_cover = exports_dir / f"{project_dir.name}-cover.jpg"
    cover_path = preferred_cover if preferred_cover.is_file() else (covers[0] if covers else None)
    return mp4_path, cover_path


def _load_existing_index(json_path: Path) -> Dict[str, Dict[str, Any]]:
    """Load existing JSON entries keyed by relative project path to preserve custom overrides."""
    if not json_path.is_file():
        return {}
    try:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    existing: Dict[str, Dict[str, Any]] = {}
    for series in raw.get("series", []):
        s_name = series.get("series_name", "")
        for v in series.get("videos", []):
            key = v.get("project_dir") or ""
            if key:
                item = dict(v)
                if s_name and "series_name" not in item:
                    item["series_name"] = s_name
                existing[key] = item
    return existing


def _scan_projects(contents_dir: Path) -> List[Tuple[str, Path]]:
    """Discover all (series_slug, project_dir) pairs inside contents_dir."""
    found: List[Tuple[str, Path]] = []
    if not contents_dir.is_dir():
        return found
    for child in sorted(contents_dir.iterdir(), key=lambda p: p.name.lower()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        if _is_project_dir(child):
            found.append((UNGROUPED_SERIES_SLUG, child))
        else:
            for sub in sorted(child.iterdir(), key=lambda p: p.name.lower()):
                if _is_project_dir(sub):
                    found.append((child.name, sub))
    return found


def _build_entry(
    series_slug: str,
    project_dir: Path,
    contents_dir: Path,
    prev: Optional[Dict[str, Any]] = None,
    overrides: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    prev = prev or {}
    overrides = overrides or {}
    rel_proj = project_dir.relative_to(contents_dir).as_posix()
    mp4_path, cover_path = _find_exports(project_dir)

    mp4_meta = _probe_mp4_meta(mp4_path) if mp4_path else {}
    duration_sec = overrides.get("duration_sec") or mp4_meta.get("duration_sec")
    resolution = overrides.get("resolution") or mp4_meta.get("resolution") or ""
    aspect = overrides.get("aspect") or mp4_meta.get("aspect") or ""
    fps = overrides.get("fps") or mp4_meta.get("fps")

    # Fallback duration from timing JSON if MP4 isn't rendered yet
    if duration_sec is None:
        timing_json = project_dir / "edit" / "audio-timing.json"
        if timing_json.is_file():
            try:
                tdata = json.loads(timing_json.read_text(encoding="utf-8"))
                if isinstance(tdata, list) and tdata:
                    duration_sec = round(float(tdata[-1].get("scene_end", 0)), 2) or None
            except Exception:
                pass

    title = (
        overrides.get("title")
        or _extract_title(project_dir, "")
        or prev.get("title")
        or project_dir.name
    )
    template = (
        overrides.get("template")
        or _extract_template(project_dir)
        or prev.get("template")
        or ""
    )
    series_name = (
        overrides.get("series_name")
        or prev.get("series_name")
        or _extract_series_display_name(project_dir, series_slug)
    )
    qa_status = overrides.get("qa_status") or _extract_qa_status(project_dir, mp4_path is not None)
    fullhd_ok = mp4_meta.get("fullhd_or_higher")
    if fullhd_ok is False:
        qa_status = "FAIL (<FullHD)"

    mtime_ts = (
        mp4_path.stat().st_mtime
        if mp4_path and mp4_path.is_file()
        else project_dir.stat().st_mtime
    )
    updated_at = (
        overrides.get("updated_at")
        or dt.datetime.fromtimestamp(mtime_ts).astimezone().strftime("%Y-%m-%d %H:%M")
    )

    return {
        "series_slug": series_slug,
        "series_name": series_name,
        "slug": project_dir.name,
        "title": title,
        "template": template,
        "aspect": aspect,
        "resolution": resolution,
        "fullhd_or_higher": fullhd_ok,
        "duration_sec": duration_sec,
        "fps": fps,
        "size_mb": mp4_meta.get("size_mb"),
        "qa_status": qa_status,
        "project_dir": rel_proj,
        "mp4_path": mp4_path.relative_to(contents_dir).as_posix() if mp4_path else "",
        "cover_path": cover_path.relative_to(contents_dir).as_posix() if cover_path else "",
        "updated_at": updated_at,
    }


def _render_markdown(payload: Dict[str, Any]) -> str:
    lines: List[str] = [
        "# Danh Sách Video Đã Tạo Theo Series",
        "",
        "> Tự động cập nhật bởi [`shared/series_catalog.py`](../shared/series_catalog.py) · Đồng bộ với [`video-list.json`](video-list.json).",
        "",
        f"- **Cập nhật lần cuối:** `{payload['updated_at']}`",
        f"- **Tổng số series:** `{payload['total_series']}` · **Tổng số video:** `{payload['total_videos']}`",
        "",
        "## Tổng quan theo Series",
        "",
        "| Series | Slug | Số video | Đạt QA (PASS) | Cần sửa / Khác |",
        "| :--- | :--- | :---: | :---: | :---: |",
    ]
    for s in payload["series"]:
        vids = s["videos"]
        n_pass = sum(1 for v in vids if v["qa_status"] == "PASS")
        n_other = len(vids) - n_pass
        lines.append(
            f"| {s['series_name']} | `{s['series_slug']}` | {len(vids)} | {n_pass} | {n_other} |"
        )
    lines.append("")

    for s in payload["series"]:
        lines.append(f"## {s['series_name']} (`{s['series_slug']}`)")
        lines.append("")
        lines.append(
            "| # | Tiêu đề | Template | Khung hình | Thời lượng | QA | Video MP4 | Ảnh bìa |"
        )
        lines.append(
            "| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :--- |"
        )
        for idx, v in enumerate(s["videos"], start=1):
            tpl = f"`{v['template']}`" if v["template"] else "—"
            aspect_res = (
                f"`{v['aspect']}` ({v['resolution']})"
                if v["aspect"] and v["resolution"]
                else (f"`{v['aspect']}`" if v["aspect"] else "—")
            )
            dur = f"{v['duration_sec']:.1f}s" if v["duration_sec"] is not None else "—"
            qa = f"**{v['qa_status']}**" if v["qa_status"] else "—"
            mp4_cell = (
                f"[MP4 ({v['size_mb']} MB)]({v['mp4_path']})"
                if v["mp4_path"]
                else "_Chưa có_"
            )
            cover_cell = (
                f"[Cover]({v['cover_path']})"
                if v["cover_path"]
                else "_Chưa có_"
            )
            safe_title = v["title"].replace("|", "\\|")
            lines.append(
                f"| {idx} | [{safe_title}]({v['project_dir']}/README.md) | {tpl} | {aspect_res} | {dur} | {qa} | {mp4_cell} | {cover_cell} |"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def sync_series_catalog(
    contents_dir: Path = DEFAULT_CONTENTS_DIR,
    overrides_by_rel_path: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Scan ``contents_dir`` and write ``video-list.json`` and ``video-list.md``."""
    contents_dir = Path(contents_dir)
    contents_dir.mkdir(parents=True, exist_ok=True)
    json_path = contents_dir / "video-list.json"
    md_path = contents_dir / "video-list.md"

    existing = _load_existing_index(json_path)
    overrides_map = overrides_by_rel_path or {}
    projects = _scan_projects(contents_dir)

    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for series_slug, proj_dir in projects:
        rel_proj = proj_dir.relative_to(contents_dir).as_posix()
        entry = _build_entry(
            series_slug=series_slug,
            project_dir=proj_dir,
            contents_dir=contents_dir,
            prev=existing.get(rel_proj),
            overrides=overrides_map.get(rel_proj),
        )
        grouped.setdefault(series_slug, []).append(entry)

    # Sort series alphabetically (with ungrouped last)
    ordered_slugs = sorted(
        grouped.keys(),
        key=lambda k: (1 if k == UNGROUPED_SERIES_SLUG else 0, k.lower()),
    )

    series_blocks: List[Dict[str, Any]] = []
    for s_slug in ordered_slugs:
        vids = sorted(grouped[s_slug], key=lambda v: v["slug"].lower())
        s_name = vids[0]["series_name"] if vids else _humanize_slug(s_slug)
        series_blocks.append(
            {
                "series_slug": s_slug,
                "series_name": s_name,
                "video_count": len(vids),
                "videos": vids,
            }
        )

    now_iso = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    payload: Dict[str, Any] = {
        "updated_at": now_iso,
        "contents_dir": str(contents_dir),
        "total_series": len(series_blocks),
        "total_videos": sum(len(s["videos"]) for s in series_blocks),
        "series": series_blocks,
    }

    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    md_path.write_text(_render_markdown(payload), encoding="utf-8")
    return payload


def register_video_in_catalog(
    project_dir: Path | str,
    series_name: Optional[str] = None,
    title: Optional[str] = None,
    template: Optional[str] = None,
    qa_status: Optional[str] = None,
    contents_dir: Path = DEFAULT_CONTENTS_DIR,
) -> Dict[str, Any]:
    """Register or refresh a single video project and re-sync ``video-list.md`` + ``video-list.json``."""
    proj = Path(project_dir).resolve()
    cdir = Path(contents_dir).resolve()
    try:
        rel_proj = proj.relative_to(cdir).as_posix()
    except ValueError as exc:
        raise ValueError(f"Project {proj} is not inside contents dir {cdir}") from exc

    override: Dict[str, Any] = {
        "updated_at": dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M"),
    }
    if series_name:
        override["series_name"] = series_name.strip()
    if title:
        override["title"] = title.strip()
    if template:
        override["template"] = template.strip()
    if qa_status:
        override["qa_status"] = qa_status.strip()

    return sync_series_catalog(
        contents_dir=cdir,
        overrides_by_rel_path={rel_proj: override},
    )


def _cli() -> None:
    parser = argparse.ArgumentParser(description="Series video catalog manager for d:\\video-ai\\contents")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sync = sub.add_parser("sync", help="Scan contents/ and rebuild video-list.md + video-list.json")
    p_sync.add_argument("--contents", type=Path, default=DEFAULT_CONTENTS_DIR)

    p_reg = sub.add_parser("register", help="Register/refresh one project and sync catalog")
    p_reg.add_argument("--project", type=Path, required=True, help="Path to project folder under contents/")
    p_reg.add_argument("--series-name", type=str, default=None, help="Human-readable series display name")
    p_reg.add_argument("--title", type=str, default=None, help="Video title override")
    p_reg.add_argument("--template", type=str, default=None, help="Template identifier")
    p_reg.add_argument("--qa-status", type=str, default=None, help="Explicit QA verdict (PASS/FAIL/NEEDS REVIEW)")
    p_reg.add_argument("--contents", type=Path, default=DEFAULT_CONTENTS_DIR)

    args = parser.parse_args()
    if args.cmd == "sync":
        res = sync_series_catalog(contents_dir=args.contents)
    else:
        res = register_video_in_catalog(
            project_dir=args.project,
            series_name=args.series_name,
            title=args.title,
            template=args.template,
            qa_status=args.qa_status,
            contents_dir=args.contents,
        )
    print(
        f"[series_catalog] Synced {res['total_videos']} videos across {res['total_series']} series -> "
        f"{Path(res['contents_dir']) / 'video-list.md'} & video-list.json"
    )


if __name__ == "__main__":
    _cli()
