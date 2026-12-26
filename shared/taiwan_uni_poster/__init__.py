"""Shared high-DPI editorial poster engine for Taiwan university admissions & study-abroad infographics."""

from shared.taiwan_uni_poster.assets import (
    audit_poster_data,
    find_university_preset,
    format_rich_text,
    prepare_poster_assets,
    slugify_ascii,
    verify_poster_traditional,
)
from shared.taiwan_uni_poster.qualify import qualify_poster
from shared.taiwan_uni_poster.render import build_poster_html, render_poster
from shared.taiwan_uni_poster.scaffold import scaffold_poster_project

__all__ = [
    "audit_poster_data",
    "build_poster_html",
    "find_university_preset",
    "format_rich_text",
    "prepare_poster_assets",
    "qualify_poster",
    "render_poster",
    "scaffold_poster_project",
    "slugify_ascii",
    "verify_poster_traditional",
]
