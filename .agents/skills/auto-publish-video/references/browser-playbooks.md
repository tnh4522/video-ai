# Browser Upload & Scheduling Playbooks

These playbooks guide the `browser` subagent when uploading and scheduling a verified `9:16` FullHD+ video (`<video_filename>` + `<cover_filename>`) staged in `browser_sandbox/uploads/`.

## Shared Rules for Every Platform

1. **Dedicated Subagent Per Platform**: Invoke one fresh `browser` subagent per platform (`Role`: e.g. `"YouTube Studio Uploader"`, `"TikTok Studio Uploader"`, `"Meta Business Suite Uploader"`), `Model: "flash"`. Never hop across YouTube → TikTok → Facebook inside one turn because `browser_sandbox/uploads/` is wiped on cross-domain navigation.
2. **Always Re-Stage Before Starting or Resuming**: Run `channel_manager.py stage-upload` right before `invoke_subagent` AND right before `send_message` if resuming after a user login/CAPTCHA pause. Pass bare filenames only (`<slug>.mp4`, `<slug>-cover.jpg`).
3. **Check Active Channel / Page FIRST**: Before uploading, read the visible channel name / `@handle` / Facebook Page name in the header or switcher and confirm it matches `channel.yaml`. Switch channel/page if multiple exist; if the target channel is not accessible in the logged-in account, stop and report `WRONG_ACCOUNT`.
4. **Login / 2FA / CAPTCHA**: If redirected to a login screen, 2FA prompt, or CAPTCHA / puzzle verification, STOP immediately and report `NEEDS_LOGIN` or `NEEDS_CAPTCHA` with the current URL. Never attempt to solve CAPTCHAs or guess credentials.
5. **Fallback Policy (NEVER Publish Immediately by Mistake)**: If Schedule is disabled, greyed out, or rejects the target date/time:
   - YouTube → save as **Private** (`private_fallback`).
   - TikTok → click **Save draft** (`draft_fallback`).
   - Facebook Reels → click **Save as draft** (`draft_fallback`).
6. **Final Evidence**: Take a final screenshot of the confirmation dialog or scheduled item row so the parent agent can verify via `BROWSER_HOST_FACTS`.

---

## 1. YouTube Shorts (`https://studio.youtube.com`)

**Target origin:** `studio.youtube.com`
**Format:** `9:16` vertical MP4 (`<= 180s` for YouTube Shorts, FullHD+ `1080×1920`).
**Schedule window:** Minimum `15 minutes` ahead; up to `365 days`.

### Step-by-Step UI Flow
1. Navigate to `studio_url` from `channel.yaml` (default `https://studio.youtube.com`).
2. Verify the channel name under the avatar/left sidebar matches `channel_name_check` / `handle`. If on the wrong brand channel, click the top-right profile avatar → **Switch account** → select the target channel.
3. Click **Create** (top-right) → **Upload videos** (or click the upload arrow icon).
4. Locate `<input type="file">` (or trigger file chooser on **Select files**) and upload `<video_filename>` from `uploads/`.
5. **Details tab**:
   - Clear and fill **Title** with `youtube.title` (`<= 100` chars).
   - Fill **Description** with `youtube.description` (includes `#Shorts` and hashtags).
   - *(Note: YouTube Shorts web studio may hide custom thumbnail upload; if a Thumbnail upload input is available, upload `<cover_filename>`, otherwise skip cleanly.)*
   - If `youtube.playlist` is configured: open **Playlists**, check the matching playlist name (skip without failing if playlist does not exist yet, and note it in the report).
   - Under **Audience**, select **No, it's not made for kids** (unless `made_for_kids: true`).
   - Click **Show more**:
     - Under **Altered content**, select `No` or `Yes` according to `youtube.altered_content_disclosure`.
     - If `youtube.tags` is non-empty, enter comma-separated tags.
6. Click **Next** through **Video elements** and **Checks** (wait briefly if SD/HD check is still running — YouTube allows scheduling while checks finish in the background).
7. **Visibility tab**:
   - Select **Schedule**.
   - Confirm timezone shows `GMT+7` / `Asia/Ho_Chi_Minh` (click **Time zone** if needed to switch to `GMT+07:00`).
   - Set **Date** (`target_date`) and **Time** (`target_time_24h`, e.g. `18:00` / `6:00 PM`).
   - Click **Schedule**.
   - **Fallback**: If Schedule cannot be selected (e.g. time too close or validation error), select **Save or publish → Private** and click **Save** (`private_fallback`).
8. Wait for the **"Video scheduled"** (or **"Video saved"**) confirmation modal, capture screenshot + copy the video URL (`https://youtu.be/...` or `https://youtube.com/shorts/...`), and report back.

---

## 2. TikTok (`https://www.tiktok.com/tiktokstudio/upload`)

**Target origin:** `www.tiktok.com`
**Format:** `9:16` vertical MP4 (`1080×1920`).
**Schedule window:** Minimum `15 minutes` ahead; maximum `10 days` ahead (requires eligible Creator/Business account).

### Step-by-Step UI Flow
1. Navigate to `upload_url` from `channel.yaml` (default `https://www.tiktok.com/tiktokstudio/upload`).
2. Confirm you are logged in (if redirected to `/login`, stop and report `NEEDS_LOGIN`) and verify the profile avatar/handle matches `account_name_check` / `handle`.
3. Upload `<video_filename>` via the upload `<input type="file">` (or **Select video** file chooser). Wait until the video finishes uploading and the preview player loads.
4. **Description / Caption**:
   - Click the rich-text Description box, clear any auto-filled filename text, and paste `tiktok.caption` + hashtags (`tiktok.hashtags`).
   - Verify the character counter is within limit and hashtags rendered cleanly.
5. **Cover**:
   - Click **Edit cover** if desired: either pick the opening title frame or upload `<cover_filename>` if TikTok Studio offers **Upload cover**, then click **Confirm**.
6. **Settings**:
   - Ensure **Who can watch this video** is set to **Everyone**.
   - Match Comment / Duet / Stitch checkboxes to `channel.yaml`.
   - If `ai_generated_label: true`, expand **Show more** and enable the **AI-generated content** disclosure toggle.
7. **When to post → Schedule**:
   - Check whether the **Schedule** radio option is available and enabled.
   - If available AND `schedule_validation.platforms.tiktok.can_schedule` is `true`:
     - Select **Schedule**, pick `target_date` and `target_time_24h` (`18:00`), verify no validation warning appears, and click **Schedule**.
     - Wait for confirmation modal / redirect to TikTok Studio Posts list showing **Scheduled**, capture screenshot, and report `status = scheduled`.
   - **Fallback**: If **Schedule** is unavailable, disabled, or rejected (e.g., > 10 days away or account not eligible):
     - Do **NOT** click **Post**!
     - Click **Save draft** (or **Discard**? NEVER discard — always **Save draft**!), wait for draft saved confirmation, capture screenshot, and report `status = draft_fallback` with exact reason.

---

## 3. Facebook Reels via Meta Business Suite (`https://business.facebook.com/latest/reels_composer`)

**Target origin:** `business.facebook.com`
**Format:** `9:16` vertical MP4 (`1080×1920`, typically `3–90s` for Reels).
**Schedule window:** Minimum `20 minutes` ahead; up to `29 days` ahead.

### Step-by-Step UI Flow
1. Navigate to `studio_url` from `channel.yaml` (default `https://business.facebook.com/latest/reels_composer`).
2. If redirected to Facebook login or 2FA checkpoint, stop and report `NEEDS_LOGIN`.
3. **Verify Target Facebook Page**:
   - Check the top-left Business/Page switcher AND the **Post to** checkbox list inside Reels Composer.
   - Ensure ONLY the intended Facebook Page matching `page_name_check` is selected (do not accidentally cross-post to unrelated Pages or Instagram unless explicitly requested!).
4. **Upload Video**:
   - Click **Add video** (or locate the video `<input type="file">`) and upload `<video_filename>`.
   - Wait until the upload reaches `100%` and the preview renders.
5. **Reel Details**:
   - Fill **Describe your reel...** / **Caption** with `facebook.caption` + `facebook.hashtags`.
   - Under **Thumbnail**, click **Upload image** (if shown) and upload `<cover_filename>` so the Reels grid cover uses our crisp FullHD cover image.
6. Click **Next** (skip Edit/Audio tweaks since our `audio_master.wav` is already mastered at 48 kHz) → reach the **Share** step.
7. **Scheduling Options**:
   - Select **Schedule**.
   - Set **Date** (`target_date`) and **Time** (`target_time_24h`, verifying `UTC+7` / local time).
   - Click **Schedule** button (bottom-right) and wait for confirmation toast or Content Planner / Reels list showing the scheduled item.
   - **Fallback**: If Schedule fails or is unavailable (e.g., < 20 min ahead or Reels duration/policy warning), click **Save as draft** (never click **Share now**!), wait for confirmation, capture screenshot, and report `status = draft_fallback` with exact reason.
8. Capture final verification screenshot (plus Planner/Content URL if visible) and report back.

---

## Subagent Prompt Checklist (Parent Agent Must Include)

When calling `invoke_subagent` (`TypeName: "browser"`, `Model: "flash"`), always include:
- Exact target URL (`studio_url` / `upload_url`).
- Exact channel/page name & handle to verify before uploading.
- Exact bare filenames in `uploads/` (`<video_filename>`, `<cover_filename>`).
- Exact copy strings (Title, Description/Caption, Hashtags, Playlist, flags).
- Exact target schedule date, time (`24h` + `12h` equivalent), and timezone (`UTC+7 / Asia/Ho_Chi_Minh`).
- Explicit fallback rule (`Private` for YouTube; `Save draft` for TikTok and Facebook; **never** publish immediately if scheduling fails).
- Explicit instruction to pause immediately on Login / 2FA / CAPTCHA and return a clear status (`SCHEDULED` | `DRAFT_FALLBACK` | `PRIVATE_FALLBACK` | `NEEDS_LOGIN` | `NEEDS_CAPTCHA` | `WRONG_ACCOUNT` | `FAILED`) + URL + reason.
