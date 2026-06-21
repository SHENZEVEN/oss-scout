# oss-scout 🧭

> 帮你找"你现在就能改"的开源 Issue —— 不需要 GitHub 历史、不需要懂英文。

<p align="center">
  <!-- TODO: 替换为实际 demo GIF -->
  <img src="demo.gif" alt="oss-scout demo" width="700">
</p>

---

## 这是什么

oss-scout 是一个 **AI 开源贡献导航器**。你告诉它你的情况（"我会 Python，上过数据结构，想做后端"），它帮你：

1. 🔍 从 GitHub 搜索匹配你水平的 Issue
2. 🧠 **翻译成中文** + 解释这个 Issue 在修什么
3. 📁 列出**涉及的文件**和每个文件的作用
4. 🎓 标注你需要先理解的**前置知识**（✅ 标注已掌握的）
5. 🔧 给出**大致的修改路径**
6. ⚠️ 提醒**常见陷阱**
7. 🔬 🆕 **审计仓库**：快速理解 clone 下来的项目结构

---

## 谁应该用这个

| 如果你… | oss-scout 适合你 |
|---------|:--:|
| CS 学生，想参与开源但不知道从哪下手 | ✅ |
| 能写代码，但 GitHub 上没什么项目 | ✅ 不需要 GitHub 历史 |
| 看得懂代码，但英文 Issue 读着费劲 | ✅ 每个 Issue 中英双语 |
| 找到 Issue 但不知道从哪个文件改起 | ✅ 审计 + 引导卡片 |
| 换过好几个 AI 工具（Claude/ChatGPT/Cursor） | ✅ 多形态支持 |

---

## 快速开始

```bash
git clone https://github.com/[你的用户名]/oss-scout
cd oss-scout
bash install.sh
```

在 Claude Code 中输入 `/oss-scout profile` 开始。

> 详细安装说明见 [docs/INSTALL.md](docs/INSTALL.md)

---

## 命令

| 命令 | 做什么 |
|------|--------|
| `/oss-scout profile` | 构建开发者画像（深度分层 + 偏好标签） |
| `/oss-scout find` | 搜索匹配的 Issue |
| `/oss-scout explain <url>` | 查看 Issue 引导卡片 |
| `/oss-scout audit <path>` | 🆕 审计已 clone 的仓库 |
| `/oss-scout track` | 标记 Issue 进度 |
| `/oss-scout next` | 换一批新 Issue |

详细说明见 [commands/](commands/)

---

## 三种形态

### 🅰️ Claude Code Skill（推荐）
对话式交互，零 API 调用。见上方命令。

### 🅱️ CLI（适合终端用户）
```bash
# 纯数据模式（免费）
python3 scout.py search --lang python --label "good first issue"

# AI 引导模式（需 LLM_API_KEY）
scout guide --lang python --profile "我会Python两年..."
```

### 🅲 复制 Prompt
把 `skill/SKILL.md` 复制到 ChatGPT / Kimi / DeepSeek 的 System Prompt 中使用。

---

## 画像构建（7 → 9 个问题）

| 轮次 | 问什么 | 新增 |
|------|--------|:--:|
| 基础 | 科班？编程多久？主要写什么？ | |
| 能力 | 上过什么课？最复杂项目？ | |
| 目标 | 开源目标？时间？避雷？深度？偏好？ | 🆕 |

新增：
- **深度分层** 🆕：explore（先看看）/ first-pr（提交 PR）/ deep-dive（持续贡献）
- **偏好标签** 🆕：prefer_tags / avoid_tags，像 `[backend, ai-app]` 这样结构化

---

## GitHub API 限额

| 模式 | 限额 | 设置 |
|------|------|------|
| 匿名 | 60 次/小时 | 无 |
| Token | 5000 次/小时 | `export GITHUB_TOKEN=ghp_xxxxx` |

> Token 创建: https://github.com/settings/tokens（不勾选任何权限）

---

## 文件结构

```
oss-scout/
├── skill/SKILL.md      # ⭐ 核心 System Prompt
├── scout.py            # CLI 辅助脚本
├── commands/           # 子命令说明
├── docs/               # 详细文档
├── install.sh          # 一键安装
├── README.md           # 本文件
├── CONTRIBUTING.md     # 贡献指南
└── LICENSE             # MIT
```

---

## License

MIT
