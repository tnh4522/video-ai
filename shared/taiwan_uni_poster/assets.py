"""Asset resolution, brand circular logo masking, Traditional Chinese guard, and data preflight."""

from __future__ import annotations

import html
import json
import re
import shutil
import unicodedata
from collections import deque
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple, Union

import numpy as np
from PIL import Image, ImageDraw

from shared.zh_tw_chalkboard.assets import FORBIDDEN_SIMPLIFIED

PACKAGE_DIR = Path(__file__).resolve().parent
RESOURCES_DIR = PACKAGE_DIR / "resources"
WORKSPACE_ROOT = PACKAGE_DIR.parents[1]
TAIWAN_DATA_PATH = WORKSPACE_ROOT / "shared" / "taiwan_uni_explorer" / "resources" / "taiwan_data.json"
DEFAULT_CHANNEL_DIR = WORKSPACE_ROOT / "channel" / "taiwan-chinese-lab"
SOURCES_IMAGES_DIR = WORKSPACE_ROOT / "sources" / "images"

PLACEHOLDER_PATTERNS = [
    r"\bTBD\b",
    r"\bTODO\b",
    r"\bXXX\b",
    r"\[điền",
    r"\[cập nhật",
    r"<điền",
    r"\{\{",
]


def slugify_ascii(text: str) -> str:
    """Convert Vietnamese / Unicode text into clean ASCII lowercase kebab-case slug."""
    s = str(text or "").strip().replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-") or "poster"


def load_university_presets() -> Dict[str, Dict[str, Any]]:
    if not TAIWAN_DATA_PATH.is_file():
        return {}
    data = json.loads(TAIWAN_DATA_PATH.read_text(encoding="utf-8"))
    return data.get("universities") or {}


def find_university_preset(query: str) -> Optional[Dict[str, Any]]:
    """Match a university by acronym, Traditional Chinese, Vietnamese, or English name."""
    raw = str(query or "").strip()
    if not raw:
        return None
    presets = load_university_presets()
    upper = raw.upper()
    if upper in presets:
        return presets[upper]

    norm_q = slugify_ascii(raw)
    for acr, info in presets.items():
        if acr.lower() == norm_q:
            return info
        if raw == info.get("zh_name") or raw in str(info.get("zh_name", "")):
            return info
        for field in ("vi_name", "en_name"):
            val = str(info.get(field) or "")
            if val and (norm_q == slugify_ascii(val) or norm_q in slugify_ascii(val)):
                return info
    return None


def split_vi_university_name(vi_name: str) -> Tuple[str, str]:
    """Split Vietnamese university name into (prefix_kicker, bold_highlight_name)."""
    name = str(vi_name or "").strip()
    prefixes = [
        "Đại học Khoa học và Công nghệ Quốc lập",
        "Đại học Khoa học Kỹ thuật Quốc lập",
        "Đại học Khoa học và Công nghệ",
        "Đại học Khoa học Kỹ thuật",
        "Đại học Sư phạm Quốc lập",
        "Đại học Công nghệ Quốc lập",
        "Đại học Quốc lập",
        "Đại học Quốc gia",
        "Đại học Y khoa",
        "Đại học Y học",
        "Đại học Y dược",
        "Đại học",
    ]
    lower = name.lower()
    for p in prefixes:
        if lower.startswith(p.lower() + " "):
            prefix = name[: len(p)].strip()
            rest = name[len(p) :].strip()
            if rest:
                return prefix.upper(), rest.upper()
    return "ĐẠI HỌC ĐÀI LOAN", name.upper()


def format_rich_text(text: str) -> str:
    """Safely escape HTML and convert lightweight inline tokens into styled spans.

    Supported inline tokens:
    - `**text**` -> orange/persimmon accent bold (`<span class="hi">`)
    - `==text==` -> deep pine bold (`<span class="strong">`)
    - `~~text~~` -> muted secondary note (`<span class="muted">`)
    - `\n`       -> `<br />`
    """
    escaped = html.escape(str(text or ""), quote=True)
    escaped = re.sub(r"\*\*(.+?)\*\*", r'<span class="hi">\1</span>', escaped)
    escaped = re.sub(r"==(.+?)==", r'<span class="strong">\1</span>', escaped)
    escaped = re.sub(r"~~(.+?)~~", r'<span class="muted">\1</span>', escaped)
    escaped = escaped.replace("\n", "<br />")
    return escaped


def _walk_strings(obj: Any, path: str = "") -> Iterable[Tuple[str, str]]:
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in {"_comment", "source_url", "url", "logo_path", "vignette_path", "brand_logo_path"}:
                continue
            yield from _walk_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            yield from _walk_strings(item, f"{path}[{idx}]")


def verify_poster_traditional(data: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    """Return (errors, warnings) for Simplified Chinese characters inside poster data."""
    errors: List[str] = []
    warnings: List[str] = []
    for path, val in _walk_strings(data):
        bad = sorted({ch for ch in val if ch in FORBIDDEN_SIMPLIFIED})
        if bad:
            errors.append(f"{path}: chứa chữ Giản thể {bad} trong {val!r}")
    # Check official MOE 臺 in university.zh_name when 台 appears in formal university title
    zh_name = str((data.get("university") or {}).get("zh_name") or "")
    if "台" in zh_name:
        warnings.append(
            f"university.zh_name ({zh_name!r}) dùng '台' thay vì '臺' chính thức của Bộ Giáo dục Đài Loan — kiểm tra lại tên chính thức của trường."
        )
    return errors, warnings


def build_circular_brand_logo(src_logo: Path, dst_logo: Path) -> Path:
    """Tightly crop circular brush-ring brand logo with smooth 4x anti-aliased alpha transparency."""
    dst_logo.parent.mkdir(parents=True, exist_ok=True)
    if dst_logo.is_file() and dst_logo.stat().st_mtime >= src_logo.stat().st_mtime:
        return dst_logo

    logo = Image.open(src_logo).convert("RGBA")
    arr = np.array(logo)
    w, h = logo.size
    bg = arr[10, 10, :3].astype(int)
    dist = np.sqrt(np.sum((arr[:, :, :3].astype(int) - bg) ** 2, axis=2))
    ys, xs = np.where(dist > 25)
    if len(xs) > 0:
        pad = 6
        cx = (xs.min() + xs.max()) / 2.0
        cy = (ys.min() + ys.max()) / 2.0
        rad = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2.0 + pad
        x0, y0 = int(max(0, cx - rad)), int(max(0, cy - rad))
        x1, y1 = int(min(w, cx + rad)), int(min(h, cy + rad))
        cropped = logo.crop((x0, y0, x1, y1))
    else:
        cropped = logo

    cw, ch = cropped.size
    mask = Image.new("L", (cw * 4, ch * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, cw * 4 - 1, ch * 4 - 1), fill=255)
    mask = mask.resize((cw, ch), Image.Resampling.LANCZOS)
    cropped.putalpha(mask)
    cropped.save(dst_logo)
    return dst_logo


def strip_white_background(src_img: Path, dst_img: Path) -> Path:
    """Edge flood-fill white background removal with 2px feathering, preserving interior white windows."""
    dst_img.parent.mkdir(parents=True, exist_ok=True)
    if dst_img.is_file() and dst_img.stat().st_mtime >= src_img.stat().st_mtime:
        return dst_img

    im = Image.open(src_img).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    corners = np.vstack(
        [
            arr[:12, :12, :3].reshape(-1, 3),
            arr[:12, -12:, :3].reshape(-1, 3),
            arr[-12:, :12, :3].reshape(-1, 3),
            arr[-12:, -12:, :3].reshape(-1, 3),
        ]
    )
    bg = np.median(corners, axis=0)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3]
    dist = np.sqrt(np.sum((rgb - bg) ** 2, axis=2))

    visited = np.zeros((h, w), dtype=bool)
    bg_mask = np.zeros((h, w), dtype=bool)
    thresh_hard = 28.0
    q: deque[Tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if dist[y, x] < thresh_hard and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if dist[y, x] < thresh_hard and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        bg_mask[cy, cx] = True
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and dist[ny, nx] < thresh_hard:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(bg_mask, 0.0, 255.0)
    padded = np.pad(bg_mask, 2, mode="edge")
    near_bg = (
        padded[:-4, 2:-2]
        | padded[4:, 2:-2]
        | padded[2:-2, :-4]
        | padded[2:-2, 4:]
        | padded[1:-3, 2:-2]
        | padded[3:-1, 2:-2]
        | padded[2:-2, 1:-3]
        | padded[2:-2, 3:-1]
    )
    edge_zone = near_bg & (~bg_mask) & (dist < 62.0)
    alpha[edge_zone] = np.clip((dist[edge_zone] - 18.0) / 44.0, 0.0, 1.0) * 255.0
    arr[:, :, 3] = np.minimum(arr[:, :, 3], alpha)

    ys, xs = np.where(arr[:, :, 3] > 20)
    if len(xs) > 0:
        pad = 6
        x0, x1 = max(0, int(xs.min()) - pad), min(w, int(xs.max()) + pad)
        y0, y1 = max(0, int(ys.min()) - pad), min(h, int(ys.max()) + pad)
        arr = arr[y0:y1, x0:x1]

    Image.fromarray(arr.astype(np.uint8), mode="RGBA").save(dst_img)
    return dst_img


def resolve_university_logo(data: Dict[str, Any], project_dir: Path) -> Optional[Path]:
    """Locate official university logo in project assets or `sources/images/<ACRONYM>/`."""
    uni = data.get("university") or {}
    explicit = str(uni.get("logo_path") or "").strip()
    if explicit:
        cand = Path(explicit)
        if not cand.is_absolute():
            for base in (project_dir, WORKSPACE_ROOT):
                if (base / cand).is_file():
                    return base / cand
        elif cand.is_file():
            return cand

    acronym = str(uni.get("acronym") or "").strip().upper()
    candidates: List[Path] = []
    for ext in ("svg", "png", "webp", "jpg"):
        candidates.append(project_dir / "assets" / f"uni-logo.{ext}")
        if acronym:
            candidates.append(SOURCES_IMAGES_DIR / acronym / f"logo.{ext}")
            candidates.append(SOURCES_IMAGES_DIR / acronym / f"{acronym.lower()}-logo.{ext}")
    for c in candidates:
        if c.is_file():
            return c
    return None


def prepare_poster_assets(project_dir: Union[str, Path], data: Dict[str, Any]) -> Dict[str, Optional[str]]:
    """Copy/prepare circular brand logo, school logo, and transparent campus vignette into `assets/`."""
    project_dir = Path(project_dir)
    assets_dir = project_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    # 1. Brand circular logo
    brand = data.get("brand") or {}
    brand_logo_src = Path(brand.get("logo_path") or (DEFAULT_CHANNEL_DIR / "Taiwan Chinese Lab Logo.png"))
    if not brand_logo_src.is_absolute():
        brand_logo_src = WORKSPACE_ROOT / brand_logo_src
    brand_logo_rel: Optional[str] = None
    if brand_logo_src.is_file():
        dst = assets_dir / "brand-logo-circle.png"
        build_circular_brand_logo(brand_logo_src, dst)
        brand_logo_rel = "../assets/brand-logo-circle.png"

    # 2. Official university logo
    uni_logo_src = resolve_university_logo(data, project_dir)
    uni_logo_rel: Optional[str] = None
    if uni_logo_src and uni_logo_src.is_file():
        ext = uni_logo_src.suffix.lower() or ".png"
        dst = assets_dir / f"uni-logo{ext}"
        if uni_logo_src.resolve() != dst.resolve():
            shutil.copy2(uni_logo_src, dst)
        uni_logo_rel = f"../assets/uni-logo{ext}"

    # 3. Campus vignette (custom project override or shared flagship resource)
    custom_raw = assets_dir / "campus-vignette.png"
    custom_clean = assets_dir / "campus-vignette-clean.png"
    explicit_vig = str((data.get("layout") or {}).get("vignette_path") or "").strip()
    vignette_rel: Optional[str] = None

    if explicit_vig:
        vig_path = Path(explicit_vig)
        if not vig_path.is_absolute():
            vig_path = WORKSPACE_ROOT / vig_path
        if vig_path.is_file():
            if vig_path.name.endswith("-clean.png"):
                shutil.copy2(vig_path, custom_clean)
            else:
                strip_white_background(vig_path, custom_clean)
            vignette_rel = "../assets/campus-vignette-clean.png"
    elif custom_raw.is_file():
        strip_white_background(custom_raw, custom_clean)
        vignette_rel = "../assets/campus-vignette-clean.png"
    elif (RESOURCES_DIR / "campus-vignette-clean.png").is_file():
        shutil.copy2(RESOURCES_DIR / "campus-vignette-clean.png", custom_clean)
        vignette_rel = "../assets/campus-vignette-clean.png"

    return {
        "brand_logo_rel": brand_logo_rel,
        "uni_logo_rel": uni_logo_rel,
        "vignette_rel": vignette_rel,
    }


def audit_poster_data(project_dir: Union[str, Path], data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Run preflight schema, placeholder, Traditional Chinese, logo, and source-citation checks."""
    project_dir = Path(project_dir)
    data_path = project_dir / "edit" / "poster-data.json"
    if data is None:
        if not data_path.is_file():
            return {"passed": False, "errors": [f"Thiếu file {data_path}"], "warnings": []}
        data = json.loads(data_path.read_text(encoding="utf-8"))

    errors: List[str] = []
    warnings: List[str] = []

    # 1. Core university fields
    uni = data.get("university") or {}
    for req_key in ("vi_prefix", "vi_highlight", "zh_name", "acronym", "address"):
        if not str(uni.get(req_key) or "").strip():
            errors.append(f"Thiếu trường university.{req_key}")

    # 2. Official logo check
    if resolve_university_logo(data, project_dir) is None:
        acr = str(uni.get("acronym") or "<ACRONYM>").upper()
        errors.append(
            f"Thiếu logo chính thức của trường (sources/images/{acr}/logo.svg hoặc logo.png). Tải logo thật trước khi xuất bản."
        )

    # 3. Placeholder guard
    for path, val in _walk_strings(data):
        for pat in PLACEHOLDER_PATTERNS:
            if re.search(pat, val, flags=re.IGNORECASE):
                errors.append(f"{path}: còn chứa placeholder chưa điền ({val!r})")
                break

    # 4. Traditional Chinese guard
    tc_errors, tc_warnings = verify_poster_traditional(data)
    errors.extend(tc_errors)
    warnings.extend(tc_warnings)

    # 5. Summary pills (expect 3)
    pills = data.get("summary_pills") or []
    if len(pills) != 3:
        errors.append(f"summary_pills cần đúng 3 mục (hiện có {len(pills)})")

    # 6. Four sections integrity
    majors = data.get("majors_card") or {}
    if not (majors.get("groups") or []):
        errors.append("majors_card.groups không được để trống")

    reqs = data.get("requirements_card") or {}
    if len(reqs.get("items") or []) < 3:
        errors.append("requirements_card.items cần tối thiểu 3 điều kiện ghi danh thực tế")

    fees = data.get("fees_card") or {}
    if not (fees.get("tuition_rows") or []) and not fees.get("highlight_box"):
        errors.append("fees_card cần có bảng học phí (tuition_rows) hoặc mục học phí chính")
    if not str(fees.get("footnote") or "").strip():
        warnings.append("fees_card.footnote nên ghi rõ đơn vị tiền tệ (NTD) & năm học tham chiếu")

    timeline = data.get("timeline_card") or {}
    steps = timeline.get("steps") or []
    if not (3 <= len(steps) <= 6):
        errors.append(f"timeline_card.steps cần từ 3 đến 6 mốc thời gian (hiện có {len(steps)})")

    # 7. Source-notes citation gate
    source_notes = project_dir / "source-notes.md"
    if not source_notes.is_file():
        errors.append("Thiếu source-notes.md — bắt buộc lưu nguồn chính thức đã xác minh trước khi render.")
    else:
        src_text = source_notes.read_text(encoding="utf-8")
        urls = re.findall(r"https?://[^\s\)\]>\"']+", src_text)
        if not urls:
            errors.append("source-notes.md chưa có URL nguồn chính thức (https://...edu.tw/...).")
        elif not any(".edu.tw" in u.lower() or "studyintaiwan" in u.lower() for u in urls):
            warnings.append("source-notes.md chưa thấy URL tên miền .edu.tw — ưu tiên đối chiếu trực tiếp website trường.")

    return {
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }
