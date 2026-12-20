# Qualify a final export

Start with the user's brief, selected template, storyboard and caption setting. Record the expected duration or range, frame size, frame rate, audio language and cover. Explicit user choices take precedence over template defaults. Use the project's timing data when the brief leaves scene lengths open.

1. **Identify the revision.** Record the project-relative MP4 and cover paths, review date and SHA-256 of each file. Use the existing project QA report for context. Collect fresh evidence from each delivered file, including alternate aspect ratios. If a render replaces a file during inspection, wait for the writer to finish and repeat the affected checks on the completed revision.
2. **Decode the export end to end.** Inspect the container and streams. Compare the measured duration, frame size (**must be FullHD or higher**: `>= 1080×1920` for `9:16`, `>= 1920×1080` for `16:9`, `>= 1080×1080` for `1:1`, never `min(width, height) < 1080`), display aspect, frame rate, codecs and audio sample rate with the intended export. Check the last decoded picture and audio timestamps against the planned ending. With FFmpeg, a typical decoder check is `ffmpeg -hide_banner -nostdin -nostats -xerror -i "<video.mp4>" -map 0:v:0 -map 0:a:0 -f null -`. Use the bundled binary from `imageio_ffmpeg.get_ffmpeg_exe()` if needed. Adapt the audio mapping for a deliberately silent brief. Record decoder errors and unexpected missing tracks.
3. **Inspect the picture and cover.** View frames decoded from the MP4 at the hook, representative scenes, the densest text or reveal, and the closing. Play through suspect transitions. Check text at phone size, font glyphs, contrast, cropping, overlays and caption safe areas. Open the delivered cover, verify its dimensions and inspect its hook in the intended grid crop. Log a timestamp for each observed defect. Black-frame, freeze and silence detectors locate intervals for inspection. A deliberate chalkboard hold, fade or quiz pause can be valid.
4. **Listen to the muxed mix.** Sample the opening, the busiest speech/music passage and the ending. Check intelligibility, pronunciation, balance, sync and cut-off words. For bilingual lessons include a language switch and a model pronunciation. Measure the mix when investigating clipping or silence. Audio levels alone cannot establish what the audience hears.
5. **Check content and captions.** Compare the spoken and visible hook, key examples or claims, and takeaway with the script and source notes. Verify template-specific requirements such as Traditional Chinese glyphs or beat-synced lyrics. When captions are enabled, compare displayed cues against speech and check legibility and timing. If a sidecar is delivered, check cue ordering and bounds against the final media. Honor the requested behavior when captions are off.

## Record the verdict

For each export, update a clearly dated section in the project-root `qa-report.md`. Preserve unrelated production notes. Include the reviewed revision, expected and measured values, sample timecodes, findings, fixes and any checks still open. After updating `qa-report.md`, run `python d:\video-ai\shared\series_catalog.py sync` so `contents/video-list.md` and `contents/video-list.json` reflect the latest verdict. Apply the following rules in order.

| Verdict | Evidence required |
| --- | --- |
| **FAIL** | A confirmed defect violates the brief, exports below FullHD (`min(width, height) < 1080`, `< 1080×1920` for `9:16`, `< 1920×1080` for `16:9`), or impairs playback, comprehension or legibility. Identify the file, timestamp or cover region, and correction needed. |
| **NEEDS REVIEW** | A required check lacks evidence, a signal needs inspection, or a necessary tool or source is unavailable. Name the specific remaining check. |
| **PASS** | Every applicable check has evidence, with no unresolved defect. Give a brief reason for each inapplicable check. |

## Repair and requalify

During production, act on the verdict in the same run. For an audit of existing exports, record the findings and apply repairs only if requested.

- **FAIL** — Use the timestamp or cover region to reproduce the defect. Correct its source in the project and rebuild affected outputs. For example, fix an overflowing caption in the timeline and render the MP4 again. If narration timing changes, rebuild the mix, dependent captions and timeline before rendering. A cover-only correction can be exported independently.
- **NEEDS REVIEW** — Gather the missing evidence from the actual export. Inspect a flagged freeze or silence in the context of the scene before changing it. If inspection confirms a defect, follow the FAIL path.
- After each repair, identify the replacement by its new hash, repeat all applicable checks on each changed deliverable and verify it still matches its companions. Record the repair, the result at the original problem location and the current verdict in `qa-report.md`.
- Continue while a concrete fix or check can advance the review. If the same defect recurs, diagnose its cause before attempting another render. If a required asset, tool or source is unavailable and no feasible alternative remains, record the outstanding FAIL or NEEDS REVIEW with its blocker. Release an export as ready only at PASS.
