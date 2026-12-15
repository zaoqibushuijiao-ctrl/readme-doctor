"""Tests for readme_doctor.core (unittest, standard library only)."""

import json
import unittest

from readme_doctor.core import (
    DEMO_README,
    analyze_readme,
    grade_for,
    parse_repo_input,
    render_json,
    render_markdown,
    render_text,
)

GOOD_README = """# awesome-tool

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)

Awesome-tool turns messy input files into clean reports in one command,
for people who do not want to write glue scripts.

## Features

- Fast, offline, zero dependencies
- Text, Markdown and JSON output
- Chinese and English interface

## Install

    pip install awesome-tool

## Usage

    awesome-tool input.txt --format markdown

## FAQ

See the full documentation and tutorial for more examples.

## Contributing

See CONTRIBUTING.md — issues and pull requests are welcome.

## License

MIT
"""

CHINESE_README = """# 我的小工具

这是一个帮你整理文件的命令行小工具，适合不想写脚本的普通用户直接使用。

## 特性

- 速度快，离线可用
- 输出中文报告
- 零依赖

## 安装

    pip install my-tool

## 用法

    my-tool 文件.txt

## 常见问题

完整教程和文档见项目主页。

## 贡献

欢迎提交 issue 和 PR，详见 CONTRIBUTING.md。

## 许可证

MIT
"""

BAD_README = "hello world\n"


def check_by_id(report, check_id):
    return next(c for c in report["checks"] if c["id"] == check_id)


class TestAnalyzeReadme(unittest.TestCase):
    def test_good_readme_scores_high(self):
        report = analyze_readme(GOOD_README, source="test")
        self.assertGreaterEqual(report["score"], 90)
        self.assertEqual(report["grade"], "A")
        self.assertEqual(report["missing"], [])

    def test_empty_readme_scores_zero(self):
        report = analyze_readme("")
        self.assertEqual(report["score"], 0)
        self.assertEqual(report["grade"], "F")
        self.assertEqual(len(report["missing"]), len(report["checks"]))

    def test_bad_readme_scores_low(self):
        report = analyze_readme(BAD_README)
        self.assertLess(report["score"], 50)
        self.assertIn("title", report["missing"])
        self.assertIn("install", report["missing"])
        self.assertIn("license", report["missing"])

    def test_chinese_keywords_recognized(self):
        report = analyze_readme(CHINESE_README)
        # Everything except badges/screenshot should pass.
        self.assertEqual(report["missing"], ["badges_screenshot"])
        self.assertGreaterEqual(report["score"], 90)
        for cid in ("install", "usage", "license", "contributing",
                    "faq_docs", "features"):
            self.assertTrue(check_by_id(report, cid)["passed"], cid)

    def test_missing_items_have_advice_in_both_languages(self):
        report = analyze_readme(BAD_README)
        for check in report["checks"]:
            if not check["passed"]:
                self.assertTrue(check["advice_en"])
                self.assertTrue(check["advice_zh"])
        text_zh = render_text(report, lang="zh")
        self.assertIn("改进建议", text_zh)
        self.assertIn("安装步骤", text_zh)
        text_en = render_text(report, lang="en")
        self.assertIn("Suggestions", text_en)

    def test_weights_sum_to_100(self):
        report = analyze_readme(GOOD_README)
        self.assertEqual(sum(c["max_points"] for c in report["checks"]), 100)
        self.assertLessEqual(report["score"], 100)

    def test_partial_usage_credit(self):
        only_code = "# t\n\n```\nrun it\n```\n"
        report = analyze_readme(only_code)
        usage = check_by_id(report, "usage")
        self.assertEqual(usage["points"], 8)  # code block, no usage wording
        self.assertFalse(usage["passed"])

    def test_demo_readme_is_mediocre(self):
        report = analyze_readme(DEMO_README)
        self.assertGreaterEqual(report["score"], 50)
        self.assertLess(report["score"], 90)
        self.assertIn("license", report["missing"])

    def test_grade_boundaries(self):
        self.assertEqual(grade_for(90)[0], "A")
        self.assertEqual(grade_for(80)[0], "B")
        self.assertEqual(grade_for(65)[0], "C")
        self.assertEqual(grade_for(50)[0], "D")
        self.assertEqual(grade_for(49)[0], "F")


class TestParseRepoInput(unittest.TestCase):
    def test_owner_repo(self):
        self.assertEqual(parse_repo_input("psf/black"), ("psf", "black"))

    def test_github_url(self):
        self.assertEqual(
            parse_repo_input("https://github.com/psf/black"),
            ("psf", "black"),
        )
        self.assertEqual(
            parse_repo_input("https://github.com/psf/black.git"),
            ("psf", "black"),
        )
        self.assertEqual(
            parse_repo_input("github.com/psf/black/tree/main"),
            ("psf", "black"),
        )

    def test_local_path_is_not_a_repo(self):
        self.assertIsNone(parse_repo_input("README.md"))
        self.assertIsNone(parse_repo_input("docs/guide.md"))
        self.assertIsNone(parse_repo_input("not a repo"))


class TestRenderers(unittest.TestCase):
    def test_markdown_and_json(self):
        report = analyze_readme(GOOD_README, source="demo")
        md = render_markdown(report, lang="zh")
        self.assertIn("评分", md)
        self.assertIn("|", md)
        data = json.loads(render_json(report))
        self.assertEqual(data["score"], report["score"])
        self.assertEqual(data["source"], "demo")


if __name__ == "__main__":
    unittest.main()
