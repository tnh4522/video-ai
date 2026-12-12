"""Generate and verify `exports/<project-slug>-cover.jpg` across all existing content projects."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, r"d:\video-ai")
from shared.cover_builder import (
    build_chalkboard_cover_html,
    build_vocab_quiz_cover_html,
    render_cover_html_to_jpg,
)

CONTENTS_DIR = Path(r"d:\video-ai\contents")

BOBA_SVG = """
<svg width="175" height="185" viewBox="0 0 175 185" fill="none">
  <path d="M40 54 L135 54 L120 165 L55 165 Z" stroke="#DCE5DC" stroke-width="6" stroke-linejoin="round"/>
  <path d="M30 54 L145 54" stroke="#DCE5DC" stroke-width="6" stroke-linecap="round"/>
  <path d="M92 12 L78 102 M106 14 L92 102" stroke="#DCE5DC" stroke-width="5.5" stroke-linecap="round"/>
  <path d="M46 92 Q 70 82, 88 92 T 128 92" stroke="#D4B951" stroke-width="4.5" fill="none"/>
  <circle cx="68" cy="146" r="8" fill="#D4B951"/>
  <circle cx="88" cy="150" r="8" fill="#D4B951"/>
  <circle cx="108" cy="145" r="8" fill="#D4B951"/>
  <circle cx="77" cy="128" r="8" fill="#D4B951"/>
  <circle cx="98" cy="127" r="8" fill="#D4B951"/>
</svg>
"""

HEART_BOW_SVG = """
<svg width="175" height="175" viewBox="0 0 175 175" fill="none">
  <path d="M88 145 C 25 102, 28 38, 88 72 C 148 38, 151 102, 88 145 Z" stroke="#DF7370" stroke-width="6.5" stroke-linejoin="round"/>
  <path d="M88 18 L88 38 M32 36 L48 48 M144 36 L128 48" stroke="#D4B951" stroke-width="5.5" stroke-linecap="round"/>
</svg>
"""

MRT_WAVE_SVG = """
<svg width="180" height="175" viewBox="0 0 180 175" fill="none">
  <line x1="18" y1="26" x2="162" y2="26" stroke="#6FA4C4" stroke-width="5.5" stroke-linecap="round"/>
  <line x1="52" y1="26" x2="52" y2="46" stroke="#6FA4C4" stroke-width="5"/>
  <circle cx="52" cy="60" r="13" stroke="#6FA4C4" stroke-width="5"/>
  <line x1="128" y1="26" x2="128" y2="46" stroke="#6FA4C4" stroke-width="5"/>
  <circle cx="128" cy="60" r="13" stroke="#6FA4C4" stroke-width="5"/>
  <circle cx="90" cy="96" r="22" stroke="#DCE5DC" stroke-width="5.5"/>
  <path d="M90 118 L90 164 M90 132 L62 152 M90 132 L124 98" stroke="#DCE5DC" stroke-width="5.5" stroke-linecap="round"/>
</svg>
"""

OK_CHAT_SVG = """
<svg width="180" height="175" viewBox="0 0 180 175" fill="none">
  <rect x="16" y="34" width="148" height="96" rx="28" stroke="#82BD92" stroke-width="6"/>
  <path d="M52 130 L38 156 L76 130" stroke="#82BD92" stroke-width="6" stroke-linejoin="round"/>
  <text x="90" y="94" fill="#D4B951" font-size="40" font-weight="800" font-family="Segoe UI, sans-serif" text-anchor="middle">OK 啦!</text>
</svg>
"""


def get_project_cover_specs():
    return {
        "cach-goi-tra-sua-tieng-trung": (
            "chalkboard",
            {
                "kicker": "GIAO TIẾP ĐÀI LOAN · 台灣手搖飲",
                "headline_top": "CÁCH GỌI TRÀ SỮA",
                "headline_accent": "CHUẨN NGƯỜI ĐÀI",
                "trap_label": "Đừng gọi kiểu sách vở:",
                "trap_hanzi": "我要喝奶茶",
                "doodle_svg": BOBA_SVG,
                "chips": [
                    {"zh": "一杯珍奶", "py": "yì bēi zhēnnǎi"},
                    {"zh": "微糖微冰", "py": "30% đường · ít đá"},
                    {"zh": "半糖去冰", "py": "50% đường · 0 đá"},
                    {"zh": "外帶", "py": "wàidài · mang đi"},
                ],
                "footer_tag": "Công thức 3 bước gọi 1 hơi mượt liền!",
            },
        ),
        "5-cach-noi-cam-on-dai-loan": (
            "chalkboard",
            {
                "kicker": "TIẾNG TRUNG PHỒN THỂ · 台灣華語",
                "headline_top": "5 CÁCH NÓI CẢM ƠN",
                "headline_accent": "TỰ NHIÊN Ở ĐÀI LOAN",
                "trap_label": "Ngoài câu sách vở:",
                "trap_hanzi": "謝謝",
                "doodle_svg": HEART_BOW_SVG,
                "chips": [
                    {"zh": "謝啦", "py": "xiè la"},
                    {"zh": "太感謝了", "py": "tài gǎnxiè le"},
                    {"zh": "麻煩你了", "py": "máfan nǐ le"},
                    {"zh": "辛苦你了", "py": "xīnkǔ nǐ le"},
                    {"zh": "感恩", "py": "gǎn'ēn · kiểu Đài"},
                ],
                "footer_tag": "Chuẩn người Đài 100%  ·  Luyện phản xạ 2 tốc độ",
            },
        ),
        "5-cach-noi-xin-loi-dai-loan": (
            "chalkboard",
            {
                "kicker": "TIẾNG TRUNG PHỒN THỂ · 台灣華語",
                "headline_top": "5 CÁCH NÓI XIN LỖI",
                "headline_accent": "CHUẨN NGƯỜI ĐÀI",
                "trap_label": "Đừng lúc nào cũng:",
                "trap_hanzi": "對不起",
                "doodle_svg": MRT_WAVE_SVG,
                "chips": [
                    {"zh": "不好意思", "py": "bù hǎoyìsi"},
                    {"zh": "打擾了", "py": "dǎrǎo le"},
                    {"zh": "抱歉", "py": "bàoqiàn"},
                    {"zh": "我的錯", "py": "wǒ de cuò"},
                    {"zh": "失陪了", "py": "shīpéi le"},
                ],
                "footer_tag": "Đúng ngữ cảnh  ·  Không còn khách sáo, nặng nề!",
            },
        ),
        "5-cach-dap-khong-co-chi-dai-loan": (
            "chalkboard",
            {
                "kicker": "TIẾNG TRUNG PHỒN THỂ · 台灣華語",
                "headline_top": "5 CÁCH ĐÁP LẠI",
                "headline_accent": "“KHÔNG CÓ CHI!”",
                "trap_label": "Đừng chỉ dùng mỗi:",
                "trap_hanzi": "沒關係",
                "doodle_svg": OK_CHAT_SVG,
                "chips": [
                    {"zh": "不會", "py": "búhuì · đặc sản Đài"},
                    {"zh": "不客氣", "py": "bú kèqi"},
                    {"zh": "小事啦", "py": "xiǎoshì la"},
                    {"zh": "別在意", "py": "bié zàiyì"},
                    {"zh": "不會啦", "py": "búhuì la · LINE"},
                ],
                "footer_tag": "Phân biệt chuẩn đáp Cảm ơn vs đáp Xin lỗi!",
            },
        ),
        "bai-1-1-hoan-nghenh-dai-loan": (
            "vocab_quiz",
            {
                "bg_image": CONTENTS_DIR / "bai-1-1-hoan-nghenh-dai-loan" / "assets" / "images" / "bg_nantou_tea_hills.jpg",
                "pill_text": "Bài 1-1  ·  歡迎來臺灣",
                "title_top": "ĐỐ TỪ VỰNG PHỒN THỂ",
                "title_gold": "HOAN NGHÊNH ĐÀI LOAN",
                "featured_hanzi": "歡迎",
                "featured_meta": "huānyíng  ·  (động từ)  ·  [hoan nghênh]",
                "word_pills": ["請問", "小姐", "接", "不客氣", "歡迎"],
            },
        ),
    }


def main() -> None:
    specs = get_project_cover_specs()
    for slug, (kind, spec) in specs.items():
        out_jpg = CONTENTS_DIR / slug / "exports" / f"{slug}-cover.jpg"
        html = build_chalkboard_cover_html(spec) if kind == "chalkboard" else build_vocab_quiz_cover_html(spec)
        render_cover_html_to_jpg(html, out_jpg)
        print(f"Generated {out_jpg} ({out_jpg.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
