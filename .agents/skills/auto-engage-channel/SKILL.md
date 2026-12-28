---
name: auto-engage-channel
description: >-
  End-to-end autonomous own-channel community engagement manager powered by
  vercel-labs/agent-browser (--auto-connect) on real Google Chrome profiles.
  Use when the user asks in Vietnamese or English to read, reply to, heart/like,
  or pin viewer comments on their own channel's TikTok, YouTube, or Facebook
  videos (e.g., "Đi tương tác bình luận trên kênh Taiwan Chinese Lab",
  "Trả lời bình luận TikTok, YouTube, Facebook cho Taiwan Chinese Lab",
  "Kiểm tra và phản hồi comment hôm nay", or /auto-engage-channel).
---

# Auto Engage Channel (`auto-engage-channel`)

Autonomous own-channel community management pipeline for any channel configured under `d:\video-ai\channel\<channel-slug>\`:
1. Audits **local** engagement configuration, daily quotas, deduplication keys (`channel/<slug>/engage-log.json`), and recent published videos (`channel/<slug>/publish-log.json`).
2. Attaches to the channel's **real desktop Google Chrome profile** (e.g., `Profile 4` / `Taiwan Chinese Lab`) via **`vercel-labs/agent-browser` CLI (`--auto-connect`)** with one persistent `keep-session` daemon.
3. Opens each target platform's own-channel comments inbox (**TikTok Studio Comments**, **YouTube Studio Comments**, **Facebook Notifications / Reels / Page Inbox**).
4. Scans unreplied viewer comments on the channel's **own videos/posts**, triages every comment (Auto-Handle vs. Pin Candidate vs. Sensitive Escalation vs. Spam Skip), and validates every draft reply programmatically via `shared/engage_manager.py validate-reply`.
5. Executes likes/hearts, personalized replies, and eligible pins with natural pacing (`3–8s` between actions), captures visual proof screenshots, disconnects cleanly without closing Chrome, and updates `channel/<slug>/engage-log.json` & `channel/<slug>/engage-log.md`.

> **CRITICAL BROWSER ENGINE RULE**:
> Always execute channel community engagement through the installed local **`agent-browser` CLI** (`run_command`) attached to the user's real Chrome via `--auto-connect`. **DO NOT** delegate to the built-in sandboxed `browser` subagent, because the user's authenticated TikTok, YouTube, and Facebook sessions live in their local Windows Chrome profile (`Profile 4` for `Taiwan Chinese Lab`).

---

## Core Guardrails

1. **Own-Channel Community Management Only**:
   - Strictly interact **only** with viewer comments on videos/posts owned by the target channel (`channel.yaml` → `display_name` / `account_name_check` / `channel_name_check` / `page_name_check`).
   - NEVER perform bulk likes, follows, subscribes, or scripted comments on other creators' channels/posts, and NEVER act through multiple or fake accounts.
2. **Full-Auto Within Safe Quotas (Pause Only on Hard Blocks / Escalate Sensitive)**:
   - Run autonomously within `max_replies_per_platform_per_run` (default `15`) and `max_daily_replies_per_platform` (default `40`), spacing actions naturally (`delay_between_actions_sec`, default `3–8s`).
   - Pause browser execution **only** on hard blocks: missing Chrome Remote Debugging (`chrome://inspect/#remote-debugging`), expired login / 2FA / CAPTCHA / anti-bot challenge, wrong logged-in account/channel that cannot be switched, or an unrecoverable error.
   - **Sensitive comments** (paid course pricing/transfers, visa/scholarship guarantees, complaints/disputes, politics, personal phone/Zalo/LINE requests, or unverified factual claims): **DO NOT auto-reply or like**. Record `action=escalated_sensitive` with a suggested draft reply in `engage-log.md` and highlight them in the final report for the channel owner.
   - **Spam / phishing / abusive comments**: **DO NOT reply, DO NOT like, and NEVER auto-delete or block** (`never_auto_delete_or_block: true`). Record `action=skipped_spam` so the owner can moderate manually.
3. **Mandatory Pre-Send Validation Gate (`validate-reply`)**:
   - Before typing or clicking **Post / Reply** on any platform, ALWAYS run `python d:\video-ai\shared\engage_manager.py validate-reply ...`.
   - Never send a reply unless `decision == "auto_send"` and `allowed == true`.
   - Enforces: deduplication (`comment_key`), daily quota, spam/sensitive screening, **100% Traditional Chinese (`繁體中文`)** for `strict_traditional_chinese: true` channels, zero cross-platform mentions, platform character limits (e.g., `<= 145` chars on TikTok), anti-placeholder checks, and anti-copy-paste duplicate reply checks.
4. **Never Fabricate or Bypass Auth / Security**:
   - Never guess passwords, never store cookies/tokens in Git, never solve or bypass CAPTCHAs, and never fabricate university tuition/deadline/scholarship facts in replies.
5. **Authentic Brand Voice**:
   - Follow `brand_voice`, `engagement.reply_style_notes`, and `content_rules` from `channel/<slug>/channel.yaml`. Every reply must reference the viewer's actual comment naturally — never repeat identical stock templates.

---

## Phase 1 — Parse Request & Local Engagement Audit

Extract from the user prompt:
- **Channel**: e.g., `"Taiwan Chinese Lab"` (resolve via `engage_manager.py`).
- **Platforms**:
  - If explicitly specified (e.g., *"chỉ TikTok và YouTube"*), pass `--platforms tiktok,youtube`.
  - If omitted (e.g., *"Đi tương tác bình luận kênh Taiwan Chinese Lab"*), omit `--platforms` so `engage_manager.py` uses all `enabled: true` platforms in `channel.yaml` (`tiktok`, `youtube`, `facebook`).
- **Optional per-platform cap**: e.g., *"tối đa 5 bình luận mỗi nền tảng"* → pass `--max-per-platform 5`.
- **Optional mode override**: default `full-auto` per `channel.yaml`; honor `dry-run` / `chỉ quét soạn nháp` if explicitly requested by the user.

Run the fast local audit first (no browser opened yet):

```powershell
python d:\video-ai\shared\engage_manager.py audit `
  --channel "<channel-name>" `
  [--platforms "<comma-separated-platforms>"] `
  [--max-per-platform <N>]
```

Inspect the returned JSON carefully:
- `brand_voice`, `content_rules`, `engagement_config` → tone, Traditional Chinese enforcement, quotas, pacing, escalate topics, `reply_max_chars`.
- `platform_plan.<platform>` → `comments_url`, `allowed_replies_this_run`, `remaining_daily_quota`, `recent_published_posts` (exact titles & URLs of your channel's videos).
- `handled_comment_keys` → deduplication reference so already-handled comments are skipped cleanly.
- `proof_dir` → directory inside gitignored `contents/_engage-proofs/<channel>/<YYYY-MM-DD>/` for visual proof screenshots.
- `browser_readiness` → check whether Chrome Remote Debugging is already active.

---

## Phase 2 — Real Chrome Readiness & Persistent `keep-session` Daemon

Read [Agent-Browser Engagement Playbooks](./references/agent-browser-playbooks.md) and [Reply Policy & Tone Guide](./references/reply-policy-and-tone.md) before opening platform tabs.

### Step 2.1 — Ensure Chrome Remote Debugging is Ready
Check `browser_readiness.status` from Phase 1:
- If `status == "REMOTE_DEBUGGING_DISABLED"` (`DevToolsActivePort` missing):
  1. Run:
     ```powershell
     python d:\video-ai\shared\engage_manager.py setup-chrome --channel "<channel-name>"
     ```
  2. Pause and ask the user to tick **Allow remote debugging for this browser instance** on the `chrome://inspect/#remote-debugging` tab just opened in Chrome (one-time toggle), then reply to continue.
- If `agent-browser` is missing, report the install hint (`npm install -g agent-browser`) and stop.

### Step 2.2 — Start One Persistent `agent-browser` Daemon (`keep-session`)
Let `$SESSION = browser_readiness.session_name` (e.g. `engage-taiwan-chinese-lab`).

**CRITICAL WINDOWS RULE (`keep-session`)**: On Windows, finishing a short `run_command` terminates background child processes spawned inside it, forcing Chrome 144+/159 to show *"Allow remote debugging?"* on every single command.
Start **one** background daemon task (`run_command` with **`IsDaemon: true`**):

```powershell
python d:\video-ai\shared\engage_manager.py keep-session --channel "<channel-name>"
```

- Wait until the task output prints `KEEP_SESSION_READY` (if Chrome prompts *"Allow remote debugging?"*, ask the user to click **Allow** once).
- Keep this daemon alive across ALL platform inspections and replies; every subsequent `agent-browser --session $SESSION --auto-connect ...` reuses it seamlessly with zero extra popups.

---

## Phase 3 — Sequential Platform Inbox Scan & Triage

Process each target platform (`tiktok`, `youtube`, `facebook`) sequentially if `platform_plan.<platform>.allowed_replies_this_run > 0`:

1. **Open the platform's own-channel comments inbox inside the exact Chrome profile (`Profile 4`)**:
   ```powershell
   python d:\video-ai\shared\engage_manager.py open-inbox --channel "<channel-name>" --platform "<platform>"
   ```
2. **Attach & pin the tab** in `agent-browser`:
   ```powershell
   agent-browser --session $SESSION --auto-connect tab
   agent-browser --session $SESSION --auto-connect --pin-tab tab <tab_id>
   agent-browser --session $SESSION --auto-connect wait 3000
   agent-browser --session $SESSION --auto-connect snapshot -i
   ```
3. **Verify Auth & Channel Identity**:
   - If redirected to login, 2FA, or CAPTCHA → STOP immediately on that platform, leave the tab open for the user, and report the exact block.
   - Verify the active account/channel/page name matches `channel.yaml` (`Taiwan Chinese Lab`). Switch account if available; otherwise STOP and report `WRONG_ACCOUNT`.
4. **Filter to Unreplied Comments on Own Videos** (per [references/agent-browser-playbooks.md](./references/agent-browser-playbooks.md)):
   - Collect up to `allowed_replies_this_run` candidate comments: `video_title`, `video_url` (if visible), `author`, `comment_text`, whether already replied/liked/pinned.
   - Confirm every target video/post belongs to this channel (especially on Facebook Notifications!).
   - Skip any comment already replied to by the channel in the UI (log `skipped_already_replied` only if needed for tracking).

---

## Phase 4 — Draft Replies & Mandatory Validation Gate

For each unreplied viewer comment, classify it using [references/reply-policy-and-tone.md](./references/reply-policy-and-tone.md):
- **Tier 1 (`auto_send` — Like/Heart + Reply, or Like-only for pure emoji)**: Praise, thanks, simple language/study questions, topic requests.
- **Tier 2 (`auto_send` + Pin Candidate)**: High-value question/insight benefiting other learners on a video with no pinned comment yet (`auto_pin_best_comment: true` & `max_pins_per_video: 1`).
- **Tier 3 (`escalate_sensitive`)**: Commercial/course pricing, visa/scholarship guarantees, complaints/disputes, politics, personal contact requests, or unverified factual claims.
- **Tier 4 (`skip_spam`)**: Links/phishing/betting/crypto spam or abusive trolling.

Run `validate-reply` **before** executing any action on Chrome:

```powershell
python d:\video-ai\shared\engage_manager.py validate-reply `
  --channel "<channel-name>" `
  --platform "<tiktok|youtube|facebook>" `
  --video-title "<video-title>" `
  --video-url "<video-url-if-any>" `
  --author "<comment-author>" `
  --comment "<exact-viewer-comment>" `
  --reply "<personalized-draft-reply>" `
  [--pin]
```

Handle the validator's `decision`:
- `auto_send` (`allowed: true`) → proceed to Phase 5 on Chrome! Only pin if `pin_allowed == true`.
- `fix_required` → read `errors` (e.g., Simplified Chinese char leak, over `145` chars on TikTok, cross-platform mention, duplicate phrasing), revise the draft, and re-run `validate-reply` until `auto_send`.
- `escalate_sensitive` → **DO NOT interact on Chrome**. Log immediately via `log-engage --action escalated_sensitive --status needs_review` with the reason and a clean draft suggestion for the owner.
- `skip_spam` → **DO NOT reply, like, delete, or block**. Log via `log-engage --action skipped_spam --status skipped`.
- `skip_duplicate` / `quota_reached` → skip cleanly without interacting on Chrome.

---

## Phase 5 — Execute Replies, Likes/Hearts & Pins + Visual Proof

Follow [references/agent-browser-playbooks.md](./references/agent-browser-playbooks.md) for each validated `auto_send` comment:
1. Click **Heart / Like** (`Thích` / creator heart) when `auto_like_viewer_comments: true` and not already liked.
2. Click **Reply** (`Trả lời` / `Phản hồi`), focus the comment reply input, and insert the validated text via `keyboard inserttext` (preserves Vietnamese diacritics + Traditional Chinese `繁體中文`).
3. Submit the reply (`Post` / `Đăng` / `Phản hồi` / `Enter`) and confirm visually/via `snapshot` that the reply appeared.
4. If the comment is a Tier 2 pin candidate AND `pin_allowed == true`, click the comment's `...` menu → **Pin / Ghim** (confirm modal if shown).
5. **Natural Pacing**: Wait `3000–8000` ms (`agent-browser --session $SESSION --auto-connect wait 4500`) before moving to the next comment.
6. **Log immediately after each comment** via `engage_manager.py log-engage` so partial progress is never lost if a platform prompts 2FA/CAPTCHA midway.
7. After finishing a platform's batch, capture visual proof inside `proof_dir` (ensure parent folder exists first) and inspect via `read_file`:
   ```powershell
   New-Item -ItemType Directory -Force -Path "<PROOF_DIR>" | Out-Null
   agent-browser --session $SESSION --auto-connect screenshot "<PROOF_DIR>\engage-proof-<platform>.png"
   ```

---

## Phase 6 — Disconnect Cleanly & Verify Engagement Log

Record every handled, escalated, or skipped comment via:

```powershell
python d:\video-ai\shared\engage_manager.py log-engage `
  --channel "<channel-slug>" `
  --platform "<tiktok|youtube|facebook>" `
  --action "<replied|liked|pinned|replied_and_liked|replied_liked_pinned|escalated_sensitive|skipped_spam|skipped_already_replied|failed>" `
  --category "<praise|question_vocab|question_study_abroad|topic_request|general|sensitive|spam|negative>" `
  --video-title "<video-title>" `
  --video-url "<video-url>" `
  --author "<comment-author>" `
  --comment "<exact-viewer-comment>" `
  --reply "<posted-reply-or-suggested-draft>" `
  --screenshot "<PROOF_DIR>\engage-proof-<platform>.png" `
  --note "<concise-verification-or-escalation-reason>"
```

After all platforms finish (or before pausing on a hard block):

```powershell
agent-browser --session $SESSION close
```

Then stop the `keep-session` background daemon task via `manage_task(Action="kill", TaskId=...)`.
*(Disconnecting `agent-browser` leaves the user's real Chrome window and tabs untouched.)*

---

## Phase 7 — Final Engagement Report

Deliver a concise report in the user's language containing:
1. **Tổng quan phiên tương tác**: Channel name, Chrome profile used (`Profile 4 / Taiwan Chinese Lab`), nền tảng đã kiểm tra, số bình luận đã trả lời / thả tim / ghim / gắn cờ nhạy cảm / bỏ qua spam, và hạn mức còn lại trong ngày.
2. **Bảng bình luận đã xử lý**: Nền tảng | Video | Người xem | Bình luận gốc | Hành động (`replied_and_liked`, `replied_liked_pinned`...) | Phản hồi đã gửi.
3. **Bình luận nhạy cảm cần bạn duyệt (`needs_review`)** *(nếu có)*: Nêu rõ video, người xem, bình luận gốc, lý do gắn cờ và câu trả lời gợi ý để bạn tự quyết định.
4. **Bình luận spam / tiêu cực đã bỏ qua (`skipped_spam`)** *(nếu có)*: Liệt kê để bạn tự ẩn/xóa nếu muốn (skill không tự ý xóa/chặn).
5. **Bằng chứng & Nhật ký**: Clickable links to `engage-proof-<platform>.png` (if captured) and `channel/<slug>/engage-log.md`.

See [examples/invocation.md](./examples/invocation.md) for sample prompts and CLI commands.
