# Shared VieNeu-TTS Module (`d:\video-ai\shared`)

Module dùng chung tích hợp **[VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS)** (`vieneu` v3 Turbo, ONNX 48 kHz offline) làm bộ tổng hợp giọng đọc tiếng Việt mặc định cho tất cả dự án video tạo mới trong `d:\video-ai`.

## Đặc điểm chính

- **100% Offline trên thiết bị (ONNX Runtime)**: Không phụ thuộc mạng, không bị giới hạn hay lỗi kết nối như `edge-tts`, chất lượng tự nhiên vượt trội so với `gTTS`.
- **Chuẩn âm thanh gốc 48,000 Hz**: Khớp trực tiếp với `SR = 48000` của pipeline dựng âm thanh video (`build_audio.py`), không cần nén/giải nén qua MP3 trung gian.
- **Chuẩn hóa phát âm từ tiếng Anh tự động (`normalize_english_for_tts`)**: Tự động bọc thẻ `<en>...</en>` cho các từ tiếng Anh viết hoa (`LINE` → `<en>line</en>` → `/laɪn/`, `APP` → `/æp/`, `YOUTUBE` → `/ˈjuːtuːb/`, `QUIZ` → `/kwɪz/`) và chữ viết tắt tiếng Anh (`URL` → `<en>u r l</en>`, `MRT` → `<en>m r t</en>`) để `VieNeu-TTS` phát âm đúng chuẩn tiếng Anh bản ngữ thay vì đánh vần chữ cái tiếng Việt (*"lờ i nờ e"*), đồng thời vẫn giữ nguyên từ viết tắt tiếng Việt (`TP.HCM`, `UBND`) và số La Mã (`thế kỷ XIX`). Với các từ tiếng Anh ngắn dễ trùng âm tiết tiếng Việt (`hi`, `go`, `in`), có thể bọc trực tiếp `<en>hi</en>` trong chuỗi thoại `vo` (giữ nguyên chữ hiển thị sạch trong `captions` / `sub`).
- **Tốc độ đọc mặc định `DEFAULT_SPEED = 1.10` (`1.10x`)**: Nhịp đọc nhanh gọn, tự nhiên cho video ngắn; tùy biến linh hoạt qua tham số `speed` ở mức toàn dự án (`speed=1.15`, `"+15%"`, `"0.95x"`), từng cảnh lẻ (`"speed": 1.0` trong dict của `SCENES`), hoặc cờ CLI `--speed`.
- **25 giọng đọc Preset có sẵn** (Bắc / Trung / Nam — Nam & Nữ — Tự nhiên / Kể chuyện / Tin tức / Đọc truyện).

## Giọng đọc Preset gợi ý theo Template

| Template `/gen-video` | Giọng mặc định | Mô tả | Gợi ý thay thế |
| :--- | :--- | :--- | :--- |
| `creative/free-style-sfx` | **`Hải Đăng`** | Nam · Bắc · Phong cách tự nhiên | `Trúc Ly` (Nữ · Bắc · Tự nhiên), `Mai Anh` (Nữ · Bắc · Tin tức), `Adam` (Nam · Nam · Tự nhiên) |
| `creative/geo-map-explainer` | **`Hải Đăng`** | Nam · Bắc · Phong cách tự nhiên | `Minh Đức` (Nam · Bắc · Tin tức), `Trúc Ly` (Nữ · Bắc · Tự nhiên), `Thùy Dung` (Nữ · Nam · Tin tức) |
| `creative/taiwan-uni-explorer` | **`Hải Đăng`** | Nam · Bắc · Tự nhiên | `Trúc Ly` (Nữ · Bắc · Tự nhiên), `Mai Anh` (Nữ · Bắc · Tin tức), `Minh Đức` (Nam · Bắc · Tin tức) |
| `creative/heritage-explainer` | **`Thiện Minh`** | Nam · Bắc · Phong cách kể chuyện | `Thiền Tâm Đức` (Nam · Bắc · Kể chuyện), `Ngọc Linh` (Nữ · Bắc · Kể chuyện), `Thái Sơn` (Nam · Nam · Kể chuyện), `Quang Sơn` (Nam · Trung) |

Xem đầy đủ 25 giọng có sẵn:

```powershell
python d:\video-ai\shared\tts_vieneu.py --list-voices
```

## Cách sử dụng trong `contents/<ten-du-an>/edit/build_audio.py`

```python
import sys
from pathlib import Path

sys.path.insert(0, r"d:\video-ai")
from shared.tts_vieneu import DEFAULT_SPEED, DEFAULT_SR, build_scene_voices, export_srt, save_stereo_wav

PROJECT_DIR = Path(r"d:\video-ai\contents\<ten-du-an>")
VOICE_DIR = PROJECT_DIR / "assets" / "voice"
SR = DEFAULT_SR
TOTAL_DURATION = 90.0

narration_track, timing_records = build_scene_voices(
    scenes=SCENES,
    voice_dir=VOICE_DIR,
    total_duration=TOTAL_DURATION,
    template="creative/heritage-explainer",  # hoặc truyền trực tiếp voice="Thiện Minh"
    speed=DEFAULT_SPEED,                     # mặc định 1.10 (hỗ trợ 1.05, "1.15x", "+10%", "0.95")
)

export_srt(timing_records, PROJECT_DIR / "captions.srt")
```

> **Ghi đè tốc độ riêng cho từng cảnh**: Trong mảng `SCENES`, cảnh nào cần đọc chậm/nhấn nhá hơn (ví dụ câu thơ mở đầu hoặc câu chốt), chỉ cần thêm `"speed": 1.0` (hoặc `0.95`) ngay trong dict của cảnh đó.

Module `build_scene_voices` tự động xử lý:
1. Tổng hợp giọng đọc 48 kHz bằng `VieNeu-TTS` (hỗ trợ cả câu đơn `vo` và câu ngắt nhịp kịch tính `vo_split` như `"Nhưng khoan."`).
2. Cắt khoảng lặng đầu/cuối, chuẩn hóa biên độ đỉnh (`-2.7 dBFS`) và chống click (`12ms` fade).
3. Áp dụng tốc độ đọc `speed` (mặc định `1.10x`) và tự động tăng thêm vừa đủ bằng đúng **1 lượt** FFmpeg `atempo` duy nhất (giữ nguyên cao độ, không kéo giãn kép) nếu câu thoại vẫn dài hơn khung thời gian của cảnh (`max_speech`).
4. Xuất từng file `assets/voice/Sxx.wav`, ghép `narration_track` stereo và sinh dữ liệu `timing_records` cho `audio-timing.json`, `timing-data.js` và `captions.srt`.

---

## Quản lý danh sách video theo Series (`d:\video-ai\shared\series_catalog.py`)

Tự động quét và ghi nhận mọi video đã tạo trong `d:\video-ai\contents\` vào hai tệp đồng bộ:
- `d:\video-ai\contents\video-list.md` (bảng Markdown chia theo từng series để theo dõi nhanh).
- `d:\video-ai\contents\video-list.json` (dữ liệu JSON có cấu trúc cho script/tool).

### Tích hợp tự động trong `edit/render.py`

```python
import sys
from pathlib import Path

sys.path.insert(0, r"d:\video-ai")
from shared.series_catalog import register_video_in_catalog

register_video_in_catalog(
    PROJECT_DIR,
    series_name="Đại học Đài Loan",
    template="creative/taiwan-uni-explorer",
)
```

### Lệnh đồng bộ thủ công qua CLI

```powershell
# Quét toàn bộ contents/ và cập nhật video-list.md + video-list.json
python d:\video-ai\shared\series_catalog.py sync

# Ghi nhận / làm mới một dự án cụ thể (chạy sau khi cập nhật qa-report.md)
python d:\video-ai\shared\series_catalog.py register --project "d:\video-ai\contents\<series>\<slug>"
```

---

## Engine dùng chung `shared/seek2mp4_renderer.py`, `shared/taiwan_uni_explorer/`, `shared/taiwan_uni_poster/` & `shared/zh_tw_chalkboard/`

- **`shared/seek2mp4_renderer.py` & `shared/seek2mp4_snapshot.cjs`**: Cầu nối Python cho [`seek2mp4`](https://github.com/TongDucThanhNam/seek2mp4.git) (Direct NVENC/QuickSync/AMF GPU zero-copy render MP4 + Electron offscreen snapshot/đo bố cục DOM cho preview, ảnh bìa và poster 2× Retina — thay thế hoàn toàn Playwright).
- **`shared/taiwan_uni_explorer/`**: Engine cho `creative/taiwan-uni-explorer` (`9:16` & `16:9`, chuẩn FullHD+ `1080p`/`2K`/`4K`, render MP4 qua `seek2mp4`, hỗ trợ `--university2` so sánh hai trường, preflight storyboard & kiểm định `qualify.py`).
- **`shared/taiwan_uni_poster/`**: Engine cho skill `/gen-image` (`taiwan-uni-admission-poster`, xuất PNG `2× Retina >= 2400px` qua Electron runtime của `seek2mp4`, tự căn chiều cao chống đè đồi/timeline, kiểm tra 100% chữ Phồn thể & chống placeholder, đối chiếu nguồn chính thức `source-notes.md`, kiểm định `qualify.py`).
- **`shared/zh_tw_chalkboard/`**: Engine cho `learning/zh-tw-chalkboard-lesson` (`9:16` & `16:9`, chuẩn FullHD+ `1080p`/`2K`/`4K`, kiểm tra ~350+ chữ Giản thể, logo tròn `Taiwan Chinese Lab`, 21 doodle vẽ phấn, Dual-TTS `VieNeu-TTS` + `edge-tts zh-TW` có cache WAV, `render.py` qua `seek2mp4` & kiểm định `qualify.py`).

---

## Quản lý đa kênh & Cầu nối Chrome `agent-browser` (`shared/channel_manager.py` & `shared/agent_browser_chrome.py`)

Hỗ trợ trực tiếp cho skill [`auto-publish-video`](../.agents/skills/auto-publish-video/SKILL.md): quản lý hồ sơ nhiều kênh (`channel/<slug>/channel.yaml`), rà soát lịch sử cục bộ chống trùng lặp, parse lịch hẹn tiếng Việt (`18h ngày mai`, `20h hôm nay`, `18h ngày 25/12/2026`), kiểm tra khung giờ lên lịch của TikTok / YouTube / Facebook, định vị đúng Chrome profile (`Profile 4` cho `Taiwan Chinese Lab`) để điều khiển qua `agent-browser --auto-connect`, xác thực QA `PASS` + FullHD+ trước khi upload, và ghi nhận `publish-log.json` / `publish-log.md`.

```powershell
python d:\video-ai\shared\channel_manager.py list
python d:\video-ai\shared\channel_manager.py list-chrome-profiles
python d:\video-ai\shared\channel_manager.py browser-status --channel "Taiwan Chinese Lab"
python d:\video-ai\shared\channel_manager.py setup-chrome --channel "Taiwan Chinese Lab"
python d:\video-ai\shared\channel_manager.py audit --channel "Taiwan Chinese Lab" --schedule-at "18h ngày mai"
python d:\video-ai\shared\channel_manager.py open-tab --channel "Taiwan Chinese Lab" --platform tiktok
python d:\video-ai\shared\channel_manager.py prepare-upload --channel "Taiwan Chinese Lab" --project "d:\video-ai\contents\<series>\<slug>"
```

---

## Quản lý tương tác cộng đồng trên chính kênh (`shared/engage_manager.py`)

Hỗ trợ trực tiếp cho skill [`auto-engage-channel`](../.agents/skills/auto-engage-channel/SKILL.md): tái sử dụng `channel/<slug>/channel.yaml` và `shared/agent_browser_chrome.py` để kiểm toán hạn mức tương tác ngày/phiên, mở hộp thư bình luận TikTok / YouTube / Facebook trong đúng Chrome profile, kiểm duyệt tự động từng câu trả lời (`validate-reply`: chống trùng lặp, 100% Phồn thể `繁體中文`, chống nhắc chéo nền tảng, giới hạn ký tự, gắn cờ nội dung nhạy cảm/spam), và đồng bộ nhật ký `channel/<slug>/engage-log.json` + `engage-log.md`.

```powershell
python d:\video-ai\shared\engage_manager.py init-log --channel "Taiwan Chinese Lab"
python d:\video-ai\shared\engage_manager.py audit --channel "Taiwan Chinese Lab"
python d:\video-ai\shared\engage_manager.py browser-status --channel "Taiwan Chinese Lab"
python d:\video-ai\shared\engage_manager.py open-inbox --channel "Taiwan Chinese Lab" --platform tiktok
python d:\video-ai\shared\engage_manager.py validate-reply --channel "Taiwan Chinese Lab" --platform tiktok --video-title "Video A" --author "@user" --comment "Cảm ơn ad!" --reply "Cảm ơn bạn đã ủng hộ Taiwan Chinese Lab nhé!"
```
