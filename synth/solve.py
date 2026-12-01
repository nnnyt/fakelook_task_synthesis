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
        with open(config.WORK / name / "calls.jsonl", "a") as f:
            f.write(json.dumps(dict(time=time.time(), tool=rest[0], arguments=arguments, ok=ok, result=text[:20000]), ensure_ascii=False) + "\n")
        print(text if len(text) <= 100000 else text[:100000] + f"\n... [{len(text) - 100000} more characters; narrow the request]")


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
    tdir = config.REPO / "tasks" / a.task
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
    result.update(task=a.task, label=a.label, n_calls=len(calls), tools=[c["tool"] for c in calls])
    with open(tdir / "trials.jsonl", "a") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")
    env.down(a.name, quiet=True)
    print(json.dumps({k: result[k] for k in ("score", "success", "leaves", "collateral", "n_calls") if k in result}, indent=1))


if __name__ == "__main__":
    main()
