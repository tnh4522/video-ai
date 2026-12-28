# Examples — `/auto-engage-channel` (`agent-browser` + Chrome)

## 1. Prompt mặc định tương tác trọn gói cả 3 nền tảng

```text
Đi tương tác bình luận trên kênh Taiwan Chinese Lab
```

**Luồng Agent tự động thực hiện:**
1. Chạy `python d:\video-ai\shared\engage_manager.py audit --channel "Taiwan Chinese Lab"` để lấy cấu hình `brand_voice`, hạn mức còn lại trong ngày, danh sách khóa chống trùng lặp (`engage-log.json`) và URL hộp thư bình luận của TikTok, YouTube, Facebook.
2. Khởi chạy 1 phiên daemon `engage_manager.py keep-session --channel "Taiwan Chinese Lab"` (`IsDaemon: true`) kết nối vào Chrome thật `Profile 4` (`Taiwan Chinese Lab`).
3. Lần lượt mở hộp thư bình luận của **TikTok Studio**, **YouTube Studio**, và **Facebook** (`open-inbox`), xác minh đúng tài khoản `Taiwan Chinese Lab`.
4. Đọc các bình luận chưa trả lời trên video của chính kênh, phân loại theo 4 nhóm, và kiểm duyệt từng phản hồi qua `engage_manager.py validate-reply` (đảm bảo 100% chữ Phồn thể `繁體中文`, đúng giới hạn ký tự, không trùng lặp, không tự trả lời nội dung nhạy cảm/spam).
5. Tự động thả tim, gửi phản hồi cá nhân hóa (và ghim 1 bình luận xuất sắc nếu video chưa ghim) với nhịp giãn cách `3–8s`, chụp ảnh xác nhận vào `contents/_engage-proofs/taiwan-chinese-lab/<YYYY-MM-DD>/`.
6. Đóng phiên `agent-browser` (không tắt Chrome thật), dừng daemon `keep-session`, ghi đầy đủ vào `channel/taiwan-chinese-lab/engage-log.json` & `engage-log.md`, và báo cáo tổng kết (nêu nổi bật các bình luận nhạy cảm cần chủ kênh duyệt nếu có).

---

## 2. Prompt chỉ định nền tảng & giới hạn số bình luận

```text
Kiểm tra và trả lời bình luận trên TikTok và YouTube cho kênh Taiwan Chinese Lab, tối đa 5 bình luận mỗi nền tảng
```

Agent gọi:

```powershell
python d:\video-ai\shared\engage_manager.py audit `
  --channel "Taiwan Chinese Lab" `
  --platforms "tiktok,youtube" `
  --max-per-platform 5
```

Sau đó chỉ mở tab TikTok Studio Comments và YouTube Studio Comments, xử lý tối đa 5 bình luận/nền tảng và ghi log đầy đủ.

---

## 3. Prompt chỉ quét & soạn nháp duyệt trước (Dry-run / Review-first)

```text
Quét các bình luận mới trên Facebook của Taiwan Chinese Lab và soạn nháp câu trả lời cho tôi duyệt trước, chưa gửi vội
```

Agent mở hộp thư Facebook, đọc các bình luận chưa trả lời trên video của kênh, chạy `validate-reply` cho từng câu trả lời nháp để kiểm tra Phồn thể & quy chuẩn, sau đó trình bày bảng đề xuất chờ người dùng xác nhận thay vì bấm gửi.

---

## 4. Kiểm tra nhanh trạng thái Chrome & bộ kiểm duyệt phản hồi

```powershell
# Kiểm tra Chrome Remote Debugging cho phiên tương tác
python d:\video-ai\shared\engage_manager.py browser-status --channel "Taiwan Chinese Lab"

# Khởi tạo file nhật ký engage-log.json / engage-log.md cho kênh
python d:\video-ai\shared\engage_manager.py init-log --channel "Taiwan Chinese Lab"

# Kiểm thử 1 câu trả lời trước khi gửi
python d:\video-ai\shared\engage_manager.py validate-reply `
  --channel "Taiwan Chinese Lab" `
  --platform tiktok `
  --video-title "Đi Cửa Hàng Tiện Lợi Ở Đài Loan" `
  --author "@hocvien_tw" `
  --comment "Cảm ơn ad nhiều nha, xem xong nhớ ngay từ 載具!" `
  --reply "Không có chi nè! Ra 7-11 cứ quét 載具 (zǎijù) là siêu tiện luôn, chúc bạn học vui nhé 🇹🇼"
```
