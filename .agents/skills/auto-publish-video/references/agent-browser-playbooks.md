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
2. **Always Quote `@ref` in PowerShell & Use Named Session + `--auto-connect` + `--pin-tab`**:
   In Windows PowerShell, unquoted `@e52` is parsed as PowerShell splatting and breaks the command! **Always wrap refs in single quotes** (e.g., `'@e52'`):
   ```powershell
   $S = "publish-taiwan-chinese-lab"
   agent-browser --session $S --auto-connect tab
   agent-browser --session $S --auto-connect --pin-tab tab <tab_id>
   agent-browser --session $S --auto-connect click '@e52'
   ```
   Pass `--session $S --auto-connect` on every command (PowerShell runs each tool call in a fresh shell). Once confirmed that Chrome's active window is `Profile 4`, you can also open platform studio tabs cleanly with `agent-browser --session $S --auto-connect tab new "<studio_url>"`.
3. **Direct Local File Uploads (`upload` with Windows-Safe CSS Selector)**:
   Web studios (TikTok, YouTube, Facebook) frequently hide `<input type="file">` off-screen so `snapshot -i` only shows a styled `"Chọn video"` / `"Tải lên"` button.
   - **DO NOT** click `"Chọn video"` or `"Tải lên"` expecting to control a Windows File Explorer dialog!
   - **CRITICAL WINDOWS `agent-browser.CMD` SELECTOR RULE**: On Windows, `agent-browser.CMD` strips inner double quotes (`"`) from CLI arguments. A CSS selector with dots like `'input[accept*=".png"]'` becomes invalid CSS `input[accept*=.png]` and throws `CDP error (DOM.describeNode): Object id doesn't reference a Node`!
   - **Always use dot-free, quote-free selectors OR assign a clean temporary ID via `eval` first**:
     ```powershell
     # Safe generic video input:
     agent-browser --session $S --auto-connect upload 'input[type=file]' "d:\video-ai\contents\...\exports\<slug>.mp4"

     # Safe image cover input (works 100% on Facebook, TikTok, YouTube):
     agent-browser --session $S --auto-connect eval "(() => { const inputs = Array.from(document.querySelectorAll('input[type=file]')); const img = inputs.find(el => /png|jpg|jpeg|image/i.test(el.accept || '')); if (img) { img.id = 'ab_cover_input'; return img.accept; } return 'NOT_FOUND'; })()"
     agent-browser --session $S --auto-connect upload '#ab_cover_input' "d:\video-ai\contents\...\exports\<slug>-cover.jpg"
     ```
     *(Verified live on TikTok Studio: video `accept` is `".mp4,.mov,.mkv,.webm,..."`, cover `accept` is `"image/jpeg, image/png, image/jpg"`; on Facebook Reels: cover `accept` is `".png,.jpg,.jpeg"`.)*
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
   agent-browser --session $S --auto-connect upload 'input[type="file"]' "<video_path>"
   ```
   *(Verified live: TikTok Studio exposes `input[type="file"]` with `accept=".mp4,.mov,.mkv,.webm,..."`.)*
   Wait until upload reaches 100% / video preview loads (`wait 5000`, then `snapshot -i` to confirm the caption box and `"Uploaded"` / `"Đã tải lên"` status are visible).
5. **Fill Caption + Hashtags** (from `publish-pack.json -> tiktok`):
   - Locate the caption `textbox` / `contenteditable` ref in `snapshot -i`.
   - Click, clear (`Control+a`, `Backspace`), and insert `caption + " " + hashtags` via `keyboard inserttext` (press `Escape` if a tag dropdown blocks clicks).
6. **Custom Cover (Optional / Best Effort)**:
   - If an **"Edit cover"** button is visible and supports uploading a custom cover image (`Upload cover`), upload `<cover_path>` via its image file input (`accept*="image"`) and click **Confirm**; otherwise keep TikTok's crisp auto-frame cleanly without blocking the publish flow.
7. **Settings & Mandatory Content / Copyright Checks (WAIT UNTIL COMPLETE)**:
   - Scroll down (`scroll down 500`), re-snapshot (`snapshot -i`).
   - Confirm **Who can watch this video** (`Ai có thể xem video này`) = `Mọi người` (`Everyone` / Public).
   - Set **Allow users to**: Comments / Duet / Stitch per `channel.yaml`.
   - Keep **AI-generated content** toggle aligned with `tiktok.ai_generated_label`.
   - Confirm BOTH **Kiểm tra bản quyền nhạc** (`Run a copyright check`) AND **Kiểm tra nội dung nhanh** (`Content check lite`) toggles are **ON** (per `wait_for_copyright_check: true` and `wait_for_content_check: true`).
   - **CRITICAL GATE — DO NOT SUBMIT WHILE CHECKING**:
     - TikTok's **Kiểm tra nội dung nhanh** frequently shows `"Đang kiểm tra. Sẽ mất khoảng 10 phút..."` (`Checking...`) for several minutes after upload.
     - **NEVER** click **Lên lịch** / **Đăng** and **NEVER** click through `"Tiếp tục đăng?"` / `"Continue to post?"` while `"Đang kiểm tra"` / `"Checking"` is still visible under either check!
     - **Recommended Multi-Platform Pipeline (Zero Wasted Wait)**:
       1. Complete TikTok steps 4–8 (upload MP4, caption, cover, settings, and select Schedule date/time) **WITHOUT clicking the final submit button yet**.
       2. Leave the TikTok tab open running **Kiểm tra nội dung nhanh** in the background, and open a second tab in the same `Profile 4` Chrome window (`agent-browser --session $S --auto-connect tab new "<youtube_or_facebook_url>"`) to upload & schedule **YouTube Shorts** and **Facebook Reels**.
       3. Switch back to the TikTok tab (`--pin-tab tab <tiktok_tab_id>`) and check the DOM text under **Kiểm tra bản quyền nhạc** and **Kiểm tra nội dung nhanh**.
       4. If either check is STILL `"Đang kiểm tra"` / `"Checking"`, wait using a non-blocking `schedule` one-shot timer (e.g., 60–90 seconds per check, **never** a shell `sleep` loop) until BOTH checks finish!
     - **Pass vs Warning Handling**:
       - **Both PASS** (both show green checkmark `✓ Không phát hiện vấn đề nào.` / `No issues found.` and zero `"Đang kiểm tra"` text) → proceed to click **Lên lịch** (or **Đăng** if immediate publish was explicitly requested).
       - **Warning / Issue Detected** (copyright conflict or content policy issue flagged) → **DO NOT** publish or schedule! Click **Lưu bản nháp** (`Save draft` → `draft_fallback`), capture a screenshot of the exact warning, and report it to the user immediately.
8. **Schedule (or Safe Draft Fallback)**:
   - Under **When to post** (`Thời điểm đăng`), select **Lên lịch** (`Schedule`).
   - Set **Date** (`target_date`, e.g. `30 tháng 12, 2026`) and **Time** (`target_time_24h`, e.g. `18:00`, in local Chrome timezone `UTC+7`).
   - Verify the displayed schedule date/time matches `target_iso` exactly.
   - **ONLY AFTER Step 7 confirms both `Kiểm tra bản quyền nhạc` and `Kiểm tra nội dung nhanh` have completed cleanly (`Không phát hiện vấn đề nào.`)**, click **Lên lịch** (`Schedule`).
   - **Fallback**: If **Schedule** is unavailable, disabled, rejects the chosen time, or a content/copyright check flags an issue, DO NOT click **Post**! Click **Lưu bản nháp** (`Save draft` → `draft_fallback`) instead and record the exact reason.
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
   - **Custom Cover Thumbnail (`cover_path`, MUST run while STILL on the `Chi tiết` tab!)**:
     - Run `eval` to verify `#file-loader` (`input[type=file][accept*=image]`) is present on the `Chi tiết` tab, then upload `<cover_path>`:
       ```powershell
       agent-browser --session $S --auto-connect upload '#file-loader' "<cover_path>"
       ```
     - Wait `1500ms` and verify via `snapshot -i` whether the thumbnail uploaded cleanly (if YouTube Shorts desktop displays an account/format restriction notice, note it without blocking scheduling).
   - **Playlist (Auto-Create if Missing)**:
     - Click **Chọn danh sách phát** (`Chọn`).
     - Match `youtube.playlist` from `publish-pack.json` (normalize quotes/case).
     - If found → check its checkbox and click **Xong**.
     - If NOT found and `auto_create_playlist: true` → click **Danh sách phát mới**, enter `youtube.playlist`, choose **Công khai** (`Public`), click **Tạo**, ensure it is checked, then click **Xong**.
   - Select **No, it's not made for kids** (`Không, nội dung này không dành cho trẻ em`, unless `made_for_kids: true`).
   - Expand **Show more** (`Hiện chế độ cài đặt nâng cao`) → set **Altered content** (`No` / `Yes`) and enter `youtube.tags` if present.
6. Click **Next** (`Tiếp`) through **Video elements** and **Checks**.
7. **Visibility Tab**:
   - Select **Schedule** (`Lên lịch`).
   - Confirm timezone is `GMT+7` (`Asia/Ho_Chi_Minh`).
   - Set **Date** (`target_date`) and **Time** (`target_time_24h` / `target_time_12h`).
   - Click **Schedule** (`Lên lịch`).
   - **Fallback**: If scheduling fails or is rejected, select **Save or publish → Private (`Riêng tư`)** and click **Save** (`private_fallback`).
8. Wait for the **"Video scheduled"** (`Đã lên lịch xuất bản video`) dialog, copy the Shorts/video link, capture `publish-proof-youtube.png`, and verify with `read_file`.

---

## 3. Facebook Reels (`facebook.com/reels/create` or Meta Business Suite)

**Format:** `9:16` FullHD+ MP4 (`1080×1920`, `3–90s` recommended for Reels).
**URL Selection (from `channel.yaml -> platforms.facebook.studio_url`)**:
- **Professional / Creator Facebook Profile** (e.g., `Taiwan Chinese Lab`): `https://www.facebook.com/reels/create` (*"Tạo thước phim | Facebook"* — verified to support custom cover upload, series playlists, AND native scheduling via **Lên lịch** → **Lên lịch đăng bài**!).
- **Facebook Page (Meta Business Suite)**: `https://business.facebook.com/latest/reels_composer` (supports full scheduling `20 minutes` to `29 days` ahead, custom cover upload, and playlists).

### Step-by-Step Flow
1. Open the configured `studio_url` inside `Profile 4` (via `tab new "<studio_url>"` in the live `keep-session` or `channel_manager.py open-tab --channel "<channel>" --platform facebook`).
2. Wait for load (`wait 4000`) and run `snapshot -i`.
3. **Account / Page Identity Check**:
   - On `facebook.com/reels/create`: verify the composer greeting / profile heading matches `Taiwan Chinese Lab` (e.g., `heading "Taiwan Chinese Lab"` or `textbox "Taiwan ơi, bạn đang nghĩ gì thế?"`).
   - On Meta Business Suite: confirm the selected Page matches `Taiwan Chinese Lab` (if Meta says the account has no Page access, switch to `https://www.facebook.com/reels/create`).
4. **Upload Video**:
   - Upload `<video_path>` directly:
     ```powershell
     agent-browser --session $S --auto-connect upload 'input[type=file]' "<video_path>"
     ```
   - Wait until upload & preview processing finishes (`wait 6000`, `snapshot -i`).
5. **Caption & Mandatory Custom Cover (`exports/<project-slug>-cover.jpg`)**:
   - Fill caption (`click` + `keyboard inserttext`) with `facebook.caption + "\n\n" + facebook.hashtags`.
   - **Upload Custom Cover (Mandatory)**:
     1. Click **`button "Chọn ảnh bìa"`** (`Chọn hình thu nhỏ` dialog opens).
     2. Tag the image `<input type="file">` (`accept=".png,.jpg,.jpeg"`) with a clean dot-free ID via `eval` and upload `<cover_path>`:
        ```powershell
        agent-browser --session $S --auto-connect eval "(() => { const img = Array.from(document.querySelectorAll('input[type=file]')).find(el => /png|jpg|jpeg|image/i.test(el.accept || '')); if (img) { img.id = 'ab_fb_cover'; return img.accept; } return 'NOT_FOUND'; })()"
        agent-browser --session $S --auto-connect upload '#ab_fb_cover' "<cover_path>"
        agent-browser --session $S --auto-connect wait 2000
        ```
        *(NEVER pass `'input[accept*=".png"]'` on Windows — `agent-browser.CMD` strips double quotes, turning `.png` into invalid CSS!)*
     3. Re-snapshot (`snapshot -i`), confirm **`button "Lưu"`** is enabled (cover loaded), and click **`Lưu`** to apply the custom cover thumbnail!
6. Click **`Tiếp`** (`Next`) to advance to the publishing & scheduling step.
7. **Mandatory Playlist Assignment (Auto-Create if Missing)**:
   - Click **`button "Thêm vào danh sách phát"`**.
   - Wait `1200ms` and run `snapshot -i` to list existing Facebook playlists.
   - Look for a match to `facebook.playlist` from `publish-pack.json` (mapped from `channel.yaml -> platforms.facebook.playlist_map`, fallback to series name; ignore minor straight/curly quote differences).
   - **If matching playlist exists**: select/check it and click **Lưu / Xong**.
   - **If matching playlist does NOT exist**:
     1. Click **Tạo danh sách phát mới** (`Tạo danh sách phát` / `Create new playlist`).
     2. Fill the playlist title with `facebook.playlist` (and a concise Vietnamese series description if a description field is required) using `click` + `keyboard inserttext`.
     3. Click **Tạo** / **Lưu** (`Create` / `Save`).
     4. Verify the newly created playlist is selected/checked for this Reel, then click **Xong / Lưu** to return to the Reels publishing screen.
8. **Schedule (or Safe Fallback)**:
   - Click **`button "Lên lịch"`** → confirm **`Lên lịch đăng sau`** is checked → select exact **Ngày** (`target_date`, e.g., `24 Tháng 12, 2026`) and **Thời gian** (`target_time_24h`, e.g., `18:00`) → click **`Xong`**.
   - Verify the schedule summary button displays the exact target date/time (e.g., `Ngày mai lúc 18:00`) and primary submit button reads **`Lên lịch đăng bài`** (NEVER click **`Đăng`** / **`Chia sẻ ngay`** when a future schedule time was requested!).
   - Click **`Lên lịch đăng bài`**.
   - **Fallback**: Only if **Lên lịch** is unavailable or errors out, click **`Lưu làm bản nháp`** (`draft_fallback`).
9. Wait `6000ms` for redirect to **Công cụ lập kế hoạch** (`professional_dashboard/content_calendar`) / toast `"Đã lên lịch đăng bài viết của bạn."`, capture `publish-proof-facebook.png`, and inspect with `read_file`.
