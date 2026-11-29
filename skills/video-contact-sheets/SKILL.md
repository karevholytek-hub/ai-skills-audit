---
name: video-contact-sheets
description: >-
  Use when you must understand what happens in videos or many photos (shop-floor
  process clips, phone MOV files, site visits) — makes a few timestamped
  contact-sheet images per video so you look at 1–3 images instead of dozens of
  frames.
---
# video-contact-sheets

Script: `/workspace/toolkit/video-contact-sheets/video_sheets.py` (ffmpeg + Pillow)
- `video_sheets.py <video|dir> --out <job>/sheets` auto-picks the frame interval so a clip fits about 24 frames (2 sheets of 4×3), each labelled `mm:ss`.
- `--every 2` sets a fixed interval. `--scene 0.3` takes frames on scene changes. `--frames-dir` keeps the individual frames (to pick a still for a slide).
- `--photos` tiles the still images of a folder (for example a site-visit photo dump).

## Workflow
1. Make the sheets for all videos (a 20 s clip takes about 2 s).
2. Look at the sheets and write the process description or cycle timing from the timestamps.
3. Only if needed, extract an exact frame: `ffmpeg -ss 00:12 -i in.MOV -frames:v 1 still.jpg`.

For narration in the video, also run audio-transcribe on the same file.
