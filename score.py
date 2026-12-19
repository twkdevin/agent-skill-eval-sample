#!/usr/bin/env python3
"""Deterministic scorer: no LLM, no network, no telemetry, stdlib only.

Usage:
  python3 score.py eval_cases.jsonl demo_outputs.jsonl
  python3 score.py eval_cases.jsonl my_outputs.jsonl --fail-under 0.9

Cases:   {"id": str, "category": str, "prompt": str,
          "check": str | [str, ...]}        # list = ALL must pass
Outputs: {"id": str, "output": str,
          "tool_call": {"name": str, "args": {}} | null}
Checks:  contains:X | not_contains:X | tool:NAME | arg:k=v | arg:k=
         | json_keys:a,b | bullets:N | max_words:N | min_words:N
Exit:    0 = scored (and >= --fail-under if given), 1 = below threshold,
         2 = bad input (message on stderr, no traceback).
"""
import argparse
import json
import sys
from collections import Counter, defaultdict


def load(path, kind):
    rows = {}
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError as e:
        raise ValueError(f"cannot read {kind} file {path!r}: {e.strerror}")
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            raise ValueError(f"{path}:{n} invalid JSON: {e.msg}")
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError(f"{path}:{n} each row needs a string 'id'")
        if row["id"] in rows:
            raise ValueError(f"{path}:{n} duplicate id {row['id']!r}")
        rows[row["id"]] = row
    if not rows:
        raise ValueError(f"{path} contains no rows")
    return rows


def check_one(spec, out):
    text = out.get("output") or ""
    if not isinstance(text, str):
        return False
    tc = out.get("tool_call") or {}
    args = tc.get("args") or {}
    kind, _, rest = spec.partition(":")
    if kind == "contains":
        return rest.lower() in text.lower()
    if kind == "not_contains":
        return rest.lower() not in text.lower()
    if kind == "tool":
        return tc.get("name") == rest
    if kind == "arg":
        key, _, val = rest.partition("=")
        if not val:
            return key in args
        return str(args.get(key, "")).lower() == val.lower()
    if kind == "json_keys":
        try:
            obj = json.loads(text)
        except (json.JSONDecodeError, TypeError):
            return False
        return isinstance(obj, dict) and all(k in obj for k in rest.split(","))
    if kind == "bullets":
        return sum(1 for l in text.splitlines()
                   if l.strip().startswith(("-", "*"))) == int(rest)
    if kind == "max_words":
        return len(text.split()) <= int(rest)
    if kind == "min_words":
        return len(text.split()) >= int(rest)
    raise ValueError(f"unknown check {spec!r}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cases")
    ap.add_argument("outputs")
    ap.add_argument("--fail-under", type=float, default=None,
                    help="exit 1 if pass rate is below this fraction (CI gate)")
    a = ap.parse_args(argv)
    try:
        cases, outs = load(a.cases, "cases"), load(a.outputs, "outputs")
        rows = []
        for cid, case in cases.items():
            specs = case.get("check")
            specs = [specs] if isinstance(specs, str) else specs
            if not specs or not all(isinstance(s, str) for s in specs):
                raise ValueError(f"case {cid!r} needs 'check' string or list")
            ok = cid in outs and all(check_one(s, outs[cid]) for s in specs)
            rows.append((cid, case.get("category", "?"), ok, cid in outs))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    by_cat = defaultdict(Counter)
    for cid, cat, ok, present in rows:
        by_cat[cat]["pass" if ok else "fail"] += 1
        note = "" if present else "  (no output row)"
        print(f"{'PASS' if ok else 'FAIL'} {cid} [{cat}]{note}")
    for cat in sorted(by_cat):
        c = by_cat[cat]
        print(f"  {cat}: {c['pass']}/{c['pass'] + c['fail']}")
    texts = Counter((o.get("output") or "") for o in outs.values())
    dup = max(texts.values(), default=0)
    if len(outs) >= 5 and dup / len(outs) > 0.5:
        print(f"WARNING {dup}/{len(outs)} outputs are identical text "
              "(possible keyword-stuffing; inspect before trusting score)")
    p = sum(ok for _, _, ok, _ in rows)
    rate = p / len(rows)
    print(f"TOTAL {p}/{len(rows)} = {rate:.0%}")
    if a.fail_under is not None and rate < a.fail_under:
        print(f"below --fail-under {a.fail_under:.0%}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
