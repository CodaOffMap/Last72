# Finals Review · 期末复习教练

用老师给的题备考。先找出时间该花在哪儿，再逐题练到能独立完成。适合资料已经齐全、时间有限的课程。

两种方式都能独立带你复习。先找出一类题背后的共同规律，再用大白话讲到你能自己推出来。

### 在 NotebookLM 使用

打开课程笔记本，选中本次需要的来源。复制 [NotebookLM 提示词](NotebookLM.md) 全文到对话框，在末尾填写目标和时间，发送即可。它是一份纯文本指令，无需启动本地 Agent。换对话时贴上上次的进度记录。

### 在支持 Agent Skills 的工具中使用

把包含 [SKILL.md](finals-review/SKILL.md) 的内层 finals-review 目录放入工具的技能目录。例如 Claude Code 使用 ~/.claude/skills/finals-review/，Codex 可使用 ~/.agents/skills/finals-review/。打开新会话，提供课程资料或指定可读取目录。

> 用 finals-review 带我复习。我只剩 6 小时，闭卷，目标及格。先看复习课和作业，给我排序依据，然后只带我做第一题。

本地 Agent 可以按需调用工具验算、画图。在获准的可写课程目录中，它会按进度维护 `review/plan.md`（路线）、`review/progress.md`（断点和回测）、`review/cheatsheet.md`（考前速览）。

### 怎么判断有用

看学生能否独立完成原题、换条件后能否继续做、下次能否接着上次的断点学习。[查看虚构案例与验收方式](examples/session.md)。

### 边界

这是提示词和交互流程，不附带模型、课程原件、自动阅卷服务或长期记忆数据库。来源读取和进度保存能力取决于运行环境。引用、公式和图示需要对照原件核实。使用云模型时，仅提供有权分享的资料。
