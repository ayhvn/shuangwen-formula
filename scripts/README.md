# 脚本使用说明

所有脚本都是**纯标准库 Python 3**，不需要 pip 安装。

## 为什么用 `run.py`

`check.py` / `voice_check.py` / `selftest.py` 都在技能目录的 `scripts/` 下，而你的作品文件夹建在工作区根目录。**不要依赖“当前目录就是技能目录”**，否则会报 `can't open file .../scripts/check.py`。

统一用 `run.py` 做入口：它会自动找到同目录的脚本，再把参数原样转发。

## 先定位技能目录

`<技能目录>` 指包含 `SKILL.md` 和 `scripts/` 的那一层。常见位置：

- `%USERPROFILE%\.agents\skills\shuangwen-formula`
- `%USERPROFILE%\.zcode\skills\shuangwen-formula`
- 本机安装或交付目录（示例中统一用 `<技能目录>` 占位，使用前替换成实际路径，不要把版本号写死）

首次使用先确认一次，例如在 Git Bash：

```bash
ls "<技能目录>/scripts/check.py"
```

## 常用命令

### Git Bash / macOS / Linux

```bash
SKILL="<技能目录>"  # 先替换为本机实际路径

# 单章/连载（默认 strict：有 error 退出码 1）
python "$SKILL/scripts/run.py" check "中篇-修车铺/修车铺.txt" --platform fanqie --json

# 通用短篇（不卡单章、不要求章节行）
python "$SKILL/scripts/run.py" check "短篇-题目/题目.txt" --platform short --json

# 盐言短篇
python "$SKILL/scripts/run.py" check "短篇-题目/题目.txt" --platform yanyan --json

# 机器腔表层体检（只改风险最高的 3–5 段）
python "$SKILL/scripts/run.py" voice "中篇-修车铺/修车铺.txt" --top 5 --json

# 平台字段体检（盐言：书名/金句/简介/人设/导语/标签）
python "$SKILL/scripts/run.py" meta "短篇-题目/前置信息与封面提示词.md" --platform yanyan --json

# 一键建项目（短/中/长篇）
python "$SKILL/scripts/run.py" init --type mid --title 修车铺 --platform fanqie --dir "E:/ZCode工作区"

# 文档口径检查（维护者）
python "$SKILL/scripts/run.py" lint --json

# 维护者自测（普通写作不用跑）
python "$SKILL/scripts/run.py" selftest
```

### Windows PowerShell

```powershell
$SKILL = "<技能目录>"  # 先替换为本机实际路径
python "$SKILL\scripts\run.py" check "中篇-修车铺\修车铺.txt" --platform fanqie --json
python "$SKILL\scripts\run.py" voice "中篇-修车铺\修车铺.txt" --top 5 --json
```

### Windows CMD

```bat
set SKILL=<技能目录>
rem 先替换为上一步的实际路径
python "%SKILL%\scripts\run.py" check "中篇-修车铺\修车铺.txt" --platform fanqie --json
```

## 参数速查

| 脚本 | 参数 | 作用 |
|---|---|---|
| check | `--platform general` | 通用长篇/中篇 2000–3000 字/章 |
| check | `--platform fanqie` | 番茄 1800–2500 字/章；标题 5–30 字为 error |
| check | `--platform yanyan` | 盐言短篇：全稿 ≥8000，不卡单章，不报「」 |
| check | `--platform short` | 通用短篇：不卡单章、不要求章节行 |
| check | `--single` | 无章节行时按全文单章体检 |
| check | `--allow-account` | 账类词降级为提示（空泛账类句式仍 error） |
| check | `--no-strict` | 兼容旧脚本：有 error 也退出 0 |
| check | `--json` | 输出结构化结果，便于程序读取 |
| voice | `--top N` | 列出风险最高的 N 段（默认 5） |
| voice | `--json` | 输出 `per_chapter` / `worst_paras` / `terms` |
| meta | `--platform yanyan` | 盐言字段：书名 ≤15、金句 ≤25、简介 ≥50、人设 ≤50、导语 80–150、标签 7 |
| meta | `--platform fanqie` | 番茄简介 ≤500；其他字段仅提示 |
| init | `--type short/mid/long` | 建项目目录 + 前置信息/摘要/文风锚模板 |
| init | `--force` | 已存在时补/覆盖模板（不删正文） |
| lint | `--json` | 检查版本文档口径一致（维护者） |
