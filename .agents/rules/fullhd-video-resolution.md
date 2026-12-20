---
description: Quy định bắt buộc tất cả video sản xuất trong workspace phải đạt độ phân giải từ FullHD (1080p) trở lên.
---

# FullHD+ Video Production Rule

Mọi video được tạo, xuất bản hoặc bàn giao trong workspace `d:\video-ai` (áp dụng cho `/gen-video`, `taiwan-uni-explorer` và mọi công cụ dựng video như Playwright + FFmpeg, HyperFrames, Remotion, ManimGL, Blender) **bắt buộc phải đạt định dạng từ FullHD (`1080p`) trở lên**.

## 1. Ngưỡng độ phân giải tối thiểu bắt buộc

| Tỷ lệ khung hình (`--aspect`) | FullHD tối thiểu (mặc định) | Các mức cao hơn cho phép (`2K` / `4K`) |
|---|---|---|
| **`9:16`** (Shorts / Reels / TikTok) | **`1080×1920`** | `1440×2560` (`2K`), `2160×3840` (`4K`) |
| **`16:9`** (YouTube / Facebook) | **`1920×1080`** | `2560×1440` (`2K`), `3840×2160` (`4K`) |
| **`1:1`** (Vuông) | **`1080×1080`** | `1440×1440`, `1920×1920` |
| **Tỷ lệ khác** (ví dụ `4:5`) | Cạnh ngắn **`>= 1080px`** (kích thước chẵn chia hết cho `2`) | Scale giữ nguyên tỷ lệ |

- **Tuyệt đối cấm** xuất bản video cuối trong `exports/` ở `720p` (`720×1280`, `1280×720`), `540×960`, `480p` hoặc bất kỳ độ phân giải nào có `min(width, height) < 1080`.
- Ảnh bìa (`exports/<project-slug>-cover.jpg`) phải khớp đúng kích thước FullHD+ của video tương ứng.

## 2. Quy tắc tham số `--quality`, Preview & Tài nguyên nguồn

- Cờ `--quality draft` chỉ được dùng để chọn preset nén nhanh hơn (`veryfast`) hoặc tạo khung kiểm tra nhỏ trong `edit/_preview_checks/`; **không bao giờ** hạ độ phân giải video xuất cuối cùng (`exports/*.mp4`) xuống dưới FullHD.
- Khi dùng clip AI tạo sinh (Veo / Gemini Omni) hoặc video/ảnh stock B-roll làm cảnh nền, luôn yêu cầu định dạng **`1080p` trở lên** (hoặc dùng đồ họa HTML5 Canvas/SVG chuẩn FullHD+), tránh đưa footage `720p` mờ/vỡ hạt vào bản master.

## 3. Cổng kiểm định QA (`FAIL` bắt buộc)

- Trong Phase 7 (`edit/qualify.py` & `qa-report.md`), mọi video xuất ra có kích thước thấp hơn ngưỡng FullHD của tỷ lệ khung hình tương ứng đều phải đánh giá **`FAIL`**, bắt buộc chỉnh cấu hình render và xuất lại đạt từ FullHD trở lên trước khi bàn giao.
