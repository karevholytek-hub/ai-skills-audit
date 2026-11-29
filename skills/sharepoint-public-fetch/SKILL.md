---
name: sharepoint-public-fetch
description: >-
  Use when the user sends public SharePoint / OneDrive-for-Business share links
  ("anyone with the link") to folders or files (photos, videos, documents) —
  list or download them recursively with resume, no login.
---
# sharepoint-public-fetch

Script: `/workspace/toolkit/sharepoint-public-fetch/sp_fetch.py` (requests)
- List first: `sp_fetch.py '<link>' --list` shows the tree with sizes. Decide what you need, because videos are large.
- Download: `sp_fetch.py '<link>' --out <job>/src/<name> [--include '\.(jpe?g|MOV)$']`. Already-complete files are skipped, so re-running is safe.
- Many links: put `{"name": "url", ...}` in a links.json and run `sp_fetch.py links.json --out <job>/src/`.

## Rules
- Only links the user gave you. If a link redirects to a login page, it is not public. Ask the user to re-share it as "Anyone with the link" or to upload the files. Never try to sign in or use cookies or tokens.
- Downloaded media goes into the job folder. Then use video-contact-sheets and audio-transcribe on it.
- For Google Drive or OneDrive personal links, use the connector (DownloadFile) if one is connected.
