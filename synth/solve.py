"""Stage 6 (optional). Let a model try a task, and grade what it did.

    python3 -m synth.solve start  --task <task> --name <instance>    # prints the prompt for the solving agent
    python3 -m synth.solve tool <instance> list|show|call ...        # the solving agent's only command
    python3 -m synth.solve finish --task <task> --name <instance> [--label <who solved>]

`start` builds the task's world and starts an instance. The printed prompt gives the
solving agent only the request and the `tool` command. `finish` grades the final database, appends the result to
tasks/<task>/trials.jsonl and stops the instance.

This is a sanity check, not an isolated evaluation: the solving agent runs on the same
machine as the task files. For a measurement, run the solver in a container that sees
only the MCP address.
"""
import argparse, json, subprocess, sys, time
from . import config, env, judge, mcp, world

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
    """For each convention leaf that a trial failed, says how many of its precedents were in the
    results the agent got:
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
    ev = json.loads((config.worlds_dir() / spec["world"] / "evidence.json").read_text())
    tools = {c["rule"]: {p["tool"] for p in c.get("probes", [])} for c in ev.get("conventions", [])}
    out = {}
    for rule, (n, _) in world.precedents_seen(spec, pool).items():
        if result.get("leaves", {}).get(f"conv:{rule}") is False:
            # cut_off: it asked the tool that holds the precedents for so much that the result was
            # cut. The agent looked, and the limit hid the evidence (a list is oldest first).
            cut = any(c["tool"] in tools.get(rule, ()) and (c.get("characters") or 0) > config.TOOL_OUTPUT_LIMIT for c in calls)
            out[rule] = dict(precedents_seen=n, why="saw_it" if n >= 3 else "saw_few" if n else "saw_none", cut_off=cut)
    return out


def main():
    if sys.argv[1:2] == ["tool"]:
        return tool(sys.argv[2:])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for c in ("start", "finish"):
        s = sub.add_parser(c); s.add_argument("--task", required=True); s.add_argument("--name", required=True)
        if c == "finish":
            s.add_argument("--label", default="")
    a = p.parse_args()
    tdir = config.tasks_dir() / a.task
    spec = json.loads((tdir / "spec.json").read_text())
    if a.cmd == "start":
        seed = world.build(spec["world"], a.task, quiet=True)
        env.down(a.name, quiet=True)
        env.up(a.name, seed, quiet=True)
        print(PROMPT.format(tool=f"python3 -m synth.solve tool {a.name}", repo=config.REPO, instruction=(tdir / "instruction.md").read_text().strip()))
        return
    meta = env.info(a.name)
    home = config.WORK / a.name
    time.sleep(0.5)
    mcp.backup(meta["baseline"], home / "before.sqlite")
    mcp.backup(meta["db"], home / "after.sqlite")
    result = judge.judge(a.task, home / "before.sqlite", home / "after.sqlite")
    calls = [json.loads(l) for l in open(home / "calls.jsonl")] if (home / "calls.jsonl").exists() else []
    result.update(task=a.task, label=a.label, n_calls=len(calls), tools=[c["tool"] for c in calls],
                  characters_read=sum(min(c.get("characters", len(c["result"])), config.TOOL_OUTPUT_LIMIT) for c in calls),
                  why=attribute(spec, result, calls))
    # Keep what the agent did: the instance's folder is removed when it stops.
    n = sum(1 for _ in open(tdir / "trials.jsonl")) + 1 if (tdir / "trials.jsonl").exists() else 1
    (tdir / "trials").mkdir(exist_ok=True)
    result["trace"] = f"trials/{n:02d}-{a.label or 'trial'}.jsonl"
    with open(tdir / result["trace"], "w") as f:
        for c in calls:
            f.write(json.dumps(dict(tool=c["tool"], arguments=c["arguments"], ok=c["ok"], characters=c.get("characters"), result=c["result"][:600]), ensure_ascii=False) + "\n")
    with open(tdir / "trials.jsonl", "a") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")
    env.down(a.name, quiet=True)
    print(json.dumps({k: result[k] for k in ("score", "success", "leaves", "collateral", "n_calls", "characters_read", "why") if k in result}, indent=1))


if __name__ == "__main__":
    main()
