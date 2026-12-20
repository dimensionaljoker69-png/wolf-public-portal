# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
W.O.L.F. Contract Gate for wolf_human_bypass.py.
Checks syntax, required functions, non-stub bodies, and importability.
"""

from __future__ import annotations

import ast
import importlib.util
import sys
from pathlib import Path

REQUIRED_FUNCS = ("request_human", "ack_human_request", "list_unclaimed", "main")


def _is_stub_body(node: ast.FunctionDef) -> bool:
    body = list(node.body)
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]
    if not body:
        return True
    if len(body) == 1:
        stmt = body[0]
        if isinstance(stmt, ast.Pass):
            return True
        if (
            isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Constant)
            and stmt.value.value is Ellipsis
        ):
            return True
    return False


def check_file(path: Path) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not path.exists():
        return False, [f"missing:{path}"]

    source = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        return False, [f"syntax:{exc.lineno}:{exc.msg}"]

    funcs = {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
    }

    for name in REQUIRED_FUNCS:
        fn = funcs.get(name)
        if fn is None:
            errors.append(f"missing_fn:{name}")
        elif _is_stub_body(fn):
            errors.append(f"stub_fn:{name}")

    if not errors:
        spec = importlib.util.spec_from_file_location("wolf_bypass_check", path)
        if spec is None or spec.loader is None:
            errors.append("import_spec_failed")
        else:
            mod = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(mod)
            except Exception as exc:
                errors.append(f"import_err:{type(exc).__name__}:{exc}")

    return len(errors) == 0, errors


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    target = Path(args[0]) if args else Path("wolf_human_bypass.py")
    ok, errors = check_file(target)
    if ok:
        print(f"PASS {target}")
        return 0
    for err in errors:
        print(f"FAIL {target} {err}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
