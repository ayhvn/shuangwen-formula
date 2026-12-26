#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""脚本回归自测（只用标准库）。

用法：
    python scripts/selftest.py

全部用例通过输出 SELFTEST PASS（退出码 0）；任一失败输出失败原因并退出码 1。
用例覆盖：示范稿基线、50 字复用（偏移 1 字）、账类词与 --allow-account、默认 strict 与 --no-strict、
独立成段省略号与「！？」连用、英文直引号 error、>2000 字无章节保护与 --single、通用短篇 --platform short、
伪标题行不切章、番茄标题长度 error、voice_check --json、
盐言短篇 --platform yanyan（不卡单章、全稿 ≥8000、不报「」符号、--strict 退出码）、
meta_check 平台字段、init_project 脚手架、doc_lint 文档口径检查。
"""
import contextlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "check.py")
VOICE = os.path.join(HERE, "voice_check.py")
META = os.path.join(HERE, "meta_check.py")
INIT = os.path.join(HERE, "init_project.py")
LINT = os.path.join(HERE, "doc_lint.py")
DEMO = os.path.join(HERE, "tests", "fixtures", "demo_ch1.txt")

POOL = (
    "的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面"
    "而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把"
    "性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气"
    "第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及"
    "管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据"
    "处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权证改清己美再采转更单"
    "风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土"
    "许步群广石记需段研界拉林律叫且究观越织装影低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列"
    "习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派"
    "层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严龙飞"
)


def run_script(script, args):
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    r = subprocess.run([sys.executable, script] + args, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=env)
    return r


def run_json(script, args):
    r = run_script(script, args + ["--json"])
    try:
        data = json.loads(r.stdout)
    except Exception as e:
        raise AssertionError(f"JSON 解析失败（{script} {args}）：{e}\nstdout={r.stdout[:300]}\nstderr={r.stderr[:300]}")
    return r, data


def read_demo():
    with open(DEMO, encoding="utf-8") as f:
        return f.read()


def filler(seed, n=1200):
    rnd = random.Random(seed)
    out = []
    for _ in range(n // 60 + 1):
        para = "他" + "".join(rnd.choice(POOL) for _ in range(58)) + "。"
        out.append(para)
    return "\n\n".join(out)


def write_tmp(tmpdir, name, text):
    p = os.path.join(tmpdir, name)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return p


@contextlib.contextmanager
def temp_workspace():
    """避开沙盒对 tempfile.mkdtemp 0o700 目录的写权限限制：用 os.makedirs 建普通目录。"""
    bases = [os.environ.get("SHUANGWEN_SELFTEST_TMP"), tempfile.gettempdir(), HERE]
    last_err = None
    td = None
    for base in bases:
        if not base:
            continue
        try:
            os.makedirs(base, exist_ok=True)
            td = os.path.join(base, f"shuangwen_selftest_{os.getpid()}")
            os.makedirs(td, exist_ok=True)
            break
        except OSError as e:
            last_err = e
            td = None
    if td is None:
        raise RuntimeError(f"无法创建临时目录（可设 SHUANGWEN_SELFTEST_TMP 指向可写目录）：{last_err}")
    try:
        yield td
    finally:
        shutil.rmtree(td, ignore_errors=True)


def tags(items):
    return {x["tag"] for x in items}


def main():
    failures = []
    checks = []

    def ok(name, cond, detail=""):
        checks.append(name)
        if not cond:
            failures.append(f"{name}: {detail}")

    with temp_workspace() as td:
        # 1. 示范稿基线：0 错 0 提示；voice 风险 ≤10
        r1, d1 = run_json(CHECK, [DEMO, "--platform", "fanqie"])
        ok("demo_check_0_0", d1.get("error_count") == 0 and d1.get("warning_count") == 0,
           f"errors={d1.get('error_count')} warnings={d1.get('warning_count')} :: {d1.get('errors')} {d1.get('warnings')}")
        rv, dv = run_json(VOICE, [DEMO])
        ok("demo_voice_le_10", float(dv.get("risk", 999)) <= 10.0, f"risk={dv.get('risk')}")

        # 2. 两章共享 50 字块，块起点相对正文偏移 1 字 → 必须报「整段复用」
        shared = "他把那张折过两次的电费单摊在柜台上，背面写着一行蓝黑钢笔字，落款日期是昨天，字迹歪歪扭扭，像是不想让人认出来。"
        ch1 = "第1章 雨夜借条背面\n\n" + "甲" + shared + filler(11, 1200) + "\n"
        ch2 = "第2章 柜台前的对质\n\n" + shared + filler(22, 1200) + "\n"
        p2 = write_tmp(td, "reuse.txt", ch1 + ch2)
        _, d2 = run_json(CHECK, [p2, "--platform", "none"])
        ok("reuse_offset1", "整段复用" in tags(d2["errors"]), f"errors={tags(d2['errors'])}")

        # 3/4. 含「收账」→ error；--allow-account → warning；--strict 下 error 退出码 1
        demo = read_demo()
        lines = demo.splitlines()
        body_lines = lines[2:]
        acc_text = "\n".join([lines[0], ""] + [lines[2], "", "他今天来，是为了收账。", ""] + body_lines[2:]) + "\n"
        p3 = write_tmp(td, "account.txt", acc_text)
        r3, d3 = run_json(CHECK, [p3, "--platform", "none"])
        ok("account_error", "账类词" in tags(d3["errors"]), f"errors={tags(d3['errors'])}")
        _, d3b = run_json(CHECK, [p3, "--platform", "none", "--allow-account"])
        ok("account_allow_warning",
           "账类词" not in tags(d3b["errors"]) and "账类词" in tags(d3b["warnings"]),
           f"errors={tags(d3b['errors'])} warnings={tags(d3b['warnings'])}")
        r4 = run_script(CHECK, [p3, "--platform", "none", "--strict", "--json"])
        ok("strict_exit_1", r4.returncode == 1, f"returncode={r4.returncode}")

        # 4b. --allow-account 只降级词表，账类句式恒为 error
        pat_text = "\n".join([lines[0], ""] + [lines[2], "", "他今天来，不为别的，只为收账。", ""] + body_lines[2:]) + "\n"
        p3c = write_tmp(td, "account_pattern.txt", pat_text)
        _, d3c = run_json(CHECK, [p3c, "--platform", "none", "--allow-account"])
        ok("account_pattern_not_exempt",
           "账类句式" in tags(d3c["errors"]) and "账类句式" not in tags(d3c["warnings"]),
           f"errors={tags(d3c['errors'])} warnings={tags(d3c['warnings'])}")

        # 4c. 默认 strict：不加 --strict 也退出 1；--no-strict 退出 0
        r4c = run_script(CHECK, [p3, "--platform", "none"])
        ok("default_strict_exit_1", r4c.returncode == 1, f"returncode={r4c.returncode}")
        r4d = run_script(CHECK, [p3, "--platform", "none", "--no-strict"])
        ok("no_strict_exit_0", r4d.returncode == 0, f"returncode={r4d.returncode}")

        # 5. 独立成段省略号 → error；「！？」连用 → error
        p5 = write_tmp(td, "punct.txt", "\n".join(
            [lines[0], "", lines[2], "", "……", "", "他愣住了！？", ""] + body_lines[2:]) + "\n")
        _, d5 = run_json(CHECK, [p5, "--platform", "none"])
        t5 = tags(d5["errors"])
        ok("standalone_ellipsis_error", "独立省略号" in t5, f"errors={t5}")
        ok("mixed_exclaim_question_error", "标点连用" in t5, f"errors={t5}")

        # 5b. 英文直引号 → error（代码块外）
        p5b = write_tmp(td, "straight_quote.txt", "\n".join(
            [lines[0], "", lines[2], "", '他压低声音："走吧。"', ""] + body_lines[2:]) + "\n")
        _, d5b = run_json(CHECK, [p5b, "--platform", "none"])
        ok("straight_quote_error", "英文引号" in tags(d5b["errors"]),
           f"errors={tags(d5b['errors'])}")

        # 6. >2000 字无章节标题 → error；加 --single 后不报
        extra = "他把卷帘门又拉下一半，回头看了一眼墙上的挂钟，分针已经走过十二，门外的雨还在下，巷口那盏路灯忽明忽暗，像是随时都会灭掉。"
        nohead = "\n".join(body_lines + ["", extra]) + "\n"
        p6 = write_tmp(td, "nohead.txt", nohead)
        _, d6 = run_json(CHECK, [p6, "--platform", "none"])
        ok("nohead_error", "章节识别" in tags(d6["errors"]), f"errors={tags(d6['errors'])}")
        _, d6b = run_json(CHECK, [p6, "--platform", "none", "--single"])
        ok("single_no_error", "章节识别" not in tags(d6b["errors"]) and d6b.get("error_count") == 0,
           f"errors={tags(d6b['errors'])} count={d6b.get('error_count')}")

        # 6b. 通用短篇无章节行：不报章节识别/单章字数
        _, d6c = run_json(CHECK, [p6, "--platform", "short"])
        t6c = tags(d6c["errors"])
        ok("short_platform_no_error", "章节识别" not in t6c and "单章字数" not in t6c,
           f"errors={d6c['errors']}")

        # 7. 「第三章讲的是……」不切章
        p7 = write_tmp(td, "fakehead.txt", "\n".join(
            [lines[0], "", lines[2], "", "第三章讲的是这件事。", ""] + body_lines[2:]) + "\n")
        _, d7 = run_json(CHECK, [p7, "--platform", "none"])
        ok("fake_title_not_split", d7.get("chapters") == 1 and any("跳过疑似标题行" in x for x in d7.get("info", [])),
           f"chapters={d7.get('chapters')} info={d7.get('info')}")

        # 7b. 番茄标题 <5 字 → error（其他平台仍 warning）
        p7b = write_tmp(td, "short_title.txt", "\n".join(
            ["第1章 短", "", lines[2]] + body_lines[1:]) + "\n")
        _, d7b = run_json(CHECK, [p7b, "--platform", "fanqie"])
        ok("fanqie_title_length_error", "标题长度" in tags(d7b["errors"]),
           f"errors={tags(d7b['errors'])} warnings={tags(d7b['warnings'])}")

        # 8. voice_check --json 含 worst_paras
        _, d8 = run_json(VOICE, [DEMO])
        pc = (d8.get("per_chapter") or [{}])[0]
        wp = pc.get("worst_paras")
        ok("voice_json_worst_paras",
           isinstance(wp, list) and len(wp) > 0 and all(k in wp[0] for k in ("line", "score", "reasons", "snippet"))
           and isinstance(pc.get("terms"), dict),
           f"worst_paras={wp}")

        # 9. 盐言短篇：章均 <1000 也不报单章字数错误；「」不告警；全稿 ≥8000 不报字数错误
        yb = "\n".join(
            [f"第{i}章 短标题{i}\n\n" + ("「你来了。」他说。\n\n" if i == 1 else "") + filler(40 + i, 700 if i == 1 else 1300)
             for i in range(1, 8)]) + "\n"
        p9 = write_tmp(td, "yanyan_ok.txt", yb)
        _, d9 = run_json(CHECK, [p9, "--platform", "yanyan"])
        t9e, t9w = tags(d9["errors"]), tags(d9["warnings"])
        ok("yanyan_no_chapter_error", "单章字数" not in t9e and "全稿字数" not in t9e,
           f"errors={d9['errors']}")
        ok("yanyan_bracket_no_warning", "符号" not in t9w, f"warnings={d9['warnings']}")

        # 10. 盐言短篇不足 8000 字 → 全稿字数 error；--strict 退出码 1
        yb_short = "\n".join([f"第{i}章 短标题{i}\n\n" + filler(50 + i, 1300) for i in range(1, 4)]) + "\n"
        p10 = write_tmp(td, "yanyan_short.txt", yb_short)
        r10 = run_script(CHECK, [p10, "--platform", "yanyan", "--strict", "--json"])
        try:
            d10 = json.loads(r10.stdout)
        except Exception as e:
            raise AssertionError(f"JSON 解析失败（yanyan_short）：{e}\nstdout={r10.stdout[:300]}")
        ok("yanyan_short_error", "全稿字数" in tags(d10["errors"]) and "单章字数" not in tags(d10["errors"]),
           f"errors={tags(d10['errors'])}")
        ok("yanyan_short_strict_exit_1", r10.returncode == 1, f"returncode={r10.returncode}")

        # 11. meta_check：盐言字段合规通过；书名超长 / 简介过短报 error
        intro_ok = "婆婆把我当外人二十年，今天她把我的嫁妆箱改成米缸，我把二十年的单据一张张铺在寿宴转盘上，只问她一句：妈，这些算不算一家人？"
        meta_ok = "\n".join([
            "书名：借条背面的钢笔字",
            "一句话金句：我垫了六年住院费，他们把我锁在寿宴门外。",
            "故事简介：修车铺保险柜里的八万块一夜消失，侄子留下借条却对不上扳手层数。马长顺要在周五前查清钱去了哪，保住铺子，也保住这个家。",
            "主角人设：抠门护短的修车铺老板 VS 赌咒发誓的侄子",
            "标签：都市、悬疑、家庭、打脸、反转、现实、爽文",
            "导语：" + intro_ok,
        ]) + "\n"
        p11 = write_tmp(td, "meta_ok.md", meta_ok)
        _, d11 = run_json(META, [p11, "--platform", "yanyan"])
        ok("meta_valid_ok", len(d11.get("errors", [])) == 0, f"errors={d11.get('errors')} warnings={d11.get('warnings')}")

        meta_bad = "\n".join([
            "书名：一个特别特别长的书名超过十五字了",
            "故事简介：太短。",
        ]) + "\n"
        p11b = write_tmp(td, "meta_bad.md", meta_bad)
        _, d11b = run_json(META, [p11b, "--platform", "yanyan"])
        bad_fields = {e["field"] for e in d11b.get("errors", [])}
        ok("meta_bad_fields_error", "书名" in bad_fields and "故事简介" in bad_fields,
           f"errors={d11b.get('errors')}")

        # 11c. 稿件带「导语：」不应被当成前置信息
        ms_intro = "导语：" + intro_ok + "\n\n第1章 寿宴\n\n正文第一段。\n"
        p11c = write_tmp(td, "manuscript_intro.txt", ms_intro)
        _, d11c = run_json(META, [p11c, "--platform", "yanyan"])
        ok("meta_manuscript_intro_not_meta",
           d11c.get("mode") == "manuscript"
           and not any(e["field"] in ("书名", "一句话金句", "故事简介", "主角人设") for e in d11c.get("errors", [])),
           f"mode={d11c.get('mode')} errors={d11c.get('errors')}")

        # 11d. 表格格式前置信息可解析四字段
        meta_table = "\n".join([
            "# 《借条背面》前置信息", "", "| 字段 | 内容 |", "|---|---|",
            "| 书名 | 借条背面 |",
            "| 一句话金句 | 我垫了六年住院费，他们把我锁在寿宴门外。 |",
            "| 故事简介 | 修车铺保险柜里的八万块一夜消失，侄子留下借条却对不上扳手层数。马长顺要在周五前查清钱去了哪，保住铺子，也保住这个家。 |",
            "| 主角人设 | 抠门护短的修车铺老板 VS 赌咒发誓的侄子 |",
            "| 导语 | 婆婆把我当外人二十年，今天她把我的嫁妆箱改成米缸。寿宴上，我把二十年的单据一张张铺在转盘上，问她这些算不算一家人。她笑着夹菜，只说了一句：“米缸里的钥匙，你从来就没拿过。”满桌人停了筷，我伸手去摸箱底，摸到的却是一张写着我名字的离婚协议。 |",
        ]) + "\n"
        p11d = write_tmp(td, "meta_table.md", meta_table)
        _, d11d = run_json(META, [p11d, "--platform", "yanyan"])
        ok("meta_table_parse",
           len(d11d.get("errors", [])) == 0
           and all(k in d11d.get("fields", {}) for k in ("一句话金句", "故事简介", "主角人设")),
           f"fields={list(d11d.get('fields', {}).keys())} errors={d11d.get('errors')}")

        # 11e. 前言段落（无「导语：」标签）+ 第1章 → 可识别导语
        ms_preface = intro_ok + "\n\n第1章 寿宴\n\n正文第一段。\n"
        p11e = write_tmp(td, "manuscript_preface.txt", ms_preface)
        _, d11e = run_json(META, [p11e, "--platform", "yanyan"])
        ok("meta_preface_intro_detected",
           d11e.get("mode") == "manuscript" and (d11e.get("intro") or {}).get("chars", 0) > 0,
           f"mode={d11e.get('mode')} intro={d11e.get('intro')}")

        # 11f. init 短篇脚手架：冒号换行 + 下一行 `>` 的格式，按原格式填入后 meta 可解析
        r11f = run_script(INIT, ["--type", "short", "--title", "测试稿", "--platform", "yanyan", "--dir", td])
        scaffold = os.path.join(td, "短篇-测试稿", "前置信息与封面提示词.md")
        ok("init_short_scaffold_created", r11f.returncode == 0 and os.path.exists(scaffold),
           f"rc={r11f.returncode}")
        intro_119 = "婆婆把我当外人二十年，今天她把我的嫁妆箱改成米缸。寿宴上，我把二十年的单据一张张铺在转盘上，问她这些算不算一家人。她笑着夹菜，只说了一句：“米缸里的钥匙，你从来就没拿过。”满桌人停了筷，我伸手去摸箱底，摸到的却是一张写着我名字的离婚协议。"
        scaf_txt = open(scaffold, encoding="utf-8").read()
        scaf_filled = (scaf_txt
            .replace("> （填写：含标点 ≤25 字，要有冲突或反转）", "> 我垫了六年住院费，他们把我锁在寿宴门外。")
            .replace("> （填写：含标点 ≥50 字，建议 80–150 字，第一行「谁 + 具体目标 + 阻碍/代价」）",
                     "> 修车铺保险柜里的八万块一夜消失，侄子留下借条却对不上扳手层数。马长顺要在周五前查清钱去了哪，保住铺子，也保住这个家。")
            .replace("> （填写：≤50 字，用「A VS B」反差句）", "> 抠门护短的修车铺老板 VS 赌咒发誓的侄子")
            .replace("> （填写：正文最前，80–150 字，第一人称优先，只抛钩不讲完）", "> " + intro_119))
        p11f = write_tmp(td, "scaffold_filled.md", scaf_filled)
        r11f_meta, d11f = run_json(META, [p11f, "--platform", "yanyan"])
        ok("init_short_scaffold_meta",
           r11f_meta.returncode == 0 and not d11f.get("errors") and not d11f.get("warnings")
           and all(k in d11f.get("fields", {}) for k in ("一句话金句", "故事简介", "主角人设", "导语"))
           and (d11f.get("intro") or {}).get("chars") == 119,
           f"rc={r11f_meta.returncode} errors={d11f.get('errors')} warnings={d11f.get('warnings')} "
           f"fields={list(d11f.get('fields', {}).keys())} intro={d11f.get('intro')}")

        # 11g. 未填脚手架：提示语不能当已填值，四个字段仍报缺失
        r11g, d11g = run_json(META, [scaffold, "--platform", "yanyan"])
        miss11g = {e["field"] for e in d11g.get("errors", [])}
        ok("init_scaffold_placeholder_not_value",
           r11g.returncode == 1 and {"一句话金句", "故事简介", "主角人设", "导语"} <= miss11g,
           f"rc={r11g.returncode} errors={d11g.get('errors')} fields={list(d11g.get('fields', {}).keys())}")

        # 11h. 盐言 meta 缺导语 → error，rc 1
        meta_no_intro = "\n".join([
            "书名：借条背面的钢笔字",
            "一句话金句：我垫了六年住院费，他们把我锁在寿宴门外。",
            "故事简介：修车铺保险柜里的八万块一夜消失，侄子留下借条却对不上扳手层数。马长顺要在周五前查清钱去了哪，保住铺子，也保住这个家。",
            "主角人设：抠门护短的修车铺老板 VS 赌咒发誓的侄子",
            "标签：都市、悬疑、家庭、打脸、反转、现实、爽文",
        ]) + "\n"
        p11h = write_tmp(td, "meta_no_intro.md", meta_no_intro)
        r11h, d11h = run_json(META, [p11h, "--platform", "yanyan"])
        ok("meta_missing_intro_error",
           r11h.returncode == 1 and any(e.get("field") == "导语" for e in d11h.get("errors", [])),
           f"rc={r11h.returncode} errors={d11h.get('errors')}")

        # 11i. 非盐言稿件不查导语字数（盐言仍查）
        p11i = write_tmp(td, "short_manuscript.txt", "那年冬天很冷。\n")
        non_yanyan_ok = True
        detail_rows = []
        for plat in ("short", "general", "fanqie"):
            r11i, d11i = run_json(META, [p11i, "--platform", plat])
            detail_rows.append((plat, r11i.returncode, d11i.get("errors"), d11i.get("warnings")))
            if not (r11i.returncode == 0 and not d11i.get("errors") and not d11i.get("warnings")):
                non_yanyan_ok = False
        _, d11i_y = run_json(META, [p11i, "--platform", "yanyan"])
        ok("meta_non_yanyan_no_intro_gate",
           non_yanyan_ok and any(e.get("field") == "导语" for e in d11i_y.get("errors", [])),
           f"rows={detail_rows} yanyan_errors={d11i_y.get('errors')}")

        # 12. init_project：中篇脚手架生成目录与模板
        r12 = run_script(INIT, ["--type", "mid", "--title", "修车铺", "--platform", "fanqie", "--dir", td])
        proj = os.path.join(td, "中篇-修车铺")
        expect_files = ["前置信息.md", "摘要与状态.md", "文风锚.md", "修车铺.txt"]
        ok("init_project_mid", r12.returncode == 0 and os.path.isdir(proj)
           and all(os.path.exists(os.path.join(proj, f)) for f in expect_files),
           f"rc={r12.returncode} files={os.listdir(proj) if os.path.isdir(proj) else 'NO_DIR'}")

        # 12b. --force 只覆盖模板，不覆盖已有正文
        body_path = os.path.join(proj, "修车铺.txt")
        body_text = "第1章 借条\n\n正文必须保留，不能被 --force 清空。\n"
        with open(body_path, "w", encoding="utf-8") as f:
            f.write(body_text)
        r12b = run_script(INIT, ["--type", "mid", "--title", "修车铺", "--platform", "fanqie", "--dir", td, "--force"])
        with open(body_path, encoding="utf-8") as f:
            after_body = f.read()
        ok("init_force_preserves_body", r12b.returncode == 0 and after_body == body_text,
           f"rc={r12b.returncode} after={after_body!r}")

        # 12c. voice 空稿：文本模式不崩溃、非 0；JSON 合法且不给「低」风险
        empty_files = {
            "empty0.txt": "",
            "empty_ws.txt": " \n\n\t\n",
            "only_title.txt": "第1章 只有标题\n",
        }
        voice_text_ok = True
        v_detail = []
        for name, content in empty_files.items():
            pe = write_tmp(td, name, content)
            re_t = run_script(VOICE, [pe])
            if "Traceback" in (re_t.stderr or "") or re_t.returncode == 0 or "0 字" not in (re_t.stdout or ""):
                voice_text_ok = False
            v_detail.append((name, re_t.returncode))
        ok("voice_empty_text_no_crash", voice_text_ok, f"detail={v_detail}")

        empty_json_ok = True
        vj_detail = []
        for name in empty_files:
            pe = os.path.join(td, name)
            re_j, dj = run_json(VOICE, [pe])
            if not (re_j.returncode != 0 and dj.get("total_wc") == 0
                    and dj.get("band") != "低" and dj.get("risk") is None):
                empty_json_ok = False
            vj_detail.append((name, re_j.returncode, dj.get("band"), dj.get("risk")))
        ok("voice_empty_json_not_low", empty_json_ok, f"detail={vj_detail}")

        # 12d. 伪标题：check 与 voice 章节/字数一致，无幽灵章
        p12d = write_tmp(td, "fakehead_voice.txt", demo + "\n第三章讲的是这件事。\n")
        _, d12d_chk = run_json(CHECK, [p12d, "--platform", "fanqie"])
        _, d12d_v = run_json(VOICE, [p12d])
        chk_first = (d12d_chk.get("per_chapter") or [{}])[0]
        v12d_first = (d12d_v.get("per_chapter") or [{}])[0]
        ok("voice_fake_title_consistent_with_check",
           d12d_chk.get("chapters") == 1 and d12d_v.get("chapters") == 1
           and d12d_v.get("total_wc") == chk_first.get("words")
           and v12d_first.get("title") == "借条背面的钢笔字",
           f"check={d12d_chk.get('chapters')} voice={d12d_v.get('chapters')} wc={d12d_v.get('total_wc')} "
           f"chk_words={chk_first.get('words')} titles={[c.get('title') for c in d12d_v.get('per_chapter', [])]}")

        # 12e. UTF-8 BOM 与无 BOM 的 check / voice 结果一致
        p12e = os.path.join(td, "demo_bom.txt")
        with open(p12e, "w", encoding="utf-8-sig", newline="\n") as f:
            f.write(demo)
        _, d12e_c = run_json(CHECK, [p12e, "--platform", "fanqie"])
        _, d12e_v = run_json(VOICE, [p12e])
        c12e = (d12e_c.get("per_chapter") or [{}])[0]
        v12e = (d12e_v.get("per_chapter") or [{}])[0]
        ok("bom_check_voice_parity",
           d12e_c.get("error_count") == 0 and d12e_c.get("warning_count") == 0
           and c12e.get("title") == "借条背面的钢笔字" and c12e.get("words") == 1971
           and d12e_v.get("chapters") == 1 and d12e_v.get("total_wc") == 1971
           and float(d12e_v.get("risk", 999)) <= 10.0 and v12e.get("title") == "借条背面的钢笔字",
           f"check=(err {d12e_c.get('error_count')}, warn {d12e_c.get('warning_count')}, title {c12e.get('title')}, words {c12e.get('words')}) "
           f"voice=(wc {d12e_v.get('total_wc')}, risk {d12e_v.get('risk')}, title {v12e.get('title')})")

        # 13. doc_lint：当前仓库文档口径一致
        r13, d13 = run_json(LINT, [])
        ok("doc_lint_pass", d13.get("passed") is True and r13.returncode == 0,
           f"rc={r13.returncode} issues={d13.get('issues')}")

    print(f"共 {len(checks)} 项用例")
    if failures:
        print("SELFTEST FAIL")
        for f in failures:
            print("  - " + f)
        return 1
    print("SELFTEST PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
