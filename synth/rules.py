"""Check the rule library that stage 2 writes.

    python3 -m synth.rules check [--rule <id>]     # check rules/*.json against the catalog
    python3 -m synth.rules list
"""
import argparse, json, re, sys
from . import config

RULES = config.REPO / "rules"
SCOPES = {"company", "team"}


def catalog():
    out = {}
    for path in sorted((config.REPO / "envs" / "fakelook" / "catalog").glob("*.json")):
        for f in json.loads(path.read_text()).get("functions", []):
            out[f["id"]] = f
    return out


def load():
    rules = {}
    for path in sorted(RULES.glob("*.json")):
        rules[path.stem] = json.loads(path.read_text())
    return rules


def families():
    return {p.stem: json.loads(p.read_text()) for p in sorted((config.REPO / "families").glob("*.json"))}


def check_rule(rid, rule, cat):
    e = []
    if rule.get("id") != rid:
        e.append(f"'id' must be {rid!r}, the name of the file")
    for key in ("statement", "naive", "evidence", "applies_when"):
        if not isinstance(rule.get(key), str) or len(rule.get(key, "")) < 15:
            e.append(f"'{key}' is missing or too short to be useful")
    params = rule.get("parameters") or []
    if not params:
        e.append("'parameters' must name at least one parameter")
    fns = rule.get("functions") or []
    if not fns:
        e.append("'functions' is empty")
    for fn in fns:
        if fn not in cat:
            e.append(f"function {fn!r} is not in the catalog")
            continue
        status = {p["name"]: p["status"] for p in cat[fn]["parameters"]}
        for prm in params:
            if status.get(prm) != "verified":
                e.append(f"parameter {prm!r} of {fn} is {status.get(prm, 'not in the catalog')}; a rule needs verified parameters")
    if not set(rule.get("scopes", [])) or set(rule.get("scopes", [])) - SCOPES:
        e.append(f"'scopes' must be a non-empty subset of {sorted(SCOPES)}")
    if not any(set(fns) & set(f["functions"]) for f in families().values()):
        e.append("no task family uses any of its functions (see families/*.json)")
    values = rule.get("values") or []
    if len(values) < 2:
        e.append("give at least 2 values: two companies that do it differently, both unlike the naive way")
    for scope in rule.get("scopes", []):
        if sum(scope in v.get("scopes", rule["scopes"]) for v in values) < 2 and len(values) >= 2:
            e.append(f"scope {scope!r} has fewer than 2 values that allow it; a twin world needs a second value")
    seen = set()
    for v in values:
        vid = v.get("id", "?")
        if vid in seen:
            e.append(f"value id {vid!r} is used twice")
        seen.add(vid)
        for key in ("id", "says", "check"):
            if not v.get(key):
                e.append(f"value {vid}: no '{key}'")
        if not v.get("leak"):
            e.append(f"value {vid}: 'leak' needs at least one pattern")
        for pattern in v.get("leak", []):
            try:
                re.compile(pattern)
            except re.error as x:
                e.append(f"value {vid}: leak pattern {pattern!r} is not a regular expression: {x}")
    return e


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("--rule")
    sub.add_parser("list")
    a = p.parse_args()
    cat = catalog()
    try:
        rules = load()
    except ValueError as x:
        raise SystemExit(f"a rule file is not valid JSON: {x}")
    if a.cmd == "list":
        for rid, r in rules.items():
            print(f"{rid}: {', '.join(r['functions'])} / {', '.join(r['parameters'])} / {', '.join(v['id'] for v in r['values'])} / {', '.join(r['scopes'])}")
        return
    total = 0
    for rid, r in rules.items():
        if a.rule and rid != a.rule:
            continue
        errors = check_rule(rid, r, cat)
        total += len(errors)
        print(f"{rid}: " + ("ok" if not errors else f"{len(errors)} problems"))
        for x in errors:
            print("  - " + x)
    if a.rule and a.rule not in rules:
        raise SystemExit(f"rules/{a.rule}.json does not exist")
    print(f"\n{len(rules)} rules, {total} problems")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
