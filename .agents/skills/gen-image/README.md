# `/gen-image` — Tạo Poster Tuyển Sinh & Infographic Chuẩn Taiwan Chinese Lab

Skill tự hành giúp tạo **poster thông báo tuyển sinh đại học Đài Loan độ phân giải cao (`2× Retina`, `>= 2400px`)** cho kênh **Taiwan Chinese Lab (`台灣中文研究室`)** chỉ từ đầu vào tối giản: **tên trường + hệ học + kỳ học**.

## Cách dùng nhanh

```text
/gen-image STUST, Hệ 1+4, Kỳ thu - Kỳ xuân 2027
/gen-image Đại học Quốc lập Thành Công (NCKU), hệ Thạc sĩ, Kỳ thu 2027
/gen-image --contact "Inbox Taiwan Chinese Lab để nhận tư vấn miễn phí" "NTUST, Hệ Cử nhân, Kỳ thu 2027"
```

## Quy trình tự động 5 bước

1. **Khởi tạo dự án (`scaffold`)**: Tự nhận diện thông tin trường từ 30+ preset đại học Đài Loan (`shared/taiwan_uni_explorer/resources/taiwan_data.json`), dựng cấu trúc thư mục `contents/posters/<project-slug>/`.
2. **Tra cứu & đối chiếu số liệu thật**: Tự tìm thông báo tuyển sinh (`招生簡章`), biểu học phí (`學雜費`), học bổng, KTX, tạp phí và lịch tuyển sinh chính thức từ website `.edu.tw` của trường, lưu đầy đủ URL kiểm chứng trong `source-notes.md` và tải logo vector/PNG chính thức vào `sources/images/<ACRONYM>/`.
3. **Biên tập dữ liệu có cấu trúc (`edit/poster-data.json`)**: Tự động kiểm tra **100% chữ Phồn thể (`繁體中文`)**, chống placeholder và định dạng nổi bật từ khóa.
4. **Render 2× Retina tự căn chiều cao (`shared/taiwan_uni_poster`)**: Biên dịch ra `edit/poster.html` đồng bộ nhận diện Taiwan Chinese Lab (`#FCF6EA`, `#224E3B`, `#587D5B`, `#D9621C`, `#ED9B4C`), tự đo tọa độ DOM bằng Electron runtime của `seek2mp4` để không bao giờ tràn chữ hay đè dải đồi đáy, xuất `exports/<project-slug>-taiwan-chinese-lab.png`.
5. **Kiểm định QA tự động + kiểm tra trực quan (`qualify.py` + `read_file`)**: Chốt `PASS` về độ sắc nét, bố cục, dấu tiếng Việt, chữ Phồn thể và tính chính xác dữ liệu.
