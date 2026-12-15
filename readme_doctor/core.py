"""Core README quality checks for readme-doctor.

Standard library only. The same check logic is mirrored in
``docs/index.html`` (pure JavaScript) so the CLI and the web version
agree on scores.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request

__all__ = [
    "DEMO_README",
    "analyze_readme",
    "grade_for",
    "parse_repo_input",
    "fetch_readme",
    "render_text",
    "render_markdown",
    "render_json",
]

# ---------------------------------------------------------------------------
# Demo README: deliberately mediocre so --demo shows real suggestions.
# ---------------------------------------------------------------------------

DEMO_README = """# my-cool-tool

A small tool that does something useful for your daily workflow.

## Features

- Fast and lightweight
- Works offline
- Simple command line interface

## Install

    pip install my-cool-tool

## Usage

    my-cool-tool input.txt --output result.txt

That is all for now. More documentation coming soon.
"""

# ---------------------------------------------------------------------------
# Check definitions: (id, max_points, label_en, label_zh, advice_en, advice_zh)
# Weights sum to 100.
# ---------------------------------------------------------------------------

_CHECKS = [
    (
        "title",
        10,
        "Title (H1 heading)",
        "标题（一级标题）",
        "Add a top-level heading: `# project-name` on the first line.",
        "在第一行加一级标题：`# 项目名`。",
    ),
    (
        "intro",
        12,
        "One-line introduction",
        "一句话介绍",
        "Add a short paragraph right under the title saying what the project "
        "does and who it is for (at least ~30 characters).",
        "在标题下面加一段简短介绍，说明这个项目做什么、给谁用（至少约 30 个字）。",
    ),
    (
        "install",
        15,
        "Installation steps",
        "安装步骤",
        "Add an `## Install` / `## 安装` section with the exact command, "
        "e.g. `pip install your-package`.",
        "加一个 `## 安装`（或 `## Install`）小节，写明确切的安装命令，"
        "例如 `pip install 你的包名`。",
    ),
    (
        "usage",
        15,
        "Usage example / code block",
        "用法示例 / 代码块",
        "Add an `## Usage` / `## 用法` section with a copy-pasteable code "
        "block showing a real example.",
        "加一个 `## 用法`（或 `## Usage`）小节，放一段可直接复制运行的"
        "代码块示例。",
    ),
    (
        "license",
        10,
        "License",
        "许可证",
        "State the license (e.g. `## License` + `MIT`) and ship a LICENSE "
        "file, so people know they may use your code.",
        "写明许可证（例如 `## 许可证` + `MIT`），并附上 LICENSE 文件，"
        "让别人知道能不能用你的代码。",
    ),
    (
        "badges_screenshot",
        8,
        "Badges or screenshot",
        "徽章或截图",
        "Add a badge (shields.io) or a screenshot/GIF near the top so "
        "visitors see the project is alive and what it looks like.",
        "在顶部加徽章（shields.io）或截图/GIF，让访客一眼看到项目状态"
        "和实际效果。",
    ),
    (
        "contributing",
        7,
        "Contributing guide link",
        "贡献指南链接",
        "Link a CONTRIBUTING.md (or a `## Contributing` / `## 贡献` "
        "section) so people know how to help.",
        "链接 CONTRIBUTING.md（或加 `## 贡献` 小节），告诉别人怎么参与。",
    ),
    (
        "faq_docs",
        8,
        "FAQ / documentation link",
        "FAQ / 文档链接",
        "Link fuller docs, a tutorial, or an FAQ (`## FAQ` / `## 常见问题`) "
        "for questions the README cannot cover.",
        "链接更完整的文档、教程或 FAQ（`## 常见问题`），回答 README "
        "里讲不完的问题。",
    ),
    (
        "features",
        8,
        "Feature list",
        "特性列表",
        "Add a `## Features` / `## 特性` section (or at least 3 bullet "
        "points) listing what the project can do.",
        "加一个 `## 特性`（或 `## Features`）小节（或至少 3 条列表），"
        "列出项目能做什么。",
    ),
    (
        "structure",
        7,
        "Structure (multiple H2 sections)",
        "结构（多个二级标题）",
        "Split the README into at least 3 `##` sections (e.g. Features / "
        "Install / Usage) so it is easy to scan.",
        "把 README 拆成至少 3 个 `##` 小节（例如 特性 / 安装 / 用法），"
        "方便快速浏览。",
    ),
]

_KEYWORDS = {
    "install": [
        "install", "installation", "setup", "getting started", "quick start",
        "quickstart", "安装", "快速开始", "上手", "部署",
    ],
    "usage": [
        "usage", "how to use", "example", "examples", "用法", "使用方法",
        "使用说明", "示例", "例子", "怎么用",
    ],
    "license": [
        "license", "licence", "mit license", "apache", "gpl", "bsd",
        "许可证", "开源协议", "授权协议",
    ],
    "contributing": [
        "contributing", "contribute", "贡献", "参与开发", "参与贡献",
    ],
    "faq_docs": [
        "faq", "frequently asked", "documentation", "docs", "tutorial",
        "常见问题", "文档", "教程", "使用手册",
    ],
    "features": [
        "features", "feature", "特性", "功能", "特点", "亮点",
    ],
}


def _contains_any(text_lower: str, keywords: list[str]) -> bool:
    return any(kw in text_lower for kw in keywords)


def _headings(text: str) -> list[tuple[int, str]]:
    """Return [(level, title)] for ATX headings outside code fences."""
    result = []
    in_fence = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if m:
            result.append((len(m.group(1)), m.group(2).strip()))
    return result


def _intro_text(text: str) -> str:
    """First real paragraph: skip title, badges, images, HTML, blanks."""
    in_fence = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence or not stripped:
            continue
        if stripped.startswith("#"):  # heading
            continue
        if stripped.startswith("![") or stripped.startswith("[!["):  # badge/image
            continue
        if stripped.startswith("<"):  # raw HTML (badges, <p align=center>...)
            continue
        if stripped.startswith("|") or stripped.startswith("---"):
            continue
        # Strip markdown emphasis/links for a fair length count.
        cleaned = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", stripped)
        cleaned = cleaned.replace("*", "").replace("`", "").strip()
        if cleaned:
            return cleaned
    return ""


def grade_for(score: int) -> tuple[str, str, str]:
    """Return (letter, label_en, label_zh) for a 0-100 score."""
    if score >= 90:
        return ("A", "Excellent", "优秀")
    if score >= 80:
        return ("B", "Good", "良好")
    if score >= 65:
        return ("C", "Fair", "及格")
    if score >= 50:
        return ("D", "Weak", "较弱")
    return ("F", "Poor", "很差")


def analyze_readme(text: str, source: str = "") -> dict:
    """Score README markdown text. Returns a JSON-serializable dict."""
    text = text or ""
    lower = text.lower()
    headings = _headings(text)
    h1 = [t for lvl, t in headings if lvl == 1]
    h2 = [t for lvl, t in headings if lvl == 2]
    intro = _intro_text(text)
    has_code_block = bool(
        re.search(r"^```", text, re.MULTILINE)
        or re.search(r"^(?: {4}|\t)\S", text, re.MULTILINE)
    )
    bullets = len(re.findall(r"^\s*[-*+]\s+\S", text, re.MULTILINE))
    has_image = bool(
        re.search(r"!\[[^\]]*\]\([^)]+\)", text)
        or re.search(r"<img\b", lower)
        or "shields.io" in lower
        or "badge" in lower
    )

    earned: dict[str, int] = {}
    earned["title"] = 10 if h1 else 0
    # Intro: full points for a real sentence, half for a stub.
    earned["intro"] = 12 if len(intro) >= 30 else (6 if len(intro) >= 10 else 0)
    earned["install"] = 15 if _contains_any(lower, _KEYWORDS["install"]) else 0
    # Usage: 7 for a usage/example mention, 8 for an actual code block.
    earned["usage"] = (7 if _contains_any(lower, _KEYWORDS["usage"]) else 0) + (
        8 if has_code_block else 0
    )
    earned["license"] = 10 if _contains_any(lower, _KEYWORDS["license"]) else 0
    earned["badges_screenshot"] = 8 if has_image else 0
    earned["contributing"] = (
        7 if _contains_any(lower, _KEYWORDS["contributing"]) else 0
    )
    earned["faq_docs"] = 8 if _contains_any(lower, _KEYWORDS["faq_docs"]) else 0
    earned["features"] = (
        8 if (_contains_any(lower, _KEYWORDS["features"]) or bullets >= 3) else 0
    )
    earned["structure"] = 7 if len(h2) >= 3 else (4 if len(h2) == 2 else (2 if h2 else 0))

    checks = []
    for cid, max_points, label_en, label_zh, advice_en, advice_zh in _CHECKS:
        points = earned[cid]
        checks.append(
            {
                "id": cid,
                "label_en": label_en,
                "label_zh": label_zh,
                "points": points,
                "max_points": max_points,
                "passed": points == max_points,
                "advice_en": advice_en,
                "advice_zh": advice_zh,
            }
        )

    score = sum(c["points"] for c in checks)
    letter, grade_en, grade_zh = grade_for(score)
    return {
        "source": source,
        "score": score,
        "max_score": 100,
        "grade": letter,
        "grade_en": grade_en,
        "grade_zh": grade_zh,
        "checks": checks,
        "missing": [c["id"] for c in checks if not c["passed"]],
        "stats": {
            "characters": len(text),
            "lines": len(text.splitlines()),
            "h1_count": len(h1),
            "h2_count": len(h2),
            "bullet_count": bullets,
            "has_code_block": has_code_block,
        },
    }


# ---------------------------------------------------------------------------
# Fetching a README from GitHub
# ---------------------------------------------------------------------------

_REPO_RE = re.compile(r"^([\w.-]+)/([\w.-]+)$")
_URL_RE = re.compile(
    r"^(?:https?://)?(?:www\.)?github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?(?:[/?#].*)?$"
)


def parse_repo_input(value: str) -> tuple[str, str] | None:
    """Parse ``owner/repo`` or a GitHub URL into (owner, repo), else None."""
    value = (value or "").strip()
    m = _URL_RE.match(value)
    if m:
        return (m.group(1), m.group(2))
    m = _REPO_RE.match(value)
    if m and not value.lower().endswith((".md", ".txt", ".rst")):
        return (m.group(1), m.group(2))
    return None


def fetch_readme(owner: str, repo: str, token: str | None = None) -> str:
    """Fetch raw README text via the GitHub API.

    Uses ``GITHUB_TOKEN`` from the environment when *token* is not given.
    Raises RuntimeError with a human-readable message on failure.
    """
    token = token if token is not None else os.environ.get("GITHUB_TOKEN", "")
    url = f"https://api.github.com/repos/{owner}/{repo}/readme"
    headers = {
        "Accept": "application/vnd.github.raw+json",
        "User-Agent": "readme-doctor",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise RuntimeError(
                f"Not found: {owner}/{repo} (repo missing, private, or no README)"
            ) from exc
        if exc.code in (403, 429):
            raise RuntimeError(
                "GitHub API rate limit hit (or access denied). "
                "Set the GITHUB_TOKEN environment variable and retry."
            ) from exc
        raise RuntimeError(f"GitHub API error: HTTP {exc.code}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error: {exc.reason}") from exc


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

_STRINGS = {
    "en": {
        "title": "README Doctor report",
        "source": "Source",
        "score": "Score",
        "missing": "Missing / incomplete",
        "all_pass": "Nothing missing — this README covers every check. 🎉",
        "suggestions": "Suggestions",
        "check": "Check",
        "points": "Points",
        "status": "Status",
        "pass": "pass",
        "fail": "needs work",
    },
    "zh": {
        "title": "README Doctor 检查报告",
        "source": "来源",
        "score": "评分",
        "missing": "缺失 / 不完整",
        "all_pass": "没有缺失项——这份 README 通过了全部检查。🎉",
        "suggestions": "改进建议",
        "check": "检查项",
        "points": "得分",
        "status": "状态",
        "pass": "通过",
        "fail": "待改进",
    },
}


def _label(check: dict, lang: str) -> str:
    return check["label_zh"] if lang == "zh" else check["label_en"]


def _advice(check: dict, lang: str) -> str:
    return check["advice_zh"] if lang == "zh" else check["advice_en"]


def _grade_label(report: dict, lang: str) -> str:
    word = report["grade_zh"] if lang == "zh" else report["grade_en"]
    return f"{report['grade']} ({word})"


def render_text(report: dict, lang: str = "en") -> str:
    s = _STRINGS.get(lang, _STRINGS["en"])
    lines = [f"🩺 {s['title']}"]
    if report.get("source"):
        lines.append(f"{s['source']}: {report['source']}")
    lines.append(
        f"{s['score']}: {report['score']}/100  {_grade_label(report, lang)}"
    )
    lines.append("")
    for check in report["checks"]:
        mark = "✅" if check["passed"] else "❌"
        lines.append(
            f"{mark} {_label(check, lang)}: "
            f"{check['points']}/{check['max_points']}"
        )
    lines.append("")
    missing = [c for c in report["checks"] if not c["passed"]]
    if not missing:
        lines.append(s["all_pass"])
    else:
        lines.append(f"{s['missing']}: " + ", ".join(_label(c, lang) for c in missing))
        lines.append("")
        lines.append(f"{s['suggestions']}:")
        for check in missing:
            lines.append(f"- {_label(check, lang)}: {_advice(check, lang)}")
    return "\n".join(lines) + "\n"


def render_markdown(report: dict, lang: str = "en") -> str:
    s = _STRINGS.get(lang, _STRINGS["en"])
    lines = [f"# 🩺 {s['title']}", ""]
    if report.get("source"):
        lines.append(f"- {s['source']}: `{report['source']}`")
    lines.append(
        f"- {s['score']}: **{report['score']}/100** ({_grade_label(report, lang)})"
    )
    lines += [
        "",
        f"| {s['status']} | {s['check']} | {s['points']} |",
        "|---|---|---|",
    ]
    for check in report["checks"]:
        mark = "✅" if check["passed"] else "❌"
        lines.append(
            f"| {mark} | {_label(check, lang)} | "
            f"{check['points']}/{check['max_points']} |"
        )
    lines.append("")
    missing = [c for c in report["checks"] if not c["passed"]]
    if not missing:
        lines.append(s["all_pass"])
    else:
        lines.append(f"## {s['suggestions']}")
        lines.append("")
        for check in missing:
            lines.append(f"- **{_label(check, lang)}**: {_advice(check, lang)}")
    lines.append("")
    lines.append(
        "_Generated by [readme-doctor]"
        "(https://github.com/zaoqibushuijiao-ctrl/readme-doctor)._"
    )
    return "\n".join(lines) + "\n"


def render_json(report: dict, lang: str = "en") -> str:
    return json.dumps(report, ensure_ascii=False, indent=2) + "\n"
