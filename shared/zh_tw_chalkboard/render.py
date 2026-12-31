"""Two-pass `seek2mp4` FullHD+ renderer for `zh-tw-chalkboard-lesson`."""

from __future__ import annotations

import argparse
import json
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from PIL import Image

from shared.seek2mp4_renderer import capture_timeline_frames, render_video
from shared.series_catalog import register_video_in_catalog
from shared.taiwan_uni_explorer.render import resolve_dimensions

FPS = 30


def _load_meta(project_dir: Path) -> Tuple[float, Dict[str, Any], Dict[str, Any]]:
    edit_dir = project_dir / "edit"
    lesson_path = edit_dir / "lesson.json"
    lesson: Dict[str, Any] = json.loads(lesson_path.read_text(encoding="utf-8")) if lesson_path.is_file() else {}
    timing_path = edit_dir / "audio-timing.json"
    timing: Dict[str, Any] = json.loads(timing_path.read_text(encoding="utf-8")) if timing_path.is_file() else {}
    duration = float(timing.get("duration") or lesson.get("duration") or 90.0)
    return duration, lesson, timing


def _default_sample_times(timing: Dict[str, Any], duration: float) -> List[float]:
    scenes: Dict[str, Dict[str, float]] = timing.get("scenes") or {}
    wipes = [e for e in (timing.get("events") or []) if e.get("type") == "wipe"]
    times: List[float] = []
    for bounds in scenes.values():
        s0, s1 = float(bounds["start"]), float(bounds["end"])
        times.append(round(max(s0 + 0.1, s1 - 0.35), 2))
    if wipes:
        w0 = wipes[0]
        mid_w = round((float(w0["start"]) + float(w0["end"])) * 0.5, 2)
        if len(times) >= 2:
            times.insert(2, mid_w)
        else:
            times.append(mid_w)
    if not times:
        times = [round(duration * (k + 0.5) / 10.0, 2) for k in range(10)]
    return times[:15]


def render_preview(
    project_dir: Union[str, Path],
    aspect: Optional[str] = None,
    resolution: Optional[str] = None,
    samples: Optional[Sequence[float]] = None,
) -> Path:
    """Pass 1: Render keyframe contact sheet + cover + 1:1 safe-zone crop via seek2mp4."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    duration, lesson, timing = _load_meta(project_dir)
    chosen_aspect = aspect or lesson.get("aspect") or "9:16"
    chosen_res = resolution or lesson.get("resolution")
    w, h, res_scale = resolve_dimensions(chosen_aspect, chosen_res)

    suffix = "" if chosen_aspect == "9:16" else "_16x9"
    preview_dir = edit_dir / f"_preview_checks{suffix}"
    preview_dir.mkdir(parents=True, exist_ok=True)
    sample_times = list(samples) if samples is not None else _default_sample_times(timing, duration)

    thumb_w = 240 if chosen_aspect == "9:16" else 384
    thumb_h = round(thumb_w * h / w)
    cols = 5 if chosen_aspect == "9:16" else 4
    rows = (len(sample_times) + 1 + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), "#0F1913")

    timeline_html = edit_dir / "timeline.html"
    all_times: List[Optional[float]] = [*sample_times, None]
    blobs = capture_timeline_frames(
        timeline_html=timeline_html,
        width=w,
        height=h,
        times=all_times,
        query=f"aspect={chosen_aspect}&scale={res_scale:.6g}",
        canvas_id="board",
        quality=0.95,
    )

    for idx, (t, blob) in enumerate(zip(all_times, blobs)):
        fname = "cover.jpg" if t is None else f"sample_{t:05.1f}.jpg"
        (preview_dir / fname).write_bytes(blob)
        im = Image.open(BytesIO(blob)).convert("RGB")
        if t is None and chosen_aspect == "9:16":
            top = max(0, (im.height - im.width) // 2)
            im.crop((0, top, im.width, top + im.width)).resize((480, 480), Image.Resampling.LANCZOS).save(
                preview_dir / "cover-grid.jpg", quality=92
            )
        thumb = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(thumb, ((idx % cols) * thumb_w, (idx // cols) * thumb_h))

    sheet_path = preview_dir / "sheet.jpg"
    sheet.save(sheet_path, quality=93)
    print(f"Saved {chosen_aspect} ({w}x{h}) preview sheet -> {sheet_path}")
    return sheet_path


def render_full(
    project_dir: Union[str, Path],
    aspect: Optional[str] = None,
    resolution: Optional[str] = None,
    series_name: Optional[str] = None,
    title: Optional[str] = None,
    workers: Optional[int] = None,
    segments: int = 6,
    register_catalog: bool = True,
    preset: str = "balanced",
    qp: Optional[int] = None,
    daemon: bool = False,
) -> Tuple[Path, Path]:
    """Pass 2: Render FullHD+ H.264 MP4 via `seek2mp4` + cover + auto-register in `contents/video-list`."""
    del segments  # seek2mp4 manages canonical segment splitting automatically
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    exports_dir = project_dir / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)

    duration, lesson, timing = _load_meta(project_dir)
    primary_aspect = str(lesson.get("aspect") or timing.get("aspect") or "9:16")
    if primary_aspect == "all":
        primary_aspect = "9:16"
    chosen_aspect = aspect or primary_aspect
    chosen_res = resolution or lesson.get("resolution")
    w, h, res_scale = resolve_dimensions(chosen_aspect, chosen_res)

    timeline_html = edit_dir / "timeline.html"
    audio_master = project_dir / "assets" / "audio_master.wav"
    if not audio_master.is_file():
        raise FileNotFoundError(f"Missing audio master: {audio_master}")

    use_suffix = chosen_aspect != primary_aspect
    tag = f"-{chosen_aspect.replace(':', 'x')}" if use_suffix else ""
    out_mp4 = exports_dir / f"{project_dir.name}{tag}.mp4"
    out_cover = exports_dir / f"{project_dir.name}{tag}-cover.jpg"
    query = f"aspect={chosen_aspect}&scale={res_scale:.6g}"

    render_video(
        entry_html=timeline_html,
        output_mp4=out_mp4,
        width=w,
        height=h,
        duration=duration,
        fps=FPS,
        audio_path=audio_master,
        query=query,
        workers=workers,
        preset=preset,
        qp=qp,
        daemon=daemon,
    )

    cover_blob = capture_timeline_frames(
        timeline_html=timeline_html,
        width=w,
        height=h,
        times=[None],
        query=query,
        canvas_id="board",
        quality=0.95,
    )[0]
    out_cover.write_bytes(cover_blob)

    if register_catalog:
        register_video_in_catalog(
            project_dir,
            series_name=series_name or lesson.get("series_name"),
            title=title or lesson.get("title"),
            template="learning/zh-tw-chalkboard-lesson",
        )

    print(f"Exported [{chosen_aspect} {w}x{h}]: {out_mp4} + {out_cover}")
    return out_mp4, out_cover


def main() -> None:
    parser = argparse.ArgumentParser(description="Render zh-tw-chalkboard-lesson project via seek2mp4 (FullHD+ enforced)")
    parser.add_argument("mode", nargs="?", default="full", choices=["preview", "full"])
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--aspect", choices=["9:16", "16:9", "all"], default=None)
    parser.add_argument("--resolution", default=None, help="FullHD+ tier: 1080p/fullhd (default), 2k/1440p, 4k/2160p")
    parser.add_argument("--workers", type=int, default=None, help="Optional seek2mp4 worker override (auto by default)")
    parser.add_argument("--preset", choices=["fast", "balanced", "quality"], default="balanced")
    parser.add_argument("--qp", type=int, default=None)
    parser.add_argument("--daemon", action="store_true", help="Use seek2mp4 warm background daemon")
    args = parser.parse_args()

    aspects = ["9:16", "16:9"] if args.aspect == "all" else [args.aspect]
    for asp in aspects:
        if args.mode == "preview":
            render_preview(args.project, aspect=asp, resolution=args.resolution)
        else:
            render_full(
                args.project,
                aspect=asp,
                resolution=args.resolution,
                workers=args.workers,
                preset=args.preset,
                qp=args.qp,
                daemon=args.daemon,
            )


if __name__ == "__main__":
    main()
