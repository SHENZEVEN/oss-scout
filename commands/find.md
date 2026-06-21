# /oss-scout find — 搜索 Issue

## 做什么
根据画像搜索 GitHub 上匹配用户水平的 Issue，六维评分排序。

## 搜索策略
1. 按语言 + `good first issue` 标签
2. 按 `help wanted` + stars 范围过滤
3. 按 topic 方向搜索
4. 获取仓库健康度（star、活跃度、CONTRIBUTING.md）
5. 批量获取 star 数

## 六维评分
| 维度 | 权重 | 说明 |
|------|:--:|------|
| 难度匹配 | 25% | Issue 复杂度 vs 用户水平 |
| 技术匹配 | 25% | 技术栈重叠度 |
| 仓库健康度 | 15% | 项目活跃、非 fork/archived |
| 新人友好度 | 15% | CONTRIBUTING.md、maintainer 回复 |
| 投入匹配 | 10% | 预估耗时 vs 用户时间 |
| 学习价值 | 10% | 改完能学到什么 |

## 输出
5-8 个最匹配 Issue，按评分排序。每个含 star 数、预估耗时、匹配理由。

## 下一步
→ `/oss-scout explain <url>`
