# Last72 随用工具

按需要单独用。你可以用更合适的原生检索、视觉理解、计算工具或自写代码。学生只看到跟眼前这道题有关的结果。

**学生做完第一题之前不用跑任何脚本。** 记录可以攒到板块结束一起写。只复习一两个小时，通常用不上题目索引、路线和小测脚本。

下面从 Skill 的 `last72/` 目录运行。把 `课程目录` 换成已有科目的实际路径，参数分开传，别把课件文字拼成 shell 命令。支持 Python 3.9+，也可用 `python3` 或 `py`。无需联网或注册服务。首次安装可运行 `python -B -c "import importlib.util as u; print({m:bool(u.find_spec(m)) for m in ('sympy','pypdf')})"` 检查可选库。缺少时用已有的文档阅读、验算工具，不耽误开练。

## 找到原话 → 看上下文 → 留下依据

```sh
python -B -X utf8 scripts/sources.py "课程目录" "路程" "期末复习.pptx" "第16周.srt" "作业.pdf"
python -B -X utf8 scripts/sources.py "课程目录" "路程" "期末复习.pptx" --at P6 --save "作业3-2 位移与路程" "据课件推断"
```

- 先查再选。第二行是假设第 6 页确有原文的示例。用返回的 `file` 和 `at`，脚本重读该位置，多次命中时用 `--hit 2` 等明确选中一处，才把节选追加到 [plan.md](../assets/plan.md)。多份依据可分别记录。判断由你结合学期、题型和上下文给出。
- PPTX 按演示顺序，演讲者备注单列为 `P6-备注`。PDF 按文件页序（可选 pypdf）从 P1 算起。UTF-8 的 TXT、MD 用 L1 起算，SRT、VTT 用字幕起始时间，如 `00:10:00,000`。字幕引用标为转写，准确性另核。
- `hits` 是文本片段命中，`unchecked` 是读取异常。无命中不代表没讲过。忽略大小写和空白，支持相邻两行或两段字幕，区间用 `~` 连接。可用 `--also` 补检可能的转写错字，注意核对时间间隔和原意。图片、跨页文字、扫描件和录音另核。教师明示与个人推断分开写。

## 从题目长出地图

先带练，遇到值得保留的题再补索引。下面用两道自拟题演示。命令沿用同一课程目录。

```sh
python -B -X utf8 scripts/review.py "课程目录" link Q1 --topic 运动 --rule 正负抵消 --source 自拟 --basis 推断 --priority 5 --minutes 6 --stem "速度 v(t)=2t-4 米/秒。求前 4 秒内的位移和路程。"
python -B -X utf8 scripts/review.py "课程目录" link Q2 --topic 几何 --rule 正负抵消 --source 自拟 --minutes 5 --stem "求 y=x 与横轴在 -1 到 2 之间围出的总面积。"
python -B -X utf8 scripts/review.py "课程目录" map
```

- `link` 追加到 plan.md 的题目索引。题号、板块、规律、预计分钟数必填。优先级 1–5，5 最高，默认 3。结合明示范围、分值与实际卡点判断，不能当作押题概率。需要修改就以相同题号再写一条完整记录。
- `--needs Q1 Q2` 表示两道前置题。`--variant-of Q1` 标出变式对应的原题。题号用不含空格的稳定短名。`--stem` 可选，只写完整题干，别放板块名、答案、出处或解法。依赖图表或多行代码的题，直接用原件出题。
- `map` 以规律分组，保留题目出处、未练项、当前表现与最近错因。旧进度中未建索引的题在 `unlinked`，可逐步补齐。旧版自由文本路线仍需阅读。

## 留下这一次的证据 → 下次接着练

```sh
python -B -X utf8 scripts/review.py "课程目录" resume --new-session
python -B -X utf8 scripts/review.py "课程目录" record "作业3-2" "跟做" --step "能找出转向时刻" --cause "把位移当路程" --note "用计步器类比，下次撤掉提示"
python -B -X utf8 scripts/review.py "课程目录" resume --ready
python -B -X utf8 scripts/review.py "课程目录" record "作业3-2" "独立完成" --step "独立分段并算出 8 米"
```

- 每次有效尝试在 [progress.md](../assets/progress.md) 追加一行。同题用稳定编号，变式另编号。推荐状态为“卡住、会选法、跟做、独立完成、变式通过”。“独立做对、已掌握”按独立完成归类，“迁移通过”按变式通过归类。其他自定义状态默认待回测。依据学生实际作答判定，刚看答案的复写记跟做。
- 默认隔两道不同题或下次开局提醒。可用 `--due 2027-01-10T09:30` 指定时间（无偏移量按本机时间），用 `--due -` 取消。“独立完成”和“变式通过”默认不再提醒。提醒只供选题参考，不会自动升级掌握状态。
- `resume` 给出每题最新尝试、历史最近错因和回测时间。`--ready` 只看当前到期题，`--new-session` 用于真正换了一次学习。脚本只识别模板表格，另读已有笔记和手写断点。
- 按需自动创建缺少的单份记录。`review.py "课程目录" init` 可一次补齐三份模板，保留旧文件。同一门课按次写入。考前用 [cheatsheet.md](../assets/cheatsheet.md) 合并通法与易错点。

## 重排和验收

```sh
python -B -X utf8 scripts/review.py "课程目录" route --minutes 35 --reserve 12
python -B -X utf8 scripts/review.py "课程目录" exam --minutes 12 --count 2
```

- 每次时间或掌握情况变化，传入真实剩余分钟数。`route` 扣掉预留时间，先排优先级高的题及其前置题，跳过已通过和暂不到期的题。看 `deferred` 里的暂缓原因。时间不够时可改练关键判断，别把口述算成完整解答。`resume --ready` 按优先级列出到期题。
- `exam` 在预算内优先跨板块，原题与同源变式只取一道，刚跟做的题留待回测。可加 `--practiced` 限已练题。真正换了一次学习，`route` 和 `exam` 均可加 `--new-session`。材料不够就少出，只有一个板块时如实说明。
- 开考前核对允许工具和题干。只展示题干、卷面序号与时限，提醒学生计时。脚本按本机时间登记起止，无法自动收卷。学生交卷前不判分，不展示[教师记录](../assets/exams.md)。中途切回带练也要结束小测，把受助题记为跟做。

交卷后运行以下命令取回题号、耗时和超时标记。对照学生写出的每一步、原题和评分依据统一批改。下方仅演示一种可能的作答，不能照抄为学生成绩。

```sh
python -B -X utf8 scripts/review.py "课程目录" submit
python -B -X utf8 scripts/review.py "课程目录" record Q1 会选法 --step "能找出折返点" --cause "漏写单位，未算出路程" --note "卷面补全分段，再检查单位"
python -B -X utf8 scripts/review.py "课程目录" route --minutes 18
```

## 另起一种算法 → 找到第一处偏差

```sh
python -B -X utf8 scripts/check.py -- "4+4" "8"
python -B -X utf8 scripts/check.py -- "integral(abs(2*t-4),t,0,4)" "8"
python -B -X utf8 scripts/check.py -- "diff(sin(x)**2,x)" "sin(2*x)"
python -B -X utf8 scripts/check.py -- "(x+1)**2" "x**2+1"
```

从题意独立列式，与学生的关键一步或答案比较。上例可用速度图的两个三角形面积交叉核对积分。最后一式会给出反例，可追问“把 x 换成 1，两边各是多少？”

- 标准库按精确分数算十进制与四则运算。可选 SymPy 支持实变量、`pi`、自然常数 `e`、小整数和分数次幂（如 `x**(-1)`、`x**(1/2)`）、`sin cos tan atan exp log sqrt abs`、求导、定积分和有限点双侧极限（如 `limit(sin(x)/x,x,0)`）。分数幂取非负底数。参数传入短算式，不执行任意 Python。复杂模型换合适工具，计算设合理超时。
- 读 JSON 的 `status`，看 `difference`、`conditions` 和可能的 `counterexample`。`match` 只表示给定式子在相应条件下算得一致。`different` 表示结果不同或有反例。`unknown` 表示尚未证实。另核题意、单位、定义域、可导性与舍入要求，保留疑点。

## 没有脚本也能用

有文件工具就按需套用三份 Markdown 模板。只能对话时，给学生一条能复制到下次会话的记录即可。

> 高数 · 还剩 4 小时｜作业 3-2 · 跟做｜能找出转向时刻，路程漏取绝对值｜下次不提示，重做原题。
