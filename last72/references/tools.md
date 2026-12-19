# Last72 的三件工具

按需要单独用。你可以用更合适的原生检索、视觉理解、计算工具或自写代码。学生只看到跟眼前这道题有关的结果。

下面从 Skill 的 `last72/` 目录运行。把 `课程目录` 换成已有科目的实际路径，参数分开传，别把课件文字拼成 shell 命令。支持 Python 3.9+，也可用 `python3` 或 `py`。无需联网或注册服务。

## 找到原话 → 看上下文 → 留下依据

```sh
python -B -X utf8 scripts/sources.py "课程目录" "路程" "期末复习.pptx" "第16周.srt" "作业.pdf"
python -B -X utf8 scripts/sources.py "课程目录" "路程" "期末复习.pptx" --at P6 --save "作业3-2 位移与路程" "据课件推断"
```

- 先查再选。第二行是假设第 6 页确有原文的示例。用返回的 `file` 和 `at`，脚本重读该位置，唯一命中才把原文节选追加到 [plan.md](../assets/plan.md)。多份依据可分别记录。判断由你结合学期、题型和上下文给出。
- PPTX 按放映顺序、PDF 按文件页序（可选 pypdf）从 P1 算起。UTF-8 的 TXT、MD 用 L1 起算，SRT、VTT 用字幕起始时间，如 `00:10:00,000`。字幕引用标为转写，准确性另核。
- `hits` 是文本片段命中，`unchecked` 是读取异常。无命中不代表没讲过。图像、跨页文字、备注、扫描件与录音用其他可用手段核对。教师明示与个人推断分开写。

## 留下这一次的证据 → 下次接着练

```sh
python -B -X utf8 scripts/review.py "课程目录" resume --new-session
python -B -X utf8 scripts/review.py "课程目录" record "作业3-2" "跟做" --step "能找出转向时刻" --cause "把位移当路程" --note "用计步器类比，下次撤掉提示"
python -B -X utf8 scripts/review.py "课程目录" resume --ready
python -B -X utf8 scripts/review.py "课程目录" record "作业3-2" "独立完成" --step "独立分段并算出 8 米"
```

- 每次有效尝试在 [progress.md](../assets/progress.md) 追加一行。同题用稳定编号，变式另编号。状态可自由写。依据学生实际作答判定，刚看答案的复写记跟做。
- 默认隔两道不同题或下次开局提醒。可用 `--due 2027-01-10T09:30` 指定时间（无偏移量按本机时间），用 `--due -` 取消。“独立完成”默认不再提醒。提醒只供选题参考，不会自动升级掌握状态。
- `resume` 给出每题最新尝试、历史最近错因和回测时间。`--ready` 只看当前到期题，`--new-session` 用于真正换了一次学习。脚本只识别模板表格，另读已有笔记和手写断点。
- 按需自动创建缺少的单份记录。`review.py "课程目录" init` 可一次补齐三份模板，保留旧文件。同一门课按次写入。考前用 [cheatsheet.md](../assets/cheatsheet.md) 合并通法与易错点。

## 另起一种算法 → 找到第一处偏差

```sh
python -B -X utf8 scripts/check.py -- "4+4" "8"
python -B -X utf8 scripts/check.py -- "integral(abs(2*t-4),t,0,4)" "8"
python -B -X utf8 scripts/check.py -- "diff(sin(x)**2,x)" "sin(2*x)"
python -B -X utf8 scripts/check.py -- "(x+1)**2" "x**2+1"
```

从题意独立列式，与学生的关键一步或答案比较。上例可用速度图的两个三角形面积交叉核对积分。最后一式会给出反例，可追问“把 x 换成 1，两边各是多少？”

- 标准库按精确分数算十进制与四则运算。可选 SymPy 支持实变量、`pi`、正整数次幂 `**`、`sin cos exp log sqrt abs`、求导和定积分。参数传入短算式，不执行任意 Python。复杂模型换合适工具，计算设合理超时。
- 读 JSON 的 `status`，看 `difference`、`conditions` 和可能的 `counterexample`。`match` 只表示给定式子在相应条件下算得一致。`different` 表示结果不同或有反例。`unknown` 表示尚未证实。另核题意、单位、定义域、可导性与舍入要求，保留疑点。

## 没有脚本也能用

有文件工具就按需套用三份 Markdown 模板。只能对话时，给学生一条能复制到下次会话的记录即可。

> 高数 · 还剩 4 小时｜作业 3-2 · 跟做｜能找出转向时刻，路程漏取绝对值｜下次不提示，重做原题。
