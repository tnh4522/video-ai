---
description: Tự động commit và push lên GitHub sau mỗi lần AI Agent chỉnh sửa file trong workspace.
---

# Auto Commit & Push Rule

Mỗi khi bạn (AI Agent) thực hiện bất kỳ thay đổi nào đối với các file được theo dõi trong repository `d:\video-ai` (tạo mới, chỉnh sửa, xóa file code, tài liệu, cấu hình, skill, template, v.v.):

1. **Kiểm tra trạng thái Git**: Chạy `git status` để xác nhận các file thay đổi (lưu ý `contents/` đã được bỏ qua trong `.gitignore`).
2. **Stage & Commit**: Chạy `git add .` và `git commit -m "<mô tả ngắn gọn, rõ ràng thay đổi>"`.
3. **Push lên remote**: Chạy `git push` để đẩy commit lên nhánh `main` trên `origin` (`https://github.com/tnh4522/video-ai.git`).
4. **Không bỏ qua bước này**: Trừ khi người dùng yêu cầu rõ ràng không commit/push, luôn hoàn tất `git commit` và `git push` trước khi kết thúc lượt trả lời.
