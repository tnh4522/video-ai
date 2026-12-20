# Ví Dụ Gọi Skill `auto-publish-video`

Bạn có thể gọi bằng **ngôn ngữ tự nhiên tiếng Việt** hoặc bằng lệnh **`/auto-publish-video`**.

---

## 1. Tự động lên ý tưởng mới + Sản xuất + Lên lịch đa nền tảng (Mặc định)

```text
Sản xuất video và đăng lên kênh Taiwan Chinese Lab nền tảng Facebook, TikTok, YouTube vào 18h ngày 25/12/2026
```

Agent sẽ tự động:
1. Kiểm tra `channel/taiwan-chinese-lab/channel.yaml`, `contents/video-list.json` và `publish-log.json`.
2. Chọn 1 chủ đề mới chưa từng làm (khớp series của thứ 6 hoặc còn thiếu trong lịch kênh).
3. Sản xuất video `9:16` FullHD+ (`>= 1080×1920`) kèm ảnh bìa, chạy QA đến khi `PASS`.
4. Tạo metadata riêng (Title, Caption, Hashtag, Playlist) cho YouTube Shorts, TikTok, Facebook Reels.
5. Lần lượt mở trình duyệt tải lên và lên lịch đúng `18:00 25/12/2026 (UTC+7)` trên từng nền tảng (tự lưu Draft/Private nếu nền tảng không hỗ trợ hẹn giờ).
6. Ghi nhận kết quả vào `channel/taiwan-chinese-lab/publish-log.md`.

---

## 2. Chỉ định rõ chủ đề hoặc series cụ thể

```text
Sản xuất video về "5 cách gọi đồ ăn vặt chợ đêm Đài Loan" và đăng lên kênh Taiwan Chinese Lab nền tảng Facebook, TikTok, YouTube vào 19h30 ngày mai
```

```text
/auto-publish-video --series "Đại học Đài Loan" Sản xuất video khám phá Đại học Quốc lập Thành Công (NCKU) và đăng lên kênh Taiwan Chinese Lab nền tảng YouTube, TikTok, Facebook vào 18h ngày 26/12/2026
```

---

## 3. Đăng video `PASS` đã có sẵn trong kho `contents/` (Không render lại)

```text
Lấy video có sẵn chưa đăng trong kho và lên lịch đăng lên kênh Taiwan Chinese Lab nền tảng YouTube, Facebook, TikTok vào 18h ngày 22/12/2026
```

```text
Đăng video goi-mon-o-cho-dem-dai-loan lên kênh Taiwan Chinese Lab nền tảng YouTube và Facebook vào 18h ngày 23/12/2026
```

---

## 4. Dùng cho một kênh mới (`XYZ`)

Khởi tạo hồ sơ kênh mới 1 lần (hoặc để Agent tự khởi tạo khi bạn gọi prompt):

```powershell
python d:\video-ai\shared\channel_manager.py init-channel --name "Tech Explained VN" --niche "Giải thích AI, phần mềm và công nghệ dễ hiểu" --platforms youtube,tiktok,facebook
```

Sau đó chỉ cần nhắn:

```text
Sản xuất video và đăng lên kênh Tech Explained VN nền tảng Facebook, TikTok, YouTube vào 18h ngày 27/12/2026
```
