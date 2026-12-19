"""Shared utilities for video-ai projects."""

from .series_catalog import (
    DEFAULT_CONTENTS_DIR,
    register_video_in_catalog,
    sync_series_catalog,
)
from .tts_vieneu import (
    DEFAULT_SPEED,
    DEFAULT_SR,
    TEMPLATE_DEFAULT_VOICES,
    audit_tts_pronunciation,
    build_scene_voices,
    export_srt,
    get_engine,
    list_voices,
    normalize_english_for_tts,
    parse_speed,
    resolve_preset_voice,
    save_stereo_wav,
    synth_scene_vo,
    synth_voice,
)

__all__ = [
    "DEFAULT_CONTENTS_DIR",
    "DEFAULT_SPEED",
    "DEFAULT_SR",
    "TEMPLATE_DEFAULT_VOICES",
    "audit_tts_pronunciation",
    "build_scene_voices",
    "export_srt",
    "get_engine",
    "list_voices",
    "normalize_english_for_tts",
    "parse_speed",
    "register_video_in_catalog",
    "resolve_preset_voice",
    "save_stereo_wav",
    "sync_series_catalog",
    "synth_scene_vo",
    "synth_voice",
]
