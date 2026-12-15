# Contributing to readme-doctor

Thanks for your interest! Issues and pull requests are welcome.

## Good first contributions

- New checks (e.g. broken relative links, table of contents, demo GIF)
- More keywords, especially for other languages
- Better fix suggestions and translations
- Web version (`docs/index.html`) improvements — keep its scoring logic
  in sync with `readme_doctor/core.py`

## Development

Requirements: Python 3.10+, no dependencies.

```bash
git clone https://github.com/zaoqibushuijiao-ctrl/readme-doctor.git
cd readme-doctor
python -m readme_doctor --demo --lang zh
python -m unittest discover -s tests -v
```

Please add or update tests in `tests/test_core.py` for any behavior
change, and keep the project standard-library-only.

## Pull requests

- One topic per PR, with a clear title.
- Mention how you tested the change.
- If you change scoring weights, update the tables in `README.md`,
  `README.zh-CN.md`, and `TUTORIAL.zh-CN.md` too.
