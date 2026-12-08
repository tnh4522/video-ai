"""Shared utilities for video-ai projects."""

from .tts_vieneu import (
    DEFAULT_SPEED,
    DEFAULT_SR,
    TEMPLATE_DEFAULT_VOICES,
    build_scene_voices,
    export_srt,
    get_engine,
    list_voices,
    parse_speed,
    resolve_preset_voice,
    save_stereo_wav,
    synth_scene_vo,
    synth_voice,
)

__all__ = [
    "DEFAULT_SPEED",
    "DEFAULT_SR",
    "TEMPLATE_DEFAULT_VOICES",
    "build_scene_voices",
    "export_srt",
    "get_engine",
    "list_voices",
    "parse_speed",
    "resolve_preset_voice",
    "save_stereo_wav",
    "synth_scene_vo",
    "synth_voice",
]
