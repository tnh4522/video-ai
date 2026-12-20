"""Shared zero-boilerplate production engine for `learning/zh-tw-chalkboard-lesson` (`9:16` and `16:9`)."""

from .assets import (
    FORBIDDEN_SIMPLIFIED,
    audit_lesson_preflight,
    extract_cjk_chars,
    find_simplified_chars,
    prepare_project_assets,
    verify_lesson_traditional,
)
from .audio import build_project_audio, synth_zhtw_clip
from .qualify import qualify_export
from .render import render_full, render_preview
from .scaffold import scaffold_project

__all__ = [
    "FORBIDDEN_SIMPLIFIED",
    "audit_lesson_preflight",
    "build_project_audio",
    "extract_cjk_chars",
    "find_simplified_chars",
    "prepare_project_assets",
    "qualify_export",
    "render_full",
    "render_preview",
    "scaffold_project",
    "synth_zhtw_clip",
    "verify_lesson_traditional",
]
