#!/usr/bin/env python3
"""oss-scout 辅助脚本：GitHub Issue 搜索与仓库信息查询。

封装 GitHub API 调用，统一处理 Token、限额检查、多策略搜索。

用法:
    # 按语言搜索 good first issue
    python3 scout.py search --lang python --topics 3

    # 按技术方向搜索
    python3 scout.py search --topic backend --topics 5

    # 多方向组合搜索
    python3 scout.py search --lang python --prefer backend,ai-app --avoid frontend --topics 8

    # 查看仓库概览
    python3 scout.py repo owner/repo

    # 查看 API 限额状态
    python3 scout.py rate

Token 设置:
    export GITHUB_TOKEN=ghp_xxxx   # 提升限额到 5000/小时
    不设置也能用，匿名限额 60/小时
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
from urllib.parse import quote


# ── 配置 ──────────────────────────────────────────────
API_BASE = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HEADERS = {
    "Accept": "application/vnd.github.v3+json",
    "User-Agent": "oss-scout/1.0",
}
if TOKEN:
    HEADERS["Authorization"] = f"token {TOKEN}"


# ── API 调用封装 ──────────────────────────────────────
def api_get(url, timeout=15):
    """GET 请求 GitHub API，返回 (status, data, rate_remaining)。"""
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode())
            rate = resp.headers.get("X-RateLimit-Remaining", "?")
            return resp.status, data, rate
    except urllib.error.HTTPError as e:
        rate = e.headers.get("X-RateLimit-Remaining", "?") if e.headers else "?"
        return e.code, {"error": str(e)}, rate
    except urllib.error.URLError as e:
        return 0, {"error": f"网络错误: {e.reason}"}, "?"


def check_rate():
    """检查 API 限额状态。"""
    _, data, remaining = api_get(f"{API_BASE}/rate_limit")
    if "resources" in data:
        core = data["resources"]["core"]
        return {
            "remaining": core["remaining"],
            "limit": core["limit"],
            "reset": core["reset"],
        }
    return {"remaining": remaining, "limit": "?", "reset": "?"}


# ── 搜索策略 ──────────────────────────────────────────
def search_gfi(lang=None, topic=None, per_page=10):
    """策略 1：按 good first issue 标签搜索。"""
    query = 'label:"good first issue"+state:open+is:issue+no:assignee'
    if lang:
        query += f"+language:{lang}"
    if topic:
        query += f"+topic:{topic}"
    url = f"{API_BASE}/search/issues?q={quote(query)}&sort=updated&order=desc&per_page={per_page}"
    return api_get(url)


def search_help_wanted(lang=None, per_page=10):
    """策略 2：按 help wanted 搜索，排除过大/过小的项目。"""
    query = 'label:"help wanted"+state:open+is:issue+no:assignee+stars:10..5000'
    if lang:
        query += f"+language:{lang}"
    url = f"{API_BASE}/search/issues?q={quote(query)}&sort=updated&order=desc&per_page={per_page}"
    return api_get(url)


def get_repo_info(owner_repo):
    """获取仓库基础信息（star 数、活跃度、是否归档等）。"""
    url = f"{API_BASE}/repos/{owner_repo}"
    status, data, rate = api_get(url)
    if status == 200:
        return {
            "name": data.get("full_name"),
            "stars": data.get("stargazers_count", 0),
            "language": data.get("language"),
            "updated_at": data.get("updated_at"),
            "archived": data.get("archived", False),
            "fork": data.get("fork", False),
            "open_issues": data.get("open_issues_count", 0),
            "description": data.get("description", ""),
        }
    return {"error": data.get("error", "Unknown error")}


def get_contributing(owner_repo):
    """获取仓库的 CONTRIBUTING.md 内容（前 500 字）。"""
    url = f"{API_BASE}/repos/{owner_repo}/contents/CONTRIBUTING.md"
    status, data, rate = api_get(url)
    if status == 200 and "content" in data:
        import base64
        try:
            text = base64.b64decode(data["content"]).decode("utf-8")
            return text[:500]
        except Exception:
            return "（解码失败）"
    return None


# ── 格式化输出 ────────────────────────────────────────
def print_issue(issue, repo_info=None, index=1):
    """打印单个 Issue 的摘要信息。"""
    title = issue.get("title", "无标题")
    number = issue.get("number", "?")
    html_url = issue.get("html_url", "")
    labels = [l["name"] for l in issue.get("labels", [])]
    repo_url = issue.get("repository_url", "")
    repo_name = repo_url.replace(f"{API_BASE}/repos/", "") if repo_url else "?"

    stars = f"⭐ {repo_info['stars']}" if repo_info else "⭐ ?"
    label_str = ", ".join(labels) if labels else "无标签"

    print(f"\n{'─'*60}")
    print(f"  [{index}] {title[:80]}")
    print(f"  📦 {repo_name}  {stars}")
    print(f"  🏷️  {label_str}")
    print(f"  🔗 {html_url}")


def print_repo(repo):
    """打印仓库概览。"""
    if "error" in repo:
        print(f"❌ {repo['error']}")
        return
    print(f"\n📦 {repo['name']}")
    print(f"   ⭐ {repo['stars']}  |  📝 {repo['open_issues']} open issues")
    print(f"   🗣️  {repo['language'] or '未标注'}")
    print(f"   🕐 最近更新: {repo['updated_at']}")
    print(f"   📄 {repo['description'][:100]}")
    if repo["archived"]:
        print(f"   ⚠️  已归档")
    if repo["fork"]:
        print(f"   ⚠️  是 Fork 项目")


def print_rate():
    """打印 API 限额状态。"""
    rate = check_rate()
    remaining = rate["remaining"]
    limit = rate["limit"]
    import datetime
    reset_time = datetime.datetime.fromtimestamp(
        int(rate["reset"]) if rate["reset"] != "?" else 0
    ).strftime("%H:%M:%S") if rate["reset"] != "?" else "?"
    print(f"GitHub API 限额: {remaining}/{limit} 剩余, {reset_time} 重置")
    if isinstance(remaining, int) and remaining < 5:
        print("⚠️  限额即将耗尽！建议设置 GITHUB_TOKEN: export GITHUB_TOKEN=ghp_xxxx")


# ── 主命令 ────────────────────────────────────────────
def cmd_search(args):
    """搜索 Issue 主命令。"""
    print_rate()
    issues_found = []
    seen_urls = set()

    # 策略 1 + 策略 2：按语言搜
    if args.lang:
        print(f"\n🔍 策略1: good first issue + language:{args.lang}")
        _, data, _ = search_gfi(lang=args.lang, per_page=args.topics)
        if "items" in data:
            for item in data["items"]:
                if item["html_url"] not in seen_urls:
                    issues_found.append(item)
                    seen_urls.add(item["html_url"])

        print(f"🔍 策略2: help wanted + language:{args.lang}")
        _, data, _ = search_help_wanted(lang=args.lang, per_page=args.topics)
        if "items" in data:
            for item in data["items"]:
                if item["html_url"] not in seen_urls:
                    issues_found.append(item)
                    seen_urls.add(item["html_url"])

    # 策略 3：按 topic 搜
    if args.topic:
        print(f"\n🔍 策略3: good first issue + topic:{args.topic}")
        _, data, _ = search_gfi(topic=args.topic, per_page=args.topics)
        if "items" in data:
            for item in data["items"]:
                if item["html_url"] not in seen_urls:
                    issues_found.append(item)
                    seen_urls.add(item["html_url"])

    # 多偏好方向搜索
    if args.prefer:
        prefers = [p.strip() for p in args.prefer.split(",")]
        for pref in prefers:
            print(f"\n🔍 偏好搜索: good first issue + topic:{pref}")
            _, data, _ = search_gfi(topic=pref, per_page=args.topics // len(prefers) + 1)
            if "items" in data:
                for item in data["items"]:
                    if item["html_url"] not in seen_urls:
                        issues_found.append(item)
                        seen_urls.add(item["html_url"])

    # 输出结果
    print(f"\n{'='*60}")
    print(f"共找到 {len(issues_found)} 个候选 Issue（去重后）\n")

    limit = min(len(issues_found), args.topics)
    for i, issue in enumerate(issues_found[:limit]):
        # 获取仓库信息
        repo_url = issue.get("repository_url", "")
        repo_name = repo_url.replace(f"{API_BASE}/repos/", "") if repo_url else ""
        repo_info = get_repo_info(repo_name) if repo_name else None
        print_issue(issue, repo_info, i + 1)

    print(f"\n{'='*60}")
    print_rate()

    # 避免关键词检查
    if args.avoid:
        avoids = [a.strip().lower() for a in args.avoid.split(",")]
        filtered = []
        for issue in issues_found:
            text = json.dumps(issue).lower()
            if not any(a in text for a in avoids):
                filtered.append(issue)
        removed = len(issues_found) - len(filtered)
        if removed > 0:
            print(f"\n⚠️  已排除 {removed} 个匹配避免关键词的 Issue")
            issues_found[:] = filtered


def cmd_repo(args):
    """仓库查询命令。"""
    repo = get_repo_info(args.repo)
    print_repo(repo)

    # 检查 CONTRIBUTING.md
    contributing = get_contributing(args.repo)
    if contributing:
        print(f"\n📖 CONTRIBUTING.md (前500字):")
        print(f"   {contributing}")
    else:
        print(f"\n📖 无 CONTRIBUTING.md")

    print_rate()


def cmd_rate(args):
    """限额查询命令。"""
    print_rate()


# ── 入口 ──────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="oss-scout: GitHub Issue 搜索与仓库信息查询"
    )
    sub = parser.add_subparsers(dest="command")

    # search 子命令
    p_search = sub.add_parser("search", help="搜索 Issue")
    p_search.add_argument("--lang", help="编程语言（如 python, cpp, javascript）")
    p_search.add_argument("--topic", help="技术方向（如 backend, ai, devops）")
    p_search.add_argument("--prefer", help="偏好方向，逗号分隔（如 backend,ai-app）")
    p_search.add_argument("--avoid", help="避免方向，逗号分隔（如 frontend,rust）")
    p_search.add_argument("--topics", type=int, default=5, help="返回结果数量（默认5）")

    # repo 子命令
    p_repo = sub.add_parser("repo", help="查看仓库概览")
    p_repo.add_argument("repo", help="仓库名（如 owner/repo）")

    # rate 子命令
    sub.add_parser("rate", help="查看 API 限额")

    args = parser.parse_args()

    if args.command == "search":
        cmd_search(args)
    elif args.command == "repo":
        cmd_repo(args)
    elif args.command == "rate":
        cmd_rate(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
