#!/usr/bin/env python3
"""oss-scout: GitHub Issue 搜索辅助脚本。

两种模式：
- 纯数据模式：只调 GitHub API，格式化输出。零成本，零依赖。
- AI 引导模式：接 LLM API，生成完整的中文引导卡片（Issue 翻译/涉及文件/前置知识/修改路径/常见坑）。

AI 模式需要设置 LLM_API_KEY 环境变量。
"""

import json
import os
import sys
import time
import urllib.request
import urllib.parse
import urllib.error
from typing import Optional


BASE = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HEADERS = {
    "Accept": "application/vnd.github.v3+json",
    "User-Agent": "oss-scout/0.1.0",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"


def _req(url: str) -> dict:
    """调 GitHub API，处理限流和错误。"""
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            remaining = resp.headers.get("X-RateLimit-Remaining", "?")
            if remaining != "?" and int(remaining) < 5:
                reset_at = int(resp.headers.get("X-RateLimit-Reset", "0"))
                wait = max(reset_at - int(time.time()), 0)
                print(f"⚠️ API 限额即将用完，{wait}s 后重置", file=sys.stderr)
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        if e.code == 403 and "rate limit" in str(e.read()):
            print("❌ GitHub API 限流。设置 GITHUB_TOKEN 环境变量提升限额。", file=sys.stderr)
            sys.exit(1)
        elif e.code == 404:
            return {}
        else:
            print(f"❌ HTTP {e.code}", file=sys.stderr)
            return {}
    except urllib.error.URLError as e:
        print(f"❌ 网络错误: {e.reason}", file=sys.stderr)
        return {}


def cmd_search(args: list[str]):
    """搜索 GitHub Issues。

    用法:
      scout search --lang python --label "good first issue" --limit 10
      scout search --topic web-framework --label "help wanted"
      scout search --query "memory leak" --lang rust
    """
    lang = ""
    label = "good first issue"
    topic = ""
    query = ""
    limit = 10

    i = 0
    while i < len(args):
        if args[i] == "--lang" and i + 1 < len(args):
            lang = args[i + 1]; i += 2
        elif args[i] == "--label" and i + 1 < len(args):
            label = args[i + 1]; i += 2
        elif args[i] == "--topic" and i + 1 < len(args):
            topic = args[i + 1]; i += 2
        elif args[i] == "--query" and i + 1 < len(args):
            query = args[i + 1]; i += 2
        elif args[i] == "--limit" and i + 1 < len(args):
            limit = int(args[i + 1]); i += 2
        else:
            i += 1

    # 构造搜索 query
    parts = [f'label:"{label}"', "state:open", "is:issue", "no:assignee"]
    if lang:
        parts.append(f"language:{lang}")
    if topic:
        parts.append(f"topic:{topic}")
    if query:
        parts.append(query)
    q = "+".join(p.replace(" ", "+") for p in parts)

    url = f"{BASE}/search/issues?q={q}&sort=updated&order=desc&per_page={limit}"
    data = _req(url)

    if not data or "items" not in data:
        print("未找到匹配的 Issue。")
        return

    print(f"找到 {data['total_count']} 个 Issue，展示前 {len(data['items'])} 个：\n")

    for idx, item in enumerate(data["items"], 1):
        repo = item["repository_url"].replace(f"{BASE}/repos/", "")
        labels = [lb["name"] for lb in item.get("labels", [])]
        print(f"{idx}. [{repo}#{item['number']}] {item['title']}")
        print(f"   标签: {', '.join(labels) if labels else '无'}")
        print(f"   {item['html_url']}")
        print(f"   创建: {item['created_at'][:10]}  更新: {item['updated_at'][:10]}")
        body = (item.get("body") or "无描述")[:200].replace("\n", " ")
        print(f"   摘要: {body}")
        print()


def cmd_repo(args: list[str]):
    """获取仓库信息。

    用法:
      scout repo owner/repo
    """
    if not args:
        print("用法: scout repo owner/repo", file=sys.stderr)
        return

    repo = args[0]
    data = _req(f"{BASE}/repos/{repo}")
    if not data:
        print(f"仓库 {repo} 未找到或无法访问。")
        return

    print(f"{'='*60}")
    print(f"{data['full_name']}  ⭐ {data['stargazers_count']}  🍴 {data['forks_count']}")
    print(f"{'='*60}")
    print(f"语言: {data.get('language', '未标注')}")
    print(f"描述: {data.get('description', '无')}")
    print(f"License: {data.get('license', {}).get('spdx_id', '无') if data.get('license') else '无'}")
    print(f"最近更新: {data['updated_at'][:10]}")
    print(f"Open Issues: {data['open_issues_count']}")
    print(f"Archived: {data.get('archived', False)}")
    print(f"Fork: {data.get('fork', False)}")

    # 检查新人友好信号
    has_contributing = _req(f"{BASE}/repos/{repo}/contents/CONTRIBUTING.md") != {}
    has_code_of_conduct = _req(f"{BASE}/repos/{repo}/contents/CODE_OF_CONDUCT.md") != {}
    print(f"\n新人友好信号:")
    print(f"  CONTRIBUTING.md: {'✅' if has_contributing else '❌'}")
    print(f"  CODE_OF_CONDUCT.md: {'✅' if has_code_of_conduct else '❌'}")

    # 最近 Issue 活动
    issues = _req(f"{BASE}/repos/{repo}/issues?state=open&per_page=5&sort=updated")
    if issues and isinstance(issues, list):
        print(f"\n最近活跃的 Issue:")
        for iss in issues[:5]:
            iss_labels = [lb["name"] for lb in iss.get("labels", [])]
            label_str = f" [{', '.join(iss_labels)}]" if iss_labels else ""
            print(f"  #{iss['number']}: {iss['title'][:80]}{label_str}  ({iss['updated_at'][:10]})")


def cmd_explain(args: list[str]):
    """获取 Issue 详情，用于生成引导卡片。

    用法:
      scout explain https://github.com/owner/repo/issues/123
      scout explain owner/repo/123
    """
    if not args:
        print("用法: scout explain <issue-url>", file=sys.stderr)
        return

    raw = args[0].rstrip("/")
    # 支持两种格式
    if raw.startswith("http"):
        parts = raw.replace("https://github.com/", "").split("/")
        if len(parts) >= 4:
            owner, repo, _, number = parts[0], parts[1], parts[2], parts[3]
        else:
            print("无法解析 URL", file=sys.stderr); return
    else:
        parts = raw.split("/")
        if len(parts) == 3:
            owner, repo, number = parts
        else:
            print("格式: owner/repo/number", file=sys.stderr); return

    # Issue 详情
    issue = _req(f"{BASE}/repos/{owner}/{repo}/issues/{number}")
    if not issue:
        print("Issue 未找到。"); return

    # 仓库文件树（顶层 + 一级子目录）
    tree = _req(f"{BASE}/repos/{owner}/{repo}/git/trees/HEAD?recursive=0")
    files = []
    if tree and "tree" in tree:
        files = [t["path"] + ("/" if t["type"] == "tree" else "") for t in tree["tree"]]

    # 输出
    print(f"仓库: {owner}/{repo}")
    print(f"Issue: #{number} — {issue['title']}")
    print(f"状态: {issue['state']}  创建: {issue['created_at'][:10]}  更新: {issue['updated_at'][:10]}")
    labels = [lb["name"] for lb in issue.get("labels", [])]
    print(f"标签: {', '.join(labels) if labels else '无'}")
    print(f"链接: {issue['html_url']}")
    print(f"\n── Issue 描述 ──")
    body = issue.get("body") or "（无描述）"
    print(body[:2000])
    print(f"\n── 仓库文件结构（顶层）──")
    print(", ".join(files[:30]) if files else "无法获取")

    # 如果有评论，显示前几条
    comments = _req(f"{BASE}/repos/{owner}/{repo}/issues/{number}/comments?per_page=3")
    if comments and isinstance(comments, list) and len(comments) > 0:
        print(f"\n── 最近 {len(comments)} 条评论 ──")
        for c in comments:
            user = c["user"]["login"]
            body = (c.get("body") or "")[:300].replace("\n", " ")
            print(f"  @{user}: {body}")


def cmd_profile(args: list[str]):
    """通过 GitHub 用户名获取用户画像数据。

    用法:
      scout profile <github-username>
    """
    if not args:
        print("用法: scout profile <github-username>", file=sys.stderr)
        return

    username = args[0]
    user = _req(f"{BASE}/users/{username}")
    if not user:
        print(f"用户 {username} 未找到。"); return

    repos = _req(f"{BASE}/users/{username}/repos?per_page=30&sort=updated")
    if not repos or not isinstance(repos, list):
        repos = []

    print(f"GitHub 用户: {username}")
    print(f"名称: {user.get('name', '未设置')}")
    print(f"Bio: {user.get('bio', '未设置')}")
    print(f"公开仓库: {user.get('public_repos', 0)}")
    print(f"Followers: {user.get('followers', 0)}")
    print(f"账号创建: {user.get('created_at', '')[:10]}")

    if repos:
        languages = {}
        topics = set()
        total_stars = 0
        has_recent_commits = False
        recent_repo = ""

        for r in repos[:30]:
            lang = r.get("language") or ""
            if lang:
                languages[lang] = languages.get(lang, 0) + 1
            if r.get("topics"):
                topics.update(r["topics"])
            total_stars += r.get("stargazers_count", 0)
            if r["updated_at"] > "2025-01-01":
                has_recent_commits = True
                if not recent_repo:
                    recent_repo = r["full_name"]

        print(f"\n语言分布: {dict(sorted(languages.items(), key=lambda x: -x[1])[:5])}")
        print(f"总 Star 数: {total_stars}")
        print(f"主题标签: {list(topics)[:10]}")
        print(f"最近活跃: {'✅ 是' if has_recent_commits else '❌ 否'}")
        if recent_repo:
            print(f"最近更新仓库: {recent_repo}")


def cmd_audit(args: list[str]):
    """审计本地仓库结构。

    用法:
      scout audit --repo /path/to/repo [--out reports/]
    """
    import os as _os
    repo_path = ""
    out_dir = "."

    i = 0
    while i < len(args):
        if args[i] == "--repo" and i + 1 < len(args):
            repo_path = args[i + 1]; i += 2
        elif args[i] == "--out" and i + 1 < len(args):
            out_dir = args[i + 1]; i += 2
        else:
            i += 1

    if not repo_path or not _os.path.isdir(repo_path):
        print("用法: scout audit --repo /path/to/repo [--out reports/]", file=sys.stderr)
        print("错误: 请提供有效的仓库路径", file=sys.stderr)
        return

    repo_name = _os.path.basename(repo_path.rstrip("/\\"))

    # 收集文件树
    tree_lines = []
    for root, dirs, files in _os.walk(repo_path):
        # 跳过 .git 和 __pycache__
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", ".venv", "venv", "__pycache__")]
        level = root.replace(repo_path, "").count(_os.sep)
        indent = "  " * level
        tree_lines.append(f"{indent}{_os.path.basename(root) or repo_name}/")
        sub_indent = "  " * (level + 1)
        for f in sorted(files)[:15]:
            tree_lines.append(f"{sub_indent}{f}")
        if len(files) > 15:
            tree_lines.append(f"{sub_indent}... ({len(files) - 15} more)")

    tree_text = "\n".join(tree_lines[:80])

    # 识别入口文件
    entry_patterns = {
        "Python": ["main.py", "app.py", "manage.py", "cli.py", "setup.py"],
        "JavaScript/Node": ["index.js", "app.js", "server.js", "main.js"],
        "TypeScript": ["index.ts", "app.ts", "main.ts"],
        "Go": ["main.go", "cmd/"],
        "Rust": ["main.rs", "lib.rs"],
        "Java": ["Main.java", "Application.java"],
    }
    entries = []
    for lang, patterns in entry_patterns.items():
        for pat in patterns:
            if pat.endswith("/"):
                if _os.path.isdir(_os.path.join(repo_path, pat)):
                    entries.append(f"{lang}: {pat}")
            elif _os.path.isfile(_os.path.join(repo_path, pat)):
                entries.append(f"{lang}: {pat}")

    # 识别依赖文件
    dep_files = ["requirements.txt", "package.json", "go.mod", "Cargo.toml",
                 "pom.xml", "build.gradle", "Gemfile", "pyproject.toml", "setup.py"]
    deps = [f for f in dep_files if _os.path.isfile(_os.path.join(repo_path, f))]

    # 识别测试目录
    test_dirs = ["tests", "test", "__tests__", "spec", "test_suite"]
    tests = [d for d in test_dirs if _os.path.isdir(_os.path.join(repo_path, d))]

    # 识别文档
    doc_files = ["README.md", "CONTRIBUTING.md", "CHANGELOG.md", "CODE_OF_CONDUCT.md",
                 "CONTRIBUTING.rst", "README.rst"]
    docs_found = [f for f in doc_files if _os.path.isfile(_os.path.join(repo_path, f))]

    # 输出
    print(f"{'='*60}")
    print(f"📋 仓库审计: {repo_name}")
    print(f"{'='*60}")
    print(f"\n📁 文件树概览（顶层）:")
    print(tree_text)
    print(f"\n🚪 入口文件:")
    for e in entries[:10]:
        print(f"  - {e}")
    if not entries:
        print("  （未识别到标准入口文件）")
    print(f"\n📦 依赖文件: {', '.join(deps) if deps else '（未识别）'}")
    print(f"\n🧪 测试目录: {', '.join(tests) if tests else '（未发现）'}")
    print(f"\n📖 文档: {', '.join(docs_found) if docs_found else '（未发现）'}")

    # 如果有 CONTRIBUTING.md，读取前 500 字
    contributing = _os.path.join(repo_path, "CONTRIBUTING.md")
    if _os.path.isfile(contributing):
        with open(contributing, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read(500)
        print(f"\n📖 CONTRIBUTING.md 摘要:")
        print(content[:500])

    # 保存到文件
    if out_dir != ".":
        _os.makedirs(out_dir, exist_ok=True)
        out_file = _os.path.join(out_dir, f"audit-{repo_name}.txt")
        # 简单输出重定向
        print(f"\n📁 审计结果已输出（--out 保存功能待完整实现）")


def _call_llm(system_prompt: str, user_prompt: str) -> str:
    """调用 LLM API 生成引导内容。"""
    api_key = os.environ.get("LLM_API_KEY", "")
    api_base = os.environ.get("LLM_API_BASE", "https://apihub.agnes-ai.com/v1")
    model = os.environ.get("LLM_MODEL", "agnes-2.0-flash")

    if not api_key:
        return ""

    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
    }).encode()

    url = f"{api_base.rstrip('/')}/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    try:
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
            return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"[LLM 调用失败: {e}]"


GUIDE_SYSTEM_PROMPT = """你是开源贡献导航专家。你的任务是根据用户画像和 GitHub Issue 数据，
生成中文引导卡片，帮助用户判断这个 Issue 是否适合自己。

对每个 Issue 输出：

### 📋 Issue #[number]: [title]
📦 **owner/repo** ⭐ [stars]
🎯 匹配度: [X]% | ⏱ 预估: [X]h | 📊 难度: [入门/中等/困难]

📖 **中文摘要**：[2-3句话解释这个 Issue 在修什么]

📁 **涉及文件**：[根据文件树推测，列出可能涉及的文件和各自作用]

🧠 **你需要先理解**：[2-3个前置知识，结合用户画像标注哪些已掌握]

🔧 **大致修改路径**：[3-5步]

⚠️ **常见陷阱**：[1-2个]

💪 **为什么适合你**：[一句话匹配理由]

---

输出全部 Issue 后，附一段总结：推荐从哪个 Issue 开始，为什么。"""


def cmd_guide(args: list[str]):
    """AI 引导模式：搜索 Issue + LLM 生成引导卡片。

    用法:
      scout guide --lang python --label "good first issue"
      scout guide --issue https://github.com/owner/repo/issues/123
      scout guide --lang python --profile "我会Python两年，能独立做课设"
    """
    lang = ""
    label = "good first issue"
    topic = ""
    limit = 5
    issue_url = ""
    profile = ""

    i = 0
    while i < len(args):
        if args[i] == "--lang" and i + 1 < len(args):
            lang = args[i + 1]; i += 2
        elif args[i] == "--label" and i + 1 < len(args):
            label = args[i + 1]; i += 2
        elif args[i] == "--topic" and i + 1 < len(args):
            topic = args[i + 1]; i += 2
        elif args[i] == "--limit" and i + 1 < len(args):
            limit = int(args[i + 1]); i += 2
        elif args[i] == "--issue" and i + 1 < len(args):
            issue_url = args[i + 1]; i += 2
        elif args[i] == "--profile" and i + 1 < len(args):
            profile = args[i + 1]; i += 2
        else:
            i += 1

    # 模式 1：单 Issue 深度分析
    if issue_url:
        print("🔍 正在获取 Issue 数据...")
        raw = issue_url.rstrip("/")
        if raw.startswith("http"):
            parts = raw.replace("https://github.com/", "").split("/")
            if len(parts) >= 4:
                owner, repo, _, number = parts[0], parts[1], parts[2], parts[3]
            else:
                print("无法解析 URL"); return
        else:
            parts = raw.split("/")
            if len(parts) == 3:
                owner, repo, number = parts
            else:
                print("格式: owner/repo/number"); return

        issue = _req(f"{BASE}/repos/{owner}/{repo}/issues/{number}")
        if not issue:
            print("Issue 未找到。"); return

        repo_data = _req(f"{BASE}/repos/{owner}/{repo}")
        tree = _req(f"{BASE}/repos/{owner}/{repo}/git/trees/HEAD?recursive=0")
        files = [t["path"] for t in tree.get("tree", [])[:20]] if tree else []

        user_prompt = f"""用户画像：{profile or '未提供，请根据 Issue 难度做通用评估'}

仓库：{owner}/{repo}  ⭐ {repo_data.get('stargazers_count', '?')}
Issue #{number}：{issue.get('title', '')}
标签：{', '.join(lb['name'] for lb in issue.get('labels', []))}
描述：{(issue.get('body') or '无描述')[:1500]}

仓库文件结构（顶层）：{', '.join(files) if files else '无法获取'}

请为这个 Issue 生成引导卡片。"""

        print("\n🧠 正在生成引导卡片...")
        result = _call_llm(GUIDE_SYSTEM_PROMPT, user_prompt)
        if result:
            print(result)
        else:
            print("⚠️ 未设置 LLM_API_KEY，无法生成 AI 引导。")
            print("   设置方式: export LLM_API_KEY=sk-xxxxx")
            print(f"\n   Issue 链接: {issue['html_url']}")
            print(f"   标题: {issue['title']}")
            print(f"   描述: {(issue.get('body') or '无')[:500]}")
        return

    # 模式 2：搜索 + 批量引导
    print(f"🔍 正在搜索 Issue（语言={lang or '不限'}, 标签={label}）...")

    parts = [f'label:"{label}"', "state:open", "is:issue", "no:assignee"]
    if lang:
        parts.append(f"language:{lang}")
    if topic:
        parts.append(f"topic:{topic}")
    q = "+".join(p.replace(" ", "+") for p in parts)

    url = f"{BASE}/search/issues?q={q}&sort=updated&order=desc&per_page={limit}"
    data = _req(url)

    if not data or "items" not in data or not data["items"]:
        print("未找到匹配的 Issue。")
        return

    print(f"找到 {data['total_count']} 个，正在分析前 {len(data['items'])} 个...")

    # 构造批量分析 prompt
    issues_text = ""
    for idx, item in enumerate(data["items"], 1):
        repo_name = item["repository_url"].replace(f"{BASE}/repos/", "")
        labels = [lb["name"] for lb in item.get("labels", [])]
        issues_text += f"""
--- Issue {idx} ---
仓库: {repo_name}
标题: {item['title']}
标签: {', '.join(labels) if labels else '无'}
链接: {item['html_url']}
描述: {(item.get('body') or '无描述')[:400]}
"""

    user_prompt = f"""用户画像：{profile or '未提供，请根据 Issue 难度做通用评估'}

以下是从 GitHub 搜索到的 {len(data['items'])} 个 Issue：
{issues_text}

请为每个 Issue 评分排序，并生成引导卡片。按匹配度从高到低排列。
最后附一段总结：推荐从哪个 Issue 开始，为什么。"""

    print("\n🧠 正在生成引导卡片...")
    result = _call_llm(GUIDE_SYSTEM_PROMPT, user_prompt)
    if result:
        print(result)
    else:
        print("⚠️ 未设置 LLM_API_KEY，切换到纯数据模式：")
        for idx, item in enumerate(data["items"], 1):
            repo_name = item["repository_url"].replace(f"{BASE}/repos/", "")
            labels = [lb["name"] for lb in item.get("labels", [])]
            print(f"\n{idx}. [{repo_name}#{item['number']}] {item['title']}")
            print(f"   标签: {', '.join(labels) if labels else '无'}")
            print(f"   {item['html_url']}")
        print(f"\n💡 设置 LLM_API_KEY 即可获得 AI 引导: export LLM_API_KEY=sk-xxxxx")


HELP = """oss-scout v0.1.0 — GitHub Issue 搜索助手

用法:
  scout search  [--lang <语言>] [--label <标签>] [--topic <主题>] [--limit N]
  scout repo    <owner/repo>
  scout explain <issue-url | owner/repo/number>
  scout profile <github-username>
  scout audit   --repo /path/to/repo [--out reports/]
                🆕 审计本地仓库结构
  scout guide   [--lang <语言>] [--label <标签>] [--issue <url>] [--profile <描述>]
                (AI 引导模式。需设置 LLM_API_KEY 环境变量)

示例:
  # 纯数据（免费，不需要 Key）
  scout search --lang python --label "good first issue"
  scout repo fastapi/fastapi
  scout explain https://github.com/fastapi/fastapi/issues/342
  scout profile torvalds
  scout audit --repo ~/projects/my-app

  # AI 引导（需要 LLM_API_KEY）
  export LLM_API_KEY=sk-xxxxx
  scout guide --lang python
  scout guide --issue https://github.com/fastapi/fastapi/issues/342
  scout guide --lang python --profile "我会Python两年，能独立做课设"

提示:
  设置 GITHUB_TOKEN 可将 GitHub API 限额从 60/h 提升到 5000/h。
  设置 LLM_API_KEY 可启用 AI 引导模式（兼容 OpenAI / Agnes AI）。
"""


COMMANDS = {
    "search": cmd_search,
    "repo": cmd_repo,
    "explain": cmd_explain,
    "profile": cmd_profile,
    "audit": cmd_audit,
    "guide": cmd_guide,
    "help": lambda _: print(HELP),
}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(HELP)
        sys.exit(0)

    cmd = sys.argv[1]
    if cmd in COMMANDS:
        COMMANDS[cmd](sys.argv[2:])
    else:
        print(f"未知命令: {cmd}\n{HELP}", file=sys.stderr)
        sys.exit(1)
