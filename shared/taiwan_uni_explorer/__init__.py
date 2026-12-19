"""Shared production pipeline for the `taiwan-uni-explorer` skill and template."""

from .assets import (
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
from .render import render_full, render_preview
from .scaffold import scaffold_project

__all__ = [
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
    "resolve_university_preset",
    "scaffold_project",
    "synthesize_underscore",
]
