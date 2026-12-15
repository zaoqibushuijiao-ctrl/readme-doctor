# readme-doctor

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**你的 README 写得怎么样？readme-doctor 给它打 0–100 分，明确告诉你缺什么、
每一项怎么改——中英文输出都可以。**

English: [README.md](README.md) ·
📖 中文教程：[TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md) ·
🌐 网页版（手机能用）：https://zaoqibushuijiao-ctrl.github.io/readme-doctor/

代码写完了，README 决定别人会不会试用。没有安装步骤、没有用法示例、
没有许可证——访客几秒就走。`readme-doctor` 检查读者真正会找的那些内容，
给出具体的改进清单。结果是确定性的：不需要 AI 密钥、不需要账号、
纯 Python 标准库、零依赖。

## 特性

- **评分 + 等级**——0–100 分、A–F 等级，每一分来自哪个检查项都看得见
- **不只是分数，还有改进清单**——每个缺失项都附具体的修改建议，中英文都有
- **本地文件或 GitHub 仓库**——检查磁盘上的 `README.md`，或通过 GitHub API
  检查任意公开的 `owner/repo` / GitHub 链接
- **中英文关键词都认**——安装 / 用法 / 许可证 / 常见问题 和
  Install / Usage / License / FAQ 一样有效
- **三种输出格式**——纯文本、Markdown（贴到 issue 里）、JSON（给脚本和 CI 用）
- **离线示例**——`--demo` 检查内置的示例 README，不需要网络
- **零依赖**——只要 Python 3.10+ 标准库
- **手机友好的网页版**——在浏览器粘贴 README 文本或填 `owner/repo`，
  检查逻辑与命令行版一致

## 检查项

| 检查项 | 分值 |
|---|---|
| 标题（一级标题） | 10 |
| 一句话介绍 | 12 |
| 安装步骤 | 15 |
| 用法示例 / 代码块 | 15 |
| 许可证 | 10 |
| 徽章或截图 | 8 |
| 贡献指南链接 | 7 |
| FAQ / 文档链接 | 8 |
| 特性列表 | 8 |
| 结构（多个二级标题） | 7 |

等级：**A** ≥ 90 · **B** ≥ 80 · **C** ≥ 65 · **D** ≥ 50 · **F** < 50。

## 安装

```bash
pipx install readme-doctor   # 发布到 PyPI 后可用
# 或从源码安装：
git clone https://github.com/zaoqibushuijiao-ctrl/readme-doctor.git
cd readme-doctor && pip install -e .
```

需要 Python 3.10+，无任何依赖。检查 GitHub 仓库走 GitHub API：
未登录约 60 次/小时；设置环境变量 `GITHUB_TOKEN` 可以提高上限。

## 用法

```bash
# 检查本地文件
readme-doctor README.md --lang zh

# 检查任意公开 GitHub 仓库（也可以贴完整链接）
readme-doctor psf/black --lang zh
readme-doctor https://github.com/psf/black --lang zh

# Markdown 报告（贴到 issue）/ JSON（给脚本和 CI）
readme-doctor README.md --lang zh --format markdown
readme-doctor README.md --format json

# 离线示例：检查内置的示例 README
readme-doctor --demo --lang zh

# 不安装也可以：在源码目录里以模块方式运行
python -m readme_doctor --demo --lang zh
```

示例输出见 [examples/sample-report.md](examples/sample-report.md)
（由 demo 生成的完整示例报告）。

## 常见问题

**它会评价文笔或内容对不对吗？**
不会。它只检查读者会找的那些小节在不在（标题、介绍、安装、用法、
许可证……），中英文关键词都认。分数高说明重要内容没缺——文字写得好不好
还是靠你自己。

**能检查私有仓库吗？**
可以，设置 `GITHUB_TOKEN` 为有该仓库读取权限的令牌即可。
不设置令牌只能查公开仓库，约 60 次/小时。

**完整文档在哪？**
中文教程 [TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md) 讲了网页版用法、安装、
检查本地文件、检查 GitHub 仓库、检查项与评分说明和常见问题。
网页版地址：https://zaoqibushuijiao-ctrl.github.io/readme-doctor/。

## 路线图

- [ ] `--min-score` 参数，让 CI 在分数过低时失败
- [ ] 检查相对链接和图片地址是否真的有效
- [ ] 批量检查一串仓库
- [ ] 更多语言的关键词识别

## 贡献

欢迎提 issue 和 PR——尤其是新的检查项、更全的关键词表和翻译。
详见 [CONTRIBUTING.md](CONTRIBUTING.md)。
跑测试：`python -m unittest discover -s tests -v`。

## 许可证

MIT——见 [LICENSE](LICENSE)。
