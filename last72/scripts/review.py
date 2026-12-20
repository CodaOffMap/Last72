import argparse
import html
import json
import os
import tempfile
import sys
from datetime import datetime
from pathlib import Path

from practice import PASSED, catalog, exam_event, learning_map, level, paper, route

ASSETS = Path(__file__).resolve().parents[1] / "assets"
LATER = "隔两题或下次开局"


def target(course, name):
    root = course.resolve(strict=True)
    path = root / "review" / (name + ".md")
    if path.resolve() != path or path.is_symlink() or path.parent.is_symlink():
        raise ValueError("review 记录不能指向其他路径")
    if path.exists() and (not path.is_file() or path.stat().st_nlink > 1):
        raise ValueError("请使用独立的 Markdown 记录文件")
    return path


def template(name):
    return (ASSETS / (name + ".md")).read_text(encoding="utf-8")


def ensure(course, name):
    path = target(course, name)
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        with path.open("x", encoding="utf-8") as f:
            f.write(template(name))
    return path


def header(name, index=False):
    tables = [b for b in template(name).strip().split("\n\n") if b.startswith("|")]
    return tables[-2 if index else -1].splitlines()


def append_row(course, name, fields, index=False):
    path = ensure(course, name)
    raw = path.read_bytes()
    old = raw.decode("utf-8")
    nl = "\r\n" if "\r\n" in old else "\n"
    lines = old.splitlines(keepends=True)
    head = header(name, index)
    pos = next((i+2 for i in reversed(range(len(lines)-1))
                if [s.strip() for s in lines[i:i+2]] == head), None)
    if pos is None:
        lines.append(nl * 2 + nl.join(head) + nl)
        pos = len(lines)
    while pos < len(lines) and lines[pos].startswith("|"):
        pos += 1
    cells = [html.escape(" ".join(v.splitlines()).strip(), quote=False).replace("|", "&#124;")
             for v in fields]
    if not lines[pos-1].endswith("\n"):
        lines[pos-1] += nl
    lines.insert(pos, "| " + " | ".join(cells) + " |" + nl)
    # Keep handwritten notes below their original table, including old line endings.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        f.write("".join(lines).encode("utf-8"))
    try:
        if path.read_bytes() != raw:
            raise ValueError("文件刚被其他程序修改，请重读后再记")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def table(course, name, index=False):
    path = target(course, name)
    if not path.exists():
        return
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    head = header(name, index)
    active = False
    for i, line in enumerate(lines):
        if lines[i:i+2] == head:
            active = True
        elif not line.startswith("|"):
            active = False
        elif active and line != head[1]:
            cells = [html.unescape(s.strip()) for s in line.strip()[1:-1].split("|")]
            if len(cells) == head[0].count("|") - 1 and line.rstrip().endswith("|"):
                yield cells
            else:
                print(f"{name}.md 第 {i+1} 行需手动核对", file=sys.stderr)


def summary(rows, now, new_session=False):
    latest, mistakes = {}, {}
    for i, row in enumerate(rows):
        latest[row[1]] = i
        if row[4]:
            mistakes[row[1]] = row[4]
    result = []
    for q, i in sorted(latest.items(), key=lambda pair: pair[1]):
        at, _, status, step, _, tip, due = rows[i]
        status = level(status)
        if due == LATER and status in PASSED:
            due = "-"
        if due == LATER:
            ready = new_session or len({r[1] for r in rows[i+1:] if r[1] != q}) >= 2
        elif due and due != "-":
            try:
                ready = datetime.fromisoformat(due).astimezone() <= now
            except ValueError:
                ready = None
        else:
            ready = False
        result.append(dict(question=q, at=at, status=status, step=step,
                           last_error=mistakes.get(q, ""), note=tip, due=due, ready=ready))
    return result


def main():
    p = argparse.ArgumentParser(description="在指定科目内维护 Markdown 记录")
    p.add_argument("course", type=Path)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("init", help="仅补缺失模板")
    r = sub.add_parser("record", help="追加一次尝试")
    r.add_argument("question")
    r.add_argument("status", help="如 跟做、卡住、独立完成")
    for field in ("step", "cause", "note"):
        r.add_argument("--" + field, default="")
    r.add_argument("--due", help="ISO 时间，或 - 取消回测")
    s = sub.add_parser("resume", help="查看各题最新情况")
    s.add_argument("--new-session", action="store_true", help="已进入下次学习")
    s.add_argument("--ready", action="store_true", help="只列到期题")
    link = sub.add_parser("link", help="将题目挂到学习地图，重复题号以最后一条为准")
    link.add_argument("question")
    for key in ("topic", "rule", "source", "basis", "variant-of", "stem"):
        link.add_argument("--" + key, default="")
    link.add_argument("--priority", type=int, choices=range(1, 6), default=3)
    link.add_argument("--minutes", type=int, required=True)
    link.add_argument("--needs", nargs="+", default=[])
    sub.add_parser("map", help="按规律合并板块、原题、变式和作答证据")
    for cmd in ("route", "exam"):
        arg = sub.add_parser(cmd)
        arg.add_argument("--minutes", type=int, required=True)
        arg.add_argument("--new-session", action="store_true")
        if cmd == "route":
            arg.add_argument("--reserve", type=int, default=0)
        else:
            arg.add_argument("--count", type=int, default=3)
            arg.add_argument("--practiced", action="store_true", help="只从已有作答记录的题里选")
    sub.add_parser("submit", help="交卷后返回卷面题号与用时")
    a = p.parse_args()
    now = datetime.now().astimezone().replace(microsecond=0)
    if hasattr(a, "minutes") and (a.minutes < 1 or getattr(a, "count", 1) < 1):
        p.error("分钟数、题数应为正数")
    if a.action == "init":
        for name in ("plan", "progress", "cheatsheet"):
            print(ensure(a.course, name))
    elif a.action == "link":
        if any(not q or len(q.split()) != 1 for q in [a.question, *a.needs, a.variant_of or "-"]):
            p.error("索引题号不能含空格")
        row = [a.question, a.topic.strip(), a.rule.strip(), a.source, a.basis, str(a.priority),
               str(a.minutes), " ".join(a.needs), a.variant_of, a.stem]
        catalog([row])
        append_row(a.course, "plan", row, index=True)
    elif a.action == "record":
        if not a.question.strip() or not a.status.strip():
            p.error("题号与状态不能为空")
        a.status = level(a.status)
        due = a.due or ("-" if a.status in PASSED else LATER)
        if due not in ("-", LATER):
            due = datetime.fromisoformat(due).isoformat()
        append_row(a.course, "progress", [now.isoformat(timespec="seconds"),
                   a.question, a.status, a.step, a.cause, a.note, due])
        print(a.question, a.status, due)
    else:
        items = {} if a.action == "submit" else catalog(table(a.course, "plan", index=True))
        view = summary(list(table(a.course, "progress")), now, getattr(a, "new_session", False))
        if a.action == "resume":
            result = [v for v in view if v["ready"] or not a.ready]
            if a.ready:
                result.sort(key=lambda v: -items.get(v["question"], {}).get("priority", 0))
        elif a.action == "map":
            result = learning_map(items, view)
        elif a.action == "route":
            result = route(items, view, a.minutes, a.reserve)
        else:
            chosen = None
            if a.action == "exam":
                if a.practiced:
                    tried = {r["question"] for r in view}
                    items = {q: v for q, v in items.items() if q in tried}
                chosen = paper(items, view, a.minutes, a.count)
            event, result = exam_event(list(table(a.course, "exams")), now, chosen,
                                       getattr(a, "minutes", None))
            append_row(a.course, "exams", event)
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as e:
        sys.exit(str(e))
