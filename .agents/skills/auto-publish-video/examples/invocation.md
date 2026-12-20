# Examples — `/auto-publish-video` (`agent-browser` + Chrome)

## 1. Prompt tự động trọn gói mặc định (dùng nền tảng bật sẵn trong `channel.yaml`)

```text
Hãy đăng video lên kênh Taiwan Chinese Lab vào 18h ngày mai
```

**Luồng Agent tự động thực hiện:**
1. Chạy `python d:\video-ai\shared\channel_manager.py audit --channel "Taiwan Chinese Lab" --schedule-at "18h ngày mai"`.
2. Quét lịch sử cục bộ (`contents/video-list.json` + `channel/taiwan-chinese-lab/publish-log.json`), chọn series phù hợp theo lịch thứ và 1 chủ đề mới chưa từng làm.
3. Tự động sản xuất video `9:16` FullHD+ (`>= 1080×1920`) + ảnh bìa, chạy QA đến khi đạt `PASS`, đồng bộ `contents/video-list.md`.
4. Tạo `exports/publish-pack.json` và chạy `channel_manager.py prepare-upload`.
5. Mở TikTok Studio trong Chrome profile `Profile 4 (Taiwan Chinese Lab)` bằng `channel_manager.py open-tab --channel "Taiwan Chinese Lab" --platform tiktok`, kết nối bằng `agent-browser --session publish-taiwan-chinese-lab --auto-connect`, upload trực tiếp file MP4 cục bộ, điền caption/hashtag và lên lịch đúng `18:00` ngày mai (`UTC+7`).
6. Chụp ảnh xác nhận (`publish-proof-tiktok.png`), đóng phiên daemon `agent-browser` (không tắt Chrome thật), ghi nhật ký `channel/taiwan-chinese-lab/publish-log.md`.

---

## 2. Prompt đăng đa nền tảng (TikTok + Facebook + YouTube)

```text
Hãy sản xuất video mới và đăng lên kênh Taiwan Chinese Lab trên TikTok, Facebook và YouTube vào 18h ngày 25/12/2026
```

Agent tự động truyền `--platforms tiktok,facebook,youtube` cho bước `audit`, sản xuất 1 video master `9:16` FullHD+ CTA trung lập, sau đó lần lượt mở từng tab Upload/Studio trong Chrome `Profile 4` và lên lịch cho cả 3 nền tảng qua `agent-browser --auto-connect`.

---

## 3. Prompt đăng một video có sẵn đã đạt QA `PASS`

```text
Đăng video Gọi món ở chợ đêm Đài Loan có sẵn lên kênh Taiwan Chinese Lab (TikTok và YouTube) vào 20h tối nay
```

Agent bỏ qua bước sản xuất video mới, xác thực lại `PASS` + FullHD+ qua `prepare-upload`, tạo `exports/publish-pack.json` và tải lên hẹn lịch bằng `agent-browser`.

---

## 4. Thiết lập 1 lần Chrome Remote Debugging cho kênh

```powershell
python d:\video-ai\shared\channel_manager.py setup-chrome --channel "Taiwan Chinese Lab"
python d:\video-ai\shared\channel_manager.py browser-status --channel "Taiwan Chinese Lab"
```

---

## 5. Thêm kênh mới cho hệ thống

```powershell
python d:\video-ai\shared\channel_manager.py init-channel `
  --name "Kênh Công Nghệ AI" `
  --niche "Giải thích AI, tự động hóa và công cụ lập trình" `
  --platforms "tiktok,youtube,facebook" `
  --chrome-gaia-name "Henry HBM"
```
