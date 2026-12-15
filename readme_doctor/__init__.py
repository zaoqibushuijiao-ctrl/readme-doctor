"""readme-doctor: check README quality, score it, and suggest fixes."""

from .core import analyze_readme, fetch_readme, parse_repo_input

__version__ = "0.1.0"
__all__ = ["analyze_readme", "fetch_readme", "parse_repo_input", "__version__"]
