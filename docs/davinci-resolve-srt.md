# DaVinci Resolve SRT requirements

Generated SRT files must use:

- Sequential cue numbers starting at 1.
- `HH:MM:SS,mmm --> HH:MM:SS,mmm` timecodes.
- UTF-8 text.
- CRLF line endings.
- A blank line between cues.
- No empty captions.
- No overlapping captions.
- No HTML styling in V1.

Avoid:

- Dot milliseconds such as `00:00:01.000`.
- Zero-duration captions.
- Very long lines.
- More than two lines per caption.
- Invalid or locked output paths.

