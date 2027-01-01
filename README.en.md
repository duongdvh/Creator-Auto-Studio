<div align="right">
  <a href="README.md"><img src="https://img.shields.io/badge/Tiếng_Việt-red" alt="Tiếng Việt"></a>
  <a href="README.en.md"><img src="https://img.shields.io/badge/English-blue" alt="English"></a>
</div>

# Creator Auto Studio

Windows video rendering, AI skills and publishing workflow studio.


## Demo

<p align="center"><img src="docs/images/creator-release.jpg" width="880" alt="Creator Auto Studio"></p>

Existing release image.

[Open demo / view releases](https://github.com/duongdvh/Creator-Auto-Studio/releases)

## Table of contents

- [Introduction](#introduction)
- [Features](#features)
- [Technology](#technology)
- [System requirements and installation](#system-requirements-and-installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Directory structure](#directory-structure)
- [Testing](#testing)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [FAQ](#faq)
- [License and contact](#license-and-contact)

## Introduction

For creators assembling content from prompts and authorized assets, rendering locally and coordinating publication.

## Features

- Skills, BYOK AI drafts, local examples, optional Gemini speech and transcription.
- FFmpeg vertical 720×1280, subtitles, Quick Kit ZIP.
- SQLite, schedules/jitter, manual review; YouTube private, Facebook Page Reels and TikTok draft adapters; uploaded is not necessarily posted.
- Windows DPAPI and VI/EN UI.

## Technology

Python 3.11+, Flask, Waitress, SQLite, FFmpeg, PyInstaller, Windows DPAPI.

## System requirements and installation

Windows x64: download EXE from Releases if available; see [QUICK_START_EXE.md](QUICK_START_EXE.md). Source requires Python 3.11+ and Git. PowerShell:

```powershell
git clone https://github.com/duongdvh/Creator-Auto-Studio.git
cd Creator-Auto-Studio
.\start.bat
```

Open http://127.0.0.1:8765/. A Windows VPS may use its private desktop/RDP session; do not expose the loopback API to the Internet.

## Usage

Select/create a skill, review the draft, choose authorized assets, render, schedule, check status and confirm publication. Read [USER_GUIDE.md](USER_GUIDE.md) and [API_INTEGRATION.md](API_INTEGRATION.md).

## Configuration

Optional `CREATOR_STUDIO_DATA`, default `%LOCALAPPDATA%\CreatorAutoStudio`. Server `127.0.0.1:8765`. API keys/OAuth through UI/DPAPI vault, not Git; provider authorization required. Use permitted assets and reconcile unknown/failed uploads in official dashboards.

## Directory structure

- `desktop.py`
- `backend/`
- `frontend/`
- `i18n/`
- `skills/`
- `tests/`
- `QUICK_START_EXE.md`
- `API_INTEGRATION.md`
- `SECURITY.md`
- `THIRD_PARTY.md`

## Testing

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Roadmap

[CẦN BỔ SUNG] — official roadmap not confirmed.

## Contributing

Dedicated `CONTRIBUTING.md`: [CẦN BỔ SUNG]. Open an issue or PR, keep the scope focused, verify changes and do not commit tokens or private data.

## FAQ

**Does it automatically publish successfully everywhere?** No; provider tokens/scopes and processing matter. Uploaded/private/draft is not posted.

## License and contact

See the terms and scope in the [existing LICENSE](LICENSE). This documentation does not modify licensing or asset rights.

Repository owner / contact: [@duongdvh](https://github.com/duongdvh). Report issues via [Issues](https://github.com/duongdvh/Creator-Auto-Studio/issues).

**Detailed documentation before standardization:** [README.en.md](https://github.com/duongdvh/Creator-Auto-Studio/blob/14373fba451f5842e6f5a3364cad007099cb7ff6/README.en.md). Retained for advanced instructions and prior conventions; recheck against current source.
