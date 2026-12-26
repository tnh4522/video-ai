"""Self-contained 48 kHz VieNeu-TTS narration + 104 BPM acoustic editorial underscore."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Union

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

from .assets import audit_project_storyboard
from shared.tts_vieneu import (
    DEFAULT_SPEED,
    DEFAULT_SR,
    audit_tts_pronunciation,
    build_scene_voices,
    export_srt,
    save_stereo_wav,
)


def _pluck(note: int, duration: float, gain: float, sr: int = DEFAULT_SR, decay: float = 3.8) -> np.ndarray:
    t = np.arange(round(duration * sr)) / sr
    freq = 440.0 * (2.0 ** ((note - 69) / 12.0))
    wave = sum(
        np.sin(2.0 * np.pi * freq * t * h) * np.exp(-(decay + h * 0.65) * t) / (h ** 1.55)
        for h in (1, 2, 3, 4)
    )
    env = np.minimum(t / 0.010, 1.0) * np.minimum((duration - t) / 0.06, 1.0)
    return (gain * wave * env).astype(np.float32)


def _pin_pop(duration: float = 0.095, gain: float = 0.055, sr: int = DEFAULT_SR) -> np.ndarray:
    """Soft woody map-pin drop pop (exponential pitch glide)."""
    t = np.arange(round(duration * sr)) / sr
    f_t = 290.0 + 420.0 * np.exp(-38.0 * t)
    phase = 2.0 * np.pi * np.cumsum(f_t) / sr
    wave = np.sin(phase) * np.exp(-30.0 * t)
    env = np.minimum(t / 0.005, 1.0) * np.minimum((duration - t) / 0.02, 1.0)
    return (gain * wave * env).astype(np.float32)


def _add_stereo(track: np.ndarray, at_sec: float, wave: np.ndarray, sr: int = DEFAULT_SR, pan: float = 0.0) -> None:
    first = round(at_sec * sr)
    if first < 0 or first >= len(track):
        return
    count = min(len(wave), len(track) - first)
    if count > 0:
        track[first : first + count] += wave[:count, None] * np.array([1.0 - pan, 1.0 + pan], dtype=np.float32)


def synthesize_underscore(
    duration: float,
    chime_times: Sequence[float] = (),
    sweep_times: Sequence[float] = (),
    accent_times: Sequence[float] = (),
    pop_times: Sequence[float] = (),
    tick_times: Sequence[float] = (),
    seed: int = 2026,
    sr: int = DEFAULT_SR,
) -> tuple[np.ndarray, np.ndarray]:
    """Synthesize the 104 BPM warm acoustic guitar/marimba underscore and organic SFX track."""
    n = int(round(duration * sr))
    music = np.zeros((n, 2), dtype=np.float32)
    fx = np.zeros((n, 2), dtype=np.float32)
    rng = np.random.default_rng(seed)

    beat = 60.0 / 104.0
    chords = [
        (50, 57, 62, 66, 69),  # D major
        (47, 54, 59, 62, 66),  # Bm7
        (43, 55, 59, 62, 66),  # Gmaj7
        (45, 57, 61, 64, 69),  # A
    ]
    steps = int(duration / (beat / 2.0)) + 1
    pattern = [0, 2, 1, 3, 4, 2, 1, 3]
    for i in range(steps):
        at = i * beat / 2.0
        chord = chords[(i // 16) % 4]
        key = chord[pattern[i % 8]]
        gain = 0.084 if i % 4 == 0 else 0.052
        _add_stereo(music, at, _pluck(key, 1.15, gain, sr=sr), sr=sr, pan=0.17 * ((-1) ** i))
        if i % 8 == 0:
            _add_stereo(music, at, _pluck(chord[0] - 12, 1.4, 0.045, sr=sr, decay=2.8), sr=sr, pan=0.0)
        if i % 4 == 2:
            t = np.arange(int(0.085 * sr)) / sr
            noise = np.diff(rng.normal(size=len(t) + 1)) * np.exp(-57.0 * t) * np.minimum(t / 0.012, 1.0)
            _add_stereo(music, at, (noise * 0.012).astype(np.float32), sr=sr, pan=-0.20)

    # Warm closing D-major resolving triad near the end
    if duration > 3.0:
        end_t = max(0.0, duration - 1.35)
        for idx_n, note in enumerate((62, 66, 69)):
            _add_stereo(music, end_t + idx_n * 0.045, _pluck(note, 1.3, 0.042, sr=sr, decay=2.2), sr=sr, pan=(idx_n - 1) * 0.14)

    accent_set = {round(t, 2) for t in accent_times}
    for t0 in chime_times:
        note = 81 if round(t0, 2) in accent_set else 74
        _add_stereo(fx, t0, _pluck(note, 0.34, 0.056, sr=sr, decay=9.5), sr=sr, pan=0.08)

    for t0 in sweep_times:
        t = np.arange(int(0.22 * sr)) / sr
        sweep = np.diff(rng.normal(size=len(t) + 1)) * (np.sin(np.pi * t / 0.22) ** 2) * 0.0085
        _add_stereo(fx, t0, sweep.astype(np.float32), sr=sr, pan=0.14)

    for t0 in pop_times:
        _add_stereo(fx, t0, _pin_pop(0.095, 0.048, sr=sr), sr=sr, pan=-0.06)

    for idx_k, t0 in enumerate(tick_times):
        _add_stereo(fx, t0, _pluck(79 + idx_k * 2, 0.14, 0.028, sr=sr, decay=18.0), sr=sr, pan=0.04 * ((-1) ** idx_k))

    return music, fx


def build_project_audio(
    project_dir: Union[str, Path],
    voice: Optional[str] = None,
    speed: Union[float, str] = DEFAULT_SPEED,
    seed: Optional[int] = None,
    lead_in_sec: float = 0.08,
    default_tail_pad: float = 0.16,
    last_scene_tail_pad: float = 0.50,
) -> Dict[str, Any]:
    """Build 48 kHz VieNeu-TTS narration, IPA pronunciation audit, underscore, SRT & timing JS."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    scenes: List[Dict[str, Any]] = json.loads((edit_dir / "scenes.json").read_text(encoding="utf-8"))

    cfg_path = edit_dir / "config.json"
    cfg: Dict[str, Any] = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
    duration = float(cfg.get("duration") or scenes[-1]["end"])
    chosen_voice = voice or cfg.get("voice") or "Hải Đăng"
    chosen_speed = cfg.get("speed") if voice is None and speed == DEFAULT_SPEED and "speed" in cfg else speed
    chosen_seed = int(seed if seed is not None else cfg.get("founded") or 2026)

    # 1. Pre-flight storyboard checks & English/acronym IPA audit
    preflight = audit_project_storyboard(project_dir)
    for w in preflight["warnings"]:
        print(f"[PREFLIGHT WARNING] {w}")
    for err in preflight["errors"]:
        print(f"[PREFLIGHT ERROR] {err}")

    tts_audit = audit_tts_pronunciation(scenes)
    (edit_dir / "tts-audit.json").write_text(
        json.dumps(tts_audit, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    warnings = [f"{row['id']}: {w}" for row in tts_audit for w in row["warnings"]]
    if warnings:
        print("[TTS WARNINGS]")
        for w in warnings:
            print("  -", w)

    # 2. Synthesize 48 kHz narration
    voice_track, records = build_scene_voices(
        scenes=scenes,
        voice_dir=project_dir / "assets" / "voice",
        total_duration=duration,
        voice=chosen_voice,
        template="creative/taiwan-uni-explorer",
        speed=chosen_speed,
        sr=DEFAULT_SR,
        lead_in_sec=lead_in_sec,
        default_tail_pad=default_tail_pad,
        last_scene_tail_pad=last_scene_tail_pad,
    )
    export_srt(records, project_dir / "captions.srt")

    # 3. Export timing JSON & JS
    res_map = {"fullhd": 1.0, "fhd": 1.0, "1080p": 1.0, "2k": 4.0 / 3.0, "qhd": 4.0 / 3.0, "1440p": 4.0 / 3.0, "4k": 2.0, "uhd": 2.0, "2160p": 2.0}
    res_scale = res_map.get(str(cfg.get("resolution") or "fullhd").strip().lower(), 1.0)
    merged_scenes = [{**sc, **rec} for sc, rec in zip(scenes, records)]
    timing_payload = {
        "duration": duration,
        "aspect": cfg.get("aspect", "9:16"),
        "resolution_scale": res_scale,
        "scenes": merged_scenes,
    }
    encoded = json.dumps(timing_payload, ensure_ascii=False, indent=2)
    (edit_dir / "audio-timing.json").write_text(encoded, encoding="utf-8")
    (edit_dir / "timing-data.js").write_text(f"window.TIMING_DATA = {encoded};\n", encoding="utf-8")

    # 4. Automatic chime, page-turn sweep, pin-pop & spec-cascade SFX cues
    chime_times: List[float] = []
    sweep_times: List[float] = []
    accent_times: List[float] = []
    pop_times: List[float] = [0.28] if scenes else []
    tick_times: List[float] = []

    spec_scene = next((sc for sc in scenes if sc.get("mode") == "spec" or sc.get("act") == 1), None)
    if spec_scene is not None:
        s0 = float(spec_scene["start"])
        tick_times.extend([s0 + k * 0.11 for k in range(4)])

    prev_act = scenes[0].get("act", 0) if scenes else 0
    for idx, sc in enumerate(scenes):
        if idx == 0:
            continue
        t0 = float(sc["start"])
        act = sc.get("act")
        mode = sc.get("mode", "")
        if act is not None and act != prev_act:
            sweep_times.append(t0)
            chime_times.append(t0)
            accent_times.append(t0)
            prev_act = act
        elif mode in ("spec", "split_cards", "cost_chart", "scholarship_tiers", "admissions_board", "verdict_matrix", "closing") or sc.get("sfx") == "chime":
            chime_times.append(t0)
            if mode in ("scholarship_tiers", "admissions_board", "verdict_matrix", "closing"):
                accent_times.append(t0)
        elif idx % 2 == 1:
            chime_times.append(t0)

    music, fx = synthesize_underscore(
        duration=duration,
        chime_times=chime_times,
        sweep_times=sweep_times,
        accent_times=accent_times,
        pop_times=pop_times,
        tick_times=tick_times,
        seed=chosen_seed,
        sr=DEFAULT_SR,
    )

    # 5. Sidechain-style ducking under voice & clean master limiting
    n = len(voice_track)
    hop = 480
    trimmed_len = (n // hop) * hop
    if trimmed_len > 0:
        env = np.max(np.abs(voice_track[:trimmed_len, 0].reshape(-1, hop)), axis=1)
        duck = gaussian_filter1d(maximum_filter1d((env > 0.015).astype(float), size=25), 4)
        axis = np.arange(n)
        gain = 1.0 - 0.65 * np.interp(axis, np.arange(len(duck)) * hop, duck)
    else:
        axis = np.arange(n)
        gain = np.ones(n, dtype=np.float64)
    fade = np.minimum(1.0, (n - axis) / (DEFAULT_SR * 1.0)) * np.minimum(1.0, axis / (DEFAULT_SR * 0.18))
    mix = voice_track * 0.83 + ((music * gain[:, None]) + fx) * fade[:, None]
    peak = float(np.max(np.abs(mix)))
    if peak > 1e-6:
        mix = mix * (0.88 / peak)
    save_stereo_wav(project_dir / "assets" / "audio_master.wav", mix, sr=DEFAULT_SR)

    fast_scenes = []
    for r in records:
        slot = r["scene_end"] - r["scene_start"]
        print(f"{r['id']}: slot={slot:.2f}s | vo_dur={r['vo_duration']:.3f}s | speed={r['speed']:.3f}x")
        if r["speed"] > 1.25:
            fast_scenes.append((r["id"], r["speed"]))
    if fast_scenes:
        print("[TEMPO WARNING] Tight slots required >1.25x compression:", fast_scenes)

    return {
        "duration": duration,
        "scenes": len(records),
        "tts_warnings": warnings,
        "fast_scenes": fast_scenes,
        "master_wav": str(project_dir / "assets" / "audio_master.wav"),
    }
