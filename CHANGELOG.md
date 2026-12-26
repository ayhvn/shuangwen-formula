# 更新记录

## 2.8.1

盐言短篇技法扩充（从作者社区公开写作分享中提炼，全部改写为自洽表述，未收录原文；不改硬红线）。

### `references/short-form-yanyan.md`
- 一.1 增「三类热门选题方向」：悬疑反转 / 女性成长 / 脑洞设定 + 日常切口配反常机制或翻盘设定的搭配思路。
- 三.3「开头六型」扩为「开头七型」，新增「事后开场（进阶）」（初稿曾称「余震开场」，因与结尾技法「余震三拍」撞词改名）；补「开篇半页（约 500 字）内强钩子」条（看得见的冲突场面 / 没头没尾的怪事 / 打破常识的前提）。
- 三.4 补「悬念三层」：宏观悬念 / 场景悬念 / 超级悬念（主角与读者双未知）。
- 三.5 新增「故事构思五步」（定身份→一句话故事→题材与调性→四段脉络→几百字梗概）。
- 四.2 补「人设自带冲突三件套」（反差是根 / 加压是催化 / 欲望对冲是引擎）与「人物落地四查」（定位/时代约束/外形优缺点/麻烦与弧光）。
- 四.5 新增「心灵轨迹与余震」（事件是骨架、心理轨迹是肉；静场→机械收尾→后知后觉的余震三拍；专业感=术语+人话；金句优先只在顶点留一句）；原删水法顺延为四.6。
- 五.2 新增「三连拒稿」深度拆解（组合拒稿三项：文笔风格 / 剧情逻辑 / 代入感）+「三连拒稿 4 问」；原模板句表/12 问/逻辑对账顺延为五.3–五.5。
- 顶部来源口径补 2026-12-26 增补说明。

### 联动
- `references/faq.md`：Q25 补三层拆解要点与指针；新增 Q26（选题三方向 + 人设冲突三件套 + 心灵轨迹与余震）。
- `references/prompt-templates-extra.md`：模板 O 诊断清单补「文笔风格—人物匹配」「动机与伏笔」「代入感—别炫设定」等检查项。
- `references/troubleshooting.md`：盐言拒稿行接入三连拒稿深度拆解。
- `SKILL.md`：盐言短篇任务行索引补新专题关键词；summary 与版本号 2.8.1 同步（`_meta.json`、`README.md` 同步）。

### 修订（2026-12-26，版本号仍为 2.8.1）

按两份审查清单（R1《审查报告与修改清单》11 条；R2《问题清单与修复建议》M1–M6 / D1–D6）逐项复核并修复，不改故事生成规则、不改版本号：
- **脚本（R2 M1–M6）**：
  - `meta_check.py` 支持「字段名冒号换行 + 下一行缩进 `>` 引用块」的续行解析；新增脚手架占位 `（填写：…）` 与旧版提示语识别，提示语不计为已填值（M1）。`init_project.py` 短篇脚手架占位改为 `（填写：…）`。
  - `meta_check.py` 盐言 meta 模式缺「导语」报 error（M3）；导语字数校验仅在 `--platform yanyan` 生效（M4）。
  - `voice_check.py` 空稿/仅标题/纯空白不再除零崩溃：文本模式提示「未统计到正文（0 字）」并退出码 1，JSON 输出 `total_wc: 0 / risk: null / band: "无正文"` 并退出码 1（M2）。
  - `voice_check.py` 章节解析补句末标点伪标题守卫，与 `check.py` 一致（M5）。
  - `check.py` / `voice_check.py` / `meta_check.py` / `doc_lint.py` 统一 `utf-8-sig` 读取，带 BOM 不再丢首章标题（M6）。
- **文档（R1 1–11、R2 D1–D6）**：
  - `short-form-yanyan.md`：开篇字数口径（前 200 / 300 / 近 500 字）互相引用并取严；「余震开场」改名「事后开场（进阶）」，注明非首选、结果不剧透、倒带 ≤3 段，第七节白名单补插叙例外与强钩子例外（R1-1、R1-2、R1-7）；新增条目补 `[默认]` / `[偏好]` 分级并同步 `rule-tiers.md`（R1-3）；故事构思五步补与 `story-arc-10.md` / `plot-engine.md` 的分工指针（R1-4）；十二问 #3–#5 与模板 O 补齐新条目（R1-5、R1-11）；补心理描写与金句边界指针（R1-8）；来源口径与选题/钩子措辞改写（R1-9）；新增建议注明「作者社区经验/写作建议，非硬门禁」，区分正文金句与平台字段「一句话金句」（D4）；「别十种一起上」改「别全堆上」，加「三连」定义（D3）。
  - `references/prompt-templates.md`：模板 E 补第七型「事后开场」并去掉复制块内技能内部路径；模板 A 同样去除内部路径，把文档索引移入「本地执行补充｜复制给外部 AI 时删除」块（D1、D6）；`references/long-form/long-prompts.md` 同步清理（D6）。
  - `SKILL.md`：`chapter-card.md` 大小口径改「约 6 KB」（D5）；summary 更新并同步 `_meta.json` 的 summary 与 `publishedAt`（R1-6、D2）。
  - `references/short-form-yanyan-reject.md`：拆分「三连拒稿」深度拆解为独立文件（R1-10），主文件五.2 留摘要 + 指针；`faq.md`、`troubleshooting.md`、`SKILL.md`、`platform-specs.md`、`README.md` 指针同步，`doc_lint.py` 的 `REFERENCED_IN_SKILL` 加入该文件。
- **测试**：`scripts/selftest.py` 由 30 项扩到 **39 项**，新增 `init_short_scaffold_created`、`init_short_scaffold_meta`、`init_scaffold_placeholder_not_value`、`meta_missing_intro_error`、`meta_non_yanyan_no_intro_gate`、`voice_empty_text_no_crash`、`voice_empty_json_not_low`、`voice_fake_title_consistent_with_check`、`bom_check_voice_parity`；`meta_table_parse` 用例补导语行以匹配 M3。

## 2.8.0

结构与可维护性升级（不改故事生成规则）。

### 每章入口与渐进披露
- 新增 `references/chapter-card.md`：写章默认只读这一张卡（材料窗口、章纲三件套、硬红线 10 秒版、唯一主链、J 配额、落盘 9 项、易混口径）。`SKILL.md` 增加“三层读法”（每章必读 / 开工读一次 / 按需）。
- `SKILL.md` 任务表补每章卡、卷末抽查、模板 L–P、meta/init/lint 入口；规则归属表补一致性抽查与每章卡。

### 工作流闸门
- 新增 **Checkpoint A**：写正文前确认篇幅/平台/单章目标/前置信息/查重/首 5–10 章细纲，输出 3–5 行摘要 + 假设项，避免长篇方向错误大返工。
- 工作流第 2 步接一键脚手架；第 11 步接 `consistency-audit.md` 与 `run.py meta`。

### 新文件
- `references/consistency-audit.md`：卷末/完稿 10 项一致性抽查（人名/时间线/数字账/伤势/伏笔/标题/卷目标/文风/平台字段/结局）。
- `references/prompt-templates-extra.md`：模板 L 封面提示词、M 单章章纲三件套、N 前置信息（短/中/长）、O 盐言拒稿诊断、P 卷末一致性抽查。

### 脚本
- 新增 `scripts/init_project.py`：一键创建短/中/长篇项目目录 + 前置信息/摘要与状态/文风锚模板（`--force` 只补/覆盖模板，不删正文）。
- 新增 `scripts/meta_check.py`：平台字段体检（盐言书名 ≤15、金句 ≤25、简介 ≥50、人设 ≤50、导语 80–150、标签 7；番茄简介 ≤500）。
- 新增 `scripts/doc_lint.py`：版本一致、脚本命令统一、旧标签/旧退出码口径残留、核心新文件被 SKILL 引用。
- `run.py` 扩展 `meta` / `init` / `lint` 子命令；`scripts/README.md` 同步。

### 提示词重排
- 模板 A 与 `long-form/long-prompts.md` 改为“硬规则优先、软规则后置”：A 输出契约 → 写作原则 → 结构 → 语言 → 官方硬指标 → 自检 5 问；long-prompts 输出契约 → 篇章结构 → 写作原则 → 语言 → 长篇防灌水 → 交付。删除重复的本地文件指令，保留独立的“复制给外部 AI 时删除”段。
- 模板 I 明确“连续纯对话 ≤5 段”；模板 J 明确“通读全篇、只在高风险处落笔”。

### 自测
- `selftest.py` 扩到 26 项，新增 meta_check、init_project、doc_lint 用例。

### 修订（同日，版本号仍为 2.8.0）
- `init_project.py --force`：正文 `{title}.txt` 永不覆盖（`protect_existing=True`）；`--force` 只覆盖已存在的模板文件（前置信息/摘要/文风锚）。修复 `--force` 清空已有正文的问题；帮助文案同步。
- `meta_check.py`：仅含「导语」的稿件不再误判为 meta（`META_FIELDS = FIELDS - {"导语"}`）；支持 Markdown 表格 `| 字段 | 值 |`；稿件前言（第一个「第X章」之前）无「导语：」标签也能识别为导语。
- 文案口径：`scripts/README.md` 去掉硬编码旧路径与“三个脚本”；根 `README.md` 改“一套确定性体检脚本（check / voice / meta）”；`SKILL.md` 层级映射改为 `[硬]=T0 / [默认]=T1 / [偏好]=T2`、标题 5–30 改标 `[默认]`、回执 `check --strict`；`rule-tiers.md` 英文直引号归 T0；description 压到 231 字符。
- `selftest.py` 扩到 30 项（新增 init --force 保正文、meta 稿件导语/表格/前言识别）。

## 2.7.4

可用性与口径修复（不改故事生成规则）。

### 脚本调用与自动化
- 新增 `scripts/run.py` 统一入口：自动定位同目录脚本，解决“从工作区根目录运行 `python scripts/check.py` 找不到文件”的系统性问题；新增 `scripts/README.md`（Win/mac/Linux 示例与参数速查）。
- 全仓 18 处相对路径命令（14 处 check、9 处 voice、1 处 selftest）统一改为 `python "<技能目录>/scripts/run.py" check|voice|selftest`。
- `check.py` 改为**默认 strict**（有 error 退出码 1）；新增 `--no-strict` 兼容旧脚本。
- 新增 `--platform short`：通用短篇不卡单章、不要求章节行，解决“短篇无章节标题被误报章节识别 error”。

### 规则严重度对齐
- 新增 `references/rule-tiers.md`：T0 阻断 / T1 默认阻断 / T2 提示，逐条映射脚本标签与参数。
- `SKILL.md` 硬红线改用 `[硬]` / `[默认]` / `[偏好]` 三级：单章字数拆为 `[硬·门槛] <1000` 与 `[偏好·区间] 2000–3000/1800–2500`；账类词改 `[默认]`（`--allow-account` 降级词表，句式恒 error）；命名黑名单统一为 `[默认]`，`naming-conventions.md` 同步。
- `check.py`：英文直引号改为 error（代码块外）；番茄平台标题 5–30 字越界改为 error（其他平台仍 warning）。

### 流程顺序统一
- 唯一章流程固定为：初稿 → 结构初检 → `check --strict` 清零 → `voice --top 5` 定位 → 模板 J 只改 3–5 段 → 复跑 → 落盘 → 更新摘要/文风锚。
- 同步 `SKILL.md`、`context-memory.md`、`delivery-rules.md`、`human-voice.md`、`polish-pass.md`、`faq.md`；模板 J 明确“通读全篇、只在高风险处落笔”。
- “留 10–15 分钟二次回查”改为 Agent 可执行的反向通读清单（人类作者建议保留在说明中）。

### 交付与模板
- 短篇一次成稿（非连载）默认在对话贴全文 + 一行回执；中/长篇连载保持只回执。
- 模板 A / `long-prompts.md` 删除建文件夹、落盘、摘要维护等本地指令，改为独立的“【本地执行补充｜复制给外部 AI 时删除】”段；修正长篇前文窗口为外部 2–3 章（上限 5）、本地 2 章。
- 模板 A 补盐言短篇字数例外与“输出前自检 5 问”。
- 新增根目录 `README.md`、`LICENSE`（MIT）。

### 自测
- `selftest.py` 新增：默认 strict 退出码、`--no-strict`、英文引号 error、番茄标题长度 error、`--platform short` 不误报。

## 2.7.3

按 v2.7.2 审计报告修复 5 项遗留问题（不改故事生成规则）。

### 修复
- `check.py`：`--allow-account` 只对 `ACCOUNT_WORDS` 词表降级为提示，`ACCOUNT_PATTERNS` 账类句式恒为 error（与 `anti-watering.md` / `delivery-rules.md` / `SKILL.md` / `troubleshooting.md`「空泛句式仍要改」口径一致）。
- `check.py`：`--platform yanyan` 对「」成对豁免（`「` 与 `」` 均不触发「符号」提示）。
- `selftest.py`：临时目录不再用 `tempfile.TemporaryDirectory()`（沙盒对 0o700 目录无写权限会 PermissionError），改用 `os.makedirs` 建普通目录 + `shutil.rmtree(ignore_errors=True)` 清理，可用 `SHUANGWEN_SELFTEST_TMP` 指定可写目录；新增「`--allow-account` 不豁免账类句式」用例（共 17 项）。

### 文案口径统一
- `fanqie-official-checklist.md`：旧「每 3 句内有短句/长句」改回方向性指标（短句/长句各占 ≥10%、合计 ≥20%，句长 CV 向 0.6 靠，打斗/吵架章可整体偏短）。
- `long-form/long-prompts.md`（外部 AI 模板）：前文窗口改为「最近 2–3 章原文（上限 5 章）」；`project-structure.md` 改为「最近 2 章原文（可 1–2 章浮动）」。
- `narrative-loop.md`：标点连用补全为「！！」「？？」「！？」「？！」。
- `prompt-templates.md` 模板 A 四处（硬约束、自检、模板 I、模板 J）补齐四种标点连用禁令。

## 2.7.2

盐言短篇独立成专项（不污染通用规则），补齐官方口径、拒稿自查与脚本门禁。

### 新增
- 新建 `references/short-form-yanyan.md`：盐言官方规格与路由、导语/金句/简介/主角人设四件套（四维骨架、黄金三角、5 个原创骨架、3 种错误导语）、开头六型与官方结构节点、钩子节奏与付费点、人物/反转/结尾、拒稿模板解码与 12 问、逻辑对账清单、投稿红线、第七节「与现有规则的关系白名单」。
- `references/prompt-templates.md` 新增模板 K（盐言短篇导语：生成 / 优化），使用建议与组合用法补盐言行。
- `references/faq.md` 新增 Q23–Q25（盐言短篇/长篇分档与字数、四件套写法、拒稿模板「文笔风格、剧情逻辑经不起推敲，读者代入感较弱」怎么改），Q7 扩为盐言四件套与官方规格。
- `references/human-voice.md` 与 `scripts/voice_check.py` 神态套话表补「心中一凛、瞳孔微缩」。
- `references/troubleshooting.md` 新增「盐言短篇被拒 / 全稿字数不足」行，单章字数行补盐言短篇改跑 `--platform yanyan`。

### 路由与防污染
- `SKILL.md`：description 触发词补「盐言短篇、短篇导语、盐言投稿」（保留原「盐言」）；任务表、规则归属表、工作流程 1/3/4/8/9 补盐言短篇路由；路由优先级写明「平台是盐言且短篇 → 先读 `short-form-yanyan.md`，再回短篇模板 A–J，仅覆盖第七节白名单列出的差异」。
- `platform-specs.md`：盐言规格升级为官方口径（短篇 8k–10w 必须完结、长篇首投 ≥3w 总 10–30w、书名 ≤15、金句 ≤25、简介 ≥50、主角人设 ≤50 A VS B、标签 7、后台自动转「」），第五节补导语/主角人设/书名与引号写法，第六节加盐言短篇行。
- `delivery-rules.md`、`project-structure.md`、`book-naming.md`：导语/简介扩为 80–150 字与四件套，补主角人设字段与盐言短篇项目口径；通用短/中/长篇规则不变。
- `mid-form.md`、`long-form/pre-info.md`：人物卡补动机/缺陷，细纲可选「本章爽点」；`pre-info.md` 新增可选「投稿签约版大纲」（一句话简介、完整梗概 300–500 字可剧透、前 10 章细纲）。

### 脚本
- `check.py` 新增 `--platform yanyan`：不查单章 <1000 门槛与单章/均章区间、不报「」与章前内容、不报标题长度/缺失；改查全稿 ≥8000 字（error）与 >10 万字（warning）；无章节行也不报「章节识别」error（盐言短篇可只有导语 + 正文）。
- `selftest.py` 新增 4 项用例（盐言短篇不报单章错误、不报「」符号、<8000 字报 error、--strict 退出码 1）。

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
