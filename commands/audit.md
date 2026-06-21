# /oss-scout audit — 仓库审计 🆕

## 做什么
对已 clone 到本地的仓库进行快速审计，帮助理解代码结构。

## 审计内容
1. 文件树概览（主要目录和关键文件）
2. 入口文件识别（main.py / index.js / main.go 等）
3. 依赖分析（requirements.txt / package.json / go.mod）
4. 测试结构（tests/ 目录、测试框架）
5. 贡献指南摘要（CONTRIBUTING.md 关键信息）
6. 代码风格配置（.editorconfig / .prettierrc / linter 配置）

## 使用
```
/oss-scout audit /path/to/cloned/repo
```

## 输出
- `overview.md` — 仓库结构概览（中文）
- `audit.json` — 结构化审计数据

## CLI 方式
```bash
python3 scout.py audit --repo /path/to/repo --out reports/
```
