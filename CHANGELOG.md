# Changelog

## V1.1 hardened skeleton — 2026-12-27

### Added
- Windows CI with Python unit/integration tests, DPAPI/FFmpeg checks, real Chromium smoke test and dependency audit.
- Bilingual Vietnamese/English README; local start and developer/test instructions.
- Security reporting guidance and Dependabot configuration.

### Fixed
- Unchanged edits no longer invalidate a completed render.
- Scheduler detects empty/missing artifacts before scheduling and requeueing; active items take priority in the queue.
- Job-lock status is calculated from the database rather than a capped list.
- Browser refreshes retain unchanged select options; simultaneous job selection and API interactions are guarded.
- Non-ASCII local request tokens fail safely; unknown settings are rejected; request size is bounded at Waitress.
- ZIP publishing writes to a temporary path and replaces the final ZIP only after success.

### Scope
- AI text generation and social publishing API adapters remain clearly labeled mock/stub.
- No production credentials, external publishing, or public network listener.

