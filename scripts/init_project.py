#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一键创建网文项目文件夹与模板（短/中/长篇）。

用法：
    python scripts/run.py init --type mid --title 修车铺 --platform fanqie
    python scripts/run.py init --type short --title 我替他坐了三年牢 --platform yanyan --dir E:/ZCode工作区
    python scripts/run.py init --type long --title 长夜行 --platform fanqie --force

默认建在当前目录；已存在的文件夹不覆盖，除非 --force（只补缺失文件）。
"""
import argparse
import os
import re
import sys

TYPE_PREFIX = {"short": "短篇", "mid": "中篇", "long": "长篇"}
SAFE = re.compile(r'[\\/:*?"<>|\r\n\t]')


def safe_name(s: str) -> str:
    s = SAFE.sub("_", s).strip().strip(".")
    return s or "未命名"


def base_info(title, typ, platform):
    plat = platform or "未指定（按通用规则）"
    length = {"short": "目标字数：<10 万；盐言短篇 8k–10w、建议 1–1.5 万",
              "mid": "目标字数：10–30 万（含 10 万、不含 30 万）",
              "long": "目标字数：≥30 万（含 30 万整）"}[typ]
    return f"""# 《{title}》前置信息

> 由 init_project.py 生成。把下面的【】填掉；不确定的写“待定”，不要留空。
> 目标具体化：主角目标必须可拍（拿到什么/救谁/查清哪件事/报什么仇/保住什么），写清失败代价；禁「找回名字/寻找自我/守护/命运」当核心目标。

## 1. 基本信息
- 作品名：【{title}】
- 篇幅档位：{TYPE_PREFIX[typ]}
- 目标平台：{plat}
- {length}
- 题材/频道：【】
- 标签：【3–5 个】
- 一句话介绍（谁 + 具体目标 + 阻碍/代价）：【】
- 目标投稿平台字段字数：盐言书名 ≤15、金句 ≤25、简介 ≥50、主角人设 ≤50（A VS B）
- 查重结果：平台【】｜日期【】｜结果【重名/近似/无】
- 封面提示词：见文末（用模板 L 生成）

## 2. 人物卡（核心 3–6 人）
| 人物 | 身份 | 目标（具体可拍） | 动机 | 缺陷/代价 | 与主角关系 |
|---|---|---|---|---|---|
| 【】 | 【】 | 【】 | 【】 | 【】 | 【】 |

## 3. 规则/体系（只写影响冲突的 3–5 条）
- 规则（能做什么）：
- 限制（不能做什么/何时失灵）：
- 代价（用了失去什么）：

## 4. 总纲（短篇可省）
- 主线一句话：
- 结局方向（中/长篇必写）：
- 主题落点（靠选择与代价演出来，不喊口号）：

## 5. 分卷/分段纲（中 2–3 卷；长篇按字数预算）
| 卷/段 | 章范围 | 阶段目标 | 卷末钩子 |
|---|---|---|---|
| 【】 | 【】 | 【】 | 【】 |

## 6. 滚动细纲（只超前写 5–10 章）
| 章 | 标题 | 谁要干什么 | 谁拦着什么 | 停在哪（声音/物件） | 新进展 | 钩子类型 |
|---|---|---|---|---|---|---|
| 1 | 【】 | 【】 | 【】 | 【】 | 【】 | 新危机/新反转/新信息 |

## 7. 伏笔表
| 编号 | 伏笔（原文关键词） | 埋设章 | 预期回收章 | 状态 |
|---|---|---|---|---|
| F01 | 【】 | 【】 | 【】 | 未收 |

## 8. 盐言附加字段（非盐言可删）
- 一句话金句：
  > （填写：含标点 ≤25 字，要有冲突或反转）
- 故事简介：
  > （填写：含标点 ≥50 字，建议 80–150 字，第一行「谁 + 具体目标 + 阻碍/代价」）
- 主角人设：
  > （填写：≤50 字，用「A VS B」反差句）
- 导语：
  > （填写：正文最前，80–150 字，第一人称优先，只抛钩不讲完）

## 9. 封面提示词（用模板 L 生成）
- 平台/版型/尺寸：【】
- 书名位置/笔名位置：【】
- 主角/核心意象/色调/构图/安全区/禁用元素：【】
"""


def summary_template(title, typ):
    window = "最近 5 章" if typ == "mid" else "最近 10 章"
    return f"""# 《{title}》摘要与状态

> 每写完一章增量更新；写新章只读本文件 + 最近 2 章原文，不读全本。

## 一、卷摘要
### 第一卷：【卷名】（第 __–__ 章）
- 主线进展：
- 关键转折：
- 卷末状态：主角在哪、得到什么、失去什么、下一卷目标：

## 二、滚动章摘要（{window}）
| 章 | 标题 | 摘要（100–200 字，只记事实） | 钩子 |
|---|---|---|---|
| 1 | 【】 | 【】 | 【】 |

## 三、状态账本（截至最新一章）
### 主角
- 位置：｜伤势/状态：｜持有物/筹码：｜当前目标：
- 已知信息：｜还不知道：
### 主要角色（每人 2–4 行）
- 姓名/身份/关系/立场/知道什么/不知道什么/最近出场章：
### 势力与局势
- 
### 关键物件与数字
- 

## 四、伏笔表
| 编号 | 伏笔内容（原文关键词） | 埋设章 | 预期回收章 | 状态 |
|---|---|---|---|---|
| F01 | 【】 | 【】 | 【】 | 未收/已收（第 X 章） |

## 五、章节标题总表（全量，只增不删）
第1章 【】 ｜ 第2章 【】 ｜ ……

## 六、已用套路与爽点类型
| 章段 | 对手类型 | 冲突框架 | 爽点类型 | 结果与代价 |
|---|---|---|---|---|
| 【】 | 【】 | 【】 | 【】 | 【】 |
"""


def anchor_template(title):
    return f"""# 文风锚（{title}）

## 一、叙述音色（≤10 行）
- 视角/人称：
- 叙述口气（贴谁、冷/热、快/慢）：
- 句长习惯：短句 __ 字左右，长句 __ 字左右；常用标点：__；很少用：__
- 叙述里不要的腔调：

## 二、人物声口卡
| 角色 | 语速/句长 | 口头禅或语气词 | 说话毛病 | 怎么称呼别人 | 一句样本台词 |
|---|---|---|---|---|---|

## 三、锚定段落（开书时写 2 段，每段 200–300 字）
（只放自己的原创文字，不抄他人作品。）

## 四、本书校准段落（第 1 章定稿后回填 400–600 字）
（从第 1 章挑 2 段最好的正文：开头钩子段 + 高张力段。之后每 10 章或文风漂了再换。）

## 五、已用意象/比喻/口癖登记
| 内容 | 首次出现章 | 用过的意思 | 备注 |
|---|---|---|---|
"""


def write_file(path, text, force, created, skipped, protect_existing=False):
    """写文件。protect_existing=True 时无论 force 与否都不覆盖已存在文件（正文用）。"""
    if os.path.exists(path):
        if protect_existing or not force:
            skipped.append(path)
            return
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    created.append(path)


def main():
    ap = argparse.ArgumentParser(description="创建网文项目文件夹与模板")
    ap.add_argument("--type", required=True, choices=["short", "mid", "long"])
    ap.add_argument("--title", required=True)
    ap.add_argument("--platform", default="", help="目标平台，如 fanqie/qidian/jinjiang/yanyan/general")
    ap.add_argument("--dir", default=".", help="建在哪个目录（默认当前目录）")
    ap.add_argument("--force", action="store_true", help="只覆盖已存在的模板文件（前置信息/摘要/文风锚）；正文 txt 永不覆盖")
    args = ap.parse_args()

    title = safe_name(args.title)
    prefix = TYPE_PREFIX[args.type]
    folder = f"{prefix}-{title}"
    root = os.path.abspath(os.path.join(args.dir, folder))
    os.makedirs(root, exist_ok=True)

    created, skipped = [], []
    if args.type == "short":
        write_file(os.path.join(root, "前置信息与封面提示词.md"), base_info(title, args.type, args.platform), args.force, created, skipped)
        write_file(os.path.join(root, f"{title}.txt"), "", args.force, created, skipped, protect_existing=True)
    else:
        write_file(os.path.join(root, "前置信息.md"), base_info(title, args.type, args.platform), args.force, created, skipped)
        write_file(os.path.join(root, "摘要与状态.md"), summary_template(title, args.type), args.force, created, skipped)
        write_file(os.path.join(root, "文风锚.md"), anchor_template(title), args.force, created, skipped)
        write_file(os.path.join(root, f"{title}.txt"), "", args.force, created, skipped, protect_existing=True)

    print(f"项目目录：{root}")
    for p in created:
        print("  创建：", p)
    for p in skipped:
        print("  已存在（跳过，--force 可覆盖）：", p)
    if args.platform:
        print(f"目标平台：{args.platform}（封面/字段规格见 references/platform-specs.md）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
