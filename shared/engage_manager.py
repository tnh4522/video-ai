"""Multi-channel community engagement audit, guardrails, Chrome/agent-browser bridge, and engage-log manager.

Designed for the ``auto-engage-channel`` Agent Skill in ``d:\\video-ai`` powered by
``vercel-labs/agent-browser`` connecting via ``--auto-connect`` to real desktop
Google Chrome profiles (e.g. ``Profile 4`` / ``Taiwan Chinese Lab``).

Scope: Own-channel community management (reading & replying to viewer comments,
liking/hearting comments, pinning standout comments, and flagging sensitive/spam
comments for owner review — zero bulk spam or off-channel metric inflation).

CLI usage::

    python d:\\video-ai\\shared\\engage_manager.py audit --channel "Taiwan Chinese Lab"
    python d:\\video-ai\\shared\\engage_manager.py browser-status --channel "Taiwan Chinese Lab"
    python d:\\video-ai\\shared\\engage_manager.py setup-chrome --channel "Taiwan Chinese Lab"
    python d:\\video-ai\\shared\\engage_manager.py keep-session --channel "Taiwan Chinese Lab"
    python d:\\video-ai\\shared\\engage_manager.py open-inbox --channel "Taiwan Chinese Lab" --platform tiktok
    python d:\\video-ai\\shared\\engage_manager.py validate-reply --channel "Taiwan Chinese Lab" --platform tiktok --author "@user" --video-title "Video A" --comment "Cảm ơn ad!" --reply "Cảm ơn bạn đã ủng hộ nhé!"
    python d:\\video-ai\\shared\\engage_manager.py log-engage --channel taiwan-chinese-lab --platform tiktok --action replied_and_liked --video-title "Video A" --author "@user" --comment "Cảm ơn ad!" --reply "Cảm ơn bạn đã ủng hộ nhé!"
    python d:\\video-ai\\shared\\engage_manager.py init-log --channel "Taiwan Chinese Lab"
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from shared.agent_browser_chrome import (  # noqa: E402
    REMOTE_DEBUGGING_URL,
    inspect_browser_readiness,
    keep_agent_browser_session,
    open_url_in_chrome_profile,
)
from shared.channel_manager import (  # noqa: E402
    CONTENTS_DIR,
    _fold_ascii,
    _get_tz,
    _load_publish_log,
    normalize_platform,
    resolve_channel,
)

try:
    from shared.zh_tw_chalkboard.assets import find_simplified_chars  # noqa: E402
except Exception:  # pragma: no cover - fallback if optional module is missing

    def find_simplified_chars(_text: str) -> List[str]:
        return []


DEFAULT_COMMENT_URLS: Dict[str, str] = {
    "tiktok": "https://www.tiktok.com/tiktokstudio/comment",
    "youtube": "https://studio.youtube.com",
    "facebook": "https://www.facebook.com/professional_dashboard/engagement/comments_manager/",
    "instagram": "https://business.facebook.com/latest/inbox/all",
}

DEFAULT_REPLY_MAX_CHARS: Dict[str, int] = {
    "tiktok": 145,  # TikTok hard limit is 150 chars
    "youtube": 350,
    "facebook": 400,
    "instagram": 400,
}

OTHER_PLATFORM_PATTERNS: Dict[str, List[Tuple[str, str]]] = {
    "tiktok": [
        (r"\byoutube\b|\byt\b|\bshorts\b", "YouTube / Shorts"),
        (r"\bfacebook\b|\bfb\b|\breels\b", "Facebook / Reels"),
        (r"\binstagram\b|\big\b", "Instagram"),
    ],
    "youtube": [
        (r"\btiktok\b|\btik\s*tok\b|\btop\s*top\b", "TikTok"),
        (r"\bfacebook\b|\bfb\b|\breels\b", "Facebook / Reels"),
        (r"\binstagram\b|\big\b", "Instagram"),
    ],
    "facebook": [
        (r"\btiktok\b|\btik\s*tok\b|\btop\s*top\b", "TikTok"),
        (r"\byoutube\b|\byt\b|\bshorts\b", "YouTube / Shorts"),
        (r"\binstagram\b|\big\b", "Instagram"),
    ],
    "instagram": [
        (r"\btiktok\b|\btik\s*tok\b|\btop\s*top\b", "TikTok"),
        (r"\byoutube\b|\byt\b|\bshorts\b", "YouTube / Shorts"),
        (r"\bfacebook\b|\bfb\b", "Facebook"),
    ],
}

# Spam / phishing / scam comment patterns (ASCII-folded Vietnamese + English)
SPAM_PATTERNS: List[Tuple[str, str]] = [
    (r"https?://\S+|www\.\S+|t\.me/\S+|bit\.ly/\S+|wa\.me/\S+", "chứa liên kết ngoài nghi spam/phishing"),
    (
        r"\b(tai xiu|no hu|nha cai|keo bong|ca cuoc|xoc dia|lo de|danh bai|casino|kubet|789bet|jun88|new88)\b",
        "spam cá cược / cờ bạc",
    ),
    (
        r"\b(kiem tien online|viec nhe luong cao|tuyen ctv|thu nhap thu dong|lai suat|airdrop|usdt|forex|san bo)\b",
        "spam tài chính / tuyển dụng mờ ám",
    ),
    (r"\b(follow cheo|sub cheo|tuong tac cheo|f4f|sub4sub|check bio|nhan qua mien phi)\b", "spam kéo tương tác chéo"),
]

# Sensitive / escalation patterns (ASCII-folded Vietnamese + raw Traditional/Simplified CJK)
SENSITIVE_PATTERNS_ASCII: List[Tuple[str, str]] = [
    (
        r"\b(hoc phi bao nhieu|bao gia|chuyen khoan|so tai khoan|stk|mua khoa hoc|gia khoa hoc|dong tien|dat coc|dang ky lop rieng)\b",
        "yêu cầu báo giá / học phí / giao dịch khóa học",
    ),
    (
        r"\b(cam ket dau|chac chan dau|bao dau|dich vu visa|lam visa|bao lanh|di chui|lam chui|tron ra ngoai|nhap cu|phap ly|luat su)\b",
        "câu hỏi nhạy cảm về cam kết visa / học bổng / pháp lý / di trú",
    ),
    (
        r"\b(lua dao|scam|boc phot|hoan tien|refund|khieu nai|kien cao|treo dau de|an chan|mat day|rac ruoi|do ngu)\b",
        "khiếu nại / tranh cãi / công kích / tố cáo",
    ),
    (
        r"\b(so dien thoai|cho xin sdt|xin sdt|cho zalo|xin zalo|add zalo|ket ban zalo|line ca nhan|nhan rieng|inbox rieng)\b",
        "yêu cầu thông tin liên hệ cá nhân (SĐT / Zalo / LINE)",
    ),
    (
        r"\b(doc lap dai loan|mot trung quoc|thong nhat vu luc|duong luoi bo|dai doc|chinh tri|phan dong)\b",
        "chủ đề chính trị / lãnh thổ nhạy cảm",
    ),
]

SENSITIVE_PATTERNS_RAW: List[Tuple[str, str]] = [
    (r"(台獨|臺獨|武統|九二共識|一個中國|兩岸統一)", "chủ đề chính trị nhạy cảm (CJK)"),
    (r"(?<!\d)(?:\+84|\+886|0[35789]\d{8}|09\d{8})(?!\d)", "chứa số điện thoại cá nhân"),
]

PLACEHOLDER_PATTERNS: List[str] = [
    r"\{\{.*?\}\}",
    r"\[(?:ten|name|video|link|url|chu de|tu vung|placeholder)[^\]]*\]",
    r"\b(?:TODO|TBD|FIXME|XXX)\b",
]

VALID_ACTIONS = (
    "replied",
    "liked",
    "pinned",
    "replied_and_liked",
    "replied_liked_pinned",
    "escalated_sensitive",
    "skipped_spam",
    "skipped_already_replied",
    "failed",
)

VALID_CATEGORIES = (
    "praise",
    "question_vocab",
    "question_study_abroad",
    "topic_request",
    "general",
    "sensitive",
    "spam",
    "negative",
)

VALID_STATUSES = ("completed", "needs_review", "skipped", "failed")

COMPLETED_ACTIONS = {
    "replied",
    "liked",
    "pinned",
    "replied_and_liked",
    "replied_liked_pinned",
}
REPLY_ACTIONS = {"replied", "replied_and_liked", "replied_liked_pinned"}


def _default_status_for_action(action: str) -> str:
    if action in COMPLETED_ACTIONS:
        return "completed"
    if action == "escalated_sensitive":
        return "needs_review"
    if action in ("skipped_spam", "skipped_already_replied"):
        return "skipped"
    return "failed"


def resolve_engagement_config(channel_id: str, cfg: Dict[str, Any]) -> Dict[str, Any]:
    raw = cfg.get("engagement") if isinstance(cfg.get("engagement"), dict) else {}
    bcfg = cfg.get("browser") if isinstance(cfg.get("browser"), dict) else {}

    reply_max_chars = dict(DEFAULT_REPLY_MAX_CHARS)
    if isinstance(raw.get("reply_max_chars"), dict):
        for k, v in raw["reply_max_chars"].items():
            try:
                reply_max_chars[normalize_platform(str(k))] = int(v)
            except Exception:
                continue

    delay_raw = raw.get("delay_between_actions_sec")
    if isinstance(delay_raw, list) and len(delay_raw) == 2:
        delay_range = [int(delay_raw[0]), int(delay_raw[1])]
    else:
        delay_range = [3, 8]

    return {
        "autonomy": str(raw.get("autonomy") or "full-auto"),
        "session_name": str(
            raw.get("session_name") or f"engage-{channel_id}" or bcfg.get("session_name")
        ),
        "max_replies_per_platform_per_run": int(raw.get("max_replies_per_platform_per_run") or 15),
        "max_daily_replies_per_platform": int(raw.get("max_daily_replies_per_platform") or 40),
        "max_pins_per_video": int(raw.get("max_pins_per_video") or 1),
        "delay_between_actions_sec": delay_range,
        "auto_like_viewer_comments": bool(raw.get("auto_like_viewer_comments", True)),
        "auto_pin_best_comment": bool(raw.get("auto_pin_best_comment", True)),
        "never_auto_delete_or_block": bool(raw.get("never_auto_delete_or_block", True)),
        "reply_max_chars": reply_max_chars,
        "escalate_topics": list(raw.get("escalate_topics") or []),
        "reply_style_notes": list(raw.get("reply_style_notes") or []),
    }


def resolve_platform_comments_url(cfg: Dict[str, Any], platform: str) -> str:
    plat = normalize_platform(platform)
    pcfg = (cfg.get("platforms") or {}).get(plat)
    if isinstance(pcfg, dict):
        explicit = str(pcfg.get("comments_url") or "").strip()
        if explicit:
            return explicit
        studio_url = str(pcfg.get("studio_url") or "").strip()
        if plat == "youtube" and "/channel/" in studio_url:
            return f"{studio_url.rstrip('/')}/comments/inbox"
        if plat == "facebook" and "business.facebook.com" in studio_url:
            return "https://business.facebook.com/latest/inbox/all"
    return DEFAULT_COMMENT_URLS.get(plat, "")


def _browser_status_for_engage(channel_id: str, cfg: Dict[str, Any]) -> Dict[str, Any]:
    bcfg = cfg.get("browser") or {}
    ecfg = resolve_engagement_config(channel_id, cfg)
    status = inspect_browser_readiness(
        profile_directory=str(bcfg.get("chrome_profile_directory") or ""),
        profile_name=str(bcfg.get("chrome_profile_name") or ""),
        gaia_name=str(bcfg.get("chrome_gaia_name") or cfg.get("display_name") or ""),
        session_name=ecfg["session_name"],
    )
    if isinstance(status.get("example_commands"), dict):
        status["example_commands"]["keep_session"] = (
            f"python d:\\video-ai\\shared\\engage_manager.py keep-session --channel \"{cfg.get('display_name') or channel_id}\""
        )
    return status


def compute_comment_key(
    platform: str,
    video_ref: str,
    author: str,
    comment_text: str,
) -> str:
    """Build deterministic deduplication key for a viewer comment."""
    plat = normalize_platform(platform)
    v_norm = re.sub(r"\s+", " ", (video_ref or "").strip().lower())
    a_norm = re.sub(r"\s+", " ", (author or "").strip().lstrip("@").lower())
    c_norm = re.sub(r"\s+", " ", (comment_text or "").strip().lower())
    digest = hashlib.sha256(f"{plat}|{v_norm}|{a_norm}|{c_norm}".encode("utf-8")).hexdigest()[:16]
    return f"{plat}:{digest}"


def _load_engage_log(channel_dir: Path) -> Dict[str, Any]:
    log_path = channel_dir / "engage-log.json"
    if not log_path.is_file():
        return {"channel_id": channel_dir.name, "updated_at": "", "entries": []}
    try:
        data = json.loads(log_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("entries"), list):
            return data
    except Exception:
        pass
    return {"channel_id": channel_dir.name, "updated_at": "", "entries": []}


def _esc_md(text: str, max_len: int = 160) -> str:
    cleaned = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 1].rstrip() + "…"
    return cleaned.replace("|", "\\|")


def _render_engage_log_md(channel_cfg: Dict[str, Any], log_data: Dict[str, Any]) -> str:
    display = channel_cfg.get("display_name") or log_data.get("channel_id") or "Channel"
    cid = channel_cfg.get("channel_id") or log_data.get("channel_id") or ""
    entries: List[Dict[str, Any]] = log_data.get("entries", [])

    completed_cnt = sum(1 for e in entries if e.get("status") == "completed")
    review_items = [e for e in entries if e.get("status") == "needs_review"]
    skipped_cnt = sum(1 for e in entries if e.get("status") == "skipped")
    failed_cnt = sum(1 for e in entries if e.get("status") == "failed")

    by_platform: Dict[str, int] = {}
    for e in entries:
        p = str(e.get("platform") or "other")
        by_platform[p] = by_platform.get(p, 0) + 1
    plat_summary = ", ".join(f"`{k}`: {v}" for k, v in sorted(by_platform.items())) or "—"

    lines: List[str] = [
        f"# Nhật Ký Tương Tác Cộng Đồng — {display} (`{cid}`)",
        "",
        "> Tự động cập nhật bởi [`shared/engage_manager.py`](../../shared/engage_manager.py) · Đồng bộ với [`engage-log.json`](engage-log.json).",
        "",
        f"- **Cập nhật lần cuối:** `{log_data.get('updated_at') or '—'}`",
        f"- **Tổng lượt ghi nhận:** `{len(entries)}` (Đã xử lý: `{completed_cnt}` · Cần duyệt: `{len(review_items)}` · Bỏ qua/Spam: `{skipped_cnt}` · Lỗi: `{failed_cnt}`)",
        f"- **Theo nền tảng:** {plat_summary}",
        "",
    ]

    if review_items:
        lines.extend(
            [
                "## Bình luận nhạy cảm / Cần chủ kênh xem xét",
                "",
                "| # | Thời điểm | Nền tảng | Video | Người xem | Bình luận gốc | Lý do & Gợi ý xử lý |",
                "| :---: | :--- | :---: | :--- | :--- | :--- | :--- |",
            ]
        )
        for idx, item in enumerate(reversed(review_items), start=1):
            vid = _esc_md(item.get("video_title") or "—", 60)
            vurl = item.get("video_url") or ""
            vid_cell = f"[{vid}]({vurl})" if vurl else vid
            reason = _esc_md(item.get("note") or "Nội dung nhạy cảm", 120)
            draft = _esc_md(item.get("reply_text") or "", 120)
            detail = f"{reason}" + (f" · _Gợi ý:_ {draft}" if draft else "")
            lines.append(
                f"| {idx} | `{item.get('logged_at') or '—'}` | `{item.get('platform') or '—'}` | {vid_cell} | "
                f"`{_esc_md(item.get('comment_author') or '—', 40)}` | {_esc_md(item.get('comment_text') or '—', 140)} | {detail} |"
            )
        lines.append("")

    if not entries:
        lines.append("_Chưa có lượt tương tác bình luận nào được ghi nhận cho kênh này._")
        lines.append("")
        return "\n".join(lines)

    lines.extend(
        [
            "## Lịch sử tương tác gần đây",
            "",
            "| # | Thời điểm | Nền tảng | Video | Người xem | Bình luận | Hành động | Trạng thái | Phản hồi / Ghi chú |",
            "| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :---: | :--- |",
        ]
    )
    for idx, item in enumerate(reversed(entries), start=1):
        logged_at = item.get("logged_at") or "—"
        platform = item.get("platform") or "—"
        vid = _esc_md(item.get("video_title") or "—", 55)
        vurl = item.get("video_url") or ""
        vid_cell = f"[{vid}]({vurl})" if vurl else vid
        author = _esc_md(item.get("comment_author") or "—", 36)
        comment = _esc_md(item.get("comment_text") or "—", 120)
        action = item.get("action") or "—"
        status = item.get("status") or "—"
        reply = _esc_md(item.get("reply_text") or "", 140)
        note = _esc_md(item.get("note") or "", 100)
        parts = []
        if reply:
            parts.append(reply)
        if note:
            parts.append(f"_{note}_")
        detail = " · ".join(parts) or "—"
        lines.append(
            f"| {idx} | `{logged_at}` | `{platform}` | {vid_cell} | `{author}` | {comment} | `{action}` | **{status}** | {detail} |"
        )
    lines.append("")
    return "\n".join(lines)


def _save_engage_log(channel_dir: Path, channel_cfg: Dict[str, Any], log_data: Dict[str, Any]) -> None:
    now_iso = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    log_data["channel_id"] = channel_cfg.get("channel_id") or channel_dir.name
    log_data["updated_at"] = now_iso
    (channel_dir / "engage-log.json").write_text(
        json.dumps(log_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (channel_dir / "engage-log.md").write_text(
        _render_engage_log_md(channel_cfg, log_data), encoding="utf-8"
    )


def init_engage_log(channel_query: str) -> Dict[str, Any]:
    resolved = resolve_channel(channel_query)
    if not resolved.get("found"):
        return resolved
    ch_dir = Path(resolved["channel_dir"])
    cfg = resolved["config"]
    log_data = _load_engage_log(ch_dir)
    _save_engage_log(ch_dir, cfg, log_data)
    return {
        "initialized": True,
        "channel_id": resolved["channel_id"],
        "engage_log_json": str(ch_dir / "engage-log.json"),
        "engage_log_md": str(ch_dir / "engage-log.md"),
        "existing_entries": len(log_data.get("entries", [])),
    }


def _today_stats(entries: List[Dict[str, Any]], today_prefix: str) -> Dict[str, Dict[str, int]]:
    stats: Dict[str, Dict[str, int]] = {}
    for e in entries:
        logged_at = str(e.get("logged_at") or "")
        if not logged_at.startswith(today_prefix):
            continue
        p = str(e.get("platform") or "other")
        bucket = stats.setdefault(
            p,
            {"replies": 0, "likes": 0, "pins": 0, "escalated": 0, "skipped": 0, "failed": 0},
        )
        act = str(e.get("action") or "")
        st = str(e.get("status") or "")
        if act in REPLY_ACTIONS and st == "completed":
            bucket["replies"] += 1
        if e.get("liked") or act in ("liked", "replied_and_liked", "replied_liked_pinned"):
            if st == "completed":
                bucket["likes"] += 1
        if e.get("pinned") or act in ("pinned", "replied_liked_pinned"):
            if st == "completed":
                bucket["pins"] += 1
        if st == "needs_review":
            bucket["escalated"] += 1
        elif st == "skipped":
            bucket["skipped"] += 1
        elif st == "failed":
            bucket["failed"] += 1
    return stats


def audit_engagement(
    channel_query: str,
    platforms: Optional[List[str]] = None,
    max_per_platform: Optional[int] = None,
) -> Dict[str, Any]:
    resolved = resolve_channel(channel_query)
    if not resolved.get("found"):
        return resolved

    ch_dir = Path(resolved["channel_dir"])
    cfg = resolved["config"]
    cid = resolved["channel_id"]
    tz_name = str(cfg.get("timezone") or "Asia/Ho_Chi_Minh")
    now = dt.datetime.now(_get_tz(tz_name))
    today_prefix = now.strftime("%Y-%m-%d")

    enabled_platforms = [
        p
        for p, pcfg in (cfg.get("platforms") or {}).items()
        if isinstance(pcfg, dict) and pcfg.get("enabled", True)
    ]
    req_platforms = [normalize_platform(p) for p in platforms] if platforms else enabled_platforms

    ecfg = resolve_engagement_config(cid, cfg)
    if max_per_platform is not None and max_per_platform > 0:
        ecfg["max_replies_per_platform_per_run"] = min(
            max_per_platform, ecfg["max_daily_replies_per_platform"]
        )

    engage_log = _load_engage_log(ch_dir)
    entries: List[Dict[str, Any]] = engage_log.get("entries", [])
    today_by_platform = _today_stats(entries, today_prefix)

    handled_keys = sorted(
        {
            str(e.get("comment_key"))
            for e in entries
            if e.get("comment_key") and e.get("status") in ("completed", "skipped")
        }
    )
    pending_review = [e for e in entries if e.get("status") == "needs_review"]

    publish_log = _load_publish_log(ch_dir)
    pub_entries = publish_log.get("entries", [])
    recent_posts_by_platform: Dict[str, List[Dict[str, Any]]] = {p: [] for p in req_platforms}
    for pe in reversed(pub_entries):
        plat = str(pe.get("platform") or "")
        if plat in recent_posts_by_platform and len(recent_posts_by_platform[plat]) < 10:
            recent_posts_by_platform[plat].append(
                {
                    "title": pe.get("title") or pe.get("video_slug") or "",
                    "series_slug": pe.get("series_slug") or "",
                    "status": pe.get("status") or "",
                    "scheduled_at": pe.get("scheduled_at") or "",
                    "url": pe.get("url") or "",
                }
            )

    platform_plan: Dict[str, Any] = {}
    for p in req_platforms:
        today_replies = today_by_platform.get(p, {}).get("replies", 0)
        remaining_daily = max(0, ecfg["max_daily_replies_per_platform"] - today_replies)
        allowed_this_run = min(ecfg["max_replies_per_platform_per_run"], remaining_daily)
        platform_plan[p] = {
            "comments_url": resolve_platform_comments_url(cfg, p),
            "today_replies": today_replies,
            "remaining_daily_quota": remaining_daily,
            "allowed_replies_this_run": allowed_this_run,
            "reply_max_chars": ecfg["reply_max_chars"].get(p, 350),
            "recent_published_posts": recent_posts_by_platform.get(p, []),
        }

    proof_dir = CONTENTS_DIR / "_engage-proofs" / cid / today_prefix
    browser_status = _browser_status_for_engage(cid, cfg)

    return {
        "found": True,
        "channel_id": cid,
        "display_name": cfg.get("display_name") or cid,
        "channel_dir": resolved["channel_dir"],
        "now_iso": now.isoformat(timespec="minutes"),
        "requested_platforms": req_platforms,
        "default_enabled_platforms": enabled_platforms,
        "brand_voice": cfg.get("brand_voice") or "",
        "niche": cfg.get("niche") or "",
        "content_rules": cfg.get("content_rules") or {},
        "engagement_config": ecfg,
        "platform_plan": platform_plan,
        "proof_dir": str(proof_dir),
        "browser_readiness": browser_status,
        "stats": {
            "total_logged_entries": len(entries),
            "handled_dedup_keys": len(handled_keys),
            "pending_needs_review": len(pending_review),
            "today_by_platform": today_by_platform,
        },
        "handled_comment_keys": handled_keys[-200:],
        "pending_review_entries": pending_review[-20:],
        "recent_engage_log": entries[-15:],
    }


def _detect_spam(comment_text: str) -> List[str]:
    folded = _fold_ascii(comment_text)
    reasons: List[str] = []
    for pat, label in SPAM_PATTERNS:
        if re.search(pat, folded, flags=re.IGNORECASE):
            reasons.append(label)
    return reasons


def _detect_sensitive(text: str) -> List[str]:
    folded = _fold_ascii(text)
    reasons: List[str] = []
    for pat, label in SENSITIVE_PATTERNS_ASCII:
        if re.search(pat, folded, flags=re.IGNORECASE):
            reasons.append(label)
    for pat, label in SENSITIVE_PATTERNS_RAW:
        if re.search(pat, text or "", flags=re.IGNORECASE):
            reasons.append(label)
    return reasons


def validate_reply(
    channel_query: str,
    platform: str,
    comment_text: str,
    reply_text: str = "",
    author: str = "",
    video_title: str = "",
    video_url: str = "",
    want_reply: bool = True,
    want_pin: bool = False,
) -> Dict[str, Any]:
    """Validate comment triage and draft reply against all safety, language, and dedup rules."""
    resolved = resolve_channel(channel_query)
    if not resolved.get("found"):
        return resolved

    ch_dir = Path(resolved["channel_dir"])
    cfg = resolved["config"]
    cid = resolved["channel_id"]
    plat = normalize_platform(platform)
    ecfg = resolve_engagement_config(cid, cfg)
    rules = cfg.get("content_rules") or {}

    video_ref = video_url.strip() or video_title.strip()
    comment_key = compute_comment_key(plat, video_ref, author, comment_text)

    engage_log = _load_engage_log(ch_dir)
    entries: List[Dict[str, Any]] = engage_log.get("entries", [])

    tz_name = str(cfg.get("timezone") or "Asia/Ho_Chi_Minh")
    today_prefix = dt.datetime.now(_get_tz(tz_name)).strftime("%Y-%m-%d")
    today_stats = _today_stats(entries, today_prefix)
    today_replies = today_stats.get(plat, {}).get("replies", 0)

    errors: List[str] = []
    warnings: List[str] = []

    # 1. Deduplication check
    for existing in entries:
        if existing.get("comment_key") == comment_key and existing.get("status") in (
            "completed",
            "skipped",
        ):
            return {
                "allowed": False,
                "decision": "skip_duplicate",
                "comment_key": comment_key,
                "platform": plat,
                "errors": [
                    f"Bình luận này đã được xử lý trước đó ({existing.get('logged_at')} · {existing.get('action')})."
                ],
                "warnings": [],
                "pin_allowed": False,
            }

    # 2. Daily quota guard
    if want_reply and today_replies >= ecfg["max_daily_replies_per_platform"]:
        return {
            "allowed": False,
            "decision": "quota_reached",
            "comment_key": comment_key,
            "platform": plat,
            "today_replies": today_replies,
            "max_daily_replies": ecfg["max_daily_replies_per_platform"],
            "errors": [
                f"Đã đạt giới hạn {ecfg['max_daily_replies_per_platform']} phản hồi/ngày trên {plat}."
            ],
            "warnings": [],
            "pin_allowed": False,
        }

    # 3. Spam / phishing check on viewer comment
    spam_reasons = _detect_spam(comment_text)
    if spam_reasons:
        return {
            "allowed": False,
            "decision": "skip_spam",
            "comment_key": comment_key,
            "platform": plat,
            "spam_reasons": spam_reasons,
            "errors": [f"Phát hiện bình luận nghi spam: {'; '.join(spam_reasons)}."],
            "warnings": [
                "KHÔNG trả lời, KHÔNG thả tim và KHÔNG tự ý xóa/chặn. Ghi log skipped_spam để chủ kênh tự xử lý."
            ],
            "pin_allowed": False,
        }

    # 4. Sensitive / escalation check on viewer comment & draft reply
    sensitive_reasons = _detect_sensitive(comment_text)
    reply_sensitive = _detect_sensitive(reply_text) if reply_text else []
    for r in reply_sensitive:
        if r not in sensitive_reasons:
            sensitive_reasons.append(f"(trong câu trả lời nháp) {r}")
    if sensitive_reasons:
        return {
            "allowed": False,
            "decision": "escalate_sensitive",
            "comment_key": comment_key,
            "platform": plat,
            "sensitive_reasons": sensitive_reasons,
            "errors": [
                f"Bình luận chứa nội dung nhạy cảm cần chủ kênh duyệt: {'; '.join(sensitive_reasons)}."
            ],
            "warnings": [
                "KHÔNG tự gửi phản hồi. Ghi log action=escalated_sensitive kèm câu trả lời gợi ý để báo cáo chủ kênh."
            ],
            "pin_allowed": False,
        }

    # 5. Pin eligibility check
    existing_pins_for_video = sum(
        1
        for e in entries
        if e.get("platform") == plat
        and e.get("status") == "completed"
        and (e.get("pinned") or e.get("action") in ("pinned", "replied_liked_pinned"))
        and (
            (video_url and e.get("video_url") == video_url)
            or (video_title and _fold_ascii(str(e.get("video_title") or "")) == _fold_ascii(video_title))
        )
    )
    pin_allowed = bool(
        ecfg["auto_pin_best_comment"] and existing_pins_for_video < ecfg["max_pins_per_video"]
    )
    if want_pin and not pin_allowed:
        warnings.append(
            f"Video này đã có {existing_pins_for_video}/{ecfg['max_pins_per_video']} bình luận ghim trên {plat} -> bỏ qua thao tác ghim."
        )

    # 6. Validate reply text if sending a reply
    reply_clean = (reply_text or "").strip()
    max_chars = ecfg["reply_max_chars"].get(plat, 350)
    if want_reply:
        if not reply_clean:
            errors.append("Nội dung phản hồi đang trống.")
        if len(reply_clean) > max_chars:
            errors.append(
                f"Phản hồi quá dài cho {plat} ({len(reply_clean)} > {max_chars} ký tự). Hãy rút gọn tự nhiên hơn."
            )

        # Strict Traditional Chinese gate (100% 繁體中文)
        if rules.get("strict_traditional_chinese"):
            bad_simp = find_simplified_chars(reply_clean)
            if bad_simp:
                errors.append(
                    f"Phát hiện chữ Hán Giản thể trong phản hồi ({bad_simp}) — vi phạm strict_traditional_chinese. Hãy đổi sang 100% Phồn thể (繁體中文)!"
                )

        # Cross-platform mention guard
        if rules.get("forbidden_cross_platform_mentions"):
            reply_folded = _fold_ascii(reply_clean)
            for pat, other_name in OTHER_PLATFORM_PATTERNS.get(plat, []):
                if re.search(pat, reply_folded, flags=re.IGNORECASE):
                    errors.append(
                        f"Phản hồi trên {plat} có nhắc tới nền tảng khác ({other_name}) — vi phạm forbidden_cross_platform_mentions."
                    )

        # Placeholder guard (check ASCII-folded text so Vietnamese placeholders like [Tên], [Chủ đề] are caught)
        reply_folded_placeholder = _fold_ascii(reply_clean)
        for pat in PLACEHOLDER_PATTERNS:
            if re.search(pat, reply_clean, flags=re.IGNORECASE) or re.search(
                pat, reply_folded_placeholder, flags=re.IGNORECASE
            ):
                errors.append(f"Phản hồi còn chứa chuỗi placeholder chưa điền khớp '{pat}'.")

        # Anti-robotic exact duplicate reply guard (last 20 replies on platform)
        recent_replies = [
            re.sub(r"\s+", " ", str(e.get("reply_text") or "").strip().lower())
            for e in entries[-40:]
            if e.get("platform") == plat and e.get("status") == "completed" and e.get("reply_text")
        ][-20:]
        norm_reply = re.sub(r"\s+", " ", reply_clean.lower())
        if norm_reply and norm_reply in recent_replies:
            errors.append(
                "Câu trả lời trùng khớp 100% với một phản hồi gần đây trên cùng nền tảng — hãy diễn đạt tự nhiên và cá nhân hóa theo bình luận của người xem."
            )

    if errors:
        return {
            "allowed": False,
            "decision": "fix_required",
            "comment_key": comment_key,
            "platform": plat,
            "reply_length": len(reply_clean),
            "reply_max_chars": max_chars,
            "pin_allowed": pin_allowed,
            "errors": errors,
            "warnings": warnings,
        }

    return {
        "allowed": True,
        "decision": "auto_send",
        "comment_key": comment_key,
        "platform": plat,
        "reply_length": len(reply_clean),
        "reply_max_chars": max_chars,
        "pin_allowed": pin_allowed,
        "errors": [],
        "warnings": warnings,
    }


def open_engage_inbox(
    channel_query: str,
    platform: Optional[str] = None,
    url: Optional[str] = None,
    wait_sec: float = 2.5,
) -> Dict[str, Any]:
    """Open the platform's own-channel comment inbox inside the channel's real Chrome profile."""
    resolved = resolve_channel(channel_query)
    if not resolved.get("found"):
        raise FileNotFoundError(f"Channel not found: {channel_query}")
    cfg = resolved["config"]
    cid = resolved["channel_id"]

    status_before = _browser_status_for_engage(cid, cfg)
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
        target_url = resolve_platform_comments_url(cfg, plat_key)
    if not target_url:
        raise ValueError(f"No comments inbox URL configured for platform '{plat_key}'.")

    launch_info = open_url_in_chrome_profile(
        profile_directory=prof_dir,
        url=target_url,
        wait_sec=wait_sec,
    )
    status_after = _browser_status_for_engage(cid, cfg)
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


def setup_engage_chrome(channel_query: str) -> Dict[str, Any]:
    return open_engage_inbox(
        channel_query=channel_query,
        url=REMOTE_DEBUGGING_URL,
        wait_sec=2.0,
    )


def log_engage(
    channel_query: str,
    platform: str,
    action: str,
    comment_text: str,
    author: str = "",
    video_title: str = "",
    video_url: str = "",
    reply_text: str = "",
    category: str = "general",
    status: Optional[str] = None,
    liked: Optional[bool] = None,
    pinned: Optional[bool] = None,
    screenshot: str = "",
    note: str = "",
    comment_key: str = "",
) -> Dict[str, Any]:
    resolved = resolve_channel(channel_query)
    if not resolved.get("found"):
        raise FileNotFoundError(f"Channel not found: {channel_query}")

    ch_dir = Path(resolved["channel_dir"])
    cfg = resolved["config"]
    plat = normalize_platform(platform)
    final_status = status or _default_status_for_action(action)
    final_liked = (
        liked
        if liked is not None
        else action in ("liked", "replied_and_liked", "replied_liked_pinned")
    )
    final_pinned = (
        pinned if pinned is not None else action in ("pinned", "replied_liked_pinned")
    )

    video_ref = video_url.strip() or video_title.strip()
    ckey = comment_key.strip() or compute_comment_key(plat, video_ref, author, comment_text)

    log_data = _load_engage_log(ch_dir)
    entries: List[Dict[str, Any]] = log_data.get("entries", [])
    now_str = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")

    record: Dict[str, Any] = {
        "logged_at": now_str,
        "platform": plat,
        "browser_engine": "agent-browser",
        "comment_key": ckey,
        "video_title": video_title.strip(),
        "video_url": video_url.strip(),
        "comment_author": author.strip(),
        "comment_text": comment_text.strip(),
        "action": action,
        "liked": bool(final_liked),
        "pinned": bool(final_pinned),
        "reply_text": reply_text.strip(),
        "category": category,
        "status": final_status,
        "screenshot": screenshot.strip(),
        "note": note.strip(),
    }

    updated = False
    for i, existing in enumerate(entries):
        if existing.get("comment_key") == ckey and existing.get("platform") == plat:
            entries[i] = record
            updated = True
            break
    if not updated:
        entries.append(record)

    log_data["entries"] = entries
    _save_engage_log(ch_dir, cfg, log_data)
    return {
        "logged": True,
        "updated_existing": updated,
        "channel_id": resolved["channel_id"],
        "engage_log_json": str(ch_dir / "engage-log.json"),
        "engage_log_md": str(ch_dir / "engage-log.md"),
        "record": record,
    }


def _cli() -> None:
    parser = argparse.ArgumentParser(
        description="Multi-channel own-channel engagement audit, validation, Chrome bridge & engage-log manager"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init-log", help="Initialize or refresh engage-log.json and engage-log.md for a channel")
    p_init.add_argument("--channel", required=True)

    p_audit = sub.add_parser("audit", help="Audit channel engagement config, daily quotas, dedup keys & browser readiness")
    p_audit.add_argument("--channel", required=True)
    p_audit.add_argument("--platforms", default=None, help="Comma-separated platforms override (e.g. tiktok,youtube,facebook)")
    p_audit.add_argument("--max-per-platform", type=int, default=None)

    p_bstat = sub.add_parser("browser-status", help="Inspect agent-browser & Chrome (--auto-connect) readiness for engagement")
    p_bstat.add_argument("--channel", required=True)

    p_setup = sub.add_parser("setup-chrome", help="Open chrome://inspect/#remote-debugging inside the channel's Chrome profile")
    p_setup.add_argument("--channel", required=True)

    p_keep = sub.add_parser(
        "keep-session",
        help="Attach agent-browser --auto-connect once and hold daemon alive (run with IsDaemon=true on Windows)",
    )
    p_keep.add_argument("--channel", required=True)
    p_keep.add_argument("--timeout", type=int, default=45)

    p_open = sub.add_parser("open-inbox", help="Open a platform's own-channel comments inbox inside the channel's real Chrome profile")
    p_open.add_argument("--channel", required=True)
    p_open.add_argument("--platform", default=None, help="Platform name (tiktok, youtube, facebook, instagram)")
    p_open.add_argument("--url", default=None, help="Explicit URL to open instead of configured comments_url")
    p_open.add_argument("--wait-sec", type=float, default=2.5)

    p_val = sub.add_parser("validate-reply", help="Validate comment triage & draft reply before sending")
    p_val.add_argument("--channel", required=True)
    p_val.add_argument("--platform", required=True)
    p_val.add_argument("--comment", required=True, help="Original viewer comment text")
    p_val.add_argument("--reply", default="", help="Draft reply text")
    p_val.add_argument("--author", default="", help="Comment author handle/name")
    p_val.add_argument("--video-title", default="", help="Owning video/post title")
    p_val.add_argument("--video-url", default="", help="Owning video/post URL")
    p_val.add_argument("--like-only", action="store_true", help="Skip reply-text checks when only liking/hearting")
    p_val.add_argument("--pin", action="store_true", help="Also check pin eligibility for this video")

    p_log = sub.add_parser("log-engage", help="Record an engagement/escalation/skip outcome into engage-log.json and engage-log.md")
    p_log.add_argument("--channel", required=True)
    p_log.add_argument("--platform", required=True)
    p_log.add_argument("--action", required=True, choices=VALID_ACTIONS)
    p_log.add_argument("--comment", required=True, help="Original viewer comment text")
    p_log.add_argument("--author", default="")
    p_log.add_argument("--video-title", default="")
    p_log.add_argument("--video-url", default="")
    p_log.add_argument("--reply", default="")
    p_log.add_argument("--category", default="general", choices=VALID_CATEGORIES)
    p_log.add_argument("--status", default=None, choices=VALID_STATUSES)
    p_log.add_argument("--liked", action="store_true", default=None)
    p_log.add_argument("--pinned", action="store_true", default=None)
    p_log.add_argument("--screenshot", default="")
    p_log.add_argument("--note", default="")
    p_log.add_argument("--comment-key", default="")

    args = parser.parse_args()
    if args.cmd == "init-log":
        out: Any = init_engage_log(args.channel)
    elif args.cmd == "audit":
        plats = [p.strip() for p in args.platforms.split(",") if p.strip()] if args.platforms else None
        out = audit_engagement(
            channel_query=args.channel,
            platforms=plats,
            max_per_platform=args.max_per_platform,
        )
    elif args.cmd == "browser-status":
        resolved = resolve_channel(args.channel)
        out = (
            _browser_status_for_engage(resolved["channel_id"], resolved["config"])
            if resolved.get("found")
            else resolved
        )
    elif args.cmd == "setup-chrome":
        out = setup_engage_chrome(args.channel)
    elif args.cmd == "keep-session":
        resolved = resolve_channel(args.channel)
        if not resolved.get("found"):
            print(json.dumps(resolved, ensure_ascii=False, indent=2))
            sys.exit(1)
        bstat = _browser_status_for_engage(resolved["channel_id"], resolved["config"])
        code = keep_agent_browser_session(
            session_name=bstat["session_name"],
            timeout_sec=args.timeout,
        )
        sys.exit(code)
    elif args.cmd == "open-inbox":
        out = open_engage_inbox(
            channel_query=args.channel,
            platform=args.platform,
            url=args.url,
            wait_sec=args.wait_sec,
        )
    elif args.cmd == "validate-reply":
        out = validate_reply(
            channel_query=args.channel,
            platform=args.platform,
            comment_text=args.comment,
            reply_text=args.reply,
            author=args.author,
            video_title=args.video_title,
            video_url=args.video_url,
            want_reply=not args.like_only,
            want_pin=args.pin,
        )
    else:
        out = log_engage(
            channel_query=args.channel,
            platform=args.platform,
            action=args.action,
            comment_text=args.comment,
            author=args.author,
            video_title=args.video_title,
            video_url=args.video_url,
            reply_text=args.reply,
            category=args.category,
            status=args.status,
            liked=args.liked,
            pinned=args.pinned,
            screenshot=args.screenshot,
            note=args.note,
            comment_key=args.comment_key,
        )

    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    _cli()
