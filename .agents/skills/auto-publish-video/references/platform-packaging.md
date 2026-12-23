# Platform Packaging & Content Control Guide

Before running `channel_manager.py prepare-upload` or opening Chrome, write **`exports/publish-pack.json`** inside the project directory so every platform receives tailored, policy-safe metadata aligned with `channel/<slug>/channel.yaml`.

## `exports/publish-pack.json` Schema

```json
{
  "channel_id": "taiwan-chinese-lab",
  "project_slug": "example-video",
  "series_slug": "tieng-trung-giao-tiep-moi-ngay",
  "target_schedule_iso": "2026-12-21T18:00:00+07:00",
  "aspect": "9:16",
  "tiktok": {
    "caption": "Sang Đài Loan mà chỉ nói 謝謝 thì hơi cứng 😅 Lưu ngay 5 cách cảm ơn chuẩn người bản xứ!",
    "hashtags": "#TaiwanChineseLab #TiengTrungPhonThe #HocTiengTrungDaiLoan #CuocSongDaiLoan",
    "ai_generated_label": false,
    "allow_comments": true,
    "allow_duet": true,
    "allow_stitch": true
  },
  "youtube": {
    "title": "5 cách nói cảm ơn tự nhiên ở Đài Loan (ngoài 謝謝)",
    "description": "Người Đài Loan không chỉ nói 謝謝! Học ngay 5 cách nói cảm ơn tự nhiên theo từng tình huống thực tế...\n\nTheo dõi Taiwan Chinese Lab để học tiếng Trung Đài Loan chuẩn bản xứ mỗi ngày!\n\n#Shorts #TaiwanChineseLab #TiengTrungPhonThe #HocTiengTrungDaiLoan",
    "tags": ["tiếng Trung phồn thể", "tiếng Trung Đài Loan", "Taiwan Chinese Lab", "học tiếng Trung giao tiếp"],
    "playlist": "Tiếng Trung giao tiếp mỗi ngày",
    "made_for_kids": false,
    "altered_content_disclosure": false
  },
  "facebook": {
    "caption": "Bạn hay dùng câu nào nhất để cảm ơn bằng tiếng Trung? 🇹🇼\n\nNgoài 謝謝, người Đài Loan còn có 5 cách nói cực tự nhiên tùy hoàn cảnh từ bạn bè đến công sở. Lưu lại để dùng ngay nhé!\n\nBình luận bên dưới câu bạn thấy dễ nhớ nhất 👇",
    "hashtags": "#TaiwanChineseLab #TiengTrungPhonThe #HocTiengTrungDaiLoan #DuHocDaiLoan",
    "playlist": "Tiếng Trung giao tiếp mỗi ngày",
    "auto_create_playlist": true,
    "upload_cover": true
  }
}
```

---

## Per-Platform Copy Rules

### 1. TikTok (`9:16`)
- **Caption**: Punchy, conversational Vietnamese hook (`80–220` chars) prompting saves or comments (*"Lưu ngay..."*, *"Đừng nhầm..."*).
- **Hashtags**: `3–5` focused tags from `channel.yaml` (`hashtag_pools`: 1 brand tag + 2–4 niche/topic tags). Avoid generic spam tags.
- **Total length**: Ideal `< 300` chars (hard limit `2200`) so caption doesn't cover lower subtitles on mobile.

### 2. YouTube Shorts (`9:16`, `<= 180s`)
- **Title**: `45–70` chars (hard limit `100`). Lead with a concrete benefit, number, university acronym, or Traditional Chinese keyword.
- **Description**: 2–3 concise lines with searchable Vietnamese + Traditional Chinese terms, neutral CTA, and `#Shorts` + `3–4` focused hashtags.
- **Playlist**: Match `series_slug` via `platforms.youtube.playlist_map` in `channel.yaml`.
- **Tags**: `5–10` search phrases (`<= 500` chars total).

### 3. Facebook Reels (`9:16`, `3–90s`)
- **Caption**: Warm, community-oriented Vietnamese tone (2–4 short paragraphs) ending with an easy comment prompt.
- **Hashtags**: `3–5` relevant tags at the end.
- **Cover Thumbnail (Mandatory)**: Always upload `exports/<project-slug>-cover.jpg` via **Chọn ảnh bìa** → **Tải lên** (using a safe ID/dot-free CSS selector on Windows) so the Reels grid looks cohesive.
- **Playlist (Mandatory, Auto-Create if Missing)**: Map `series_slug` via `platforms.facebook.playlist_map` in `channel.yaml` (fallback to the series display name). On Step 2 (**Thêm vào danh sách phát**), select the matching playlist; if it does not exist yet, create it immediately and assign the video to it before scheduling.

---

## Pre-Upload Checklist

Verify ALL items before opening Chrome:
- [ ] `qa-report.md` = **`PASS`** and `contents/video-list.json` synced.
- [ ] Resolution `>= 1080×1920` (FullHD+) for `9:16` (or `>= 1920×1080` for `16:9`).
- [ ] Zero cross-platform mentions inside video narration, visuals, or metadata.
- [ ] **100% Traditional Chinese (`繁體中文`)** for `taiwan-chinese-lab` (zero Simplified Chinese characters).
- [ ] Honest, fact-checked claims (no fabricated stats, rankings, or guaranteed scholarship/visa claims).
- [ ] Schedule window checked via `channel_manager.py audit --schedule-at ...`.
