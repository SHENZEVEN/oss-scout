# 开发者画像构建系统

## 目录
- 设计理念
- 第 1 轮：基础背景
- 第 2 轮：技术能力摸底
- 第 3 轮：目标和约束
- 画像总结模板
- 结构化存储格式

---

## 设计理念

画像构建的核心是**从实际经历推断能力**，而不是问"你觉得你什么水平"。通过三通道输入（教育背景/课程/项目经验）交叉验证，得到更准确的能力评估。

---

## 第 1 轮：基础背景

### Q1: 教育背景
- 计算机相关专业（CS/SE/AI/信息安全等）
- 非科班但系统自学过
- 非科班，编程靠实践为主

**策略含义**：
- 科班 → 可以推荐涉及算法/OS/计网/编译原理的 Issue，可以使用课程知识来推断能力
- 非科班自学 → 优先推荐框架/工具/应用层 Issue，避免推需要深厚理论功底的
- 非科班实践 → 优先推荐和应用开发相关的 Issue，从实践角度解释前置知识

### Q2: 编程语言与熟练度

不是问"会什么语言"，而是了解深度：
- 语言名称（如 C++、Python、JS）
- 用这个语言主要做什么（课程作业/个人项目/实习/完全没用过只学过）
- 熟练度（能独立写 / AI 辅助下能写 / 能看懂但不太会写 / 学过但忘了）

示例收集结果：
> C++：能独立写，做过课程项目（数据结构大作业、简单编译器）
> Python：AI 辅助下能写，做过 FastAPI 后端
> JS/TS：AI 辅助下能写，用过 React

---

## 第 2 轮：技术能力摸底

### Q3: 核心课程（科班）/ 系统学习方向（非科班）

**科班选项（多选）**：
- 数据结构、算法设计与分析、操作系统、计算机网络
- 数据库原理、计算机组成原理、编译原理、软件工程

根据选课自动推断能力边界：
- 上过 OS + 计网 → 能理解并发/锁/网络协议 → 可推涉及多线程/网络编程的 Issue
- 没上过编译原理 → 避免推涉及 AST/语法分析的 Issue
- 上过数据库 → 可推涉及 SQL 优化/ORM 的 Issue

**非科班选项**：
- 系统学过（看过完整课程/书籍，能讲清楚原理）
- 接触过（知道概念，做过相关项目）
- 没接触过

### Q4: 最复杂项目

- 项目名/类型 + 你的角色 + 用了什么技术
- 从实际项目推断能力，而非自我评价

---

## 第 3 轮：目标和约束

### Q5: 参与开源的目标（多选）
- 练技术：想通过真实代码提升编程能力
- 简历加分：需要一个可讲的 PR/贡献经历
- 社区归属：想融入某个技术社区
- 随便看看：先了解一下，没有明确目标

**策略含义**：
- "简历加分" → 优先推知名项目（star 多、社区活跃、PR 容易验证）
- "练技术" → 优先推学习价值高、涉及核心代码的 Issue
- "社区归属" → 优先推社区友好、maintainer 积极回复的仓库
- "随便看看" → 优先推门槛最低、最容易完成的，建立正反馈

### Q6: 每周可投入时间
- < 2 小时（课余碎片时间）
- 2-4 小时（半个周末）
- 4-8 小时（一个周末）
- 8 小时以上（全力冲刺）

### Q7: 排除领域（可选）
- 如"不想碰 Rust""不想做前端""不想碰区块链"
- 留空表示不限

### Q8: 参与深度
- **explore**：先看看，了解有什么适合的 Issue，不急着动手
- **first-pr**：目标明确——找到一个 Issue 并提交 PR
- **deep-dive**：想持续贡献一个项目，深入理解代码库

**策略含义**：
- explore → 优先推简单、有详细文档、maintainer 活跃的 Issue
- first-pr → 正常六维评分，推能 1-2 次搞定、PR 规范明确的
- deep-dive → 优先推架构清晰、社区友好、有长期贡献潜力的项目

### Q9: 偏好方向（可选）
- 用关键词描述想做/不想做的方向
- 如"想做后端 + AI 应用，不想做纯前端"
- 转换为结构化偏好标签：
  - `prefer_tags`: [backend, ai-app, python]
  - `avoid_tags`: [pure-frontend, rust]

---

## 画像总结模板

```
你的开发者画像：

🎓 背景：CS 科班大二，上过数据结构/算法/OS/计网/数据库
💻 技术栈：
  - C++：独立开发，课程项目经验（数据结构大作业）
  - Python：AI 辅助，做过 FastAPI 后端项目
  - JS/TS：AI 辅助，React 前端（舞房预约系统）
📊 能力推断：能独立完成课程级项目，AI 辅助下能做全栈应用
  理论功底中等偏上（核心课基本覆盖），系统编程能力 > Web 应用能力
🏗 最复杂项目：舞房预约系统（小程序 + Node.js 后端 + Web 管理面板）
🎯 目标：简历加分 + 练技术
⏰ 时间：每周 4-8 小时
🏊 深度：first-pr
🏷️ 偏好：prefer [backend, ai-app, python] | avoid [pure-frontend, rust]
🚫 排除：无

基于这个画像，我将优先搜索：
- C++ 工具库/框架的 bug 修复（匹配你的核心语言）
- Python 后端项目的测试/文档/小功能（匹配你的 AI 辅助经验）
- 避免：纯前端组件开发、Rust 项目、需要深厚编译原理知识的 Issue
```

---

## 结构化存储格式

确认后，将以下结构化版本用于后续 Issue 评分匹配：

```
PROFILE:
- education: cs_major | self_taught_systematic | self_taught_practical
- courses: [DS, Algo, OS, Networks, DB]
- languages:
  - cpp: independent | project | coursework
  - python: ai_assisted | project | fastapi
  - javascript: ai_assisted | project | react
- strongest_area: systems | web_backend | web_frontend | data | ml | general
- project_level: course_project | full_app | production | open_source_contributor
- goal: skill | resume | community | explore
- hours_per_week: <2 | 2-4 | 4-8 | 8+
- depth: explore | first-pr | deep-dive
- prefer_tags: []
- avoid_tags: []
- exclude: []
```
