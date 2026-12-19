<p align="center">
  <img src="assets/last72.png" width="100%" alt="Last72 · 给我三天，还你一个学期。考前夜，台灯下的学生和一只小黑猫。">
</p>

<h1 align="center">把老师的课件和作业，变成你的 AI 期末私教</h1>

<p align="center">Last72 帮你选出最值得练的题，用大白话讲透解法，再盖住答案考你一次。</p>

<p align="center">
  <strong><a href="NotebookLM.md">复制 Gemini Notebook 提示词 ↗</a></strong>　 · 　<a href="#try">先试一道题</a>　 · 　<a href="#local">用 AI Agent</a>
</p>

<p align="center"><a href="https://github.com/CodaOffMap/Last72/releases/latest/download/Last72-skill.zip">下载通用 Agent Skill</a>　 · 　<a href="https://github.com/CodaOffMap/Last72/releases/latest">查看全部下载</a></p>

## 明早就考，几百页课件从哪儿翻起？

**先找两份东西。** 老师最后一节复习课的记录，和这学期布置过的作业。前者告诉你老师强调了什么，后者告诉你试卷上的问题可能长什么样。

1. 打开 [Gemini Notebook](https://notebooklm.google.com/)（原 NotebookLM），新建或打开这门课的笔记本，选中相关资料。手头只有一张作业也能开始。
2. 打开 [Last72 提示词](NotebookLM.md)，复制全文，粘贴进笔记本的**对话框**。
3. **选一个倒计时**，把里面的话加在末尾，一起发送。

<details open>
<summary><strong>还剩一晚　｜　上课没跟上，先争取及格</strong></summary>

```text
我只剩 6 小时复习高等数学，闭卷，目标及格。专业词从头讲。
先找老师强调过、作业里也出现过的题型。标出出处。
如果今晚只能练三道题，选哪三道？
先带我做第一道，别给答案。
```

</details>

<details>
<summary><strong>还剩三天　｜　想把整门课串起来</strong></summary>

```text
我有三天复习高等数学。把解法相同的题放在一起。
第一天找规律，第二天练原题，第三天回测错题。
先给我看全貌，再用一道原题讲清第一个板块。
```

</details>

<details>
<summary><strong>还剩一小时　｜　公式都眼熟，怕上场写不出第一步</strong></summary>

```text
高等数学还有一小时开考。挑最值得回测的原题，一次给一道。
我只说用什么方法、判断依据和第一步。
答对就过，答错只补那个缺口。
最后留给我一张进考场前能扫完的易错清单。
```

</details>

<a id="try"></a>

## 高等数学｜积分算出来是 0，小黑猫就没动过吗？

> **你**　定积分不是求面积吗？面积怎么还能抵消？
>
> **Last72**　想象小黑猫沿直线跑，向右算正。它先往左跑了 4 米，又往右跑了 4 米。你说的“0”，是它离起点的距离，还是它总共跑过的路？

![小黑猫的速度随时间从每秒负 4 米匀速增加到正 4 米。前两秒向左，后两秒向右，两个三角形面积相等。](last72/references/velocity.svg)

**换成卷面上的题。** 小猫的速度为 $v(t)=2t-4$（米/秒）。求前 4 秒内的位移和路程。

<details>
<summary>给我一点提示</summary>

先找小猫什么时候掉头。令 $v(t)=0$，得到 $t=2$。横轴下方的三角形代表向左跑的距离，上方的代表向右跑的距离。两个三角形的底都是 2 秒，高都是 4 米/秒。

</details>

<details>
<summary><strong>我算完了，对一下答案</strong></summary>

每个三角形的面积都是 2 × 4 ÷ 2 = 4 米。区别在于，往左跑的那段算不算负数。

- **位移**看位置变了多少，方向相反可以抵消。$\int_0^4 v(t)\,dt=-4+4=0$ 米。
- **路程**看一共跑了多远，往哪边跑都得算。$\int_0^4 |v(t)|\,dt=4+4=8$ 米。

记住这个区别，遇到曲线和横轴围成的面积也能用。先看函数在哪儿变号，再把各段面积加起来。

**换个条件。** 如果只算前 3 秒，位移和路程又是多少？

<details>
<summary>核对变式</summary>

第 2 秒到第 3 秒之间，速度从 0 增至 2 米/秒，小猫只向右跑了 1 米。位移是 **−3 米**，路程是 **5 米**。

</details>

</details>

## 合上答案，才知道自己会不会

**为什么先做题？** [这个时代最好的学习方法 · 从一道高数题说起](last72/references/learning-by-doing.md)

看到解法觉得“原来如此”，很容易就翻篇了。试着在对话里多说两句。

| 什么时候 | 你可以直接说 |
| --- | --- |
| 刚看完答案 | 隔两道题再考我这题。别提醒我该用哪个公式。 |
| 听不懂某一步 | 从我最后说对的那一步接着讲。换个生活里的例子，先别加新术语。 |
| 今晚学不动了 | 记下我独立做对的题、靠提示才会的题和明天第一题。 |

换对话时，把最后这份记录贴回去，就能从昨天卡住的地方继续。

<a id="local"></a>

## 所有 AI Agent 都能用吗？

Last72 面向所有能接收文本指令的 AI Agent。可以直接粘贴使用，也可以安装为 Skill。

**支持 Agent Skills**　[下载通用 Skill](https://github.com/CodaOffMap/Last72/releases/latest/download/Last72-skill.zip)，安装解压出的 [last72 文件夹](last72/)，然后说“用 Last72 带我复习高等数学”。

**只支持聊天**　打开 [SKILL.md](last72/SKILL.md)，从「Last72 · 期末复习教练」标题开始复制正文，和第一道题一起发给 AI。暂停时保存续学记录，下次贴回来即可。

能否读文件、运行代码、转写或保存进度，取决于你使用的助手和权限。只有对话功能也能逐题练习。

<details>
<summary>展开安装和本地资料整理说明</summary>

1. [下载并解压](https://github.com/CodaOffMap/Last72/archive/refs/heads/main.zip)，找到含有 `SKILL.md` 的内层 `last72` 文件夹。
2. 按你的工具提供的安装方式导入整个文件夹，保留 `references/`。例如 Codex 可放在 `~/.agents/skills/last72/`，Claude Code 可放在 `~/.claude/skills/last72/`。`~` 代表用户主目录。
3. 在新会话里告诉 Last72 科目。本机桌面可写时，默认使用 `Last72/高等数学/`，每科一个文件夹。你也可以指定已有目录。

**不用先整理文件。** 把资料放进对应科目，优先放复习 PPT、最后几节课的录音或转写、平时作业。其他课件、课堂录音、个人笔记和往年卷也可以放进去。还能找老师要一份教学大纲，用来查漏。

建目录、读取本课资料、本地转写和保存进度，Last72 会简短告知后直接做。涉及额外付费或向外部服务发送资料时才会请你确认。它会对照老师最后几节课强调的内容和作业，把明确的考试范围与推测的重点分开。

在允许写入的课程目录中，复习路线、逐题进度和考前速览分别保存在 `review/plan.md`、`review/progress.md`、`review/cheatsheet.md`。

</details>

---

Last72 按 [MIT 许可证](LICENSE) 开源。模型服务的额度和费用由你使用的平台决定。只上传有权分享的资料。考点推断不等于考试范围，重要公式和题图请核对原件。
