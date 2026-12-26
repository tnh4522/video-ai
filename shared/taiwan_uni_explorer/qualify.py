"""Automated FFmpeg decode, visual frame extraction, cover crop & audio QA metrics."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import imageio_ffmpeg
import numpy as np
from PIL import Image
from scipy.io import wavfile

from .assets import audit_project_storyboard

FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30
ASPECT_DIMS: Dict[str, Tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
}


def _ff(media: Path, args: List[str], capture_text: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        [FF, "-hide_banner", "-nostdin", "-i", str(media), *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=capture_text,
        encoding="utf-8" if capture_text else None,
        errors="ignore" if capture_text else None,
    )


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _srt_seconds(ts: str) -> float:
    h, m, rest = ts.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def _db(x: float) -> float:
    return 20.0 * float(np.log10(max(x, 1e-12)))


def qualify_export(
    project_dir: Union[str, Path],
    aspect: Optional[str] = None,
) -> Dict[str, Any]:
    """Decode final MP4 end-to-end, extract frame contact sheet, cover crop, QA audio & metrics."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    exports_dir = project_dir / "exports"

    cfg_path = edit_dir / "config.json"
    cfg: Dict[str, Any] = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
    primary_aspect = cfg.get("aspect") or "9:16"
    if primary_aspect == "all":
        primary_aspect = "9:16"
    chosen_aspect = aspect or primary_aspect
    use_suffix = chosen_aspect != primary_aspect
    suffix = f"-{chosen_aspect.replace(':', 'x')}" if use_suffix else ""
    tag = "" if chosen_aspect == "9:16" else "_16x9"

    mp4 = exports_dir / f"{project_dir.name}{suffix}.mp4"
    cover = exports_dir / f"{project_dir.name}{suffix}-cover.jpg"
    if not mp4.is_file():
        raise FileNotFoundError(f"Missing MP4 export: {mp4}")
    if not cover.is_file():
        raise FileNotFoundError(f"Missing cover JPEG: {cover}")

    timing = json.loads((edit_dir / "audio-timing.json").read_text(encoding="utf-8"))
    duration = float(timing["duration"])
    scenes: List[Dict[str, Any]] = timing["scenes"]
    expected_frames = int(round(duration * FPS))

    # 1. Full end-to-end FFmpeg decode + black/freeze/silence detectors
    dec = _ff(
        mp4,
        [
            "-xerror",
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-vf",
            "blackdetect=d=0.25:pic_th=0.98,freezedetect=n=-60dB:d=1.6",
            "-af",
            "silencedetect=noise=-58dB:d=1.5",
            "-f",
            "null",
            "-",
        ],
        capture_text=True,
    )
    log = dec.stderr
    frame_matches = re.findall(r"frame=\s*(\d+)", log)
    decoded_frames = int(frame_matches[-1]) if frame_matches else 0
    m_vid = re.search(r"Video:.*?,\s*(\d{3,5})x(\d{3,5})", log)
    video_w, video_h = (int(m_vid.group(1)), int(m_vid.group(2))) if m_vid else (None, None)
    min_w, min_h = ASPECT_DIMS.get(chosen_aspect, (1080, 1920))
    fullhd_or_higher = bool(
        video_w is not None
        and video_h is not None
        and video_w >= min_w
        and video_h >= min_h
        and min(video_w, video_h) >= 1080
    )
    aspect_valid = bool(
        video_w is not None
        and video_h is not None
        and (
            (chosen_aspect == "9:16" and video_w * 16 == video_h * 9)
            or (chosen_aspect == "16:9" and video_w * 9 == video_h * 16)
        )
    )
    frame_detectors = [
        s.strip() for s in log.splitlines() if "freeze_" in s or "black_start:" in s or "silence_start:" in s
    ]

    # 2. Extract 17 decoded frames across all scenes + end into a 6x3 grid
    times = [round((float(sc["start"]) + float(sc["end"])) * 0.5, 2) for sc in scenes]
    if len(times) > 16:
        times = times[:16]
    if duration > 0.2:
        times.append(round(duration - 0.04, 2))
    where = "+".join(f"lt(prev_pts*TB\\,{t})*gte(pts*TB\\,{t})" for t in times)
    frames_jpg = edit_dir / f"export-frames{tag}.jpg"
    tile_scale = "360:640" if chosen_aspect == "9:16" else "480:270"
    _ff(
        mp4,
        [
            "-y",
            "-vf",
            f"select='{where}',scale={tile_scale},tile=6x3",
            "-fps_mode",
            "vfr",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(frames_jpg),
        ],
    )

    # 3. Inspect cover + 1:1 crop (for 9:16) or thumbnail legibility (for 16:9)
    im = Image.open(cover)
    expected_cover_size = [video_w, video_h] if (video_w and video_h) else [min_w, min_h]
    cover_size_valid = (
        list(im.size) == expected_cover_size
        and im.width >= min_w
        and im.height >= min_h
        and min(im.width, im.height) >= 1080
    )
    cover_grid_path = edit_dir / f"cover-grid{tag}.jpg"
    if chosen_aspect == "9:16" and im.height > im.width:
        top = max(0, (im.height - im.width) // 2)
        im.crop((0, top, im.width, top + im.width)).resize((480, 480), Image.Resampling.LANCZOS).save(cover_grid_path, quality=92)
    else:
        im.resize((640, round(640 * im.height / im.width)), Image.Resampling.LANCZOS).save(cover_grid_path, quality=92)

    # 4. Extract decoded PCM & compute per-scene SNR + waveform correlation
    pcm = _ff(mp4, ["-map", "0:a:0", "-f", "f32le", "-acodec", "pcm_f32le", "pipe:1"]).stdout
    wave = np.frombuffer(pcm, np.float32).reshape(-1, 2)
    audio_dur = round(len(wave) / 48000.0, 4)

    qa_audio_dir = edit_dir / f"_qa_audio{tag}"
    qa_audio_dir.mkdir(exist_ok=True)
    clips: List[Tuple[str, float, float]] = [
        ("01_opening", 0.0, min(10.0, duration)),
        ("02_act2_specs", min(9.0, duration * 0.12), min(duration, max(12.0, duration * 0.30))),
        ("03_mid_details", duration * 0.45, min(duration, duration * 0.65)),
        ("04_closing", max(0.0, duration - 10.0), duration),
    ]
    for label, ss, to in clips:
        if to - ss >= 0.5:
            _ff(
                mp4,
                [
                    "-y",
                    "-ss",
                    f"{ss:.2f}",
                    "-to",
                    f"{to:.2f}",
                    "-map",
                    "0:a:0",
                    "-c:a",
                    "pcm_s16le",
                    str(qa_audio_dir / f"{label}.wav"),
                ],
            )

    ratios: List[float] = []
    correlations: List[float] = []
    for scene in scenes:
        rate, voice = wavfile.read(project_dir / "assets" / "voice" / f"{scene['id']}.wav")
        v = voice[:, 0].astype(np.float64) / 32768.0
        start = round(float(scene["vo_start"]) * rate)
        m = wave[start : start + len(v), 0].astype(np.float64)
        if len(m) == len(v) and np.dot(v, v) > 1e-12:
            a = np.dot(m, v) / np.dot(v, v)
            residual = m - a * v
            rms_v = np.sqrt(np.mean((a * v) ** 2))
            rms_r = np.sqrt(np.mean(residual ** 2))
            ratios.append(round(_db(rms_v / max(rms_r, 1e-12)), 1))
            correlations.append(round(float(np.corrcoef(v, m)[0, 1]), 4))

    # 5. Validate captions.srt & tempo compression
    srt_text = (project_dir / "captions.srt").read_text(encoding="utf-8")
    pairs = [(_srt_seconds(a), _srt_seconds(b)) for a, b in re.findall(r"([\d:,]+) --> ([\d:,]+)", srt_text)]
    srt_valid = bool(pairs) and all(0 <= a < b <= duration + 0.05 for a, b in pairs) and all(
        pairs[i][1] <= pairs[i + 1][0] + 0.001 for i in range(len(pairs) - 1)
    )

    tts_audit_path = edit_dir / "tts-audit.json"
    tts_warnings: List[str] = []
    if tts_audit_path.is_file():
        tts_audit = json.loads(tts_audit_path.read_text(encoding="utf-8"))
        tts_warnings = [f"{r['id']}: {w}" for r in tts_audit for w in r.get("warnings", [])]

    fast_scenes = [
        {"id": sc["id"], "speed": sc["speed"]}
        for sc in scenes
        if float(sc.get("speed", 1.1)) > 1.25
    ]

    storyboard_audit = audit_project_storyboard(project_dir)

    issues: List[str] = []
    if not fullhd_or_higher:
        issues.append(f"Resolution {video_w}x{video_h} is below FullHD minimum ({min_w}x{min_h})")
    if not aspect_valid:
        issues.append(f"Video aspect {video_w}x{video_h} does not match expected {chosen_aspect}")
    if decoded_frames != expected_frames:
        issues.append(f"Frame mismatch: decoded {decoded_frames} != expected {expected_frames}")
    if not cover_size_valid:
        if im.width < min_w or im.height < min_h or min(im.width, im.height) < 1080:
            issues.append(f"Cover size {im.width}x{im.height} is below FullHD minimum ({min_w}x{min_h})")
        else:
            issues.append(f"Cover size {list(im.size)} != video resolution {expected_cover_size}")
    if abs(audio_dur - duration) > 0.15:
        issues.append(f"Audio duration drift: {audio_dur}s vs {duration}s")
    if frame_detectors:
        issues.append(f"Frame/audio detectors triggered: {len(frame_detectors)}")
    if not srt_valid:
        issues.append("captions.srt timing/bounds invalid")
    if tts_warnings:
        issues.append(f"TTS warnings: {len(tts_warnings)}")
    if fast_scenes:
        issues.append(f"Fast scenes (>1.25x): {[f['id'] for f in fast_scenes]}")
    if scenes and (len(correlations) != len(scenes) or any(r < 0.90 for r in correlations)):
        issues.append(f"Audio correlation missing or low (<0.90): {correlations}")
    issues.extend(storyboard_audit["errors"])

    metrics = {
        "aspect": chosen_aspect,
        "mp4_path": str(mp4.relative_to(project_dir)),
        "cover_path": str(cover.relative_to(project_dir)),
        "video_sha256": _sha256(mp4),
        "cover_sha256": _sha256(cover),
        "streams": [s.strip() for s in log.splitlines() if "Stream #0" in s or "Duration:" in s][:4],
        "decode_result": "ok",
        "video_resolution": [video_w, video_h] if (video_w and video_h) else [],
        "fullhd_or_higher": fullhd_or_higher,
        "aspect_valid": aspect_valid,
        "expected_frames": expected_frames,
        "decoded_frames": decoded_frames,
        "frame_count_match": decoded_frames == expected_frames,
        "last_frame_seconds": round((decoded_frames - 1) / FPS, 3),
        "decoded_audio_seconds_with_AAC_padding": audio_dur,
        "cover_size": list(im.size),
        "cover_size_valid": cover_size_valid,
        "sample_timestamps": times,
        "frame_detectors": frame_detectors,
        "peak_dBFS": round(_db(float(np.max(np.abs(wave)))), 2),
        "voice_to_residual_dB": ratios,
        "voice_correlation_per_scene": correlations,
        "srt_count": len(pairs),
        "srt_bounds": [pairs[0][0], pairs[-1][1]] if pairs else [],
        "srt_valid": srt_valid,
        "tts_warnings": tts_warnings,
        "fast_scenes": fast_scenes,
        "unique_shots_used": storyboard_audit["unique_shots_used"],
        "admissions_coverage": storyboard_audit.get("admissions_coverage", {}),
        "preflight_warnings": storyboard_audit["warnings"],
        "auto_checks_passed": not bool(issues),
        "issues": issues,
    }
    metrics_path = edit_dir / f"qa-metrics{tag}.json"
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Qualify taiwan-uni-explorer final export")
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--aspect", choices=["9:16", "16:9", "all"], default=None)
    args = parser.parse_args()

    aspects = ["9:16", "16:9"] if args.aspect == "all" else [args.aspect]
    for asp in aspects:
        qualify_export(args.project, aspect=asp)


if __name__ == "__main__":
    main()
