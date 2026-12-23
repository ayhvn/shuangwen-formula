# 更新记录

## 2.7.1

契约统一与脚本门禁修复（不改故事生成规则的方向，只消除文档自相矛盾与脚本漏检）。

### 文档契约
- 单章流程顺序统一：初稿 → 结构/语义初检 → 模板 J 轻改 → 跑 `check.py` / `voice_check.py` → 合格才写入 `作品名.txt` → 更新 `摘要与状态.md`（`SKILL.md`、`context-memory.md`、`delivery-rules.md`）。
- 前文窗口：本地写章读最近 2 章原文（可 1–2 章浮动）；外部 AI（模板 I）喂 2–3 章、上限 5 章；删除 `continuation-craft.md` 中引用其他文件口径的交叉断言，两处各写各的窗口。
- 文风锚：中/长篇默认建立（用户明确说不用可省），短篇与一次成稿可选（`human-voice.md`、`project-structure.md`、`mid-form.md`、`faq.md`、`delivery-rules.md`）。
- 句长指标改为方向性指标：短句（≤8 字）与长句（≥25 字）各占 ≥10%、合计 ≥20%，句长 CV ≥0.6 为参考线，打斗/吵架章可整体偏短；废除逐句硬性配额（原「每三句至少一短一长」写法，涉及 `human-voice.md`、`polish-pass.md`、`prompt-templates.md` 模板 A、`long-prompts.md`）。
- 篇幅路由统一边界：短篇 <10 万字；中篇 10–30 万字（含 10 万、不含 30 万）；长篇 ≥30 万字（含 30 万整）。同步所有路由行。
- 长篇预算表重写并与路由闭合：单章默认 2500 字，每事件 3–5 章、每阶梯 3–5 事件、每卷 3–4 阶梯；卷数 = 阶梯数 ÷ 每卷阶梯数（向上取整）；`long-prompts.md` 的卷数/阶梯数/事件数改为按【篇幅预算】填的占位符；`goal-tower.md` 第四节降为指导建议。
- 账类词：定位为「禁止把情感/复仇写成财务往来的模板句式」；商战/追债/账房等真实账目题材可 `--allow-account` 降级为提示并在回执注明（`anti-watering.md`、`SKILL.md`、模板 A、模板 I、`long-prompts.md`、`troubleshooting.md`）。
- 平台规格治理：新平台信息只写入项目内备注（含来源/日期/置信度），共享表 `platform-specs.md` 的更新须用户单独确认。
- 删除 `project-structure.md` 写死的默认工作区路径，统一为「建在当前工作区根目录」。
- `SKILL.md` 压缩到 120 行内：合并「按任务读文件 / 引用文件」为一张「任务 / 文件 / 一句话用途」表；10 条硬红线逐条标注 `[硬]` / `[默认偏好]`。
- `mid-form.md` 两处 `goal-tower.md` 指针改为 `long-form/goal-tower.md`。

### 脚本
- `check.py` 新增：`--strict`（有 error 退出码 1，默认仍为 0）、`--json`（`errors/warnings/info/per_chapter`）、`--single`（无章节行时按全文单章查标点/字数）、`--allow-account`（账类词降级为提示）。
- `check.py` 修复/加严：破折号/省略号/感叹号超限与正文杂质改为 error；50 字复用滑窗步长 5 → 1（并去重、校验哈希碰撞）；全文件 >2000 字且未识别到章节行报 error（`--single` 可放行）；以句末标点结尾的疑似标题行不切章（改为 info 提示）；新增「单独成段省略号」「！？ / ？！ 连用」error。
- `voice_check.py`：套话词表合并为最长匹配、不重叠计数（`嘴角勾起一抹` 吸收 `嘴角勾起` 等）；移除「越…越」对举模式；`--json` 的 `per_chapter` 增补 `worst_paras`（行号/分数/片段/命中原因）与 `terms`。
- 新增 `scripts/selftest.py` 与 `scripts/tests/fixtures/demo_ch1.txt`（12 项断言，全部通过输出 `SELFTEST PASS`）。

## 2.7.0

- 新增中篇档流程（`mid-form.md`）、输出两条轨道、省略号转场消歧、异常处理与边界（`troubleshooting.md`）、FAQ（`faq.md`）与完整示范（`demo-walkthrough.md`）、规则归属表。
- 新增 `action-scenes.md`、`genre-notes.md`、`continuation-craft.md`、`polish-pass.md` 与提示词模板 I（续写）/ J（成稿轻改）；新增硬红线 10「目标具体（禁虚浮主题）」。
