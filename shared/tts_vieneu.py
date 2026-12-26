"""Shared VieNeu-TTS (v3 Turbo 48 kHz) integration for d:\\video-ai projects.

Provides offline, native 48 kHz Vietnamese (and bilingual EN-VI) narration using
only VieNeu-TTS built-in preset voices — no network calls or MP3 re-encoding.

Typical usage inside ``contents/<project>/edit/build_audio.py``::

    import sys
    from pathlib import Path
    sys.path.insert(0, r"d:\\video-ai")

    from shared.tts_vieneu import build_scene_voices, export_srt, save_stereo_wav

    PROJECT_DIR = Path(r"d:\\video-ai\\contents\\<project-slug>")

    narration_track, timing_records = build_scene_voices(
        scenes=SCENES,
        voice_dir=VOICE_DIR,
        total_duration=TOTAL_DURATION,
        voice="Thiện Minh",  # or template="creative/heritage-explainer"
        speed=1.10,          # default reading speed (1.10x; also accepts "+10%", "0.95x")
    )
    export_srt(timing_records, PROJECT_DIR / "captions.srt")
"""

from __future__ import annotations

import argparse
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple, Union

import imageio_ffmpeg
import numpy as np
from scipy.io import wavfile

DEFAULT_SR = 48_000
DEFAULT_SPEED = 1.10

# Recommended built-in preset voices per /gen-video template
TEMPLATE_DEFAULT_VOICES: Dict[str, str] = {
    "creative/free-style-sfx": "Hải Đăng",       # Nam · Bắc · Phong cách tự nhiên
    "creative/geo-map-explainer": "Hải Đăng",    # Nam · Bắc · Tự nhiên, nhịp phóng sự bản đồ
    "geo-map-explainer": "Hải Đăng",
    "map-explainer": "Hải Đăng",
    "creative/map-anthem-30s": "Thiện Minh",      # Nam · Bắc · Truyền cảm (dùng khi fallback TTS nhịp thơ cho bản đồ 30s)
    "map-anthem-30s": "Thiện Minh",
    "country-in-30s": "Thiện Minh",
    "in-30-seconds": "Thiện Minh",
    "musical-map": "Thiện Minh",
    "ban-do-am-nhac": "Thiện Minh",
    "creative/taiwan-uni-explorer": "Hải Đăng",   # Nam · Bắc · Tự nhiên, rõ ràng cho review du học Đài Loan
    "taiwan-uni-explorer": "Hải Đăng",
    "dai-hoc-dai-loan": "Hải Đăng",
    "taiwan-university": "Hải Đăng",
    "du-hoc-dai-loan": "Hải Đăng",
    "creative/heritage-explainer": "Thiện Minh",  # Nam · Bắc · Phong cách kể chuyện
    "heritage-explainer": "Thiện Minh",
    "historical-explainer": "Thiện Minh",
    "cultural/heritage-explainer": "Thiện Minh",
    "learning/zh-tw-vocab-quiz": "Hải Đăng",      # Nam · Bắc · Rõ ràng cho nghĩa tiếng Việt đầu thẻ đố từ
    "creative/zh-tw-vocab-quiz": "Hải Đăng",
    "zh-tw-vocab-quiz": "Hải Đăng",
    "tieng-trung-phon-the": "Hải Đăng",
    "tocfl-vocab": "Hải Đăng",
    "learning/zh-tw-chalkboard-lesson": "Hải Đăng",  # Nam · Bắc · Giọng giảng gần gũi cho lớp học bảng phấn
    "creative/zh-tw-chalkboard-lesson": "Hải Đăng",
    "zh-tw-chalkboard-lesson": "Hải Đăng",
    "chalkboard-lesson": "Hải Đăng",
    "bang-phan-tieng-trung": "Hải Đăng",
    "lop-hoc-bang-phan": "Hải Đăng",
    "cinematic": "Thiền Tâm Đức",                 # Nam · Bắc · Phong cách kể chuyện trầm ấm
    "explainer": "Hải Đăng",
    "news": "Mai Anh",                            # Nữ · Bắc · Phong cách tin tức
}

# Descriptive keyword -> preset voice fallback mapping for natural CLI `--voice` hints
VOICE_HINT_MAP: List[Tuple[Tuple[str, ...], str]] = [
    (("nữ miền nam", "female south", "thùy dung"), "Thùy Dung"),
    (("nữ kể chuyện miền nam", "thục đoan"), "Thục Đoan"),
    (("nam miền nam kể chuyện", "thái sơn"), "Thái Sơn"),
    (("nam miền nam tin tức", "minh triết"), "Minh Triết"),
    (("nam miền nam", "male south"), "Adam"),
    (("nam miền trung", "quang sơn"), "Quang Sơn"),
    (("nữ miền trung", "ngọc trân"), "Ngọc Trân"),
    (("nữ kể chuyện", "ngọc linh"), "Ngọc Linh"),
    (("nữ tin tức", "mai anh"), "Mai Anh"),
    (("nữ", "female", "trúc ly"), "Trúc Ly"),
    (("kể chuyện", "lịch sử", "trầm ấm", "heritage", "storytelling", "thiện minh"), "Thiện Minh"),
    (("tin tức", "thời sự", "news", "minh đức"), "Minh Đức"),
    (("tự nhiên", "nam", "male", "default", "hải đăng"), "Hải Đăng"),
]

_ENGINE_CACHE: Dict[Tuple[str, str], Any] = {}


def get_engine(mode: str = "v3turbo", precision: str = "fp32", **kwargs: Any):
    """Return a cached VieNeu-TTS engine instance (singleton per mode/precision)."""
    key = (mode, precision)
    if key not in _ENGINE_CACHE:
        from vieneu import Vieneu

        _ENGINE_CACHE[key] = Vieneu(mode=mode, precision=precision, **kwargs)
    return _ENGINE_CACHE[key]


def list_voices(mode: str = "v3turbo") -> List[Dict[str, Any]]:
    """Return metadata for all built-in preset voices on the engine."""
    tts = get_engine(mode=mode)
    out: List[Dict[str, Any]] = []
    for label, voice_id in tts.list_preset_voices():
        info = tts.get_preset_voice(voice_id)
        out.append(
            {
                "id": voice_id,
                "label": label,
                "gender": info.get("gender", ""),
                "description": info.get("description", ""),
                "featured": info.get("featured"),
            }
        )
    return out


def resolve_preset_voice(
    voice: Optional[str] = None,
    template: Optional[str] = None,
    mode: str = "v3turbo",
) -> str:
    """Resolve an exact preset name, alias, natural voice hint, or template default."""
    tts = get_engine(mode=mode)

    if voice and str(voice).strip():
        raw = str(voice).strip()
        # 1. Exact preset name or registered alias in VieNeu
        resolved = tts.resolve_voice_name(raw)
        if resolved:
            return resolved
        # 2. Case-insensitive match against preset names
        lowered = raw.lower()
        for _, vid in tts.list_preset_voices():
            if vid.lower() == lowered:
                return vid
        # 3. Natural-language hint matching (e.g. "nữ kể chuyện", "nam miền Nam")
        for keywords, target_voice in VOICE_HINT_MAP:
            if any(kw in lowered for kw in keywords):
                checked = tts.resolve_voice_name(target_voice)
                if checked:
                    return checked

    if template and template in TEMPLATE_DEFAULT_VOICES:
        candidate = tts.resolve_voice_name(TEMPLATE_DEFAULT_VOICES[template])
        if candidate:
            return candidate

    return tts.resolve_voice_name("Hải Đăng") or tts.list_preset_voices()[0][1]


def save_stereo_wav(path: Union[str, Path], data: np.ndarray, sr: int = DEFAULT_SR) -> Path:
    """Save a mono (N,) or stereo (N, 2) float32 array [-1, 1] as 16-bit stereo WAV."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    arr = np.asarray(data, dtype=np.float32)
    if arr.ndim == 1:
        arr = np.column_stack([arr, arr])
    clipped = np.clip(arr, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    wavfile.write(str(out_path), sr, pcm)
    return out_path


def postprocess_waveform(
    wav: np.ndarray,
    sr: int = DEFAULT_SR,
    trim_threshold: float = 0.004,
    pad_sec: float = 0.035,
    target_peak: float = 0.73,
    fade_sec: float = 0.012,
) -> np.ndarray:
    """Trim leading/trailing silence, normalize peak, and apply micro-fades."""
    arr = np.asarray(wav, dtype=np.float32).reshape(-1)
    if arr.size == 0:
        return arr

    idx = np.where(np.abs(arr) > trim_threshold)[0]
    if len(idx) > 0:
        pad = int(pad_sec * sr)
        s_idx = max(0, int(idx[0]) - pad)
        e_idx = min(len(arr), int(idx[-1]) + pad)
        arr = arr[s_idx:e_idx].copy()

    peak = float(np.max(np.abs(arr))) if arr.size else 0.0
    if peak > 1e-4 and target_peak > 0:
        arr = arr * (target_peak / peak)

    fade_n = min(int(fade_sec * sr), len(arr) // 4)
    if fade_n > 0:
        arr[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        arr[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)

    return arr


def parse_speed(
    speed: Optional[Union[float, int, str]] = None,
    default: float = DEFAULT_SPEED,
) -> float:
    """Parse speed multiplier from float/int or string ('1.10', '1.10x', '+10%', '-5%', '110%')."""
    if speed is None:
        val = float(default)
    elif isinstance(speed, (int, float)):
        val = float(speed)
    else:
        s = str(speed).strip().lower()
        if not s:
            val = float(default)
        elif s.endswith("%"):
            num = float(s[:-1].strip())
            if s.startswith(("+", "-")):
                val = 1.0 + (num / 100.0)
            else:
                val = num / 100.0
        else:
            if s.endswith("x"):
                s = s[:-1].strip()
            val = float(s)

    if val <= 0:
        raise ValueError(f"Invalid speaking speed: {speed!r} (must be > 0)")
    return float(np.clip(val, 0.25, 4.0))


def time_stretch_atempo(
    wav: np.ndarray,
    atempo: float,
    sr: int = DEFAULT_SR,
    target_peak: float = 0.73,
) -> np.ndarray:
    """Apply pitch-preserving FFmpeg `atempo` (supports both < 1.0 slow-down and > 1.0 speed-up)."""
    if abs(atempo - 1.0) <= 0.005 or wav.size == 0:
        return wav

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    # Chain atempo filters if outside [0.5, 2.0] (FFmpeg supports 0.5..2.0 per stage)
    factors: List[float] = []
    rem = float(atempo)
    while rem > 2.0:
        factors.append(2.0)
        rem /= 2.0
    while rem < 0.5:
        factors.append(0.5)
        rem /= 0.5
    factors.append(float(np.clip(rem, 0.5, 2.0)))
    af_chain = ",".join(f"atempo={f:.4f}" for f in factors)

    with tempfile.TemporaryDirectory(prefix="vieneu_tempo_") as tmpdir:
        in_wav = Path(tmpdir) / "in.wav"
        out_wav = Path(tmpdir) / "out.wav"
        pcm_in = (np.clip(wav, -0.98, 0.98) * 32767.0).astype(np.int16)
        wavfile.write(str(in_wav), sr, pcm_in)

        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-i",
                str(in_wav),
                "-af",
                af_chain,
                "-ar",
                str(sr),
                "-ac",
                "1",
                str(out_wav),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        _, data = wavfile.read(str(out_wav))
        stretched = data.astype(np.float32) / 32768.0
        return postprocess_waveform(stretched, sr=sr, target_peak=target_peak)


# ---------------------------------------------------------------------------
# Automatic English Loanword & Acronym Pre-Normalizer for VieNeu-TTS
# ---------------------------------------------------------------------------
# VieNeu-TTS's Vietnamese text normalizer (`sea_g2p.Normalizer(lang="vi")`) expands
# un-whitelisted ALL-CAPS ASCII words like `LINE`, `APP`, `GAME`, `QUIZ`, `LIVE`,
# `CODE` into Vietnamese alphabet letter names ("lờ i nờ e", "a phê phê", ...),
# whereas wrapping them in `<en>line</en>` bypasses Vietnamese letter spelling and
# routes directly to `sea_g2p`'s built-in English CMU/neural G2P (`/laɪn/`).

_PRESERVED_SPAN_RE = re.compile(r"(<en>.*?</en>|\[[^\]]+\]|<\|emotion_\d+\|>)", re.IGNORECASE | re.DOTALL)

# Preceding Vietnamese ordinal/historical words before Roman numerals (e.g. "thế kỷ XIX")
_ROMAN_CONTEXT_RE = re.compile(
    r"\b(thế\s+kỷ|thập\s+niên|thiên\s+niên\s+kỷ|chương|phần|tập|mục|quyển|loại|cấp|bậc|hạng|"
    r"quận|vành\s+đai|vua|đời|triều|thứ|lần|giai\s+đoạn|thời\s+kỳ|thế\s+chiến)\s+"
    r"(I{2,3}|IV|VI{0,3}|IX|XI{0,3}|XIV|XV|XVI{0,3}|XIX|XX|XXI|XXII)\b",
    re.IGNORECASE,
)

# Pure ASCII uppercase tokens (2+ letters, bounded by non-word / non-Vietnamese letters)
_UPPER_ASCII_TOKEN_RE = re.compile(r"(?<![A-Za-zÀ-ỹĐđ])([A-Z]{2,})(?![A-Za-zÀ-ỹĐđ])")

# Vietnamese state/administrative abbreviations handled natively by sea_g2p Vietnamese normalizer
_VN_ABBREVIATIONS: Set[str] = {
    "TP", "HCM", "HN", "UBND", "HĐND", "TNHH", "TW", "VN", "VTV", "VOV", "TTXVN",
    "THPT", "THCS", "ĐHQG", "BGD", "BYT", "BCA", "BQP", "EVN", "VNPT", "PVN",
    "CSGT", "PCCC", "BHXH", "BHYT", "CCCD", "CMND", "CNXH", "XHCN", "QĐND", "CAND",
    "NSND", "NSƯT", "PGS", "GS", "TS", "BS", "KS",
}

# Exact phonetic overrides for tricky English acronyms/loanwords
_EN_SPECIAL_OVERRIDES: Dict[str, str] = {
    "IELTS": "<en>eye elts</en>",
    "TOEIC": "<en>toeic</en>",
    "TOEFL": "<en>toefl</en>",
    "TOCFL": "<en>t o c f l</en>",
    "STEM": "<en>stem</en>",
}

# Vowel-containing English initialisms that should be spelled with English letter names
# (`<en>u r l</en>` -> /juː ɑːɹ ɛl/, never Vietnamese "u rờ lờ" or merged words like "mo"/"emi")
_EN_LETTER_INITIALISMS: Set[str] = {
    "AI", "AGI", "ASI", "API", "UI", "UX", "URL", "URI", "USB",
    "CPU", "GPU", "NPU", "TPU", "APU", "ALU", "ECU", "MCU",
    "CEO", "CTO", "CFO", "COO", "CMO", "CIO", "QA", "KPI", "OKR", "ROI",
    "POA", "ETA", "FAQ", "OTP", "ID", "IT", "IP", "IO", "OS", "AR", "MR", "XR",
    "OCR", "ASR", "CTA", "SEO", "SEM", "CRM", "ERP", "IDE", "EOF", "EOL", "OOM",
    "OTA", "OEM", "ODM", "EU", "UN", "US", "USA", "UK", "UAE", "ROC",
    "WTO", "WHO", "IMF", "GDP", "FDI", "ODA",
    "AAC", "AVC", "OLED", "HDMI", "VGA", "HTTP", "HTTPS", "UDP", "ISP", "VIP",
    # Taiwan universities & study-abroad / academic initialisms
    "NTU", "NTNU", "NCKU", "NTHU", "NYCU", "NCCU", "NTUST", "NTUT", "NSYSU",
    "NCU", "NCHU", "CCU", "NDHU", "NTPU", "TMU", "CGU", "FJU", "CYCU", "FCU",
    "TKU", "SCU", "YZU", "KMU", "MCU", "NTOU", "NUK", "NPTU", "NCUE", "NKUST",
    "NTUE", "NTUA", "TNUA", "PCCU", "THU", "NUTC", "NCUT", "NYUST", "NFU",
    "NQU", "NIU", "NUU", "NCNU", "CGUST", "KSU", "STUST", "CSU", "CYUT",
    "FJCU", "CSMU", "WZU", "CJCU", "CMU",
    "SHU", "GIC", "LVS",
    "THE", "MOE", "MOFA", "ICDF", "EMI", "MTC", "GPA", "ARC", "MOL", "OIA", "OGA",
    "MBA", "EMBA", "IMBA", "GMBA", "TA", "RA", "CV", "SOP", "CEFR", "FICHET",
    "NSTC", "MOST", "TIGP", "IBT", "TWD", "NTD", "VND",
}

_ASCII_VOWELS = set("AEIOUY")


_MIXED_CASE_BRANDS: Tuple[Tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bTaiwan Chinese Lab\b"), "<en>taiwan chinese lab</en>"),
    (re.compile(r"\bTaiwanICDF\b"), "<en>taiwan i c d f</en>"),
    (re.compile(r"\bTOEFL\s+iBT\b", re.IGNORECASE), "<en>toefl i b t</en>"),
    (re.compile(r"\bTaipei Tech\b"), "<en>tai pay tech</en>"),
    (re.compile(r"\bTaiwan Tech\b"), "<en>tai wan tech</en>"),
    (re.compile(r"\bYouBike\b"), "<en>you bike</en>"),
    (re.compile(r"\bUBike\b"), "<en>u bike</en>"),
)

_RISKY_UNTAGGED_EN_RE = re.compile(
    r"\b(chip|app|apps|code|file|files|slide|slides|quiz|line|wifi|hi|go|in|on|no|do|me|ban|mic|game|lab|campus|review|vlog|podcast)\b",
    re.IGNORECASE,
)
_ALWAYS_FLAG_EN = {"chip", "app", "apps", "code", "file", "files", "slide", "slides", "quiz", "line", "wifi", "hi", "go", "mic"}


def normalize_english_for_tts(text: str) -> str:
    """Convert ALL-CAPS English words (e.g. `LINE` -> `<en>line</en>` -> `/laɪn/`) and
    English initialisms (`URL` -> `<en>u r l</en>`) so VieNeu-TTS never spells them
    out using Vietnamese letter names ("lờ i nờ e", "u rờ lờ").

    Preserves existing `<en>...</en>` tags, `[emotion]` cues, Vietnamese abbreviations
    (`TP.HCM`, `UBND`), and Roman numerals (`thế kỷ XIX`).
    """
    if not text:
        return text

    def _transform_plain_segment(seg: str) -> str:
        # Temporarily shield Roman numerals in Vietnamese ordinal contexts
        roman_stash: List[str] = []

        def _stash_roman(m: re.Match[str]) -> str:
            idx = len(roman_stash)
            roman_stash.append(m.group(0))
            return f"\x00{idx}\x00"

        shielded = _ROMAN_CONTEXT_RE.sub(_stash_roman, seg)
        for pat, repl in _MIXED_CASE_BRANDS:
            shielded = pat.sub(repl, shielded)

        def _replace_upper(m: re.Match[str]) -> str:
            tok = m.group(1)
            if tok in _VN_ABBREVIATIONS:
                return tok
            if tok in _EN_SPECIAL_OVERRIDES:
                return _EN_SPECIAL_OVERRIDES[tok]
            # Vowelless ASCII tokens (MRT, PDF, SDK, LLM, FPS, CSS, HTML, ...) or known initialisms
            if tok in _EN_LETTER_INITIALISMS or not any(ch in _ASCII_VOWELS for ch in tok):
                spaced = " ".join(tok.lower())
                return f"<en>{spaced}</en>"
            # Pronounceable English word / brand in ALL-CAPS (LINE, APP, GAME, YOUTUBE, TIKTOK, WIFI, ...)
            return f"<en>{tok.lower()}</en>"

        converted = _UPPER_ASCII_TOKEN_RE.sub(_replace_upper, shielded)
        for idx, orig in enumerate(roman_stash):
            converted = converted.replace(f"\x00{idx}\x00", orig)
        return converted

    parts = _PRESERVED_SPAN_RE.split(text)
    out_parts: List[str] = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out_parts.append(part)  # preserve <en>...</en> or [emotion] tag as-is
        elif part:
            out_parts.append(_transform_plain_segment(part))
    return "".join(out_parts)


def audit_tts_pronunciation(scenes: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Audit English/acronym normalization and sea-g2p IPA output across scenes."""
    try:
        from sea_g2p import SEAPipeline
        pipeline = SEAPipeline(lang="vi")
    except Exception:
        pipeline = None

    reports: List[Dict[str, Any]] = []
    for sc in scenes:
        texts = list(sc.get("vo_split") or [sc.get("vo", "")])
        for idx, raw in enumerate(texts):
            norm = normalize_english_for_tts(raw)
            en_spans = re.findall(r"<en>(.*?)</en>", norm, flags=re.IGNORECASE | re.DOTALL)
            warnings: List[str] = []
            plain_only = _PRESERVED_SPAN_RE.sub(" ", norm)
            for m in _RISKY_UNTAGGED_EN_RE.finditer(plain_only):
                tok = m.group(1)
                low = tok.lower()
                if low in {"in", "on", "do", "me", "no", "ban"}:
                    continue  # common Vietnamese words ("in ấn", "do đó", "ban đầu", "mẹ", "no")
                if low not in _ALWAYS_FLAG_EN and pipeline is not None:
                    if pipeline.run(tok) == pipeline.run(f"<en>{low}</en>"):
                        continue
                warnings.append(f"Untagged English loanword '{tok}' (wrap in <en>{low}</en> if English)")

            ipa_checks: Dict[str, str] = {}
            if pipeline is not None:
                for span in en_spans:
                    tag = f"<en>{span}</en>"
                    ipa_checks[tag] = pipeline.run(tag)

            reports.append(
                {
                    "id": sc.get("id", f"s{idx + 1}"),
                    "raw": raw,
                    "normalized": norm,
                    "en_spans": en_spans,
                    "ipa_checks": ipa_checks,
                    "warnings": warnings,
                }
            )
    return reports


def synth_voice(
    text: str,
    voice: Optional[str] = None,
    template: Optional[str] = None,
    speed: Optional[Union[float, str]] = DEFAULT_SPEED,
    target_sr: int = DEFAULT_SR,
    temperature: float = 0.75,
    apply_watermark: bool = False,
    normalize_english: bool = True,
    **infer_kwargs: Any,
) -> np.ndarray:
    """Synthesize a single Vietnamese/bilingual line to a processed mono float32 array."""
    tts = get_engine()
    resolved_voice = resolve_preset_voice(voice=voice, template=template)
    tts_input = normalize_english_for_tts(text) if normalize_english else text
    raw_wav = tts.infer(
        text=tts_input,
        voice=resolved_voice,
        temperature=temperature,
        apply_watermark=apply_watermark,
        **infer_kwargs,
    )
    arr = np.asarray(raw_wav, dtype=np.float32).reshape(-1)
    if tts.sample_rate != target_sr and arr.size > 0:
        import soxr

        arr = soxr.resample(arr, tts.sample_rate, target_sr)
    processed = postprocess_waveform(arr, sr=target_sr)
    spd = parse_speed(speed, default=DEFAULT_SPEED)
    return time_stretch_atempo(processed, spd, sr=target_sr)


def synth_scene_vo(
    scene: Dict[str, Any],
    voice: Optional[str] = None,
    template: Optional[str] = None,
    speed: Optional[Union[float, str]] = DEFAULT_SPEED,
    sr: int = DEFAULT_SR,
    lead_in_sec: float = 0.22,
    tail_pad: Optional[float] = None,
    split_pause_sec: float = 0.32,
    max_atempo: float = 1.45,
    temperature: float = 0.75,
    return_applied_speed: bool = False,
) -> Union[np.ndarray, Tuple[np.ndarray, float]]:
    """Synthesize a scene's narration (`vo` or two-part `vo_split`) at `speed` and fit to scene slot."""
    slot = float(scene["end"]) - float(scene["start"])
    lead_in = float(scene.get("lead_in", lead_in_sec))
    pad = tail_pad if tail_pad is not None else float(scene.get("tail_pad", 0.35))
    max_speech = max(0.8, slot - lead_in - pad)
    hard_limit = max(0.9, slot - lead_in - 0.08)
    scene_voice = scene.get("voice") or voice
    base_speed = parse_speed(scene.get("speed"), default=parse_speed(speed, default=DEFAULT_SPEED))
    eff_max_atempo = max(max_atempo, base_speed)

    if "vo_split" in scene and scene["vo_split"]:
        parts: Sequence[str] = scene["vo_split"]
        pause = np.zeros(int(split_pause_sec * sr), dtype=np.float32)
        # Synthesize at 1.0x first so FFmpeg atempo runs only ONCE at the exact target tempo
        seg_wavs = [
            synth_voice(
                p,
                voice=scene_voice,
                template=template,
                speed=1.0,
                target_sr=sr,
                temperature=temperature,
            )
            for p in parts
        ]
        speech_only_dur = sum(len(s) for s in seg_wavs) / sr
        pause_total = split_pause_sec * max(0, len(seg_wavs) - 1)
        avail_speech = max(0.5, max_speech - pause_total)
        hard_avail = max(0.5, hard_limit - pause_total)

        applied_tempo = base_speed
        if speech_only_dur / applied_tempo > avail_speech:
            applied_tempo = min(eff_max_atempo, speech_only_dur / avail_speech + 0.02)
            if speech_only_dur / applied_tempo > hard_avail:
                applied_tempo = min(max(1.65, base_speed), speech_only_dur / hard_avail + 0.02)

        final_parts = [time_stretch_atempo(s, applied_tempo, sr=sr) for s in seg_wavs]
        interleaved: List[np.ndarray] = []
        for idx, seg in enumerate(final_parts):
            if idx > 0:
                interleaved.append(pause)
            interleaved.append(seg)
        out_arr = np.concatenate(interleaved) if interleaved else np.zeros(0, dtype=np.float32)
        return (out_arr, applied_tempo) if return_applied_speed else out_arr

    raw_arr = synth_voice(
        scene["vo"],
        voice=scene_voice,
        template=template,
        speed=1.0,
        target_sr=sr,
        temperature=temperature,
    )
    raw_dur = len(raw_arr) / sr
    applied_tempo = base_speed
    if raw_dur / applied_tempo > max_speech:
        applied_tempo = min(eff_max_atempo, raw_dur / max_speech + 0.02)
        if raw_dur / applied_tempo > hard_limit:
            applied_tempo = min(max(1.65, base_speed), raw_dur / hard_limit + 0.02)

    out_arr = time_stretch_atempo(raw_arr, applied_tempo, sr=sr)
    return (out_arr, applied_tempo) if return_applied_speed else out_arr


def build_scene_voices(
    scenes: Iterable[Dict[str, Any]],
    voice_dir: Union[str, Path],
    total_duration: float,
    voice: Optional[str] = None,
    template: Optional[str] = None,
    speed: Optional[Union[float, str]] = DEFAULT_SPEED,
    sr: int = DEFAULT_SR,
    lead_in_sec: float = 0.22,
    default_tail_pad: float = 0.45,
    last_scene_tail_pad: float = 0.85,
    split_pause_sec: float = 0.32,
    max_atempo: float = 1.35,
    temperature: float = 0.75,
) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
    """Synthesize all scenes with VieNeu-TTS at `speed` (default 1.10x), save `Sxx.wav`, and return track + timing records."""
    scene_list = list(scenes)
    out_voice_dir = Path(voice_dir)
    out_voice_dir.mkdir(parents=True, exist_ok=True)

    resolved_default_voice = resolve_preset_voice(voice=voice, template=template)
    resolved_base_speed = parse_speed(speed, default=DEFAULT_SPEED)
    total_samples = int(round(total_duration * sr))
    narration_track = np.zeros((total_samples, 2), dtype=np.float32)
    timing_records: List[Dict[str, Any]] = []

    for idx_s, sc in enumerate(scene_list):
        is_last = idx_s == len(scene_list) - 1
        tail_pad = sc.get("tail_pad", last_scene_tail_pad if is_last else default_tail_pad)
        scene_base_speed = parse_speed(sc.get("speed"), default=resolved_base_speed)
        chosen_arr, applied_speed = synth_scene_vo(
            sc,
            voice=resolved_default_voice,
            template=template,
            speed=scene_base_speed,
            sr=sr,
            lead_in_sec=lead_in_sec,
            tail_pad=tail_pad,
            split_pause_sec=split_pause_sec,
            max_atempo=max_atempo,
            temperature=temperature,
            return_applied_speed=True,
        )

        dur = len(chosen_arr) / sr
        lead_in = float(sc.get("lead_in", lead_in_sec))
        vo_start = float(sc["start"]) + lead_in
        vo_end = vo_start + dur

        s_idx = int(round(vo_start * sr))
        e_idx = min(total_samples, s_idx + len(chosen_arr))
        seg = chosen_arr[: max(0, e_idx - s_idx)]
        if seg.size > 0:
            narration_track[s_idx:e_idx, 0] += seg
            narration_track[s_idx:e_idx, 1] += seg

        wav_out = out_voice_dir / f"{sc['id']}.wav"
        save_stereo_wav(wav_out, seg, sr=sr)

        caps: List[str] = list(sc.get("captions") or [])
        total_chars = sum(len(c) for c in caps)
        cap_entries: List[Dict[str, Any]] = []
        cursor = vo_start
        caption_mode = sc.get("caption_mode", "ON")
        cutoff_offset = float(sc.get("caption_cutoff_offset", 999.0))

        for idx_c, c_text in enumerate(caps):
            frac = len(c_text) / max(1, total_chars)
            c_dur = dur * frac if idx_c < len(caps) - 1 else (vo_end - cursor)
            c_end = min(float(sc["end"]) - 0.04, cursor + c_dur + (0.12 if idx_c == len(caps) - 1 else 0.0))
            show_on_screen = caption_mode == "ON" or (
                caption_mode == "MIXED" and (cursor - float(sc["start"])) < cutoff_offset
            )
            cap_entries.append(
                {
                    "text": c_text,
                    "start": round(cursor, 3),
                    "end": round(c_end, 3),
                    "on_screen": bool(show_on_screen),
                }
            )
            cursor += c_dur

        timing_records.append(
            {
                "id": sc["id"],
                "scene_start": float(sc["start"]),
                "scene_end": float(sc["end"]),
                "vo_start": round(vo_start, 3),
                "vo_end": round(vo_end, 3),
                "vo_duration": round(dur, 3),
                "voice": sc.get("voice") or resolved_default_voice,
                "base_speed": round(scene_base_speed, 3),
                "speed": round(float(applied_speed), 3),
                "caption_mode": caption_mode,
                "captions": cap_entries,
            }
        )

    return narration_track, timing_records


def _fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hh, rem = divmod(ms_total, 3_600_000)
    mm, rem = divmod(rem, 60_000)
    ss, ms = divmod(rem, 1000)
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def export_srt(timing_records: Iterable[Dict[str, Any]], srt_path: Union[str, Path]) -> Path:
    """Write standard UTF-8 `.srt` captions from `build_scene_voices` timing records."""
    out = Path(srt_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    blocks: List[str] = []
    idx = 1
    for rec in timing_records:
        for cap in rec.get("captions", []):
            blocks.append(
                f"{idx}\n{_fmt_srt_time(cap['start'])} --> {_fmt_srt_time(cap['end'])}\n{cap['text']}\n"
            )
            idx += 1
    out.write_text("\n".join(blocks), encoding="utf-8")
    return out


def _cli() -> None:
    parser = argparse.ArgumentParser(description="VieNeu-TTS preset helper for video-ai")
    parser.add_argument("--list-voices", action="store_true", help="List all built-in preset voices")
    parser.add_argument("--text", type=str, help="Vietnamese/bilingual text to synthesize")
    parser.add_argument("--voice", type=str, default=None, help="Preset voice name (e.g., 'Hải Đăng', 'Thiện Minh')")
    parser.add_argument("--template", type=str, default=None, help="Template key (e.g., 'creative/heritage-explainer')")
    parser.add_argument(
        "--speed",
        type=str,
        default=str(DEFAULT_SPEED),
        help=f"Speaking speed multiplier (default: {DEFAULT_SPEED}; accepts e.g. 1.10, 1.15x, +10%%, 0.95)",
    )
    parser.add_argument("--out", type=str, default="output.wav", help="Output WAV path")
    args = parser.parse_args()

    if args.list_voices:
        for v in list_voices():
            star = "*" if v["featured"] else " "
            print(f"[{star}] {v['id']:<16} | {v['gender']:<6} | {v['description']}")
        return

    if not args.text:
        parser.error("Provide --text or --list-voices")

    chosen = resolve_preset_voice(voice=args.voice, template=args.template)
    spd = parse_speed(args.speed, default=DEFAULT_SPEED)
    wav = synth_voice(args.text, voice=chosen, speed=spd)
    out_path = save_stereo_wav(args.out, wav)
    print(f"[VieNeu-TTS] Voice='{chosen}' | Speed={spd:.2f}x | Duration={len(wav)/DEFAULT_SR:.2f}s | Saved -> {out_path}")


if __name__ == "__main__":
    _cli()
