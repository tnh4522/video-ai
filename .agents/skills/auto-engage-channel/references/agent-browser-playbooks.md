# Agent-Browser Engagement Playbooks (Real Chrome `--auto-connect`)

Operational playbooks for inspecting and replying to viewer comments on your own channel's videos inside real desktop Google Chrome via **`vercel-labs/agent-browser` CLI** (`v0.45+`).

---

## Core `agent-browser` Rules for Real Chrome (`--auto-connect`)

0. **Keep One Live `agent-browser` Daemon (`keep-session`)**:
   On Windows, short `run_command` calls terminate spawned child daemons on exit, causing Chrome 144+/159 to show *"Allow remote debugging?"* repeatedly. Always start **one** background daemon task (`IsDaemon: true`) before touching any platform:
   ```powershell
   python d:\video-ai\shared\engage_manager.py keep-session --channel "Taiwan Chinese Lab"
   ```
   Wait until the daemon log prints `KEEP_SESSION_READY` (user clicks **Allow** in Chrome at most once). Keep it running across TikTok, YouTube, and Facebook; kill it only after `agent-browser --session $S close`.

1. **Always Open Inboxes via `engage_manager.py open-inbox` First**:
   ```powershell
   python d:\video-ai\shared\engage_manager.py open-inbox --channel "Taiwan Chinese Lab" --platform tiktok
   ```
   Routes the URL via `chrome.exe --profile-directory="Profile 4" "<url>"`, guaranteeing the tab opens in **Taiwan Chinese Lab's** Chrome BrowserContext even if other profiles are open.

2. **Always Quote `@ref` in PowerShell & Pin Tabs**:
   Unquoted `@e42` is treated as PowerShell splatting! Always single-quote refs (`'@e42'`):
   ```powershell
   $S = "engage-taiwan-chinese-lab"
   agent-browser --session $S --auto-connect tab
   agent-browser --session $S --auto-connect --pin-tab tab <tab_id>
   agent-browser --session $S --auto-connect snapshot -i
   ```

3. **Always Use `keyboard inserttext` for Comment Replies (Vietnamese + Traditional Chinese)**:
   TikTok Studio, YouTube Studio, and Facebook comment editors use React/DraftJS/Lexical `contenteditable` boxes where `fill` can fail or scramble Vietnamese diacritics and `繁體中文`. Always do:
   ```powershell
   agent-browser --session $S --auto-connect click '@eReplyBox'
   agent-browser --session $S --auto-connect wait 400
   agent-browser --session $S --auto-connect keyboard inserttext "<validated reply text>"
   ```
   Verify with `snapshot -i` or `eval` before clicking the submit button if any popup/mention menu appears (press `Escape` to dismiss stray `@mention` popups without losing text).

4. **Windows `agent-browser.CMD` Selector Quoting Rule**:
   `agent-browser.CMD` strips inner double quotes (`"`). Never pass CSS selectors containing quoted dots/spaces like `'button[aria-label="Reply"]'`. Prefer `@ref` from `snapshot -i` or inspect via `eval` and tag an element with a clean temporary ID (`#ab_reply_btn`).

5. **Natural Pacing & Visual Proof**:
   - Wait `3000–8000` ms (`wait 4500`) between comment interactions so actions stay natural and platform UIs finish updating cleanly.
   - Capture one verification screenshot per platform into `<PROOF_DIR>\engage-proof-<platform>.png` and inspect with `read_file`.

6. **Auth / CAPTCHA / Safety Stop Rule**:
   - If any platform redirects to login, 2FA, or CAPTCHA/puzzle verification, STOP immediately on that platform, leave the Chrome tab open for the user, and report the exact block. Never bypass CAPTCHAs or guess credentials.

7. **Safe Disconnect**:
   ```powershell
   agent-browser --session $S close
   ```
   Then stop the `keep-session` daemon task (`manage_task(Action="kill", TaskId=...)`). Real Chrome remains open.

---

## 1. TikTok Studio Comments (`https://www.tiktok.com/tiktokstudio/comment`)

**Hard reply length limit:** `150` chars (`channel.yaml` enforces `<= 145` chars).
**Scope:** Comments on videos uploaded by the channel (`@taiwanchineselab` / `Taiwan Chinese Lab`).

### Step-by-Step Flow
1. Open TikTok Studio Comments in `Profile 4`:
   ```powershell
   python d:\video-ai\shared\engage_manager.py open-inbox --channel "<channel>" --platform tiktok
   ```
2. Attach & pin the tab (`tab` → `--pin-tab tab <tab_id>`), `wait 3500`, then `snapshot -i`.
3. **Identity & Auth Check**:
   - Confirm URL stays on `tiktok.com/tiktokstudio/comment` (not `/login`).
   - Confirm active account matches `channel.yaml` (`Taiwan Chinese Lab` / `@taiwanchineselab`).
4. **Filter Unreplied Comments**:
   - Check the filter controls at the top of the comments list (e.g., **Tất cả bình luận** / **Chưa trả lời** / **Not replied**). Select **Chưa trả lời** (`Not replied`) if available so you only inspect fresh comments.
   - If the list says *"Không có bình luận nào"* / *"No comments yet"*, capture `engage-proof-tiktok.png`, note `"0 bình luận mới chưa trả lời"`, and move cleanly to the next platform.
5. **Inspect Comments (up to `allowed_replies_this_run`)**:
   - Use `snapshot` (or `eval` to extract structured comment rows: author, comment text, video title/caption snippet, timestamp, replied state) so you read the full comment verbatim before triaging.
   - Run `engage_manager.py validate-reply` for each candidate comment before interacting!
6. **Execute Validated Actions**:
   - **Like / Heart**: Click the heart/like icon (`Thích` / `Like`) on the comment row if `auto_like_viewer_comments: true` and not yet active.
   - **Reply**:
     1. Click **`Trả lời`** (`Reply`) on that comment row.
     2. Re-snapshot (`snapshot -i`) to locate the active reply textbox and **`Đăng`** (`Post`) button.
     3. Click the reply textbox → `keyboard inserttext "<validated reply>"` → `wait 500` → click **`Đăng`** (`Post`).
     4. Wait `4000–6000` ms and verify the reply renders or the row clears from the `Chưa trả lời` filter.
   - **Pin (Tier 2 Candidate & `pin_allowed: true`)**:
     - If TikTok Studio exposes a `...` menu with **`Ghim`** (`Pin comment`) on the row, click it and confirm. (If TikTok web Studio does not expose Pin on the comment row, skip pinning without error and note `"TikTok Studio web không hiện nút ghim"` in `log-engage`.)
   - Call `engage_manager.py log-engage` immediately after each comment.
7. Capture `<PROOF_DIR>\engage-proof-tiktok.png` and verify via `read_file`.

---

## 2. YouTube Studio Comments (`https://studio.youtube.com/channel/<id>/comments/inbox`)

**Recommended reply length:** `<= 350` chars (`channel.yaml` → `reply_max_chars.youtube`).
**Scope:** Published comments on the channel's own YouTube Shorts / Videos.

### Step-by-Step Flow
1. Open YouTube Studio Comments Inbox in `Profile 4`:
   ```powershell
   python d:\video-ai\shared\engage_manager.py open-inbox --channel "<channel>" --platform youtube
   ```
2. Attach & pin the tab (`tab` → `--pin-tab tab <tab_id>`), `wait 3500`, then `snapshot -i`.
3. **Channel Identity Check**:
   - Confirm the left sidebar / channel header displays `Taiwan Chinese Lab`. If a different Google/YouTube channel is active, click avatar → **Chuyển đổi tài khoản** (`Switch account`) → select `Taiwan Chinese Lab`.
4. **Verify Default Inbox Filter**:
   - Confirm tab is **Bình luận** (`Comments`) → **Đã xuất bản** (`Published`) and filter chip **`Tôi chưa phản hồi`** (`I haven't responded`) is active.
   - **DO NOT** bulk-approve items inside `Đang chờ xem xét` (`Held for review`) — if held comments exist, inspect and mention them in the report for the owner without auto-approving spam.
   - If *"Không tìm thấy bình luận nào"* (`No comments found`), capture `engage-proof-youtube.png`, note `"0 bình luận mới chưa phản hồi"`, and proceed cleanly to the next platform.
5. **Inspect Comments (up to `allowed_replies_this_run`)**:
   - Read each comment thread card: commenter handle/name, exact comment text, right-hand video title & link, and any existing replies.
   - Run `engage_manager.py validate-reply` before taking action!
6. **Execute Validated Actions**:
   - **Like & Creator Heart**:
     - Click **Thích** (`Like` thumbs-up) and/or **Tặng trái tim** (`Heart` — creator heart icon) when `auto_like_viewer_comments: true`.
   - **Reply**:
     1. Click **`Phản hồi`** (`Reply`) under the comment.
     2. Re-snapshot (`snapshot -i`) to locate the comment reply `textbox` and submit **`Phản hồi`** button.
     3. Click textbox → `keyboard inserttext "<validated reply>"` → `wait 500` → click **`Phản hồi`** (`Reply`).
     4. Wait `4000–6000` ms and verify the reply posts cleanly.
   - **Pin (Tier 2 Candidate & `pin_allowed: true`)**:
     1. Click the three-dot **`Thao tác khác`** (`Action menu`) on the comment row.
     2. Click **`Ghim`** (`Pin`).
     3. In the confirmation dialog (*"Ghim bình luận này?"*), click **`Ghim`** (`Pin`) — **WARNING**: if the dialog warns *"Thao tác này sẽ thay thế bình luận bạn đã ghim trước đó"* (`This will replace your previously pinned comment`), click **`Hủy`** (`Cancel`) to respect `max_pins_per_video: 1`!
   - Call `engage_manager.py log-engage` immediately after each comment.
7. Capture `<PROOF_DIR>\engage-proof-youtube.png` and verify via `read_file`.

---

## 3. Facebook Comments (Professional Dashboard Comments Manager OR Fanpage Meta Business Suite)

**Recommended reply length:** `<= 400` chars (`channel.yaml` → `reply_max_chars.facebook`).
**URL Selection (from `channel.yaml -> platforms.facebook.comments_url`)**:
- **Professional / Creator Facebook Profile** (e.g., `Taiwan Chinese Lab`): `https://www.facebook.com/professional_dashboard/engagement/comments_manager/` (*"Công cụ quản lý bình luận"* — dedicated inbox with **`Bạn chưa phản hồi`** filter, verified live!). Fallback: `https://www.facebook.com/notifications`.
- **Facebook Page (Fanpage)**: `https://business.facebook.com/latest/inbox/all` → tab **Bình luận trên Facebook** (`Facebook Comments`).

### Step-by-Step Flow
1. Open Facebook comments/notifications in `Profile 4`:
   ```powershell
   python d:\video-ai\shared\engage_manager.py open-inbox --channel "<channel>" --platform facebook
   ```
2. Attach & pin the tab (`tab` → `--pin-tab tab <tab_id>`), `wait 4000`, then `snapshot -i`.
3. **Identity & Own-Post Ownership Check (CRITICAL on Facebook!)**:
   - Confirm logged-in profile/page matches `Taiwan Chinese Lab`.
   - **On `facebook.com/notifications`**:
     - Filter to **Chưa đọc** (`Unread`) or scan recent notifications specifically saying *"<Tên> đã bình luận về thước phim/bài viết của bạn"* (*"commented on your reel/post"*).
     - **NEVER** click into notifications about other people's posts, groups you didn't author, or suggested pages!
     - Click a matching comment notification (or open a recent Reel from your own profile `https://www.facebook.com/me` → **Reels**).
     - Once the Reel/post dialog opens, double-check the post author header reads **`Taiwan Chinese Lab`** before touching any comment!
   - **On Meta Business Suite (`business.facebook.com/latest/inbox/all`)**:
     - Confirm the selected Page is `Taiwan Chinese Lab`.
     - Click the **Facebook** comments tab (`Bình luận trên Facebook`) and filter to **Chưa đọc / Chưa trả lời** (`Unread / Unreplied`).
4. **Inspect Unreplied Comments (up to `allowed_replies_this_run`)**:
   - Read the comment author, exact comment text, owning Reel/post caption, and check whether `Taiwan Chinese Lab` already replied underneath that comment.
   - Run `engage_manager.py validate-reply` before interacting!
5. **Execute Validated Actions**:
   - **Like / Love**: Click **`Thích`** (`Like`) under the viewer's comment (or hover/select **`Yêu thích`** if cleanly accessible) when `auto_like_viewer_comments: true` and not yet liked.
   - **Reply**:
     1. Click **`Phản hồi`** (`Reply`) directly under that viewer's comment.
     2. Re-snapshot (`snapshot -i`) to locate the active reply `textbox` (Facebook often pre-fills the commenter's `@Name` mention chip — do NOT press `Control+a` + `Backspace` or you may wipe the tag; simply click at the end and use `keyboard inserttext` with a leading space if a mention tag is already present!).
     3. Insert `<validated reply>` via `keyboard inserttext`, wait `500` ms, then press `Enter` (or click the **Bình luận / Gửi** icon button).
     4. Wait `4500–7000` ms and re-snapshot to confirm the reply appeared underneath the comment thread.
   - **Pin (Tier 2 Candidate & `pin_allowed: true`)**:
     - Click the `...` menu (`Ẩn hoặc báo cáo` / `More options`) next to the comment → click **`Ghim bình luận`** (`Pin comment`) if shown and no comment is pinned on that Reel/post yet.
   - Call `engage_manager.py log-engage` immediately after each comment.
6. If there are no new unreplied comments on any recent posts/notifications, capture `<PROOF_DIR>\engage-proof-facebook.png`, note `"0 bình luận mới chưa trả lời"`, and finish cleanly.
7. Capture `<PROOF_DIR>\engage-proof-facebook.png` and verify via `read_file`.
