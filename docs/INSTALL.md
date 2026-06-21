# oss-scout 安装指南

## 前置条件

| 你需要 | 用途 | 必须？ |
|--------|------|:--:|
| [Claude Code](https://claude.ai/code) | Skill 运行环境 | ✅ 必须 |
| Python 3.8+ | CLI 模式（scout.py） | 可选 |
| GitHub Token | API 限额提升到 5000/h | 推荐 |

## 一键安装

```bash
bash install.sh
```

## 手动安装

### 1. 安装 Skill

```bash
mkdir -p ~/.claude/skills/oss-scout
cp skill/SKILL.md ~/.claude/skills/oss-scout/SKILL.md
```

### 2. 安装 CLI（可选）

```bash
# scout.py 零外部依赖（纯 Python 标准库）
python3 scout.py search --lang python

# 或 pip 安装（开发模式）
pip install -e .
```

### 3. 设置 GitHub Token（推荐）

```bash
# 创建 Token: https://github.com/settings/tokens
# 不需要勾选任何权限（只读公开数据）
export GITHUB_TOKEN=ghp_xxxxx
```

### 4. 设置 LLM API Key（可选，CLI AI 模式）

```bash
export LLM_API_KEY=sk-xxxxx
export LLM_API_BASE=https://apihub.agnes-ai.com/v1
export LLM_MODEL=agnes-2.0-flash
```

## 验证

```bash
# Skill
ls ~/.claude/skills/oss-scout/SKILL.md

# CLI
python3 scout.py search --lang python --limit 1
```

## 使用

在 Claude Code 中：
```
/oss-scout profile   → 构建画像
/oss-scout find      → 搜索 Issue
/oss-scout explain   → 查看引导卡片
/oss-scout audit     → 审计仓库
/oss-scout track     → 追踪进度
```
