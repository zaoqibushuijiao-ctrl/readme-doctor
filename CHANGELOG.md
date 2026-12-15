# Changelog

All notable changes to readme-doctor are documented here.

## [0.1.0] - 2026-12-15

### Added

- Initial release.
- README quality checks (10 items, 100 points): title, one-line
  introduction, installation steps, usage example / code block, license,
  badges or screenshot, contributing guide link, FAQ / documentation link,
  feature list, and structure (multiple H2 sections).
- English and Chinese keyword detection for every check.
- Score 0–100 with A–F grade, missing-item list, and per-item fix
  suggestions in English or Chinese (`--lang zh|en`).
- Check a local file, `owner/repo`, a full GitHub URL (via the GitHub API,
  honoring `GITHUB_TOKEN`), or stdin (`-`).
- Output formats: text, Markdown, and JSON (`--format`).
- Offline `--demo` with a built-in sample README.
- Phone-friendly web version in `docs/index.html` (pure JavaScript, same
  scoring logic as the CLI).
- Chinese README and tutorial (`README.zh-CN.md`, `TUTORIAL.zh-CN.md`).
