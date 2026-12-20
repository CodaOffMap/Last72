import argparse
import ast
import json
import re
from fractions import Fraction


def exponent(node):
    sign = 1
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        node, sign = node.operand, -1
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        x, y = node.left, node.right
    else:
        x, y = node, ast.Constant(value=1)
    if not all(isinstance(n, ast.Constant) and type(n.value) is int and
               0 <= n.value <= 20 for n in (x, y)) or y.value == 0:
        raise ValueError("指数请用小整数或分数，分子与分母不超过 20")
    return Fraction(sign * x.value, y.value)


def parse(text):
    if len(text) > 400 or not re.fullmatch(r"[A-Za-z0-9_.,()+*/ \-]+", text):
        raise ValueError("请输入简短算式，乘方用 **")
    node = ast.parse(text.strip(), mode="eval").body
    if sum(1 for _ in ast.walk(node)) > 100:
        raise ValueError("请分步核对")
    weight = 1
    for n in ast.walk(node):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
            power = exponent(n.right)
            weight *= max(abs(power.numerator), power.denominator)
            if weight > 512:
                raise ValueError("乘方规模过大，请分步核对")
    return node


def check(left, right):
    trees = [parse(s) for s in (left, right)]
    sp = None
    if any(isinstance(n, ast.Name) or (isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow)
            and exponent(n.right).denominator > 1) for tree in trees for n in ast.walk(tree)):
        try:
            import sympy as sp
        except ImportError:
            raise ValueError("缺少可选 SymPy，可用其他工具或手算交叉核对")
    limits, guards = set(), []
    calculus = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and
                   n.func.id in ("limit", "integral", "diff") for t in trees for n in ast.walk(t))

    def require(expr, op):
        limits.add(f"{expr} {op} 0")
        guards.append((expr, op))

    def read(node, source):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            raw = ast.get_source_segment(source, node)
            if len(raw) > 32 or not re.fullmatch(r"[0-9.]+", raw):
                raise ValueError("仅支持普通十进制数字")
            return sp.Rational(raw) if sp else Fraction(raw)
        if isinstance(node, ast.Name) and re.fullmatch("[a-zA-Z][a-zA-Z0-9_]*", node.id):
            if node.id in ("pi", "e"):
                return sp.pi if node.id == "pi" else sp.E
            return sp.Symbol(node.id, real=True)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            a = read(node.operand, source)
            return -a if isinstance(node.op, ast.USub) else a
        if isinstance(node, ast.BinOp):
            a, b = read(node.left, source), read(node.right, source)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                if b == 0:
                    raise ValueError("除数为零")
                if sp and b.free_symbols:
                    require(b, "!=")
                return a / b
            if isinstance(node.op, ast.Pow):
                power = exponent(node.right)
                if power <= 0:
                    if a == 0:
                        raise ValueError("零不能取负数次幂或零次幂")
                    if sp and a.free_symbols:
                        require(a, "!=")
                if power.denominator != 1:
                    if a.is_negative:
                        raise ValueError("负底数的分数幂需另核实数分支")
                    require(a, ">=")
                    return a ** sp.Rational(power.numerator, power.denominator)
                return a ** int(power)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            name = node.func.id
            args = [read(arg, source) for arg in node.args]
            funcs = dict(sin=sp.sin, cos=sp.cos, tan=sp.tan, atan=sp.atan, exp=sp.exp,
                         abs=sp.Abs, sqrt=sp.sqrt, log=sp.log)
            if name in funcs and len(args) == 1:
                a = args[0]
                if name in ("sqrt", "log"):
                    require(a, ">=" if name == "sqrt" else ">")
                if name == "tan":
                    require(sp.cos(a), "!=")
                result = funcs[name](a)
                if result.is_real is False or result.is_finite is False:
                    raise ValueError("超出实数范围")
                return result
            if name == "limit" and len(args) == 3 and isinstance(args[1], sp.Symbol):
                f, x, point = args
                if point.free_symbols:
                    raise ValueError("请给出具体趋近点")
                left_limit = sp.limit(f, x, point, dir="-")
                right_limit = sp.limit(f, x, point, dir="+")
                if left_limit != right_limit:
                    raise ValueError("左右极限不一致")
                limits.add("另核趋近点两侧的实数定义域")
                return left_limit
            if name == "diff" and len(args) == 2 and isinstance(args[1], sp.Symbol):
                limits.add("另核可导区间与分段边界")
                return sp.diff(*args)
            if name == "integral" and len(args) == 4 and isinstance(args[1], sp.Symbol):
                limits.add("另核积分区间、奇点与收敛性")
                return sp.integrate(args[0], tuple(args[1:]))
        raise ValueError("超出内置算式范围，请换工具核对")

    a, b = (read(tree, s.strip()) for tree, s in zip(trees, (left, right)))
    example = {}
    if sp:
        for expr in (a, b):
            if (expr.has(sp.Limit, sp.Integral, sp.Derivative, sp.nan, sp.zoo, sp.oo, -sp.oo)
                    or expr.is_real is False or expr.is_finite is False):
                raise ValueError("存在未求出的结果或非有限实数")
        d = sp.simplify(a - b)
        status = "match" if d == 0 else "different" if d.is_zero is False else "unknown"
        if d != 0 and len(d.free_symbols) == 1 and not calculus:
            x, = d.free_symbols
            for value in (1, 2, 0, -1, -2, 3):
                valid = True
                for expr, op in guards:
                    arg = expr.subs(x, value)
                    if not (arg.is_real and arg.is_finite and
                            {"!=": arg.is_nonzero, ">=": arg.is_nonnegative, ">": arg.is_positive}[op]):
                        valid = False
                        break
                if not valid:
                    continue
                u, v = a.subs(x, value), b.subs(x, value)
                if u.is_real and v.is_real and u.is_finite and v.is_finite and (u - v).is_zero is False:
                    example = {"at": f"{x}={value}", "left": str(u), "right": str(v)}
                    status = "different"
                    break
    else:
        d = a - b
        status = "match" if d == 0 else "different"
    return dict(status=status, engine="SymPy" if sp else "Fraction",
                left=str(a), right=str(b), difference=str(d), conditions=sorted(limits),
                counterexample=example)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="比较两个算式。仅核对给定式子，题意和适用条件另核")
    p.add_argument("left")
    p.add_argument("right")
    a = p.parse_args()
    try:
        result = check(a.left, a.right)
    except Exception as e:
        result = dict(status="unknown", reason=str(e) or type(e).__name__)
    print(json.dumps(result, ensure_ascii=False))
