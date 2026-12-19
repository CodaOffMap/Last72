import argparse
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from review import append_row


def passages(path):
    suffix = path.suffix.lower()
    if suffix == ".pptx":
        with ZipFile(path) as ppt:
            # Slide part numbers need not follow the visible presentation order.
            rels = ET.fromstring(ppt.read("ppt/_rels/presentation.xml.rels"))
            targets = {r.get("Id"): r.get("Target") for r in rels}
            deck = ET.fromstring(ppt.read("ppt/presentation.xml"))
            for i, slide in enumerate(deck.findall("./{*}sldIdLst/{*}sldId"), 1):
                rid = next(v for k, v in slide.items() if k.endswith("}id"))
                part = targets[rid]
                xml = ET.fromstring(ppt.read(part[1:] if part.startswith("/") else "ppt/" + part))
                yield f"P{i}", " ".join("".join(t.text or "" for t in para.iterfind(".//{*}t"))
                                       for para in xml.iterfind(".//{*}p"))
    elif suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ValueError("缺少可选 pypdf，改用可用的读页工具")
        for i, page in enumerate(PdfReader(path).pages, 1):
            yield f"P{i}", page.extract_text() or ""
    elif suffix in (".srt", ".vtt"):
        for block in re.split(r"\n[ \t]*\n", path.read_text(encoding="utf-8-sig")):
            lines = block.splitlines()
            for i, line in enumerate(lines):
                if "-->" in line:
                    start = line.split("-->")[0].strip()
                    yield start, " ".join(lines[i+1:])
                    break
    elif suffix in (".txt", ".md"):
        with path.open(encoding="utf-8-sig") as f:
            for i, line in enumerate(f, 1):
                yield f"L{i}", line.strip()
    else:
        raise ValueError("请用原件阅读工具或已有转写")


def find(root, name, query, at=None):
    path = (root / name).resolve(strict=True)
    relative = path.relative_to(root).as_posix()
    if not path.is_file():
        raise ValueError("请指定单个文件")
    readable = False
    for loc, original in passages(path):
        if at and loc != at:
            continue
        line = " ".join(original.split())
        readable |= bool(line)
        pos = line.find(query)
        if pos >= 0:
            left, right = max(0, pos - 70), pos + len(query) + 70
            excerpt = ("…" if left else "") + line[left:right] + ("…" if right < len(line) else "")
            yield dict(file=relative, at=loc, excerpt=excerpt)
    if not readable:
        raise ValueError("指定范围无可读文本，需核对原件或图片")


def main():
    p = argparse.ArgumentParser(description="在本课指定文件中定位原文，不判断考试范围")
    p.add_argument("course", type=Path)
    p.add_argument("query")
    p.add_argument("files", nargs="+")
    p.add_argument("--at", help="例如 P3、L25、00:10:11,000")
    p.add_argument("--save", nargs=2, metavar=("考点或题号", "判断"))
    a = p.parse_args()
    root = a.course.resolve(strict=True)
    query = " ".join(a.query.split())
    if not query:
        p.error("请输入要查找的原文片段")
    if a.save and (not a.at or len(a.files) != 1):
        p.error("保存时请指定一个原件和 --at 位置")
    found, errors = [], []
    for name in a.files:
        try:
            found.extend(find(root, name, query, a.at))
        except Exception as e:
            errors.append(dict(file=name, reason=str(e) or type(e).__name__))
    print(json.dumps(dict(hits=found, unchecked=errors), ensure_ascii=False))
    if a.save:
        if errors or len(found) != 1:
            sys.exit("未唯一定位，未写入")
        hit = found[0]
        append_row(root, "plan", [*a.save, hit["file"], hit["at"], hit["excerpt"]])


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as e:
        sys.exit(str(e))
