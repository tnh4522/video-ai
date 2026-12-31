"""Shared Python bridge for rendering videos, previews, covers & posters via `seek2mp4`.

Replaces Playwright across `d:\\video-ai` with:
- `seek2mp4` CLI (`https://github.com/TongDucThanhNam/seek2mp4.git`) for GPU/CPU-accelerated
  frame-accurate HTML-to-MP4 video rendering (`render_video`).
- `seek2mp4`'s bundled Electron runtime (`shared/seek2mp4_snapshot.cjs`) for lossless RGB
  preview sheets, FullHD+ cover JPEGs, and 2x Retina posters with DOM layout calibration.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Union

import imageio_ffmpeg

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT_SCRIPT = Path(__file__).resolve().parent / "seek2mp4_snapshot.cjs"

_LEGACY_STYLE_SHIM = (
    "<style data-seek2mp4-shim>"
    "html,body{width:100%!important;height:100%!important;margin:0!important;overflow:hidden!important;}"
    "canvas{max-width:100%!important;max-height:100%!important;}"
    "</style>"
)

_LEGACY_SCRIPT_SHIM = """<script data-seek2mp4-shim>
(() => {
  if (typeof window.waitAssetsReady === 'function' && !window.ready) {
    window.ready = Promise.resolve(window.waitAssetsReady());
  }
  if (typeof window.seek !== 'function' && typeof window.setFrameTime === 'function') {
    window.seek = (t) => window.setFrameTime(t);
  }
})();
</script>"""


def resolve_ffmpeg_exe() -> str:
    """Resolve the best available FFmpeg binary (prefer workspace portable FFmpeg 9.1)."""
    env_ff = os.environ.get("SEEK2MP4_FFMPEG")
    if env_ff and Path(env_ff).is_file():
        return env_ff
    portable = WORKSPACE_ROOT / ".tools" / "ffmpeg-9.1-essentials_build" / "bin" / "ffmpeg.exe"
    if portable.is_file():
        return str(portable)
    return imageio_ffmpeg.get_ffmpeg_exe()


def resolve_seek2mp4_cli() -> List[str]:
    """Return the Node command invoking the workspace-installed `seek2mp4` CLI directly."""
    cli_js = WORKSPACE_ROOT / "node_modules" / "seek2mp4" / "dist" / "cli.js"
    if not cli_js.is_file():
        raise FileNotFoundError(
            f"seek2mp4 CLI not found at {cli_js}. "
            "Run `npm install` in d:\\video-ai and `node node_modules/seek2mp4/dist/cli.js setup`."
        )
    return ["node", str(cli_js)]


def resolve_seek2mp4_electron() -> str:
    """Locate the Electron runtime managed by `seek2mp4`."""
    candidates = [
        WORKSPACE_ROOT / "node_modules" / "electron" / "dist" / "electron.exe",
        WORKSPACE_ROOT / "node_modules" / "seek2mp4" / "node_modules" / "electron" / "dist" / "electron.exe",
        WORKSPACE_ROOT / "node_modules" / "electron" / "dist" / "electron",
        WORKSPACE_ROOT / "node_modules" / "seek2mp4" / "node_modules" / "electron" / "dist" / "electron",
    ]
    for cand in candidates:
        if cand.is_file():
            return str(cand)

    env_js = WORKSPACE_ROOT / "node_modules" / "seek2mp4" / "dist" / "env.js"
    if env_js.is_file():
        res = subprocess.run(
            [
                "node",
                "-e",
                f"import({json.dumps(env_js.as_uri())}).then(m => console.log(m.resolveElectronBinary()))",
            ],
            capture_output=True,
            text=True,
            cwd=str(WORKSPACE_ROOT),
        )
        if res.returncode == 0 and res.stdout.strip() and Path(res.stdout.strip()).is_file():
            return res.stdout.strip()

    raise FileNotFoundError(
        "seek2mp4 Electron runtime is not installed yet. "
        "Run `node node_modules/seek2mp4/dist/cli.js setup` in d:\\video-ai."
    )


def _clean_electron_env(extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    env = os.environ.copy()
    # Ensure Electron launches as Electron rather than falling back to Node mode.
    env.pop("ELECTRON_RUN_AS_NODE", None)
    env["SEEK2MP4_FFMPEG"] = resolve_ffmpeg_exe()
    if extra:
        env.update(extra)
    return env


def _prepare_video_entry_html(entry_html: Path) -> tuple[Path, Optional[Path]]:
    """Return `(effective_html, temp_file_to_delete)` bridging legacy `setFrameTime` pages if needed."""
    text = entry_html.read_text(encoding="utf-8")
    has_seek = bool(re.search(r"\bwindow\.seek\s*=", text))
    has_100vh = "100vh" in text
    if has_seek and not has_100vh:
        return entry_html, None

    patched = text
    if has_100vh:
        if "</head>" in patched:
            patched = patched.replace("</head>", f"{_LEGACY_STYLE_SHIM}\n</head>", 1)
        else:
            patched = _LEGACY_STYLE_SHIM + "\n" + patched
    if not has_seek:
        if "</body>" in patched:
            patched = patched.replace("</body>", f"{_LEGACY_SCRIPT_SHIM}\n</body>", 1)
        else:
            patched = patched + "\n" + _LEGACY_SCRIPT_SHIM

    tmp_entry = entry_html.parent / f"._seek2mp4_{os.getpid()}_{uuid.uuid4().hex[:8]}.html"
    tmp_entry.write_text(patched, encoding="utf-8")
    return tmp_entry, tmp_entry


def _prepare_audio_for_mux(
    audio_path: Path,
    duration: float,
    tmp_dir: Path,
    ffmpeg_exe: str,
    bitrate: str = "192k",
    sample_rate: int = 48000,
) -> Path:
    """Transcode WAV/non-MP4 audio to crisp 48 kHz AAC `.m4a` so seek2mp4 muxes natively."""
    if audio_path.suffix.lower() in {".m4a", ".mp4", ".mov"}:
        return audio_path
    m4a_path = tmp_dir / "audio_mux.m4a"
    subprocess.run(
        [
            ffmpeg_exe,
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(audio_path),
            "-vn",
            "-c:a",
            "aac",
            "-b:a",
            bitrate,
            "-ar",
            str(sample_rate),
            "-t",
            f"{duration:.6f}",
            "-movflags",
            "+faststart",
            str(m4a_path),
        ],
        check=True,
    )
    return m4a_path


def render_video(
    entry_html: Union[str, Path],
    output_mp4: Union[str, Path],
    width: int,
    height: int,
    duration: float,
    fps: int = 30,
    audio_path: Optional[Union[str, Path]] = None,
    query: Optional[str] = None,
    workers: Optional[int] = None,
    preset: str = "balanced",
    qp: Optional[int] = None,
    crf: Optional[int] = None,
    encoder: str = "auto",
    subframes: int = 1,
    nvof: bool = False,
    daemon: bool = False,
    allow_static: bool = False,
    stats: bool = False,
    load_timeout: int = 30000,
    audio_bitrate: str = "192k",
    audio_sample_rate: int = 48000,
) -> Path:
    """Render an HTML timeline (`window.seek(t)` or legacy `window.setFrameTime(t)`) to MP4 via `seek2mp4`."""
    entry_path = Path(entry_html).resolve()
    out_path = Path(output_mp4).resolve()
    if not entry_path.is_file():
        raise FileNotFoundError(f"Missing timeline HTML: {entry_path}")
    if width % 2 != 0 or height % 2 != 0:
        raise ValueError(f"seek2mp4 requires even dimensions, got {width}x{height}")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    ffmpeg_exe = resolve_ffmpeg_exe()
    cli = resolve_seek2mp4_cli()
    effective_entry, temp_entry = _prepare_video_entry_html(entry_path)

    try:
        with tempfile.TemporaryDirectory(prefix="seek2mp4_audio_") as tmp:
            cmd: List[str] = [
                *cli,
                "render",
                str(effective_entry),
                "-o",
                str(out_path),
                "--width",
                str(width),
                "--height",
                str(height),
                "--fps",
                str(fps),
                "--duration",
                f"{float(duration):.6f}",
                "--encoder",
                encoder,
                "--preset",
                preset,
                "--load-timeout",
                str(load_timeout),
                "--ffmpeg",
                ffmpeg_exe,
            ]
            if query:
                cmd.extend(["--query", query.lstrip("?")])
            if workers is not None and workers > 0:
                cmd.extend(["--workers", str(workers)])
            if qp is not None:
                cmd.extend(["--qp", str(qp)])
            if crf is not None:
                cmd.extend(["--crf", str(crf)])
            if subframes > 1:
                cmd.extend(["--subframes", str(subframes)])
            if nvof:
                cmd.append("--nvof")
            if daemon:
                cmd.append("--daemon")
            if allow_static:
                cmd.append("--allow-static")
            if stats:
                cmd.append("--stats")

            if audio_path is not None:
                ap = Path(audio_path).resolve()
                if not ap.is_file():
                    raise FileNotFoundError(f"Missing audio file: {ap}")
                mux_audio = _prepare_audio_for_mux(
                    ap,
                    duration=float(duration),
                    tmp_dir=Path(tmp),
                    ffmpeg_exe=ffmpeg_exe,
                    bitrate=audio_bitrate,
                    sample_rate=audio_sample_rate,
                )
                cmd.extend(["--audio", str(mux_audio)])

            proc = subprocess.run(cmd, env=_clean_electron_env(), check=False)
            if proc.returncode == 3:
                raise RuntimeError(
                    "seek2mp4 setup is required before rendering. "
                    "Run `node d:\\video-ai\\node_modules\\seek2mp4\\dist\\cli.js setup`."
                )
            if proc.returncode != 0:
                raise RuntimeError(f"seek2mp4 render failed with exit code {proc.returncode}")
    finally:
        if temp_entry is not None:
            try:
                temp_entry.unlink(missing_ok=True)
            except OSError:
                pass

    return out_path


def _run_snapshot_job(payload: Dict[str, Any]) -> Dict[str, Any]:
    electron_bin = resolve_seek2mp4_electron()
    with tempfile.TemporaryDirectory(prefix="seek2mp4_snap_") as tmp:
        tmp_dir = Path(tmp)
        job_path = tmp_dir / "job.json"
        result_path = tmp_dir / "result.json"
        user_data_dir = tmp_dir / "ud"
        full_payload = {
            **payload,
            "userDataDir": str(user_data_dir),
            "resultPath": str(result_path),
        }
        job_path.write_text(json.dumps(full_payload, ensure_ascii=False), encoding="utf-8")

        proc = subprocess.run(
            [electron_bin, str(SNAPSHOT_SCRIPT)],
            env=_clean_electron_env({"SEEK2MP4_SNAPSHOT_JOB": str(job_path)}),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if proc.returncode != 0 or not result_path.is_file():
            detail = (proc.stderr or proc.stdout or "").strip()
            raise RuntimeError(
                f"seek2mp4 snapshot helper failed (exit {proc.returncode}): {detail}"
            )
        return json.loads(result_path.read_text(encoding="utf-8"))


def capture_timeline_frames(
    timeline_html: Union[str, Path],
    width: int,
    height: int,
    times: Sequence[Optional[float]],
    query: Optional[str] = None,
    canvas_id: str = "board",
    quality: float = 0.95,
    settle_ms: int = 150,
) -> List[bytes]:
    """Capture one or more timeline timestamps (and/or `None` for cover) as JPEG bytes via seek2mp4's Electron."""
    html_path = Path(timeline_html).resolve()
    if not html_path.is_file():
        raise FileNotFoundError(f"Missing timeline HTML: {html_path}")

    with tempfile.TemporaryDirectory(prefix="seek2mp4_frames_") as tmp:
        tmp_dir = Path(tmp)
        frame_specs = [
            {"t": (None if t is None else float(t)), "output": str(tmp_dir / f"f_{idx:04d}.jpg")}
            for idx, t in enumerate(times)
        ]
        _run_snapshot_job(
            {
                "mode": "canvas-frames",
                "htmlPath": str(html_path),
                "query": query or "",
                "width": int(width),
                "height": int(height),
                "scale": 1,
                "canvasId": canvas_id,
                "quality": float(quality),
                "settleMs": int(settle_ms),
                "frames": frame_specs,
            }
        )
        return [Path(spec["output"]).read_bytes() for spec in frame_specs]


def render_html_to_image(
    html_source: Union[str, Path],
    output_path: Optional[Union[str, Path]],
    width: int,
    height: int,
    scale: int = 1,
    fmt: Optional[str] = None,
    quality: int = 95,
    query: Optional[str] = None,
    settle_ms: int = 200,
    measure_script: Optional[str] = None,
    is_html_string: bool = False,
) -> Dict[str, Any]:
    """Render an HTML file or raw HTML string to PNG/JPEG (and optionally return DOM metrics)."""
    out_str = str(Path(output_path).resolve()) if output_path is not None else None
    if out_str is not None:
        Path(out_str).parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="seek2mp4_html_") as tmp:
        if is_html_string:
            html_file = Path(tmp) / "page.html"
            html_file.write_text(str(html_source), encoding="utf-8")
        else:
            html_file = Path(html_source).resolve()
            if not html_file.is_file():
                raise FileNotFoundError(f"Missing HTML file: {html_file}")

        payload: Dict[str, Any] = {
            "mode": "html-image",
            "htmlPath": str(html_file),
            "query": query or "",
            "width": int(width),
            "height": int(height),
            "scale": int(scale),
            "quality": int(quality),
            "settleMs": int(settle_ms),
        }
        if out_str is not None:
            payload["output"] = out_str
        if fmt is not None:
            payload["format"] = fmt
        if measure_script is not None:
            payload["measureScript"] = measure_script
        return _run_snapshot_job(payload)
