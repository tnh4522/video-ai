"""Unified source manifest audit, photo prep, circular brand logo & geo bundle builder."""

from __future__ import annotations

import base64
import hashlib
import json
import shutil
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

from PIL import Image, ImageDraw, ImageOps

PACKAGE_DIR = Path(__file__).resolve().parent
RESOURCES_DIR = PACKAGE_DIR / "resources"
WORKSPACE_ROOT = PACKAGE_DIR.parents[1]
SOURCES_IMAGES_ROOT = WORKSPACE_ROOT / "sources" / "images"
BRAND_LOGO_PATH = WORKSPACE_ROOT / "channel" / "taiwan-chinese-lab" / "Taiwan Chinese Lab Logo.png"
FONT_FILE = RESOURCES_DIR / "SourceSerif4.ttf"
OFL_FILE = RESOURCES_DIR / "OFL.txt"
TAIWAN_DATA_FILE = RESOURCES_DIR / "taiwan_data.json"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
LOGO_STEMS = ("logo", "emblem", "seal", "crest")


def load_taiwan_data() -> Dict[str, Any]:
    """Load the bundled Taiwan coastline, city labels, and university preset registry."""
    return json.loads(TAIWAN_DATA_FILE.read_text(encoding="utf-8"))


def resolve_university_preset(identifier: Optional[str]) -> Optional[Dict[str, Any]]:
    """Resolve a university preset by acronym or partial Vietnamese/English/Chinese name."""
    if not identifier:
        return None
    key = identifier.strip().upper()
    unis = load_taiwan_data().get("universities", {})
    if key in unis:
        return unis[key]
    needle = identifier.strip().lower()
    for code, entry in unis.items():
        haystack = " ".join(
            [
                code,
                entry.get("vi_name", ""),
                entry.get("en_name", ""),
                entry.get("zh_name", ""),
            ]
        ).lower()
        if needle in haystack:
            return entry
    return None


def _data_uri(blob: bytes, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(blob).decode('ascii')}"


def build_brand_logo_uri(
    logo_path: Path = BRAND_LOGO_PATH,
    size: int = 360,
    radius_ratio: float = 0.47,
) -> str:
    """Clip `Taiwan Chinese Lab Logo.png` to an anti-aliased circle (strips cream corners)."""
    if not logo_path.is_file():
        raise FileNotFoundError(f"Brand logo not found: {logo_path}")
    with Image.open(logo_path) as raw:
        im = ImageOps.exif_transpose(raw).convert("RGBA")
        w, h = im.size
        cx, cy = w / 2.0, h / 2.0
        r = min(w, h) * radius_ratio
        # Supersample mask 2x for crisp anti-aliased circle edge
        mask_hi = Image.new("L", (w * 2, h * 2), 0)
        ImageDraw.Draw(mask_hi).ellipse(
            ((cx - r) * 2, (cy - r) * 2, (cx + r) * 2, (cy + r) * 2),
            fill=255,
        )
        mask = mask_hi.resize((w, h), Image.Resampling.LANCZOS)
        im.putalpha(mask)
        bbox = mask.getbbox()
        if bbox:
            im = im.crop(bbox)
        im.thumbnail((size, size), Image.Resampling.LANCZOS)
        buf = BytesIO()
        im.save(buf, format="PNG", optimize=True)
        return _data_uri(buf.getvalue(), "image/png")


def build_custom_crest_uri(hanzi: str = "留學", subtitle: str = "TAIWAN STUDY") -> str:
    """Build a crisp fallback SVG vector crest for thematic study-abroad episodes."""
    safe_zh = hanzi.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    safe_sub = subtitle.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <circle cx="128" cy="128" r="118" fill="#1b3a2b" stroke="#d4b951" stroke-width="6"/>
  <circle cx="128" cy="128" r="106" fill="none" stroke="#82bd92" stroke-width="2" stroke-dasharray="6 5"/>
  <polygon points="128,44 202,78 128,112 54,78" fill="#e8c670" stroke="#eff1e2" stroke-width="3" stroke-linejoin="round"/>
  <path d="M84,94 L84,124 C84,138 172,138 172,124 L172,94" fill="#2e6b52" stroke="#eff1e2" stroke-width="3"/>
  <line x1="194" y1="82" x2="194" y2="124" stroke="#e8c670" stroke-width="4" stroke-linecap="round"/>
  <circle cx="194" cy="128" r="6" fill="#e8c670"/>
  <text x="128" y="182" text-anchor="middle" fill="#eff1e2" font-size="44" font-weight="700" font-family="Microsoft JhengHei, sans-serif">{safe_zh}</text>
  <text x="128" y="212" text-anchor="middle" fill="#e8c670" font-size="18" font-weight="700" font-family="Segoe UI, sans-serif" letter-spacing="2">{safe_sub}</text>
</svg>"""
    return _data_uri(svg.encode("utf-8"), "image/svg+xml")


def _normalize_manifest_item(item: Dict[str, Any], folder_name: str = "") -> Optional[Tuple[str, Dict[str, Any]]]:
    fname = item.get("filename") or item.get("file")
    if not fname or not isinstance(fname, str):
        return None
    normalized = {
        "filename": fname,
        "subject": str(item.get("subject") or ""),
        "source": str(item.get("source") or item.get("source_page") or ""),
        "image": str(item.get("image") or item.get("image_url") or ""),
        "credit": str(item.get("credit") or folder_name or "Official / Public Archive"),
        "rights": str(item.get("rights") or ""),
        "width": item.get("width"),
        "height": item.get("height"),
    }
    return fname, normalized


def load_source_manifests(source_root: Path) -> Dict[str, Dict[str, Any]]:
    """Load and merge all JSON manifests (`index.json`, `manifest.json`, `official.json`, etc.).

    Keys returned are both relative filename (`campus-gate.jpg`) and `Folder/filename`
    (`NTU/campus-gate.jpg`) when scanning the parent `sources/images` directory.
    """
    records: Dict[str, Dict[str, Any]] = {}
    if not source_root.exists():
        return records

    # If `source_root` is `sources/images`, scan each university subfolder; otherwise scan directly.
    if (source_root / "index.json").is_file() or (source_root / "manifest.json").is_file() or any(
        p.suffix.lower() in IMAGE_EXTS for p in source_root.iterdir() if p.is_file()
    ):
        folders = [source_root]
    else:
        folders = [p for p in source_root.iterdir() if p.is_dir()]

    for folder in sorted(folders):
        for json_path in sorted(folder.glob("*.json")):
            try:
                data = json.loads(json_path.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(data, list):
                continue
            for item in data:
                if not isinstance(item, dict):
                    continue
                norm = _normalize_manifest_item(item, folder.name)
                if not norm:
                    continue
                fname, meta = norm
                records[f"{folder.name}/{fname}"] = meta
                records.setdefault(fname, meta)
    return records


def _is_logo_name(path: Path) -> bool:
    stem = path.stem.lower()
    return stem in LOGO_STEMS or any(tok in stem for tok in ("logo", "emblem", "seal", "crest"))


def audit_source_collection(
    source_dir: Path,
    required_majors: Optional[Sequence[str]] = None,
    min_photos: int = 10,
    min_width: int = 600,
) -> Dict[str, Any]:
    """Audit a university's `sources/images/<UNI>/` directory for logo, photo count, and resolution."""
    source_dir = Path(source_dir)
    if not source_dir.is_dir():
        return {
            "exists": False,
            "has_logo": False,
            "logo_file": None,
            "suitable_count": 0,
            "small_or_broken": [],
            "duplicates": [],
            "manifest_count": 0,
            "missing_from_manifest": [],
            "needs_browser_collection": True,
            "reasons": [f"Directory does not exist: {source_dir}"],
        }

    manifests = load_source_manifests(source_dir)
    logo_candidates: List[Path] = []
    suitable: List[Dict[str, Any]] = []
    small_or_broken: List[Dict[str, Any]] = []
    duplicates: List[Tuple[str, str]] = []
    seen_hashes: Dict[str, str] = {}

    for f in sorted(source_dir.iterdir()):
        if not f.is_file():
            continue
        ext = f.suffix.lower()
        if ext == ".svg" and _is_logo_name(f):
            logo_candidates.append(f)
            continue
        if ext not in IMAGE_EXTS:
            continue
        if _is_logo_name(f):
            logo_candidates.append(f)
            continue

        digest = hashlib.sha256(f.read_bytes()).hexdigest()
        if digest in seen_hashes:
            duplicates.append((f.name, seen_hashes[digest]))
            continue
        seen_hashes[digest] = f.name

        try:
            with Image.open(f) as im:
                w, h = ImageOps.exif_transpose(im).size
        except Exception as exc:
            small_or_broken.append({"filename": f.name, "error": str(exc)})
            continue

        if w < min_width:
            small_or_broken.append({"filename": f.name, "width": w, "height": h, "reason": f"width<{min_width}"})
        else:
            meta = manifests.get(f.name) or manifests.get(f"{source_dir.name}/{f.name}") or {}
            suitable.append(
                {
                    "filename": f.name,
                    "width": w,
                    "height": h,
                    "subject": meta.get("subject", ""),
                    "credit": meta.get("credit", ""),
                }
            )

    missing_from_manifest = [
        s["filename"] for s in suitable if s["filename"] not in manifests and f"{source_dir.name}/{s['filename']}" not in manifests
    ]

    reasons: List[str] = []
    if not logo_candidates:
        reasons.append("Missing official university logo (`logo.png` / `logo.svg`).")
    if len(suitable) < min_photos:
        reasons.append(f"Only {len(suitable)} suitable high-res photos found (target >= {min_photos}).")

    major_hints: Dict[str, List[str]] = {}
    if required_majors:
        for major in required_majors:
            tokens = [t.lower() for t in major.replace("/", " ").split() if len(t) >= 3]
            hits = [
                s["filename"]
                for s in suitable
                if any(tok in (s["filename"] + " " + s["subject"]).lower() for tok in tokens)
            ]
            major_hints[major] = hits

    return {
        "exists": True,
        "source_dir": str(source_dir),
        "has_logo": bool(logo_candidates),
        "logo_file": logo_candidates[0].name if logo_candidates else None,
        "suitable_count": len(suitable),
        "suitable_photos": suitable,
        "small_or_broken": small_or_broken,
        "duplicates": duplicates,
        "manifest_count": len(manifests),
        "missing_from_manifest": missing_from_manifest,
        "major_filename_hits": major_hints,
        "needs_browser_collection": bool(reasons),
        "reasons": reasons,
    }


def _resolve_photo_path(rel_or_name: str, source_root: Path) -> Path:
    candidate = Path(rel_or_name)
    if candidate.is_file():
        return candidate
    for base in (source_root, SOURCES_IMAGES_ROOT):
        p = base / rel_or_name
        if p.is_file():
            return p
    raise FileNotFoundError(f"Photo '{rel_or_name}' not found under {source_root} or {SOURCES_IMAGES_ROOT}")


def _encode_logo_path(logo_path: Path) -> str:
    if logo_path.suffix.lower() == ".svg":
        return _data_uri(logo_path.read_bytes(), "image/svg+xml")
    with Image.open(logo_path) as raw:
        im = ImageOps.exif_transpose(raw)
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGBA")
        im.thumbnail((640, 640), Image.Resampling.LANCZOS)
        buf = BytesIO()
        im.save(buf, format="PNG", optimize=True)
        return _data_uri(buf.getvalue(), "image/png")


def _parse_shot_entry(entry: Union[Sequence[Any], Dict[str, Any]]) -> Dict[str, Any]:
    if isinstance(entry, dict):
        return {
            "file": entry["file"],
            "label": entry.get("label", ""),
            "fy": float(entry.get("fy", 0.5)),
            "contain": bool(entry.get("contain", False)),
            "credit": entry.get("credit"),
        }
    items = list(entry)
    return {
        "file": str(items[0]),
        "label": str(items[1]) if len(items) > 1 else "",
        "fy": float(items[2]) if len(items) > 2 else 0.5,
        "contain": bool(items[3]) if len(items) > 3 else False,
        "credit": str(items[4]) if len(items) > 4 and items[4] else None,
    }


def prepare_project_assets(
    project_dir: Union[str, Path],
    source_dir: Optional[Union[str, Path]] = None,
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Prepare all JS asset bundles, serif font, circular brand logo & university crest for `timeline.html`."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    edit_dir.mkdir(parents=True, exist_ok=True)
    out_images = project_dir / "assets" / "images"
    out_images.mkdir(parents=True, exist_ok=True)

    cfg = dict(config or {})
    cfg_path = edit_dir / "config.json"
    if not cfg and cfg_path.is_file():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    shot_list_path = edit_dir / "shot-list.json"
    if not shot_list_path.is_file():
        raise FileNotFoundError(f"Missing shot-list.json at {shot_list_path}")
    raw_shots = json.loads(shot_list_path.read_text(encoding="utf-8"))

    # Resolve source directory
    if source_dir is not None:
        src_root = Path(source_dir)
    elif cfg.get("source_dir"):
        s = Path(cfg["source_dir"])
        src_root = s if s.is_absolute() else SOURCES_IMAGES_ROOT / s
    elif cfg.get("university"):
        src_root = SOURCES_IMAGES_ROOT / str(cfg["university"]).upper()
    else:
        src_root = SOURCES_IMAGES_ROOT

    # Ensure SourceSerif4.ttf is present in edit/fonts/
    fonts_dir = edit_dir / "fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)
    if FONT_FILE.is_file():
        shutil.copy2(FONT_FILE, fonts_dir / FONT_FILE.name)
    if OFL_FILE.is_file():
        shutil.copy2(OFL_FILE, fonts_dir / OFL_FILE.name)

    manifests = load_source_manifests(SOURCES_IMAGES_ROOT)
    if src_root.is_dir():
        manifests.update(load_source_manifests(src_root))

    photo_data: Dict[str, str] = {}
    shot_keys: Dict[str, str] = {}
    labels: Dict[str, str] = {}
    focal: Dict[str, float] = {}
    contain_map: Dict[str, bool] = {}
    credits: Dict[str, str] = {}

    for key, raw_entry in raw_shots.items():
        parsed = _parse_shot_entry(raw_entry)
        src_path = _resolve_photo_path(parsed["file"], src_root)
        # Disambiguate stem when combining photos across universities (e.g. NTU/main-gate + NCCU/main-gate)
        rel_key = parsed["file"].replace("\\", "/").strip("/")
        safe_stem = rel_key.rsplit(".", 1)[0].replace("/", "__")
        target_jpg = out_images / f"{safe_stem}.jpg"

        if safe_stem not in photo_data:
            with Image.open(src_path) as source:
                im = ImageOps.exif_transpose(source)
                if im.mode in ("RGBA", "LA", "P"):
                    bg = Image.new("RGB", im.size, (14, 33, 24))
                    rgba = im.convert("RGBA")
                    bg.paste(rgba, mask=rgba.split()[-1])
                    im = bg
                else:
                    im = im.convert("RGB")
                im.thumbnail((1600, 1400), Image.Resampling.LANCZOS)
                im.save(target_jpg, quality=91, optimize=True, subsampling=0)
            photo_data[safe_stem] = _data_uri(target_jpg.read_bytes(), "image/jpeg")

        shot_keys[key] = safe_stem
        labels[key] = parsed["label"]
        focal[key] = parsed["fy"]
        if parsed["contain"]:
            contain_map[key] = True

        meta = manifests.get(rel_key) or manifests.get(src_path.name) or {}
        credit_text = parsed["credit"] or meta.get("credit") or src_path.parent.name
        credits[key] = credit_text if credit_text.startswith("Ảnh") else f"Ảnh · {credit_text}"

    # Resolve UNI_LOGO_URI (official school logo or custom vector crest)
    uni_logo_uri = ""
    logo_spec = cfg.get("logo")
    if logo_spec:
        lp = _resolve_photo_path(str(logo_spec), src_root)
        uni_logo_uri = _encode_logo_path(lp)
    elif src_root.is_dir():
        for ext in ("svg", "png", "webp", "jpg", "jpeg"):
            cand = src_root / f"logo.{ext}"
            if cand.is_file():
                uni_logo_uri = _encode_logo_path(cand)
                if cand.suffix.lower() != ".svg":
                    with Image.open(cand) as raw_l:
                        lc = raw_l.copy()
                        lc.thumbnail((640, 640), Image.Resampling.LANCZOS)
                        lc.save(out_images / "logo.png")
                break
    if not uni_logo_uri:
        crest_cfg = cfg.get("custom_crest") or {}
        uni_logo_uri = build_custom_crest_uri(
            hanzi=crest_cfg.get("hanzi", "留學"),
            subtitle=crest_cfg.get("subtitle", "TAIWAN STUDY"),
        )

    # Write edit/campus-photos.js
    bundle = {
        "CREDITS": credits,
        "CAMPUS_PHOTOS": photo_data,
        "SHOT": shot_keys,
        "LABELS": labels,
        "FOCUS": focal,
        "CONTAIN": contain_map,
        "UNI_LOGO_URI": uni_logo_uri,
    }
    (edit_dir / "campus-photos.js").write_text(
        "\n".join(f"window.{k} = {json.dumps(v, ensure_ascii=False)};" for k, v in bundle.items()) + "\n",
        encoding="utf-8",
    )

    # Write edit/brand-logo.js (circular clipped Taiwan Chinese Lab logo)
    brand_uri = build_brand_logo_uri()
    (edit_dir / "brand-logo.js").write_text(
        f"window.BRAND_LOGO_URI = {json.dumps(brand_uri)};\n",
        encoding="utf-8",
    )

    # Write edit/coastline.js (coastline + cities + universities)
    tw_data = load_taiwan_data()
    (edit_dir / "coastline.js").write_text(
        "\n".join(
            [
                f"window.COASTLINE = {json.dumps(tw_data['coastline'])};",
                f"window.TAIWAN_CITIES = {json.dumps(tw_data['cities'], ensure_ascii=False)};",
                f"window.TAIWAN_UNIVERSITIES = {json.dumps(tw_data['universities'], ensure_ascii=False)};",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    # Write edit/config.js if config provided or config.json exists
    if cfg:
        (edit_dir / "config.js").write_text(
            f"window.UNI_CONFIG = {json.dumps(cfg, ensure_ascii=False, indent=2)};\n",
            encoding="utf-8",
        )

    return {
        "photos_embedded": len(photo_data),
        "shots_mapped": len(shot_keys),
        "has_custom_crest": not bool(logo_spec or (src_root.is_dir() and any((src_root / f"logo.{e}").is_file() for e in ("svg", "png", "webp", "jpg", "jpeg")))),
        "edit_dir": str(edit_dir),
    }
