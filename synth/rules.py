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
    return {p.stem: json.loads(p.read_text()) for p in sorted((config.REPO / "families").glob("[a-z]*.json"))}


def items():
    """The kinds of item a task can be about: {id: description}."""
    return json.loads((config.REPO / "families" / "_items.json").read_text())


def tools_of(rule, cat=None):
    """The write tools behind a rule's functions. A family names its work by tool, because tool
    names are the environment's; function ids are chosen by the stage that explores it."""
    if "tools" in rule:
        return rule["tools"]
    cat = cat or catalog()
    return sorted({t for fn in rule["functions"] for t in cat.get(fn, {}).get("tools", [])})


def applies(rule, family, cat=None):
    """True when a task of this family needs the rule: the family does one of the rule's functions
    on a kind of item that the rule is about. `family["work"]` is {tool: kind of item}."""
    kinds = set(rule["applies_to"]["items"])
    return any(family["work"].get(t) in kinds for t in tools_of(rule, cat))


def slots(rule):
    """What the rule decides: (function, parameter) pairs. Two conventions of one world may not share one."""
    out = {(fn, p) for fn in rule["functions"] for p in rule.get("parameters", [])}
    if rule.get("action"):
        out.add(("action", rule["action"]["function"]))
    return out


KINDS = {"value", "process", "conditional"}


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
    known = items()
    if not at.get("items") or set(at.get("items", [])) - set(known):
        e.append(f"'applies_to.items' must name one or more of {sorted(known)} (families/_items.json)")
    for key in ("kind", "not"):
        if not isinstance(at.get(key), str) or len(at.get(key, "")) < 10:
            e.append(f"'applies_to.{key}' is missing: say in words which items the convention is about" + (" and which it is not about" if key == "not" else ""))
    params = rule.get("parameters") or []
    fns = rule.get("functions") or []
    if not fns:
        e.append("'functions' is empty")
    for fn in fns:
        verified(cat, fn, params, e, "functions")
    action = rule.get("action")
    if kind == "process":
        if not (isinstance(action, dict) and action.get("function") and action.get("parameters")):
            e.append("a process rule needs 'action': {function, parameters}: the extra step that the convention asks for")
        else:
            verified(cat, action["function"], action["parameters"], e, "action")
            if action["function"] in fns:
                e.append("'action.function' is the step that follows; it must differ from the functions that trigger the rule")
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
    if "applies_to" in rule and at.get("items") and not set(at["items"]) - set(known):
        if not any(applies(rule, f, cat) for f in families().values() if fns):
            e.append("no task family does one of its functions on one of its items (see families/*.json)")
    if not set(rule.get("scopes", [])) or set(rule.get("scopes", [])) - SCOPES:
        e.append(f"'scopes' must be a non-empty subset of {sorted(SCOPES)}")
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
            print(f"{rid} [{r['kind']}]: {', '.join(r['functions'])} / {', '.join(r.get('parameters', []))}{' -> ' + r['action']['function'] if r.get('action') else ''} / "
                  f"{', '.join(r['applies_to']['items'])} / {', '.join(v['id'] for v in r['values'])} / {', '.join(r['scopes'])}")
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
