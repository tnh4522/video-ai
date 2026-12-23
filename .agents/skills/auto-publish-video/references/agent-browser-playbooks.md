# Agent-Browser Upload & Scheduling Playbooks (Real Chrome `--auto-connect`)

Operational playbooks for controlling the user's real desktop Google Chrome profile via **`vercel-labs/agent-browser` CLI** (`v0.45+`).

---

## Core `agent-browser` Rules for Real Chrome (`--auto-connect`)

0. **Keep One Live `agent-browser` Daemon Across Commands (`keep-session`)**:
   On Windows, normal short-lived shell calls terminate spawned child daemons on exit, forcing Chrome 144+/159 to show *"Allow remote debugging?"* again on the next command. Always start **one** background daemon task (`IsDaemon: true`) before platform uploads:
   ```powershell
   python d:\video-ai\shared\channel_manager.py keep-session --channel "Taiwan Chinese Lab"
   ```
   Wait for `KEEP_SESSION_READY` in the daemon output (user approves Chrome's prompt at most **once**). All subsequent `agent-browser --session $S --auto-connect ...` calls reuse that live daemon with zero extra prompts. Stop the daemon task after `agent-browser --session $S close`.

1. **Always Open Tabs Through `channel_manager.py open-tab` First**:
   ```powershell
   python d:\video-ai\shared\channel_manager.py open-tab --channel "Taiwan Chinese Lab" --platform tiktok
   ```
   This routes the URL through `chrome.exe --profile-directory="Profile 4" "<url>"`, guaranteeing the tab opens inside the **Taiwan Chinese Lab** Chrome profile even if other profiles (`Huy`, `Henry 2`, `Frank`) are open in Chrome at the same time.
2. **Always Use a Named Session + `--auto-connect` + `--pin-tab`**:
   ```powershell
   $S = "publish-taiwan-chinese-lab"
   agent-browser --session $S --auto-connect tab
   agent-browser --session $S --auto-connect --pin-tab tab <tab_id>
   ```
   Pass `--session $S --auto-connect` on every command (PowerShell runs each tool call in a fresh shell).
3. **Direct Local File Uploads (`upload` with CSS Selector)**:
   Web studios (TikTok, YouTube, Meta Business Suite) frequently hide `<input type="file">` off-screen so `snapshot -i` only shows a styled `"Select video"` button.
   - **DO NOT** click `"Select video"` expecting to control a Windows File Explorer dialog!
   - Instead, target the file input directly with a CSS selector:
     ```powershell
     agent-browser --session $S --auto-connect upload 'input[type="file"]' "d:\video-ai\contents\...\exports\<slug>.mp4"
     ```
   - When multiple file inputs exist (e.g., video vs cover thumbnail), inspect them first with:
     ```powershell
     agent-browser --session $S --auto-connect eval "Array.from(document.querySelectorAll('input[type=file]')).map((el,i)=>({i, accept:el.accept, name:el.name, id:el.id}))"
     ```
     Then upload using a specific selector like `'input[type="file"][accept*="video"]'` or `'input[type="file"][accept*="image"]'`.
4. **Rich-Text Caption Editors (TikTok & Meta Business Suite)**:
   TikTok Studio and Meta Business Suite use DraftJS/Lexical `contenteditable` editors where `fill` can fail or clear formatting unexpectedly. Prefer:
   ```powershell
   agent-browser --session $S --auto-connect click @eCaption
   agent-browser --session $S --auto-connect press Control+a
   agent-browser --session $S --auto-connect press Backspace
   agent-browser --session $S --auto-connect keyboard inserttext "<caption text>"
   ```
   Re-snapshot or take a screenshot to verify the full Vietnamese + Traditional Chinese text appeared cleanly (no dropped diacritics or stuck hashtag autocomplete popups — press `Escape` if a hashtag dropdown stays open).
5. **Visual Proof Before Logging**:
   Always capture and inspect a screenshot after scheduling/saving:
   ```powershell
   agent-browser --session $S --auto-connect screenshot "d:\video-ai\contents\...\exports\publish-proof-<platform>.png"
   ```
   Verify with `read_file`! Use `--annotate` if any UI control is ambiguous during interaction.
6. **Login / 2FA / CAPTCHA / First-Time Debug Prompt**:
   - If Chrome shows *"Allow remote debugging?"*, pause and ask the user to click **Allow**.
   - If a platform redirects to login, 2FA, or CAPTCHA, STOP immediately and let the user handle it in the open Chrome window. Never bypass CAPTCHAs or guess credentials.
7. **Safe Disconnect**:
   ```powershell
   agent-browser --session $S close
   ```
   Disconnects `agent-browser` without closing the user's real Chrome window.

---

## 1. TikTok Studio (`https://www.tiktok.com/tiktokstudio/upload`)

**Format:** `9:16` FullHD+ MP4 (`1080×1920`).
**Schedule window:** `15 minutes` to `10 days` ahead (requires eligible account; otherwise fallback to **Save draft**).

### Step-by-Step Flow
1. Open upload page in `Profile 4`:
   ```powershell
   python d:\video-ai\shared\channel_manager.py open-tab --channel "<channel>" --platform tiktok
   ```
2. Attach to the TikTok Studio tab and wait for load:
   ```powershell
   agent-browser --session $S --auto-connect tab
   agent-browser --session $S --auto-connect --pin-tab tab <tab_id>
   agent-browser --session $S --auto-connect wait 3000
   agent-browser --session $S --auto-connect snapshot -i
   ```
3. **Auth & Identity Check**:
   - Confirm URL is `tiktok.com/tiktokstudio/upload` (not `/login`).
   - Verify the account name / handle matches `channel.yaml` (`Taiwan Chinese Lab`).
4. **Upload MP4 directly**:
   ```powershell
   agent-browser --session $S --auto-connect upload 'input[type="file"][accept*="video"]' "<video_path>"
   # Fallback if accept attribute differs: upload 'input[type="file"]' "<video_path>"
   ```
   Wait until upload reaches 100% / video preview loads (`wait 5000`, then `snapshot -i` to confirm the caption box and `"Uploaded"` status are visible).
5. **Fill Caption + Hashtags** (from `publish-pack.json -> tiktok`):
   - Locate the caption `textbox` / `contenteditable` ref in `snapshot -i`.
   - Click, clear (`Control+a`, `Backspace`), and insert `caption + " " + hashtags` via `keyboard inserttext` (press `Escape` if a tag dropdown blocks clicks).
6. **Custom Cover (Optional / Best Effort)**:
   - If an **"Edit cover"** button is visible and supports uploading a custom cover image (`Upload cover`), upload `<cover_path>` via its image file input (`accept*="image"`) and click **Confirm**; otherwise keep TikTok's crisp auto-frame cleanly without blocking the publish flow.
7. **Settings**:
   - Scroll down (`scroll down 500`), re-snapshot (`snapshot -i`).
   - Confirm **Who can watch this video** = `Everyone` (Public).
   - Set **Allow users to**: Comments / Duet / Stitch per `channel.yaml`.
   - Keep **AI-generated content** toggle aligned with `tiktok.ai_generated_label`.
8. **Schedule (or Safe Draft Fallback)**:
   - Under **When to post**, select **Schedule**.
   - Set **Date** (`target_date`, e.g. `2026-12-21`) and **Time** (`target_time_24h`, e.g. `18:00`, in local Chrome timezone `UTC+7`).
   - Verify the displayed schedule date/time matches `target_iso` exactly.
   - Click **Schedule** (handle any confirmation modal such as `"Schedule video"` if prompted).
   - **Fallback**: If **Schedule** is unavailable, disabled, or rejects the chosen time, DO NOT click **Post**! Click **Save draft** (`draft_fallback`) instead and record the exact reason.
9. **Confirm & Capture Proof**:
   - Wait for confirmation banner / redirect to TikTok Studio Posts list showing **Scheduled** (or **Draft**).
   - Capture `publish-proof-tiktok.png` and inspect via `read_file`.

---

## 2. YouTube Shorts (`https://studio.youtube.com`)

**Format:** `9:16` FullHD+ MP4 (`1080×1920`, `<= 180s` for Shorts).
**Schedule window:** `15 minutes` to `365 days` ahead (fallback: **Private**).

### Step-by-Step Flow
1. Open YouTube Studio in `Profile 4`:
   ```powershell
   python d:\video-ai\shared\channel_manager.py open-tab --channel "<channel>" --platform youtube
   ```
2. Attach to the YouTube Studio tab (`tab` → `--pin-tab tab <tab_id>`), wait for load, and `snapshot -i`.
3. **Channel Identity Check**:
   - Confirm the left sidebar / avatar channel name matches `Taiwan Chinese Lab`. If another channel is active, click avatar → **Switch account** → select `Taiwan Chinese Lab`.
4. **Open Upload Dialog & Upload MP4**:
   - Click **Create** (`Tạo`) → **Upload videos** (`Tải video lên`).
   - Upload directly via the file input:
     ```powershell
     agent-browser --session $S --auto-connect upload 'input[type="file"]' "<video_path>"
     ```
   - Wait for the Details dialog (`wait 4000`, `snapshot -i`).
5. **Details Tab** (from `publish-pack.json -> youtube`):
   - Fill **Title** (`<= 100` chars) via `click` + `Control+a` + `Backspace` + `keyboard inserttext`.
   - Fill **Description** (including `#Shorts` and hashtags).
   - If custom thumbnail upload is available for the format, upload `<cover_path>`; for Shorts where web thumbnail upload is hidden, skip cleanly.
   - If `youtube.playlist` exists in the **Playlists** selector, check it (skip gracefully if not yet created).
   - Select **No, it's not made for kids** (unless `made_for_kids: true`).
   - Expand **Show more** (`Hiện thêm`) → set **Altered content** (`No` / `Yes`) and enter `youtube.tags` if present.
6. Click **Next** (`Tiếp`) through **Video elements** and **Checks**.
7. **Visibility Tab**:
   - Select **Schedule** (`Lên lịch`).
   - Confirm timezone is `GMT+7` (`Asia/Ho_Chi_Minh`).
   - Set **Date** (`target_date`) and **Time** (`target_time_24h` / `target_time_12h`).
   - Click **Schedule** (`Lên lịch`).
   - **Fallback**: If scheduling fails or is rejected, select **Save or publish → Private (`Riêng tư`)** and click **Save** (`private_fallback`).
8. Wait for the **"Video scheduled"** (`Đã lên lịch xuất bản video`) dialog, copy the Shorts/video link, capture `publish-proof-youtube.png`, and verify with `read_file`.

---

## 3. Facebook Reels via Meta Business Suite (`https://business.facebook.com/latest/reels_composer`)

**Format:** `9:16` FullHD+ MP4 (`1080×1920`, `3–90s` recommended for Reels).
**Schedule window:** `20 minutes` to `29 days` ahead (fallback: **Save as draft**).

### Step-by-Step Flow
1. Open Meta Business Suite Reels Composer in `Profile 4`:
   ```powershell
   python d:\video-ai\shared\channel_manager.py open-tab --channel "<channel>" --platform facebook
   ```
2. Attach to the Meta Business Suite tab (`tab` → `--pin-tab tab <tab_id>`), wait for load (`wait 4000`), and `snapshot -i`.
3. **Page Identity Check**:
   - Confirm the selected Facebook Page matches `Taiwan Chinese Lab`. If another Page is selected, switch via the top-left Page dropdown.
4. **Upload Video**:
   - Inspect `input[type="file"]` via `eval` and upload `<video_path>` to the video file input:
     ```powershell
     agent-browser --session $S --auto-connect upload 'input[type="file"][accept*="video"]' "<video_path>"
     ```
   - Wait until the video finishes uploading & processing preview (`wait 5000`, `snapshot -i`).
5. **Caption & Custom Cover**:
   - Fill **Reel details / Describe your reel** using `click` + `keyboard inserttext` with `facebook.caption + "\n\n" + facebook.hashtags`.
   - Under **Thumbnail**, select **Upload image** (`Tải ảnh lên`) and upload `<cover_path>` via the image file input (`accept*="image"`).
6. Click **Next** (`Tiếp`) through **Edit** / **Audio** steps to reach **Share** (`Chia sẻ`).
7. **Schedule (or Draft Fallback)**:
   - Select **Schedule** (`Lên lịch`) — never **Share now** (`Chia sẻ ngay`).
   - Set **Date** (`target_date` / `target_date_dmy`) and **Time** (`target_time_24h` / `target_time_12h`, timezone `UTC+7`).
   - Confirm **Schedule** (`Lên lịch`).
   - **Fallback**: If Schedule is unavailable or returns an error, click **Save as draft** (`Lưu làm bản nháp` → `draft_fallback`).
8. Wait for confirmation banner / Planner view showing the scheduled Reel, capture `publish-proof-facebook.png`, and inspect with `read_file`.
