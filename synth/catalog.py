"""Check and merge what stage 1 writes about the environment.

    python3 -m synth.catalog check --name <instance> --area <area>   # the area's catalog and recipes
    python3 -m synth.catalog merge                                   # all areas -> envs/<env>/catalog.md

`check` reads `catalog/<area>.json` and `recipes/<area>.py`. It also tries every recipe: it
writes the recipe's example into a copy of the base database, starts an instance from it, and
asks the tool that the catalog names whether the new item is there.
"""
import argparse, json, sys
from . import config, env, grade, mcp, world

OUT = config.CATALOG
STATUS = {"verified", "write-only", "unusable", "not-probed"}


def items_problems(area, cat):
    """Every kind of object that the area's functions make needs a recipe that writes a past one
    into the database, or a reason why there is none."""
    out, items = [], {i.get("name"): i for i in cat.get("items", [])}
    for obj in sorted({f.get("object") for f in cat.get("functions", [])} - set(items)):
        out.append(f"items: no entry for {obj!r}, the object of a function. Say how a past one is stored and give its recipe")
    path = config.RECIPES / f"{area}.py"
    mod = world.recipe_modules().get(area)
    if mod is None:
        out.append(f"{path} does not exist")
    elif hasattr(mod, "broken"):
        out.append(mod.broken)
    funcs = world.recipes_of(mod) if mod and not hasattr(mod, "broken") else {}
    for name, i in items.items():
        if not i.get("tables"):
            out.append(f"items {name!r}: 'tables' is empty")
        if i.get("recipe") is None:
            if not i.get("why"):
                out.append(f"items {name!r}: no recipe, so it needs 'why'")
            continue
        if i["recipe"] not in funcs:
            out.append(f"items {name!r}: recipes/{area}.py has no function {i['recipe']}")
        elif not (funcs[i["recipe"]].__doc__ or "").strip():
            out.append(f"recipe {i['recipe']}: no docstring; say what it writes, what each argument is, and what makes the item visible to the tools")
        seen = i.get("seen") or {}
        if not (isinstance(i.get("example"), dict) and seen.get("tool") and isinstance(seen.get("arguments"), dict) and seen.get("contains") and i.get("visible_when")):
            out.append(f"items {name!r}: needs example (arguments of the recipe), seen {{tool, arguments, contains}} and visible_when")
    return out


def try_recipes(area, cat, name):
    """Runs every recipe's example on a copy of the base database and asks the tools for the result."""
    todo = [i for i in cat.get("items", []) if i.get("recipe")]
    if not todo:
        return []
    out, made = [], {}
    seed = world.base_copy(f"recipes-{area}")
    w = world.World(seed)
    try:
        for i in todo:
            made[i["name"]] = getattr(getattr(w, area), i["recipe"])(**i["example"])
        w.close()
    except Exception as e:
        return [f"recipe {i['recipe']} with its example failed: {type(e).__name__}: {e}"]
    inst = f"{name}-recipes"
    env.down(inst, quiet=True)
    env.up(inst, seed, quiet=True)
    try:
        client = mcp.Client(env.info(inst)["mcp_url"])
        for i in todo:
            args = json.loads(json.dumps(i["seen"]["arguments"]).replace("$id", str(made[i["name"]])))
            ok, text = client.call(i["seen"]["tool"], args)
            if not ok:
                out.append(f"recipe {i['recipe']}: {i['seen']['tool']} failed: {text[:200]}")
            elif str(i["seen"]["contains"]) not in text[:config.TOOL_OUTPUT_LIMIT]:
                out.append(f"recipe {i['recipe']}: {i['seen']['tool']} {json.dumps(args)} does not show {i['seen']['contains']!r} "
                           f"in the first {config.TOOL_OUTPUT_LIMIT:,} characters ({len(text):,} returned). The item is in the database and the tools do not show it")
    finally:
        env.down(inst, quiet=True)
    return out


def ignore_problems(cat, calls_log):
    """`ignore` lists what the application changes by itself. Every read tool must have been
    called once with --diff, and whatever those calls changed must be in the list."""
    out, rules = [], cat.get("ignore")
    if not isinstance(rules, list):
        return ["ignore: missing. List what the application writes by itself (logs, read marks, counters), or []"]
    for r in rules:
        if not (r.get("table") and r.get("why") and r.get("change", "any") in ("any", "insert", "update", "delete")):
            out.append(f"ignore {r.get('table')}: needs table, why, and change (any, insert, update or delete)")
    for t in sorted({t for f in cat.get("functions", []) for t in f.get("read_with", [])}):
        diffs = [c["changes"] for c in calls_log if c["tool"] == t and c.get("changes") is not None and c.get("ok")]
        if not diffs:
            out.append(f"ignore: call the read tool {t} once with --diff, to see what reading changes")
        for ch in [x for d in diffs for x in d if x.get("change") != "error" and not grade.ignored(x, rules)]:
            out.append(f"ignore: {t} only reads, and it changed {ch['table']} ({ch['change']}{', columns ' + ', '.join(ch['columns']) if ch.get('columns') else ''}). Add it to 'ignore'")
    return sorted(set(out))


def check(area, tools, calls=None, max_calls=80, calls_log=None):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{area}.json"
    if not path.exists():
        return [f"{path} does not exist"]
    try:
        cat = json.loads(path.read_text())
    except ValueError as e:
        return [f"{path} is not valid JSON: {e}"]
    errors = []
    names = {t["name"]: t for t in tools}
    mine = {n for n in names if mcp.area_of(n) == area}
    seen = set()
    for f in cat.get("functions", []):
        fid = f.get("id", "?")
        for key in ("id", "summary", "tools", "object", "read_with", "parameters"):
            if key not in f:
                errors.append(f"function {fid}: no '{key}'")
        seen |= set(f.get("read_with", []))
        for t in f.get("tools", []):
            if t not in names:
                errors.append(f"function {fid}: '{t}' is not a tool of the environment")
            seen.add(t)
        declared = set()
        for t in f.get("tools", []):
            declared |= set(names.get(t, {}).get("inputSchema", {}).get("properties", {}))
        for prm in f.get("parameters", []):
            pid = f"{fid}.{prm.get('name', '?')}"
            if prm.get("status") not in STATUS:
                errors.append(f"{pid}: status must be one of {sorted(STATUS)}")
            if prm.get("name") not in declared:
                errors.append(f"{pid}: no tool of this function has this parameter")
            if prm.get("status") == "verified":
                r, d = prm.get("read"), prm.get("db")
                if not (isinstance(r, dict) and r.get("tool") in names and r.get("field")):
                    errors.append(f"{pid}: verified needs read = {{tool, field}} with a real tool")
                if not (isinstance(d, dict) and d.get("table") and d.get("column")):
                    errors.append(f"{pid}: verified needs db = {{table, column}}")
                if not prm.get("probe"):
                    errors.append(f"{pid}: verified needs probe (the value you wrote and the value you read back)")
            elif prm.get("status") in ("write-only", "unusable") and not prm.get("note"):
                errors.append(f"{pid}: status {prm.get('status')} needs a note that says why")
        missing = declared - {p.get("name") for p in f.get("parameters", [])}
        if f.get("kind", "tool") == "tool" and missing:
            errors.append(f"function {fid}: parameters not listed: {sorted(missing)}")
    left = [f"{f.get('id')}.{p.get('name')}" for f in cat.get("functions", []) for p in f.get("parameters", []) if p.get("status") == "not-probed"]
    if left and calls is not None and calls < max_calls:
        errors.append(f"{len(left)} parameters are not-probed, but you used only {calls} of {max_calls} calls. Probe them: {', '.join(left)}")
    reading = {r.get("tool"): r for r in cat.get("reading", [])}
    for t in sorted({t for f in cat.get("functions", []) for t in f.get("read_with", [])}):
        r = reading.get(t)
        if not r:
            errors.append(f"reading: no entry for the read tool {t} (what it finds items by, and how large its results are)")
        elif not (r.get("finds_by") and isinstance(r.get("item_chars"), (int, float)) and r.get("typical") and "not_returned" in r and "limit" in r and r.get("order")):
            errors.append(f"reading {t}: needs finds_by, limit, order, item_chars (a number), typical and not_returned")
    errors += items_problems(area, cat)
    errors += ignore_problems(cat, calls_log or [])
    acc = cat.get("access")
    if not (isinstance(acc, dict) and isinstance(acc.get("can"), list) and isinstance(acc.get("cannot"), list) and acc["can"]):
        errors.append("access: say what the account can and cannot reach in this area, by name: {can: [...], cannot: [...]}")
    for s in cat.get("skipped", []):
        seen.add(s.get("tool"))
        if not s.get("why"):
            errors.append(f"skipped {s.get('tool')}: no 'why'")
    for t in sorted(mine - seen):
        errors.append(f"tool {t} is in this area but is in no function and not under 'skipped'")
    return errors


def merge():
    lines = ["# Function catalog", "", "Written by `python3 -m synth.catalog merge` from `catalog/*.json`. Do not edit.", ""]
    total = usable = 0
    for path in sorted(OUT.glob("*.json")):
        cat = json.loads(path.read_text())
        lines += [f"## {cat.get('area', path.stem)}", ""]
        for f in cat.get("functions", []):
            lines += [f"### {f['id']}", "", f"{f['summary']} Tools: {', '.join('`'+t+'`' for t in f['tools'])}. Read with: {', '.join('`'+t+'`' for t in f['read_with'])}.", "",
                      "| parameter | type | default | status | read as | stored in | note |", "| --- | --- | --- | --- | --- | --- | --- |"]
            for p in f["parameters"]:
                total += 1; usable += p["status"] == "verified"
                r, d = p.get("read") or {}, p.get("db") or {}
                lines.append(f"| `{p['name']}` | {p.get('type','')} | {json.dumps(p.get('default')) if 'default' in p else ''} | {p['status']} | "
                             f"{(r.get('tool','')+': '+r.get('field','')) if r else ''} | {(d.get('table','')+'.'+d.get('column','')) if d else ''} | {p.get('note','')} |")
            lines.append("")
            for n in f.get("notes", []):
                lines.append(f"- {n}")
            lines.append("")
        if cat.get("reading"):
            lines += ["### What reading costs", "", "| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
            for r in cat["reading"]:
                lines.append(f"| `{r['tool']}` | {', '.join(r['finds_by'])} | {r['limit']} | {r.get('order', '')} | {r['item_chars']:,} chars | {r['typical']} | {', '.join(r['not_returned']) or '-'} | {r.get('note', '')} |")
            lines.append("")
        if cat.get("access"):
            lines += ["### What the account can reach", "", "Can: " + "; ".join(cat["access"]["can"]) + ".", "", "Cannot: " + ("; ".join(cat["access"]["cannot"]) or "nothing found") + ".", ""]
        if cat.get("items"):
            lines += ["### How items are stored", "", "| item | tables | recipe | the tools show it when |", "| --- | --- | --- | --- |"]
            for i in cat["items"]:
                lines.append(f"| {i['name']} | {', '.join(i['tables'])} | {('`w.' + cat.get('area', path.stem) + '.' + i['recipe'] + '`') if i.get('recipe') else 'none: ' + i.get('why', '')} | {i.get('visible_when', '')} |")
            lines.append("")
        if cat.get("ignore"):
            lines += ["### What the application writes by itself", ""] + [f"- `{r['table']}` ({r.get('change', 'any')}{': ' + ', '.join(r['columns']) if r.get('columns') else ''}): {r['why']}" for r in cat["ignore"]] + [""]
        if cat.get("behaviours"):
            lines += ["### Unexpected behaviour", ""] + [f"- {b}" for b in cat["behaviours"]] + [""]
    lines.insert(3, f"{usable} of {total} parameters are verified (writable, readable through the tools, and visible in the database).")
    (OUT.parent / "catalog.md").write_text("\n".join(lines) + "\n")
    print(f"{usable} of {total} parameters verified -> {OUT.parent / 'catalog.md'}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("--name", required=True); c.add_argument("--area", required=True); c.add_argument("--max-calls", type=int, default=80)
    sub.add_parser("merge")
    a = p.parse_args()
    if a.cmd == "merge":
        return merge()
    log = config.WORK / a.name / "calls.jsonl"
    calls_log = [json.loads(l) for l in open(log)] if log.exists() else []
    errors = check(a.area, mcp.Client(env.info(a.name)["mcp_url"]).tools(), len(calls_log), a.max_calls, calls_log)
    if not errors:                     # the costly part last: try every recipe on a fresh instance
        errors = try_recipes(a.area, json.loads((OUT / f"{a.area}.json").read_text()), a.name)
    if errors:
        print(f"{len(errors)} problems:"); print("\n".join("- " + e for e in errors)); sys.exit(1)
    print("The catalog is complete and well formed.")


if __name__ == "__main__":
    main()
