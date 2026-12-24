#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""爽文公式统一脚本入口：自动定位同目录脚本，避免依赖当前工作目录。

用法（<技能目录> = 本文件所在目录的上一级）：
    python "<技能目录>/scripts/run.py" check  作品名.txt --platform fanqie
    python "<技能目录>/scripts/run.py" voice  作品名.txt --top 5 --json
    python "<技能目录>/scripts/run.py" meta   前置信息.md --platform yanyan
    python "<技能目录>/scripts/run.py" init   --type mid --title 修车铺 --platform fanqie
    python "<技能目录>/scripts/run.py" lint
    python "<技能目录>/scripts/run.py" selftest

说明：
    - check / voice / meta / init / lint / selftest 后面的参数会原样转发给对应脚本。
    - 默认已经是最新行为：check.py / meta_check.py 默认 strict（有 error 退出码 1），旧脚本可加 --no-strict。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

COMMANDS = {
    "check": os.path.join(HERE, "check.py"),
    "voice": os.path.join(HERE, "voice_check.py"),
    "voice_check": os.path.join(HERE, "voice_check.py"),
    "meta": os.path.join(HERE, "meta_check.py"),
    "meta_check": os.path.join(HERE, "meta_check.py"),
    "init": os.path.join(HERE, "init_project.py"),
    "lint": os.path.join(HERE, "doc_lint.py"),
    "doc_lint": os.path.join(HERE, "doc_lint.py"),
    "selftest": os.path.join(HERE, "selftest.py"),
}


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        print("\n可用命令：check | voice | meta | init | lint | selftest")
        return 0 if argv else 1

    cmd = argv[0]
    target = COMMANDS.get(cmd)
    if target is None:
        # 兼容直接传脚本文件名：run.py check.py ...
        if cmd.endswith(".py") and os.path.exists(os.path.join(HERE, cmd)):
            target = os.path.join(HERE, cmd)
        else:
            print(f"未知命令：{cmd}")
            print("可用命令：check | voice | meta | init | lint | selftest")
            return 2

    env = dict(os.environ)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    env.setdefault("PYTHONUTF8", "1")
    return subprocess.call([sys.executable, target] + argv[1:], env=env)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
