#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平台字段体检：书名 / 一句话金句 / 故事简介 / 主角人设 / 导语 / 标签。

用法：
    python scripts/run.py meta "中篇-作品/前置信息.md" --platform yanyan
    python scripts/run.py meta "短篇-作品/短篇-作品.txt" --platform yanyan --json
    python scripts/run.py meta "作品/前置信息.md" --platform fanqie --no-strict

口径（含标点、去空白后计字）：
    盐言：书名 ≤15；金句 ≤25；简介 ≥50（建议 80–150）；主角人设 ≤50（A VS B）；标签 7；导语 80–150（平台下限 50）
    番茄：简介 ≤500（超了 error）；书名/金句不设硬上限，仅提示
"""
import argparse
import json
import os
import re
import sys

FIELDS = ("书名", "作品名", "一句话金句", "金句", "故事简介", "简介", "主角人设", "导语", "标签")
# 仅「导语」不算前置信息字段：稿件开头写「导语：…」时不应被当成 meta 文件要求书名/金句/简介/人设
META_FIELDS = set(FIELDS) - {"导语"}
FIELD_LINE_RE = re.compile(
    r"^[ \t]*[-*+]?[ \t]*(?:\*\*)?[ \t]*(" + "|".join(FIELDS) + r")[ \t]*(?:\*\*)?[ \t]*[:：][ \t]*(.*?)[ \t]*$"
)
# Markdown 表格行：| 字段 | 值 |
TABLE_RE = re.compile(
    r"^[ \t]*\|[ \t]*(?:\*\*)?[ \t]*(" + "|".join(FIELDS) + r")[ \t]*(?:\*\*)?[ \t]*\|[ \t]*(.+?)[ \t]*\|?[ \t]*$",
    re.M,
)
PLACEHOLDER = re.compile(r"^[【\[\(（]?\s*(?:\}|\]|\)|）|待定|待填|空|无)?\s*[】\]\)）]?$")
# 脚手架提示语（旧版无括号 / 新版「（填写：…）」）不能当已填值
HINT_RE = re.compile(r"^(?:含标点\s*[≤≥<>]|正文最前[，,]|\s*[≤≥<>]\s*\d+\s*字)")


def clean(v: str) -> str:
    v = v.strip()
    v = re.sub(r"^\*\*|\*\*$", "", v).strip()
    v = re.sub(r"^[`“\"'「『]+|[`”\"'」』]+$", "", v).strip()
    if v.startswith("【") and v.endswith("】") and v.count("【") == 1:
        v = v[1:-1].strip()
    return v.strip()


def char_count(v: str) -> int:
    return len(re.sub(r"\s+", "", v))


def _accept(found, key, raw):
    v = clean(raw)
    if not v or PLACEHOLDER.match(v):
        return
    # 模板里的“（含标点 ≤25 字）”这类说明文字不算已填值
    if v.startswith(("（", "(")) and v.endswith(("）", ")")):
        return
    if HINT_RE.match(v):
        return
    found.setdefault(key, v)


def parse_fields(text: str):
    found = {}
    lines = text.splitlines()
    for i, line in enumerate(lines):
        tm = TABLE_RE.match(line)
        if tm:
            _accept(found, tm.group(1), tm.group(2))
            continue
        m = FIELD_LINE_RE.match(line)
        if not m:
            continue
        key, raw = m.group(1), (m.group(2) or "").strip()
        if raw:
            _accept(found, key, raw)
            continue
        # 冒号后为空（如 `- 一句话金句：` + 下一行 `  > 内容`）：向下收集缩进更深的续行
        base_ind = len(line) - len(line.lstrip(" \t"))
        parts = []
        j = i + 1
        while j < len(lines):
            nxt = lines[j]
            if not nxt.strip():
                break
            ind = len(nxt) - len(nxt.lstrip(" \t"))
            if ind <= base_ind:
                break
            if FIELD_LINE_RE.match(nxt) or TABLE_RE.match(nxt):
                break
            part = re.sub(r"^[ \t]*(?:>\s*|\|\s*)?", "", nxt).strip()
            if part.endswith("|"):
                part = part[:-1].rstrip()
            if part:
                parts.append(part)
            j += 1
        if parts:
            _accept(found, key, "".join(parts))
    # 书名兜底：标题行《...》
    if "书名" not in found and "作品名" not in found:
        m = re.search(r"^\s*#\s*[《【](.+?)[》】]", text, re.M)
        if m:
            found["书名"] = clean(m.group(1))
    # 统一别名
    if "书名" not in found and "作品名" in found:
        found["书名"] = found["作品名"]
    if "一句话金句" not in found and "金句" in found:
        found["一句话金句"] = found["金句"]
    if "故事简介" not in found and "简介" in found:
        found["故事简介"] = found["简介"]
    return found


def detect_intro(text: str):
    m = re.search(r"^\s*导语\s*[:：]\s*(.+?)(?:\n\s*\n|\Z)", text, re.M | re.S)
    if m:
        return clean(m.group(1).replace("\n", ""))
    # 取第一个「第X章」标题之前的前言段落；无章节行时取全文首段
    hm = re.search(r"^\s*第\s*[0-9零一二三四五六七八九十百千万两〇]+\s*章", text, re.M)
    prefix = text[:hm.start()] if hm else text
    for para in re.split(r"\n\s*\n", prefix.strip()):
        p = clean(para)
        if not p or p.startswith("#"):
            continue
        return p if len(p) <= 400 else None
    return None


def add(bucket, field, msg):
    bucket.append({"field": field, "msg": msg})


def main():
    ap = argparse.ArgumentParser(description="平台字段体检")
    ap.add_argument("path")
    ap.add_argument("--platform", choices=["general", "fanqie", "yanyan", "short"], default="yanyan")
    ap.add_argument("--strict", dest="strict", action="store_true")
    ap.add_argument("--no-strict", dest="strict", action="store_false")
    ap.set_defaults(strict=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not os.path.exists(args.path):
        print("找不到文件:", args.path)
        return 2
    with open(args.path, encoding="utf-8-sig", errors="replace") as f:
        text = f.read()

    fields = parse_fields(text)
    is_meta = bool(set(fields) & META_FIELDS)
    intro = fields.get("导语") if is_meta else detect_intro(text)

    errors, warnings, oks = [], [], []

    def need(name):
        return fields.get(name, "")

    def check_len(name, lo, hi, required=False):
        v = need(name)
        if not v:
            if required:
                add(errors, name, "缺少该字段")
            return
        n = char_count(v)
        cond = (lo is None or n >= lo) and (hi is None or n <= hi)
        limit = f"{'' if lo is None else '≥' + str(lo)}{'–' if lo is not None and hi is not None else ''}{'' if hi is None else '≤' + str(hi)}"
        if cond:
            oks.append(f"{name}：{n} 字（要求 {limit}）")
        else:
            add(errors, name, f"{n} 字，要求 {limit}：{v[:40]}")

    if args.platform == "yanyan":
        check_len("书名", None, 15, required=is_meta)
        check_len("一句话金句", None, 25, required=is_meta)
        check_len("故事简介", 50, None, required=is_meta)
        check_len("主角人设", None, 50, required=is_meta)
        ren = need("主角人设")
        if ren:
            if "VS" not in ren.upper() and "vs" not in ren.lower():
                add(warnings, "主角人设", "建议用「A VS B」反差句")
        tags = need("标签")
        if tags and not re.match(r"^[0-9\-\–~～\s]+个?$", tags):
            parts = [x for x in re.split(r"[、,，/|｜\s]+", tags) if x]
            if len(parts) < 7:
                add(warnings, "标签", f"当前 {len(parts)} 个，盐言建议选满 7 个")
        if need("故事简介"):
            n = char_count(need("故事简介"))
            if n > 150:
                add(warnings, "故事简介", f"{n} 字，盐言建议 80–150 字（硬下限 ≥50）")
    elif args.platform == "fanqie":
        if need("故事简介"):
            n = char_count(need("故事简介"))
            if n > 500:
                add(errors, "故事简介", f"{n} 字，番茄简介上限 500 字")
            else:
                oks.append(f"故事简介：{n} 字（≤500）")

    if args.platform == "yanyan":
        if is_meta and not intro:
            add(errors, "导语", "缺少该字段")
        elif intro:
            n = char_count(intro)
            if n < 50:
                add(errors, "导语", f"{n} 字，低于平台下限 50 字")
            elif n < 80 or n > 150:
                add(warnings, "导语", f"{n} 字，建议 80–150 字")
            else:
                oks.append(f"导语：{n} 字（80–150）")

    if not is_meta and not intro:
        add(warnings, "字段", "未识别到平台字段（书名/金句/简介/人设/标签/导语），请确认文件是否正确")

    out = {
        "path": args.path, "platform": args.platform, "mode": "meta" if is_meta else "manuscript",
        "fields": {k: {"value": v, "chars": char_count(v)} for k, v in fields.items()},
        "intro": {"chars": char_count(intro)} if intro else None,
        "ok": oks, "errors": errors, "warnings": warnings,
    }
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("=" * 56)
        print(f"平台字段体检：{args.path} ｜ platform={args.platform}")
        for x in oks:
            print("  ✓", x)
        for e in errors:
            print(f"  ✗ [{e['field']}] {e['msg']}")
        for w in warnings:
            print(f"  ! [{w['field']}] {w['msg']}")
        print(f"错误 {len(errors)} ｜ 提示 {len(warnings)}")
        print("=" * 56)
    return 1 if (args.strict and errors) else 0


if __name__ == "__main__":
    sys.exit(main())
