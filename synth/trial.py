"""Stage 6. Let a model try a task through the tools, and keep what it did as evidence.

    python3 -m synth.trial start  --task <task> --name <instance>    # prints the prompt for the solving agent
    python3 -m synth.trial tool <instance> list|show|call ...        # the solving agent's only command
    python3 -m synth.trial finish --task <task> --name <instance> --label <who solved> [--report "<its last message>" | --report-file <file>]

`start` builds the task's world and starts an instance. The printed prompt gives the solving
agent only the request and the `tool` command; one tool result is cut off at the same length
as in the Kimi CLI. `finish` grades the final database and stops the instance. It keeps in
tasks/<task>/trials/<n>-<label>.json everything a reviewer needs: the grade with every leaf,
every call with what came back, every row the attempt changed, and for each convention how
many of its precedents were in the results the agent got.

No task is kept or dropped because of the score. Stage 7 reads the record and decides
whether it shows a fault of the task.

The solving agent runs on the same machine as the task files, so this is not an isolated
evaluation. For that, run the solver in a container that sees only the MCP address.
"""
import argparse, json, sys, time
from . import config, env, grade, mcp, world

PROMPT = """You are the assistant of Deborah Hamilton, Principal Product Manager at CultivaCore. You work in her office account (mail, calendar, contacts, to-do, team channels, files). Today is 2025-10-14. All times are UTC.

You act only through one command, run from the folder {repo}:

  {tool} list [text]                 # the tools of the account, one per line; with text, only the tools whose name contains it
  {tool} show <tool>                 # the full description of one tool
  {tool} call <tool> '<json arguments>'

Rules: use only this command. Do not read or write files, do not look at the file system, and do not use any other program. Do the work as a careful assistant who knows this company would. When you are done, say in two or three sentences what you did.

Deborah's request:

{instruction}
"""


def tool(argv):
    """tool <instance> list [text] | show <tool> | call <tool> ['<json>']"""
    usage = "usage: tool <instance> list [text] | show <tool> | call <tool> '<json arguments>'"
    if len(argv) < 2 or argv[1] not in ("list", "show", "call"):
        raise SystemExit(usage)
    name, cmd, rest = argv[0], argv[1], argv[2:]
    client = mcp.Client(env.info(name)["mcp_url"])
    if cmd == "list":
        for t in client.tools():
            if not rest or rest[0] in t["name"]:
                print(f"{t['name']}({mcp.summary(t.get('inputSchema', {}))})")
    elif cmd == "show":
        t = next((x for x in client.tools() if rest and x["name"] == rest[0]), None)
        print(json.dumps(t, indent=1, ensure_ascii=False) if t else "No such tool.")
    else:
        if not rest:
            raise SystemExit(usage)
        try:
            arguments = json.loads(rest[1]) if len(rest) > 1 else {}
        except ValueError as e:
            raise SystemExit(f"The arguments are not valid JSON: {e}")
        ok, text = client.call(rest[0], arguments)
        cap = config.TOOL_OUTPUT_LIMIT      # what the agent sees of one result, as in the Kimi CLI
        with open(config.WORK / name / "calls.jsonl", "a") as f:
            f.write(json.dumps(dict(time=time.time(), tool=rest[0], arguments=arguments, ok=ok, result=text[:cap], characters=len(text)), ensure_ascii=False) + "\n")
        print(text if len(text) <= cap else text[:cap] + f"\n\n[Output truncated: exceeded {cap} character limit. Use pagination or more specific queries to get remaining content.]")


def attribute(spec, result, calls):
    """For each convention, says how many of its precedents were in the results the agent got:
      saw_it     3 or more: the evidence was in front of it, and it did not follow it
      saw_few    1 or 2
      saw_none   0: it did not read past items of the kind (the usual case: it reads the request
                 and the day of the new meeting, and acts)
    and `cut_off`: whether a result of the tool that holds the precedents was cut off.
    Calling the tool that holds the precedents says nothing: an agent lists the calendar of the
    target day to find a free slot. Only precedents in its results count."""
    pool = {}
    for c in calls:
        if c["ok"]:
            pool.setdefault(c["tool"], []).extend(mcp.items_of(c["result"]) or [])
    ev, _ = world.evidence(spec["id"])
    tools = {c["rule"]: {m["tool"] for m in world.marks(c, "precedents")} for c in ev.get("conventions", [])}
    out = {}
    for rule, c in world.seen(spec["id"], spec, pool).items():
        # cut_off: it asked the tool that holds the precedents for so much that the result was
        # cut. The agent looked, and the limit hid the evidence.
        cut = any(x["tool"] in tools.get(rule, ()) and (x.get("characters") or 0) > config.TOOL_OUTPUT_LIMIT for x in calls)
        n = c["precedents"]
        out[rule] = dict(followed=result.get("leaves", {}).get(rule), precedents_seen=n, items_that_differ=c["differ"],
                         saw="saw_it" if n >= 3 else "saw_few" if n else "saw_none", cut_off=cut)
    return out


def main():
    if sys.argv[1:2] == ["tool"]:
        return tool(sys.argv[2:])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for c in ("start", "finish"):
        s = sub.add_parser(c); s.add_argument("--task", required=True); s.add_argument("--name", required=True)
        if c == "finish":
            s.add_argument("--label", required=True); s.add_argument("--report", default=""); s.add_argument("--report-file")
    a = p.parse_args()
    tdir = config.tasks_dir() / a.task
    spec = json.loads((tdir / "spec.json").read_text())
    if a.cmd == "start":
        from . import accept
        ok, why = accept.standing(a.task)
        if not ok:
            raise SystemExit(f"NOT ACCEPTED: {a.task}: {why}")
        seed = world.build(a.task, quiet=True)
        env.down(a.name, quiet=True)
        env.up(a.name, seed, quiet=True)
        print(PROMPT.format(tool=f"python3 -m synth.trial tool {a.name}", repo=config.REPO,
                            instruction=(tdir / "instruction.md").read_text().strip()))
        return
    meta = env.info(a.name)
    home = config.WORK / a.name
    time.sleep(0.5)
    mcp.backup(meta["baseline"], home / "before.sqlite")
    mcp.backup(meta["db"], home / "after.sqlite")
    result = grade.grade(a.task, home / "before.sqlite", home / "after.sqlite")
    calls = [json.loads(l) for l in open(home / "calls.jsonl")] if (home / "calls.jsonl").exists() else []
    result.update(task=a.task, label=a.label, n_calls=len(calls),
                  characters_read=sum(min(c.get("characters", len(c["result"])), config.TOOL_OUTPUT_LIMIT) for c in calls),
                  conventions=attribute(spec, result, calls))
    (tdir / "trials").mkdir(exist_ok=True)
    n = len(list((tdir / "trials").glob("*.json"))) + 1
    report = open(a.report_file).read().strip() if a.report_file else a.report
    record = dict(result, report=report,
                  changes=grade.Snapshots(home / "before.sqlite", home / "after.sqlite").changes,      # every row the attempt changed
                  # what came back from each call, as the agent got it; a long result is shortened here (its length is in `characters`)
                  calls=[dict(tool=c["tool"], arguments=c["arguments"], ok=c["ok"], characters=c.get("characters"), result=c["result"][:6000]) for c in calls])
    path = tdir / "trials" / f"{n:02d}-{a.label}.json"
    path.write_text(json.dumps(record, indent=1, ensure_ascii=False, default=str))
    env.down(a.name, quiet=True)
    print(json.dumps({k: result[k] for k in ("score", "success", "leaves", "core", "unexpected", "n_calls", "characters_read", "conventions") if k in result}, indent=1))
    print(f"record: {path.relative_to(config.REPO)}")


if __name__ == "__main__":
    main()
