#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""爽文正文确定性体检脚本（只用标准库，不读源码进上下文）。

用法：
    python scripts/check.py 作品名.txt
    python scripts/check.py 作品名.txt --platform fanqie        # 番茄长篇 1800–2500 字/章
    python scripts/check.py 作品名.txt --window 50 --title-min 5 --title-max 30

检查项（能机器判的才查，语义判断留给模型）：
    0. 单章字数：<1000 字硬错误；general 2000–3000 / fanqie 1800–2500 目标区间；均章字数过短提醒
    1. 禁「账」类词与句式（正文/标题）
    2. 正文杂质（本章完/全文完/字数统计/提示词/--- 分段等）
    3. 标点上上限（破折号/省略号/感叹号/连用问叹号/英文引号）
    4. 对举句式「不是…而是…」「不是…是…」扎堆
    5. 章节标题：重复、近似、长度、带（上）（中）（下）后缀、连续同句式
    6. 任意两章连续 N 字（默认 50）相同段落
    7. 章首景物/天气模板、连续同句式开场
    8. 章末疑似截断半句 / 无钩子提示
    9. 段落排版：三五字碎段、超长段、句中逗号处换行、短对话一句一段堆砌
   10. 无故省略硬例（最灵/泛起红/打了个寒 等）
"""
import argparse
import os
import re
import sys
from collections import defaultdict

ACCOUNT_WORDS = [
    "收账", "记账", "算账", "欠账", "平账", "还账", "账本", "对账",
    "账单", "赊账", "催账", "结账", "挂账", "销账",
]
ACCOUNT_PATTERNS = [
    r"不为别的[，,]?只为收账", r"这笔账我记下了", r"该收账了",
    r"欠我的[，,]?早晚要还", r"算[算算]?总账",
]
IMPURITY = [
    "本章完", "第X章完", "全文完", "卷末钩子", "本章规划", "本章情绪",
    "情绪目标", "节奏设计", "六步链", "爽点设计", "字数统计", "本章小结",
    "剧情总结", "写作说明", "提示词",
]
FIRST_LINE_TEMPLATE = re.compile(
    r"^(清晨|早晨|天刚亮|天还没亮|阳光|阳光明媚|天色|夜幕|夜色|微风|微风拂过|清晨的阳光|夜晚|夜里|月亮|雨|雨夜)"
)
CHINESE_NUM = "零一二三四五六七八九十百千万两〇0-9０-９"
HEAD_RE = re.compile(rf"^\s*第\s*([{CHINESE_NUM}]+)\s*章[\s:：\-—]*(.*)$")
PUNCT = re.compile(r"[\s\u3000，。！？、；：,.!?;:\-—…“”\"'‘’（）()《》〈〉【】\[\]「」『』·~～]")
TERMINAL = tuple("。！？…”」』）)】\"'")


def norm_title(t: str) -> str:
    return PUNCT.sub("", t)


def parse_chapters(text: str):
    lines = text.splitlines()
    chapters = []
    preface = []
    cur = None
    for i, line in enumerate(lines, 1):
        m = HEAD_RE.match(line)
        if m and len(line.strip()) <= 60:
            if cur:
                chapters.append(cur)
            cur = {"num": m.group(1), "title": m.group(2).strip(), "head": line.strip(),
                   "start": i, "lines": []}
        else:
            if cur:
                cur["lines"].append((i, line))
            else:
                preface.append((i, line))
    if cur:
        chapters.append(cur)
    for c in chapters:
        c["body"] = "\n".join(l for _, l in c["lines"])
        c["paras"] = [(n, l.strip()) for n, l in c["lines"] if l.strip()]
    return chapters, preface


def short(s: str, n: int = 28) -> str:
    s = s.replace("\n", " ")
    return s if len(s) <= n else s[:n] + "…"


def chapter_text(c) -> str:
    return c["body"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--window", type=int, default=50, help="整段重复判定字数，默认 50")
    ap.add_argument("--title-min", type=int, default=5)
    ap.add_argument("--title-max", type=int, default=30)
    ap.add_argument("--platform", choices=["general", "fanqie", "none"], default="general",
                    help="单章字数目标区间：general=2000–3000，fanqie=1800–2500，none=不查区间（仍查 1000 字硬门槛）")
    ap.add_argument("--min-words", type=int, default=0, help="自定义单章下限（覆盖 --platform）")
    ap.add_argument("--max-words", type=int, default=0, help="自定义单章上限（覆盖 --platform）")
    ap.add_argument("--max-show", type=int, default=8, help="每类最多列几条")
    args = ap.parse_args()
    lo, hi = {"general": (2000, 3000), "fanqie": (1800, 2500), "none": (0, 0)}[args.platform]
    if args.min_words:
        lo = args.min_words
    if args.max_words:
        hi = args.max_words

    if not os.path.exists(args.path):
        print("找不到文件:", args.path)
        return 2
    with open(args.path, encoding="utf-8", errors="replace") as f:
        text = f.read()

    chapters, preface = parse_chapters(text)
    errors = []
    warns = []
    info = []

    def add(bucket, tag, msg):
        bucket.append((tag, msg))

    if not chapters:
        info.append("未识别到「第X章 标题」格式的章节行；按全文单章检查标点/用词。")
        chapters = [{"num": "1", "title": "", "head": "", "start": 1,
                     "lines": [(i, l) for i, l in enumerate(text.splitlines(), 1)],
                     "body": text, "paras": [(i, l.strip()) for i, l in enumerate(text.splitlines(), 1) if l.strip()]}]
    else:
        info.append(f"识别到 {len(chapters)} 章" + (f"，章前杂项 {sum(1 for _, l in preface if l.strip())} 行" if preface else ""))

    # 全文级：杂质 / 账类词 / 英文引号
    if preface and any(l.strip() for _, l in preface):
        ptext = "\n".join(l for _, l in preface)
        if not re.match(r"^\s*(导语|简介|文案)", ptext):
            warns.append(("章前内容", f"第一章前有 {len(preface)} 行非空内容（短篇导语可忽略）：{short(ptext.strip(), 40)}"))
        add_occurrences = None

    total_text = text
    for w in ACCOUNT_WORDS:
        idxs = [m.start() for m in re.finditer(w, total_text)]
        if idxs:
            samples = []
            for p in idxs[:args.max_show]:
                ln = total_text.count("\n", 0, p) + 1
                samples.append(f"L{ln}:{short(total_text[max(0,p-8):p+10])}")
            errors.append(("账类词", f"「{w}」出现 {len(idxs)} 次 → " + "；".join(samples)))
    for pat in ACCOUNT_PATTERNS:
        for m in re.finditer(pat, total_text):
            ln = total_text.count("\n", 0, m.start()) + 1
            errors.append(("账类句式", f"L{ln} 命中「{m.group(0)}」"))

    for w in IMPURITY:
        cnt = total_text.count(w)
        if cnt:
            p = total_text.find(w)
            ln = total_text.count("\n", 0, p) + 1
            warns.append(("正文杂质", f"出现「{w}」{cnt} 次（首个 L{ln}）"))

    sep_lines = [i for i, l in enumerate(text.splitlines(), 1) if re.match(r"^\s*([-*_]\s*){3,}$", l)]
    if sep_lines:
        errors.append(("分隔符", f"发现 {len(sep_lines)} 行 ---/*** 分隔线（首处 L{sep_lines[0]}），应用省略号留白"))

    if '"' in text:
        cnt = text.count('"')
        warns.append(("英文引号", f'正文出现英文直引号 " 共 {cnt} 个（含代码块不算），对话应使用中文双引号'))
    for sym in ["「", "『", "△", "★", "♥", "♛", "√"]:
        cnt = text.count(sym)
        if cnt:
            warns.append(("符号", f"出现「{sym}」{cnt} 次（装饰符/非规范引号，除必要代号外应删）"))

    # 章级检查
    titles = []
    for c in chapters:
        tag = f"第{c['num']}章"
        body = c["body"]
        wc = len(re.sub(r"\s+", "", body))
        c["wc"] = wc
        if wc < 1000:
            errors.append(("单章字数", f"{tag} 正文 {wc} 字，低于番茄 1000 字发布门槛，必须扩写或并章"))
        elif lo and wc < lo:
            warns.append(("单章字数", f"{tag} 正文 {wc} 字，低于目标下限 {lo} 字（{'番茄长篇 1800–2500' if args.platform == 'fanqie' else f'目标 {lo}–{hi}'}）"))
        elif hi and wc > hi:
            warns.append(("单章字数", f"{tag} 正文 {wc} 字，高于目标上限 {hi} 字，考虑拆章或压缩"))
        title_full = c["title"]
        titles.append((tag, title_full))

        # 标点
        dash = len(re.findall(r"——+", body))
        ell = len(re.findall(r"…+", body))
        ex = body.count("！") + body.count("!")
        multi = re.findall(r"[！!]{2,}|[？?]{2,}", body)
        if dash > 2:
            warns.append(("破折号", f"{tag} 破折号 {dash} 处（>2）"))
        if ell > 3:
            warns.append(("省略号", f"{tag} 省略号 {ell} 处（>3）"))
        if ex > 8:
            warns.append(("感叹号", f"{tag} 感叹号 {ex} 个（>8）"))
        if multi:
            errors.append(("标点连用", f"{tag} 存在 {'、'.join(short(x,6) for x in multi[:3])} 连用"))

        # 对举句式
        duiju = re.findall(r"不是[^。！？\n]{1,24}?[，,]\s*(?:而是|是)[^。！？\n]{1,20}", body)
        duiju += re.findall(r"并非[^。！？\n]{1,24}?[，,]\s*而是", body)
        if len(duiju) >= 2:
            warns.append(("对举句式", f"{tag} 「不是…而是…」类 {len(duiju)} 处：{short(duiju[0], 30)}"))

        # 无故省略硬例
        for pat, name in [(r"最灵(?=[，。！？、；：”])", "最灵(应为最机灵)"),
                          (r"泛起红(?=[，。！？、；：”])", "泛起红(应为泛起红晕)"),
                          (r"打了个寒(?=[，。！？、；：”])", "打了个寒(应为打了个寒颤)")]:
            m = re.search(pat, body)
            if m:
                warns.append(("无故省略", f"{tag} 出现「{m.group(0)}」：{name}"))

        # 章首
        first = c["paras"][0][1] if c["paras"] else ""
        if first and FIRST_LINE_TEMPLATE.match(first):
            warns.append(("章首模板", f"{tag} 以景物/天气开头：{short(first, 26)}"))

        # 章末截断
        if c["paras"]:
            last_ln, last = c["paras"][-1]
            if not last.rstrip().endswith(TERMINAL):
                warns.append(("章尾疑似截断", f"{tag} 末句未以句末标点收尾（L{last_ln}）：{short(last, 26)}"))

        # 排版
        short_paras = [n for n, l in c["paras"] if 2 <= len(l) <= 5 and not l.startswith("“")]
        if len(short_paras) >= 5:
            warns.append(("碎段", f"{tag} 2–5 字成段 {len(short_paras)} 处（阶梯式假排版/段落过短）"))
        long_paras = [(n, len(l)) for n, l in c["paras"] if len(l) > 420]
        if long_paras:
            warns.append(("超长段", f"{tag} 超过 420 字的段落 {len(long_paras)} 个（首个 L{long_paras[0][0]}，{long_paras[0][1]} 字）"))
        mid_break = [n for n, l in c["paras"] if l.endswith(("，", "、", ",", "：", ":"))]
        if mid_break:
            warns.append(("句中换行", f"{tag} 有 {len(mid_break)} 段以逗号/顿号结尾疑似句中断行（首个 L{mid_break[0]}）"))
        # 连续纯对话段
        run = 0
        max_run = 0
        for _, l in c["paras"]:
            if (l.startswith("“") and l.endswith("”")) or (l.startswith('"') and l.endswith('"')):
                run += 1
                max_run = max(max_run, run)
            else:
                run = 0
        if max_run >= 6:
            warns.append(("短对话堆砌", f"{tag} 连续 {max_run} 段纯对话一句一段，缺动作/神态穿插"))

    # 标题检查
    seen = defaultdict(list)
    for tag, t in titles:
        if not t:
            warns.append(("标题缺失", f"{tag} 没有标题文字（应为「第X章 标题」，标题 5–30 字）"))
            continue
        n = norm_title(t)
        seen[n].append(tag)
        if len(t) < args.title_min or len(t) > args.title_max:
            warns.append(("标题长度", f"{tag} 标题「{t}」{len(t)} 字（要求 {args.title_min}–{args.title_max} 字）"))
        if re.search(r"[（(](上|中|下|一|二|三)[）)]\s*$", t):
            errors.append(("拆章充数", f"{tag} 标题「{t}」带（上/中/下）后缀"))
    for n, tags in seen.items():
        if len(tags) > 1:
            errors.append(("标题重复", f"规范化后「{n}」重复：{'、'.join(tags)}"))
    # 近似标题：核心去虚词后相等或一方包含另一方（长度接近）
    items = [(tag, norm_title(t), t) for tag, t in titles if t]
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i][1], items[j][1]
            if a != b and len(a) >= 2 and len(b) >= 2 and (a in b or b in a) and abs(len(a) - len(b)) <= 2:
                warns.append(("标题近似", f"{items[i][0]}「{items[i][2]}」与 {items[j][0]}「{items[j][2]}」高度近似"))
    # 连续三章同句式
    for i in range(len(items) - 2):
        a, b, c = items[i][1], items[i + 1][1], items[i + 2][1]
        if len(a) >= 3 and len(b) >= 3 and len(c) >= 3:
            if a[:2] == b[:2] == c[:2] or a[-2:] == b[-2:] == c[-2:]:
                warns.append(("连续同句式", f"{items[i][0]}–{items[i+2][0]} 标题句式雷同：{items[i][2]} / {items[i+1][2]} / {items[i+2][2]}"))
    # 连续章节首句开头雷同
    firsts = [(f"第{c['num']}章", c["paras"][0][1]) for c in chapters if c["paras"]]
    for i in range(len(firsts) - 2):
        p = [firsts[i + k][1][:2] for k in range(3)]
        if p[0] == p[1] == p[2]:
            warns.append(("开场雷同", f"{firsts[i][0]}–{firsts[i+2][0]} 首句都以「{p[0]}」开头"))

    # 整段复用：连续 window 字窗口
    if len(chapters) >= 2:
        window = args.window
        first_seen = {}
        hits = []
        step = 5
        for ci, c in enumerate(chapters):
            s = re.sub(r"\s+", "", chapter_text(c))
            if len(s) < window:
                continue
            for st in range(0, len(s) - window + 1, step):
                seg = s[st:st + window]
                key = hash(seg)
                rec = first_seen.get(key)
                if rec is None:
                    first_seen[key] = (ci, seg)
                elif rec[0] != ci:
                    hits.append((chapters[rec[0]]["num"], chapters[ci]["num"], rec[1]))
                    if len(hits) >= args.max_show:
                        break
            if len(hits) >= args.max_show:
                break
        if hits:
            for a, b, seg in hits:
                errors.append(("整段复用", f"第{a}章与第{b}章有连续 {window} 字相同：{short(seg, 24)}"))

    # 字数汇总
    wcs = [c.get("wc", 0) for c in chapters]
    if wcs:
        total_wc = sum(wcs)
        avg_wc = total_wc / len(wcs)
        info.append(f"正文合计 {total_wc} 字，均章 {avg_wc:.0f} 字（目标：" +
                    (f"{lo}–{hi} 字/章" if lo else "未设区间") + "，硬门槛 ≥1000）")
        if lo and avg_wc < lo:
            warns.append(("均章字数", f"全书均章 {avg_wc:.0f} 字，低于目标下限 {lo} 字，整体偏短（如 54 章 4.8 万字≈889 字/章，属不合格，需扩写或并章）"))
        bad = [(c["num"], c["wc"]) for c in chapters if c.get("wc", 0) < 1000 or (lo and c["wc"] < lo) or (hi and c["wc"] > hi)]
        if bad:
            info.append("字数不达标章节：" + "、".join(f"第{n}章 {w}字" for n, w in bad[:20]) + (" …" if len(bad) > 20 else ""))

    # 输出报告
    print("=" * 56)
    print(f"体检报告：{args.path}")
    for x in info:
        print("  ·", x)
    print(f"章节数：{len(chapters)} ｜ 错误：{len(errors)} ｜ 提示：{len(warns)}")
    print("=" * 56)
    if errors:
        print(f"\n【必须改 · 错误 {len(errors)}】")
        eg = defaultdict(list)
        for tag, msg in errors:
            eg[tag].append(msg)
        for tag, msgs in eg.items():
            for m in msgs[:args.max_show]:
                print(f"  ✗ [{tag}] {m}")
            if len(msgs) > args.max_show:
                print(f"  ✗ [{tag}] 另有 {len(msgs) - args.max_show} 条同类（同类只显示前 {args.max_show} 条）")
    if warns:
        grouped = defaultdict(list)
        for tag, msg in warns:
            grouped[tag].append(msg)
        print(f"\n【建议改 · 提示 {len(warns)}】")
        for tag, msgs in grouped.items():
            for m in msgs[:args.max_show]:
                print(f"  ! [{tag}] {m}")
            if len(msgs) > args.max_show:
                print(f"  ! [{tag}] 另有 {len(msgs) - args.max_show} 条同类")
    if not errors and not warns:
        print("\n机器可判项全部通过。语义项（情绪外化、新进展、人设降智、章尾升华等）请对照 fanqie-official-checklist.md 第十节人工过一遍。")
    else:
        print("\n机器只能查死规则；语义项（新进展三问、情绪外化、人设、章尾升华、注水）仍需按 fanqie-official-checklist.md 第十节自检。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
