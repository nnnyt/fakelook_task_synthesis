"""Check and merge the function catalogs that stage 1 writes.

    python3 -m synth.catalog check --name <instance> --area <area>   # check envs/fakelook/catalog/<area>.json
    python3 -m synth.catalog merge                                   # all areas -> envs/fakelook/catalog.md
"""
import argparse, json, sys
from . import config, env, mcp

OUT = config.REPO / "envs" / "fakelook" / "catalog"
STATUS = {"verified", "write-only", "unusable", "not-probed"}


def check(area, tools, calls=None, max_calls=80):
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
    acc = cat.get("access")
    if not (isinstance(acc, dict) and isinstance(acc.get("can"), list) and isinstance(acc.get("cannot"), list) and acc["can"]):
        errors.append("access: say what Deborah's account can and cannot reach in this area, by name: {can: [...], cannot: [...]}")
    for s in cat.get("skipped", []):
        seen.add(s.get("tool"))
        if not s.get("why"):
            errors.append(f"skipped {s.get('tool')}: no 'why'")
    for t in sorted(mine - seen):
        errors.append(f"tool {t} is in this area but is in no function and not under 'skipped'")
    return errors


def merge():
    lines = ["# Fakelook function catalog", "", "Written by `python3 -m synth.catalog merge` from `catalog/*.json`. Do not edit.", ""]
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
    calls = sum(1 for _ in open(log)) if log.exists() else 0
    errors = check(a.area, mcp.Client(env.info(a.name)["mcp_url"]).tools(), calls, a.max_calls)
    if errors:
        print(f"{len(errors)} problems:"); print("\n".join("- " + e for e in errors)); sys.exit(1)
    print("The catalog is complete and well formed.")


if __name__ == "__main__":
    main()
