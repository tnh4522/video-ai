"""Automated post-export qualification gate for Taiwan Chinese Lab posters."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Union

from PIL import Image

from shared.taiwan_uni_poster.assets import audit_poster_data


def qualify_poster(project_dir: Union[str, Path]) -> Dict[str, Any]:
    """Validate rendered poster PNG, layout geometry, fonts, Traditional Chinese, and official sources."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    metrics_path = edit_dir / "render-metrics.json"
    data_path = edit_dir / "poster-data.json"

    errors: List[str] = []
    warnings: List[str] = []

    if not data_path.is_file():
        errors.append(f"Missing poster-data.json at {data_path}")
        data: Dict[str, Any] = {}
    else:
        data = json.loads(data_path.read_text(encoding="utf-8"))

    preflight = audit_poster_data(project_dir, data) if data else {"passed": False, "errors": errors, "warnings": []}
    errors.extend(preflight.get("errors") or [])
    warnings.extend(preflight.get("warnings") or [])

    render_metrics: Dict[str, Any] = {}
    if not metrics_path.is_file():
        errors.append("Missing edit/render-metrics.json — run render.py first.")
    else:
        render_metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    # Check PNG existence & Retina dimensions
    export_png = Path(render_metrics.get("export_png") or "")
    if not export_png.is_file():
        pngs = sorted((project_dir / "exports").glob("*.png")) if (project_dir / "exports").is_dir() else []
        if pngs:
            export_png = pngs[0]
        else:
            errors.append("Missing exported PNG inside exports/.")

    pixel_size = (0, 0)
    if export_png.is_file():
        im = Image.open(export_png)
        pixel_size = im.size
        if im.size[0] < 2400:
            errors.append(f"Poster width {im.size[0]}px < 2400px (yêu cầu xuất tối thiểu 2x Retina).")

    # Geometry checks
    if render_metrics:
        poster_w = int(render_metrics.get("posterW") or 1200)
        tl_bottom = int(render_metrics.get("timelineBottom") or 0)
        hills_top = int(render_metrics.get("hillsTop") or 0)
        vig_right = int(render_metrics.get("vigRight") or 0)
        first_pill_left = int(render_metrics.get("firstPillLeft") or 9999)
        max_card_right = int(render_metrics.get("maxCardRight") or 0)
        hero_right = int(render_metrics.get("heroRight") or 0)
        fonts = set(render_metrics.get("fontsLoaded") or [])

        if tl_bottom > hills_top - 12:
            errors.append(
                f"Card 4 timelineBottom ({tl_bottom}px) quá sát/đè lên dải đồi bottom-hills ({hills_top}px)."
            )
        if vig_right > first_pill_left - 2:
            errors.append(
                f"Campus vignette (right={vig_right}px) đè lên mốc đầu tiên của Timeline (left={first_pill_left}px)."
            )
        if max_card_right > poster_w - 20:
            errors.append(f"Card tràn lề phải ({max_card_right}px / {poster_w}px).")
        if hero_right > poster_w - 24:
            errors.append(f"Tiêu đề trường tràn lề phải ({hero_right}px / {poster_w}px).")
        if "Be Vietnam Pro" not in fonts:
            warnings.append("Font 'Be Vietnam Pro' chưa nạp từ mạng — đã fallback sang font cục bộ.")
        if "Noto Sans TC" not in fonts:
            warnings.append("Font 'Noto Sans TC' chưa xác nhận nạp — kiểm tra chữ Phồn thể khi mở ảnh QA.")

    passed = len(errors) == 0
    result = {
        "auto_checks_passed": passed,
        "export_png": str(export_png) if export_png.is_file() else None,
        "pixel_size": list(pixel_size),
        "errors": errors,
        "warnings": warnings,
        "layout": {
            k: render_metrics.get(k)
            for k in ("posterW", "posterH", "timelineBottom", "hillsTop", "vigRight", "firstPillLeft", "fontsLoaded")
            if k in render_metrics
        },
    }

    qa_path = edit_dir / "qa-metrics.json"
    qa_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    status_tag = "PASS" if passed else "FAIL"
    print(f"[POSTER QA: {status_tag}] {export_png.name if export_png.is_file() else 'NO PNG'} ({pixel_size[0]}x{pixel_size[1]})")
    for w in warnings:
        print(f"  [WARN] {w}")
    for e in errors:
        print(f"  [ERR]  {e}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Qualify a rendered Taiwan Chinese Lab poster.")
    parser.add_argument("--project", required=True, help="Project directory under contents/posters/<slug>")
    args = parser.parse_args()
    res = qualify_poster(args.project)
    if not res["auto_checks_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
