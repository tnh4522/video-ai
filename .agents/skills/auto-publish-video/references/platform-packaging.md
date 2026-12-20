# Platform Packaging & Content Control Guide

Before opening any browser tab, generate `exports/publish-pack.json` inside the video project folder so every platform receives native-feeling metadata while respecting platform rules and channel brand voice.

## `exports/publish-pack.json` Schema

```json
{
  "channel_id": "taiwan-chinese-lab",
  "project_slug": "example-video",
  "series_slug": "tieng-trung-giao-tiep-moi-ngay",
  "target_schedule_iso": "2026-12-25T18:00:00+07:00",
  "aspect": "9:16",
  "youtube": {
    "title": "5 cách nói cảm ơn tự nhiên ở Đài Loan (ngoài 謝謝)",
    "description": "Người Đài Loan không chỉ nói 謝謝! Học ngay 5 cách nói cảm ơn tự nhiên theo từng tình huống thực tế...\n\n#Shorts #TaiwanChineseLab #TiengTrungPhonThe #HocTiengTrungDaiLoan",
    "tags": ["tiếng Trung phồn thể", "tiếng Trung Đài Loan", "Taiwan Chinese Lab", "học tiếng Trung giao tiếp"],
    "playlist": "Tiếng Trung giao tiếp mỗi ngày",
    "made_for_kids": false,
    "altered_content_disclosure": false
  },
  "tiktok": {
    "caption": "Sang Đài Loan mà chỉ nói 謝謝 thì hơi cứng 😅 Lưu ngay 5 cách cảm ơn chuẩn người bản xứ!",
    "hashtags": "#TaiwanChineseLab #TiengTrungPhonThe #HocTiengTrungDaiLoan #CuocSongDaiLoan",
    "ai_generated_label": false,
    "allow_comments": true,
    "allow_duet": true,
    "allow_stitch": true
  },
  "facebook": {
    "caption": "Bạn hay dùng câu nào nhất để cảm ơn bằng tiếng Trung? 🇹🇼\n\nNgoài 謝謝, người Đài Loan còn có 5 cách nói cực tự nhiên tùy hoàn cảnh từ bạn bè đến công sở. Lưu lại để dùng ngay nhé!\n\nBình luận bên dưới câu bạn thấy dễ nhớ nhất 👇",
    "hashtags": "#TaiwanChineseLab #TiengTrungPhonThe #HocTiengTrungDaiLoan #DuHocDaiLoan"
  }
}
```

---

## Per-Platform Formatting Rules

### 1. YouTube Shorts (`9:16`, `<= 180s`)
- **Title**: Aim for `45–70` characters (hard limit `100`). Lead with the concrete benefit, number, or searchable keyword (e.g., university name + acronym, Traditional Chinese phrase).
- **Description**:
  - 2–3 concise lines summarizing the video (include key Traditional Chinese words / university facts for search indexing).
  - Neutral CTA matching `channel.yaml` (`defaults.cta_neutral`).
  - End with `#Shorts` plus `3–4` focused hashtags from `channel.yaml` (`hashtag_pools`).
- **Playlist**: Map `series_slug` via `platforms.youtube.playlist_map` in `channel.yaml`.
- **Tags**: `5–10` Vietnamese + Traditional Chinese search phrases (`<= 500` chars total).

### 2. TikTok (`9:16`)
- **Caption**: Punchy, conversational hook (`80–220` chars) that triggers curiosity or saves ("Lưu ngay...", "Đừng nhầm..."). Avoid walls of text.
- **Hashtags**: Strictly `3–5` targeted hashtags (1 brand tag + 2–4 niche/topic tags). Avoid generic spam tags (`#fyp #xuhuong #viral` overload).
- **Length**: Combine `caption + " " + hashtags` cleanly within `<= 2200` characters (ideal `< 300` chars so it does not cover the lower visual area on mobile).

### 3. Facebook Reels (`9:16`, `3–90s`)
- **Caption**: Warm, community-oriented Vietnamese tone (2–4 short paragraphs) ending with an easy comment prompt (*"Bạn đang nhắm trường nào ở Đài Loan?"*, *"Bạn hay dùng câu nào nhất?"*).
- **Hashtags**: `3–5` relevant hashtags at the bottom.
- **Cover**: Upload `exports/<project-slug>-cover.jpg` as custom Reels thumbnail so the Page's Reels tab looks cohesive.

---

## Pre-Upload Content Control Checklist

Verify ALL items before calling `stage-upload`:
- [ ] **QA Verdict = `PASS`** in `qa-report.md` and `contents/video-list.json`.
- [ ] **Resolution >= FullHD** (`>= 1080×1920` for `9:16`, `>= 1920×1080` for `16:9`).
- [ ] **Zero Cross-Platform Mentions**: No "Follow TikTok" in YouTube copy, no "Subscribe YouTube" in Facebook/TikTok copy, and none inside the video script.
- [ ] **Channel Rules Honored**: For `taiwan-chinese-lab`, 100% Traditional Chinese (`繁體中文`) in title, description, captions, and hashtags (zero Simplified Chinese characters).
- [ ] **Honest Claims**: No guaranteed visa/scholarship/income promises or clickbait unsupported by `source-notes.md`.
- [ ] **Schedule Window Validated**: Checked against `channel_manager.py audit --schedule-at ...` so fallback platforms (`draft_fallback` / `private_fallback`) are known ahead of time.
