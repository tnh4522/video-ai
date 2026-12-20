# Quản Lý Kênh Đa Nền Tảng (`d:\video-ai\channel\`)

Mỗi thư mục con trong `channel/<channel-slug>/` là hồ sơ độc lập của một kênh thương hiệu (ví dụ `taiwan-chinese-lab/`), được dùng trực tiếp bởi skill **`auto-publish-video`** và module [`shared/channel_manager.py`](../shared/channel_manager.py).

## Cấu trúc mỗi kênh

```text
channel/<channel-slug>/
├── channel.yaml        # Định hướng nội dung, series, giọng điệu, tên/handle kênh trên YT/TT/FB
├── publish-log.json    # Lịch sử đăng & lên lịch (máy đọc, chống đăng trùng)
├── publish-log.md      # Bảng Markdown theo dõi lịch sử đăng bài
└── (Logo / Banner...)  # Tài nguyên thương hiệu kênh
```

> **Lưu ý bảo mật:** Tuyệt đối **không** ghi mật khẩu, cookie phiên trình duyệt hay API token vào `channel.yaml`. Phiên đăng nhập được giữ trực tiếp trên trình duyệt khi chạy `browser` subagent.

## Khởi tạo kênh mới nhanh

```powershell
python d:\video-ai\shared\channel_manager.py init-channel --name "Kênh XYZ" --niche "Giải thích công nghệ & AI" --platforms youtube,tiktok,facebook
```

Sau khi tạo xong, mở `channel/kenh-xyz/channel.yaml` để bổ sung `handle`, `page_name_check`, `series` và `hashtag_pools`.

## Các lệnh tra cứu hữu ích

```powershell
# Liệt kê toàn bộ kênh đã cấu hình
python d:\video-ai\shared\channel_manager.py list

# Kiểm tra lịch sử video cũ, gợi ý series và kiểm tra khung giờ lên lịch
python d:\video-ai\shared\channel_manager.py audit --channel "Taiwan Chinese Lab" --schedule-at "2026-12-25 18:00"
```
