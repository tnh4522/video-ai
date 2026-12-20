"""Shared high-impact 1080x1920 video cover generator for d:\\video-ai exports.

Produces `exports/<project-slug>-cover.jpg` via headless Playwright so every video
export ships with a scroll-stopping, grid-safe (9:16 + 4:5/1:1 center-crop safe)
thumbnail matching its template aesthetic.
"""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any, Dict, List, Optional

from playwright.sync_api import sync_playwright

WIDTH = 1080
HEIGHT = 1920
LOGO_PATH = Path(r"D:\video-ai\channel\taiwan-chinese-lab\Taiwan Chinese Lab Logo.png")


def _logo_data_uri() -> str:
    if LOGO_PATH.exists():
        b64 = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    return ""


def build_chalkboard_cover_html(spec: Dict[str, Any]) -> str:
    """Build a 1080x1920 classroom chalkboard poster cover HTML."""
    logo_uri = _logo_data_uri()
    kicker = spec.get("kicker", "TIẾNG TRUNG PHỒN THỂ · 台灣華語")
    headline_top = spec["headline_top"]
    headline_accent = spec["headline_accent"]
    trap_label = spec.get("trap_label", "Đừng chỉ nói:")
    trap_hanzi = spec["trap_hanzi"]
    chips: List[Dict[str, str]] = spec["chips"]
    footer_tag = spec.get("footer_tag", "Chuẩn người Đài 100%  ·  Nghe & Đọc theo")
    doodle_svg = spec.get("doodle_svg", "")

    chips_html = "\n".join(
        f"""
        <div class="chip">
          <span class="chip-zh">{c['zh']}</span>
          <span class="chip-py">{c['py']}</span>
        </div>"""
        for c in chips
    )

    logo_block = (
        f"""
      <div class="brand-badge">
        <div class="logo-circle">
          <img src="{logo_uri}" alt="Taiwan Chinese Lab" />
        </div>
        <div class="brand-text">
          <div class="brand-en">Taiwan Chinese Lab</div>
          <div class="brand-zh">台灣中文研究室 · 繁體華語</div>
        </div>
      </div>"""
        if logo_uri
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background: #0F1913;
    font-family: 'Segoe UI', -apple-system, sans-serif;
  }}
  .board {{
    position: relative;
    width: 1080px;
    height: 1920px;
    border: 22px solid #6B4726;
    background: radial-gradient(ellipse at 50% 44%, #2A4534 0%, #192B20 60%, #0F1913 100%);
    box-shadow: inset 0 0 0 3px #8A5E36, inset 0 0 42px rgba(0, 0, 0, 0.72);
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 58px 56px 54px;
  }}
  .dust {{
    position: absolute;
    inset: 0;
    opacity: 0.07;
    background-image:
      radial-gradient(#DCE5DC 1.1px, transparent 1.1px),
      radial-gradient(#D4B951 0.9px, transparent 0.9px);
    background-size: 34px 34px, 53px 53px;
    background-position: 0 0, 17px 21px;
    pointer-events: none;
  }}
  .brand-badge {{
    width: 100%;
    display: flex;
    align-items: center;
    gap: 20px;
    padding-bottom: 24px;
    border-bottom: 2px solid rgba(220, 229, 220, 0.14);
    z-index: 2;
  }}
  .logo-circle {{
    width: 96px;
    height: 96px;
    border-radius: 50%;
    overflow: hidden;
    border: 2.5px solid rgba(212, 185, 81, 0.55);
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
    flex-shrink: 0;
    background: #FCF7EA;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .logo-circle img {{
    width: 107%;
    height: 107%;
    object-fit: cover;
  }}
  .brand-en {{
    font-size: 32px;
    font-weight: 800;
    color: #DCE5DC;
    letter-spacing: 0.02em;
  }}
  .brand-zh {{
    margin-top: 4px;
    font-size: 24px;
    font-weight: 600;
    color: #A9B8AD;
    font-family: 'DFKai-SB', 'Microsoft JhengHei', serif;
  }}

  /* Center 1:1 / 4:5 grid-safe hero zone (y = 390..1530) */
  .hero-zone {{
    margin-top: 105px;
    width: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    z-index: 2;
  }}
  .kicker {{
    display: inline-block;
    padding: 10px 32px;
    border-radius: 999px;
    border: 2.5px solid #6FA4C4;
    color: #6FA4C4;
    font-size: 28px;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    background: rgba(15, 25, 19, 0.45);
  }}
  .headline-top {{
    margin-top: 34px;
    font-size: 72px;
    font-weight: 900;
    line-height: 1.14;
    color: #DCE5DC;
    text-shadow: 0 3px 14px rgba(0, 0, 0, 0.42);
  }}
  .headline-accent {{
    margin-top: 10px;
    font-size: 76px;
    font-weight: 900;
    line-height: 1.14;
    color: #D4B951;
    text-shadow: 0 3px 16px rgba(0, 0, 0, 0.48);
  }}
  .wavy {{
    margin-top: 18px;
    width: 680px;
    height: 18px;
  }}

  .contrast-row {{
    margin-top: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 34px;
    width: 100%;
  }}
  .trap-box {{
    position: relative;
    padding: 24px 44px 28px;
    border-radius: 28px;
    border: 3.5px dashed #DF7370;
    background: rgba(223, 115, 112, 0.09);
  }}
  .trap-label {{
    font-size: 28px;
    font-weight: 700;
    color: #DF7370;
    margin-bottom: 6px;
  }}
  .trap-hanzi {{
    position: relative;
    display: inline-block;
    font-family: 'DFKai-SB', 'BiauKai', 'Microsoft JhengHei', serif;
    font-size: 112px;
    font-weight: 700;
    color: #DCE5DC;
    line-height: 1.08;
    padding: 0 10px;
  }}
  .strike-line {{
    position: absolute;
    left: -6px;
    right: -6px;
    top: 52%;
    height: 8px;
    background: #DF7370;
    border-radius: 6px;
    transform: rotate(-8deg);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.45);
  }}
  .doodle-wrap {{
    width: 185px;
    height: 185px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}

  .chips-grid {{
    margin-top: 52px;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 20px;
    max-width: 940px;
  }}
  .chip {{
    padding: 18px 32px;
    border-radius: 24px;
    border: 3px solid #82BD92;
    background: rgba(130, 189, 146, 0.11);
    display: flex;
    flex-direction: column;
    align-items: center;
    min-width: 265px;
  }}
  .chip-zh {{
    font-family: 'DFKai-SB', 'BiauKai', 'Microsoft JhengHei', serif;
    font-size: 62px;
    font-weight: 700;
    color: #DCE5DC;
    line-height: 1.12;
  }}
  .chip-py {{
    margin-top: 4px;
    font-size: 26px;
    font-weight: 700;
    color: #D4B951;
  }}

  .footer-pill {{
    margin-top: auto;
    margin-bottom: 42px;
    padding: 16px 42px;
    border-radius: 999px;
    background: rgba(212, 185, 81, 0.14);
    border: 2.5px solid rgba(212, 185, 81, 0.55);
    color: #D4B951;
    font-size: 31px;
    font-weight: 800;
    z-index: 2;
  }}

  .chalk-ledge {{
    position: absolute;
    bottom: -18px;
    left: 0;
    right: 0;
    height: 12px;
    pointer-events: none;
  }}
</style>
</head>
<body>
  <div class="board">
    <div class="dust"></div>
    {logo_block}

    <div class="hero-zone">
      <div class="kicker">{kicker}</div>
      <div class="headline-top">{headline_top}</div>
      <div class="headline-accent">{headline_accent}</div>
      <svg class="wavy" viewBox="0 0 680 18" fill="none">
        <path d="M4 9 Q 30 2, 56 9 T 108 9 T 160 9 T 212 9 T 264 9 T 316 9 T 368 9 T 420 9 T 472 9 T 524 9 T 576 9 T 628 9 T 676 9"
              stroke="#D4B951" stroke-width="5" stroke-linecap="round" />
      </svg>

      <div class="contrast-row">
        <div class="trap-box">
          <div class="trap-label">{trap_label}</div>
          <div class="trap-hanzi">
            {trap_hanzi}
            <span class="strike-line"></span>
          </div>
        </div>
        {f'<div class="doodle-wrap">{doodle_svg}</div>' if doodle_svg else ''}
      </div>

      <div class="chips-grid">
        {chips_html}
      </div>
    </div>

    <div class="footer-pill">★ {footer_tag}</div>
  </div>
</body>
</html>
"""


def build_vocab_quiz_cover_html(spec: Dict[str, Any]) -> str:
    """Build a 1080x1920 frosted-glass Taiwan Vocab Quiz cover HTML."""
    bg_path: Path = spec["bg_image"]
    bg_b64 = base64.b64encode(bg_path.read_bytes()).decode("ascii")
    bg_uri = f"data:image/jpeg;base64,{bg_b64}"
    pill_text = spec["pill_text"]
    title_top = spec["title_top"]
    title_gold = spec["title_gold"]
    featured_hanzi = spec["featured_hanzi"]
    featured_meta = spec["featured_meta"]
    word_pills: List[str] = spec["word_pills"]

    pills_html = "".join(f'<span class="w-pill">{w}</span>' for w in word_pills)

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    font-family: 'Segoe UI', -apple-system, sans-serif;
    background: #0b0d14;
    color: #FFFFFF;
  }}
  .stage {{
    position: relative;
    width: 1080px;
    height: 1920px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 0 64px;
  }}
  .bg {{
    position: absolute;
    inset: -40px;
    background-image: url('{bg_uri}');
    background-size: cover;
    background-position: center;
    filter: saturate(0.45) brightness(0.62);
  }}
  .vignette {{
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse at 50% 48%, rgba(12, 16, 26, 0.20) 0%, rgba(8, 10, 18, 0.72) 100%);
  }}
  .pill {{
    position: relative;
    z-index: 2;
    padding: 16px 46px;
    border-radius: 999px;
    background: linear-gradient(90deg, #2F7CF6 0%, #9CA078 52%, #F4B41A 100%);
    font-size: 31px;
    font-weight: 800;
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45);
  }}
  .card {{
    position: relative;
    z-index: 2;
    margin-top: 40px;
    width: 952px;
    padding: 64px 56px 60px;
    border-radius: 44px;
    background: rgba(22, 24, 38, 0.88);
    border: 2px solid rgba(255, 255, 255, 0.14);
    box-shadow: 0 26px 64px rgba(0, 0, 0, 0.58);
    text-align: center;
  }}
  .t-top {{
    font-size: 58px;
    font-weight: 900;
    line-height: 1.16;
  }}
  .t-gold {{
    margin-top: 10px;
    font-size: 62px;
    font-weight: 900;
    color: #FBB514;
    line-height: 1.15;
  }}
  .hero-zh {{
    margin-top: 38px;
    font-family: 'Microsoft JhengHei', 'Noto Sans TC', sans-serif;
    font-size: 148px;
    font-weight: 900;
    color: #3580FA;
    letter-spacing: 0.06em;
    line-height: 1.1;
    text-shadow: 0 8px 26px rgba(53, 128, 250, 0.35);
  }}
  .hero-meta {{
    margin-top: 14px;
    font-size: 34px;
    font-weight: 700;
    color: #D5DBE8;
  }}
  .pills-row {{
    margin-top: 42px;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 16px;
  }}
  .w-pill {{
    padding: 12px 28px;
    border-radius: 999px;
    background: rgba(251, 181, 20, 0.15);
    border: 2px solid rgba(251, 181, 20, 0.55);
    color: #FBB514;
    font-family: 'Microsoft JhengHei', sans-serif;
    font-size: 34px;
    font-weight: 800;
  }}
  .badge-3s {{
    position: relative;
    z-index: 2;
    margin-top: 40px;
    padding: 16px 44px;
    border-radius: 999px;
    background: rgba(24, 24, 38, 0.88);
    border: 2px solid rgba(53, 128, 250, 0.6);
    font-size: 31px;
    font-weight: 800;
    color: #FFFFFF;
  }}
  .flag-chip {{
    display: inline-flex;
    align-items: center;
    gap: 12px;
    vertical-align: middle;
    margin-left: 8px;
  }}
  .flag-svg {{
    width: 36px;
    height: 36px;
    border-radius: 50%;
    box-shadow: 0 3px 8px rgba(0, 0, 0, 0.45);
  }}
</style>
</head>
<body>
  <div class="stage">
    <div class="bg"></div>
    <div class="vignette"></div>
    <div class="pill">{pill_text}</div>
    <div class="card">
      <div class="t-top">{title_top}</div>
      <div class="t-gold">{title_gold}</div>
      <div class="hero-zh">{featured_hanzi}</div>
      <div class="hero-meta">{featured_meta}</div>
      <div class="pills-row">{pills_html}</div>
    </div>
    <div class="badge-3s">
      Thử thách phản xạ 3 giây ·
      <span class="flag-chip">
        <svg class="flag-svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="32" fill="#DA251D"/><polygon points="32,13 36.7,27.3 51.7,27.3 39.5,36.2 44.2,50.5 32,41.6 19.8,50.5 24.5,36.2 12.3,27.3 27.3,27.3" fill="#FFFF00"/></svg>
        →
        <svg class="flag-svg" viewBox="0 0 64 64"><defs><clipPath id="twc"><circle cx="32" cy="32" r="32"/></clipPath></defs><g clip-path="url(#twc)"><rect width="64" height="64" fill="#FE0000"/><rect width="34" height="34" fill="#000095"/><circle cx="18" cy="18" r="9.5" fill="#FFFFFF"/><circle cx="18" cy="18" r="7.2" fill="#000095"/><circle cx="18" cy="18" r="5.5" fill="#FFFFFF"/></g></svg>
      </span>
    </div>
  </div>
</body>
</html>
"""


def render_cover_html_to_jpg(html_content: str, out_jpg: Path, width: int = WIDTH, height: int = HEIGHT) -> Path:
    """Render an HTML cover string to `out_jpg` at exact FullHD+ pixel resolution."""
    if min(width, height) < 1080 or width % 2 != 0 or height % 2 != 0:
        raise ValueError(f"Cover dimensions {width}x{height} violate FullHD (min 1080p) standard")
    out_jpg = Path(out_jpg)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.set_content(html_content, wait_until="load")
        page.evaluate("() => document.fonts && document.fonts.ready ? document.fonts.ready : true")
        page.wait_for_timeout(120)
        jpg_bytes = page.screenshot(type="jpeg", quality=95)
        browser.close()
    out_jpg.write_bytes(jpg_bytes)
    return out_jpg
