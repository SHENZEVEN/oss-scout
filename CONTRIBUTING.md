# 贡献指南

欢迎为 oss-scout 贡献！

## 贡献方式

### 🐛 报告 Bug
描述：你做了什么、期望什么、实际发生了什么，附环境信息。

### 💡 提 Feature Request
描述场景和为什么现有方案不够。

### 🔧 改进 Skill Prompt
核心是 `skill/SKILL.md`。改进方向：
- **更准的评分算法**：六维评分的权重或标准优化
- **更好的引导卡片**：让 AI 生成的引导更实用
- **新搜索策略**：更聪明的 GitHub API 搜索 query

### 🔌 增强 CLI（scout.py）
- 新的子命令
- 更好的输出格式
- Python 包发布到 PyPI

## 项目结构

```
oss-scout/
├── skill/SKILL.md      # ⭐ 核心 System Prompt
├── scout.py            # CLI 辅助脚本
├── commands/           # 子命令说明
├── docs/               # 详细文档
├── README.md           # 项目首页
└── install.sh          # 一键安装
```

## 提交 PR

1. Fork → 创建 feature 分支 → 提交 → 推送 → 开 PR

## 许可证
MIT
