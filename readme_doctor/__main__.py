"""Allow ``python -m readme_doctor``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
