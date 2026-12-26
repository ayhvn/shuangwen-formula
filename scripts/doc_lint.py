#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""文档口径一致性检查（维护者用）。

用法：
    python scripts/run.py lint
    python scripts/run.py lint --json

检查：版本号一致、必需文件存在、脚本命令统一走 run.py、旧标签/旧退出码口径残留、
核心新文件被 SKILL.md 引用、Markdown 均为 UTF-8。
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED = [
    "SKILL.md", "README.md", "LICENSE", "CHANGELOG.md", "_meta.json",
    "references/rule-tiers.md", "references/chapter-card.md",
    "references/consistency-audit.md", "references/prompt-templates-extra.md",
    "scripts/run.py", "scripts/README.md", "scripts/check.py",
    "scripts/voice_check.py", "scripts/meta_check.py",
    "scripts/init_project.py", "scripts/selftest.py", "scripts/doc_lint.py",
]

REFERENCED_IN_SKILL = [
    "rule-tiers.md", "chapter-card.md",
    "consistency-audit.md", "prompt-templates-extra.md",
    "short-form-yanyan.md", "short-form-yanyan-reject.md",
    "scripts/README.md",
]

ALLOW_DEFAULT_PREF = {"CHANGELOG.md", "references/rule-tiers.md"}
ALLOW_OLD_EXIT = {"CHANGELOG.md"}
ALLOW_RELATIVE_CMD = {"CHANGELOG.md"}
ALLOW_HUMAN_WAIT = {"CHANGELOG.md", "references/fanqie-official-checklist.md",
                    "references/delivery-rules.md", "references/chapter-card.md"}


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8-sig") as f:
        return f.read()


def skill_version():
    s = read("SKILL.md")
    m = re.search(r"^version:\s*([0-9.]+)\s*$", s, re.M)
    return m.group(1) if m else None


def meta_version():
    try:
        import json as _json
        with open(os.path.join(ROOT, "_meta.json"), encoding="utf-8") as f:
            return _json.load(f).get("version")
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    issues, oks = [], []

    def issue(code, msg):
        issues.append({"code": code, "msg": msg})

    # 1. 版本
    sv, mv = skill_version(), meta_version()
    if not sv:
        issue("version", "SKILL.md frontmatter 缺少 version")
    if not mv:
        issue("version", "_meta.json 缺少 version 或无法解析")
    if sv and mv and sv != mv:
        issue("version", f"版本不一致：SKILL.md={sv}，_meta.json={mv}")
    if sv and mv and sv == mv:
        oks.append(f"版本一致：{sv}")

    # 2. 必需文件
    for p in REQUIRED:
        if not os.path.exists(os.path.join(ROOT, p)):
            issue("missing", f"缺少文件：{p}")
    if not issues:
        oks.append("必需文件齐全")

    # 3. 遍历 Markdown
    md_files = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
        for f in files:
            if f.endswith(".md"):
                md_files.append(os.path.relpath(os.path.join(base, f), ROOT).replace("\\", "/"))

    for rel in sorted(md_files):
        try:
            text = read(rel)
        except UnicodeDecodeError as e:
            issue("encoding", f"{rel} 不是有效 UTF-8：{e}")
            continue
        if rel not in ALLOW_RELATIVE_CMD and re.search(r"python\s+scripts/", text):
            issue("cmd", f"{rel} 仍使用相对路径脚本命令，应改为 run.py + <技能目录>")
        if rel not in ALLOW_DEFAULT_PREF and "[默认偏好]" in text:
            issue("label", f"{rel} 残留旧标签 [默认偏好]")
        if rel not in ALLOW_OLD_EXIT and "退出码仍为 0" in text:
            issue("strict", f"{rel} 残留“退出码仍为 0”的旧口径")
        if rel not in ALLOW_HUMAN_WAIT and re.search(r"10[–-]15\s*分钟", text):
            issue("human-wait", f"{rel} 残留“留 10–15 分钟”的人类等待写法")

    # 4. SKILL 引用新文件
    sk = read("SKILL.md")
    for p in REFERENCED_IN_SKILL:
        if p not in sk:
            issue("reference", f"SKILL.md 未引用 {p}")
    if "scripts/run.py" in sk:
        oks.append("SKILL.md 已引用 run.py")
    if "chapter-card.md" in sk and "rule-tiers.md" in sk:
        oks.append("SKILL.md 已引用 chapter-card / rule-tiers")

    out = {
        "version": sv, "md_files": len(md_files),
        "ok": oks, "issues": issues, "passed": not issues,
    }
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("=" * 56)
        print(f"文档口径检查：{len(md_files)} 个 Markdown ｜ 版本 {sv}")
        for x in oks:
            print("  ✓", x)
        for i in issues:
            print(f"  ✗ [{i['code']}] {i['msg']}")
        print("DOC LINT PASS" if not issues else f"DOC LINT FAIL（{len(issues)} 项）")
        print("=" * 56)
    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main())
