#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""正文「机器腔 / 人工率」表层体检（只用标准库，不读源码进上下文）。

定位：check.py 查「硬规则 / 错误」，本脚本查「AI 味风险」——句长是否一片平、
段落是否一样厚、段首是否老用同一个词、套话/模板过渡/总结腔密度多高。
它输出的是**表层统计风险分**（越低越像有起伏的手写稿），不等于任何检测平台
（朱雀/知网等）的人工率，也不能替代人工通读；只用于同一篇稿改前/改后的对比。

用法：
    python scripts/voice_check.py 作品名.txt
    python scripts/voice_check.py 作品名.txt --top 5 --json
    python scripts/voice_check.py 作品名.txt --min-chars 50   # 只看大于 N 字的章

输出：
    1. 每章一行：字数 / 句均 / 句长CV / 短句% / 长句% / 段长CV / 单句段% /
       段首重复% / 套话千字 / 过渡千字 / 总结千字 / 风险分
    2. 全书机器腔风险分（0–100）与等级（低/中/偏高/高）
    3. 风险最高的若干段落 + 命中原因（只改这几段，不整章推倒）
    4. 套话/模板过渡/总结腔命中词频（供结合语境判断，不孤立判罪）

风险分构成（各分项 0–100，越高越可疑，加权合计）：
    句长起伏 0.22 | 同长句连庄 0.08 | 段落厚度起伏 0.16 | 段首多样性 0.10
    神态/氛围套话 0.14 | 模板过渡 0.08 | 总结腔/大词 0.08 | 对举排比壳 0.06
    对话标签(说道类) 0.08
"""
import argparse
import json
import math
import os
import re
import sys
from collections import Counter

CHINESE_NUM = "零一二三四五六七八九十百千万两〇0-9０-９"
HEAD_RE = re.compile(rf"^\s*第\s*([{CHINESE_NUM}]+)\s*章[\s:：\-—]*(.*)$")
HAN_ALNUM = re.compile(r"[\u4e00-\u9fffA-Za-z0-9]")
SENT_END = re.compile(r"[。！？!?…]+[”』]?")

# —— 词表：命中只作提示，必须结合语境（人设口头禅、剧情必要信息可保留）——
# 1) 神态/动作套话
CLICHE_POSE = [
    "嘴角勾起一抹", "嘴角微微上扬", "嘴角勾起", "眼中闪过一丝", "眸光微闪",
    "瞳孔骤缩", "瞳孔微缩", "瞳孔猛缩", "倒吸一口凉气", "身形一顿", "浑身一震",
    "心头一颤", "心中一凛", "心中一惊", "脸色骤变", "脸色瞬间", "脸色一下子变得",
    "微微一笑", "淡淡一笑", "淡淡地", "缓缓开口", "缓缓说道", "缓缓地",
    "意味深长地", "若有所思", "点了点头", "摇了摇头", "深吸一口气",
    "不禁", "不由得", "忍不住", "仿佛在诉说", "似乎在诉说", "诉说着",
]
# 2) 氛围/泛化比喻/五官套话
CLICHE_DESC = [
    "空气中弥漫着", "气氛瞬间凝固", "空气仿佛凝固", "仿佛整个世界",
    "时间仿佛静止", "时间仿佛凝固", "宛如", "犹如", "宛若", "仿佛",
    "如同一", "像是一", "如同", "一丝不易察觉", "一抹", "一丝",
    "莫名的", "无形的", "复杂的情绪", "五味杂陈", "心潮澎湃", "油然而生",
    "翻涌", "涌上心头", "内心深处", "仿佛置身",
]
# 3) 模板过渡（书面连接词，正文里越少越好；"于是/但是"等口语常用词不计）
TRANSITIONS = [
    "然而", "此外", "与此同时", "不仅如此", "值得一提的是", "值得注意的是",
    "由此可见", "综上所述", "总而言之", "总的来说", "换句话说", "换言之",
    "紧接着", "随后", "于是乎", "因此", "从而", "进而", "一方面", "另一方面",
]
# 4) 总结腔/大词（章尾升华、作者替读者总结、空泛大词）
SUMMARY_WORDS = [
    "这一刻", "终于明白", "终于懂了", "明白了什么", "原来如此", "这就是",
    "或许，", "或许,", "人生", "命运", "宿命", "救赎", "羁绊", "灵魂",
    "意义", "成长", "坚守", "信念", "岁月", "时光", "远方", "心底",
]
# 5) 对举/排比壳（连续或多次出现才算；单次看语境）
DUIJU_PATTERNS = [
    r"不是[^。！？\n]{1,24}?[，,]\s*(?:而是|是)[^。！？\n]{1,20}",
    r"并非[^。！？\n]{1,24}?[，,]\s*而是",
    r"与其[^。！？\n]{1,20}?[，,]\s*不如",
    r"既[^。！？\n]{1,14}?[，,]\s*又",
    r"一边[^。！？\n]{1,14}?[，,]\s*一边",
    r"有的[^。！？\n]{1,14}?[，,]\s*有的",
]
# 6) 对话标签（说道/问道/答道…）
DIALOG_TAG = re.compile(r"(说道|问道|答道|笑道|喊道|叫道|低声道|轻声道|沉声道|冷声道|开口道|喃喃道|叹道|怒吼道|冷笑道)")
PRONOUN_START = ("他", "她", "它")

WEIGHTS = [
    ("句长起伏", 0.22),
    ("同长句连庄", 0.08),
    ("段落厚度起伏", 0.16),
    ("段首多样性", 0.10),
    ("神态/氛围套话", 0.14),
    ("模板过渡", 0.08),
    ("总结腔/大词", 0.08),
    ("对举排比壳", 0.06),
    ("对话标签", 0.08),
]


def clamp(x, lo=0.0, hi=100.0):
    return max(lo, min(hi, x))


def clean_len(s: str) -> int:
    return len(HAN_ALNUM.findall(s))


def split_sentences(para: str):
    """按句末标点切句，返回去掉标点引号后的纯文本句列表。"""
    parts = re.split(r"(?<=[。！？!?…])[”』]?", para)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        t = re.sub(r"[\s\u3000，。！？、；：,.!?;:\-—…“”\"'‘’（）()《》〈〉【】\[\]「」『』·~～]", "", p)
        if len(HAN_ALNUM.findall(t)) >= 1:
            out.append(t)
    return out


def stdev(xs):
    if len(xs) < 2:
        return 0.0
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def parse_chapters(text: str):
    lines = text.splitlines()
    chapters, cur = [], None
    for i, line in enumerate(lines, 1):
        m = HEAD_RE.match(line)
        if m and len(line.strip()) <= 60:
            title = m.group(2).strip()
            # 与 check.py 保持一致：标题行以句末标点结尾的不当章标题（如「第三章讲的是这件事。」）
            if title and title[-1] in "。！？…；，!?;,":
                m = None
        if m and len(line.strip()) <= 60:
            if cur:
                chapters.append(cur)
            cur = {"num": m.group(1), "title": m.group(2).strip(), "start": i, "lines": []}
        elif cur:
            cur["lines"].append((i, line))
    if cur:
        chapters.append(cur)
    if not chapters:
        chapters = [{"num": "1", "title": "", "start": 1,
                     "lines": [(i, l) for i, l in enumerate(lines, 1)]}]
    for c in chapters:
        c["paras"] = [(n, l.strip()) for n, l in c["lines"] if l.strip()]
        c["body"] = "\n".join(l for _, l in c["lines"])
    return chapters


def count_terms(body: str, terms):
    hits = Counter()
    for t in terms:
        n = body.count(t)
        if n:
            hits[t] = n
    return hits


# 6) 套话合并词表：长词优先、互不重叠（"嘴角勾起一抹" 吸收 "嘴角勾起"；"仿佛" 吸收 "仿佛整个世界"）
CLICHE_ALL = sorted(set(CLICHE_POSE) | set(CLICHE_DESC), key=len, reverse=True)
CLICHE_RE = re.compile("|".join(re.escape(t) for t in CLICHE_ALL))
_CLICHE_POSE_SET = set(CLICHE_POSE)


def count_cliche(text: str):
    pose, desc = Counter(), Counter()
    for m in CLICHE_RE.finditer(text):
        t = m.group(0)
        if t in _CLICHE_POSE_SET:
            pose[t] += 1
        else:
            desc[t] += 1
    return pose, desc


def analyze_chapter(c):
    body = c["body"]
    wc = len(re.sub(r"\s+", "", body))
    paras = c["paras"]
    para_lens = [clean_len(p) for _, p in paras]
    para_lens = [x for x in para_lens if x > 0]
    sents = []
    para_sent_counts = []
    for _, p in paras:
        ss = split_sentences(p)
        para_sent_counts.append(len(ss))
        sents.extend((clean_len(s), s) for s in ss if clean_len(s) > 0)
    sent_lens = [n for n, _ in sents]

    # 句长
    sent_mean = sum(sent_lens) / len(sent_lens) if sent_lens else 0.0
    sent_sd = stdev(sent_lens)
    sent_cv = sent_sd / sent_mean if sent_mean else 0.0
    n_s = len(sent_lens) or 1
    short_ratio = sum(1 for x in sent_lens if x <= 8) / n_s
    long_ratio = sum(1 for x in sent_lens if x >= 25) / n_s
    mid_ratio = sum(1 for x in sent_lens if 9 <= x <= 24) / n_s
    # 同长句连庄：连续 8–26 字的句子，且相邻两句长度差 ≤4 字（短对话快切不算）
    max_run = run = 0
    prev = None
    for x in sent_lens:
        if 8 <= x <= 26 and prev is not None and 8 <= prev <= 26 and abs(x - prev) <= 4:
            run += 1
        else:
            run = 1 if 8 <= x <= 26 else 0
        prev = x
        max_run = max(max_run, run)

    # 段落
    para_mean = sum(para_lens) / len(para_lens) if para_lens else 0.0
    para_sd = stdev(para_lens)
    para_cv = para_sd / para_mean if para_mean else 0.0
    n_p = len(para_lens) or 1
    single_ratio = sum(1 for k in para_sent_counts if k == 1) / (len(para_sent_counts) or 1)
    # 连续厚度相近的段落（≥3 段且每段都 >15 字，长度落在最小值的 1.25 倍内）
    uniform_para_run = 0
    for i in range(len(para_lens)):
        j = i
        while j + 1 < len(para_lens) and para_lens[j + 1] > 15 and para_lens[i] > 15 \
                and max(para_lens[i:j + 2]) <= 1.25 * min(para_lens[i:j + 2]):
            j += 1
        uniform_para_run = max(uniform_para_run, j - i + 1)

    # 段首
    openers = []
    for _, p in paras:
        o = re.sub(r"^[“\"‘'「『\s]+", "", p)
        if o:
            openers.append(o[:2])
    opener_top = 0
    opener_top_word = ""
    opener_share = 0.0
    opener_distinct = 1.0
    if len(openers) >= 4:
        cnt = Counter(openers)
        opener_top_word, opener_top = cnt.most_common(1)[0]
        opener_share = opener_top / len(openers)
        opener_distinct = len(cnt) / len(openers)

    # 词表命中
    pose, desc = count_cliche(body)
    trans = count_terms(body, TRANSITIONS)
    summ = count_terms(body, SUMMARY_WORDS)
    tags = DIALOG_TAG.findall(body)
    duiju = []
    for pat in DUIJU_PATTERNS:
        duiju.extend(m.group(0) for m in re.finditer(pat, body))

    per_k = (lambda n: n / wc * 1000 if wc else 0.0)
    cliche_n = sum(pose.values()) + sum(desc.values())
    cliche_k = per_k(cliche_n)
    trans_k = per_k(sum(trans.values()))
    summ_k = per_k(sum(summ.values()))
    tag_k = per_k(len(tags))
    dash = len(re.findall(r"——+", body))
    ell = len(re.findall(r"…+", body))
    ex = body.count("！") + body.count("!")

    # —— 分项风险 0–100 ——
    # 句长起伏：CV>=0.62 视为有起伏(0)，<=0.25 极平(100)；中段(9–24字)占比过高再加分
    p_sent = clamp((0.62 - sent_cv) / (0.62 - 0.25) * 100)
    if mid_ratio > 0.62:
        p_sent = clamp(p_sent + (mid_ratio - 0.62) * 160)
    # 同长桶连庄：>=6 句满分，2 句起算
    p_run = clamp((max_run - 2) / 4 * 100)
    # 段落厚度：CV>=0.55(0) ~ <=0.20(100)，连续等厚段每多一段 +15
    p_para = clamp((0.55 - para_cv) / (0.55 - 0.20) * 100)
    if uniform_para_run >= 3:
        p_para = clamp(p_para + (uniform_para_run - 2) * 15)
    # 段首多样性：distinct>=0.78(0) ~ <=0.45(100)，最高频段首占比>0.16 再加分
    p_open = clamp((0.78 - opener_distinct) / (0.78 - 0.45) * 100)
    if opener_share > 0.16:
        p_open = clamp(p_open + (opener_share - 0.16) * 250)
    # 套话/过渡/总结/对举/标签密度
    p_cliche = clamp(cliche_k * 24)
    p_trans = clamp(trans_k * 20)
    p_summ = clamp(summ_k * 22)
    p_duiju = clamp(len(duiju) * 24)
    p_tag = clamp(tag_k * 11)

    comp = {
        "句长起伏": p_sent,
        "同长句连庄": p_run,
        "段落厚度起伏": p_para,
        "段首多样性": p_open,
        "神态/氛围套话": p_cliche,
        "模板过渡": p_trans,
        "总结腔/大词": p_summ,
        "对举排比壳": p_duiju,
        "对话标签": p_tag,
    }
    risk = sum(comp[name] * w for name, w in WEIGHTS)

    # 段落级命中（用于定位高风险段）
    para_scores = []
    for idx, (ln, p) in enumerate(paras):
        reasons = []
        sc = 0.0
        for m in CLICHE_RE.finditer(p):
            sc += 9
            reasons.append(m.group(0))
        for term in TRANSITIONS:
            if term in p:
                sc += 6
                reasons.append(term)
        for term in SUMMARY_WORDS:
            if term in p:
                sc += 7
                reasons.append(term)
        for pat in DUIJU_PATTERNS:
            for m in re.finditer(pat, p):
                sc += 8
                reasons.append("对举:" + m.group(0)[:8])
        ss = [clean_len(s) for s in split_sentences(p) if clean_len(s) > 0]
        if len(ss) >= 4:
            m = sum(ss) / len(ss)
            cv = (stdev(ss) / m) if m else 1.0
            if cv < 0.22:
                sc += 26
                reasons.append(f"段内句长过匀(CV {cv:.2f})")
            # 连续 3 句都在 9–24 字
            run_s = 0
            for x in ss:
                run_s = run_s + 1 if 9 <= x <= 24 else 0
                if run_s >= 4:
                    sc += 10
                    reasons.append("连续多句 9–24 字")
                    break
        if len(p) > 0:
            o = re.sub(r"^[“\"‘'「『\s]+", "", p)
            if o.startswith(PRONOUN_START) and len(ss) >= 4 and clean_len(p) > 90:
                sc += 5
                reasons.append("段首人称+长段")
        if sc > 0:
            para_scores.append((sc, ln, p, reasons))
    para_scores.sort(key=lambda x: -x[0])

    return {
        "num": c["num"], "title": c["title"], "start": c["start"], "wc": wc,
        "sent_mean": round(sent_mean, 1), "sent_sd": round(sent_sd, 1), "sent_cv": round(sent_cv, 2),
        "short_ratio": round(short_ratio * 100), "long_ratio": round(long_ratio * 100),
        "mid_ratio": round(mid_ratio * 100), "same_len_run": max_run,
        "para_mean": round(para_mean, 1), "para_cv": round(para_cv, 2),
        "single_para_ratio": round(single_ratio * 100), "uniform_para_run": uniform_para_run,
        "opener_distinct": round(opener_distinct * 100), "opener_top": opener_top_word,
        "opener_share": round(opener_share * 100),
        "cliche_k": round(cliche_k, 1), "trans_k": round(trans_k, 1),
        "summ_k": round(summ_k, 1), "tag_k": round(tag_k, 1), "duiju": len(duiju),
        "dash": dash, "ellipsis": ell, "exclaim": ex, "sent_n": len(sent_lens), "para_n": len(paras),
        "components": {k: round(v, 1) for k, v in comp.items()},
        "risk": round(risk, 1),
        "terms": {"pose": dict(pose), "desc": dict(desc), "trans": dict(trans),
                   "summ": dict(summ), "duiju": duiju[:12]},
        "worst_paras": para_scores[:8],
    }


def band(risk: float) -> str:
    if risk <= 30:
        return "低"
    if risk <= 50:
        return "中"
    if risk <= 70:
        return "偏高"
    return "高"


def main():
    ap = argparse.ArgumentParser(description="正文机器腔风险表层体检（越低越像有起伏的手写稿）")
    ap.add_argument("path")
    ap.add_argument("--top", type=int, default=5, help="列出风险最高的段落数，默认 5")
    ap.add_argument("--min-chars", type=int, default=0, help="只统计字数大于等于 N 的章")
    ap.add_argument("--max-show", type=int, default=8, help="词频列表最多显示几个词")
    ap.add_argument("--json", action="store_true", help="输出 JSON（便于改前改后对比）")
    args = ap.parse_args()

    if not os.path.exists(args.path):
        print("找不到文件:", args.path)
        return 2
    with open(args.path, encoding="utf-8-sig", errors="replace") as f:
        text = f.read()

    chapters = parse_chapters(text)
    res = [analyze_chapter(c) for c in chapters]
    if any(r["wc"] >= args.min_chars for r in res) and args.min_chars:
        res = [r for r in res if r["wc"] >= args.min_chars]
    if not res:
        print("没有可统计的章节")
        return 1

    total_wc = sum(r["wc"] for r in res)
    if total_wc == 0:
        msg = "未统计到正文（0 字）：稿件为空或只有章节标题，无法评分"
        if args.json:
            print(json.dumps({
                "path": args.path, "chapters": len(res), "total_wc": 0,
                "risk": None, "band": "无正文", "error": msg,
            }, ensure_ascii=False, indent=2))
        else:
            print("=" * 78)
            print(f"机器腔风险体检：{args.path}")
            print(msg)
            print("=" * 78)
        return 1
    overall = sum(r["risk"] * r["wc"] for r in res) / total_wc

    agg_terms = {"pose": Counter(), "desc": Counter(), "trans": Counter(), "summ": Counter()}
    for r in res:
        for k in agg_terms:
            agg_terms[k].update(r["terms"][k])

    if args.json:
        out = {
            "path": args.path, "chapters": len(res), "total_wc": total_wc,
            "risk": round(overall, 1), "band": band(overall),
            "per_chapter": [dict(
                {k: v for k, v in r.items() if k not in ("terms", "worst_paras")},
                worst_paras=[{"line": ln, "score": round(min(100.0, sc), 1),
                              "snippet": p if len(p) <= 60 else p[:60] + "…",
                              "reasons": list(dict.fromkeys(reasons))}
                             for sc, ln, p, reasons in r["worst_paras"]],
                terms=r["terms"],
            ) for r in res],
            "terms": {k: dict(v.most_common()) for k, v in agg_terms.items()},
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    print("=" * 78)
    print(f"机器腔风险体检：{args.path}")
    print(f"章节 {len(res)} ｜ 正文 {total_wc} 字 ｜ 全书风险 {overall:.0f}/100（{band(overall)}）")
    print("=" * 78)
    print("章  字数  句均 句CV 短句% 长句% 段CV 单句段% 段首重% 套话 过渡 总结 对举 标签  风险")
    for r in res:
        print(f"{r['num']:>3} {r['wc']:>5} {r['sent_mean']:>4} {r['sent_cv']:>5.2f} "
              f"{r['short_ratio']:>5} {r['long_ratio']:>5} {r['para_cv']:>4.2f} "
              f"{r['single_para_ratio']:>6} {r['opener_share']:>6} "
              f"{r['cliche_k']:>4.1f} {r['trans_k']:>4.1f} {r['summ_k']:>4.1f} "
              f"{r['duiju']:>4} {r['tag_k']:>4.1f}  {r['risk']:>5.1f} {band(r['risk'])}")

    # 全书分项（按字数加权）
    agg_comp = Counter()
    for r in res:
        for k, v in r["components"].items():
            agg_comp[k] += v * r["wc"]
    print("\n【分项风险 0–100（越低越好）】")
    print("  " + "  ".join(f"{name}:{agg_comp[name]/total_wc:.0f}" for name, _ in WEIGHTS))

    print("\n【全书词频（每千字密度为各章汇总口径，改段时优先看这类词）】")
    label = {"pose": "神态动作套话", "desc": "氛围/泛化比喻", "trans": "模板过渡", "summ": "总结腔/大词"}
    for k in ("pose", "desc", "trans", "summ"):
        if agg_terms[k]:
            items = "、".join(f"{w}×{n}" for w, n in agg_terms[k].most_common(args.max_show))
            print(f"  {label[k]}：{items}")
    if not any(agg_terms.values()):
        print("  无命中")

    # 定位高风险段落
    worst = []
    for r in res:
        for sc, ln, p, reasons in r["worst_paras"]:
            worst.append((sc, r["num"], ln, p, reasons))
    worst.sort(key=lambda x: -x[0])
    if worst:
        print(f"\n【风险最高的段落（只改这些，已过关的不动）】")
        seen = set()
        shown = 0
        for sc, num, ln, p, reasons in worst:
            key = (num, ln)
            if key in seen:
                continue
            seen.add(key)
            why = "、".join(dict.fromkeys(reasons))
            snippet = p if len(p) <= 46 else p[:46] + "…"
            print(f"  第{num}章 L{ln} [风险 {min(100, sc):.0f}] {snippet}")
            print(f"      命中：{why}")
            shown += 1
            if shown >= args.top:
                break
    else:
        print("\n未发现明显高风险段落。")

    print("\n判定口径：句长CV ≥0.6、段长CV ≥0.5、短句(≤8字)与长句(≥25字)各占 10%+ 为有起伏；"
          "套话/过渡/总结每千字越低越好。")
    print("本分仅为表层统计，不等于任何检测平台的人工率；同一工具改前/改后对比才有意义，语义仍靠人工通读。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
