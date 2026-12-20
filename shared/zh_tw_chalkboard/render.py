"""Two-pass multi-worker Playwright + FFmpeg FullHD+ renderer for `zh-tw-chalkboard-lesson`."""

from __future__ import annotations

import argparse
import base64
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import imageio_ffmpeg
from PIL import Image
from playwright.sync_api import sync_playwright

from shared.series_catalog import register_video_in_catalog
from shared.taiwan_uni_explorer.render import resolve_dimensions

FPS = 30
FF = imageio_ffmpeg.get_ffmpeg_exe()


def _load_meta(project_dir: Path) -> Tuple[float, Dict[str, Any], Dict[str, Any]]:
    edit_dir = project_dir / "edit"
    lesson_path = edit_dir / "lesson.json"
    lesson: Dict[str, Any] = json.loads(lesson_path.read_text(encoding="utf-8")) if lesson_path.is_file() else {}
    timing_path = edit_dir / "audio-timing.json"
    timing: Dict[str, Any] = json.loads(timing_path.read_text(encoding="utf-8")) if timing_path.is_file() else {}
    duration = float(timing.get("duration") or lesson.get("duration") or 90.0)
    return duration, lesson, timing


def _launch_page(playwright, timeline_html: Path, aspect: str, resolution: Optional[str] = None):
    w, h, scale = resolve_dimensions(aspect, resolution)
    launch_args = ["--disable-extensions", "--disable-background-timer-throttling"]
    try:
        browser = playwright.chromium.launch(channel="msedge", headless=True, args=launch_args)
    except Exception:
        browser = playwright.chromium.launch(headless=True, args=launch_args)
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    url = f"{timeline_html.as_uri()}?aspect={aspect}&scale={scale:.6g}"
    page.goto(url, wait_until="load")
    page.evaluate("() => window.waitAssetsReady && window.waitAssetsReady()")
    page.wait_for_timeout(150)
    return browser, page


def _capture_frames(page, times: Sequence[Optional[float]]) -> List[bytes]:
    encoded = page.evaluate(
        """ts => {
            const cv = document.getElementById('board');
            return ts.map(t => {
                if (t === null) window.renderCoverPoster();
                else window.setFrameTime(t);
                return cv.toDataURL('image/jpeg', 0.95).split(',')[1];
            });
        }""",
        list(times),
    )
    return [base64.b64decode(item) for item in encoded]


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
    """Pass 1: Render keyframe contact sheet + cover + 1:1 safe-zone crop."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    duration, lesson, timing = _load_meta(project_dir)
    chosen_aspect = aspect or lesson.get("aspect") or "9:16"
    chosen_res = resolution or lesson.get("resolution")
    w, h, _ = resolve_dimensions(chosen_aspect, chosen_res)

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
    with sync_playwright() as p:
        browser, page = _launch_page(p, timeline_html, chosen_aspect, chosen_res)
        try:
            for idx, t in enumerate((*sample_times, None)):
                blob = _capture_frames(page, [t])[0]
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
        finally:
            browser.close()

    sheet_path = preview_dir / "sheet.jpg"
    sheet.save(sheet_path, quality=93)
    print(f"Saved {chosen_aspect} ({w}x{h}) preview sheet -> {sheet_path}")
    return sheet_path


def _encode_segment(job: Tuple[int, int, Path, Path, str, Optional[str]]) -> None:
    first, last, part_path, timeline_html, aspect, resolution = job
    cmd = [
        FF,
        "-loglevel",
        "error",
        "-y",
        "-f",
        "image2pipe",
        "-vcodec",
        "mjpeg",
        "-framerate",
        str(FPS),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "2",
        "-crf",
        "18",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        str(part_path),
    ]
    with sync_playwright() as p:
        browser, page = _launch_page(p, timeline_html, aspect, resolution)
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            for f in range(first, last, 5):
                times = [k / FPS for k in range(f, min(f + 5, last))]
                for jpg in _capture_frames(page, times):
                    assert proc.stdin is not None
                    proc.stdin.write(jpg)
        finally:
            if proc.stdin is not None:
                proc.stdin.close()
            rc = proc.wait()
            browser.close()
        if rc != 0:
            raise RuntimeError(f"FFmpeg segment encode failed with exit code {rc}")
    print(f"[{aspect}] Encoded frames {first}-{last - 1}", flush=True)


def render_full(
    project_dir: Union[str, Path],
    aspect: Optional[str] = None,
    resolution: Optional[str] = None,
    series_name: Optional[str] = None,
    title: Optional[str] = None,
    workers: int = 3,
    segments: int = 6,
    register_catalog: bool = True,
) -> Tuple[Path, Path]:
    """Pass 2: Render FullHD+ H.264 MP4 + cover + auto-register in `contents/video-list`."""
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
    w, h, _ = resolve_dimensions(chosen_aspect, chosen_res)

    total_frames = int(round(duration * FPS))
    timeline_html = edit_dir / "timeline.html"
    audio_master = project_dir / "assets" / "audio_master.wav"
    if not audio_master.is_file():
        raise FileNotFoundError(f"Missing audio master: {audio_master}")

    use_suffix = chosen_aspect != primary_aspect
    tag = f"-{chosen_aspect.replace(':', 'x')}" if use_suffix else ""
    out_mp4 = exports_dir / f"{project_dir.name}{tag}.mp4"
    out_cover = exports_dir / f"{project_dir.name}{tag}-cover.jpg"

    with tempfile.TemporaryDirectory(dir=edit_dir) as tmp:
        root = Path(tmp)
        jobs = [
            (total_frames * i // segments, total_frames * (i + 1) // segments, root / f"part{i}.mp4", timeline_html, chosen_aspect, chosen_res)
            for i in range(segments)
        ]
        with ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(_encode_segment, jobs))
        listing = root / "parts.txt"
        listing.write_text("".join(f"file '{j[2].name}'\n" for j in jobs), encoding="ascii")
        subprocess.run(
            [
                FF,
                "-loglevel",
                "error",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(listing),
                "-i",
                str(audio_master),
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-movflags",
                "+faststart",
                str(out_mp4),
            ],
            check=True,
        )

    with sync_playwright() as p:
        browser, page = _launch_page(p, timeline_html, chosen_aspect, chosen_res)
        try:
            out_cover.write_bytes(_capture_frames(page, [None])[0])
        finally:
            browser.close()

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
    parser = argparse.ArgumentParser(description="Render zh-tw-chalkboard-lesson project (FullHD+ enforced)")
    parser.add_argument("mode", nargs="?", default="full", choices=["preview", "full"])
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--aspect", choices=["9:16", "16:9", "all"], default=None)
    parser.add_argument("--resolution", default=None, help="FullHD+ tier: 1080p/fullhd (default), 2k/1440p, 4k/2160p")
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()

    aspects = ["9:16", "16:9"] if args.aspect == "all" else [args.aspect]
    for asp in aspects:
        if args.mode == "preview":
            render_preview(args.project, aspect=asp, resolution=args.resolution)
        else:
            render_full(args.project, aspect=asp, resolution=args.resolution, workers=args.workers)


if __name__ == "__main__":
    main()
