"""Traditional-character validation, brand emblem, stroke fetcher & lesson preflight for `zh-tw-chalkboard-lesson`."""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple, Union

from shared.taiwan_uni_explorer.assets import build_brand_logo_uri
from shared.taiwan_uni_explorer.render import resolve_dimensions
from shared.tts_vieneu import audit_tts_pronunciation

PACKAGE_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = PACKAGE_DIR.parents[1]

# Unambiguous Simplified-only Chinese characters (strictly never valid Taiwan MOE Traditional 繁體字)
FORBIDDEN_SIMPLIFIED: Set[str] = set(
    "这说语学国时门开问请进远还选边头体发现经常样总种条张给让谁"
    "长风车马东书画买卖实饭热气爱难简复杂练试错乱坏轻"
    "红蓝绿黄吗么见观视听读认写讲谈论评议诉识记词节号页题义"
    "欢银铁铜钱块两们来帮谢对没关会别带内点厉赞贴烦扰过钟锅汤盘墙楼层"
    "飞机场护证签邮网络电脑频图夹师妈爷孙儿岁历庆礼医馆厅厨卫厕铺灯锁钥"
    "态怀惊乐愿运戏响静闹闲裤袜鸡鸭饼盐酱叶鸟猫猪龙虫"
    "雾闪阴湿净脏万亿双组员队军战伤损毁补转换摇举择较优胜负赢输竞赛"
    "极够满减计统业职标规宪党县区镇乡邻务资费税账单据确决断"
)

_SAFE_TRADITIONAL_OVERRIDE: Set[str] = set()  # Reserved if any edge character needs whitelisting
FORBIDDEN_SIMPLIFIED -= _SAFE_TRADITIONAL_OVERRIDE


def find_simplified_chars(text: str) -> List[str]:
    """Return sorted unique Simplified-only characters found in `text`."""
    return sorted({ch for ch in str(text or "") if ch in FORBIDDEN_SIMPLIFIED})


def _walk_strings(obj: Any, path: str = "") -> Iterable[Tuple[str, str]]:
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in {"_comment", "source_url", "reference_url"}:
                continue
            yield from _walk_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            yield from _walk_strings(item, f"{path}[{idx}]")


def extract_cjk_chars(lesson: Dict[str, Any]) -> List[str]:
    """Collect unique Traditional Hanzi characters across `lesson.json` scenes, cover, and sequence."""
    chars: List[str] = []
    seen: Set[str] = set()
    for _, text in _walk_strings(lesson):
        for ch in text:
            if "\u4e00" <= ch <= "\u9fff" and ch not in seen:
                seen.add(ch)
                chars.append(ch)
    return chars


def verify_lesson_traditional(lesson: Dict[str, Any]) -> List[str]:
    """Return error strings for every field containing Simplified-only Chinese characters."""
    leaks: List[str] = []
    for path, val in _walk_strings(lesson):
        bad = find_simplified_chars(val)
        if bad:
            leaks.append(f"{path}: Simplified chars {bad} in {val!r}")
    return leaks


def audit_lesson_preflight(project_dir: Union[str, Path]) -> Dict[str, Any]:
    """Validate `lesson.json` schema, Traditional-only Chinese, timing, captions & FullHD config."""
    project_dir = Path(project_dir)
    lesson_path = project_dir / "edit" / "lesson.json"
    if not lesson_path.is_file():
        return {
            "passed": False,
            "errors": [f"Missing lesson.json at {lesson_path}"],
            "warnings": [],
            "cjk_count": 0,
            "sequence_count": 0,
        }

    lesson: Dict[str, Any] = json.loads(lesson_path.read_text(encoding="utf-8"))
    errors: List[str] = []
    warnings: List[str] = []

    # 1. Resolution & aspect FullHD+ guard
    aspect = str(lesson.get("aspect") or "9:16")
    res = str(lesson.get("resolution") or "1080p")
    try:
        resolve_dimensions(aspect, res)
    except ValueError as exc:
        errors.append(str(exc))

    # 2. Strict 100% Traditional Chinese gate
    errors.extend(verify_lesson_traditional(lesson))

    # 3. Scene & sequence integrity
    scenes: Dict[str, Any] = lesson.get("scenes") or {}
    seq: List[Dict[str, Any]] = lesson.get("sequence") or []
    if not scenes:
        errors.append("lesson.json has no `scenes` dictionary")
    if not seq:
        errors.append("lesson.json has empty `sequence` list")

    vi_items: List[Dict[str, Any]] = []
    zh_total_est = 0.0
    vi_word_count = 0

    for idx, item in enumerate(seq):
        t_type = item.get("type")
        iid = str(item.get("id") or f"seq_{idx}")
        if t_type == "wipe":
            fs, ts = item.get("from_scene"), item.get("to_scene")
            if fs not in scenes or ts not in scenes:
                errors.append(f"wipe `{iid}` references missing scene ({fs!r} -> {ts!r})")
            continue

        sc_name = item.get("scene")
        if sc_name not in scenes:
            errors.append(f"`{iid}` references undefined scene {sc_name!r}")

        if t_type == "vi":
            text = str(item.get("text") or "")
            sub = str(item.get("sub") or "")
            if not text.strip():
                errors.append(f"vi item `{iid}` has empty spoken text")
            if not sub.strip():
                warnings.append(f"vi item `{iid}` has empty subtitle `sub`")
            if len(sub) > 105:
                warnings.append(f"vi item `{iid}` subtitle long ({len(sub)} chars): keep <= 2 lines on phone")
            vi_items.append({"id": iid, "vo": text})
            clean = re.sub(r"</?en>", " ", text)
            vi_word_count += len(re.findall(r"[A-Za-zÀ-ỹĐđ0-9]+", clean))
            zh_total_est += float(item.get("post_gap", 0.20))
        elif t_type == "zh":
            hanzi = str(item.get("hanzi") or item.get("text") or "")
            if not hanzi.strip():
                errors.append(f"zh item `{iid}` has empty Chinese phrase")
            zh_total_est += max(0.85, len(hanzi) * 0.26) + float(item.get("post_gap", 0.20))
        elif t_type == "countdown":
            zh_total_est += 3.0 * float(item.get("beat_dur", 0.72))
        elif t_type == "pause":
            zh_total_est += float(item.get("dur", 0.20))

    # 4. English loanword IPA audit on all VI items
    if vi_items:
        tts_rows = audit_tts_pronunciation(vi_items)
        for row in tts_rows:
            for w in row.get("warnings", []):
                warnings.append(f"TTS `{row['id']}`: {w}")

    # 5. Tempo budget sanity estimate
    duration = float(lesson.get("duration") or 90.0)
    avail_vi = duration - zh_total_est
    if avail_vi <= 8.0:
        errors.append(f"Insufficient time budget for VI voice ({avail_vi:.1f}s estimated vs {duration:.1f}s total)")
    elif vi_word_count / avail_vi > 5.0:
        warnings.append(
            f"Dense VI script (~{vi_word_count} words in ~{avail_vi:.1f}s = {vi_word_count / avail_vi:.1f} w/s): "
            "may push `applied_vi_speed` past 1.25x"
        )

    return {
        "passed": not errors,
        "errors": errors,
        "warnings": warnings,
        "cjk_count": len(extract_cjk_chars(lesson)),
        "sequence_count": len(seq),
        "scene_count": len(scenes),
    }


def prepare_project_assets(
    project_dir: Union[str, Path],
    fetch_online: bool = True,
) -> Dict[str, Any]:
    """Generate `brand-logo.js`, `stroke-data.js`, `lesson-config.js`, and run preflight validation."""
    project_dir = Path(project_dir)
    edit_dir = project_dir / "edit"
    strokes_dir = project_dir / "assets" / "strokes"
    edit_dir.mkdir(parents=True, exist_ok=True)
    strokes_dir.mkdir(parents=True, exist_ok=True)

    lesson_path = edit_dir / "lesson.json"
    if not lesson_path.is_file():
        raise FileNotFoundError(f"Missing lesson.json: {lesson_path}")
    lesson: Dict[str, Any] = json.loads(lesson_path.read_text(encoding="utf-8"))

    preflight = audit_lesson_preflight(project_dir)
    for w in preflight["warnings"]:
        print(f"[PREFLIGHT WARNING] {w}")
    for err in preflight["errors"]:
        print(f"[PREFLIGHT ERROR] {err}")

    # 1. Circular-clipped `Taiwan Chinese Lab` brand logo Data URI
    brand_uri = build_brand_logo_uri(size=360, radius_ratio=0.47)
    (edit_dir / "brand-logo.js").write_text(
        f"window.BRAND_LOGO_URI = {json.dumps(brand_uri)};\n",
        encoding="utf-8",
    )

    # 2. Fetch or reuse cached Traditional Chinese stroke JSONs (fallback cleanly to DFKai-SB offline)
    chars = extract_cjk_chars(lesson)
    bundle: Dict[str, Dict[str, Any]] = {}
    fallback_chars: List[str] = []

    for ch in chars:
        cache_path = strokes_dir / f"{ord(ch):04x}_{ch}.json"
        data: Optional[Dict[str, Any]] = None
        if cache_path.is_file():
            try:
                data = json.loads(cache_path.read_text(encoding="utf-8"))
            except Exception:
                data = None
        elif fetch_online:
            url = f"https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0/{urllib.parse.quote(ch)}.json"
            try:
                with urllib.request.urlopen(url, timeout=12) as resp:
                    raw = json.loads(resp.read().decode("utf-8"))
                data = {"strokes": raw["strokes"], "medians": raw["medians"]}
                cache_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            except Exception:
                data = None

        if data and data.get("strokes") and data.get("medians"):
            bundle[ch] = {"strokes": data["strokes"], "medians": data["medians"]}
        else:
            fallback_chars.append(ch)

    (edit_dir / "stroke-data.js").write_text(
        "window.STROKE_DATA = " + json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )

    # 3. Export declarative lesson config to JS
    (edit_dir / "lesson-config.js").write_text(
        "window.LESSON_CONFIG = " + json.dumps(lesson, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )

    return {
        "cjk_total": len(chars),
        "strokes_bundled": len(bundle),
        "dfkai_fallback_chars": fallback_chars,
        "preflight": preflight,
        "edit_dir": str(edit_dir),
    }
