# 爽文叙事公式引擎（shuangwen-formula）

面向中文商业网文/爽文的全流程写作 Skill：短/中/长篇路由、前置信息、主线阶梯、爽点放大、情绪曲线、拆章扩写、盐言短篇专项、反灌水查重、去 AI 味、平台投稿自查，以及一套确定性体检脚本（check / voice / meta）。

当前版本：**v2.8.1**

## 安装

把本目录整体放到 ZCode / 兼容 Agent 的 skills 目录下，例如：

```
<skills>/shuangwen-formula/
├── SKILL.md
├── README.md
├── LICENSE
├── CHANGELOG.md
├── _meta.json
├── references/
└── scripts/
```

确保 `SKILL.md` 与 `scripts/` 同级；技能名保持 `shuangwen-formula`。

## 快速开始

1. 在对话里说「写个中篇，投番茄，修车铺背景，十二万字左右」之类的需求。
2. Agent 先识别篇幅/平台/题材（识别不了再问，最多 3 个问题），然后按 `SKILL.md` 工作流建项目、写前置信息、开写。
3. 每章完成后按唯一主链自检（写章默认只读 `references/chapter-card.md`）：

```
初稿 → 结构初检 → check --strict 清零 → voice --top 5 定位 → 模板 J 只改 3–5 段 → 复跑 → 落盘 → 更新摘要/文风锚
```

## 脚本怎么跑（重要）

文档里的 `<技能目录>` 指包含 `SKILL.md` 和 `scripts/` 的那一层。**不要假设当前目录就是技能目录**，统一用 `run.py`：

```bash
# Git Bash / macOS / Linux
python "<技能目录>/scripts/run.py" check "中篇-修车铺/修车铺.txt" --platform fanqie --json
python "<技能目录>/scripts/run.py" voice "中篇-修车铺/修车铺.txt" --top 5 --json

# 通用短篇（无章节行）
python "<技能目录>/scripts/run.py" check "短篇-题目/题目.txt" --platform short --json

# 盐言短篇
python "<技能目录>/scripts/run.py" check "短篇-题目/题目.txt" --platform yanyan --json

# 平台字段（书名/金句/简介/人设/导语/标签）
python "<技能目录>/scripts/run.py" meta "短篇-题目/前置信息与封面提示词.md" --platform yanyan --json

# 一键建项目
python "<技能目录>/scripts/run.py" init --type mid --title 修车铺 --platform fanqie --dir "<工作区>"

# 维护者：文档口径检查 / 自测
python "<技能目录>/scripts/run.py" lint
python "<技能目录>/scripts/run.py" selftest
```

- `check.py` **默认 strict**：有 error 退出码 1；旧脚本可加 `--no-strict`。
- 详细跨平台命令、参数速查见 [`scripts/README.md`](scripts/README.md)。

## 目录结构

| 路径 | 用途 |
|---|---|
| `SKILL.md` | 主入口：30 秒入门、硬红线、三层读法、工作流程、输出约定、规则归属 |
| `references/rule-tiers.md` | 规则分级 T0/T1/T2 与脚本严重度映射 |
| `references/chapter-card.md` | **写章默认必读卡**：材料窗口、章纲三件套、硬红线、唯一主链、J 配额、落盘 9 项 |
| `references/consistency-audit.md` | 卷末/完稿 10 项一致性抽查 |
| `references/prompt-templates-extra.md` | 模板 L–P：封面提示词、章纲三件套、前置信息、盐言诊断、一致性抽查 |
| `references/narrative-loop.md` | 叙事循环、视角、笔法 |
| `references/delivery-rules.md` | 项目结构与正文交付纯净度 |
| `references/anti-watering.md` | 反重复、反灌水、账类词 |
| `references/context-memory.md` | 分层记忆：摘要与状态 |
| `references/human-voice.md` | 去 AI 味、人工率、文风锚 |
| `references/polish-pass.md` | 成稿轻改与顺稿 |
| `references/prompt-templates.md` | 外部 AI 提示词模板 A–K |
| `references/short-form-yanyan.md` | 盐言短篇专项 |
| `references/short-form-yanyan-reject.md` | 盐言「三连拒稿」深度拆解（拒稿专项自查） |
| `references/mid-form.md` | 中篇流程 |
| `references/long-form/*` | 长篇预算、目标塔、前置信息、长篇宪法 |
| `references/platform-specs.md` | 平台封面与字数规格 |
| `references/fanqie-official-checklist.md` | 番茄官方投稿自查 |
| `references/faq.md` / `troubleshooting.md` / `demo-walkthrough.md` | FAQ、异常处理、完整示范 |
| `scripts/run.py` | 统一入口：check / voice / meta / init / lint / selftest |
| `scripts/check.py` | 硬规则体检（默认 strict；支持 general/fanqie/yanyan/short） |
| `scripts/voice_check.py` | 机器腔风险表层体检 |
| `scripts/meta_check.py` | 平台字段体检（书名/金句/简介/人设/导语/标签） |
| `scripts/init_project.py` | 一键建项目目录与模板 |
| `scripts/doc_lint.py` | 文档口径一致性检查（维护者） |
| `scripts/selftest.py` | 脚本回归自测（维护者用） |

## 外部 AI 使用

`references/prompt-templates.md` 的模板 A–K 与 `references/long-form/long-prompts.md` 可直接复制到 Coze / 蛙蛙写作 / 通用对话工具。模板中标有「复制给外部 AI 时删除」的本地执行段，复制前删掉即可。

## 版本

- 更新记录见 [`CHANGELOG.md`](CHANGELOG.md)。
- 规则冲突时以 `SKILL.md`「规则归属」表指向的主文件为准；严重度以 `references/rule-tiers.md` 为准。
- 平台规则会变，投稿前以后台上传页为准。

## 许可证

MIT，见 [`LICENSE`](LICENSE)。
