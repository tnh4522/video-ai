---
name: auto-publish-video
description: >-
  End-to-end autonomous channel video producer and real-Chrome uploader powered by
  vercel-labs/agent-browser (--auto-connect). Use when the user asks in Vietnamese
  or English to create/pick a video and publish or schedule it to a channel such as
  Taiwan Chinese Lab on TikTok, YouTube Shorts, or Facebook Reels (e.g., "Hãy đăng
  video lên kênh Taiwan Chinese Lab vào 18h ngày mai", "Tạo video và lên lịch đăng
  TikTok, Facebook, YouTube...", or /auto-publish-video).
---

# Auto Publish Video (`auto-publish-video`)

Fully autonomous A–Z pipeline for any channel configured under `d:\video-ai\channel\<channel-slug>\`:
1. Audits **local** channel history (`contents/video-list.json` + `channel/<slug>/publish-log.json`) — fast, zero pre-production browser startup.
2. Chooses a fresh, non-duplicate series & topic aligned with the channel's niche and schedule cadence.
3. Produces a **FullHD+ (`>= 1080×1920`)** video + dedicated cover image and passes Phase 7 QA (`PASS`).
4. Packages native metadata per platform (`exports/publish-pack.json`).
5. Opens the target platform studio inside the channel's **real desktop Google Chrome profile** (e.g., `Profile 4` / `Taiwan Chinese Lab`) and drives upload + scheduling via **`vercel-labs/agent-browser` CLI (`--auto-connect`)**.
6. Verifies the confirmation visually via screenshot, logs the outcome to `publish-log.json` / `publish-log.md`, and syncs `contents/video-list.md`.

> **CRITICAL BROWSER ENGINE RULE**:
> Always execute channel uploads through the installed local **`agent-browser` CLI** (`run_command`) attached to the user's real Chrome via `--auto-connect`. **DO NOT** delegate channel publishing to the built-in sandboxed `browser` subagent, because the user's authenticated TikTok, YouTube, and Facebook sessions live in their local Windows Chrome profile (`Profile 4` for `Taiwan Chinese Lab`).

---

## Core Guardrails

1. **Full Auto A–Z (Pause Only on Hard Blocks)**:
   - Run the entire flow autonomously without asking for topic or render approval unless the user explicitly asks to review first.
   - Pause **only** when encountering: missing Chrome Remote Debugging (`chrome://inspect/#remote-debugging` not yet enabled), expired login / 2FA / CAPTCHA / anti-bot puzzle, wrong logged-in channel/page that cannot be switched, or an unrecoverable error.
2. **Never Fabricate or Bypass Auth / Security**:
   - Never guess passwords, never store cookies/tokens in tracked Git files, and never attempt to solve or bypass CAPTCHAs.
3. **FullHD+ & QA `PASS` Gate**:
   - Never upload any video with `qa_status != PASS` or resolution below FullHD (`min(width, height) < 1080`). Always run `channel_manager.py prepare-upload` before opening Chrome.
4. **Zero Accidental Immediate Publish**:
   - When the user specifies a future publish date/time (e.g., *"vào 18h ngày mai"*), ALWAYS configure **Schedule** in `Asia/Ho_Chi_Minh` (`UTC+7`).
   - If scheduling is unavailable, disabled, or outside the platform's allowed window:
     - **TikTok** → **Save draft** (`draft_fallback`).
     - **YouTube** → **Private** (`private_fallback`).
     - **Facebook Reels** → **Save as draft** (`draft_fallback`).
   - Never click **Post now / Publish now** when a scheduled time was requested.
5. **Channel Brand & Language Integrity**:
   - Follow all `content_rules` in `channel/<slug>/channel.yaml` (for `taiwan-chinese-lab`: **100% Traditional Chinese `繁體中文`**, zero Simplified Chinese leaks, and neutral cross-platform CTA inside the video itself).
6. **Mandatory TikTok Check Completion Before Submit**:
   - On TikTok Studio, **NEVER** click **Lên lịch** / **Đăng** (and **NEVER** confirm `"Tiếp tục đăng?"` / `"Continue to post?"`) while **Kiểm tra bản quyền nhạc** (Music copyright check) or **Kiểm tra nội dung nhanh** (Content check lite) is still running (`"Đang kiểm tra"` / `"Checking"`).
   - Keep both checks **ON** and wait until **BOTH** finish with a clean pass (`"Không phát hiện vấn đề nào."` / `"No issues found."`). To save time without blocking, upload & configure TikTok first and leave its tab open running the check while completing YouTube Shorts and Facebook Reels in another tab of the same Chrome profile, then switch back to TikTok to verify & submit (using non-blocking `schedule` timers if TikTok is still checking).
   - If either check completes with an issue or policy warning, **DO NOT** publish or schedule — save as Draft (`draft_fallback`), screenshot the exact warning, and report it to the user.

---

## Phase 1 — Parse Request & Local Channel Audit

Extract from the user prompt:
- **Channel**: e.g., `"Taiwan Chinese Lab"` (resolve via `channel_manager.py`). If the channel folder does not exist yet, initialize it with `init-channel` or ask only for the missing niche/Chrome profile details.
- **Target schedule date/time**: e.g., `"18h ngày mai"`, `"20h hôm nay"`, `"18h ngày 25/12/2026"`, or ISO-8601 (`Asia/Ho_Chi_Minh`, `UTC+7`).
- **Platforms**:
  - If the user explicitly names platforms (e.g., *"TikTok, Facebook, YouTube"*), pass `--platforms tiktok,facebook,youtube` (overrides `enabled: false` defaults).
  - If the user does NOT name platforms (e.g., *"Hãy đăng video lên kênh Taiwan Chinese Lab vào 18h ngày mai"*), omit `--platforms` so `channel_manager.py` uses the channel's default `enabled: true` platforms (`tiktok`, `youtube`, `facebook` for `taiwan-chinese-lab`).
- **Mode**:
  - Default **`new`**: create a brand-new video.
  - **`existing`**: only if the user explicitly asks to upload an already-produced video.
- **Optional topic/series override**: honor if given; otherwise select automatically in Phase 2.

Run the fast local audit (no browser launched yet):

```powershell
python d:\video-ai\shared\channel_manager.py audit `
  --channel "<channel-name>" `
  --schedule-at "<raw-schedule-string-or-ISO>" `
  [--platforms "<comma-separated-platforms>"]
```

Inspect the returned JSON:
- `produced_slugs`, `produced_titles`, `recent_publish_log` → anti-duplicate reference.
- `recommended_series` + `stats.series_counts` + `uncovered_taiwan_universities` → ideal next series/topic.
- `schedule_validation` → exact `target_iso`, `target_date`, `target_time_24h`, `target_time_12h`, and per-platform schedule window check (`can_schedule`).
- `browser_readiness` → note early whether Chrome remote debugging is already enabled (do NOT block video production on it; check again right before Phase 5!).

---

## Phase 2 — Topic & Series Selection (Anti-Duplicate)

- **If `mode = new` (default)**:
  1. Use the user's requested series/topic if provided; otherwise pick `recommended_series` from the audit output.
  2. Choose a high-value, concrete topic matching `channel.yaml` (`niche`, `audience`, `brand_voice`) that does **not** repeat any title/slug in `produced_titles`, `produced_slugs`, or `recent_publish_log`.
  3. For `creative/taiwan-uni-explorer`, prioritize an uncovered university in `uncovered_taiwan_universities` (especially one with `has_local_image_pack: true` if available, or collect verified `.edu.tw`/Wikimedia photos per `taiwan-uni-explorer` skill rules).
  4. For `learning/zh-tw-chalkboard-lesson`, choose a practical Taiwan Mandarin (`台灣華語`) phrase, scenario, or common confusion pair tailored to Vietnamese learners.
- **If `mode = existing`**:
  - Pick the requested video (or the best `PASS` unpublished candidate from `ready_unpublished_pass_videos`).

---

## Phase 3 — Autonomous Video Production & QA `PASS` Gate

Produce the video end-to-end inside `d:\video-ai\contents\<series-slug>\<project-slug>\`:
- Follow **`taiwan-uni-explorer`** (`.agents/skills/taiwan-uni-explorer/SKILL.md`) when `template == creative/taiwan-uni-explorer`.
- Follow **`gen-video`** (`.agents/skills/gen-video/SKILL.md`) for `learning/zh-tw-chalkboard-lesson`, `learning/zh-tw-vocab-quiz`, and all other templates.
- Enforce:
  - Aspect ratio `defaults.aspect` (`9:16` unless requested otherwise) and **FullHD+ (`>= 1080×1920`)**.
  - Neutral on-video CTA (`defaults.cta_neutral`) — zero cross-platform mentions inside the narration or visuals.
  - Dedicated cover thumbnail `exports/<project-slug>-cover.jpg`.
  - Complete Phase 7 Qualification (`edit/qualify.py` + `qa-report.md` = **`PASS`**; repair any defect until `PASS`).
- Sync the catalog immediately after `qa-report.md` is finalized:
  ```powershell
  python d:\video-ai\shared\series_catalog.py sync
  ```

---

## Phase 4 — Platform Metadata Packaging & Export Verification

1. Read [Platform Packaging Guide](./references/platform-packaging.md) and write **`exports/publish-pack.json`** inside the project directory with tailored copy for each target platform (`tiktok`, `youtube`, `facebook`) using `channel.yaml` (`hashtag_pools`, `brand_voice`, `platforms.*`).
2. Run pre-upload validation to confirm FullHD+, QA `PASS`, direct local file paths, and live Chrome readiness:

```powershell
python d:\video-ai\shared\channel_manager.py prepare-upload `
  --channel "<channel-name>" `
  --project "<PROJECT_DIR>" `
  --aspect "9:16"
```

This returns:
- `video_path` (exact local MP4 path for `agent-browser upload`)
- `cover_path` (exact local Cover JPG path)
- `browser_readiness` (`ready`, `status`, `session_name`, `resolved_profile_directory`, `issues`)

---

## Phase 5 — Real Chrome + `agent-browser --auto-connect` Upload & Scheduling

Read [Agent-Browser Platform Playbooks](./references/agent-browser-playbooks.md) before running browser commands. If you need extra CLI flags, consult `agent-browser skills get core`.

### Step 5.1 — Ensure Chrome Remote Debugging is Ready
Check `browser_readiness.status` from `prepare-upload`:
- If `status == "REMOTE_DEBUGGING_DISABLED"` (Chrome's `DevToolsActivePort` does not exist yet):
  1. Run:
     ```powershell
     python d:\video-ai\shared\channel_manager.py setup-chrome --channel "<channel-name>"
     ```
     This opens `chrome://inspect/#remote-debugging` directly in the channel's Chrome profile (`Profile 4`).
  2. Stop and tell the user clearly:
     - Video has already been produced and passed QA (include clickable links to MP4 & cover).
     - Ask them to tick **Allow remote debugging for this browser instance** on the `chrome://inspect/#remote-debugging` tab just opened in Chrome (one-time toggle) and reply so you can immediately resume uploading!
- Note on Chrome M144+/159 first connection: When `agent-browser --auto-connect` connects the first time, Chrome may show a small permission prompt (*"Allow remote debugging?"*). If the first `tab` command times out waiting for approval, tell the user to click **Allow** in Chrome and retry.

### Step 5.2 — Start One Persistent `agent-browser` Daemon (`keep-session`) & Upload Sequentially
Let `$SESSION = browser_readiness.session_name` (e.g. `publish-taiwan-chinese-lab`).

**CRITICAL WINDOWS RULE (`keep-session`)**: On Windows, finishing a short `run_command` terminates background child processes spawned inside it — which kills the `agent-browser` daemon and makes Chrome 144+/159 pop up its *"Allow remote debugging?"* dialog on every single command.
To avoid repeated approval popups:
1. Start **one** background daemon task (`run_command` with **`IsDaemon: true`**):
   ```powershell
   python d:\video-ai\shared\channel_manager.py keep-session --channel "<channel-name>"
   ```
   - Chrome prompts **Allow** at most **once** when this task attaches.
   - Wait until the task log prints `KEEP_SESSION_READY` (if Chrome is waiting for approval, ask the user to click **Allow** in Chrome once).
   - Keep this daemon task alive across ALL platform uploads; every subsequent `agent-browser --session $SESSION --auto-connect ...` command reuses the live daemon instantly with **zero** extra popups!

2. For each target platform (`tiktok`, `youtube`, `facebook`) one by one:
   1. **Open the upload page inside the exact Chrome profile (`Profile 4`)**:
      ```powershell
      python d:\video-ai\shared\channel_manager.py open-tab --channel "<channel-name>" --platform "<platform>"
      ```
      *(This guarantees the tab is created inside `Profile 4`'s BrowserContext with Taiwan Chinese Lab's cookies, even if other Chrome profiles like `Huy` or `Frank` are open simultaneously!)*
   2. **Attach `agent-browser` to that exact tab and pin it**:
      ```powershell
      agent-browser --session $SESSION --auto-connect tab
      # Identify the tab id (e.g. t5) matching the opened upload URL, then switch & pin:
      agent-browser --session $SESSION --auto-connect --pin-tab tab <tab_id>
      agent-browser --session $SESSION --auto-connect snapshot -i
      ```
   3. **Verify account/channel/page identity** matches `channel.yaml` (`Taiwan Chinese Lab`):
      - If redirected to login / 2FA / CAPTCHA → STOP immediately, leave the Chrome tab open for the user, and ask them to complete login/verification before resuming.
      - If signed into a different channel/page inside the account → switch to the matching channel/page first; if unavailable, stop and report `WRONG_ACCOUNT`.
   4. **Execute the platform playbook** from [references/agent-browser-playbooks.md](./references/agent-browser-playbooks.md):
      - Upload `video_path` directly via `agent-browser --session $SESSION --auto-connect upload <selector_or_ref> "<video_path>"`.
      - **Mandatory Custom Cover (`cover_path`)**: Always upload `exports/<project-slug>-cover.jpg` on **TikTok** (`Sửa ảnh bìa`), **Facebook Reels** (`Chọn ảnh bìa` → tag image `<input type="file">` with a dot-free ID via `eval` → `upload '#ab_fb_cover' "<cover_path>"` → `Lưu`), and **YouTube** (`#file-loader` while STILL on the `Chi tiết` tab before switching to `Chế độ hiển thị`).
      - **Mandatory Series Playlist (Auto-Create if Missing)**: Always add the video to its series playlist on BOTH **Facebook Reels** (`Thêm vào danh sách phát`) and **YouTube** (`Chọn danh sách phát`) using `playlist_map` from `channel.yaml` (or the series display name). If the playlist does not exist yet on Facebook or YouTube, create it automatically and select it before scheduling!
      - Fill native title / caption / hashtags / settings from `exports/publish-pack.json`.
      - **TikTok Pre-Submit Check Gate (Mandatory)**: On TikTok Studio, keep **Kiểm tra bản quyền nhạc** and **Kiểm tra nội dung nhanh** enabled and **WAIT until BOTH complete** (`Không phát hiện vấn đề nào.`) before clicking **Lên lịch** / **Đăng**. When publishing to multiple platforms, upload & configure TikTok first and leave its tab open checking while completing YouTube Shorts & Facebook Reels on a second tab, then return to TikTok to confirm check completion and submit (if still `"Đang kiểm tra"`, wait via non-blocking `schedule` timer — never click through `"Tiếp tục đăng?"` while checking!).
      - Set **Schedule** to exact `target_date` & `target_time_24h` (`Asia/Ho_Chi_Minh`) — or use the safe **Draft / Private** fallback if scheduling is blocked or outside limits.
   5. **Capture & inspect visual proof**:
      ```powershell
      agent-browser --session $SESSION --auto-connect screenshot "<PROJECT_DIR>\exports\publish-proof-<platform>.png"
      ```
      Open `publish-proof-<platform>.png` with `read_file` to confirm the scheduled / draft / private confirmation state before logging!

### Step 5.3 — Disconnect Cleanly
After all platforms finish (or before pausing on a hard block):

```powershell
agent-browser --session $SESSION close
```

Then stop the `keep-session` background daemon task via `manage_task(Action="kill", TaskId=...)`.
*(Because `--auto-connect` attaches to an external Chrome browser, closing the session and stopping `keep-session` disconnects `agent-browser` **without** closing the user's real Chrome window or tabs.)*

---

## Phase 6 — Update Publish Log & Series Catalog

Record every platform attempt immediately:

```powershell
python d:\video-ai\shared\channel_manager.py log-publish `
  --channel "<channel-slug>" `
  --project "<PROJECT_DIR>" `
  --platform "<tiktok|youtube|facebook>" `
  --status "<scheduled|published|draft_fallback|private_fallback|failed>" `
  --scheduled-at "<YYYY-MM-DDTHH:MM:00+07:00>" `
  --title "<posted-title>" `
  --caption "<posted-caption>" `
  --hashtags "<posted-hashtags>" `
  --url "<studio-or-post-url-if-available>" `
  --screenshot "<PROJECT_DIR>\exports\publish-proof-<platform>.png" `
  --note "<concise-verification-or-fallback-reason>"
```

Then sync the series catalog:

```powershell
python d:\video-ai\shared\series_catalog.py sync
```

---

## Phase 7 — Final Report

Deliver a concise report in the user's language containing:
1. **Kênh & Ý tưởng đã chọn**: Channel name, Chrome profile used (`Profile 4 / Taiwan Chinese Lab`), series & topic (confirming zero duplication against local catalog & publish log).
2. **Sản phẩm Video**: Clickable links to `exports/<slug>.mp4`, `exports/<slug>-cover.jpg`, `qa-report.md` (`PASS`), duration, FullHD+ resolution, and `exports/publish-pack.json`.
3. **Bảng kết quả tải lên & hẹn lịch (`agent-browser`)**: Nền tảng | Trạng thái (`scheduled` / `draft_fallback` / `private_fallback` / `failed`) | Giờ hẹn lịch (`UTC+7`) | Tiêu đề / Caption ngắn gọn | Ảnh xác nhận (`publish-proof-<platform>.png`) & Ghi chú.
4. **Nhật ký đã cập nhật**: Clickable links to `channel/<slug>/publish-log.md` and `contents/video-list.md`.

See [examples/invocation.md](./examples/invocation.md) for sample prompts and commands.
