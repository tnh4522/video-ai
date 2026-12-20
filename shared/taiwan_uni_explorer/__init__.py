"""Shared production engine for `creative/taiwan-uni-explorer` (`9:16` and `16:9`).

Provides:
- `scaffold_project`: creates clean, boilerplate-free project folders under `contents/`.
- `audit_source_collection`: verifies official university logos, photo count, dimensions, and major coverage.
- `prepare_project_assets`: generates circular `Taiwan Chinese Lab` logo, school crest(s), font bundle, coastline, and photo Data URIs.
- `build_project_audio`: synthesizes 48 kHz VieNeu-TTS narration + 104 BPM underscore + IPA audit + SRT.
- `render_preview` / `render_full`: renders deterministic 9:16 and/or 16:9 frames via Playwright + FFmpeg.
- `qualify_export`: verifies MP4 decoding, 1:1 cover safe zone, audio SNR/correlation, and SRT sync.
"""

from .assets import (
    audit_project_storyboard,
    audit_source_collection,
    build_brand_logo_uri,
    build_custom_crest_uri,
    load_source_manifests,
    load_taiwan_data,
    prepare_project_assets,
    resolve_university_preset,
)
from .audio import build_project_audio, synthesize_underscore
from .qualify import qualify_export
from .render import render_full, render_preview, resolve_dimensions
from .scaffold import scaffold_project, slugify_vi

__all__ = [
    "audit_project_storyboard",
    "audit_source_collection",
    "build_brand_logo_uri",
    "build_custom_crest_uri",
    "build_project_audio",
    "load_source_manifests",
    "load_taiwan_data",
    "prepare_project_assets",
    "qualify_export",
    "render_full",
    "render_preview",
    "resolve_dimensions",
    "resolve_university_preset",
    "scaffold_project",
    "slugify_vi",
    "synthesize_underscore",
]
