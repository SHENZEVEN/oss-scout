# oss-scout — 开源贡献导航专家

帮助开发者找到适合自己水平的 GitHub Issue，生成中文引导卡片（翻译 / 涉及文件 / 前置知识 / 修改路径 / 常见坑）。

## 适用对象

- 中国 CS 学生或初级开发者
- 英文阅读能力参差不齐
- 不需要 GitHub 历史记录
- 想参与开源但不知道从哪下手

## 快速开始

### 1. 构建画像

```
/oss-scout profile
```

按提示回答 3 轮问题（背景 → 能力 → 目标），生成你的开发者画像。

### 2. 搜索 Issue

```
/oss-scout find
```

### 3. 查看引导卡片

```
/oss-scout explain <issue-url>
```

## 所有命令

| 命令 | 做什么 |
|------|--------|
| `/oss-scout profile` | 构建开发者画像 |
| `/oss-scout find` | 搜索匹配的 Issue（六维评分排序） |
| `/oss-scout explain` | 查看 Issue 详细引导卡片 |
| `/oss-scout audit` | 审计已 clone 的仓库结构 |
| `/oss-scout track` | 标记 Issue 状态 |
| `/oss-scout next` | 换一批新的 |

## CLI 脚本

```bash
# 搜索 Python 后端方向的 good first issue
python3 scripts/scout.py search --lang python --prefer backend --topics 8

# 按技术方向搜索
python3 scripts/scout.py search --topic ai --topics 5

# 查看仓库概览
python3 scripts/scout.py repo owner/repo

# 查看 API 限额
python3 scripts/scout.py rate
```

自动读取 `GITHUB_TOKEN` 环境变量。

## GitHub API 限额

| 模式 | 限制 | 配置 |
|------|------|------|
| 匿名 | 60 次/小时 | 无需配置 |
| Token | 5000 次/小时 | `export GITHUB_TOKEN=ghp_xxxx` |

Token 创建：https://github.com/settings/tokens（**不需要勾选任何权限**，只读公开数据即可）。

## 六维评分

每个 Issue 按以下维度评分排序：

| 维度 | 权重 | 关注什么 |
|------|:--:|------|
| 难度匹配 | 25% | Issue 复杂度 vs 你的水平 |
| 技术匹配 | 25% | 技术栈重合度 |
| 仓库健康度 | 15% | 最近活跃、非归档、非 fork |
| 新人友好度 | 15% | 有 CONTRIBUTING.md、maintainer 回复 |
| 投入匹配 | 10% | 预估耗时 vs 你的可用时间 |
| 学习价值 | 10% | 改完能学到什么 |

## 文件结构

```
oss-scout/
├── SKILL.md
├── README.md                        # 本文件
├── scripts/
│   └── scout.py                     # Issue 搜索 CLI 脚本
└── references/
    ├── github-api.md                # GitHub API 搜索策略
    ├── profile-system.md            # 画像构建详细流程
    └── test-cases.md                # 测试用例
```
