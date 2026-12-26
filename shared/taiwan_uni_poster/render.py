"""HTML generator and high-DPI (2x Retina) Playwright poster renderer with auto-height calibration."""

from __future__ import annotations

import argparse
import html
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from PIL import Image
from playwright.sync_api import sync_playwright

from shared.taiwan_uni_poster.assets import (
    audit_poster_data,
    format_rich_text,
    prepare_poster_assets,
)

PILL_ICONS: Dict[str, str] = {
    "cap": (
        '<svg width="31" height="31" viewBox="0 0 24 24" fill="none">'
        '<path d="M12 3L1 8.5L12 14L21 9.5V16H23V8.5L12 3Z" fill="#FBE2A4"/>'
        '<path d="M5 12.2V16.8C5 18.8 8.1 20.5 12 20.5C15.9 20.5 19 18.8 19 16.8V12.2L12 15.7L5 12.2Z" '
        'fill="#FFFDF8" fill-opacity="0.92"/></svg>'
    ),
    "calendar": (
        '<svg width="28" height="28" viewBox="0 0 24 24" fill="none">'
        '<rect x="3" y="4.5" width="18" height="16.5" rx="3" stroke="#FBE2A4" stroke-width="2.1"/>'
        '<path d="M3 9.5H21" stroke="#FBE2A4" stroke-width="2"/>'
        '<path d="M8 2.5V6M16 2.5V6" stroke="#FFFDF8" stroke-width="2.2" stroke-linecap="round"/>'
        '<rect x="7" y="12.5" width="3" height="2.6" rx="0.6" fill="#FFFDF8"/>'
        '<rect x="11.5" y="12.5" width="3" height="2.6" rx="0.6" fill="#FFFDF8"/>'
        '<rect x="16" y="12.5" width="2.5" height="2.6" rx="0.6" fill="#FBE2A4"/>'
        '<rect x="7" y="16.3" width="3" height="2.4" rx="0.6" fill="#FFFDF8" fill-opacity="0.75"/>'
        '<rect x="11.5" y="16.3" width="3" height="2.4" rx="0.6" fill="#FFFDF8" fill-opacity="0.75"/></svg>'
    ),
    "globe": (
        '<svg width="28" height="28" viewBox="0 0 24 24" fill="none">'
        '<circle cx="12" cy="12" r="9" stroke="#FBE2A4" stroke-width="2"/>'
        '<ellipse cx="12" cy="12" rx="4.2" ry="9" stroke="#FFFDF8" stroke-width="1.8"/>'
        '<path d="M3.5 9H20.5M3.5 15H20.5" stroke="#FBE2A4" stroke-width="1.6"/></svg>'
    ),
    "award": (
        '<svg width="28" height="28" viewBox="0 0 24 24" fill="none">'
        '<circle cx="12" cy="9" r="5.5" fill="#FBE2A4" stroke="#FFFDF8" stroke-width="1.8"/>'
        '<path d="M9 14L7.5 21L12 18.5L16.5 21L15 14" fill="#FFFDF8" fill-opacity="0.9"/></svg>'
    ),
    "none": "",
}

CHECK_PINE_SVG = (
    '<svg class="check-icon" viewBox="0 0 24 24" fill="none">'
    '<circle cx="12" cy="12" r="10.5" fill="#224E3B"/>'
    '<path d="M7.5 12.3L10.6 15.4L16.8 9" stroke="#FFFDF8" stroke-width="2.4" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
)

CHECK_SAGE_SVG = (
    '<svg class="check-icon" viewBox="0 0 24 24" fill="none">'
    '<circle cx="12" cy="12" r="10.5" fill="#587D5B"/>'
    '<path d="M7.5 12.3L10.6 15.4L16.8 9" stroke="#FFFDF8" stroke-width="2.4" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
)

COIN_SVG = (
    '<svg width="29" height="29" viewBox="0 0 24 24" fill="none">'
    '<ellipse cx="10" cy="7" rx="6.5" ry="2.6" fill="#FFFDF8" stroke="#1B4231" stroke-width="1.6"/>'
    '<path d="M3.5 7V11C3.5 12.4 6.4 13.6 10 13.6C13.6 13.6 16.5 12.4 16.5 11V7" stroke="#1B4231" stroke-width="1.6"/>'
    '<path d="M3.5 11V15C3.5 16.4 6.4 17.6 10 17.6C11.4 17.6 12.7 17.4 13.8 17" stroke="#1B4231" stroke-width="1.6"/>'
    '<circle cx="16.8" cy="16.8" r="4.6" fill="#D9621C" stroke="#FFFDF8" stroke-width="1.4"/>'
    '<path d="M16.8 14.3V19.3M15.4 15.8H18.2M15.4 17.8H18.2" stroke="#FFFDF8" stroke-width="1.2" stroke-linecap="round"/></svg>'
)


def _compute_hero_sizes(vi_prefix: str, vi_highlight: str, acronym: str) -> Tuple[float, float, float]:
    """Choose crisp balanced font sizes for Vietnamese university title lines without overflow."""
    kicker_len = len(vi_prefix.strip())
    kicker_px = 34.5 if kicker_len <= 28 else (30.5 if kicker_len <= 36 else 26.5)

    main_len = len(vi_highlight.strip()) + len(acronym.strip()) + 3
    if main_len <= 16:
        hi_px, code_px = 67.0, 41.0
    elif main_len <= 22:
        hi_px, code_px = 56.0, 36.0
    elif main_len <= 28:
        hi_px, code_px = 47.0, 32.0
    else:
        hi_px, code_px = 40.0, 28.0
    return kicker_px, hi_px, code_px


def _render_summary_pills(pills: List[Dict[str, Any]]) -> str:
    default_styles = ["pine", "sage", "gold"]
    out: List[str] = []
    for idx, pill in enumerate(pills[:3]):
        style = str(pill.get("style") or default_styles[idx]).lower()
        cls = f"pill-{style}" if style in ("pine", "sage", "gold") else "pill-pine"
        title = html.escape(str(pill.get("title") or ""))
        sub = html.escape(str(pill.get("subtitle") or ""))
        icon_key = str(pill.get("icon") or ("none" if style == "gold" else ("cap" if idx == 0 else "calendar"))).lower()
        icon_svg = PILL_ICONS.get(icon_key, "")

        if style == "gold":
            year_px = "38px" if len(title) <= 5 else ("30px" if len(title) <= 9 else "25px")
            rays = (
                '<svg class="spark-rays" viewBox="0 0 40 48" fill="none">'
                '<path d="M8 14 L18 4" stroke="#E57227" stroke-width="4" stroke-linecap="round"/>'
                '<path d="M16 25 L31 19" stroke="#ED9B4C" stroke-width="4" stroke-linecap="round"/>'
                '<path d="M15 37 L27 38" stroke="#E57227" stroke-width="3.6" stroke-linecap="round"/></svg>'
            )
            out.append(
                f'<div class="pill-card {cls}">'
                f'<div class="pill-year" style="font-size:{year_px}">{title}</div>'
                f'<div class="pill-sub">{sub}</div>'
                f'{rays}</div>'
            )
        else:
            title_px = "27.5px" if len(title) <= 16 else ("23.5px" if len(title) <= 22 else "20px")
            out.append(
                f'<div class="pill-card {cls}">'
                f'<div class="pill-top">{icon_svg}<span class="pill-title" style="font-size:{title_px}">{title}</span></div>'
                f'<div class="pill-sub">{sub}</div></div>'
            )
    return "\n".join(out)


def _render_majors_card(card: Dict[str, Any]) -> str:
    heading = html.escape(str(card.get("title") or "NGÀNH & CHỈ TIÊU TUYỂN SINH"))
    quota = card.get("quota_box")
    quota_html = ""
    if quota and (quota.get("number") or quota.get("title")):
        num = html.escape(str(quota.get("number") or ""))
        q_title = format_rich_text(str(quota.get("title") or ""))
        q_sub = format_rich_text(str(quota.get("subtitle") or ""))
        num_px = "46px" if len(num) <= 4 else ("34px" if len(num) <= 8 else "26px")
        num_block = f'<div class="quota-big" style="font-size:{num_px}">{num}</div>' if num else ""
        sub_block = f'<div class="quota-text-sub">{q_sub}</div>' if q_sub else ""
        quota_html = (
            f'<div class="quota-banner">{num_block}'
            f'<div><div class="quota-text-main">{q_title}</div>{sub_block}</div></div>'
        )

    groups_html: List[str] = []
    for grp in card.get("groups") or []:
        g_name = html.escape(str(grp.get("name") or ""))
        g_count = html.escape(str(grp.get("count") or ""))
        g_desc = format_rich_text(str(grp.get("majors") or ""))
        count_part = f' · <span class="major-count">{g_count}</span>' if g_count else ""
        groups_html.append(
            f'<div class="major-item">{CHECK_PINE_SVG}'
            f'<div><div class="major-heading">{g_name}{count_part}</div>'
            f'<div class="major-desc">{g_desc}</div></div></div>'
        )

    return (
        '<article class="card">'
        f'<div class="card-header"><span class="card-num">1</span><span class="card-tab">{heading}</span></div>'
        f'{quota_html}<div class="major-list">{"".join(groups_html)}</div></article>'
    )


def _render_requirements_card(card: Dict[str, Any]) -> str:
    heading = html.escape(str(card.get("title") or "ĐIỀU KIỆN GHI DANH"))
    items_html: List[str] = []
    for raw in card.get("items") or []:
        items_html.append(
            f'<div class="req-item">{CHECK_SAGE_SVG}<div>{format_rich_text(str(raw))}</div></div>'
        )
    return (
        '<article class="card card-requirements">'
        f'<div class="card-header"><span class="card-num">2</span><span class="card-tab">{heading}</span></div>'
        f'<div class="req-list">{"".join(items_html)}</div></article>'
    )


def _render_fees_card(card: Dict[str, Any]) -> str:
    heading = html.escape(str(card.get("title") or "HỌC PHÍ · KTX · TẠP PHÍ"))
    parts: List[str] = []

    hi_box = card.get("highlight_box")
    if hi_box and hi_box.get("value"):
        lbl = html.escape(str(hi_box.get("label") or ""))
        val = html.escape(str(hi_box.get("value") or ""))
        note = html.escape(str(hi_box.get("note") or ""))
        note_html = f'<span class="lang-note">{note}</span>' if note else ""
        parts.append(
            '<div class="lang-year-box">'
            f'<div class="lang-icon-badge">{COIN_SVG}</div>'
            f'<div><div class="lang-label">{lbl}</div>'
            f'<div class="lang-price-row"><span class="lang-price">{val}</span>{note_html}</div></div></div>'
        )

    rows = card.get("tuition_rows") or []
    if rows:
        sec_title = html.escape(str(card.get("tuition_section_title") or "HỌC PHÍ + TẠP PHÍ / HỌC KỲ"))
        tr_list: List[str] = []
        for row in rows:
            if isinstance(row, dict):
                r_lbl = html.escape(str(row.get("label") or ""))
                r_amt = html.escape(str(row.get("amount") or ""))
            else:
                r_lbl = html.escape(str(row[0]))
                r_amt = html.escape(str(row[1]))
            tr_list.append(f'<tr><td>{r_lbl}</td><td class="price">{r_amt}</td></tr>')
        parts.append(
            f'<div class="sub-strip">{sec_title}</div>'
            f'<table class="tuition-table"><tbody>{"".join(tr_list)}</tbody></table>'
        )

    schol = card.get("scholarship")
    if schol:
        if isinstance(schol, list):
            schol_body = "<br />".join(format_rich_text(str(line)) for line in schol)
        else:
            schol_body = format_rich_text(str(schol))
        parts.append(
            '<div class="scholarship-box">'
            '<div class="schol-icon">'
            '<svg width="22" height="22" viewBox="0 0 24 24" fill="none">'
            '<path d="M12 3L1.5 8.5L12 14L20.5 9.6V16H22.5V8.5L12 3Z" fill="#FBE2A4"/>'
            '<path d="M5.5 12.5V16.8C5.5 18.6 8.4 20 12 20C15.6 20 18.5 18.6 18.5 16.8V12.5L12 15.8L5.5 12.5Z" fill="#FFFDF8"/>'
            '</svg></div>'
            f'<div class="schol-text">{schol_body}</div></div>'
        )

    dorm = card.get("dorm")
    if dorm and (dorm.get("value") or dorm.get("label")):
        d_lbl = html.escape(str(dorm.get("label") or "Ký túc xá"))
        d_val = format_rich_text(str(dorm.get("value") or ""))
        parts.append(
            '<div class="dorm-row"><div class="dorm-left">'
            '<svg width="21" height="21" viewBox="0 0 24 24" fill="none">'
            '<path d="M3 10.5L12 3L21 10.5V20.5C21 21 20.6 21.5 20 21.5H4C3.4 21.5 3 21 3 20.5V10.5Z" '
            'fill="#ED9B4C" fill-opacity="0.28" stroke="#D9621C" stroke-width="2" stroke-linejoin="round"/>'
            '<rect x="9.5" y="13.5" width="5" height="8" rx="1" fill="#224E3B"/></svg>'
            f'<span>{d_lbl}</span></div><div class="dorm-right">{d_val}</div></div>'
        )

    misc = card.get("misc_fees") or []
    if misc:
        misc_title = html.escape(str(card.get("misc_section_title") or "TẠP PHÍ"))
        m_items: List[str] = []
        for item in misc:
            m_lbl = html.escape(str(item.get("label") or ""))
            m_val = html.escape(str(item.get("value") or ""))
            warn_cls = " warn" if item.get("warn") else ""
            m_items.append(
                f'<div class="misc-item"><span class="misc-label">{m_lbl}</span>'
                f'<span class="misc-val{warn_cls}">{m_val}</span></div>'
            )
        parts.append(f'<div class="sub-strip">{misc_title}</div><div class="misc-grid">{"".join(m_items)}</div>')

    footnote = html.escape(str(card.get("footnote") or "* Đơn vị: Đài tệ (NTD)"))
    return (
        '<article class="card card-fees">'
        f'<div class="card-header"><span class="card-num">3</span><span class="card-tab">{heading}</span></div>'
        f'<div>{"".join(parts)}</div>'
        f'<div class="fee-footnote">{footnote}</div></article>'
    )


def _render_timeline_card(card: Dict[str, Any]) -> str:
    heading = html.escape(str(card.get("title") or "TIMELINE TUYỂN SINH"))
    steps = card.get("steps") or []
    n = max(1, len(steps))
    pill_fs = "12.2px" if n >= 6 else ("13.0px" if n == 5 else "13.8px")
    rail_inset = f"{100.0 / (2.0 * n):.2f}%"

    step_nodes: List[str] = []
    for st in steps:
        hl = " is-enroll" if st.get("highlight") else ""
        date_str = html.escape(str(st.get("date") or ""))
        term_str = html.escape(str(st.get("term") or ""))
        act_str = html.escape(str(st.get("action") or ""))
        step_nodes.append(
            f'<div class="t-step{hl}"><div class="t-dot"></div>'
            f'<div class="t-pill" style="font-size:{pill_fs}">{date_str}</div>'
            f'<div class="t-term">{term_str}</div>'
            f'<div class="t-action">{act_str}</div></div>'
        )

    return (
        '<section class="timeline-row">'
        '<article class="card card-timeline">'
        f'<div class="card-header"><span class="card-num">4</span><span class="card-tab">{heading}</span></div>'
        '<div class="timeline-track-wrap">'
        f'<div class="timeline-rail" style="left:{rail_inset};right:{rail_inset};"></div>'
        f'<div class="timeline-steps" style="grid-template-columns:repeat({n}, 1fr);">{"".join(step_nodes)}</div>'
        '</div></article></section>'
    )


def build_poster_html(
    project_dir: Union[str, Path],
    data: Dict[str, Any],
    canvas_height: int = 1280,
) -> Path:
    """Compile `poster-data.json` into a clean, self-contained `edit/poster.html`."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    edit_dir.mkdir(parents=True, exist_ok=True)

    asset_rels = prepare_poster_assets(project_dir, data)

    brand = data.get("brand") or {}
    brand_name = html.escape(str(brand.get("name") or "TAIWAN CHINESE LAB"))
    brand_zh = html.escape(str(brand.get("zh_name") or "台灣中文研究室"))
    brand_tagline = html.escape(str(brand.get("tagline") or "Tiếng Trung Phồn thể & Du học Đài Loan"))
    brand_motto = html.escape(str(brand.get("motto") or "Learn Chinese. Live Taiwan."))
    footer_cta = html.escape(
        str(brand.get("footer_cta") or "@taiwanchineselab · Cập nhật du học & học bổng Đài Loan")
    )
    announce_badge = html.escape(str(data.get("announcement_badge") or "THÔNG BÁO TUYỂN SINH"))

    uni = data.get("university") or {}
    vi_prefix = str(uni.get("vi_prefix") or "ĐẠI HỌC")
    vi_highlight = str(uni.get("vi_highlight") or "")
    acronym = str(uni.get("acronym") or "")
    zh_name = str(uni.get("zh_name") or "")
    address = str(uni.get("address") or "")

    kicker_px, hi_px, code_px = _compute_hero_sizes(vi_prefix, vi_highlight, acronym)
    zh_px = 26 if len(zh_name) <= 6 else (22 if len(zh_name) <= 8 else 19)

    brand_logo_img = (
        f'<img src="{asset_rels["brand_logo_rel"]}" alt="{brand_name} Logo" />'
        if asset_rels["brand_logo_rel"]
        else f'<span style="font-weight:900;color:#224E3B;font-size:20px;">TCL</span>'
    )

    uni_logo_img = (
        f'<img src="{asset_rels["uni_logo_rel"]}" alt="{html.escape(acronym)} Logo" />'
        if asset_rels["uni_logo_rel"]
        else f'<div class="uni-crest-fallback">{html.escape(acronym[:5])}</div>'
    )

    vignette_block = (
        f'<div class="campus-vignette"><img src="{asset_rels["vignette_rel"]}" alt="Taiwan Campus Illustration" /></div>'
        if asset_rels["vignette_rel"]
        else ""
    )

    pills_html = _render_summary_pills(data.get("summary_pills") or [])
    card1_html = _render_majors_card(data.get("majors_card") or {})
    card2_html = _render_requirements_card(data.get("requirements_card") or {})
    card3_html = _render_fees_card(data.get("fees_card") or {})
    card4_html = _render_timeline_card(data.get("timeline_card") or {})

    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1200, initial-scale=1.0" />
  <title>{html.escape(announce_badge)} — {html.escape(vi_prefix)} {html.escape(vi_highlight)} ({html.escape(acronym)})</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,400;0,500;0,600;0,700;0,800;0,900;1,400;1,500&family=Noto+Sans+TC:wght@500;700;900&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --cream-bg: #FCF6EA;
      --cream-light: #FFFDF8;
      --pine-deep: #1B4231;
      --pine: #224E3B;
      --pine-mid: #2E644A;
      --sage: #587D5B;
      --sage-light: #819E72;
      --sage-tint: #E5EFE2;
      --sage-soft: #EEF4EC;
      --apricot: #ED9B4C;
      --persimmon: #D9621C;
      --persimmon-bright: #E57227;
      --honey-bg: #FDF2DC;
      --honey-strong: #F7D488;
      --border-warm: #E5C89F;
      --ink: #1B3328;
      --ink-sub: #40594D;
      --ink-muted: #5A7266;
    }}

    * {{ margin: 0; padding: 0; box-sizing: border-box; }}

    html, body {{
      width: 1200px;
      height: {canvas_height}px;
      overflow: hidden;
      background: var(--cream-bg);
      font-family: 'Be Vietnam Pro', 'Montserrat', 'Segoe UI', sans-serif;
      color: var(--ink);
      -webkit-font-smoothing: antialiased;
      text-rendering: geometricPrecision;
    }}

    .poster {{
      position: relative;
      width: 1200px;
      height: {canvas_height}px;
      overflow: hidden;
      background:
        radial-gradient(circle at 10% 7%, rgba(129, 158, 114, 0.14) 0%, rgba(129, 158, 114, 0) 36%),
        radial-gradient(circle at 90% 10%, rgba(237, 155, 76, 0.13) 0%, rgba(237, 155, 76, 0) 34%),
        radial-gradient(circle at 50% 48%, #FFFDF8 0%, #FCF6EA 72%, #F5ECDC 100%);
    }}

    .bg-grid {{
      position: absolute;
      inset: 0;
      background-image: radial-gradient(rgba(34, 78, 59, 0.045) 1px, transparent 1px);
      background-size: 24px 24px;
      pointer-events: none;
      z-index: 0;
    }}

    .bg-decor {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 1;
    }}

    .content {{
      position: relative;
      z-index: 3;
      width: 100%;
      padding: 20px 38px 0 38px;
      display: flex;
      flex-direction: column;
    }}

    /* ZONE 1: TOP BAR */
    .top-bar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      height: 84px;
      margin-bottom: 2px;
    }}

    .brand-lockup {{ display: flex; align-items: center; gap: 14px; }}
    .brand-logo-wrap {{
      width: 84px; height: 84px; border-radius: 50%;
      background: #FDF8ED; box-shadow: 0 4px 14px rgba(27, 66, 49, 0.14);
      display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    }}
    .brand-logo-wrap img {{ width: 84px; height: 84px; border-radius: 50%; object-fit: cover; display: block; }}
    .brand-text {{ display: flex; flex-direction: column; gap: 5px; }}
    .brand-name {{ font-size: 23.5px; font-weight: 900; letter-spacing: 0.4px; color: var(--pine-deep); line-height: 1; }}
    .brand-sub-row {{ display: flex; align-items: center; gap: 8px; }}
    .brand-zh-pill {{
      display: inline-flex; align-items: center; padding: 3.5px 10px 4px 10px;
      border-radius: 999px; background: var(--sage); color: #FFFDF8;
      font-family: 'Noto Sans TC', 'Microsoft JhengHei', sans-serif;
      font-size: 12.5px; font-weight: 700; letter-spacing: 1.4px; line-height: 1;
    }}
    .brand-tagline {{ font-size: 13px; font-weight: 600; color: var(--ink-sub); }}

    .announce-wrap {{ position: relative; display: flex; align-items: center; margin-right: 12px; margin-top: -2px; }}
    .announce-pill {{
      display: inline-flex; align-items: center;
      background: linear-gradient(135deg, #1E4935 0%, #2C6449 100%);
      color: #FFFDF8; padding: 12px 46px 12px 26px; border-radius: 999px;
      font-size: 22px; font-weight: 900; letter-spacing: 0.6px;
      transform: rotate(-1.4deg);
      box-shadow: 0 6px 18px rgba(27, 66, 49, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.2);
      border: 2px solid rgba(255, 253, 248, 0.7);
    }}
    .announce-megaphone {{
      position: absolute; right: -15px; top: -12px; width: 62px; height: 62px;
      filter: drop-shadow(0 4px 8px rgba(27, 66, 49, 0.2));
    }}

    /* ZONE 2: UNIVERSITY HERO */
    .hero {{ display: flex; align-items: center; justify-content: center; gap: 26px; padding: 4px 10px 10px 10px; }}
    .uni-emblem-col {{ display: flex; flex-direction: column; align-items: center; justify-content: center; width: 222px; flex-shrink: 0; text-align: center; }}
    .stust-logo-badge {{ width: 100px; height: 68px; display: flex; align-items: center; justify-content: center; margin-bottom: 6px; }}
    .stust-logo-badge img {{ max-width: 96px; max-height: 66px; object-fit: contain; filter: drop-shadow(0 2px 6px rgba(27, 66, 49, 0.12)); }}
    .uni-crest-fallback {{
      width: 64px; height: 64px; border-radius: 50%; background: var(--pine); color: #FBE2A4;
      display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 18px;
    }}
    .uni-zh {{
      font-family: 'Noto Sans TC', 'Microsoft JhengHei', sans-serif;
      font-size: {zh_px}px; font-weight: 900; color: var(--pine-deep); letter-spacing: 1px; line-height: 1.15;
    }}
    .uni-acronym {{ font-size: 21px; font-weight: 900; color: var(--pine); letter-spacing: 2.2px; margin-top: 3px; line-height: 1; }}
    .hero-divider {{
      width: 2px; height: 118px; flex-shrink: 0; border-radius: 2px;
      background: linear-gradient(180deg, rgba(88, 125, 91, 0.12) 0%, rgba(88, 125, 91, 0.55) 50%, rgba(88, 125, 91, 0.12) 100%);
    }}
    .uni-title-col {{ display: flex; flex-direction: column; justify-content: center; }}
    .uni-kicker {{ font-size: {kicker_px}px; font-weight: 900; color: var(--pine-deep); letter-spacing: -0.3px; line-height: 1.12; }}
    .uni-main-line {{ display: flex; align-items: baseline; gap: 14px; margin-top: 7px; line-height: 1.02; flex-wrap: nowrap; }}
    .uni-name-highlight {{ font-size: {hi_px}px; font-weight: 900; color: var(--persimmon); letter-spacing: -0.9px; text-shadow: 0 2px 0 rgba(255, 255, 255, 0.75); }}
    .uni-name-code {{ font-size: {code_px}px; font-weight: 800; color: var(--pine-deep); letter-spacing: 0.2px; }}
    .uni-address {{ display: inline-flex; align-items: center; gap: 7px; margin-top: 9px; font-size: 16.8px; font-weight: 600; color: var(--ink-sub); }}

    /* ZONE 3: 3 SUMMARY PILLS */
    .summary-strip {{ display: grid; grid-template-columns: 1.15fr 1.25fr 0.78fr; gap: 16px; margin: 4px 0 24px 0; }}
    .pill-card {{
      border-radius: 18px; padding: 11px 18px 12px 18px;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      text-align: center; position: relative; box-shadow: 0 6px 16px rgba(27, 66, 49, 0.13);
    }}
    .pill-pine {{ background: linear-gradient(135deg, #1E4935 0%, #2B6247 100%); color: #FFFDF8; border: 1.5px solid rgba(255, 253, 248, 0.25); }}
    .pill-sage {{ background: linear-gradient(135deg, #275842 0%, #3E7759 100%); color: #FFFDF8; border: 1.5px solid rgba(255, 253, 248, 0.25); }}
    .pill-gold {{
      background: linear-gradient(135deg, #FBE2A4 0%, #F4C467 100%); color: var(--pine-deep);
      border: 1.5px solid rgba(217, 98, 28, 0.26); box-shadow: 0 6px 16px rgba(217, 98, 28, 0.14);
    }}
    .pill-top {{ display: flex; align-items: center; justify-content: center; gap: 9px; line-height: 1.1; }}
    .pill-title {{ font-weight: 900; letter-spacing: -0.2px; }}
    .pill-year {{ font-weight: 900; letter-spacing: 0.5px; line-height: 1; color: var(--pine-deep); }}
    .pill-sub {{ font-size: 14.8px; font-weight: 600; margin-top: 5px; opacity: 0.95; }}
    .pill-gold .pill-sub {{ color: var(--pine-deep); font-weight: 700; margin-top: 4px; }}
    .spark-rays {{ position: absolute; right: -20px; top: -10px; width: 38px; height: 48px; pointer-events: none; }}

    /* ZONE 4: MAIN 2-COLUMN CARDS */
    .main-grid {{ display: grid; grid-template-columns: 546px 1fr; gap: 20px; align-items: stretch; margin-bottom: 24px; }}
    .left-col {{ display: flex; flex-direction: column; gap: 24px; }}
    .card {{
      position: relative; background: rgba(255, 254, 250, 0.97);
      border: 1.8px solid var(--border-warm); border-radius: 20px;
      padding: 29px 22px 17px 22px;
      box-shadow: 0 8px 22px rgba(27, 66, 49, 0.068), inset 0 1px 0 rgba(255, 255, 255, 0.92);
    }}
    .card-header {{ position: absolute; top: -20px; left: 18px; display: inline-flex; align-items: center; z-index: 4; }}
    .card-num {{
      width: 40px; height: 40px; border-radius: 50%;
      background: linear-gradient(135deg, #EA7E2E 0%, #D55D18 100%);
      color: #FFFDF8; font-size: 21px; font-weight: 900;
      display: flex; align-items: center; justify-content: center;
      border: 2.5px solid #FCF6EA; box-shadow: 0 3px 8px rgba(213, 93, 24, 0.28);
      position: relative; z-index: 2;
    }}
    .card-tab {{
      background: linear-gradient(135deg, #1E4935 0%, #2A6046 100%);
      color: #FFFDF8; font-size: 16.8px; font-weight: 800; letter-spacing: 0.45px;
      padding: 7.5px 21px 7.5px 23px; margin-left: -13px; border-radius: 0 999px 999px 0;
      box-shadow: 0 4px 10px rgba(27, 66, 49, 0.16); line-height: 1.15;
    }}

    /* Card 1 */
    .quota-banner {{
      display: flex; align-items: center; gap: 14px;
      background: linear-gradient(90deg, #FDF2DC 0%, #FEF8EC 100%);
      border: 1.2px solid #F1D3A2; border-left: 5px solid var(--persimmon-bright);
      border-radius: 13px; padding: 10px 15px; margin-bottom: 13px;
    }}
    .quota-big {{ font-weight: 900; color: var(--persimmon); line-height: 0.95; letter-spacing: -1.4px; font-variant-numeric: tabular-nums; flex-shrink: 0; }}
    .quota-text-main {{ font-size: 16.8px; font-weight: 800; color: var(--pine-deep); line-height: 1.24; }}
    .quota-text-sub {{ font-size: 13.8px; font-weight: 600; color: var(--ink-sub); margin-top: 2px; }}
    .major-list {{ display: flex; flex-direction: column; gap: 11px; }}
    .major-item {{ display: flex; align-items: flex-start; gap: 10px; }}
    .check-icon {{ width: 21px; height: 21px; flex-shrink: 0; margin-top: 1.5px; }}
    .major-heading {{ font-size: 16.2px; font-weight: 800; color: var(--pine-deep); line-height: 1.25; margin-bottom: 3px; }}
    .major-count {{ color: var(--persimmon); font-weight: 800; }}
    .major-desc {{ font-size: 13.6px; font-weight: 500; color: var(--ink-sub); line-height: 1.44; }}

    /* Card 2 */
    .card-requirements {{ flex: 1; display: flex; flex-direction: column; justify-content: center; padding-top: 29px; padding-bottom: 18px; }}
    .req-list {{ display: flex; flex-direction: column; gap: 11px; }}
    .req-item {{ display: flex; align-items: flex-start; gap: 10px; font-size: 14.4px; font-weight: 500; color: var(--ink); line-height: 1.38; }}
    .hi {{ color: var(--persimmon); font-weight: 800; }}
    .strong {{ color: var(--pine-deep); font-weight: 800; }}
    .muted {{ color: var(--ink-muted); font-weight: 600; font-size: 13.6px; }}

    /* Card 3 */
    .card-fees {{ display: flex; flex-direction: column; justify-content: space-between; padding-bottom: 14px; }}
    .lang-year-box {{
      display: flex; align-items: center; gap: 13px;
      background: linear-gradient(90deg, #FEF6E5 0%, #FFFDF8 100%);
      border: 1.2px solid #F0D5A8; border-radius: 13px; padding: 9px 14px; margin-bottom: 10px;
    }}
    .lang-icon-badge {{
      width: 46px; height: 46px; border-radius: 11px;
      background: linear-gradient(135deg, #FBE2A8 0%, #F1B75A 100%);
      display: flex; align-items: center; justify-content: center; flex-shrink: 0;
      box-shadow: 0 3px 8px rgba(217, 98, 28, 0.16);
    }}
    .lang-label {{ font-size: 12.6px; font-weight: 800; color: var(--pine-deep); letter-spacing: 0.45px; text-transform: uppercase; }}
    .lang-price-row {{ display: flex; align-items: baseline; flex-wrap: wrap; gap: 6px; margin-top: 1px; }}
    .lang-price {{ font-size: 21.5px; font-weight: 900; color: var(--persimmon); letter-spacing: -0.3px; }}
    .lang-note {{ font-size: 12.8px; font-weight: 600; color: var(--ink-sub); }}
    .sub-strip {{
      background: var(--sage-tint); color: var(--pine-deep); font-size: 13px; font-weight: 800;
      letter-spacing: 0.35px; padding: 5.5px 12px; border-radius: 8px;
      border-left: 4px solid var(--pine); margin-bottom: 5px;
    }}
    .tuition-table {{ width: 100%; border-collapse: collapse; margin-bottom: 9px; }}
    .tuition-table tr {{ border-bottom: 1px dashed rgba(88, 125, 91, 0.25); }}
    .tuition-table tr:last-child {{ border-bottom: none; }}
    .tuition-table td {{ padding: 5.5px 6px; font-size: 14px; font-weight: 600; color: var(--ink); line-height: 1.24; }}
    .tuition-table td.price {{ text-align: right; font-size: 15.8px; font-weight: 900; color: var(--pine-deep); font-variant-numeric: tabular-nums; white-space: nowrap; }}
    .scholarship-box {{
      display: flex; align-items: center; gap: 11px;
      background: linear-gradient(135deg, #FDF1D6 0%, #FBE8BF 100%);
      border: 1.2px solid #EBC683; border-radius: 11px; padding: 8px 13px; margin-bottom: 9px;
    }}
    .schol-icon {{ width: 36px; height: 36px; border-radius: 9px; background: var(--pine-deep); display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
    .schol-text {{ font-size: 13.6px; font-weight: 600; color: var(--pine-deep); line-height: 1.4; }}
    .dorm-row {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 7px 12px; margin-bottom: 9px; background: var(--sage-soft);
      border-radius: 10px; border: 1px solid rgba(88, 125, 91, 0.22);
    }}
    .dorm-left {{ display: flex; align-items: center; gap: 8px; font-size: 15px; font-weight: 800; color: var(--pine-deep); }}
    .dorm-right {{ font-size: 15px; font-weight: 800; color: var(--pine-deep); font-variant-numeric: tabular-nums; }}
    .misc-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px 10px; padding: 3px 2px 6px 2px; }}
    .misc-item {{
      display: flex; flex-direction: column; gap: 1.5px;
      background: #FAFBF8; border: 1px solid rgba(88, 125, 91, 0.14); border-radius: 9px; padding: 5.5px 10px;
    }}
    .misc-label {{ font-size: 12.2px; font-weight: 500; color: var(--ink-sub); line-height: 1.22; }}
    .misc-val {{ font-size: 14.3px; font-weight: 800; color: var(--pine-deep); line-height: 1.22; font-variant-numeric: tabular-nums; }}
    .misc-val.warn {{ color: var(--persimmon); }}
    .fee-footnote {{ margin-top: 4px; padding-top: 6px; border-top: 1px solid rgba(88, 125, 91, 0.2); font-size: 11.8px; font-style: italic; font-weight: 500; color: var(--ink-muted); line-height: 1.32; }}

    /* ZONE 5: TIMELINE CARD */
    .timeline-row {{ position: relative; padding-left: 148px; }}
    .card-timeline {{ padding: 28px 16px 17px 18px; }}
    .timeline-track-wrap {{ position: relative; padding-top: 2px; }}
    .timeline-rail {{
      position: absolute; top: 11px; height: 3.5px;
      background: linear-gradient(90deg, var(--pine) 0%, var(--sage) 50%, var(--pine) 100%);
      border-radius: 4px; z-index: 1;
    }}
    .timeline-steps {{ position: relative; z-index: 2; display: grid; gap: 7px; }}
    .t-step {{ display: flex; flex-direction: column; align-items: center; text-align: center; }}
    .t-dot {{
      width: 18px; height: 18px; border-radius: 50%; background: #FFFDF8;
      border: 4px solid var(--pine); box-shadow: 0 2px 5px rgba(27, 66, 49, 0.16); margin-bottom: 9px;
    }}
    .t-step.is-enroll .t-dot {{ border-color: var(--persimmon-bright); background: #FEF3E2; }}
    .t-pill {{
      display: inline-flex; align-items: center; justify-content: center; width: 100%;
      padding: 6px 5px; border-radius: 999px; font-weight: 800; letter-spacing: -0.2px;
      color: #FFFDF8; background: linear-gradient(135deg, #1E4935 0%, #2C6449 100%);
      box-shadow: 0 3px 8px rgba(27, 66, 49, 0.16); font-variant-numeric: tabular-nums;
      white-space: nowrap; margin-bottom: 7px;
    }}
    .t-step.is-enroll .t-pill {{
      background: linear-gradient(135deg, #E87A2A 0%, #D45B17 100%);
      box-shadow: 0 3px 9px rgba(212, 91, 23, 0.24);
    }}
    .t-term {{ font-size: 14.5px; font-weight: 800; color: var(--pine-deep); line-height: 1.2; }}
    .t-action {{ font-size: 13px; font-weight: 600; color: var(--ink-sub); margin-top: 2px; line-height: 1.2; }}

    /* ZONE 6: BOTTOM VIGNETTE & HILLS */
    .campus-vignette {{
      position: absolute; left: 4px; bottom: 22px; width: 196px; height: 215px;
      z-index: 4; pointer-events: none; display: flex; align-items: flex-end; justify-content: flex-start;
    }}
    .campus-vignette img {{ width: 194px; height: auto; max-height: 215px; object-fit: contain; filter: drop-shadow(0 6px 12px rgba(27, 66, 49, 0.14)); }}
    .bottom-hills {{ position: absolute; left: 0; bottom: 0; width: 1200px; height: 78px; z-index: 3; pointer-events: none; display: block; }}
    .footer-bar {{
      position: absolute; left: 206px; right: 38px; bottom: 11px; z-index: 5;
      display: flex; align-items: center; justify-content: space-between;
      color: rgba(255, 253, 248, 0.96); font-size: 13px; font-weight: 600; letter-spacing: 0.2px;
    }}
    .footer-brand {{ display: inline-flex; align-items: center; gap: 9px; font-weight: 800; color: #FFFDF8; }}
    .footer-zh {{ font-family: 'Noto Sans TC', 'Microsoft JhengHei', sans-serif; font-weight: 700; color: #F6D899; letter-spacing: 1px; }}
    .footer-sep {{ opacity: 0.45; }}
    .footer-cta {{ color: #FBE4B4; font-weight: 700; }}
  </style>
</head>
<body>
  <div class="poster">
    <div class="bg-grid"></div>

    <svg class="bg-decor" viewBox="0 0 1200 {canvas_height}" preserveAspectRatio="none" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M-20 88 C62 110, 128 158, 152 212 C110 198, 45 186, -20 202 Z" fill="#819E72" fill-opacity="0.22"/>
      <path d="M-30 148 C48 164, 118 206, 150 264 C96 254, 34 260, -30 288 Z" fill="#587D5B" fill-opacity="0.10"/>
      <g opacity="0.9">
        <g transform="translate(768, 22) scale(0.68)">
          <circle cx="0" cy="-10" r="7" fill="#F6C395"/><circle cx="9.5" cy="-3" r="7" fill="#F2AD73"/>
          <circle cx="6" cy="8" r="7" fill="#ED9B4C"/><circle cx="-6" cy="8" r="7" fill="#F2AD73"/>
          <circle cx="-9.5" cy="-3" r="7" fill="#F6C395"/><circle cx="0" cy="0" r="3" fill="#D9621C"/>
        </g>
        <g transform="translate(1166, 114) scale(0.75)">
          <circle cx="0" cy="-10" r="7" fill="#F6C395"/><circle cx="9.5" cy="-3" r="7" fill="#F2AD73"/>
          <circle cx="6" cy="8" r="7" fill="#ED9B4C"/><circle cx="-6" cy="8" r="7" fill="#F2AD73"/>
          <circle cx="-9.5" cy="-3" r="7" fill="#F6C395"/><circle cx="0" cy="0" r="3" fill="#D9621C"/>
        </g>
        <ellipse cx="732" cy="48" rx="5.5" ry="2.8" transform="rotate(-24 732 48)" fill="#ED9B4C" opacity="0.7"/>
        <ellipse cx="1116" cy="108" rx="5" ry="2.6" transform="rotate(26 1116 108)" fill="#F2AD73" opacity="0.72"/>
        <ellipse cx="1182" cy="82" rx="4.2" ry="2.2" transform="rotate(-18 1182 82)" fill="#ED9B4C" opacity="0.65"/>
      </g>
      <path d="M930 {canvas_height - 52} Q1065 {canvas_height - 110} 1215 {canvas_height - 80} L1215 {canvas_height} L930 {canvas_height} Z" fill="#DDE6D6" fill-opacity="0.68"/>
    </svg>

    <div class="content">
      <header class="top-bar">
        <div class="brand-lockup">
          <div class="brand-logo-wrap">{brand_logo_img}</div>
          <div class="brand-text">
            <div class="brand-name">{brand_name}</div>
            <div class="brand-sub-row">
              <span class="brand-zh-pill">{brand_zh}</span>
              <span class="brand-tagline">{brand_tagline}</span>
            </div>
          </div>
        </div>
        <div class="announce-wrap">
          <div class="announce-pill">{announce_badge}</div>
          <svg class="announce-megaphone" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            <g transform="rotate(-14 32 32)">
              <path d="M51 15 L58 10" stroke="#E57227" stroke-width="3.4" stroke-linecap="round"/>
              <path d="M54 25 L62 24" stroke="#ED9B4C" stroke-width="3.2" stroke-linecap="round"/>
              <path d="M52 35 L59 39" stroke="#E57227" stroke-width="3.2" stroke-linecap="round"/>
              <rect x="20" y="34" width="7.5" height="16" rx="3.5" transform="rotate(14 20 34)" fill="#224E3B"/>
              <path d="M16 25 L43 13 C45 12.2 47 13.7 47 15.8 L47 38.2 C47 40.3 45 41.8 43 41 L16 33 Z" fill="#EA8438" stroke="#FFFDF8" stroke-width="2.2" stroke-linejoin="round"/>
              <ellipse cx="45.5" cy="27" rx="4.2" ry="13.5" fill="#FBE2A4" stroke="#D55D18" stroke-width="2"/>
              <rect x="11" y="23.5" width="9" height="11" rx="4" fill="#224E3B" stroke="#FFFDF8" stroke-width="1.8"/>
            </g>
          </svg>
        </div>
      </header>

      <section class="hero">
        <div class="uni-emblem-col">
          <div class="stust-logo-badge">{uni_logo_img}</div>
          <div class="uni-zh">{html.escape(zh_name)}</div>
          <div class="uni-acronym">{html.escape(acronym)}</div>
        </div>
        <div class="hero-divider"></div>
        <div class="uni-title-col">
          <div class="uni-kicker">{html.escape(vi_prefix)}</div>
          <div class="uni-main-line">
            <span class="uni-name-highlight">{html.escape(vi_highlight)}</span>
            <span class="uni-name-code">({html.escape(acronym)})</span>
          </div>
          <div class="uni-address">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z" fill="#224E3B"/>
              <circle cx="12" cy="9" r="2.8" fill="#FBE2A4"/>
            </svg>
            <span>{html.escape(address)}</span>
          </div>
        </div>
      </section>

      <section class="summary-strip">{pills_html}</section>

      <section class="main-grid">
        <div class="left-col">
          {card1_html}
          {card2_html}
        </div>
        {card3_html}
      </section>

      {card4_html}
    </div>

    {vignette_block}

    <svg class="bottom-hills" viewBox="0 0 1200 86" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M0 30 C230 12, 460 36, 720 22 C940 10, 1080 14, 1200 24 L1200 86 L0 86 Z" fill="#819E72"/>
      <path d="M0 40 C260 22, 500 46, 760 32 C960 21, 1095 24, 1200 34 L1200 40 C1095 30, 960 27, 760 38 C500 52, 260 28, 0 46 Z" fill="#FCF6EA" fill-opacity="0.9"/>
      <path d="M0 45 C260 27, 500 51, 760 37 C960 26, 1095 29, 1200 39 L1200 86 L0 86 Z" fill="#224E3B"/>
      <path d="M980 86 C1065 68, 1140 62, 1200 64 L1200 86 Z" fill="#ED9B4C" fill-opacity="0.22"/>
    </svg>

    <footer class="footer-bar">
      <div class="footer-brand">
        <span>{brand_name}</span>
        <span class="footer-sep">·</span>
        <span class="footer-zh">{brand_zh}</span>
        <span class="footer-sep">|</span>
        <span>{brand_motto}</span>
      </div>
      <div class="footer-cta">{footer_cta}</div>
    </footer>
  </div>
</body>
</html>
"""
    html_path = edit_dir / "poster.html"
    html_path.write_text(doc, encoding="utf-8")
    return html_path


def _launch_browser(playwright):
    launch_args = ["--disable-extensions", "--disable-background-timer-throttling"]
    for ch in ("msedge", "chrome", None):
        try:
            kwargs: Dict[str, Any] = {"headless": True, "args": launch_args}
            if ch:
                kwargs["channel"] = ch
            return playwright.chromium.launch(**kwargs)
        except Exception:
            continue
    raise RuntimeError("Could not launch Edge/Chrome/Chromium via Playwright.")


def _measure_layout(page) -> Dict[str, Any]:
    return page.evaluate(
        """() => {
            const poster = document.querySelector('.poster').getBoundingClientRect();
            const tl = document.querySelector('.timeline-row').getBoundingClientRect();
            const hills = document.querySelector('.bottom-hills').getBoundingClientRect();
            const footer = document.querySelector('.footer-bar').getBoundingClientRect();
            const vigEl = document.querySelector('.campus-vignette img');
            const vig = vigEl ? vigEl.getBoundingClientRect() : null;
            const firstPill = document.querySelector('.t-pill')?.getBoundingClientRect() || null;
            const heroLine = document.querySelector('.uni-main-line')?.getBoundingClientRect() || null;
            const cards = [...document.querySelectorAll('.card')].map(el => {
                const r = el.getBoundingClientRect();
                return { right: Math.round(r.right), bottom: Math.round(r.bottom) };
            });
            const fonts = [...new Set([...document.fonts].filter(f => f.status === 'loaded').map(f => f.family))];
            return {
                posterW: Math.round(poster.width),
                posterH: Math.round(poster.height),
                timelineBottom: Math.round(tl.bottom),
                hillsTop: Math.round(hills.top),
                footerTop: Math.round(footer.top),
                vigRight: vig ? Math.round(vig.right) : 0,
                firstPillLeft: firstPill ? Math.round(firstPill.left) : 9999,
                heroRight: heroLine ? Math.round(heroLine.right) : 0,
                maxCardRight: Math.max(...cards.map(c => c.right)),
                fontsLoaded: fonts,
            };
        }"""
    )


def render_poster(
    project_dir: Union[str, Path],
    aspect: str = "auto",
    scale: int = 2,
    skip_preflight: bool = False,
) -> Dict[str, Any]:
    """Build `edit/poster.html`, calibrate height, and export crisp 2x Retina PNG to `exports/`."""
    project_dir = Path(project_dir)
    data_path = project_dir / "edit" / "poster-data.json"
    if not data_path.is_file():
        raise FileNotFoundError(f"Missing poster-data.json at {data_path}")

    data: Dict[str, Any] = json.loads(data_path.read_text(encoding="utf-8"))
    audit = audit_poster_data(project_dir, data)
    for w in audit["warnings"]:
        print(f"[PREFLIGHT WARNING] {w}")
    if not audit["passed"] and not skip_preflight:
        for e in audit["errors"]:
            print(f"[PREFLIGHT ERROR] {e}")
        raise RuntimeError(
            f"Poster preflight failed with {len(audit['errors'])} error(s). Fix them before rendering."
        )

    aspect_norm = str(aspect or (data.get("layout") or {}).get("aspect") or "auto").strip().lower()
    fixed_heights = {"4:5": 1500, "1:1": 1200, "9:16": 2134}
    initial_h = fixed_heights.get(aspect_norm, 1280)

    html_path = build_poster_html(project_dir, data, canvas_height=initial_h)
    exports_dir = project_dir / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    out_name = str(data.get("output_filename") or f"{project_dir.name}.png")
    if not out_name.lower().endswith(".png"):
        out_name += ".png"
    out_png = exports_dir / out_name

    with sync_playwright() as p:
        browser = _launch_browser(p)
        page = browser.new_page(viewport={"width": 1200, "height": initial_h}, device_scale_factor=scale)
        page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(1200)
        metrics = _measure_layout(page)

        # Auto-calibrate height so Card 4 ALWAYS floats ~36px cleanly above the rolling sage hills
        if aspect_norm == "auto":
            target_h = max(1240, int(math.ceil((metrics["timelineBottom"] + 114) / 2.0) * 2))
            if abs(target_h - initial_h) >= 4:
                html_path = build_poster_html(project_dir, data, canvas_height=target_h)
                page.set_viewport_size({"width": 1200, "height": target_h})
                page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
                page.evaluate("() => document.fonts.ready")
                page.wait_for_timeout(800)
                metrics = _measure_layout(page)

        page.screenshot(path=str(out_png), type="png", full_page=False)
        browser.close()

    im = Image.open(out_png)
    metrics["export_png"] = str(out_png)
    metrics["pixel_width"] = im.size[0]
    metrics["pixel_height"] = im.size[1]
    metrics["file_kb"] = round(out_png.stat().st_size / 1024.0, 1)
    metrics["preflight"] = audit

    metrics_path = project_dir / "edit" / "render-metrics.json"
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Exported poster PNG: {out_png} ({im.size[0]}x{im.size[1]}, {metrics['file_kb']} KB)")
    print(
        f"Layout check: posterH={metrics['posterH']}, timelineBottom={metrics['timelineBottom']}, "
        f"hillsTop={metrics['hillsTop']}, vigClearance={metrics['firstPillLeft'] - metrics['vigRight']}px"
    )
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a Taiwan Chinese Lab university admission poster.")
    parser.add_argument("--project", required=True, help="Project directory under contents/posters/<slug>")
    parser.add_argument("--aspect", default="auto", choices=["auto", "4:5", "1:1", "9:16"])
    parser.add_argument("--scale", type=int, default=2, help="Device scale factor (default 2 = 2400px wide)")
    parser.add_argument("--skip-preflight", action="store_true")
    args = parser.parse_args()
    render_poster(args.project, aspect=args.aspect, scale=args.scale, skip_preflight=args.skip_preflight)


if __name__ == "__main__":
    main()
