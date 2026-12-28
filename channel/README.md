# Quản Lý Hồ Sơ Kênh (`channel/`)

Mỗi kênh nội dung có một thư mục con riêng theo định dạng `channel/<channel-slug>/`:

```text
channel/
├── README.md
├── _template/
│   └── channel.yaml             # Mẫu chuẩn khi tạo kênh mới
└── taiwan-chinese-lab/
    ├── channel.yaml             # Cấu hình thương hiệu, Chrome profile (agent-browser), series, nền tảng & tương tác
    ├── publish-log.json         # Lịch sử đăng / lên lịch tự động (JSON)
    ├── publish-log.md           # Bảng lịch sử đăng bài dễ đọc (Markdown)
    ├── engage-log.json          # Nhật ký tương tác bình luận cộng đồng (JSON)
    ├── engage-log.md            # Bảng nhật ký tương tác & mục bình luận cần duyệt (Markdown)
    ├── Taiwan Chinese Lab Logo.png
    └── Taiwan Chinese Learning Banner.png
```

## Tạo kênh mới

```powershell
python d:\video-ai\shared\channel_manager.py init-channel `
  --name "Tên Kênh Mới" `
  --niche "Mô tả chủ đề chính" `
  --platforms "tiktok,youtube,facebook" `
  --chrome-gaia-name "Tên Profile Chrome"
```

## Thiết lập Chrome 1 lần duy nhất cho `agent-browser --auto-connect`

Để AI Agent sử dụng trực tiếp phiên đăng nhập có sẵn trên trình duyệt Google Chrome thật của máy tính (không cần đăng nhập lại TikTok / YouTube / Facebook):

1. Mở trang cấu hình Remote Debugging trong đúng profile Chrome của kênh bằng lệnh:
   ```powershell
   python d:\video-ai\shared\channel_manager.py setup-chrome --channel "Taiwan Chinese Lab"
   ```
2. Trên trang `chrome://inspect/#remote-debugging`, tích bật **Allow remote debugging for this browser instance** (chỉ cần bật 1 lần).
3. Kiểm tra lại trạng thái sẵn sàng:
   ```powershell
   python d:\video-ai\shared\channel_manager.py browser-status --channel "Taiwan Chinese Lab"
   python d:\video-ai\shared\engage_manager.py browser-status --channel "Taiwan Chinese Lab"
   ```

> **Bảo mật:** Tuyệt đối **không** lưu mật khẩu, cookie, session token hay API key trong `channel.yaml` hoặc bất kỳ file nào trong `channel/`.
