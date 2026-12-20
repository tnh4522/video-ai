"""Automated FFmpeg decode, FullHD+ gate, frame contact sheet, cover crop & audio QA for chalkboard lessons."""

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

from shared.taiwan_uni_explorer.render import ASPECT_DIMS

from .assets import audit_lesson_preflight

FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30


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
    """Decode final MP4 end-to-end, verify FullHD+, Traditional characters, cover grid, audio & SRT."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    exports_dir = project_dir / "exports"

    lesson_path = edit_dir / "lesson.json"
    lesson: Dict[str, Any] = json.loads(lesson_path.read_text(encoding="utf-8")) if lesson_path.is_file() else {}
    timing: Dict[str, Any] = json.loads((edit_dir / "audio-timing.json").read_text(encoding="utf-8"))

    primary_aspect = str(lesson.get("aspect") or timing.get("aspect") or "9:16")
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

    duration = float(timing["duration"])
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
            "blackdetect=d=0.25:pic_th=0.98,freezedetect=n=-64dB:d=2.8",
            "-af",
            "silencedetect=noise=-58dB:d=2.0",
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

    # 2. Extract decoded sample frames into a 6x3 contact sheet
    scenes_map: Dict[str, Dict[str, float]] = timing.get("scenes") or {}
    times = [round(max(float(b["start"]) + 0.1, float(b["end"]) - 0.35), 2) for b in scenes_map.values()]
    if not times:
        times = [round(duration * (k + 0.5) / 10.0, 2) for k in range(10)]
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

    # 3. Inspect cover dimensions & 1:1 grid crop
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

    # 4. Extract decoded PCM, export 4 listening excerpts & correlate with narration track
    pcm = _ff(mp4, ["-map", "0:a:0", "-f", "f32le", "-acodec", "pcm_f32le", "pipe:1"]).stdout
    wave = np.frombuffer(pcm, np.float32).reshape(-1, 2)
    audio_dur = round(len(wave) / 48000.0, 4)

    qa_audio_dir = edit_dir / f"_qa_audio{tag}"
    qa_audio_dir.mkdir(exist_ok=True)
    clips: List[Tuple[str, float, float]] = [
        ("01_hook", 0.0, min(12.0, duration)),
        ("02_phrases", duration * 0.25, min(duration, duration * 0.48)),
        ("03_shadowing", duration * 0.58, min(duration, duration * 0.80)),
        ("04_quiz_cta", max(0.0, duration - 12.0), duration),
    ]
    for label, ss, to in clips:
        if to - ss >= 0.5:
            _ff(
                mp4,
                ["-y", "-ss", f"{ss:.2f}", "-to", f"{to:.2f}", "-map", "0:a:0", "-c:a", "pcm_s16le", str(qa_audio_dir / f"{label}.wav")],
            )

    voice_corr = None
    voice_snr_db = None
    narr_path = edit_dir / "narration.wav"
    if narr_path.is_file():
        _, narr_pcm = wavfile.read(narr_path)
        narr = narr_pcm[:, 0].astype(np.float64) / 32768.0
        n_common = min(len(narr), len(wave))
        if n_common > 100 and np.dot(narr[:n_common], narr[:n_common]) > 1e-12:
            v = narr[:n_common]
            m = wave[:n_common, 0].astype(np.float64)
            voice_corr = round(float(np.corrcoef(v, m)[0, 1]), 4)
            a = np.dot(m, v) / np.dot(v, v)
            res = m - a * v
            active = np.abs(v) > 0.02
            if np.any(active):
                rms_v = float(np.sqrt(np.mean((a * v[active]) ** 2)))
                rms_r = float(np.sqrt(np.mean(res[active] ** 2)))
                voice_snr_db = round(_db(rms_v / max(rms_r, 1e-12)), 1)

    # 5. Validate captions.srt, TTS warnings, VI tempo, FullHD+, and Traditional Chinese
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

    vi_speed = float(timing.get("applied_vi_speed") or 1.10)
    preflight = audit_lesson_preflight(project_dir) if lesson else {"passed": True, "errors": [], "warnings": [], "cjk_count": 0}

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
    if vi_speed > 1.25:
        issues.append(f"Applied VI speech tempo {vi_speed:.3f}x > 1.25x")
    if voice_corr is not None and voice_corr < 0.88:
        issues.append(f"Narration correlation low: {voice_corr}")
    issues.extend(preflight.get("errors", []))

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
        "applied_vi_speed": vi_speed,
        "voice_to_residual_dB": voice_snr_db,
        "narration_correlation": voice_corr,
        "srt_count": len(pairs),
        "srt_bounds": [pairs[0][0], pairs[-1][1]] if pairs else [],
        "srt_valid": srt_valid,
        "tts_warnings": tts_warnings,
        "cjk_count": preflight.get("cjk_count", 0),
        "preflight_warnings": preflight.get("warnings", []),
        "auto_checks_passed": not bool(issues),
        "issues": issues,
    }
    metrics_path = edit_dir / f"qa-metrics{tag}.json"
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Qualify zh-tw-chalkboard-lesson final export")
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--aspect", choices=["9:16", "16:9", "all"], default=None)
    args = parser.parse_args()

    aspects = ["9:16", "16:9"] if args.aspect == "all" else [args.aspect]
    for asp in aspects:
        qualify_export(args.project, aspect=asp)


if __name__ == "__main__":
    main()
