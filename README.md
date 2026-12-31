# Video AI (`d:\video-ai`)

Hệ thống tự động hóa sản xuất video ngắn chuẩn **FullHD trở lên** (`>= 1080×1920` dọc / `>= 1920×1080` ngang MP4) từ chủ đề, văn bản hoặc URL bài viết thông qua **AI Agent Skill `/gen-video`**, kết hợp tổng hợp giọng đọc tiếng Việt offline chất lượng cao (`VieNeu-TTS`), dựng âm thanh/SFX 48 kHz theo kịch bản, và render đồ họa vector/HTML/Canvas/SVG bằng [`seek2mp4`](https://github.com/TongDucThanhNam/seek2mp4.git) (Direct NVENC/QuickSync/AMF GPU zero-copy & CPU fallback) + FFmpeg.

---

## Công cụ dựng video trên Windows x64

Từ thư mục gốc của dự án, nạp công cụ vào phiên PowerShell hiện tại bằng lệnh sau.

```powershell
. .\tools\video-env.ps1
```

| Khi cần | Công cụ trong dự án |
| --- | --- |
| Render trực tiếp HTML/Canvas/SVG (`window.seek(t)`) ra MP4 siêu tốc bằng GPU | `seek2mp4` ([TongDucThanhNam/seek2mp4](https://github.com/TongDucThanhNam/seek2mp4.git)) — Direct NVENC/QuickSync/AMF trên Windows (hoặc CPU backend đa nền tảng), thay thế hoàn toàn vòng lặp screenshot Playwright. |
| Dựng cảnh HTML có timeline, chuyển động chữ hoặc camera 3D | HyperFrames render HTML, GSAP điều khiển chuyển động và Three.js dựng cảnh 3D. |
| Dựng video từ component React | Remotion render composition theo frame. Có thể import `three` và `gsap` trực tiếp trong mã nguồn. |
| Minh họa toán học bằng Python | Chạy `manimgl` trong môi trường riêng dành cho ManimGL của 3Blue1Brown. |
| Dựng cảnh Blender với Codex | Chạy `blender` để mở bản portable có add-on MCP. Mở phiên Codex từ thư mục gốc dự án để nạp cấu hình trong `.codex/config.toml`. |
| Ghép âm thanh, mã hóa hoặc kiểm tra file xuất | Dùng `ffmpeg` và `ffprobe` trong PowerShell. |

Ví dụ lệnh render cho các cảnh đã soạn trong `contents/<project>/edit/` (thay `<project>`, tên composition và tên scene bằng giá trị thực tế).

```powershell
seek2mp4 render "contents/<project>/edit/timeline.html" -o "contents/<project>/exports/<project>.mp4" --width 1080 --height 1920 --fps 30 --duration 75 --audio "contents/<project>/assets/audio_master.wav"
hyperframes render "contents/<project>/edit" -o "contents/<project>/exports/<project>.mp4"
remotion render "contents/<project>/edit/index.jsx" MyComposition "contents/<project>/exports/<project>.mp4"
manimgl "contents/<project>/edit/scene.py" MyScene -w --video_dir "contents/<project>/exports"
```

Khi thiết lập trên máy khác, cần Node.js, npm, Python và Git. Đã kiểm tra với Node.js 26.12.1. Chạy `.\tools\install-video-tools.ps1` để cài các gói JavaScript từ lockfile, Python 3.12 riêng cho ManimGL và Blender MCP, cùng Blender và FFmpeg portable. Sau đó nạp `video-env.ps1` như trên.

## Cấu trúc thư mục

```text
d:\video-ai\
├── .agents\
│   ├── rules\
│   │   ├── auto-commit-push.md      # Rule tự động commit & push sau khi sửa code
│   │   └── fullhd-video-resolution.md # Rule bắt buộc mọi video xuất ra từ FullHD (1080p) trở lên
│   └── skills\
│       ├── auto-engage-channel\     # Skill tự động đọc, trả lời, thả tim & ghim bình luận trên kênh bằng agent-browser
│       ├── auto-publish-video\      # Skill tự động tạo & hẹn lịch đăng video lên Chrome thật bằng agent-browser
│       ├── gen-image\               # Skill /gen-image tạo poster tuyển sinh & infographic 2x Retina chuẩn Taiwan Chinese Lab
│       ├── gen-video\               # Skill chính /gen-video
│       │   ├── SKILL.md             # Hướng dẫn quy trình thực thi end-to-end
│       │   ├── README.md            # Tài liệu tóm tắt skill
│       │   ├── templates\           # Các template dựng video tự hành
│       │   └── examples\            # Ví dụ gọi lệnh
│       └── taiwan-uni-explorer\     # Skill khám phá đại học & du học Đài Loan
├── channel\                         # Hồ sơ kênh đa nền tảng, Chrome profile & nhật ký đăng bài
│   ├── _template\channel.yaml       # Mẫu cấu hình tạo kênh mới
│   └── taiwan-chinese-lab\          # channel.yaml, publish-log.json/md, engage-log.json/md, Logo, Banner
├── shared\                          # Module Python dùng chung cho tất cả dự án
│   ├── __init__.py
│   ├── README.md
│   ├── tts_vieneu.py                # Tích hợp VieNeu-TTS (48 kHz offline) + chuẩn hóa phát âm
│   ├── seek2mp4_renderer.py         # Cầu nối Python gọi seek2mp4 CLI & Electron runtime (video, preview, cover, poster)
│   ├── seek2mp4_snapshot.cjs        # Helper chụp ảnh tĩnh & đo bố cục DOM trên Electron runtime của seek2mp4
│   ├── taiwan_uni_explorer\         # Engine dùng chung cho creative/taiwan-uni-explorer (9:16 & 16:9)
│   ├── taiwan_uni_poster\           # Engine dùng chung cho /gen-image (poster tuyển sinh 2x Retina tự căn chiều cao)
│   ├── zh_tw_chalkboard\            # Engine dùng chung cho learning/zh-tw-chalkboard-lesson (9:16 & 16:9 FullHD+)
│   ├── series_catalog.py            # Tự động cập nhật danh sách video theo series
│   ├── agent_browser_chrome.py      # Cầu nối Chrome thật (--profile-directory + --auto-connect) cho agent-browser
│   ├── channel_manager.py           # Quản lý đa kênh, chống trùng ý tưởng, mở tab đúng profile & ghi publish-log
│   └── engage_manager.py            # Kiểm toán hạn mức, kiểm duyệt phản hồi (100% Phồn thể), mở hộp thư bình luận & ghi engage-log
├── contents\                        # (Gitignored) Thư mục chứa từng dự án video được sinh ra
│   ├── video-list.md                # Danh sách tổng hợp các video đã tạo theo series
│   ├── video-list.json              # Dữ liệu JSON đồng bộ tự động với video-list.md
│   └── [<series-slug>\]
│       └── <project-slug>\
│           ├── source-notes.md
│           ├── script.md
│           ├── storyboard.csv
│           ├── assets\
│           ├── edit\                # build_audio.py, timeline.html, render.py
│           ├── exports\             # <project-slug>.mp4 & <project-slug>-cover.jpg
│           └── qa-report.md
├── .gitignore                       # Bỏ qua contents/ khi đẩy lên Git
└── README.md
```

> **Lưu ý:** Thư mục `contents/` được cấu hình trong `.gitignore` để không tải các file media/video dung lượng lớn lên GitHub.

---

## Các Template hỗ trợ (`/gen-video`)

Mỗi template trong `.agents/skills/gen-video/templates/` đều tự hoàn chỉnh (narrative architecture, hệ tọa độ `1080×1920`, bảng màu, module đồ họa, pipeline âm thanh 48 kHz `build_audio.py`, timeline `timeline.html`, và quy trình render + QA 2 lượt `render.py`):

| Template | Mô tả | Đối tượng / Chủ đề phù hợp |
| :--- | :--- | :--- |
| `creative/free-style-sfx` | Đồ họa dark-navy & teal hiện đại, glassmorphic cards, flowchart/biểu đồ vector, kinetic typography, nhạc nền ambient & UI micro-SFX. | Công nghệ, AI, khoa học, chủ đề tổng quát *(mặc định)*. |
| `creative/heritage-explainer` | Phong cách văn hóa – lịch sử qua 4 thế giới màu (sông nước, sơn mài & than hồng, giấy dó & mực tàu, chàm đêm), thư pháp Hán–Nôm, ấn triện, nhạc cụ dân tộc (*đàn tranh*, *sáo trúc*, trống trận). | Lịch sử, văn hóa, văn học, từ nguyên. |
| `creative/geo-map-explainer` | Bản đồ địa lý 2.5D, diorama nhân vật, bản đồ vệ tinh/địa hình kết hợp flashback cổ điển (CRT scanline + odometer năm), mã hóa màu `#E5771B` vs `#389DE6`. | Địa lý, hàng không, địa chính trị, lịch sử thế giới. |
| `creative/map-anthem-30s` | Showcase bản đồ 3D điêu khắc trắng (`~32–40s`) theo nhạc pop-folk (`lyria-3.5` hoặc fallback `122 BPM`), icon lục giác, ghim vị trí, lá cờ 3D, lời bài hát đồng bộ nhịp. | Giới thiệu địa danh / quốc gia trong 30 giây. |
| `creative/taiwan-uni-explorer` | Bảng phấn tạp chí du học Đài Loan đa khung hình (`9:16` & `16:9` FullHD+) dùng engine `shared/taiwan_uni_explorer`, tự tổng hợp chi tiết học bổng theo từng hệ, ngành học, kỳ Thu/Xuân, ngôn ngữ giảng (Tiếng Trung/EMI) & lịch tuyển sinh hiện tại/sắp tới qua **11 bố cục** (`scholarship_tiers`, `admissions_board`, `cost_chart`...), bản đồ định vị Đài Loan thông minh & ảnh thực tế từng ngành. | Khám phá, so sánh đại học & du học Đài Loan. |
| `learning/zh-tw-vocab-quiz` | Flashcard đố vui 3 giây (`~37.5s` / 5 từ) cho **Tiếng Trung Phồn thể (`繁體中文` / TOCFL)**, gợi ý chữ, Pinyin, âm Hán Việt, ví dụ song ngữ, phát âm `VieNeu-TTS` + 2× `zh-TW`. | Học từ vựng tiếng Trung Phồn thể. |
| `learning/zh-tw-chalkboard-lesson` | Bảng xanh lớp học đa khung hình (`9:16` & `16:9` FullHD+) dùng engine `shared/zh_tw_chalkboard`, **100% ngữ cảnh Đài Loan (`台灣華語`)**, phấn 5 màu, 21 doodle vẽ phấn, viết chữ Hán từng nét (`hanzi-writer` + `DFKai-SB`), shadowing 2 tốc độ, hội thoại tình huống. | Học giao tiếp tiếng Trung Đài Loan. |

---

## Cách sử dụng `/gen-video`

```text
/gen-video [--template <template-name>] [--series "<series-name>"] [--duration <sec>] [--speed <mult>] [--language <lang>] <chủ đề, văn bản hoặc URL>
```

### Ví dụ

```text
/gen-video --template creative/free-style-sfx --duration 60 "Giải thích cơ chế RAG trong AI tạo sinh"
/gen-video --template creative/heritage-explainer --series "Giải mã lịch sử Việt" --duration 90 --speed 1.05 "Vì sao Nam quốc sơn hà được gọi là bản Tuyên ngôn độc lập đầu tiên?"
/gen-video --template learning/zh-tw-vocab-quiz --series "Từ vựng TOCFL mỗi ngày" "5 từ vựng tiếng Trung phồn thể chủ đề Quản lý hợp đồng công sở"
/gen-video --template learning/zh-tw-chalkboard-lesson --series "Tiếng Trung giao tiếp mỗi ngày" --duration 135 "5 cách nói cảm ơn tự nhiên ở Đài Loan ngoài 謝謝"
```

---

## Tạo Poster Tuyển Sinh Tự Động (`/gen-image`)

Skill [`.agents/skills/gen-image/SKILL.md`](.agents/skills/gen-image/SKILL.md) kết hợp với engine [`shared/taiwan_uni_poster/`](shared/taiwan_uni_poster/) giúp tạo poster thông báo tuyển sinh đại học Đài Loan chuẩn nhận diện **Taiwan Chinese Lab** (`2× Retina`, `>= 2400px`) chỉ từ **tên trường + hệ học + kỳ học**:

```text
/gen-image STUST, Hệ 1+4, Kỳ thu - Kỳ xuân 2027
/gen-image Đại học Quốc lập Thành Công (NCKU), Hệ Thạc sĩ, Kỳ thu 2027
```

Quy trình AI Agent tự chạy A–Z:
1. Tự tìm và đối chiếu số liệu thật từ website `.edu.tw` / thông báo tuyển sinh (`招生簡章`), lưu URL kiểm chứng vào `source-notes.md` (tuyệt đối không bịa số liệu).
2. Tải logo chính thức của trường vào `sources/images/<ACRONYM>/`, kiểm tra 100% chữ Phồn thể (`繁體中文`).
3. Render `edit/poster.html` → `exports/<project-slug>-taiwan-chinese-lab.png` qua Electron runtime của `seek2mp4` tự căn chiều cao không tràn chữ, kiểm định `qualify.py` + kiểm tra trực quan trước khi bàn giao.

---

## Tự động sản xuất & đăng video bằng `agent-browser` + Chrome thật (`/auto-publish-video`)

Skill [`.agents/skills/auto-publish-video/SKILL.md`](.agents/skills/auto-publish-video/SKILL.md) kết hợp với **[`vercel-labs/agent-browser`](https://github.com/vercel-labs/agent-browser)** (`--auto-connect`), hồ sơ kênh `channel/<ten-kenh>/channel.yaml`, [`shared/agent_browser_chrome.py`](shared/agent_browser_chrome.py) và [`shared/channel_manager.py`](shared/channel_manager.py) cho phép ra lệnh bằng ngôn ngữ tự nhiên:

```text
Hãy đăng video lên kênh Taiwan Chinese Lab vào 18h ngày mai
```

Quy trình AI Agent tự chạy trọn gói A–Z:
1. Kiểm tra lịch sử cục bộ (`contents/video-list.json` & `channel/<slug>/publish-log.json`), chọn series và ý tưởng mới không trùng lặp.
2. Sản xuất video `9:16` FullHD+ (`>= 1080×1920`) + ảnh bìa đạt chuẩn QA `PASS`.
3. Mở đúng profile Chrome thật đã đăng nhập sẵn (ví dụ `Profile 4` — `Taiwan Chinese Lab`), gắn `agent-browser --auto-connect`, tải trực tiếp file MP4 cục bộ, điền tiêu đề/caption/hashtag và hẹn lịch trên **TikTok**, **YouTube Shorts** và **Facebook Reels**.
4. Chụp ảnh xác nhận và ghi vào `channel/<slug>/publish-log.md`.

### Cài đặt & thiết lập Chrome 1 lần duy nhất

```powershell
# 1. Cài agent-browser toàn cục
npm install -g agent-browser

# 2. Mở trang chrome://inspect/#remote-debugging trong đúng profile của kênh và tích bật Remote Debugging (1 lần)
python d:\video-ai\shared\channel_manager.py setup-chrome --channel "Taiwan Chinese Lab"

# 3. Kiểm tra trạng thái sẵn sàng
python d:\video-ai\shared\channel_manager.py browser-status --channel "Taiwan Chinese Lab"
```

---

## Tự động tương tác bình luận trên chính kênh (`/auto-engage-channel`)

Skill [`.agents/skills/auto-engage-channel/SKILL.md`](.agents/skills/auto-engage-channel/SKILL.md) dùng chung kiến trúc `channel/<ten-kenh>/channel.yaml` + `agent-browser --auto-connect` trên Chrome thật và module [`shared/engage_manager.py`](shared/engage_manager.py) để quản lý cộng đồng trên chính kênh (TikTok, YouTube, Facebook):

```text
Đi tương tác bình luận trên kênh Taiwan Chinese Lab
```

Quy trình AI Agent tự chạy trong giới hạn an toàn:
1. Kiểm toán cấu hình `engagement` trong `channel.yaml`, hạn mức ngày/phiên và danh sách khóa chống trùng lặp từ `channel/<slug>/engage-log.json`.
2. Mở hộp thư bình luận trên đúng Chrome profile (`Profile 4` — `Taiwan Chinese Lab`) bằng `engage_manager.py open-inbox` + phiên `keep-session` bền vững.
3. Đọc các bình luận chưa trả lời trên video của chính kênh, kiểm duyệt từng câu trả lời qua `engage_manager.py validate-reply` (100% Phồn thể `繁體中文`, chống nhắc chéo nền tảng, giới hạn `<= 145` ký tự cho TikTok, phát hiện spam và nội dung nhạy cảm).
4. Tự động thả tim, gửi phản hồi cá nhân hóa và ghim bình luận xuất sắc (`<= 1`/video) với nhịp giãn cách `3–8s`; **gắn cờ báo cáo** bình luận nhạy cảm/spam mà không tự ý trả lời hay xóa/chặn; ghi nhật ký vào `channel/<slug>/engage-log.json` & `engage-log.md`.

---

## Module giọng đọc `shared/tts_vieneu.py`

Sử dụng **VieNeu-TTS** (`vieneu` v3 Turbo, ONNX 48 kHz offline) làm bộ tổng hợp giọng đọc tiếng Việt mặc định:

- **100% Offline**: Không phụ thuộc mạng hay giới hạn API.
- **Chuẩn 48,000 Hz**: Khớp trực tiếp với `build_audio.py`.
- **Chuẩn hóa tiếng Anh tự động**: Tự bọc thẻ `<en>...</en>` cho từ tiếng Anh viết hoa/viết tắt (`LINE`, `APP`, `URL`, `MRT`...) để phát âm chuẩn bản ngữ.
- **25 giọng Preset** (Bắc / Trung / Nam): Xem danh sách bằng lệnh:

```powershell
python d:\video-ai\shared\tts_vieneu.py --list-voices
```

Chi tiết cách tích hợp xem tại [shared/README.md](file:///d:/video-ai/shared/README.md).
