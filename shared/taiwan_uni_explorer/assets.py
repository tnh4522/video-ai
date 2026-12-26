"""Unified source manifest audit, photo prep, circular brand logo & geo bundle builder."""

from __future__ import annotations

import base64
import hashlib
import json
import re
import shutil
import unicodedata
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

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

# Bilingual keyword expansion so Vietnamese major labels match English/Chinese filenames & subjects
_MAJOR_KEYWORD_ALIASES: Dict[str, Tuple[str, ...]] = {
    "ban dan": ("semiconductor", "wafer", "nano", "cleanroom", "chip", "tsmc"),
    "vi mach": ("semiconductor", "wafer", "nano", "cleanroom", "chip", "tsmc"),
    "dien tu": ("elec", "circuit", "robot", "cleanroom", "hardware"),
    "co dien": ("mechatronic", "mechanical", "robot", "motor", "racing"),
    "co khi": ("mechanical", "robot", "formula", "engine", "machin"),
    "thiet ke": ("design", "studio", "reddot", "craft", "fashion", "industrial", "multimedia"),
    "my thuat": ("museum", "fine-art", "gallery", "painting", "sculpture"),
    "am nhac": ("music", "orchestra", "concert", "piano", "symphony"),
    "giao duc": ("education", "teaching", "teacher", "classroom"),
    "hoa ngu": ("mandarin", "chinese", "calligraphy", "language"),
    "truyen thong": ("communication", "media", "journalism", "broadcast", "film", "studio"),
    "bao chi": ("journalism", "news", "studio", "broadcast", "media"),
    "phat thanh": ("broadcast", "radio", "studio", "film"),
    "phim": ("film", "cinema", "studio", "virtual"),
    "da phuong tien": ("multimedia", "game", "animation", "digital", "booth"),
    "quan tri": ("management", "business", "commerce", "info-comm", "finance"),
    "thong tin": ("info", "data", "computer", "cyber", "software"),
    "y khoa": ("medicine", "medical", "clinical", "hospital", "anatomy", "nursing"),
    "nha khoa": ("dentistry", "dental", "oral", "orthodontic", "prosthodontic"),
    "y hoc co truyen": ("chinese-medicine", "acupuncture", "herbal", "botany", "lifu", "tcm"),
    "dong y": ("chinese-medicine", "acupuncture", "herbal", "botany", "lifu", "tcm"),
    "dieu duong": ("nursing", "nurse", "clinical", "hospital"),
    "duoc": ("pharma", "medicine", "chemistry", "bio", "pharmacy"),
    "cong nghe sinh hoc": ("bio", "life-science", "agronomy"),
    "nong nghiep": ("agronomy", "farm", "plant", "agriculture"),
    "luat": ("legal", "moot", "law-library"),
    "chinh tri": ("politics", "diplomacy", "international", "social"),
}

_SHORT_EXACT_TOKENS: Dict[str, Tuple[str, ...]] = {
    "ban dan": ("ic", "ee"),
    "dien tu": ("ee",),
    "co dien": ("ev",),
    "thiet ke": ("xr", "art"),
    "my thuat": ("art",),
    "hoa ngu": ("mtc",),
    "truyen thong": ("rtv", "lvs"),
    "phat thanh": ("rtv", "lvs"),
    "da phuong tien": ("xr",),
    "quan tri": ("mba",),
    "thong tin": ("cs", "ai"),
    "luat": ("law",),
}


def _ascii_fold(text: str) -> str:
    s = text.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", " ", s)).strip().lower()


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
    """Load and merge JSON manifests (`index.json`, `manifest.json`, `official.json`, etc.)."""
    records: Dict[str, Dict[str, Any]] = {}
    if not source_root.exists():
        return records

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
    if stem in LOGO_STEMS:
        return True
    return any(
        stem.startswith(f"{tok}-") or stem.startswith(f"{tok}_") or stem.endswith(f"-{tok}") or stem.endswith(f"_{tok}")
        for tok in LOGO_STEMS
    )


def _expand_major_tokens(major: str) -> Tuple[List[str], List[str]]:
    folded = _ascii_fold(major)
    long_tokens = [t for t in folded.split() if len(t) >= 3]
    short_tokens = [t for t in folded.split() if len(t) == 2]
    for phrase, extras in _MAJOR_KEYWORD_ALIASES.items():
        if phrase in folded:
            long_tokens.extend(extras)
    for phrase, shorts in _SHORT_EXACT_TOKENS.items():
        if phrase in folded:
            short_tokens.extend(shorts)
    return list(dict.fromkeys(long_tokens)), list(dict.fromkeys(short_tokens))


def _matches_major(haystack: str, long_tokens: List[str], short_tokens: List[str]) -> bool:
    folded = _ascii_fold(haystack)
    if any(tok in folded for tok in long_tokens):
        return True
    words = set(folded.split())
    return any(st in words for st in short_tokens)


def audit_source_collection(
    source_dir: Path,
    required_majors: Optional[Sequence[str]] = None,
    min_photos: int = 10,
    min_width: int = 600,
    min_height: int = 340,
) -> Dict[str, Any]:
    """Audit a university's `sources/images/<UNI>/` directory for logo, photo count, size & major coverage."""
    source_dir = Path(source_dir)
    if not source_dir.is_dir():
        return {
            "exists": False,
            "has_logo": False,
            "logo_file": None,
            "suitable_count": 0,
            "suitable_photos": [],
            "small_or_broken": [],
            "duplicates": [],
            "manifest_count": 0,
            "missing_from_manifest": [],
            "major_filename_hits": {},
            "uncovered_majors": list(required_majors or []),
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

        if w < min_width or h < min_height:
            small_or_broken.append(
                {"filename": f.name, "width": w, "height": h, "reason": f"size<{min_width}x{min_height}"}
            )
        else:
            meta = manifests.get(f.name) or manifests.get(f"{source_dir.name}/{f.name}") or {}
            suitable.append(
                {
                    "filename": f.name,
                    "width": w,
                    "height": h,
                    "subject": meta.get("subject", ""),
                    "credit": meta.get("credit", ""),
                    "source": meta.get("source", ""),
                }
            )

    missing_from_manifest = [
        s["filename"]
        for s in suitable
        if s["filename"] not in manifests and f"{source_dir.name}/{s['filename']}" not in manifests
    ]

    reasons: List[str] = []
    if not logo_candidates:
        reasons.append("Missing official university logo (`logo.png` / `logo.svg`).")
    if len(suitable) < min_photos:
        reasons.append(f"Only {len(suitable)} suitable high-res photos found (target >= {min_photos}).")

    major_hints: Dict[str, List[str]] = {}
    uncovered_majors: List[str] = []
    if required_majors:
        for major in required_majors:
            long_toks, short_toks = _expand_major_tokens(major)
            hits = [
                s["filename"]
                for s in suitable
                if _matches_major(s["filename"] + " " + s["subject"], long_toks, short_toks)
            ]
            major_hints[major] = hits
            if not hits:
                uncovered_majors.append(major)
        if uncovered_majors:
            reasons.append(
                "Missing verified major photos for: " + ", ".join(uncovered_majors)
            )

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
        "uncovered_majors": uncovered_majors,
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


def _trim_logo_padding(im: Image.Image) -> Image.Image:
    """Trim excessive transparent or uniform near-white borders around an official crest."""
    rgba = im.convert("RGBA")
    alpha_bbox = rgba.getchannel("A").getbbox()
    if alpha_bbox:
        rgba = rgba.crop(alpha_bbox)
    # Also trim pure-white outer padding if the logo is opaque on white background
    if rgba.getchannel("A").getextrema()[0] >= 250:
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        diff = ImageOps.invert(bg)
        from PIL import ImageChops
        delta = ImageChops.difference(rgba.convert("RGB"), bg).convert("L")
        non_white = delta.point(lambda p: 255 if p > 18 else 0).getbbox()
        if non_white:
            pad = 6
            x0 = max(0, non_white[0] - pad)
            y0 = max(0, non_white[1] - pad)
            x1 = min(rgba.width, non_white[2] + pad)
            y1 = min(rgba.height, non_white[3] + pad)
            rgba = rgba.crop((x0, y0, x1, y1))
        _ = diff
    return rgba


def _encode_logo_path(logo_path: Path) -> str:
    if logo_path.suffix.lower() == ".svg":
        return _data_uri(logo_path.read_bytes(), "image/svg+xml")
    with Image.open(logo_path) as raw:
        im = _trim_logo_padding(ImageOps.exif_transpose(raw))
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
            "fx": float(entry.get("fx", 0.5)),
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
        "fx": float(items[5]) if len(items) > 5 else 0.5,
    }


def audit_project_storyboard(project_dir: Union[str, Path]) -> Dict[str, Any]:
    """Validate scenes, shot references, timing continuity, captions CPS & tempo budget before rendering."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    errors: List[str] = []
    warnings: List[str] = []

    cfg_path = edit_dir / "config.json"
    shots_path = edit_dir / "shot-list.json"
    scenes_path = edit_dir / "scenes.json"

    cfg: Dict[str, Any] = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
    raw_shots: Dict[str, Any] = json.loads(shots_path.read_text(encoding="utf-8")) if shots_path.is_file() else {}
    scenes: List[Dict[str, Any]] = json.loads(scenes_path.read_text(encoding="utf-8")) if scenes_path.is_file() else []

    if not scenes:
        return {
            "passed": True,
            "scene_count": 0,
            "unique_shots_used": 0,
            "errors": [],
            "warnings": ["scenes.json is empty"],
        }

    missing_shots: List[str] = []
    cover_shot = (cfg.get("cover") or {}).get("shot") or "cover"
    if cover_shot not in raw_shots:
        missing_shots.append(f"cover:{cover_shot}")

    used_shots: List[str] = []
    prev_single_shot: Optional[str] = None
    prev_end: Optional[float] = None
    repeated_consecutive: List[str] = []
    high_cps_captions: List[str] = []
    dense_vo_scenes: List[str] = []

    for idx, sc in enumerate(scenes):
        sid = str(sc.get("id") or f"s{idx + 1:02d}")
        s0 = sc.get("start")
        s1 = sc.get("end")
        if s0 is None or s1 is None or float(s1) <= float(s0):
            errors.append(f"{sid}: invalid time slot [{s0}, {s1}]")
        else:
            f0, f1 = float(s0), float(s1)
            if prev_end is not None and abs(f0 - prev_end) > 0.02:
                errors.append(f"{sid}: gap/overlap with previous scene ({prev_end:.2f}s -> {f0:.2f}s)")
            prev_end = f1
            slot_dur = f1 - f0

            vo_raw = sc.get("vo")
            if not vo_raw and isinstance(sc.get("vo_split"), (list, tuple)):
                vo_raw = " ".join(str(x) for x in sc["vo_split"])
            if vo_raw:
                clean_vo = re.sub(r"</?en>", " ", str(vo_raw))
                word_count = len(re.findall(r"[A-Za-zÀ-ỹĐđ0-9]+", clean_vo))
                est_wps = word_count / max(slot_dur - 0.30, 0.4)
                if est_wps > 5.2:
                    dense_vo_scenes.append(f"{sid} (~{est_wps:.1f} words/s)")

            if sc.get("caption_mode") != "OFF":
                for cap in sc.get("captions") or []:
                    if isinstance(cap, dict) and cap.get("on_screen", True) is not False:
                        txt = str(cap.get("text") or "")
                        cs, ce = cap.get("start"), cap.get("end")
                        if cs is not None and ce is not None and float(ce) > float(cs):
                            cps = len(txt) / (float(ce) - float(cs))
                            if cps > 28.0:
                                high_cps_captions.append(f"{sid} ({cps:.1f} chars/s)")
                        if len(txt) > 95:
                            warnings.append(f"{sid}: long on-screen caption ({len(txt)} chars)")

        mode = str(sc.get("mode") or "")
        if mode == "scholarship_tiers":
            sc_sch = sc.get("scholarships") if isinstance(sc.get("scholarships"), dict) else {}
            tiers = sc_sch.get("tiers") if isinstance(sc_sch.get("tiers"), list) and sc_sch.get("tiers") else cfg.get("scholarships")
            if not isinstance(tiers, list) or not tiers:
                errors.append(f"{sid}: scholarship_tiers scene missing non-empty scholarships.tiers (or config.scholarships)")
            else:
                for ti, tr in enumerate(tiers):
                    if not isinstance(tr, dict) or not (tr.get("level") or tr.get("name")):
                        errors.append(f"{sid}: scholarship_tiers tier[{ti}] missing level/name")
                    elif re.search(r"\bTBD\b", json.dumps(tr, ensure_ascii=False), re.I):
                        errors.append(f"{sid}: scholarship_tiers tier[{ti}] contains unfilled TBD placeholder")
        elif mode == "admissions_board":
            sc_adm = sc.get("admissions") if isinstance(sc.get("admissions"), dict) else {}
            cfg_adm = cfg.get("admissions") if isinstance(cfg.get("admissions"), dict) else {}
            intakes = sc_adm.get("intakes") if isinstance(sc_adm.get("intakes"), list) and sc_adm.get("intakes") else cfg_adm.get("intakes")
            languages = sc_adm.get("languages") if isinstance(sc_adm.get("languages"), list) and sc_adm.get("languages") else cfg_adm.get("languages")
            if not intakes and not languages:
                errors.append(f"{sid}: admissions_board scene missing intakes/languages (or config.admissions)")
            effective_adm = {
                "term_badge": sc_adm.get("term_badge") or cfg_adm.get("academic_year") or "",
                "intakes": intakes or [],
                "languages": languages or [],
                "portal": sc_adm.get("portal") or cfg_adm.get("portal") or "",
                "docs": sc_adm.get("docs") or cfg_adm.get("application_docs") or "",
            }
            if re.search(r"\bTBD\b", json.dumps(effective_adm, ensure_ascii=False), re.I):
                errors.append(f"{sid}: admissions_board scene contains unfilled TBD placeholder")

        ref_keys: List[str] = []
        if isinstance(sc.get("shots"), list) and sc["shots"]:
            ref_keys.extend(str(k) for k in sc["shots"])
        elif sc.get("shot"):
            ref_keys.append(str(sc["shot"]))
        if sc.get("shot2"):
            ref_keys.append(str(sc["shot2"]))
            if sc.get("shot") and sc["shot2"] == sc["shot"]:
                warnings.append(f"{sid}: split photo uses identical shot and shot2 ({sc['shot']})")

        for rk in ref_keys:
            used_shots.append(rk)
            if rk not in raw_shots:
                missing_shots.append(f"{sid}:{rk}")

        if not sc.get("shots") and not sc.get("shot2") and sc.get("shot"):
            cur = str(sc["shot"])
            if prev_single_shot == cur:
                repeated_consecutive.append(f"{sid} ({cur})")
            prev_single_shot = cur
        else:
            prev_single_shot = None

    if missing_shots:
        errors.append("Missing shot-list entries: " + ", ".join(missing_shots))
    cfg_dur = cfg.get("duration")
    if cfg_dur is not None and prev_end is not None and abs(prev_end - float(cfg_dur)) > 0.05:
        errors.append(f"Total scene duration {prev_end:.2f}s != config duration {float(cfg_dur):.2f}s")

    unique_used = len(set(used_shots))
    if unique_used < 8 and len(scenes) >= 8:
        warnings.append(f"Low photo variety: only {unique_used} unique shots used across {len(scenes)} scenes")
    if repeated_consecutive:
        warnings.append("Consecutive identical single-photo scenes: " + ", ".join(repeated_consecutive))
    if dense_vo_scenes:
        warnings.append("Dense narration budget (>5.2 words/s, check speed <=1.25x): " + ", ".join(dense_vo_scenes))
    if high_cps_captions:
        warnings.append("Fast-reading captions (>28 chars/s): " + ", ".join(high_cps_captions))

    facts = cfg.get("facts") or []
    if len(facts) >= 2 and isinstance(facts[1], (list, tuple)):
        tuition_txt = " ".join(str(x) for x in facts[1])
        if re.search(r"\d", tuition_txt) and not re.search(r"TWD|NTD|VND|Đài tệ|triệu|USD", tuition_txt, re.I):
            warnings.append("facts[1] tuition tile has numbers without clear currency unit (TWD / VND)")

    # Advisory 5-dimension admissions & scholarship coverage audit (backward-compatible with legacy projects)
    notes_path = project_dir / "source-notes.md"
    notes_txt = notes_path.read_text(encoding="utf-8") if notes_path.is_file() else ""
    scenes_blob = json.dumps(scenes, ensure_ascii=False)
    cfg_adm = cfg.get("admissions") if isinstance(cfg.get("admissions"), dict) else {}
    cfg_sch = cfg.get("scholarships") if isinstance(cfg.get("scholarships"), list) else []
    combined_corpus = "\n".join([scenes_blob, json.dumps(cfg, ensure_ascii=False), notes_txt])

    has_sch_scene = any(sc.get("mode") == "scholarship_tiers" for sc in scenes)
    has_adm_scene = any(sc.get("mode") == "admissions_board" for sc in scenes)
    has_sch_details = has_sch_scene or (
        bool(cfg_sch) and not re.search(r"\bTBD\b", json.dumps(cfg_sch, ensure_ascii=False), re.I)
    ) or bool(re.search(r"học bổng.{0,80}(cử nhân|thạc sĩ|tiến sĩ|MOE|ICDF|INTENSE|miễn|trợ cấp)", combined_corpus, re.I | re.S))
    has_majors = bool(re.search(r"(ngành|viện|khoa|cử nhân|thạc sĩ|tiến sĩ|chuyên ngành)", scenes_blob, re.I))
    has_intakes = has_adm_scene or (
        bool(cfg_adm.get("intakes")) and not re.search(r"\bTBD\b", json.dumps(cfg_adm.get("intakes"), ensure_ascii=False), re.I)
    ) or bool(re.search(r"(kỳ thu|kỳ xuân|tháng 9|tháng 2|秋季|春季|fall intake|spring intake)", combined_corpus, re.I))
    has_languages = has_adm_scene or (
        bool(cfg_adm.get("languages")) and not re.search(r"\bTBD\b", json.dumps(cfg_adm.get("languages"), ensure_ascii=False), re.I)
    ) or bool(re.search(r"(EMI|TOCFL|IELTS|TOEFL|tiếng Anh|tiếng Trung|toàn Anh|全英語|全中文|song ngữ)", combined_corpus, re.I))
    has_admissions_cycle = has_adm_scene or (
        bool(cfg_adm.get("academic_year")) and not re.search(r"\bTBD\b", str(cfg_adm.get("academic_year")), re.I)
    ) or bool(re.search(r"(tuyển sinh|nộp hồ sơ|hạn nộp|OIA|115\s*AY|116\s*AY|117\s*AY|202[6-9])", combined_corpus, re.I))

    tbd_fields: List[str] = []
    for k in ("facts", "admissions", "scholarships"):
        if k in cfg and re.search(r"\bTBD\b", json.dumps(cfg[k], ensure_ascii=False), re.I):
            tbd_fields.append(k)
    if tbd_fields:
        warnings.append("config.json still has unfilled TBD placeholders in: " + ", ".join(tbd_fields))

    missing_dims: List[str] = []
    if not has_sch_details:
        missing_dims.append("scholarships_by_level")
    if not has_majors:
        missing_dims.append("majors")
    if not has_intakes:
        missing_dims.append("intakes_fall_spring")
    if not has_languages:
        missing_dims.append("instruction_languages")
    if not has_admissions_cycle:
        missing_dims.append("current_or_upcoming_admissions")
    if missing_dims:
        warnings.append("Admissions/scholarship dossier missing coverage for: " + ", ".join(missing_dims))

    admissions_coverage = {
        "has_scholarship_tiers_scene": has_sch_scene,
        "has_admissions_board_scene": has_adm_scene,
        "has_scholarship_details": has_sch_details,
        "has_majors_details": has_majors,
        "has_intake_terms": has_intakes,
        "has_instruction_languages": has_languages,
        "has_current_or_upcoming_admissions": has_admissions_cycle,
        "tbd_fields": tbd_fields,
        "missing_dimensions": missing_dims,
    }

    return {
        "passed": not errors,
        "scene_count": len(scenes),
        "unique_shots_used": unique_used,
        "admissions_coverage": admissions_coverage,
        "errors": errors,
        "warnings": warnings,
    }


def _resolve_uni_logo(logo_spec: Optional[str], src_root: Path, out_images: Path, out_name: str = "logo.png") -> str:
    if logo_spec:
        lp = _resolve_photo_path(str(logo_spec), src_root)
        return _encode_logo_path(lp)
    if src_root.is_dir():
        for ext in ("svg", "png", "webp", "jpg", "jpeg"):
            cand = src_root / f"logo.{ext}"
            if cand.is_file():
                uri = _encode_logo_path(cand)
                if cand.suffix.lower() != ".svg":
                    with Image.open(cand) as raw_l:
                        lc = _trim_logo_padding(ImageOps.exif_transpose(raw_l))
                        lc.thumbnail((640, 640), Image.Resampling.LANCZOS)
                        lc.save(out_images / out_name)
                return uri
    return ""


def prepare_project_assets(
    project_dir: Union[str, Path],
    source_dir: Optional[Union[str, Path]] = None,
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Prepare JS asset bundles, serif font, circular brand logo, crest(s) & geo data for `timeline.html`."""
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

    if source_dir is not None:
        src_root = Path(source_dir)
    elif cfg.get("source_dir"):
        s = Path(cfg["source_dir"])
        src_root = s if s.is_absolute() else SOURCES_IMAGES_ROOT / s
    elif cfg.get("university"):
        src_root = SOURCES_IMAGES_ROOT / str(cfg["university"]).upper()
    else:
        src_root = SOURCES_IMAGES_ROOT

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
    focal_x: Dict[str, float] = {}
    contain_map: Dict[str, bool] = {}
    credits: Dict[str, str] = {}

    res_key = str(cfg.get("resolution") or "fullhd").strip().lower()
    max_photo_edge = 2880 if res_key in {"2k", "qhd", "1440p", "4k", "uhd", "2160p"} else 1920

    for key, raw_entry in raw_shots.items():
        parsed = _parse_shot_entry(raw_entry)
        src_path = _resolve_photo_path(parsed["file"], src_root)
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
                im.thumbnail((max_photo_edge, max_photo_edge), Image.Resampling.LANCZOS)
                im.save(target_jpg, quality=91, optimize=True, subsampling=0)
            photo_data[safe_stem] = _data_uri(target_jpg.read_bytes(), "image/jpeg")

        shot_keys[key] = safe_stem
        labels[key] = parsed["label"]
        focal[key] = parsed["fy"]
        if abs(parsed["fx"] - 0.5) > 1e-4:
            focal_x[key] = parsed["fx"]
        if parsed["contain"]:
            contain_map[key] = True

        meta = manifests.get(rel_key) or manifests.get(src_path.name) or {}
        credit_text = parsed["credit"] or meta.get("credit") or src_path.parent.name
        credits[key] = credit_text if credit_text.startswith("Ảnh") else f"Ảnh · {credit_text}"

    uni_logo_uri = _resolve_uni_logo(cfg.get("logo"), src_root, out_images, out_name="logo.png")
    has_custom_crest = not bool(uni_logo_uri)
    if not uni_logo_uri:
        crest_cfg = cfg.get("custom_crest") or {}
        uni_logo_uri = build_custom_crest_uri(
            hanzi=crest_cfg.get("hanzi", "留學"),
            subtitle=crest_cfg.get("subtitle", "TAIWAN STUDY"),
        )

    uni_logo2_uri = ""
    if cfg.get("logo2"):
        uni_logo2_uri = _resolve_uni_logo(str(cfg["logo2"]), SOURCES_IMAGES_ROOT, out_images, out_name="logo2.png")
    elif cfg.get("university2"):
        u2_dir = SOURCES_IMAGES_ROOT / str(cfg["university2"]).upper()
        uni_logo2_uri = _resolve_uni_logo(None, u2_dir, out_images, out_name="logo2.png")

    bundle = {
        "CREDITS": credits,
        "CAMPUS_PHOTOS": photo_data,
        "SHOT": shot_keys,
        "LABELS": labels,
        "FOCUS": focal,
        "FOCUS_X": focal_x,
        "CONTAIN": contain_map,
        "UNI_LOGO_URI": uni_logo_uri,
        "UNI_LOGO2_URI": uni_logo2_uri,
    }
    (edit_dir / "campus-photos.js").write_text(
        "\n".join(f"window.{k} = {json.dumps(v, ensure_ascii=False)};" for k, v in bundle.items()) + "\n",
        encoding="utf-8",
    )

    brand_uri = build_brand_logo_uri()
    (edit_dir / "brand-logo.js").write_text(
        f"window.BRAND_LOGO_URI = {json.dumps(brand_uri)};\n",
        encoding="utf-8",
    )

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

    if cfg:
        (edit_dir / "config.js").write_text(
            f"window.UNI_CONFIG = {json.dumps(cfg, ensure_ascii=False, indent=2)};\n",
            encoding="utf-8",
        )

    preflight = audit_project_storyboard(project_dir)
    for w in preflight["warnings"]:
        print(f"[PREFLIGHT WARNING] {w}")
    for err in preflight["errors"]:
        print(f"[PREFLIGHT ERROR] {err}")

    return {
        "photos_embedded": len(photo_data),
        "shots_mapped": len(shot_keys),
        "has_custom_crest": has_custom_crest,
        "has_second_crest": bool(uni_logo2_uri),
        "preflight": preflight,
        "edit_dir": str(edit_dir),
    }
