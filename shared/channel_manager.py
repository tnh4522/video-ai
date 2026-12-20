"""Multi-channel profile, history audit, browser-upload staging, and publish-log manager.

Designed for the ``auto-publish-video`` Agent Skill in ``d:\\video-ai``.

CLI usage::

    python d:\\video-ai\\shared\\channel_manager.py list
    python d:\\video-ai\\shared\\channel_manager.py resolve --query "Taiwan Chinese Lab"
    python d:\\video-ai\\shared\\channel_manager.py init-channel --name "Kênh XYZ" --niche "Kiến thức công nghệ"
    python d:\\video-ai\\shared\\channel_manager.py audit --channel taiwan-chinese-lab --schedule-at "2026-12-25 18:00"
    python d:\\video-ai\\shared\\channel_manager.py stage-upload --project "d:\\video-ai\\contents\\..." --artifact-dir "C:\\...\\brain\\<id>"
    python d:\\video-ai\\shared\\channel_manager.py log-publish --channel taiwan-chinese-lab --project "d:\\video-ai\\contents\\..." --platform youtube --status scheduled --scheduled-at "2026-12-25T18:00:00+07:00"
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
CHANNELS_DIR = WORKSPACE_ROOT / "channel"
CONTENTS_DIR = WORKSPACE_ROOT / "contents"
SOURCES_IMAGES_DIR = WORKSPACE_ROOT / "sources" / "images"
TAIWAN_DATA_PATH = (
    WORKSPACE_ROOT / "shared" / "taiwan_uni_explorer" / "resources" / "taiwan_data.json"
)

if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from shared.series_catalog import (  # noqa: E402
    _extract_qa_status,
    _find_exports,
    _probe_mp4_meta,
    sync_series_catalog,
)

VN_TZ = dt.timezone(dt.timedelta(hours=7))

PLATFORM_ALIASES: Dict[str, str] = {
    "yt": "youtube",
    "youtube": "youtube",
    "youtube shorts": "youtube",
    "shorts": "youtube",
    "tt": "tiktok",
    "tiktok": "tiktok",
    "fb": "facebook",
    "facebook": "facebook",
    "facebook reels": "facebook",
    "fb reels": "facebook",
    "reels": "facebook",
    "meta": "facebook",
    "ig": "instagram",
    "instagram": "instagram",
    "instagram reels": "instagram",
}

WEEKDAY_KEYS = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)

# Platform web-studio scheduling windows (in minutes)
PLATFORM_SCHEDULE_LIMITS_MIN: Dict[str, Tuple[int, int]] = {
    "youtube": (15, 365 * 24 * 60),
    "tiktok": (15, 10 * 24 * 60),
    "facebook": (20, 29 * 24 * 60),
    "instagram": (20, 75 * 24 * 60),
}

PLATFORM_FALLBACK_STATUS: Dict[str, str] = {
    "youtube": "private_fallback",
    "tiktok": "draft_fallback",
    "facebook": "draft_fallback",
    "instagram": "draft_fallback",
}


def slugify(text: str) -> str:
    """Convert Vietnamese/Unicode string into clean ASCII kebab-case slug."""
    s = text.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def normalize_platform(raw: str) -> str:
    key = re.sub(r"\s+", " ", raw.strip().lower())
    return PLATFORM_ALIASES.get(key, key)


def _get_tz(tz_name: str = "Asia/Ho_Chi_Minh") -> dt.tzinfo:
    try:
        from zoneinfo import ZoneInfo

        return ZoneInfo(tz_name)
    except Exception:
        if tz_name in ("Asia/Ho_Chi_Minh", "Asia/Saigon", "Asia/Bangkok", "UTC+7", "+07:00"):
            return VN_TZ
        if tz_name in ("Asia/Taipei", "UTC+8", "+08:00"):
            return dt.timezone(dt.timedelta(hours=8))
        return VN_TZ


def _parse_datetime(raw: str, tz_name: str = "Asia/Ho_Chi_Minh") -> dt.datetime:
    """Parse ISO or common Vietnamese/human datetime strings into timezone-aware datetime."""
    tz = _get_tz(tz_name)
    s = raw.strip()
    # Try ISO format first
    try:
        parsed = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=tz)
        return parsed.astimezone(tz)
    except ValueError:
        pass

    # Try standard strptime formats first (YYYY-MM-DD HH:MM, DD/MM/YYYY HH:MM, etc.)
    for fmt in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%d-%m-%Y %H:%M", "%Y/%m/%d %H:%M"):
        try:
            return dt.datetime.strptime(s, fmt).replace(tzinfo=tz)
        except ValueError:
            continue

    # Support Vietnamese/human formats like "18h 25/12/2026", "18h30 ngày 25/12", "25/12/2026 18h30"
    m_time = re.search(r"(?<!\d)(?P<h>\d{1,2})(?:[hH](?P<mh>\d{2})?|:(?P<mc>\d{2}))(?!\d)", s)
    m_date = re.search(
        r"(?<!\d)(?P<d>\d{1,2})[/-](?P<mo>\d{1,2})(?:[/-](?P<y>\d{2,4}))?(?!\d)", s
    )
    if m_time and m_date:
        now = dt.datetime.now(tz)
        hour = int(m_time.group("h"))
        minute = int(m_time.group("mh") or m_time.group("mc") or 0)
        day = int(m_date.group("d"))
        month = int(m_date.group("mo"))
        y_raw = m_date.group("y")
        year = int(y_raw) if y_raw else now.year
        if year < 100:
            year += 2000
        return dt.datetime(year, month, day, hour, minute, tzinfo=tz)

    raise ValueError(
        f"Cannot parse schedule datetime '{raw}'. Use ISO-8601 like '2026-12-25T18:00:00+07:00' or '2026-12-25 18:00'."
    )


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_yaml(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def _load_publish_log(channel_dir: Path) -> Dict[str, Any]:
    log_path = channel_dir / "publish-log.json"
    if not log_path.is_file():
        return {"channel_id": channel_dir.name, "updated_at": "", "entries": []}
    try:
        data = json.loads(log_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("entries"), list):
            return data
    except Exception:
        pass
    return {"channel_id": channel_dir.name, "updated_at": "", "entries": []}


def _render_publish_log_md(channel_cfg: Dict[str, Any], log_data: Dict[str, Any]) -> str:
    display = channel_cfg.get("display_name") or log_data.get("channel_id") or "Channel"
    cid = channel_cfg.get("channel_id") or log_data.get("channel_id") or ""
    entries: List[Dict[str, Any]] = log_data.get("entries", [])

    lines: List[str] = [
        f"# Lịch Sử Đăng Video — {display} (`{cid}`)",
        "",
        "> Tự động cập nhật bởi [`shared/channel_manager.py`](../../shared/channel_manager.py) · Đồng bộ với [`publish-log.json`](publish-log.json).",
        "",
        f"- **Cập nhật lần cuối:** `{log_data.get('updated_at') or '—'}`",
        f"- **Tổng số lượt đăng / lên lịch:** `{len(entries)}`",
        "",
    ]
    if not entries:
        lines.append("_Chưa có video nào được đăng hoặc lên lịch cho kênh này._")
        lines.append("")
        return "\n".join(lines)

    lines.extend(
        [
            "| # | Thời điểm ghi nhận | Video | Series | Nền tảng | Trạng thái | Giờ lên lịch | Tiêu đề / Ghi chú |",
            "| :---: | :--- | :--- | :--- | :---: | :---: | :--- | :--- |",
        ]
    )
    for idx, item in enumerate(reversed(entries), start=1):
        logged_at = item.get("logged_at") or "—"
        slug = item.get("video_slug") or item.get("project_dir") or "—"
        series = item.get("series_slug") or "—"
        platform = item.get("platform") or "—"
        status = item.get("status") or "—"
        sched = item.get("scheduled_at") or "—"
        title = (item.get("title") or "").replace("|", "\\|")
        url = item.get("url") or ""
        note = (item.get("note") or "").replace("|", "\\|")
        detail_parts = []
        if title:
            detail_parts.append(f"[{title}]({url})" if url else title)
        elif url:
            detail_parts.append(f"[Link]({url})")
        if note:
            detail_parts.append(f"_{note}_")
        detail = " · ".join(detail_parts) or "—"
        lines.append(
            f"| {idx} | `{logged_at}` | `{slug}` | `{series}` | `{platform}` | **{status}** | `{sched}` | {detail} |"
        )
    lines.append("")
    return "\n".join(lines)


def _save_publish_log(channel_dir: Path, channel_cfg: Dict[str, Any], log_data: Dict[str, Any]) -> None:
    now_iso = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    log_data["channel_id"] = channel_cfg.get("channel_id") or channel_dir.name
    log_data["updated_at"] = now_iso
    (channel_dir / "publish-log.json").write_text(
        json.dumps(log_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (channel_dir / "publish-log.md").write_text(
        _render_publish_log_md(channel_cfg, log_data), encoding="utf-8"
    )


def list_channels() -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    if not CHANNELS_DIR.is_dir():
        return results
    for child in sorted(CHANNELS_DIR.iterdir(), key=lambda p: p.name.lower()):
        if not child.is_dir() or child.name.startswith("_") or child.name.startswith("."):
            continue
        cfg_path = child / "channel.yaml"
        cfg = _load_yaml(cfg_path)
        log = _load_publish_log(child)
        platforms = cfg.get("platforms") or {}
        enabled_platforms = [
            p for p, pcfg in platforms.items() if isinstance(pcfg, dict) and pcfg.get("enabled", True)
        ]
        results.append(
            {
                "channel_id": cfg.get("channel_id") or child.name,
                "display_name": cfg.get("display_name") or child.name,
                "aliases": cfg.get("aliases") or [],
                "has_config": cfg_path.is_file(),
                "channel_dir": str(child),
                "enabled_platforms": enabled_platforms,
                "publish_log_entries": len(log.get("entries", [])),
            }
        )
    return results


def resolve_channel(query: str) -> Dict[str, Any]:
    q_slug = slugify(query)
    q_low = query.strip().lower()
    channels = list_channels()
    for ch in channels:
        candidates = [
            ch["channel_id"],
            ch["display_name"],
            *ch.get("aliases", []),
        ]
        for cand in candidates:
            if not cand:
                continue
            if cand.strip().lower() == q_low or slugify(str(cand)) == q_slug:
                ch_dir = Path(ch["channel_dir"])
                cfg = _load_yaml(ch_dir / "channel.yaml")
                return {
                    "found": True,
                    "channel_id": ch["channel_id"],
                    "channel_dir": str(ch_dir),
                    "config_path": str(ch_dir / "channel.yaml"),
                    "config": cfg,
                }
    # Partial substring match fallback
    matches = []
    for ch in channels:
        hay = " ".join(
            [ch["channel_id"], ch["display_name"], *[str(a) for a in ch.get("aliases", [])]]
        )
        if q_slug and (q_slug in slugify(hay) or slugify(ch["channel_id"]) in q_slug):
            matches.append(ch)
    if len(matches) == 1:
        ch = matches[0]
        ch_dir = Path(ch["channel_dir"])
        return {
            "found": True,
            "channel_id": ch["channel_id"],
            "channel_dir": str(ch_dir),
            "config_path": str(ch_dir / "channel.yaml"),
            "config": _load_yaml(ch_dir / "channel.yaml"),
        }
    return {
        "found": False,
        "query": query,
        "suggested_slug": q_slug,
        "available_channels": channels,
    }


def init_channel(
    name: str,
    slug: Optional[str] = None,
    niche: str = "",
    language: str = "vi",
    platforms: Optional[List[str]] = None,
) -> Dict[str, Any]:
    cid = slugify(slug or name)
    if not cid:
        raise ValueError("Channel slug cannot be empty")
    ch_dir = CHANNELS_DIR / cid
    ch_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = ch_dir / "channel.yaml"
    if cfg_path.is_file():
        raise FileExistsError(f"Channel config already exists: {cfg_path}")

    enabled = [normalize_platform(p) for p in (platforms or ["youtube", "tiktok", "facebook"])]
    cfg: Dict[str, Any] = {
        "channel_id": cid,
        "display_name": name.strip(),
        "aliases": sorted({cid, name.strip().lower()}),
        "language": language,
        "timezone": "Asia/Ho_Chi_Minh",
        "niche": niche or "Chủ đề chính của kênh (cập nhật mô tả ngắn gọn)",
        "audience": "Người xem mục tiêu của kênh",
        "brand_voice": "Rõ ràng, tự nhiên, giàu giá trị thực tế, không câu view rẻ tiền",
        "defaults": {
            "mode": "new",
            "aspect": "9:16",
            "resolution": "1080p",
            "voice": "Hải Đăng",
            "speed": 1.10,
            "cta_neutral": f"Theo dõi {name.strip()} để xem thêm video hữu ích mỗi ngày!",
            "schedule_fallback": "draft_or_private",
        },
        "series": [
            {
                "slug": f"{cid}-series-chinh",
                "name": f"Series chính — {name.strip()}",
                "template": "creative/free-style-sfx",
                "duration_sec": 60,
                "weekdays": ["monday", "wednesday", "friday"],
            }
        ],
        "hashtag_pools": {
            "brand": [f"#{cid.replace('-', '')}"],
            "niche": ["#kienthuc", "#shorts"],
        },
        "platforms": {
            "youtube": {
                "enabled": "youtube" in enabled,
                "format": "shorts",
                "studio_url": "https://studio.youtube.com",
                "channel_name_check": name.strip(),
                "handle": "",
                "made_for_kids": False,
                "altered_content_disclosure": False,
                "playlist_map": {},
            },
            "tiktok": {
                "enabled": "tiktok" in enabled,
                "upload_url": "https://www.tiktok.com/tiktokstudio/upload",
                "handle": "",
                "account_name_check": name.strip(),
                "allow_comments": True,
                "allow_duet": True,
                "allow_stitch": True,
                "ai_generated_label": False,
            },
            "facebook": {
                "enabled": "facebook" in enabled,
                "format": "reels",
                "studio_url": "https://business.facebook.com/latest/reels_composer",
                "page_name_check": name.strip(),
                "page_url": "",
            },
        },
        "content_rules": {
            "forbidden_cross_platform_mentions": True,
            "require_qa_pass": True,
            "min_resolution": "1080p",
            "never_store_secrets_here": True,
        },
    }

    header = (
        "# Hồ sơ kênh đa nền tảng (KHÔNG lưu mật khẩu, cookie hay API token tại đây)\n"
        "# Dùng bởi Agent Skill: .agents/skills/auto-publish-video/SKILL.md\n\n"
    )
    cfg_path.write_text(
        header + yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False, width=100),
        encoding="utf-8",
    )
    log_data = {"channel_id": cid, "updated_at": "", "entries": []}
    _save_publish_log(ch_dir, cfg, log_data)
    return {
        "created": True,
        "channel_id": cid,
        "config_path": str(cfg_path),
        "publish_log_json": str(ch_dir / "publish-log.json"),
        "publish_log_md": str(ch_dir / "publish-log.md"),
    }


def _evaluate_schedule_windows(
    schedule_at: Optional[str],
    platforms: List[str],
    tz_name: str,
) -> Dict[str, Any]:
    if not schedule_at:
        return {"provided": False}
    tz = _get_tz(tz_name)
    now = dt.datetime.now(tz)
    target = _parse_datetime(schedule_at, tz_name)
    delta_min = round((target - now).total_seconds() / 60.0, 1)

    per_platform: Dict[str, Any] = {}
    for p in platforms:
        min_m, max_m = PLATFORM_SCHEDULE_LIMITS_MIN.get(p, (20, 30 * 24 * 60))
        can_sched = min_m <= delta_min <= max_m
        reason = "OK"
        if delta_min < min_m:
            reason = f"Quá gần ({delta_min:.0f} phút < tối thiểu {min_m} phút) -> fallback {PLATFORM_FALLBACK_STATUS.get(p, 'draft_fallback')}"
        elif delta_min > max_m:
            reason = f"Quá xa ({delta_min / 1440:.1f} ngày > tối đa {max_m // 1440} ngày) -> fallback {PLATFORM_FALLBACK_STATUS.get(p, 'draft_fallback')}"
        per_platform[p] = {
            "can_schedule": can_sched,
            "fallback_status": PLATFORM_FALLBACK_STATUS.get(p, "draft_fallback"),
            "reason": reason,
        }

    return {
        "provided": True,
        "now_iso": now.isoformat(timespec="minutes"),
        "target_iso": target.isoformat(timespec="minutes"),
        "target_date": target.strftime("%Y-%m-%d"),
        "target_time_24h": target.strftime("%H:%M"),
        "target_weekday": WEEKDAY_KEYS[target.weekday()],
        "minutes_from_now": delta_min,
        "platforms": per_platform,
    }


def _uncovered_taiwan_universities(produced_slugs: List[str], produced_titles: List[str]) -> List[Dict[str, Any]]:
    if not TAIWAN_DATA_PATH.is_file():
        return []
    try:
        data = json.loads(TAIWAN_DATA_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []
    unis = data.get("universities") or {}
    combined_hay = " ".join(produced_slugs + produced_titles).lower()
    uncovered: List[Dict[str, Any]] = []
    for code, meta in unis.items():
        code_low = code.lower()
        zh = str(meta.get("zh_name") or meta.get("zh") or "")
        vi_name = str(meta.get("vi_name") or "")
        city_vi = str(meta.get("city_vi") or meta.get("city") or "")
        # Check acronym boundary or exact Chinese name
        covered = bool(re.search(rf"(?<![a-z0-9]){re.escape(code_low)}(?![a-z0-9])", combined_hay)) or (
            zh and zh in " ".join(produced_titles)
        )
        if not covered:
            has_img_pack = (SOURCES_IMAGES_DIR / code).is_dir()
            uncovered.append(
                {
                    "acronym": code,
                    "vi_name": vi_name,
                    "zh_name": zh,
                    "city_vi": city_vi,
                    "has_local_image_pack": has_img_pack,
                }
            )
    uncovered.sort(key=lambda x: (0 if x["has_local_image_pack"] else 1, x["acronym"]))
    return uncovered


def audit_channel(
    channel_query: str,
    schedule_at: Optional[str] = None,
    platforms: Optional[List[str]] = None,
    sync_catalog: bool = True,
) -> Dict[str, Any]:
    resolved = resolve_channel(channel_query)
    if not resolved.get("found"):
        return resolved

    ch_dir = Path(resolved["channel_dir"])
    cfg = resolved["config"]
    tz_name = str(cfg.get("timezone") or "Asia/Ho_Chi_Minh")
    enabled_platforms = [
        p
        for p, pcfg in (cfg.get("platforms") or {}).items()
        if isinstance(pcfg, dict) and pcfg.get("enabled", True)
    ]
    req_platforms = [normalize_platform(p) for p in platforms] if platforms else enabled_platforms

    if sync_catalog:
        catalog = sync_series_catalog(CONTENTS_DIR)
    else:
        cat_path = CONTENTS_DIR / "video-list.json"
        catalog = json.loads(cat_path.read_text(encoding="utf-8")) if cat_path.is_file() else {"series": []}

    log_data = _load_publish_log(ch_dir)
    entries = log_data.get("entries", [])

    # Map project_dir -> {platform: latest_status}
    pub_by_proj: Dict[str, Dict[str, str]] = {}
    for e in entries:
        pdir = e.get("project_dir") or ""
        plat = e.get("platform") or ""
        if pdir and plat:
            pub_by_proj.setdefault(pdir, {})[plat] = e.get("status") or ""

    configured_series = cfg.get("series") or []
    allowed_series_slugs = {s["slug"] for s in configured_series if isinstance(s, dict) and s.get("slug")}

    produced_videos: List[Dict[str, Any]] = []
    series_counts: Dict[str, int] = {s: 0 for s in allowed_series_slugs}
    for s_block in catalog.get("series", []):
        s_slug = s_block.get("series_slug", "")
        if allowed_series_slugs and s_slug not in allowed_series_slugs:
            continue
        for v in s_block.get("videos", []):
            pdir = v.get("project_dir", "")
            pstatus = pub_by_proj.get(pdir, {})
            item = {
                "series_slug": s_slug,
                "slug": v.get("slug", ""),
                "title": v.get("title", ""),
                "template": v.get("template", ""),
                "aspect": v.get("aspect", ""),
                "resolution": v.get("resolution", ""),
                "duration_sec": v.get("duration_sec"),
                "qa_status": v.get("qa_status", ""),
                "project_dir": pdir,
                "mp4_path": v.get("mp4_path", ""),
                "cover_path": v.get("cover_path", ""),
                "publish_status": pstatus,
            }
            produced_videos.append(item)
            series_counts[s_slug] = series_counts.get(s_slug, 0) + 1

    ready_unpublished_pass = [
        v
        for v in produced_videos
        if v["qa_status"] == "PASS"
        and any(v["publish_status"].get(p) not in ("scheduled", "published") for p in req_platforms)
    ]

    sched_eval = _evaluate_schedule_windows(schedule_at, req_platforms, tz_name)
    target_weekday = sched_eval.get("target_weekday") or WEEKDAY_KEYS[dt.datetime.now(_get_tz(tz_name)).weekday()]

    # Recommend series by target weekday match first, then lowest produced count
    weekday_matches = [
        s
        for s in configured_series
        if isinstance(s, dict) and target_weekday in (s.get("weekdays") or [])
    ]
    pool = weekday_matches or [s for s in configured_series if isinstance(s, dict)]
    recommended_series = None
    if pool:
        pool_sorted = sorted(pool, key=lambda s: series_counts.get(s.get("slug", ""), 0))
        recommended_series = pool_sorted[0]

    uses_taiwan_uni = any(
        isinstance(s, dict) and s.get("template") == "creative/taiwan-uni-explorer"
        for s in configured_series
    )
    uncovered_unis = (
        _uncovered_taiwan_universities(
            [v["slug"] for v in produced_videos],
            [v["title"] for v in produced_videos],
        )
        if uses_taiwan_uni
        else []
    )

    return {
        "found": True,
        "channel_id": resolved["channel_id"],
        "display_name": cfg.get("display_name") or resolved["channel_id"],
        "channel_dir": resolved["channel_dir"],
        "config": cfg,
        "requested_platforms": req_platforms,
        "schedule_validation": sched_eval,
        "stats": {
            "total_produced_videos": len(produced_videos),
            "pass_videos": sum(1 for v in produced_videos if v["qa_status"] == "PASS"),
            "ready_unpublished_pass": len(ready_unpublished_pass),
            "publish_log_entries": len(entries),
            "series_counts": series_counts,
        },
        "recommended_series": recommended_series,
        "ready_unpublished_pass_videos": ready_unpublished_pass,
        "produced_slugs": [v["slug"] for v in produced_videos],
        "produced_titles": [v["title"] for v in produced_videos],
        "uncovered_taiwan_universities": uncovered_unis[:12],
        "recent_publish_log": entries[-10:],
    }


def stage_upload(
    project_dir: Path,
    artifact_dir: Path,
    aspect: str = "9:16",
    allow_unverified: bool = False,
) -> Dict[str, Any]:
    proj = Path(project_dir).resolve()
    if not proj.is_dir():
        raise FileNotFoundError(f"Project directory not found: {proj}")

    exports_dir = proj / "exports"
    suffix = "" if aspect == "9:16" else f"-{aspect.replace(':', 'x')}"
    candidate_mp4 = exports_dir / f"{proj.name}{suffix}.mp4"
    candidate_cover = exports_dir / f"{proj.name}{suffix}-cover.jpg"

    mp4_path, cover_path = _find_exports(proj)
    if candidate_mp4.is_file():
        mp4_path = candidate_mp4
    if candidate_cover.is_file():
        cover_path = candidate_cover

    if not mp4_path or not mp4_path.is_file():
        raise FileNotFoundError(f"No MP4 export found in {exports_dir}")

    meta = _probe_mp4_meta(mp4_path)
    qa_status = _extract_qa_status(proj, has_mp4=True)

    if meta.get("fullhd_or_higher") is False:
        raise ValueError(
            f"BLOCKED: Export {mp4_path.name} is below FullHD ({meta.get('resolution')}). Re-render at >=1080p before uploading."
        )
    if not allow_unverified and qa_status != "PASS":
        raise ValueError(
            f"BLOCKED: Project QA status is '{qa_status}' (must be PASS). Repair and re-qualify before staging upload."
        )

    uploads_dir = Path(artifact_dir).resolve() / "browser_sandbox" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)

    safe_base = slugify(proj.name) or "video"
    video_name = f"{safe_base}{suffix}.mp4"
    dst_mp4 = uploads_dir / video_name
    shutil.copy2(mp4_path, dst_mp4)

    cover_name = ""
    dst_cover = None
    if cover_path and cover_path.is_file():
        cover_name = f"{safe_base}{suffix}-cover{cover_path.suffix.lower() or '.jpg'}"
        dst_cover = uploads_dir / cover_name
        shutil.copy2(cover_path, dst_cover)

    return {
        "staged": True,
        "uploads_dir": str(uploads_dir),
        "video_filename": video_name,
        "cover_filename": cover_name,
        "video_staged_path": str(dst_mp4),
        "cover_staged_path": str(dst_cover) if dst_cover else "",
        "source_mp4": str(mp4_path),
        "source_cover": str(cover_path) if cover_path else "",
        "video_sha256": _sha256(mp4_path),
        "qa_status": qa_status,
        "meta": meta,
    }


def log_publish(
    channel_query: str,
    project_dir: Path,
    platform: str,
    status: str,
    scheduled_at: str = "",
    title: str = "",
    caption: str = "",
    hashtags: str = "",
    url: str = "",
    screenshot: str = "",
    note: str = "",
) -> Dict[str, Any]:
    resolved = resolve_channel(channel_query)
    if not resolved.get("found"):
        raise FileNotFoundError(f"Channel not found: {channel_query}")

    ch_dir = Path(resolved["channel_dir"])
    cfg = resolved["config"]
    proj = Path(project_dir).resolve()
    plat = normalize_platform(platform)

    try:
        rel_proj = proj.relative_to(CONTENTS_DIR.resolve()).as_posix()
    except ValueError:
        rel_proj = proj.name

    parts = rel_proj.split("/")
    series_slug = parts[0] if len(parts) >= 2 else "_ungrouped"
    video_slug = proj.name

    mp4_path, _ = _find_exports(proj)
    mp4_sha = _sha256(mp4_path) if mp4_path and mp4_path.is_file() else ""

    log_data = _load_publish_log(ch_dir)
    entries: List[Dict[str, Any]] = log_data.get("entries", [])

    now_str = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    record: Dict[str, Any] = {
        "logged_at": now_str,
        "project_dir": rel_proj,
        "series_slug": series_slug,
        "video_slug": video_slug,
        "mp4_sha256": mp4_sha,
        "platform": plat,
        "status": status,
        "scheduled_at": scheduled_at,
        "title": title,
        "caption": caption,
        "hashtags": hashtags,
        "url": url,
        "screenshot": screenshot,
        "note": note,
    }

    # Update existing entry for same (project_dir, platform, mp4_sha256) if retrying
    updated = False
    for i, existing in enumerate(entries):
        if (
            existing.get("project_dir") == rel_proj
            and existing.get("platform") == plat
            and existing.get("mp4_sha256") == mp4_sha
        ):
            entries[i] = record
            updated = True
            break
    if not updated:
        entries.append(record)

    log_data["entries"] = entries
    _save_publish_log(ch_dir, cfg, log_data)
    return {
        "logged": True,
        "updated_existing": updated,
        "channel_id": resolved["channel_id"],
        "publish_log_json": str(ch_dir / "publish-log.json"),
        "publish_log_md": str(ch_dir / "publish-log.md"),
        "record": record,
    }


def _cli() -> None:
    parser = argparse.ArgumentParser(description="Multi-channel profile & publish-log manager for d:\\video-ai")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List configured channels under channel/")

    p_res = sub.add_parser("resolve", help="Resolve channel name/alias to channel/<slug>/channel.yaml")
    p_res.add_argument("--query", required=True)

    p_init = sub.add_parser("init-channel", help="Scaffold a new channel profile + publish log")
    p_init.add_argument("--name", required=True)
    p_init.add_argument("--slug", default=None)
    p_init.add_argument("--niche", default="")
    p_init.add_argument("--language", default="vi")
    p_init.add_argument("--platforms", default="youtube,tiktok,facebook")

    p_audit = sub.add_parser("audit", help="Audit channel history, anti-duplicate list, series cadence & schedule windows")
    p_audit.add_argument("--channel", required=True)
    p_audit.add_argument("--schedule-at", default=None, help="Target publish datetime (ISO or 'YYYY-MM-DD HH:MM' or '18h DD/MM/YYYY')")
    p_audit.add_argument("--platforms", default=None, help="Comma-separated platforms (e.g. facebook,tiktok,youtube)")
    p_audit.add_argument("--no-sync", action="store_true")

    p_stage = sub.add_parser("stage-upload", help="Validate FullHD+ PASS export and copy into browser_sandbox/uploads/")
    p_stage.add_argument("--project", type=Path, required=True)
    p_stage.add_argument("--artifact-dir", type=Path, required=True)
    p_stage.add_argument("--aspect", default="9:16")
    p_stage.add_argument("--allow-unverified", action="store_true")

    p_log = sub.add_parser("log-publish", help="Record a platform publish/schedule/fallback result into publish-log")
    p_log.add_argument("--channel", required=True)
    p_log.add_argument("--project", type=Path, required=True)
    p_log.add_argument("--platform", required=True)
    p_log.add_argument(
        "--status",
        required=True,
        choices=("scheduled", "published", "draft_fallback", "private_fallback", "failed"),
    )
    p_log.add_argument("--scheduled-at", default="")
    p_log.add_argument("--title", default="")
    p_log.add_argument("--caption", default="")
    p_log.add_argument("--hashtags", default="")
    p_log.add_argument("--url", default="")
    p_log.add_argument("--screenshot", default="")
    p_log.add_argument("--note", default="")

    args = parser.parse_args()
    if args.cmd == "list":
        out: Any = list_channels()
    elif args.cmd == "resolve":
        out = resolve_channel(args.query)
    elif args.cmd == "init-channel":
        plats = [p.strip() for p in args.platforms.split(",") if p.strip()]
        out = init_channel(
            name=args.name,
            slug=args.slug,
            niche=args.niche,
            language=args.language,
            platforms=plats,
        )
    elif args.cmd == "audit":
        plats = [p.strip() for p in args.platforms.split(",") if p.strip()] if args.platforms else None
        out = audit_channel(
            channel_query=args.channel,
            schedule_at=args.schedule_at,
            platforms=plats,
            sync_catalog=not args.no_sync,
        )
    elif args.cmd == "stage-upload":
        out = stage_upload(
            project_dir=args.project,
            artifact_dir=args.artifact_dir,
            aspect=args.aspect,
            allow_unverified=args.allow_unverified,
        )
    else:
        out = log_publish(
            channel_query=args.channel,
            project_dir=args.project,
            platform=args.platform,
            status=args.status,
            scheduled_at=args.scheduled_at,
            title=args.title,
            caption=args.caption,
            hashtags=args.hashtags,
            url=args.url,
            screenshot=args.screenshot,
            note=args.note,
        )

    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    _cli()
