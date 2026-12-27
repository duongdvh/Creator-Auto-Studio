# Changelog

## V1.2.0 — Windows portable & BYOK integrations

- Added real provider adapters for OpenAI, Gemini, Anthropic, Gemini speech generation and OpenAI transcription.
- Added desktop YouTube OAuth PKCE/state with encrypted credentials and refresh; supported private resumable uploads.
- Added authorized Facebook Page Reels and TikTok inbox draft upload/status. Account and content review required before every API upload; no unattended public publishing.
- Persist remote references and uncertain outcomes; block duplicate/ambiguous retries, recover interrupted uploads.
- Added portable PyInstaller Windows x64 build, first-use verified FFmpeg download, release checksums and EXE quick-start guide.
- Added mocked API contracts, local OAuth callback test, existing Windows integration tests and source/EXE browser smoke. No live AI bills or actual social posts in CI.

## V1.1
- Local-first Flask UI, skills, DPAPI vault, FFmpeg, i18n and scheduler skeleton.
- Fixed render locking, missing artifact validation, scheduler recovery, frontend races and loopback checks.
- Windows CI passed 12 tests and skipped one non-Windows-only case.

