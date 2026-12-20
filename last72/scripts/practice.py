from datetime import datetime, timedelta
from random import SystemRandom

LEVELS = {
    "独立完成": {"独立完成", "独立做对", "已掌握", "原题独立", "独立写出", "原题独立完成"},
    "变式通过": {"变式通过", "迁移通过", "变式独立完成"},
    "跟做": {"跟做", "看过答案", "需提示", "提示后做对"},
}
PASSED = {"独立完成", "变式通过"}


def level(label):
    return next((k for k, names in LEVELS.items() if label.strip() in names), label.strip())


def catalog(rows):
    items = {}
    for q, topic, rule, source, basis, priority, minutes, needs, parent, stem in rows:
        if not q or not topic or not rule or not (1 <= int(priority) <= 5 and int(minutes) > 0):
            raise ValueError(f"请检查题目索引 {q} 的必填项、优先级与分钟数")
        items[q] = dict(question=q, topic=topic, rule=rule, source=source, basis=basis,
                        priority=int(priority), minutes=int(minutes), needs=needs.split(),
                        variant_of=parent, stem=stem)
    return items


def learning_map(items, history):
    by_id = {r["question"]: r for r in history}
    rules = {}
    for q, info in items.items():
        row = by_id.get(q, {"question": q, "status": "未练", "ready": False})
        group = rules.setdefault(info["rule"], [])
        group.append({**{k: v for k, v in info.items() if k != "stem"}, **row})
    return dict(rules=rules, unlinked=[r for q, r in by_id.items() if q not in items])


def route(items, history, minutes, reserve):
    if not 0 <= reserve <= minutes:
        raise ValueError("预留分钟数应在零和剩余时间之间")
    state = {r["question"]: r for r in history}
    budget = minutes - reserve
    selected, deferred, completed = [], {}, set()

    def visit(q, path):
        nonlocal budget
        if q in completed:
            return True
        if q in deferred:
            return False
        if q not in items or q in path:
            deferred[q] = "前置关系成环" if q in path else "缺少前置题信息"
            return False
        row = state.get(q)
        if row and row["status"] in PASSED and not row["ready"]:
            completed.add(q)
            return True
        if row and not row["ready"]:
            deferred[q] = "未到回测时机或已暂停"
            return False
        item = items[q]
        if not all(visit(dep, path | {q}) for dep in item["needs"]):
            deferred.setdefault(q, "先补前置题")
            return False
        if item["minutes"] > budget:
            deferred[q] = "时间不足，可只筛方法和第一步"
            return False
        budget -= item["minutes"]
        selected.append(dict(question=q, minutes=item["minutes"], topic=item["topic"],
                             reason="前置题" if path else "到期回测" if row else "尚未练习"))
        completed.add(q)
        return True

    # A high-priority question also brings its prerequisites forward.
    for q in sorted(items, key=lambda k: (-items[k]["priority"], k in state, items[k]["minutes"])):
        visit(q, set())
    return dict(plan=selected, deferred=deferred, reserve=reserve, spare=budget,
                unlinked=[q for q in state if q not in items])


def paper(items, history, minutes, count):
    state = {r["question"]: r for r in history}
    pool = [v for q, v in items.items() if v["stem"] and
            (q not in state or state[q]["ready"] or
             (state[q]["status"] in PASSED and state[q]["due"] == "-"))]
    rng = SystemRandom()
    rng.shuffle(pool)
    chosen, topics, families = [], set(), set()
    while len(chosen) < count:
        fits = [v for v in pool if v["minutes"] <= minutes
                and (v["variant_of"] or v["question"]) not in families]
        if not fits:
            break
        if not chosen and count > 1:
            mixed = [v for v in fits if any(
                w["topic"] != v["topic"] and w["minutes"] + v["minutes"] <= minutes and
                (w["variant_of"] or w["question"]) != (v["variant_of"] or v["question"])
                for w in fits)]
            fits = mixed or fits
        # Prefer another topic and avoid giving away a method via a near-duplicate.
        last = chosen[-1]["topic"] if chosen else None
        pick = max(fits, key=lambda v: (v["topic"] not in topics, v["topic"] != last,
                   state.get(v["question"], {}).get("ready", False), v["priority"]))
        chosen.append(pick)
        topics.add(pick["topic"])
        families.add(pick["variant_of"] or pick["question"])
        minutes -= pick["minutes"]
    if not chosen:
        raise ValueError("没有同时满足题干、间隔与时间条件的题。可补题或调整预算")
    if rng.choice([True, False]):
        chosen.reverse()
    return chosen


def exam_event(log, now, chosen=None, minutes=None):
    if chosen is not None:
        if log and log[-1][0] == "开考":
            raise ValueError("已有未交卷的小测，先交卷或结束本次小测")
        deadline = (now + timedelta(minutes=minutes)).isoformat(timespec="seconds")
        event = ["开考", now.isoformat(timespec="seconds"), deadline,
                 " ".join(i["question"] for i in chosen)]
        return event, dict(minutes=minutes, deadline=deadline, questions=[i["stem"] for i in chosen])
    if not log or log[-1][0] != "开考":
        raise ValueError("没有正在进行的小测")
    _, start, deadline, questions = log[-1]
    event = ["交卷", now.isoformat(timespec="seconds"), deadline, questions]
    elapsed = int((now - datetime.fromisoformat(start)).total_seconds())
    return event, dict(seconds=elapsed, overtime=now > datetime.fromisoformat(deadline),
                       question_ids=questions.split())
