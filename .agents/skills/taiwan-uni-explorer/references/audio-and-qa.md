# Audio, Pronunciation & Export Qualification Reference

## 1. VieNeu-TTS Pronunciation Rules (`shared.tts_vieneu`)

`shared/tts_vieneu.py` runs `normalize_english_for_tts()` automatically before synthesis and exposes `audit_tts_pronunciation(scenes)` (called automatically by `shared.taiwan_uni_explorer.build_project_audio`).

- **Automatically Spelled Letter-by-Letter (`<en>...</en>`)**:
  - **Universities**: `NTU`, `NTNU`, `NCKU`, `NTHU`, `NYCU`, `NCCU`, `NTUST`, `NTUT`, `NSYSU`, `NCU`, `NCHU`, `CCU`, `NDHU`, `NTPU`, `TMU`, `CMU`, `CGU`, `FJU`, `CYCU`, `FCU`, `TKU`, `SCU`, `YZU`, `KMU`, `MCU`, `NTOU`, `NUK`, `NPTU`, `NCUE`, `NKUST`, `NTUE`, `NTUA`, `TNUA`, `PCCU`, `THU`, `NUTC`, `NCUT`, `NYUST`, `NFU`, `NQU`, `NIU`, `NUU`, `NCNU`, `CGUST`, `KSU`, `STUST`, `CSU`, `CYUT`, `FJCU`, `CSMU`, `WZU`, `CJCU`, `SHU`.
  - **Programs, Rankings, Scholarships & Tests**: `QS`, `THE`, `MOE`, `MOFA`, `ICDF`, `NSTC`, `MOST`, `EMI`, `MTC`, `GIC`, `LVS`, `GPA`, `ARC`, `MOL`, `OIA`, `MBA`, `EMBA`, `TA`, `RA`, `CV`, `SOP`, `CEFR`, `FICHET`, `MRT`, `NTD`, `TWD`, `VND`, `TOCFL` (`<en>t o c f l</en>`), `IELTS` (`<en>eye elts</en>`).
  - **Pronounced as Words**: `STEM`, `INTENSE`, `TOEIC`, `TOEFL`, `AI` (`<en>a i</en>`).
  - **Mixed-Case Brands**: `Taiwan Chinese Lab` (`<en>taiwan chinese lab</en>`), `Taipei Tech` (`<en>tai pay tech</en>`), `Taiwan Tech` (`<en>tai wan tech</en>`), `YouBike` (`<en>you bike</en>`), `UBike` (`<en>u bike</en>`).
- **Manual `<en>...</en>` Tags Required in Spoken `vo`**:
  - Wrap lowercase/mixed English loanwords whose spelling collides with Vietnamese syllables (`<en>chip</en>`, `<en>lab</en>`, `<en>mic</en>`, `<en>app</en>`, `<en>review</en>`) inside spoken `vo` while keeping clean display text (`chip`, `lab`, `mic`, `review`) inside `captions` and `config.json`.
  - Write Taiwanese currency & numbers naturally in Vietnamese speech (`bốn mươi bảy nghìn Đài tệ`, `năm mươi tư`) for crisp rhythm; keep formatted digits (`47.180 TWD`, `#54`) in `captions` and cards.
- **Tempo Budget Gate**:
  - Default speaking speed is `1.10x`. Never ship scenes forced past `1.25x` `atempo` compression — if `build_audio.py` logs `[TEMPO WARNING]`, trim 3–5 syllables from `vo` or extend the scene's `[start, end]` slot.

## 2. Procedural 104 BPM Editorial Underscore & Ducking

`shared/taiwan_uni_explorer/audio.py` synthesizes at `48,000 Hz`:
- **Music Bed**: Warm 4-bar acoustic-guitar / felt-piano arpeggio (`D – Bm7 – Gmaj7 – A`, `104 BPM`) + gentle root bass + soft brush shaker + resolving D-major ending chord.
- **Automatic Foley**: Soft woody map-pin *pop* (`0.28s`), Act 2 4-tile card-cascade ticks, highlight chimes on scene reveals, and `0.22s` paper page-turn sweeps aligned to `act` boundaries.
- **Sidechain Ducking**: Smoothly attenuates music under narration (`voice_to_residual_dB` typically `15–21 dB`), normalizes master peak to `-1.1 dBFS` (`0.88`).

## 3. Export Qualification Checklist (`edit/qualify.py`)

Run `python edit/qualify.py` after `python edit/render.py full` (pass `--aspect 16:9` or `--aspect all` when qualifying landscape/dual exports):

1. **Decoder & Streams**: `ffmpeg -xerror` decodes `100%` of frames (`frame_count_match: true`), verified video stream dimensions meet **FullHD or higher** (`fullhd_or_higher: true`, i.e. `>= 1080×1920` for `9:16` or `>= 1920×1080` for `16:9`; sub-FullHD is auto-FAIL), and `48 kHz` AAC-LC stereo audio (`abs(audio_dur - duration) <= 0.15s`) has zero errors; `blackdetect`, `freezedetect`, and `silencedetect` return empty `frame_detectors`.
2. **Visual & Cover Check (`read_file`)**:
   - Inspect `edit/export-frames.jpg` (or `export-frames_16x9.jpg`): confirm university crest(s), `Taiwan Chinese Lab` circular badge, Taiwan map pin accuracy, 4-tile spec text legibility, flagship-major photo matching, Vietnamese diacritics, Traditional Hanzi (`繁體字`), and subtitle safe zone.
   - Inspect `exports/<slug>-cover.jpg` and `edit/cover-grid.jpg`: confirm `1:1` center-crop contains title, school name, crest, tagline/pills, and focal campus photo without clipping (`cover_size_valid: true`).
3. **Audio & Pronunciation Check**:
   - Inspect `edit/tts-audit.json` (`tts_warnings: []` and verified `sea-g2p` IPA strings for every `<en>...</en>` token).
   - Inspect `edit/qa-metrics.json` (`auto_checks_passed: true`, `fullhd_or_higher: true`, `aspect_valid: true`, `peak_dBFS < 0`, `voice_correlation_per_scene >= 0.90` across all scenes, `srt_valid: true`, `fast_scenes: []`, `unique_shots_used >= 8`, and review any `preflight_warnings`).
   - Listen to `edit/_qa_audio/*.wav` (opening, specs, middle details, closing) when audio playback/analysis is available; record **PASS** or **NEEDS REVIEW** honestly in `qa-report.md` per [export-qualification.md](../../gen-video/references/export-qualification.md).
4. **Catalog Sync**: Always run `python d:\video-ai\shared\series_catalog.py sync` after updating `qa-report.md` so `contents/video-list.md` and `contents/video-list.json` reflect the final verified verdict.
