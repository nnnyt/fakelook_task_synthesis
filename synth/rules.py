"""Check a rule set that stage 2 writes.

    python3 -m synth.rules check --set <set> [--area <area>] [--rule <id>]
    python3 -m synth.rules list  --set <set>

A rule set is a folder `rules/<set>/` with one file per rule. Sets are versions: a new
round of stage 2 writes a new set, and a run records which set it sampled from.
"""
import argparse, json, re, sys
from . import config

SCOPES = {"company", "team", "user"}
KINDS = {"value", "process", "conditional"}


def catalog():
    """{function id: its catalog entry, with 'area' added}."""
    out = {}
    for path in sorted(config.CATALOG.glob("*.json")):
        cat = json.loads(path.read_text())
        for f in cat.get("functions", []):
            out[f["id"]] = dict(f, area=cat.get("area", path.stem))
    return out


def load(name):
    d = config.RULES / name
    if not d.is_dir():
        raise SystemExit(f"no rule set {d}")
    return {p.stem: json.loads(p.read_text()) for p in sorted(d.glob("*.json"))}


def slots(rule):
    """What the rule decides: (function, parameter) pairs, and for a process rule its second
    step. Two conventions of one world may not share one: they would contradict."""
    out = {(fn, p) for fn in rule["functions"] for p in rule.get("parameters", [])}
    if rule.get("action"):
        out.add(("action", rule["action"]["function"]))
    return out


def verified(cat, fn, params, e, what):
    if fn not in cat:
        e.append(f"{what}: function {fn!r} is not in the catalog")
        return
    status = {p["name"]: p["status"] for p in cat[fn]["parameters"]}
    for prm in params:
        if status.get(prm) != "verified":
            e.append(f"{what}: parameter {prm!r} of {fn} is {status.get(prm, 'not in the catalog')}; a rule needs verified parameters")


def check_rule(rid, rule, cat):
    e = []
    if rule.get("id") != rid:
        e.append(f"'id' must be {rid!r}, the name of the file")
    kind = rule.get("kind")
    if kind not in KINDS:
        e.append(f"'kind' must be one of {sorted(KINDS)}")
    for key in ("statement", "naive", "evidence", "applies_when"):
        if not isinstance(rule.get(key), str) or len(rule.get(key, "")) < 15:
            e.append(f"'{key}' is missing or too short to be useful")
    at = rule.get("applies_to") or {}
    for key in ("kind", "not"):
        if not isinstance(at.get(key), str) or len(at.get(key, "")) < 10:
            e.append(f"'applies_to.{key}' is missing: say in words which items the convention is about" + (" and which it is not about" if key == "not" else ""))
    params, fns = rule.get("parameters") or [], rule.get("functions") or []
    if not fns:
        e.append("'functions' is empty")
    for fn in fns:
        verified(cat, fn, params, e, "functions")
        if fn in cat and cat[fn]["area"] != rule.get("area"):
            e.append(f"'area' is {rule.get('area')!r}, but the function {fn} belongs to the area {cat[fn]['area']}. A rule belongs to the area of the work that puts it at stake")
    action = rule.get("action")
    if kind == "process":
        if not (isinstance(action, dict) and action.get("function") and action.get("parameters")):
            e.append("a process rule needs 'action': {function, parameters}: the second step that the convention asks for")
        else:
            verified(cat, action["function"], action["parameters"], e, "action")
            if action["function"] in fns:
                e.append("'action.function' is the step that follows; it must differ from the functions that put the rule at stake")
    else:
        if action:
            e.append("only a process rule has 'action'")
        if not params:
            e.append("'parameters' must name at least one parameter")
    if "teams" in rule and not (isinstance(rule["teams"], list) and rule["teams"]):
        e.append("'teams', when given, is a non-empty list of team names")
    cond = rule.get("condition")
    if kind == "conditional":
        if not (isinstance(cond, dict) and all(isinstance(cond.get(k), str) and len(cond[k]) >= 10 for k in ("says", "holds_when", "else"))):
            e.append("a conditional rule needs 'condition': {says, holds_when, else}")
    elif cond:
        e.append("only a conditional rule has 'condition'")
    scopes = set(rule.get("scopes") or [])
    if not scopes or scopes - SCOPES:
        e.append(f"'scopes' must be a non-empty subset of {sorted(SCOPES)}")
    values = rule.get("values") or []
    if len(values) < 2:
        e.append("give at least 2 values: two companies that do it differently, both unlike the naive way")
    for scope in scopes & SCOPES:
        if values and not any(scope in v.get("scopes", scopes) for v in values):
            e.append(f"scope {scope!r} has no value that allows it")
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
    c = sub.add_parser("check"); c.add_argument("--set", required=True); c.add_argument("--area"); c.add_argument("--rule")
    l = sub.add_parser("list"); l.add_argument("--set", required=True)
    a = p.parse_args()
    cat = catalog()
    try:
        rules = load(a.set)
    except ValueError as x:
        raise SystemExit(f"a rule file is not valid JSON: {x}")
    if a.cmd == "list":
        for rid, r in rules.items():
            print(f"{rid} [{r.get('area')}, {r['kind']}]: {', '.join(r['functions'])} / {', '.join(r.get('parameters', []))}{' -> ' + r['action']['function'] if r.get('action') else ''} / "
                  f"{', '.join(v['id'] for v in r['values'])} / {', '.join(r['scopes'])}")
        return
    total = shown = 0
    for rid, r in rules.items():
        if (a.rule and rid != a.rule) or (a.area and r.get("area") != a.area):
            continue
        errors = check_rule(rid, r, cat)
        total += len(errors); shown += 1
        print(f"{rid}: " + ("ok" if not errors else f"{len(errors)} problems"))
        for x in errors:
            print("  - " + x)
    if a.rule and a.rule not in rules:
        raise SystemExit(f"rules/{a.set}/{a.rule}.json does not exist")
    print(f"\n{shown} rules, {total} problems")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
