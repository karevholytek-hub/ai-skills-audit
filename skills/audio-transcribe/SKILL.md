---
name: audio-transcribe
description: >-
  Use when the user sends voice notes, call or meeting recordings, or video
  whose speech must be turned into text (Russian by default) — batch
  faster-whisper on CPU with one model load, resume, timestamps and a
  low-confidence list.
---
# audio-transcribe

Script: `/workspace/toolkit/audio-transcribe/transcribe.py`. Run it with `/workspace/whisper_venv/bin/python` (faster-whisper is installed there).
```
/workspace/whisper_venv/bin/python /workspace/toolkit/audio-transcribe/transcribe.py <files|dir> --out <job>/stt --model medium [--prompt "термины, имена"] [--resume]
```
Outputs per file: `.txt`, `.timed.txt` (`[mm:ss] text`) and `.json`. Plus `00_merged.txt` and `00_low_confidence.txt`.

## Workflow
1. Start with `medium` (good RU quality on CPU). Pass domain terms and names with `--prompt`; that fixes spelling far more cheaply than a bigger model.
2. Run it in the background for long audio (Shell `block_until_ms: 0`). Re-running with `--resume` skips finished files.
3. Read `00_low_confidence.txt`. Re-transcribe only those spans with `--model large-v3 --clip START-END` (add `--no-vad` if quiet speech was dropped). Don't re-run everything with large-v3.
4. Give the user a clean summary, and mark uncertain words as uncertain.

Models are cached in `/workspace/.whisper_models`, shared by all bots. The first run of each model downloads it.
