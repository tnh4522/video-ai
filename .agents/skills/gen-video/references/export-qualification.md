# Qualify a final export

Start with the user's brief, selected template, storyboard and caption setting. Record the expected duration or range, frame size, frame rate, audio language and cover. Explicit user choices take precedence over template defaults. Use the project's timing data when the brief leaves scene lengths open.

1. **Identify the revision.** Record the project-relative MP4 and cover paths, review date and SHA-256 of each file. Use the existing project QA report for context. Collect fresh evidence from each delivered file, including alternate aspect ratios. If a render replaces a file during inspection, wait for the writer to finish and repeat the affected checks on the completed revision.
2. **Decode the export end to end.** Inspect the container and streams. Compare the measured duration, frame size, display aspect, frame rate, codecs and audio sample rate with the intended export. Check the last decoded picture and audio timestamps against the planned ending. With FFmpeg, a typical decoder check is `ffmpeg -hide_banner -nostdin -nostats -xerror -i "<video.mp4>" -map 0:v:0 -map 0:a:0 -f null -`. Use the bundled binary from `imageio_ffmpeg.get_ffmpeg_exe()` if needed. Adapt the audio mapping for a deliberately silent brief. Record decoder errors and unexpected missing tracks.
3. **Inspect the picture and cover.** View frames decoded from the MP4 at the hook, representative scenes, the densest text or reveal, and the closing. Play through suspect transitions. Check text at phone size, font glyphs, contrast, cropping, overlays and caption safe areas. Open the delivered cover, verify its dimensions and inspect its hook in the intended grid crop. Log a timestamp for each observed defect. Black-frame, freeze and silence detectors locate intervals for inspection. A deliberate chalkboard hold, fade or quiz pause can be valid.
4. **Listen to the muxed mix.** Sample the opening, the busiest speech/music passage and the ending. Check intelligibility, pronunciation, balance, sync and cut-off words. For bilingual lessons include a language switch and a model pronunciation. Measure the mix when investigating clipping or silence. Audio levels alone cannot establish what the audience hears.
5. **Check content and captions.** Compare the spoken and visible hook, key examples or claims, and takeaway with the script and source notes. Verify template-specific requirements such as Traditional Chinese glyphs or beat-synced lyrics. When captions are enabled, compare displayed cues against speech and check legibility and timing. If a sidecar is delivered, check cue ordering and bounds against the final media. Honor the requested behavior when captions are off.

## Record the verdict

For each export, update a clearly dated section in the project-root `qa-report.md`. Preserve unrelated production notes. Include the reviewed revision, expected and measured values, sample timecodes, findings, fixes and any checks still open. Apply the following rules in order.

| Verdict | Evidence required |
| --- | --- |
| **FAIL** | A confirmed defect violates the brief or impairs playback, comprehension or legibility. Identify the file, timestamp or cover region, and correction needed. |
| **NEEDS REVIEW** | A required check lacks evidence, a signal needs inspection, or a necessary tool or source is unavailable. Name the specific remaining check. |
| **PASS** | Every applicable check has evidence, with no unresolved defect. Give a brief reason for each inapplicable check. |

A changed MP4 or cover requires a new review of that deliverable. During report-only requalification, record the required fixes. During production, apply the fixes and repeat Phase 7 before marking the replacement ready.
