#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""脚本回归自测（只用标准库）。

用法：
    python scripts/selftest.py

全部用例通过输出 SELFTEST PASS（退出码 0）；任一失败输出失败原因并退出码 1。
用例覆盖：示范稿基线、50 字复用（偏移 1 字）、账类词与 --allow-account、--strict 退出码、
独立成段省略号与「！？」连用、>2000 字无章节保护与 --single、伪标题行不切章、voice_check --json。
"""
import json
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "check.py")
VOICE = os.path.join(HERE, "voice_check.py")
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


def tags(items):
    return {x["tag"] for x in items}


def main():
    failures = []
    checks = []

    def ok(name, cond, detail=""):
        checks.append(name)
        if not cond:
            failures.append(f"{name}: {detail}")

    with tempfile.TemporaryDirectory() as td:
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

        # 5. 独立成段省略号 → error；「！？」连用 → error
        p5 = write_tmp(td, "punct.txt", "\n".join(
            [lines[0], "", lines[2], "", "……", "", "他愣住了！？", ""] + body_lines[2:]) + "\n")
        _, d5 = run_json(CHECK, [p5, "--platform", "none"])
        t5 = tags(d5["errors"])
        ok("standalone_ellipsis_error", "独立省略号" in t5, f"errors={t5}")
        ok("mixed_exclaim_question_error", "标点连用" in t5, f"errors={t5}")

        # 6. >2000 字无章节标题 → error；加 --single 后不报
        extra = "他把卷帘门又拉下一半，回头看了一眼墙上的挂钟，分针已经走过十二，门外的雨还在下，巷口那盏路灯忽明忽暗，像是随时都会灭掉。"
        nohead = "\n".join(body_lines + ["", extra]) + "\n"
        p6 = write_tmp(td, "nohead.txt", nohead)
        _, d6 = run_json(CHECK, [p6, "--platform", "none"])
        ok("nohead_error", "章节识别" in tags(d6["errors"]), f"errors={tags(d6['errors'])}")
        _, d6b = run_json(CHECK, [p6, "--platform", "none", "--single"])
        ok("single_no_error", "章节识别" not in tags(d6b["errors"]) and d6b.get("error_count") == 0,
           f"errors={tags(d6b['errors'])} count={d6b.get('error_count')}")

        # 7. 「第三章讲的是……」不切章
        p7 = write_tmp(td, "fakehead.txt", "\n".join(
            [lines[0], "", lines[2], "", "第三章讲的是这件事。", ""] + body_lines[2:]) + "\n")
        _, d7 = run_json(CHECK, [p7, "--platform", "none"])
        ok("fake_title_not_split", d7.get("chapters") == 1 and any("跳过疑似标题行" in x for x in d7.get("info", [])),
           f"chapters={d7.get('chapters')} info={d7.get('info')}")

        # 8. voice_check --json 含 worst_paras
        _, d8 = run_json(VOICE, [DEMO])
        pc = (d8.get("per_chapter") or [{}])[0]
        wp = pc.get("worst_paras")
        ok("voice_json_worst_paras",
           isinstance(wp, list) and len(wp) > 0 and all(k in wp[0] for k in ("line", "score", "reasons", "snippet"))
           and isinstance(pc.get("terms"), dict),
           f"worst_paras={wp}")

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
