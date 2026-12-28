"""Multi-channel profile, local history audit, Chrome/agent-browser bridge, and publish-log manager.

Designed for the ``auto-publish-video`` Agent Skill in ``d:\\video-ai`` powered by
``vercel-labs/agent-browser`` connecting via ``--auto-connect`` to real desktop
Google Chrome profiles (e.g. ``Profile 4`` / ``Taiwan Chinese Lab``).

CLI usage::

    python d:\\video-ai\\shared\\channel_manager.py list
    python d:\\video-ai\\shared\\channel_manager.py list-chrome-profiles
    python d:\\video-ai\\shared\\channel_manager.py resolve --query "Taiwan Chinese Lab"
    python d:\\video-ai\\shared\\channel_manager.py init-channel --name "Kênh XYZ" --niche "Kiến thức công nghệ"
    python d:\\video-ai\\shared\\channel_manager.py audit --channel "Taiwan Chinese Lab" --schedule-at "18h ngày mai"
    python d:\\video-ai\\shared\\channel_manager.py browser-status --channel "Taiwan Chinese Lab"
    python d:\\video-ai\\shared\\channel_manager.py setup-chrome --channel "Taiwan Chinese Lab"
    python d:\\video-ai\\shared\\channel_manager.py open-tab --channel "Taiwan Chinese Lab" --platform tiktok
    python d:\\video-ai\\shared\\channel_manager.py prepare-upload --channel "Taiwan Chinese Lab" --project "d:\\video-ai\\contents\\..."
    python d:\\video-ai\\shared\\channel_manager.py log-publish --channel taiwan-chinese-lab --project "d:\\video-ai\\contents\\..." --platform tiktok --status scheduled --scheduled-at "2026-12-21T18:00:00+07:00"
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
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

from shared.agent_browser_chrome import (  # noqa: E402
    REMOTE_DEBUGGING_URL,
    inspect_browser_readiness,
    keep_agent_browser_session,
    list_chrome_profiles,
    open_url_in_chrome_profile,
)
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

DEFAULT_PLATFORM_URLS: Dict[str, str] = {
    "tiktok": "https://www.tiktok.com/tiktokstudio/upload",
    "youtube": "https://studio.youtube.com",
    "facebook": "https://business.facebook.com/latest/reels_composer",
    "instagram": "https://business.facebook.com/latest/reels_composer",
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

VN_WEEKDAY_MAP: Dict[str, int] = {
    "thu 2": 0,
    "thu hai": 0,
    "t2": 0,
    "monday": 0,
    "thu 3": 1,
    "thu ba": 1,
    "t3": 1,
    "tuesday": 1,
    "thu 4": 2,
    "thu tu": 2,
    "t4": 2,
    "wednesday": 2,
    "thu 5": 3,
    "thu nam": 3,
    "t5": 3,
    "thursday": 3,
    "thu 6": 4,
    "thu sau": 4,
    "t6": 4,
    "friday": 4,
    "thu 7": 5,
    "thu bay": 5,
    "t7": 5,
    "saturday": 5,
    "chu nhat": 6,
    "cn": 6,
    "sunday": 6,
}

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


def _fold_ascii(text: str) -> str:
    s = text.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", s.lower()).strip()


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


def _extract_time_hm(folded: str) -> Optional[Tuple[int, int]]:
    m = re.search(r"(?<!\d)(?P<h>\d{1,2})\s*(?:h(?P<mh>\d{2})?|:(?P<mc>\d{2}))(?!\d)", folded)
    if not m:
        m = re.search(r"(?<!\d)(?P<h>\d{1,2})\s*gio(?:\s*(?P<mg>\d{1,2}))?(?!\d)", folded)
        if not m:
            return None
        hour = int(m.group("h"))
        minute = int(m.group("mg") or 0)
    else:
        hour = int(m.group("h"))
        minute = int(m.group("mh") or m.group("mc") or 0)

    if any(tok in folded for tok in ("pm", "chieu", "toi")) and 1 <= hour <= 11:
        hour += 12
    elif "am" in folded and hour == 12:
        hour = 0
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        return None
    return hour, minute


def _parse_datetime(
    raw: str,
    tz_name: str = "Asia/Ho_Chi_Minh",
    now_override: Optional[dt.datetime] = None,
) -> dt.datetime:
    """Parse ISO, explicit date/time, or Vietnamese relative schedule strings."""
    tz = _get_tz(tz_name)
    now = (now_override or dt.datetime.now(tz)).astimezone(tz)
    s = raw.strip()

    # 1. ISO-8601
    try:
        parsed = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=tz)
        return parsed.astimezone(tz)
    except ValueError:
        pass

    # 2. Standard strptime formats
    for fmt in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%d-%m-%Y %H:%M", "%Y/%m/%d %H:%M"):
        try:
            return dt.datetime.strptime(s, fmt).replace(tzinfo=tz)
        except ValueError:
            continue

    folded = _fold_ascii(s)
    hm = _extract_time_hm(folded)

    # 3. Explicit DD/MM(/YYYY) with time
    m_date = re.search(
        r"(?<!\d)(?P<d>\d{1,2})[/-](?P<mo>\d{1,2})(?:[/-](?P<y>\d{2,4}))?(?!\d)", folded
    )
    if m_date and hm:
        hour, minute = hm
        day = int(m_date.group("d"))
        month = int(m_date.group("mo"))
        y_raw = m_date.group("y")
        year = int(y_raw) if y_raw else now.year
        if year < 100:
            year += 2000
        candidate = dt.datetime(year, month, day, hour, minute, tzinfo=tz)
        if not y_raw and candidate < now - dt.timedelta(hours=12):
            candidate = dt.datetime(year + 1, month, day, hour, minute, tzinfo=tz)
        return candidate

    # 4. Relative Vietnamese / English day words ("18h ngày mai", "20h hôm nay", "18h ngày kia")
    if hm:
        hour, minute = hm
        if any(w in folded for w in ("ngay kia", "ngay mot", " mot", "day after tomorrow")):
            target_date = now.date() + dt.timedelta(days=2)
            return dt.datetime(target_date.year, target_date.month, target_date.day, hour, minute, tzinfo=tz)
        if any(w in folded for w in ("ngay mai", "sang mai", "chieu mai", "toi mai", "tomorrow")) or re.search(
            r"\bmai\b", folded
        ):
            target_date = now.date() + dt.timedelta(days=1)
            return dt.datetime(target_date.year, target_date.month, target_date.day, hour, minute, tzinfo=tz)
        if any(w in folded for w in ("hom nay", "toi nay", "chieu nay", "sang nay", "today")):
            target_date = now.date()
            return dt.datetime(target_date.year, target_date.month, target_date.day, hour, minute, tzinfo=tz)

        # 5. Relative weekday ("18h thứ 6", "18h thứ 2 tuần sau", "18h chủ nhật")
        for label, target_wd in VN_WEEKDAY_MAP.items():
            if re.search(rf"\b{re.escape(label)}\b", folded):
                days_ahead = (target_wd - now.weekday()) % 7
                if "tuan sau" in folded or "next week" in folded:
                    days_ahead = (target_wd - now.weekday()) % 7
                    if days_ahead == 0:
                        days_ahead = 7
                    elif target_wd >= now.weekday():
                        days_ahead += 7
                elif days_ahead == 0:
                    candidate_today = dt.datetime(now.year, now.month, now.day, hour, minute, tzinfo=tz)
                    if candidate_today <= now:
                        days_ahead = 7
                target_date = now.date() + dt.timedelta(days=days_ahead)
                return dt.datetime(target_date.year, target_date.month, target_date.day, hour, minute, tzinfo=tz)

    raise ValueError(
        f"Cannot parse schedule datetime '{raw}'. Use ISO-8601 ('2026-12-21T18:00:00+07:00'), "
        "'2026-12-21 18:00', '18h 21/12/2026', or Vietnamese relative time like '18h ngày mai'."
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


def _browser_status_for_cfg(channel_id: str, cfg: Dict[str, Any]) -> Dict[str, Any]:
    bcfg = cfg.get("browser") or {}
    session_name = str(bcfg.get("session_name") or f"publish-{channel_id}")
    return inspect_browser_readiness(
        profile_directory=str(bcfg.get("chrome_profile_directory") or ""),
        profile_name=str(bcfg.get("chrome_profile_name") or ""),
        gaia_name=str(bcfg.get("chrome_gaia_name") or cfg.get("display_name") or ""),
        session_name=session_name,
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
        bcfg = cfg.get("browser") or {}
        results.append(
            {
                "channel_id": cfg.get("channel_id") or child.name,
                "display_name": cfg.get("display_name") or child.name,
                "aliases": cfg.get("aliases") or [],
                "has_config": cfg_path.is_file(),
                "channel_dir": str(child),
                "enabled_platforms": enabled_platforms,
                "chrome_profile": bcfg.get("chrome_profile_directory") or bcfg.get("chrome_gaia_name") or "",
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
    chrome_profile_directory: str = "",
    chrome_profile_name: str = "",
    chrome_gaia_name: str = "",
) -> Dict[str, Any]:
    cid = slugify(slug or name)
    if not cid:
        raise ValueError("Channel slug cannot be empty")
    ch_dir = CHANNELS_DIR / cid
    ch_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = ch_dir / "channel.yaml"
    if cfg_path.is_file():
        raise FileExistsError(f"Channel config already exists: {cfg_path}")

    enabled = [normalize_platform(p) for p in (platforms or ["tiktok"])]
    cfg: Dict[str, Any] = {
        "channel_id": cid,
        "display_name": name.strip(),
        "aliases": sorted({cid, name.strip().lower()}),
        "language": language,
        "timezone": "Asia/Ho_Chi_Minh",
        "niche": niche or "Chủ đề chính của kênh (cập nhật mô tả ngắn gọn)",
        "audience": "Người xem mục tiêu của kênh",
        "brand_voice": "Rõ ràng, tự nhiên, giàu giá trị thực tế, không câu view rẻ tiền",
        "browser": {
            "engine": "agent-browser",
            "connection_mode": "auto-connect",
            "session_name": f"publish-{cid}",
            "chrome_profile_directory": chrome_profile_directory,
            "chrome_profile_name": chrome_profile_name,
            "chrome_gaia_name": chrome_gaia_name or name.strip(),
        },
        "defaults": {
            "mode": "new",
            "history_source": "local",
            "autonomy": "full-auto",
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
            "tiktok": {
                "enabled": "tiktok" in enabled,
                "upload_url": DEFAULT_PLATFORM_URLS["tiktok"],
                "comments_url": "https://www.tiktok.com/tiktokstudio/comment",
                "handle": "",
                "account_name_check": name.strip(),
                "upload_cover": True,
                "allow_comments": True,
                "allow_duet": True,
                "allow_stitch": True,
                "ai_generated_label": False,
            },
            "youtube": {
                "enabled": "youtube" in enabled,
                "format": "shorts",
                "studio_url": DEFAULT_PLATFORM_URLS["youtube"],
                "comments_url": DEFAULT_PLATFORM_URLS["youtube"],
                "channel_name_check": name.strip(),
                "handle": "",
                "upload_cover": True,
                "auto_create_playlist": True,
                "made_for_kids": False,
                "altered_content_disclosure": False,
                "playlist_map": {},
            },
            "facebook": {
                "enabled": "facebook" in enabled,
                "format": "reels",
                "studio_url": "https://www.facebook.com/reels/create",
                "comments_url": "https://www.facebook.com/professional_dashboard/engagement/comments_manager/",
                "page_name_check": name.strip(),
                "page_url": "",
                "upload_cover": True,
                "auto_create_playlist": True,
                "playlist_map": {},
            },
        },
        "engagement": {
            "autonomy": "full-auto",
            "session_name": f"engage-{cid}",
            "max_replies_per_platform_per_run": 15,
            "max_daily_replies_per_platform": 40,
            "max_pins_per_video": 1,
            "delay_between_actions_sec": [3, 8],
            "auto_like_viewer_comments": True,
            "auto_pin_best_comment": True,
            "never_auto_delete_or_block": True,
            "reply_max_chars": {"tiktok": 145, "youtube": 350, "facebook": 400},
            "escalate_topics": [
                "báo giá, chuyển khoản, giao dịch thương mại",
                "khiếu nại, tranh cãi gay gắt, tố cáo",
                "yêu cầu thông tin liên hệ cá nhân ngoài kênh",
            ],
            "reply_style_notes": [
                "Trả lời thân thiện, tự nhiên theo đúng brand_voice, không dùng mẫu rập khuôn.",
            ],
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
        "# Dùng bởi Agent Skill: .agents/skills/auto-publish-video/SKILL.md (agent-browser + Chrome)\n\n"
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
    target = _parse_datetime(schedule_at, tz_name, now_override=now)
    delta_min = round((target - now).total_seconds() / 60.0, 1)

    per_platform: Dict[str, Any] = {}
    for p in platforms:
        min_m, max_m = PLATFORM_SCHEDULE_LIMITS_MIN.get(p, (20, 30 * 24 * 60))
        can_sched = min_m <= delta_min <= max_m
        reason = "OK"
        if delta_min < min_m:
            reason = (
                f"Quá gần ({delta_min:.0f} phút < tối thiểu {min_m} phút) -> "
                f"fallback {PLATFORM_FALLBACK_STATUS.get(p, 'draft_fallback')}"
            )
        elif delta_min > max_m:
            reason = (
                f"Quá xa ({delta_min / 1440:.1f} ngày > tối đa {max_m // 1440} ngày) -> "
                f"fallback {PLATFORM_FALLBACK_STATUS.get(p, 'draft_fallback')}"
            )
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
        "target_date_dmy": target.strftime("%d/%m/%Y"),
        "target_time_24h": target.strftime("%H:%M"),
        "target_time_12h": target.strftime("%I:%M %p").lstrip("0"),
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

    browser_status = _browser_status_for_cfg(resolved["channel_id"], cfg)

    return {
        "found": True,
        "channel_id": resolved["channel_id"],
        "display_name": cfg.get("display_name") or resolved["channel_id"],
        "channel_dir": resolved["channel_dir"],
        "config": cfg,
        "requested_platforms": req_platforms,
        "default_enabled_platforms": enabled_platforms,
        "schedule_validation": sched_eval,
        "browser_readiness": browser_status,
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


def prepare_upload(
    channel_query: str,
    project_dir: Path,
    aspect: str = "9:16",
    allow_unverified: bool = False,
) -> Dict[str, Any]:
    """Validate FullHD+ QA PASS video & cover and return direct local paths for agent-browser."""
    resolved = resolve_channel(channel_query)
    if not resolved.get("found"):
        raise FileNotFoundError(f"Channel not found: {channel_query}")
    cfg = resolved["config"]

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
            f"BLOCKED: Export {mp4_path.name} is below FullHD ({meta.get('resolution')}). "
            "Re-render at >=1080p before uploading."
        )
    if not allow_unverified and qa_status != "PASS":
        raise ValueError(
            f"BLOCKED: Project QA status is '{qa_status}' (must be PASS). "
            "Repair and re-qualify before uploading."
        )

    pack_path = exports_dir / "publish-pack.json"
    browser_status = _browser_status_for_cfg(resolved["channel_id"], cfg)

    return {
        "verified": True,
        "channel_id": resolved["channel_id"],
        "project_dir": str(proj),
        "video_path": str(mp4_path.resolve()),
        "cover_path": str(cover_path.resolve()) if (cover_path and cover_path.is_file()) else "",
        "publish_pack_path": str(pack_path.resolve()) if pack_path.is_file() else "",
        "publish_pack_exists": pack_path.is_file(),
        "video_sha256": _sha256(mp4_path),
        "qa_status": qa_status,
        "meta": meta,
        "browser_readiness": browser_status,
    }


def open_channel_tab(
    channel_query: str,
    platform: Optional[str] = None,
    url: Optional[str] = None,
    wait_sec: float = 2.5,
) -> Dict[str, Any]:
    """Open a platform upload URL (or custom URL) inside the channel's real Chrome profile."""
    resolved = resolve_channel(channel_query)
    if not resolved.get("found"):
        raise FileNotFoundError(f"Channel not found: {channel_query}")
    cfg = resolved["config"]
    cid = resolved["channel_id"]

    status_before = _browser_status_for_cfg(cid, cfg)
    prof_dir = status_before.get("resolved_profile_directory")
    if not prof_dir:
        raise RuntimeError(
            f"Could not resolve Chrome profile for channel '{cid}'. Check browser.* in {resolved['config_path']}."
        )

    target_url = (url or "").strip()
    plat_key = normalize_platform(platform) if platform else ""
    if not target_url:
        if not plat_key:
            raise ValueError("Provide either --platform or --url.")
        pcfg = (cfg.get("platforms") or {}).get(plat_key) or {}
        target_url = str(
            pcfg.get("upload_url")
            or pcfg.get("studio_url")
            or DEFAULT_PLATFORM_URLS.get(plat_key, "")
        )
    if not target_url:
        raise ValueError(f"No upload/studio URL configured for platform '{plat_key}'.")

    launch_info = open_url_in_chrome_profile(
        profile_directory=prof_dir,
        url=target_url,
        wait_sec=wait_sec,
    )
    status_after = _browser_status_for_cfg(cid, cfg)
    session_name = status_after["session_name"]

    return {
        "channel_id": cid,
        "platform": plat_key or "custom",
        "opened_url": target_url,
        "profile_directory": prof_dir,
        "launch": launch_info,
        "browser_readiness": status_after,
        "next_agent_browser_commands": [
            f"agent-browser --session {session_name} --auto-connect tab",
            f"agent-browser --session {session_name} --auto-connect --pin-tab tab <matching_tab_id>",
            f"agent-browser --session {session_name} --auto-connect snapshot -i",
        ],
    }


def setup_channel_chrome(channel_query: str) -> Dict[str, Any]:
    """Open chrome://inspect/#remote-debugging in the channel's Chrome profile for 1-time setup."""
    return open_channel_tab(
        channel_query=channel_query,
        url=REMOTE_DEBUGGING_URL,
        wait_sec=2.0,
    )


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
        "browser_engine": "agent-browser",
        "status": status,
        "scheduled_at": scheduled_at,
        "title": title,
        "caption": caption,
        "hashtags": hashtags,
        "url": url,
        "screenshot": screenshot,
        "note": note,
    }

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
    parser = argparse.ArgumentParser(
        description="Multi-channel profile, Chrome/agent-browser bridge & publish-log manager for d:\\video-ai"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List configured channels under channel/")
    sub.add_parser("list-chrome-profiles", help="List local Google Chrome profiles from Local State")

    p_res = sub.add_parser("resolve", help="Resolve channel name/alias to channel/<slug>/channel.yaml")
    p_res.add_argument("--query", required=True)

    p_init = sub.add_parser("init-channel", help="Scaffold a new channel profile + publish log")
    p_init.add_argument("--name", required=True)
    p_init.add_argument("--slug", default=None)
    p_init.add_argument("--niche", default="")
    p_init.add_argument("--language", default="vi")
    p_init.add_argument("--platforms", default="tiktok", help="Default enabled platforms (comma-separated)")
    p_init.add_argument("--chrome-profile-dir", default="", help="Chrome profile directory, e.g. 'Profile 4'")
    p_init.add_argument("--chrome-profile-name", default="", help="Chrome profile label, e.g. 'Henry 1'")
    p_init.add_argument("--chrome-gaia-name", default="", help="Google account name in Chrome, e.g. 'Taiwan Chinese Lab'")

    p_audit = sub.add_parser("audit", help="Audit local history, anti-duplicate list, series cadence & schedule windows")
    p_audit.add_argument("--channel", required=True)
    p_audit.add_argument(
        "--schedule-at",
        default=None,
        help="Target publish datetime (ISO, 'YYYY-MM-DD HH:MM', '18h DD/MM/YYYY', or '18h ngày mai')",
    )
    p_audit.add_argument("--platforms", default=None, help="Comma-separated platforms override (e.g. tiktok,facebook,youtube)")
    p_audit.add_argument("--no-sync", action="store_true")

    p_bstat = sub.add_parser("browser-status", help="Inspect agent-browser & Chrome (--auto-connect) readiness for a channel")
    p_bstat.add_argument("--channel", required=True)

    p_setup = sub.add_parser("setup-chrome", help="Open chrome://inspect/#remote-debugging inside the channel's Chrome profile")
    p_setup.add_argument("--channel", required=True)

    p_keep = sub.add_parser(
        "keep-session",
        help="Attach agent-browser --auto-connect once and hold the daemon alive (run with IsDaemon=true on Windows)",
    )
    p_keep.add_argument("--channel", required=True)
    p_keep.add_argument("--timeout", type=int, default=45)

    p_open = sub.add_parser("open-tab", help="Open a platform upload URL inside the channel's real Chrome profile")
    p_open.add_argument("--channel", required=True)
    p_open.add_argument("--platform", default=None, help="Platform name (tiktok, youtube, facebook, instagram)")
    p_open.add_argument("--url", default=None, help="Explicit URL to open instead of platform default")
    p_open.add_argument("--wait-sec", type=float, default=2.5)

    p_prep = sub.add_parser("prepare-upload", help="Validate FullHD+ PASS export & return local file paths for agent-browser upload")
    p_prep.add_argument("--channel", required=True)
    p_prep.add_argument("--project", type=Path, required=True)
    p_prep.add_argument("--aspect", default="9:16")
    p_prep.add_argument("--allow-unverified", action="store_true")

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
    elif args.cmd == "list-chrome-profiles":
        out = list_chrome_profiles()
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
            chrome_profile_directory=args.chrome_profile_dir,
            chrome_profile_name=args.chrome_profile_name,
            chrome_gaia_name=args.chrome_gaia_name,
        )
    elif args.cmd == "audit":
        plats = [p.strip() for p in args.platforms.split(",") if p.strip()] if args.platforms else None
        out = audit_channel(
            channel_query=args.channel,
            schedule_at=args.schedule_at,
            platforms=plats,
            sync_catalog=not args.no_sync,
        )
    elif args.cmd == "browser-status":
        resolved = resolve_channel(args.channel)
        if not resolved.get("found"):
            out = resolved
        else:
            out = _browser_status_for_cfg(resolved["channel_id"], resolved["config"])
    elif args.cmd == "setup-chrome":
        out = setup_channel_chrome(args.channel)
    elif args.cmd == "keep-session":
        resolved = resolve_channel(args.channel)
        if not resolved.get("found"):
            print(json.dumps(resolved, ensure_ascii=False, indent=2))
            sys.exit(1)
        bstat = _browser_status_for_cfg(resolved["channel_id"], resolved["config"])
        code = keep_agent_browser_session(
            session_name=bstat["session_name"],
            timeout_sec=args.timeout,
        )
        sys.exit(code)
    elif args.cmd == "open-tab":
        out = open_channel_tab(
            channel_query=args.channel,
            platform=args.platform,
            url=args.url,
            wait_sec=args.wait_sec,
        )
    elif args.cmd == "prepare-upload":
        out = prepare_upload(
            channel_query=args.channel,
            project_dir=args.project,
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
