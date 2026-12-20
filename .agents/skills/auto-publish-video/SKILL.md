---
name: auto-publish-video
description: >-
  End-to-end autonomous channel video producer and multi-platform browser publisher/scheduler.
  Use when the user asks to produce a video and upload/schedule it to a channel across Facebook,
  TikTok, and/or YouTube (e.g., "Sản xuất video và đăng lên kênh XYZ nền tảng Facebook, TikTok,
  YouTube vào 18h ngày ...", "/auto-publish-video ...", or uploading/scheduling an existing PASS
  video from contents/). Handles history tracking, anti-duplicate ideation, FullHD+ video creation
  and QA via gen-video, platform-specific titles/captions/hashtags, isolated browser uploads, and
  per-channel publish logging.
---

# auto-publish-video

Autonomous end-to-end runbook: **Channel History Audit → Anti-Duplicate Ideation → FullHD+ Video Production & QA (`PASS`) → Multi-Platform Packaging → Browser Upload & Scheduling → Publish Log Sync**.

Operate autonomously from start to finish without pausing for confirmation between stages **unless**:
1. The target channel has no profile yet and key identity details cannot be inferred.
2. The produced video still fails Phase 7 QA after 3 bounded repair attempts (**never** upload a `FAIL` or `<1080p` video).
3. A platform requires human login, 2FA, or CAPTCHA verification in the browser tab.

---

## Phase 1 — Parse Prompt & Resolve Channel

Extract from the user prompt:
- **Channel (`XYZ`)**: Match against `d:\video-ai\channel\<slug>\channel.yaml` via:
  ```powershell
  python d:\video-ai\shared\channel_manager.py resolve --query "<channel-name>"
  ```
  - If `found: false`:
    - If the user already specified enough context (or asks to create a new channel), scaffold it with `python d:\video-ai\shared\channel_manager.py init-channel --name "<XYZ>" --niche "<niche>"` and fill in `channel/<slug>/channel.yaml`.
    - Otherwise ask the user once for the channel's niche/topic focus and target page/account names so the agent does not upload to the wrong account.
- **Platforms**: Parse requested platforms (`facebook`, `tiktok`, `youtube`; normalize `fb`/`reels` -> `facebook`, `tt` -> `tiktok`, `yt`/`shorts` -> `youtube`). If omitted, use all `enabled: true` platforms in `channel.yaml`.
- **Target Schedule Date & Time**: Parse the date and time (e.g. `18h ngày 25/12/2026`, `18:00 ngày mai`) in the channel timezone (`Asia/Ho_Chi_Minh`, `UTC+7`) into ISO-8601 (`YYYY-MM-DDTHH:MM:00+07:00`).
- **Production Mode**:
  - Default = **`new`** (always produce a fresh video, never duplicating existing videos).
  - Switch to **`existing`** ONLY when the user explicitly requests an existing video (e.g. *"lấy video có sẵn"*, *"đăng video `<slug>`"*, `--existing`).
- **Format & Overrides**:
  - Default = **`9:16` vertical FullHD+ (`>= 1080×1920`)** for **YouTube Shorts + TikTok + Facebook Reels (via Meta Business Suite)**.
  - Honor explicit `--topic`, `--series`, `--template`, `--duration`, `--aspect` if supplied.

---

## Phase 2 — History Audit & Anti-Duplicate Ideation

Run the channel audit before inventing a topic:

```powershell
python d:\video-ai\shared\channel_manager.py audit --channel "<channel-slug>" --schedule-at "<YYYY-MM-DD HH:MM>" --platforms "<comma-list>"
```

Inspect the JSON output:
1. **`produced_slugs`, `produced_titles`, `recent_publish_log`**: Hard anti-duplicate blocklist. Never pitch a topic already covered or overly similar.
2. **`schedule_validation`**: Pre-checks whether the requested timestamp fits each platform's web-studio scheduling window (`YouTube >= 15m`, `TikTok 15m–10d`, `Facebook Reels 20m–29d`). Note any platform requiring `draft_fallback` / `private_fallback` upfront.
3. **If mode is `existing`**:
   - Pick the explicitly named video (or the oldest unpublished `PASS` video in `ready_unpublished_pass_videos`). Verify it is `PASS` and `>= 1080p`, then skip directly to Phase 4.
4. **If mode is `new`**:
   - If the user did not supply a topic, select **one fresh, high-value idea** aligned with `channel.yaml` (`niche`, `audience`, `brand_voice`, and `recommended_series` for the target weekday):
     - For `taiwan-chinese-lab` + `dai-hoc-dai-loan`: prefer an uncovered university from `uncovered_taiwan_universities` (prioritizing entries with `has_local_image_pack: true` or major flagship schools) or a fresh comparison pair.
     - For `taiwan-chinese-lab` + language series (`tieng-trung-giao-tiep-moi-ngay`, `noi-nhu-nguoi-dai-loan`, `bi-kip-song-sot-cho-nguoi-moi-sang-dai-loan`, `tieng-trung-de-nham`): choose a high-frequency real Taiwan daily-life expression/contrast not present in `produced_titles`.
     - For any other channel: match its configured `series` template and `niche`, researching up-to-date facts when needed.
   - Choose the best matching `/gen-video` template (`series.template` in `channel.yaml`).

---

## Phase 3 — Produce Video & Enforce FullHD+ `PASS` Gate

Produce the video end-to-end inside `d:\video-ai\contents\<series-slug>\<project-slug>\` by reading and following:
- [`../gen-video/SKILL.md`](../gen-video/SKILL.md)
- [`../taiwan-uni-explorer/SKILL.md`](../taiwan-uni-explorer/SKILL.md) (whenever template is `creative/taiwan-uni-explorer`)

Mandatory production constraints for multi-platform publishing:
1. **FullHD+ Rule**: Minimum `1080×1920` for `9:16` (`>= 1920×1080` for `16:9`), matching cover `exports/<project-slug>-cover.jpg`.
2. **Platform-Neutral CTA**: Never mention a specific platform name (e.g., *"Follow TikTok"*, *"Subscribe YouTube"*) in narration or on-screen text when the same video is scheduled across multiple platforms. Use `defaults.cta_neutral` from `channel.yaml`.
3. **Safe Margins**: Keep captions and key graphics clear of bottom caption overlays and right-hand engagement buttons across Shorts, TikTok, and Reels.
4. **Channel Content Rules**: Enforce all rules in `channel.yaml` (e.g. `strict_traditional_chinese: true` = zero Simplified characters for `taiwan-chinese-lab`).
5. **Phase 7 QA & Bounded Auto-Repair**:
   - Run full qualification (`edit/qualify.py`, visual inspection of `export-frames.jpg` & `cover-grid.jpg`, audio/TTS check, write `qa-report.md`, run `python d:\video-ai\shared\series_catalog.py sync`).
   - If verdict is `FAIL` or `NEEDS REVIEW`, repair the root cause and re-qualify (maximum **3** repair loops).
   - **Hard Stop Gate**: If the video still does not achieve **`PASS`** after 3 repair attempts, **STOP** — do NOT open the browser or upload. Report the exact defect evidence and `qa-report.md` path to the user.

---

## Phase 4 — Multi-Platform Packaging (`exports/publish-pack.json`)

Read [Platform Packaging Guide](./references/platform-packaging.md) and write `exports/publish-pack.json` inside the project directory containing tailored copy for each requested platform:
- **`youtube`**: SEO title (`<= 70` chars preferred, hard max `100`), concise description + key takeaways + `#Shorts` + 3–5 hashtags, `playlist` from `channel.yaml`, `made_for_kids`, `altered_content_disclosure`.
- **`tiktok`**: High-curiosity Vietnamese hook caption (`<= 220` chars) + 3–5 niche hashtags from `channel.yaml`, `ai_generated_label`, comment/duet/stitch flags.
- **`facebook`**: Conversational Vietnamese Reels caption + discussion question CTA + 3–5 hashtags, custom cover `exports/<project-slug>-cover.jpg`.

Verify zero cross-platform mentions and zero policy-violating claims before starting browser uploads.

---

## Phase 5 — Isolated Per-Platform Browser Upload & Scheduling

Read [Browser Upload & Scheduling Playbooks](./references/browser-playbooks.md) before invoking the `browser` subagent.

### Critical Isolation & Staging Rules
1. **One `browser` subagent per platform (sequentially)**: Never upload to multiple domains in a single `browser` subagent call, because `<Artifact Directory Path>/browser_sandbox/uploads/` is wiped automatically on cross-domain navigation and at the end of every subagent turn.
2. **Stage right before EVERY platform invocation (and before resuming after a login pause)**:
   ```powershell
   python d:\video-ai\shared\channel_manager.py stage-upload --project "<PROJECT_DIR>" --artifact-dir "<ARTIFACT_DIR>" --aspect "9:16"
   ```
   - This command validates **`PASS` QA status** and **FullHD+ resolution**, copies the MP4 and Cover JPG into `<Artifact Directory Path>/browser_sandbox/uploads/`, and prints the bare filenames (`video_filename`, `cover_filename`).
   - Pass **only the bare filenames** (e.g., `my-video.mp4`, `my-video-cover.jpg`) in the `browser` subagent prompt for `setInputFiles` / `fileChooser.setFiles`.
3. **Channel Identity Verification**: The subagent MUST confirm the currently active YouTube channel / TikTok `@handle` / Facebook Page matches `channel.yaml` before clicking upload. If switched to another account/page, switch to the right channel/page first; if unavailable, pause and ask the user.
4. **Login / 2FA / CAPTCHA Handling**:
   - Never guess passwords or bypass CAPTCHAs / anti-bot checks.
   - If the platform requires login, 2FA, or human verification, the `browser` subagent stops and returns `NEEDS_LOGIN` / `NEEDS_CAPTCHA`.
   - Ask the user to complete login/verification directly in the open browser pane. Once the user confirms, **re-run `stage-upload`** (because `uploads/` was wiped on turn exit!) and resume that **exact same** `browser` subagent via `send_message`.
5. **Schedule Fallback Policy (No Accidental Immediate Publish)**:
   - Always configure **Schedule** for the exact target date and time (`Asia/Ho_Chi_Minh`, `UTC+7`).
   - If scheduling is unavailable, disabled on the account, or outside the platform's allowed window:
     - **YouTube**: Save as **Private** (`status = private_fallback`), never Public.
     - **TikTok**: Click **Save draft** (`status = draft_fallback`), never Post now.
     - **Facebook Reels (Meta Business Suite)**: Click **Save as draft** (`status = draft_fallback`), never Share now.
   - Record the exact reason clearly.
6. **Verify Against `BROWSER_HOST_FACTS`**: Never treat a platform upload as completed unless the host-verified `BROWSER_HOST_FACTS` message confirms the expected origin (`studio.youtube.com`, `www.tiktok.com`, `business.facebook.com`) and confirmation screenshot.

---

## Phase 6 — Update Publish Log & Series Catalog

Right after each platform finishes (whether `scheduled`, `draft_fallback`, `private_fallback`, or `failed`), record it immediately:

```powershell
python d:\video-ai\shared\channel_manager.py log-publish `
  --channel "<channel-slug>" `
  --project "<PROJECT_DIR>" `
  --platform "<youtube|tiktok|facebook>" `
  --status "<scheduled|draft_fallback|private_fallback|failed>" `
  --scheduled-at "<YYYY-MM-DDTHH:MM:00+07:00>" `
  --title "<posted-title>" `
  --caption "<posted-caption>" `
  --hashtags "<posted-hashtags>" `
  --url "<studio-or-post-url-if-available>" `
  --screenshot "<host-verified-screenshot-path>" `
  --note "<concise-verification-or-fallback-reason>"
```

After all requested platforms finish, sync the master catalog:

```powershell
python d:\video-ai\shared\series_catalog.py sync
```

---

## Phase 7 — Final Report

Deliver a concise report in the user's language containing:
1. **Kênh & Ý tưởng đã chọn**: Channel name, selected series & topic (confirming zero duplication against prior catalog/publish log).
2. **Sản phẩm Video**: Clickable links to `exports/<slug>.mp4`, `exports/<slug>-cover.jpg`, `qa-report.md` (`PASS`), duration, resolution (`FullHD+`), and `exports/publish-pack.json`.
3. **Bảng kết quả tải lên & lên lịch đa nền tảng**: Platform | Trạng thái (`scheduled` / `draft_fallback` / `private_fallback` / `failed`) | Giờ lên lịch | Title/Caption ngắn gọn | Ghi chú / việc cần người dùng bấm tay (nếu có fallback).
4. **Nhật ký đã cập nhật**: Links to `channel/<slug>/publish-log.md` and `contents/video-list.md`.

See [examples/invocation.md](./examples/invocation.md) for sample user prompts and workflows.
