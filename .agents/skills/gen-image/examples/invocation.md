# Ví dụ gọi `/gen-image`

Người dùng chỉ cần nhập tối giản **tên trường + hệ học + kỳ học** — AI Agent sẽ tự động tra cứu nguồn chính thức `.edu.tw`, đối chiếu số liệu, tải logo thật của trường, xuất poster `2× Retina` chuẩn nhận diện **Taiwan Chinese Lab** và kiểm định QA trước khi bàn giao.

## 1. Hệ 1+4 (1 năm tiếng Trung + 4 năm cử nhân)

```text
/gen-image STUST, Hệ 1+4, Kỳ thu - Kỳ xuân 2027
```

```text
/gen-image Đại học Khoa học Kỹ thuật Côn Sơn (KSU), Hệ 1+4, Kỳ thu 2027
```

## 2. Hệ Cử nhân / Thạc sĩ chính quy

```text
/gen-image Đại học Quốc lập Thành Công (NCKU), Hệ Thạc sĩ, Kỳ thu 2027
```

```text
/gen-image NTUST, Hệ Cử nhân, Kỳ thu 2027
```

## 3. Hệ INTENSE / Chuyên ban Quốc tế & Tùy chỉnh chân trang

```text
/gen-image --contact "Inbox @taiwanchineselab · Tư vấn hồ sơ miễn phí" "Đại học Phùng Giáp (FCU), Hệ INTENSE, Kỳ thu 2027"
```

## 4. Xuất theo tỷ lệ riêng cho Facebook / Instagram (`4:5`)

```text
/gen-image --aspect 4:5 "Đại học Sư phạm Quốc lập Đài Loan (NTNU), Hệ Ngôn ngữ MTC, 2027"
```

## 5. Ngôn ngữ tự nhiên (không cần gõ slash command)

```text
Tạo poster tuyển sinh Đại học Quốc lập Trung Ương (NCU) hệ Thạc sĩ kỳ thu 2027 cho Taiwan Chinese Lab
```
