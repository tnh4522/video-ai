"""Dual-voice (`VieNeu-TTS` + `edge-tts zh-TW`), 110 BPM acoustic classroom groove & chalk foley builder."""

from __future__ import annotations

import asyncio
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import edge_tts
import imageio_ffmpeg
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

from shared.taiwan_uni_explorer.render import RESOLUTION_SCALES
from shared.tts_vieneu import (
    DEFAULT_SR,
    audit_tts_pronunciation,
    postprocess_waveform,
    save_stereo_wav,
    synth_voice,
    time_stretch_atempo,
)

from .assets import audit_lesson_preflight

SR = DEFAULT_SR
WIPE_DUR = 0.55


async def synth_zhtw_clip(
    text: str,
    rate: str = "-4%",
    voice: str = "zh-TW-HsiaoChenNeural",
    cache_dir: Optional[Path] = None,
) -> np.ndarray:
    """Synthesize a 48 kHz Taiwan Mandarin clip via `edge-tts` with local WAV caching."""
    cache_path: Optional[Path] = None
    if cache_dir is not None:
        cache_dir.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha1(f"{voice}|{rate}|{text}".encode("utf-8")).hexdigest()[:16]
        cache_path = cache_dir / f"{digest}.wav"
        if cache_path.is_file():
            sr_c, pcm_c = wavfile.read(str(cache_path))
            if sr_c == SR:
                arr_c = pcm_c.astype(np.float32) / 32768.0
                if arr_c.ndim == 2:
                    arr_c = arr_c[:, 0]
                return arr_c

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory(prefix="zhtw_chalk_") as tmp:
        mp3_path = Path(tmp) / "clip.mp3"
        wav_path = Path(tmp) / "clip_48k.wav"
        comm = edge_tts.Communicate(text, voice=voice, rate=rate)
        await comm.save(str(mp3_path))
        subprocess.run(
            [ffmpeg_exe, "-y", "-i", str(mp3_path), "-ar", str(SR), "-ac", "1", str(wav_path)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        _, pcm = wavfile.read(str(wav_path))
        arr = pcm.astype(np.float32) / 32768.0
        out = postprocess_waveform(
            arr,
            sr=SR,
            trim_threshold=0.005,
            pad_sec=0.028,
            target_peak=0.77,
            fade_sec=0.012,
        )
        if cache_path is not None:
            pcm_i16 = (np.clip(out, -0.98, 0.98) * 32767.0).astype(np.int16)
            wavfile.write(str(cache_path), SR, pcm_i16)
        return out


def make_chalk_write(dur_s: float, seed: int = 10) -> np.ndarray:
    n = max(1, int(round(dur_s * SR)))
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, dur_s, n, endpoint=False, dtype=np.float32)
    noise = rng.standard_normal(n).astype(np.float32)
    sos = butter(3, [2300.0, 5400.0], btype="bandpass", fs=SR, output="sos")
    filtered = sosfilt(sos, noise).astype(np.float32)
    stroke_mod = 0.35 + 0.65 * np.abs(np.sin(2.0 * np.pi * 3.4 * t + 0.3)) ** 1.8
    tap_n = min(n, int(0.018 * SR))
    tap = np.zeros(n, dtype=np.float32)
    t_tap = np.linspace(0.0, tap_n / SR, tap_n, endpoint=False, dtype=np.float32)
    tap[:tap_n] = np.sin(2.0 * np.pi * 3100.0 * t_tap) * np.exp(-t_tap * 280.0) * 0.8
    sig = filtered * stroke_mod
    peak = float(np.max(np.abs(sig)))
    if peak > 1e-6:
        sig = sig * (0.115 / peak)
    out = sig + tap * 0.09
    fade = min(int(0.025 * SR), n // 4)
    if fade > 0:
        out[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
        out[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return out.astype(np.float32)


def make_eraser_wipe(dur_s: float = WIPE_DUR) -> np.ndarray:
    n = int(round(dur_s * SR))
    rng = np.random.default_rng(77)
    noise = rng.standard_normal(n).astype(np.float32)
    sos = butter(3, [580.0, 1850.0], btype="bandpass", fs=SR, output="sos")
    felt = sosfilt(sos, noise).astype(np.float32)
    t = np.linspace(0.0, dur_s, n, endpoint=False, dtype=np.float32)
    env = np.zeros(n, dtype=np.float32)
    for center in (0.10, 0.27, 0.44):
        env += np.exp(-((t - center) ** 2) / (2.0 * (0.055 ** 2)))
    sig = felt * env
    peak = float(np.max(np.abs(sig)))
    if peak > 1e-6:
        sig = sig * (0.165 / peak)
    return sig.astype(np.float32)


def make_chalk_zip() -> np.ndarray:
    dur = 0.20
    n = int(dur * SR)
    rng = np.random.default_rng(99)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float32)
    sos = butter(3, [2500.0, 5600.0], btype="bandpass", fs=SR, output="sos")
    fr = sosfilt(sos, rng.standard_normal(n).astype(np.float32)).astype(np.float32)
    env = np.sin(np.pi * (t / dur)) ** 0.8
    sig = fr * env
    peak = float(np.max(np.abs(sig)))
    if peak > 1e-6:
        sig = sig * (0.105 / peak)
    return sig.astype(np.float32)


def make_wood_tick() -> np.ndarray:
    dur = 0.085
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float32)
    sig = (
        np.sin(2.0 * np.pi * 820.0 * t) * np.exp(-t * 85.0)
        + 0.45 * np.sin(2.0 * np.pi * 1960.0 * t) * np.exp(-t * 170.0)
    ).astype(np.float32)
    peak = float(np.max(np.abs(sig)))
    if peak > 1e-6:
        sig = sig * (0.19 / peak)
    return sig


def make_quiz_chime_pop() -> np.ndarray:
    dur = 0.68
    n = int(dur * SR)
    buf = np.zeros(n, dtype=np.float32)
    for delay, freq, w in [(0.00, 1046.50, 0.72), (0.045, 1318.51, 0.82), (0.090, 1567.98, 1.00)]:
        s = int(delay * SR)
        m = n - s
        t = np.linspace(0.0, m / SR, m, endpoint=False, dtype=np.float32)
        att = 1.0 - np.exp(-t * 340.0)
        tone = (
            np.sin(2.0 * np.pi * freq * t) * np.exp(-t * 6.5)
            + 0.25 * np.sin(2.0 * np.pi * freq * 2.0 * t) * np.exp(-t * 13.0)
        )
        buf[s:] += (w * att * tone).astype(np.float32)
    pop_n = int(0.035 * SR)
    tp = np.linspace(0.0, 0.035, pop_n, endpoint=False, dtype=np.float32)
    buf[:pop_n] += (
        np.sin(2.0 * np.pi * (320.0 * np.exp(-tp * 40.0) + 110.0) * tp) * np.exp(-tp * 90.0) * 0.35
    ).astype(np.float32)
    peak = float(np.max(np.abs(buf)))
    if peak > 1e-6:
        buf = buf * (0.24 / peak)
    return buf


def make_acoustic_classroom_groove(total_dur: float, vo_envelope: np.ndarray, bpm: float = 108.0) -> np.ndarray:
    n = int(round(total_dur * SR))
    buf = np.zeros(n, dtype=np.float32)
    beat_s = 60.0 / bpm

    chords = [
        [261.63, 329.63, 392.00, 523.25],  # C
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 261.63, 329.63, 440.00],  # Fmaj7
        [196.00, 246.94, 293.66, 392.00],  # G
    ]
    pattern = [0, 2, 1, 3, 2, 3, 1, 2]
    eighth_s = beat_s * 0.5
    total_eighths = int(total_dur / eighth_s) + 2
    pluck_len = int(0.42 * SR)
    t_p = np.linspace(0.0, pluck_len / SR, pluck_len, endpoint=False, dtype=np.float32)
    att = 1.0 - np.exp(-t_p * 260.0)

    for step in range(total_eighths):
        t_pos = step * eighth_s
        s_idx = int(t_pos * SR)
        if s_idx >= n:
            break
        chord = chords[(step // 8) % len(chords)]
        note_f = chord[pattern[step % 8]]
        vel = 1.0 if (step % 4 == 0) else (0.72 if (step % 2 == 0) else 0.55)
        pluck = vel * att * (
            np.sin(2.0 * np.pi * note_f * t_p) * np.exp(-t_p * 7.5)
            + 0.30 * np.sin(2.0 * np.pi * (note_f * 2.0) * t_p) * np.exp(-t_p * 14.0)
            + 0.08 * np.sin(2.0 * np.pi * (note_f * 3.0) * t_p) * np.exp(-t_p * 24.0)
        )
        e_idx = min(n, s_idx + pluck_len)
        buf[s_idx:e_idx] += pluck[: e_idx - s_idx].astype(np.float32)

    sos_lp = butter(2, 3200.0, btype="lowpass", fs=SR, output="sos")
    buf = sosfilt(sos_lp, buf).astype(np.float32)
    peak = float(np.max(np.abs(buf)))
    if peak > 1e-6:
        buf /= peak

    gain_curve = 0.148 - 0.064 * vo_envelope
    buf *= gain_curve.astype(np.float32)

    fi = min(int(0.35 * SR), n // 4)
    fo = min(int(1.00 * SR), n // 3)
    if fi > 0:
        buf[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    if fo > 0:
        buf[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    return buf


def _add_mono(track: np.ndarray, clip: np.ndarray, start_s: float) -> float:
    s = max(0, int(round(start_s * SR)))
    if s >= len(track) or clip.size == 0:
        return start_s
    e = min(len(track), s + len(clip))
    track[s:e] += clip[: e - s]
    return e / SR


def _fmt_srt(sec: float) -> str:
    ms_all = max(0, int(round(sec * 1000)))
    hh = ms_all // 3_600_000
    rem = ms_all % 3_600_000
    mm = rem // 60_000
    rem %= 60_000
    ss = rem // 1000
    ms = rem % 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


async def _build_audio_async(
    project_dir: Path,
    voice: Optional[str] = None,
    zh_voice: Optional[str] = None,
    bpm: float = 108.0,
) -> Dict[str, Any]:
    edit_dir = project_dir / "edit"
    voice_dir = project_dir / "assets" / "voice"
    sfx_dir = project_dir / "assets" / "sfx"
    voice_dir.mkdir(parents=True, exist_ok=True)
    sfx_dir.mkdir(parents=True, exist_ok=True)

    lesson: Dict[str, Any] = json.loads((edit_dir / "lesson.json").read_text(encoding="utf-8"))
    preflight = audit_lesson_preflight(project_dir)
    if not preflight["passed"]:
        raise ValueError("Lesson preflight failed:\n  - " + "\n  - ".join(preflight["errors"]))

    duration = float(lesson["duration"])
    sequence: List[Dict[str, Any]] = [dict(it) for it in lesson["sequence"]]
    vi_voice = voice or lesson.get("voice") or "Hải Đăng"
    tw_voice = zh_voice or lesson.get("zh_voice") or "zh-TW-HsiaoChenNeural"

    # 1. IPA pronunciation audit for VI lines
    vi_items = [{"id": str(it["id"]), "vo": str(it["text"])} for it in sequence if it.get("type") == "vi"]
    tts_audit = audit_tts_pronunciation(vi_items)
    (edit_dir / "tts-audit.json").write_text(json.dumps(tts_audit, ensure_ascii=False, indent=2), encoding="utf-8")
    tts_warnings = [f"{r['id']}: {w}" for r in tts_audit for w in r.get("warnings", [])]
    if tts_warnings:
        print("[TTS WARNINGS]")
        for w in tts_warnings:
            print("  -", w)

    # 2. Synthesize VI and cached zh-TW voices
    raw_vi_wavs: Dict[str, np.ndarray] = {}
    zh_wavs: Dict[str, np.ndarray] = {}
    zh_cache_dir = voice_dir / "_cache"

    print(f"Synthesizing VieNeu-TTS ({vi_voice!r}) & edge-tts ({tw_voice!r})...")
    for item in sequence:
        if item["type"] == "vi":
            raw_vi_wavs[item["id"]] = synth_voice(
                item["text"],
                voice=vi_voice,
                template="learning/zh-tw-chalkboard-lesson",
                speed=1.0,
                target_sr=SR,
            )
        elif item["type"] == "zh":
            wav = await synth_zhtw_clip(
                item["text"],
                rate=str(item.get("rate") or "-4%"),
                voice=tw_voice,
                cache_dir=zh_cache_dir,
            )
            save_stereo_wav(voice_dir / f"{item['id']}.wav", wav, SR)
            zh_wavs[item["id"]] = wav

    # 3. Single-pass tempo solve for VI narration to hit exact `duration`
    fixed_dur = 0.0
    for item in sequence:
        t_type = item["type"]
        if t_type == "pause":
            fixed_dur += float(item.get("dur", 0.20))
        elif t_type == "wipe":
            fixed_dur += WIPE_DUR
        elif t_type == "countdown":
            fixed_dur += 3.0 * float(item.get("beat_dur", 0.72))
        elif t_type == "zh":
            fixed_dur += (len(zh_wavs[item["id"]]) / SR) + float(item.get("post_gap", 0.22))
        elif t_type == "vi":
            fixed_dur += float(item.get("post_gap", 0.20))

    raw_vi_dur = sum(len(w) / SR for w in raw_vi_wavs.values())
    avail_vi_dur = duration - fixed_dur
    if avail_vi_dur <= 10.0:
        raise RuntimeError(f"Fixed non-VI time ({fixed_dur:.2f}s) leaves insufficient VI budget ({avail_vi_dur:.2f}s)")

    target_vi_tempo = raw_vi_dur / avail_vi_dur
    applied_vi_tempo = float(np.clip(target_vi_tempo, 1.02, 1.32))
    print(
        f"Raw VI speech: {raw_vi_dur:.2f}s | Fixed ZH+pauses+wipes: {fixed_dur:.2f}s | "
        f"VI budget: {avail_vi_dur:.2f}s -> VI atempo = {applied_vi_tempo:.4f}x"
    )
    if applied_vi_tempo > 1.25:
        print(f"[TEMPO WARNING] Applied VI speed {applied_vi_tempo:.3f}x > 1.25x — trim VI lines or extend duration")

    vi_wavs: Dict[str, np.ndarray] = {}
    for vid, w in raw_vi_wavs.items():
        stretched = time_stretch_atempo(w, applied_vi_tempo, sr=SR, target_peak=0.75)
        vi_wavs[vid] = stretched
        save_stereo_wav(voice_dir / f"{vid}.wav", stretched, SR)

    actual_vi_dur = sum(len(w) / SR for w in vi_wavs.values())
    residual = duration - (actual_vi_dur + fixed_dur)
    if sequence:
        last_item = sequence[-1]
        if last_item["type"] == "pause":
            last_item["dur"] = max(0.20, float(last_item.get("dur", 0.20)) + residual)
        else:
            last_item["post_gap"] = max(0.25, float(last_item.get("post_gap", 0.25)) + residual)

    # 4. Synthesize tactile chalkboard SFX & arrange timeline
    eraser_wav = make_eraser_wipe(WIPE_DUR)
    zip_wav = make_chalk_zip()
    tick_wav = make_wood_tick()
    chime_wav = make_quiz_chime_pop()
    save_stereo_wav(sfx_dir / "eraser_wipe.wav", eraser_wav, SR)
    save_stereo_wav(sfx_dir / "chalk_zip.wav", zip_wav, SR)
    save_stereo_wav(sfx_dir / "wood_tick.wav", tick_wav, SR)
    save_stereo_wav(sfx_dir / "quiz_chime_pop.wav", chime_wav, SR)

    total_samples = int(round(duration * SR))
    vo_track = np.zeros(total_samples, dtype=np.float32)
    sfx_track = np.zeros(total_samples, dtype=np.float32)
    vo_active_mask = np.zeros(total_samples, dtype=np.float32)

    timeline_events: List[Dict[str, Any]] = []
    subtitles: List[Dict[str, Any]] = []
    sfx_cues: List[Dict[str, Any]] = []
    cursor = 0.0

    for idx, item in enumerate(sequence):
        t_type = item["type"]
        start_s = cursor

        if t_type == "pause":
            dur = float(item.get("dur", 0.20))
            cursor += dur
            timeline_events.append(
                {"type": "pause", "scene": item["scene"], "start": round(start_s, 3), "end": round(cursor, 3)}
            )
        elif t_type == "wipe":
            _add_mono(sfx_track, eraser_wav, start_s)
            cursor += WIPE_DUR
            timeline_events.append(
                {
                    "type": "wipe",
                    "id": item.get("id", f"wipe_{idx}"),
                    "from_scene": item["from_scene"],
                    "to_scene": item["to_scene"],
                    "start": round(start_s, 3),
                    "end": round(cursor, 3),
                }
            )
            sfx_cues.append(
                {"time": round(start_s, 3), "dur": WIPE_DUR, "sfx": "eraser_wipe.wav", "purpose": f"{item['from_scene']} -> {item['to_scene']}"}
            )
        elif t_type == "countdown":
            beat = float(item.get("beat_dur", 0.72))
            beats = []
            for b_i, num in enumerate((3, 2, 1)):
                bt = start_s + b_i * beat
                _add_mono(sfx_track, tick_wav, bt)
                beats.append({"num": num, "start": round(bt, 3), "end": round(bt + beat, 3)})
                sfx_cues.append({"time": round(bt, 3), "dur": 0.09, "sfx": "wood_tick.wav", "purpose": f"Countdown {num}"})
            cursor += 3.0 * beat
            timeline_events.append(
                {
                    "type": "countdown",
                    "id": item.get("id", f"cd_{idx}"),
                    "scene": item["scene"],
                    "start": round(start_s, 3),
                    "end": round(cursor, 3),
                    "beats": beats,
                }
            )
        elif t_type == "vi":
            w = vi_wavs[item["id"]]
            sp_end = _add_mono(vo_track, w, start_s)
            s_i, e_i = int(start_s * SR), min(total_samples, int(sp_end * SR))
            vo_active_mask[s_i:e_i] = 1.0

            if item.get("mark"):
                mark_t = start_s + min(0.32, (sp_end - start_s) * 0.25)
                _add_mono(sfx_track, zip_wav, mark_t)
                sfx_cues.append({"time": round(mark_t, 3), "dur": 0.20, "sfx": "chalk_zip.wav", "purpose": f"Note {item['mark']}"})

            sub_text = str(item.get("sub") or item["text"])
            subtitles.append(
                {
                    "id": item["id"],
                    "start": round(start_s, 3),
                    "end": round(min(duration, sp_end + 0.07), 3),
                    "text": sub_text,
                    "spoken": item["text"],
                }
            )
            cursor = sp_end + float(item.get("post_gap", 0.20))
            timeline_events.append(
                {
                    "type": "vi",
                    "id": item["id"],
                    "scene": item["scene"],
                    "start": round(start_s, 3),
                    "speech_end": round(sp_end, 3),
                    "end": round(cursor, 3),
                    "text": item["text"],
                    "sub": sub_text,
                    "mark": item.get("mark"),
                    "fast_mode": bool(item.get("fast_mode", False)),
                }
            )
        elif t_type == "zh":
            w = zh_wavs[item["id"]]
            sp_end = _add_mono(vo_track, w, start_s)
            s_i, e_i = int(start_s * SR), min(total_samples, int(sp_end * SR))
            vo_active_mask[s_i:e_i] = 1.0

            write_dur = max(0.55, sp_end - start_s + 0.10)
            if item.get("write_strokes"):
                cw = make_chalk_write(write_dur, seed=100 + idx)
                _add_mono(sfx_track, cw, max(0.0, start_s - 0.04))
                sfx_cues.append(
                    {"time": round(max(0.0, start_s - 0.04), 3), "dur": round(write_dur, 2), "sfx": "chalk_write", "purpose": f"Stroke {item.get('hanzi', item['text'])}"}
                )
            if item.get("pass") == "fast":
                _add_mono(sfx_track, zip_wav * 0.75, max(0.0, start_s - 0.03))
                sfx_cues.append({"time": round(max(0.0, start_s - 0.03), 3), "dur": 0.20, "sfx": "chalk_zip.wav", "purpose": f"Shadow hop row {item.get('row')}"})
            if item.get("quiz_reveal"):
                _add_mono(sfx_track, chime_wav, max(0.0, start_s - 0.05))
                sfx_cues.append({"time": round(max(0.0, start_s - 0.05), 3), "dur": 0.68, "sfx": "quiz_chime_pop.wav", "purpose": f"Quiz reveal {item.get('hanzi', '')}"})

            cursor = sp_end + float(item.get("post_gap", 0.22))
            timeline_events.append(
                {
                    "type": "zh",
                    "id": item["id"],
                    "scene": item["scene"],
                    "start": round(start_s, 3),
                    "speech_end": round(sp_end, 3),
                    "end": round(cursor, 3),
                    "text": item["text"],
                    "hanzi": item.get("hanzi", item["text"]),
                    "pinyin": item.get("pinyin", ""),
                    "rate": str(item.get("rate") or "-4%"),
                    "write_strokes": bool(item.get("write_strokes", False)),
                    "row": item.get("row"),
                    "pass": item.get("pass"),
                    "quiz_reveal": bool(item.get("quiz_reveal", False)),
                }
            )

    # 5. Duck classroom groove under speech & write stereo master
    win = int(0.12 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    vo_env = np.clip(np.convolve(vo_active_mask, kernel, mode="same") * 1.25, 0.0, 1.0)
    groove_track = make_acoustic_classroom_groove(duration, vo_env, bpm=bpm)
    save_stereo_wav(sfx_dir / "classroom_groove.wav", groove_track, SR)

    groove_r = np.roll(groove_track, int(0.0008 * SR))
    groove_r[: int(0.0008 * SR)] = 0.0
    sfx_r = np.roll(sfx_track, int(0.0004 * SR))
    sfx_r[: int(0.0004 * SR)] = 0.0

    left = vo_track + sfx_track + groove_track * 0.96
    right = vo_track + sfx_r * 0.98 + groove_r * 1.04
    stereo_mix = np.column_stack([left, right])
    peak = float(np.max(np.abs(stereo_mix)))
    if peak > 0.90:
        stereo_mix *= 0.90 / peak

    save_stereo_wav(edit_dir / "narration.wav", vo_track, SR)
    save_stereo_wav(project_dir / "assets" / "audio_master.wav", stereo_mix, SR)

    scene_bounds: Dict[str, List[float]] = {}
    for ev in timeline_events:
        sc = ev.get("scene")
        if sc:
            if sc not in scene_bounds:
                scene_bounds[sc] = [ev["start"], ev["end"]]
            else:
                scene_bounds[sc][0] = min(scene_bounds[sc][0], ev["start"])
                scene_bounds[sc][1] = max(scene_bounds[sc][1], ev["end"])

    res_key = str(lesson.get("resolution") or "fullhd").strip().lower()
    res_scale = RESOLUTION_SCALES.get(res_key, 1.0)
    timeline_payload = {
        "duration": duration,
        "aspect": lesson.get("aspect", "9:16"),
        "resolution_scale": res_scale,
        "sample_rate": SR,
        "applied_vi_speed": round(applied_vi_tempo, 4),
        "scenes": {k: {"start": round(v[0], 3), "end": round(v[1], 3)} for k, v in scene_bounds.items()},
        "events": timeline_events,
        "subtitles": subtitles,
        "sfx_cues": sfx_cues,
    }
    encoded = json.dumps(timeline_payload, indent=2, ensure_ascii=False)
    (edit_dir / "audio-timing.json").write_text(encoded, encoding="utf-8")
    (edit_dir / "timing-data.js").write_text("window.TIMING_DATA = " + encoded + ";\n", encoding="utf-8")

    srt_lines = [
        f"{i}\n{_fmt_srt(sb['start'])} --> {_fmt_srt(sb['end'])}\n{sb['text']}\n"
        for i, sb in enumerate(subtitles, 1)
    ]
    (project_dir / "captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    return {
        "duration": duration,
        "applied_vi_speed": round(applied_vi_tempo, 4),
        "tts_warnings": tts_warnings,
        "events": len(timeline_events),
        "subtitles": len(subtitles),
        "master_wav": str(project_dir / "assets" / "audio_master.wav"),
    }


def build_project_audio(
    project_dir: Union[str, Path],
    voice: Optional[str] = None,
    zh_voice: Optional[str] = None,
    bpm: float = 108.0,
) -> Dict[str, Any]:
    """Build 48 kHz dual-TTS mix, chalk foley, SRT, and timing JSON for `zh-tw-chalkboard-lesson`."""
    return asyncio.run(_build_audio_async(Path(project_dir), voice=voice, zh_voice=zh_voice, bpm=bpm))
