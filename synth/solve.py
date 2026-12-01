"""Stage 6 (optional). Let a model try a task, and grade what it did.

    python3 -m synth.solve start  --task <task> --name <instance>    # prints the prompt for the solving agent
    python3 -m synth.solve finish --task <task> --name <instance> [--label <who solved>]

`start` builds the task's world, starts an instance and writes a small `tool` command
into a folder outside the repository. The printed prompt gives the solving agent only the
request and that command. `finish` grades the final database, appends the result to
tasks/<task>/trials.jsonl and stops the instance.

This is a sanity check, not an isolated evaluation: the solving agent runs on the same
machine as the task files. For a measurement, run the solver in a container that sees
only the MCP address.
"""
import argparse, json, os, stat, sys, time
from . import config, env, judge, mcp, world

PROMPT = """You are the assistant of Deborah Hamilton, Principal Product Manager at CultivaCore. You work in her office account (mail, calendar, contacts, to-do, team channels, files). Today is 2025-10-14. All times are UTC.

You act only through one command:

  {tool} list [text]                 # the tools of the account, one per line; with text, only the tools whose name contains it
  {tool} show <tool>                 # the full description of one tool
  {tool} call <tool> '<json arguments>'

Rules: use only this command. Do not read or write files, do not look at the file system, and do not use any other program. Do the work as a careful assistant who knows this company would. When you are done, say in two or three sentences what you did.

Deborah's request:

{instruction}
"""

TOOL = """#!/bin/bash
# The solving agent's only door into the account.
cd {repo}
case "$1" in
  list) python3 -m synth.mcp tools --name {name} ${{2:+--grep "$2"}} | sed 's/^\\[[a-z]*\\] //' ;;
  show) python3 -m synth.mcp show --name {name} "$2" ;;
  call) python3 -m synth.mcp call --name {name} "$2" "${{3:-{{}}}}" --max ${{4:-12000}} ;;
  *) echo "usage: tool list [text] | tool show <tool> | tool call <tool> '<json>'" ;;
esac
"""


def main():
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
        desk = config.WORK / a.name / "desk"
        desk.mkdir()
        tool = desk / "tool"
        tool.write_text(TOOL.format(repo=config.REPO, name=a.name))
        tool.chmod(tool.stat().st_mode | stat.S_IEXEC)
        print(PROMPT.format(tool=tool, instruction=(tdir / "instruction.md").read_text().strip()))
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
