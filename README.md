# readme-doctor

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Is your README any good? readme-doctor scores it 0–100, tells you exactly
what is missing, and shows you how to fix each item — in English or Chinese.**

中文版：[README.zh-CN.md](README.zh-CN.md) ·
📖 Chinese tutorial: [TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md) ·
🌐 Web version (works on your phone): https://zaoqibushuijiao-ctrl.github.io/readme-doctor/

You wrote the code. Now the README decides whether anyone tries it.
Missing install steps, no usage example, no license — visitors leave in
seconds. `readme-doctor` checks the things readers actually look for and
gives you a concrete fix list, deterministically: no AI key, no account,
standard-library-only Python.

## Features

- **Score + grade** — 0–100 points and an A–F grade, with every point
  coming from a named check you can see
- **Fix list, not just a number** — each missing item comes with a
  concrete suggestion in English or Chinese
- **Local file or GitHub repo** — check `README.md` on disk, or any
  public `owner/repo` / GitHub URL via the GitHub API
- **Bilingual keyword detection** — Chinese headings like 安装 / 用法 /
  许可证 / 常见问题 count just like Install / Usage / License / FAQ
- **Three output formats** — plain text, Markdown (paste into an issue),
  or JSON (script it in CI)
- **Offline demo** — `--demo` checks a built-in sample README, no network
- **Zero dependencies** — Python 3.10+ standard library only
- **Phone-friendly web version** — paste README text or type
  `owner/repo` in the browser, same scoring logic as the CLI

## What it checks

| Check | Points |
|---|---|
| Title (H1 heading) | 10 |
| One-line introduction | 12 |
| Installation steps | 15 |
| Usage example / code block | 15 |
| License | 10 |
| Badges or screenshot | 8 |
| Contributing guide link | 7 |
| FAQ / documentation link | 8 |
| Feature list | 8 |
| Structure (multiple H2 sections) | 7 |

Grades: **A** ≥ 90 · **B** ≥ 80 · **C** ≥ 65 · **D** ≥ 50 · **F** < 50.

## Install

```bash
pipx install readme-doctor   # once published to PyPI
# or from source:
git clone https://github.com/zaoqibushuijiao-ctrl/readme-doctor.git
cd readme-doctor && pip install -e .
```

Requires Python 3.10+. No dependencies. Checking a GitHub repo uses the
GitHub API: unauthenticated requests allow ~60/hour; set the
`GITHUB_TOKEN` environment variable to raise the limit.

## Usage

```bash
# Check a local file
readme-doctor README.md

# Check any public GitHub repo (or paste the full URL)
readme-doctor psf/black
readme-doctor https://github.com/psf/black --lang zh

# Markdown report (paste into an issue) / JSON (for scripts and CI)
readme-doctor README.md --format markdown
readme-doctor README.md --format json

# Offline demo with a built-in sample README
readme-doctor --demo --lang zh

# No install? Run it as a module from the source tree
python -m readme_doctor --demo --lang zh
```

Example output:

```text
🩺 README Doctor report
Source: README.md
Score: 72/100  C (Fair)

✅ Title (H1 heading): 10/10
❌ License: 0/10
...
```

See [examples/sample-report.md](examples/sample-report.md) for a full
sample report generated from the demo.

## FAQ

**Does it judge writing quality or correctness?**
No. It checks for the presence of the sections readers look for
(title, intro, install, usage, license, …) using English and Chinese
keywords. A high score means nothing important is missing — the words
are still yours to write well.

**Can it check a private repo?**
Yes, if you set `GITHUB_TOKEN` to a token that can read that repo.
Without a token, only public repos work, at ~60 requests/hour.

**Where is the full documentation?**
The Chinese tutorial [TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md) covers the
web version, installation, checking local files and GitHub repos, the
scoring rules, and common questions. The web version lives at
https://zaoqibushuijiao-ctrl.github.io/readme-doctor/.

## Roadmap

- [ ] `--min-score` flag so CI can fail below a threshold
- [ ] Check relative links and image URLs actually resolve
- [ ] Batch-check a list of repos
- [ ] More languages for keyword detection

## Contributing

Issues and pull requests are welcome — especially new checks, better
keyword lists, and translations. See [CONTRIBUTING.md](CONTRIBUTING.md).
Run the tests with `python -m unittest discover -s tests -v`.

## License

MIT — see [LICENSE](LICENSE).
