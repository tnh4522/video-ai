"""Two-pass `seek2mp4` renderer (supports 9:16 and 16:9 FullHD+) for taiwan-uni-explorer."""

from __future__ import annotations

import argparse
import json
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from PIL import Image

from shared.seek2mp4_renderer import capture_timeline_frames, render_video
from shared.series_catalog import register_video_in_catalog

ASPECT_DIMS: Dict[str, Tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
}
RESOLUTION_SCALES: Dict[str, float] = {
    "fullhd": 1.0,
    "fhd": 1.0,
    "1080p": 1.0,
    "2k": 4.0 / 3.0,
    "qhd": 4.0 / 3.0,
    "1440p": 4.0 / 3.0,
    "4k": 2.0,
    "uhd": 2.0,
    "2160p": 2.0,
}
FPS = 30


def resolve_dimensions(aspect: str, resolution: Optional[str] = None) -> Tuple[int, int, float]:
    """Resolve output pixel dimensions and canvas scale, enforcing FullHD (1080p) minimum."""
    if aspect not in ASPECT_DIMS:
        raise ValueError(f"Unsupported aspect ratio: {aspect!r}")
    base_w, base_h = ASPECT_DIMS[aspect]
    key = (resolution or "fullhd").strip().lower()
    if key not in RESOLUTION_SCALES:
        raise ValueError(
            f"Unsupported resolution {resolution!r}. Allowed FullHD+ tiers: fullhd/1080p, 2k/1440p, 4k/2160p"
        )
    scale = RESOLUTION_SCALES[key]
    w = round(base_w * scale)
    h = round(base_h * scale)
    w += w % 2
    h += h % 2
    if w < base_w or h < base_h or min(w, h) < 1080:
        raise ValueError(f"Export resolution {w}x{h} violates FullHD minimum ({base_w}x{base_h})")
    return w, h, scale


def _load_project_meta(project_dir: Path) -> Tuple[float, Dict[str, Any], List[Dict[str, Any]]]:
    edit_dir = project_dir / "edit"
    cfg_path = edit_dir / "config.json"
    cfg: Dict[str, Any] = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
    timing_path = edit_dir / "audio-timing.json"
    if timing_path.is_file():
        timing = json.loads(timing_path.read_text(encoding="utf-8"))
        duration = float(timing["duration"])
        scenes = timing["scenes"]
    else:
        scenes = json.loads((edit_dir / "scenes.json").read_text(encoding="utf-8"))
        duration = float(cfg.get("duration") or scenes[-1]["end"])
    return duration, cfg, scenes


def _default_samples(scenes: Sequence[Dict[str, Any]], duration: float) -> List[float]:
    times = [round((float(sc["start"]) + float(sc["end"])) * 0.5, 2) for sc in scenes]
    if duration > 0.2:
        times.append(round(duration - 0.04, 2))
    return times


def render_preview(
    project_dir: Union[str, Path],
    aspect: Optional[str] = None,
    samples: Optional[Sequence[float]] = None,
    resolution: Optional[str] = None,
) -> Path:
    """Render preview keyframes, cover, 1:1 grid crop (for 9:16), and contact sheet via seek2mp4."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    duration, cfg, scenes = _load_project_meta(project_dir)
    chosen_aspect = aspect or cfg.get("aspect") or "9:16"
    chosen_res = resolution or cfg.get("resolution")
    w, h, res_scale = resolve_dimensions(chosen_aspect, chosen_res)

    if not (edit_dir / "audio-timing.json").is_file():
        preview_payload = {
            "duration": duration,
            "aspect": chosen_aspect,
            "resolution_scale": res_scale,
            "scenes": scenes,
        }
        (edit_dir / "timing-data.js").write_text(
            f"window.TIMING_DATA = {json.dumps(preview_payload, ensure_ascii=False, indent=2)};\n",
            encoding="utf-8",
        )

    suffix = "" if chosen_aspect == "9:16" else "_16x9"
    preview_dir = edit_dir / f"_preview_checks{suffix}"
    preview_dir.mkdir(parents=True, exist_ok=True)
    sample_times = list(samples) if samples is not None else _default_samples(scenes, duration)

    thumb_w = 240 if chosen_aspect == "9:16" else 384
    thumb_h = round(thumb_w * h / w)
    cols = 5 if chosen_aspect == "9:16" else 4
    rows = (len(sample_times) + 1 + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), "#193326")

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
        out_file = preview_dir / fname
        out_file.write_bytes(blob)
        im = Image.open(BytesIO(blob))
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
    series_name: Optional[str] = None,
    title: Optional[str] = None,
    workers: Optional[int] = None,
    segments: int = 6,
    register_catalog: bool = True,
    resolution: Optional[str] = None,
    preset: str = "balanced",
    qp: Optional[int] = None,
    daemon: bool = False,
) -> Tuple[Path, Path]:
    """Render full FullHD+ H.264 MP4 via `seek2mp4` + JPEG cover and register in `contents/video-list`."""
    del segments  # seek2mp4 manages canonical segment splitting automatically
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    exports_dir = project_dir / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)

    duration, cfg, _ = _load_project_meta(project_dir)
    primary_aspect = cfg.get("aspect") or "9:16"
    if primary_aspect == "all":
        primary_aspect = "9:16"
    chosen_aspect = aspect or primary_aspect
    chosen_res = resolution or cfg.get("resolution")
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
            series_name=series_name or cfg.get("series_name"),
            title=title or cfg.get("catalog_title") or cfg.get("title"),
            template="creative/taiwan-uni-explorer",
        )

    print(f"Exported [{chosen_aspect} {w}x{h}]: {out_mp4} + {out_cover}")
    return out_mp4, out_cover


def main() -> None:
    parser = argparse.ArgumentParser(description="Render taiwan-uni-explorer project via seek2mp4 (FullHD+ enforced)")
    parser.add_argument("mode", choices=["preview", "full"])
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--aspect", choices=["9:16", "16:9", "all"], default=None)
    parser.add_argument("--resolution", default=None, help="FullHD+ tier: fullhd/1080p (default), 2k/1440p, 4k/2160p")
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
                workers=args.workers,
                resolution=args.resolution,
                preset=args.preset,
                qp=args.qp,
                daemon=args.daemon,
            )


if __name__ == "__main__":
    main()
