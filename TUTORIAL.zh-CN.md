# readme-doctor 中文教程

`readme-doctor` 是一个检查 README 质量的小工具：给 README 打 0–100 分、
评 A–F 等级、列出缺什么、每一项怎么改。

- 🌐 网页版（手机能用）：https://zaoqibushuijiao-ctrl.github.io/readme-doctor/
- 🏠 项目主页：https://github.com/zaoqibushuijiao-ctrl/readme-doctor
- 🇬🇧 English README：[README.md](README.md)

## 一、网页版用法（最简单，手机就能用）

1. 打开网页版：https://zaoqibushuijiao-ctrl.github.io/readme-doctor/
2. 两种检查方式，二选一：
   - **粘贴文本**：把你的 README 全文粘贴到文本框，点「检查粘贴的文本」。
   - **填 GitHub 仓库**：输入 `owner/repo`（例如 `psf/black`）或完整的
     GitHub 链接，点「检查这个仓库」。网页会通过 GitHub API 读取该仓库的
     README 原文再检查。
3. 页面下方会显示总分、等级、每一项的得分，以及缺失项的改进建议。

网页版是纯前端 JavaScript，粘贴的文本不会上传到任何服务器；
检查仓库时只向 GitHub API 请求 README 原文。检查逻辑和命令行版一致，
同一份 README 两边分数相同。

> 小提示：不登录 GitHub API 约 60 次/小时。如果网页版提示请求太频繁，
> 等一会儿再试，或者改用粘贴文本的方式。

## 二、安装（命令行版）

需要 Python 3.10 或更高版本，无任何第三方依赖。

从源码安装：

```bash
git clone https://github.com/zaoqibushuijiao-ctrl/readme-doctor.git
cd readme-doctor
pip install -e .
```

装好后就有 `readme-doctor` 命令。也可以不安装，直接在源码目录里运行：

```bash
python -m readme_doctor --demo --lang zh
```

先跑一下离线示例，确认能用（不需要网络）：

```bash
readme-doctor --demo --lang zh
```

`--demo` 会检查一份内置的示例 README。它故意写得不完整，
所以你能看到「缺什么 + 怎么改」的完整报告长什么样。

## 三、检查本地文件

```bash
# 检查当前目录的 README.md，中文输出
readme-doctor README.md --lang zh

# 英文输出（默认）
readme-doctor README.md

# 检查任意路径的文件
readme-doctor docs/guide.md --lang zh

# 从标准输入读取（比如配合管道）
cat README.md | readme-doctor - --lang zh
```

输出格式有三种，用 `--format` 切换：

```bash
# 纯文本（默认），适合在终端看
readme-doctor README.md --lang zh --format text

# Markdown，适合贴到 GitHub issue / PR 里
readme-doctor README.md --lang zh --format markdown

# JSON，适合给脚本和 CI 用
readme-doctor README.md --format json
```

## 四、检查 GitHub 仓库

直接给 `owner/repo` 或完整链接即可，工具会通过 GitHub API
取该仓库 README 的原文再检查：

```bash
readme-doctor psf/black --lang zh
readme-doctor https://github.com/psf/black --lang zh
```

注意事项：

- 未设置令牌时，GitHub API 约 60 次/小时，只够偶尔查几个仓库。
- 设置环境变量 `GITHUB_TOKEN` 可以提高上限，也能检查你有权限的私有仓库：

  ```bash
  export GITHUB_TOKEN=你的令牌
  readme-doctor owner/private-repo --lang zh
  ```

- 仓库不存在、私有且无权限、或仓库里没有 README 时，会报错
  `Not found: owner/repo ...`。
- 触发限流时会提示设置 `GITHUB_TOKEN` 后重试。

## 五、检查项与评分说明

总分 100 分，10 个检查项，中英文关键词都认：

| 检查项 | 分值 | 怎么算通过 |
|---|---|---|
| 标题（一级标题） | 10 | 有 `# 项目名` 这样的一级标题 |
| 一句话介绍 | 12 | 标题后有一段至少约 30 字的介绍（10 字以上得一半分） |
| 安装步骤 | 15 | 出现 install / 安装 / 快速开始 等关键词 |
| 用法示例 / 代码块 | 15 | 用法/示例等关键词 7 分 + 有代码块 8 分 |
| 许可证 | 10 | 出现 license / MIT / 许可证 等关键词 |
| 徽章或截图 | 8 | 有图片、`<img>`、shields.io 徽章等 |
| 贡献指南链接 | 7 | 出现 contributing / 贡献 等关键词 |
| FAQ / 文档链接 | 8 | 出现 FAQ / 文档 / 教程 等关键词 |
| 特性列表 | 8 | 有特性/功能小节，或至少 3 条列表 |
| 结构（多个二级标题） | 7 | 至少 3 个 `##` 小节（2 个得 4 分，1 个得 2 分） |

等级划分：

| 等级 | 分数 | 含义 |
|---|---|---|
| A | ≥ 90 | 优秀 |
| B | ≥ 80 | 良好 |
| C | ≥ 65 | 及格 |
| D | ≥ 50 | 较弱 |
| F | < 50 | 很差 |

报告会逐项列出得分，并对每个没拿满的项目给出具体的改进建议。
把建议逐条做完，分数自然就上去了。本项目自己的 README 就是
按这套标准写的，可以拿它当参考：`readme-doctor README.md --lang zh`。

## 六、常见问题

**Q：分数高就代表 README 写得好吗？**
A：不完全是。这个工具只检查「读者会找的小节在不在」，不评价文笔和
内容对不对。分数高说明重要内容没缺；文字是否清楚、示例是否正确，
还是要自己把关。

**Q：我的 README 是中文的，会被误判吗？**
A：不会。安装、用法、许可证、贡献、常见问题、特性等中文关键词都认，
和英文同等有效。

**Q：检查 GitHub 仓库时报错 `Not found`？**
A：仓库不存在、是私有仓库且令牌无权限、或仓库里没有 README，
都会报这个错。先确认 `owner/repo` 拼写，再确认仓库是公开的。

**Q：报错说 API 限流（rate limit）怎么办？**
A：未登录约 60 次/小时。等一段时间再试，或设置 `GITHUB_TOKEN`
环境变量（见上文第四节）。网页版限流时可以改用粘贴文本。

**Q：能在 CI 里用吗？**
A：可以。用 `--format json` 拿到结构化结果，脚本里解析 `score`
字段即可。`--min-score` 直接让 CI 失败的功能在路线图里。

**Q：需要联网吗？**
A：检查本地文件和 `--demo` 完全离线。只有检查 GitHub 仓库时需要联网。

**Q：怎么参与贡献？**
A：看 [CONTRIBUTING.md](CONTRIBUTING.md)。跑测试：
`python -m unittest discover -s tests -v`。
