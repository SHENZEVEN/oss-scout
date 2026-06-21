#!/usr/bin/env bash
set -e

echo "🧭 oss-scout — AI 开源贡献导航器"
echo "=================================="
echo ""

# ── 1. Install Skill ──────────────────────
SKILL_DIR="$HOME/.claude/skills/oss-scout"
mkdir -p "$SKILL_DIR"
cp skill/SKILL.md "$SKILL_DIR/SKILL.md"
echo "✅ Skill 已安装到 $SKILL_DIR"

# ── 2. Python CLI ──────────────────────────
echo ""
echo "── Python CLI ──"
if command -v python3 &>/dev/null; then
    echo "✅ python3 已可用"
    echo "   CLI 用法: python3 scout.py search --lang python"
else
    echo "⚠️  未检测到 python3，CLI 模式不可用。"
    echo "   Skill 模式（Claude Code）不受影响。"
fi

# ── 3. GitHub Token（可选）─────────────────
echo ""
echo "── GitHub API ──"
if [ -n "$GITHUB_TOKEN" ]; then
    echo "✅ GITHUB_TOKEN 已设置（限额 5000/h）"
else
    echo "💡 未设置 GITHUB_TOKEN（限额 60/h）"
    echo "   创建免费 Token: https://github.com/settings/tokens"
    echo "   export GITHUB_TOKEN=ghp_xxxxx"
fi

# ── 4. LLM API Key（可选，CLI AI 模式）────
echo ""
echo "── LLM API（可选）──"
if [ -n "$LLM_API_KEY" ]; then
    echo "✅ LLM_API_KEY 已设置（AI 引导模式可用）"
else
    echo "💡 未设置 LLM_API_KEY（CLI 纯数据模式仍可用）"
    echo "   AI 引导模式需要: export LLM_API_KEY=sk-xxxxx"
fi

echo ""
echo "=================================="
echo "安装完成！在 Claude Code 中输入 /oss-scout 开始使用。"
echo ""
echo "快速开始:"
echo "  /oss-scout profile   → 构建你的开发者画像"
echo "  /oss-scout find      → 搜索匹配的 Issue"
