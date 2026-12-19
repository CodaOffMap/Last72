import argparse
import html
import json
import sys
from datetime import datetime
from pathlib import Path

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


def append_row(course, name, fields):
    path = ensure(course, name)
    existing = path.read_text(encoding="utf-8-sig")
    header = template(name).strip().split("\n\n")[-1]
    # Resume an existing table only when it is the last block of the file.
    block = existing.rstrip("\n").split("\n\n")[-1].splitlines()
    same = block[:2] == header.splitlines() and all(s.startswith("|") for s in block)
    cells = [html.escape(" ".join(v.splitlines()), quote=False).replace("|", "&#124;")
             for v in fields]
    with path.open("a", encoding="utf-8") as f:
        if not same or existing.endswith("\n\n"):
            f.write("\n\n" + header + "\n")
        elif not existing.endswith("\n"):
            f.write("\n")
        f.write("| " + " | ".join(cells) + " |\n")


def attempts(path):
    if not path.exists():
        return
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    header = template("progress").strip().splitlines()[-2:]
    active = False
    for i, line in enumerate(lines):
        if lines[i:i+2] == header:
            active = True
        elif not line.startswith("|"):
            active = False
        elif active and line != header[1]:
            cells = [html.unescape(s.strip()) for s in line.strip().strip("|").split("|")]
            if len(cells) == 7:
                yield cells
            else:
                print(f"第 {i+1} 行需手动核对", file=sys.stderr)


def summary(rows, now, new_session=False):
    latest, mistakes = {}, {}
    for i, row in enumerate(rows):
        latest[row[1]] = i
        if row[4]:
            mistakes[row[1]] = row[4]
    result = []
    for q, i in sorted(latest.items(), key=lambda pair: pair[1]):
        at, _, status, step, _, tip, due = rows[i]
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
    a = p.parse_args()
    now = datetime.now().astimezone()
    if a.action == "init":
        for name in ("plan", "progress", "cheatsheet"):
            print(ensure(a.course, name))
    elif a.action == "record":
        if not a.question.strip() or not a.status.strip():
            p.error("题号与状态不能为空")
        due = a.due or ("-" if a.status == "独立完成" else LATER)
        if due not in ("-", LATER):
            due = datetime.fromisoformat(due).isoformat()
        append_row(a.course, "progress", [now.isoformat(timespec="seconds"),
                   a.question, a.status, a.step, a.cause, a.note, due])
        print(a.question, a.status, due)
    else:
        rows = list(attempts(target(a.course, "progress")))
        view = summary(rows, now, a.new_session)
        print(json.dumps([v for v in view if v["ready"] or not a.ready], ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as e:
        sys.exit(str(e))
