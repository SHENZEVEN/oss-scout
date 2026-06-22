# GitHub API 搜索指南

> 💡 **省事提示**：如果不想手写 curl，可以用打包好的 CLI 脚本 `python3 scripts/scout.py search --lang python --topics 8`，封装了以下所有搜索策略、限额检查、仓库信息获取。详见 [scripts/scout.py](../scripts/scout.py)。

## 目录
- 限额说明
- Token 配置
- 搜索策略
- 仓库信息获取
- 限额检查

---

## 限额说明

| 模式 | 限制 | 如何启用 |
|------|------|---------|
| 匿名 | 60 次/小时 | 不需要任何配置 |
| Token | 5000 次/小时 | `export GITHUB_TOKEN=ghp_xxxx` |

匿名 60 次/小时在实测中跑一轮多方向搜索（4 路搜索 + 几个仓库详情）就消耗过半。

**第一次使用时，如果用户没设 Token，搜索完立即提醒：**
> "GitHub API 还剩 X 次。建议创建 Token 提升限额：https://github.com/settings/tokens（不需要勾选任何权限，只读公开数据即可）。创建后运行 `export GITHUB_TOKEN=你的token`，下次搜索就不受限制了。"

---

## Token 配置

### 创建步骤（给用户看）
1. 打开 https://github.com/settings/tokens
2. 点 "Generate new token (classic)"
3. Note 填 "oss-scout"，Expiration 选 "No expiration"
4. **不要勾选任何权限复选框**（访问公开数据不需要权限）
5. 点 Generate，复制 token
6. 在终端执行 `export GITHUB_TOKEN=ghp_xxxx`

### 在 curl 中使用 Token
```bash
curl -s -H "Authorization: token $GITHUB_TOKEN" \
     -H "Accept: application/vnd.github.v3+json" \
     "https://api.github.com/search/issues?q=..."
```

---

## 搜索策略

### 策略 1：按语言 + 标签搜索
```bash
curl -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/search/issues?q=label:\"good+first+issue\"+language:<语言>+state:open+is:issue+no:assignee&sort=updated&order=desc&per_page=10"
```

### 策略 2：按 `help wanted` 搜索（排除过大的项目）
```bash
curl -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/search/issues?q=label:\"help+wanted\"+language:<语言>+state:open+is:issue+no:assignee+stars:10..5000&sort=updated&order=desc&per_page=10"
```

### 策略 3：按 topic 搜索（不限制语言）
```bash
curl -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/search/issues?q=label:\"good+first+issue\"+topic:<topic>+state:open+is:issue+no:assignee&sort=updated&order=desc&per_page=10"
```

---

## 仓库信息获取

### 获取仓库基础信息（含 Star 数）
```bash
curl -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/repos/<owner>/<repo>"
```
关键字段：`stargazers_count`（Star 数）、`updated_at`（最近活跃时间）、`archived`（是否归档）、`fork`（是否 fork）

### 获取 CONTRIBUTING.md
```bash
curl -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/repos/<owner>/<repo>/contents/CONTRIBUTING.md" | \
  python3 -c "import sys,json,base64; d=json.load(sys.stdin); print(base64.b64decode(d['content']).decode()[:500] if 'content' in d else '无 CONTRIBUTING.md')"
```

### 获取仓库顶层文件树
```bash
curl -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/repos/<owner>/<repo>/git/trees/HEAD?recursive=0"
```

---

## 限额检查

每轮搜索后检查剩余次数：
```bash
curl -I -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/search/issues?q=test&per_page=1" 2>&1 | \
  grep -i 'x-ratelimit-remaining'
```

如果 `X-RateLimit-Remaining` < 5，立即提醒用户设置 Token 或等待重置（查看 `X-RateLimit-Reset` 时间戳）。
