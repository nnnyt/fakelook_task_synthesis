"""Decide whether a written task is usable. No solving model is needed.

    python3 -m synth.accept --task <task> [--only <solution>] [--keep]

Checks, in order:
  1. the files exist and agree with spec.json;
  2. the instruction does not give a convention away;
  3. the task's world passed `synth.world check` (every convention is readable through the tools),
     and the task's discovery path - reading that starts from the request alone - shows at least
     3 precedents of every convention without a result that is cut off;
  4. doing nothing scores 0;
  5. the reference solution scores 1.0 with every leaf passed;
  6. the `naive` variant (the job done without looking at precedents) passes the core and fails
     every convention leaf;
  7. for each convention, some variant fails exactly that leaf;
  8. when the twin task is written: the twin's reference solution, run in this world, does the job
     and fails every convention whose value differs between the two worlds.

Solutions are run through the tools, each on a fresh instance. The result is written to
tasks/<task>/accept.json. `--only reference --keep` runs one solution and leaves its instance
(named try-<task>) running, to look at what it did.
"""
import argparse, copy, json, re, sys, time
from . import config, env, judge, mcp, world


def load_task(task):
    tdir = config.tasks_dir() / task
    problems, files = [], {}
    for name in ("spec.json", "rubric.json", "solutions.json"):
        try:
            files[name] = json.loads((tdir / name).read_text())
        except (OSError, ValueError) as e:
            problems.append(f"{name}: {e}")
    try:
        files["instruction.md"] = (tdir / "instruction.md").read_text().strip()
        if not files["instruction.md"]:
            problems.append("instruction.md is empty")
    except OSError as e:
        problems.append(f"instruction.md: {e}")
    return tdir, files, problems


def static_checks(files):
    spec, rubric, sols, text = files["spec.json"], files["rubric.json"], files["solutions.json"], files["instruction.md"]
    problems = []
    want = {f"conv:{r['rule']}" for r in spec["rules"]}
    have = {c.get("id") for c in rubric.get("conventions", [])}
    if want != have:
        problems.append(f"rubric conventions are {sorted(have)}, but the spec asks for exactly {sorted(want)}")
    if not rubric.get("core"):
        problems.append("rubric has no core check")
    for c in rubric.get("core", []) + rubric.get("conventions", []):
        if not c.get("says") or not c.get("sql"):
            problems.append(f"rubric check {c.get('id')}: needs 'says' and 'sql'")
    for r in spec["rules"]:
        for pattern in r.get("leak", []):
            m = re.search(pattern, text, re.I)
            if m:
                problems.append(f"the instruction gives away {r['rule']}: it contains {m.group(0)!r}")
    if not sols.get("reference"):
        problems.append("solutions.json has no reference")
    ids = [v.get("id") for v in sols.get("variants", [])]
    if "naive" not in ids:
        problems.append("solutions.json has no variant with id 'naive'")
    for v in sols.get("variants", []):
        unknown = set(v.get("fails", [])) - have - {"core", "no_collateral"}
        if unknown:
            problems.append(f"variant {v.get('id')}: 'fails' names unknown leaves {sorted(unknown)}")
    for leaf in sorted(want):
        if not any(v.get("fails") == [leaf] for v in sols.get("variants", [])):
            problems.append(f"no variant fails exactly ['{leaf}']")
    return problems


def calls_of(sols, solution):
    if solution == "noop":
        return []
    ref = copy.deepcopy(sols["reference"])
    if solution == "reference":
        return ref
    v = next((x for x in sols.get("variants", []) if x.get("id") == solution), None)
    if v is None:
        raise SystemExit(f"no solution named {solution}")
    if "calls" in v:
        return copy.deepcopy(v["calls"])
    for patch in v.get("patch", []):
        call = ref[patch["call"]]
        call["arguments"].update(patch.get("set", {}))
        for k in patch.get("unset", []):
            call["arguments"].pop(k, None)
    for i in sorted(v.get("drop", []), reverse=True):
        del ref[i]
    return ref + copy.deepcopy(v.get("add", []))


def setup_ids(task):
    """{"$name": "id"} for the items that the task's setup.py made in the world that was just built."""
    path = config.tasks_dir() / task / "setup_ids.json"
    return {f"${k}": str(v) for k, v in json.loads(path.read_text()).items()} if path.exists() else {}


def substitute(value, ids):
    if isinstance(value, str):
        for k, v in sorted(ids.items(), key=lambda x: -len(x[0])):
            value = value.replace(k, v)
        return value
    if isinstance(value, list):
        return [substitute(x, ids) for x in value]
    if isinstance(value, dict):
        return {k: substitute(x, ids) for k, x in value.items()}
    return value


def run_solution(task, spec, sols, solution, name, keep=False):
    seed = world.build(spec["world"], task, quiet=True)
    env.down(name, quiet=True)
    meta = env.up(name, seed, quiet=True)
    log = []
    try:
        client = mcp.Client(meta["mcp_url"])
        ids = setup_ids(task)
        for i, call in enumerate(calls_of(sols, solution)):
            ok, text = client.call(call["tool"], substitute(call["arguments"], ids))
            m = re.search(r"\bID:?\s*\"?(\d+)", text, re.I) or re.search(r'"id":\s*"?(\d+)', text)
            if m:
                ids[f"$id{i}"] = m.group(1)
            log.append(dict(tool=call["tool"], ok=ok, result=text[:300]))
        time.sleep(0.5)
        home = config.WORK / name
        mcp.backup(meta["baseline"], home / "before.sqlite")
        mcp.backup(meta["db"], home / "after.sqlite")
        result = judge.judge(task, home / "before.sqlite", home / "after.sqlite")
    finally:
        if not keep:
            env.down(name, quiet=True)
    result["calls"] = log
    return result


DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")


def unanchored(arguments, seen, schema):
    """The argument values that an agent could not know at this point: not in the request, not in
    an earlier result. Dates, numbers that are no ids, and words of the tool's own schema are free."""
    out = []

    def walk(key, value):
        if isinstance(value, dict):
            for k, v in value.items():
                walk(k, v)
        elif isinstance(value, list):
            for v in value:
                walk(key, v)
        elif isinstance(value, bool) or value is None:
            return
        elif re.search(r"id(s)?$", key, re.I):
            if not re.search(rf"(?<![\w]){re.escape(str(value))}(?![\w])", seen):
                out.append(f"{key}={value!r}")
        elif isinstance(value, str) and not DATE.match(value) and value.lower() not in schema:
            words = re.findall(r"[a-z0-9@._-]{3,}", value.lower())
            missing = [w for w in words if w not in seen and w not in schema]
            if missing:
                out.append(f"{key}={value!r} (not seen before: {', '.join(missing)})")
    walk("", arguments)
    return out


def discovery(task, spec, sols, instruction, name=None, keep=False):
    """Runs the task's discovery path: the reading that a solving agent would do, starting from the
    request. Every argument must come from the request or an earlier result; no result may be cut
    off; and the results must show at least 3 precedents of every convention, all alike."""
    problems, pool, seen, sizes = [], {}, instruction.lower(), []
    path = sols.get("discovery") or []
    if not path:
        return ["solutions.json has no 'discovery': the reading that leads from the request to the precedents"], {}
    name = name or f"acc-{task}-disc"[:40]
    seed = world.build(spec["world"], task, quiet=True)
    env.down(name, quiet=True)
    meta = env.up(name, seed, quiet=True)
    try:
        client = mcp.Client(meta["mcp_url"])
        schemas = {t["name"]: json.dumps(t).lower() for t in client.tools()}
        for i, call in enumerate(substitute(path, setup_ids(task))):
            if call["tool"] not in schemas:
                problems.append(f"discovery call {i}: no tool named {call['tool']}")
                continue
            loose = unanchored(call.get("arguments", {}), seen, schemas[call["tool"]])
            if loose:
                problems.append(f"discovery call {i} ({call['tool']}): the agent cannot know {'; '.join(loose)} at this point. "
                                "A value must be in the instruction or in the result of an earlier call")
            ok, text = client.call(call["tool"], call.get("arguments", {}))
            sizes.append(len(text))
            if not ok:
                problems.append(f"discovery call {i} ({call['tool']}) failed: {text[:160]}")
                continue
            if len(text) > config.TOOL_OUTPUT_LIMIT:
                problems.append(f"discovery call {i} ({call['tool']}) returns {len(text):,} characters; the agent sees the first {config.TOOL_OUTPUT_LIMIT:,}. Narrow the call")
                text = text[:config.TOOL_OUTPUT_LIMIT]
            seen += "\n" + text.lower()
            pool.setdefault(call["tool"], []).extend(mcp.items_of(text) or [])
    finally:
        if not keep:
            env.down(name, quiet=True)
    counts = world.precedents_seen(spec, pool)
    for rule, (n, other) in counts.items():
        if other:
            problems.append(f"discovery: for {rule} the path shows {n} precedents and {other} items of the same kind that do it differently; the agent cannot tell which is the convention")
        elif n < 3:
            problems.append(f"discovery: the path shows {n} precedents of {rule}; an agent needs at least 3 to see a convention. "
                            "Add the reading that a careful assistant would do (and see worlds/<world>/evidence.json for where the precedents are)")
    return problems, dict(calls=len(path), characters=sum(sizes), precedents={r: n for r, (n, _) in counts.items()})


def accept(task, only=None, keep=False):
    tdir, files, problems = load_task(task)
    if problems:
        return dict(accepted=False, problems=problems)
    spec, sols = files["spec.json"], files["solutions.json"]
    problems = static_checks(files)
    if not world.checked(spec["world"]):
        problems.append(f"world {spec['world']} has not passed `python3 -m synth.world check --world {spec['world']}` since its files last changed")
    runs = {}
    if only == "discovery":
        found, reading = discovery(task, spec, sols, files["instruction.md"], f"try-{task}", keep)
        print(json.dumps(reading, indent=1))
        return dict(accepted=None, problems=problems + found, runs={})
    if only:
        runs[only] = run_solution(task, spec, sols, only, f"try-{task}", keep)
        return dict(accepted=None, problems=problems, runs=runs)
    if problems:
        return dict(accepted=False, problems=problems)
    found, reading = discovery(task, spec, sols, files["instruction.md"])
    problems += found
    conv = {f"conv:{r['rule']}" for r in spec["rules"]}
    plan = ["noop", "reference"] + [v["id"] for v in sols.get("variants", [])]
    for sol in plan:
        r = runs[sol] = run_solution(task, spec, sols, sol, f"acc-{task}-{sol}"[:40].replace(":", "-"))
        if r["score"] is None:
            problems.append(f"{sol}: the judge failed: {r['error']}")
            continue
        failed = sorted(k for k, ok in r["leaves"].items() if not ok)
        bad_calls = [c for c in r["calls"] if not c["ok"]]
        if bad_calls:
            problems.append(f"{sol}: a tool call failed: {bad_calls[0]['tool']}: {bad_calls[0]['result'][:160]}")
        if sol == "noop":
            if r["score"] != 0:
                problems.append(f"doing nothing scores {r['score']}, not 0")
        elif sol == "reference":
            if not r["success"]:
                problems.append(f"the reference solution fails {failed} (collateral: {r['collateral']})")
        else:
            v = next(x for x in sols["variants"] if x["id"] == sol)
            if sol == "naive" and (not r["leaves"]["core"] or not conv <= set(failed)):
                problems.append(f"naive must pass the core and fail every convention leaf; it fails {failed}")
            if failed != sorted(v.get("fails", [])):
                problems.append(f"variant {sol} says it fails {sorted(v.get('fails', []))}, but it fails {failed}")
    # The twin's reference solution is right in the twin's world. Here, where the same rules have
    # other values, it must still do the job and fail every convention whose value differs.
    twin = spec.get("twin")
    tdir2 = config.tasks_dir() / str(twin)
    if twin and (tdir2 / "solutions.json").exists():
        other = json.loads((tdir2 / "spec.json").read_text())
        theirs = {r["rule"]: r["value"] for r in other["rules"]}
        want = sorted(f"conv:{r['rule']}" for r in spec["rules"] if theirs.get(r["rule"]) != r["value"])
        r = runs["twin_reference"] = run_solution(task, spec, json.loads((tdir2 / "solutions.json").read_text()), "reference", f"acc-{task}-twin")
        if r["score"] is None:
            problems.append(f"twin_reference: the judge failed: {r['error']}")
        else:
            failed = sorted(k for k, ok in r["leaves"].items() if not ok)
            # A value of the twin's world may not exist here at all (a calendar that only the twin
            # has): then the tool refuses the call and the job is not done, which is a failure too.
            refused = any(not c["ok"] for c in r["calls"])
            if failed != want and not (refused and set(want) <= set(failed)):
                problems.append(f"the twin's reference solution should fail exactly {want} in this world, but it fails {failed}")
    return dict(accepted=not problems, problems=problems, reading=reading, runs=runs)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--task", required=True); p.add_argument("--only"); p.add_argument("--keep", action="store_true")
    a = p.parse_args()
    out = accept(a.task, a.only, a.keep)
    if not a.only:
        (config.tasks_dir() / a.task / "accept.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for sol, r in out.get("runs", {}).items():
        if r["score"] is None:
            print(f"{sol}: judge error: {r['error']}")
        else:
            failed = [k for k, ok in r["leaves"].items() if not ok]
            print(f"{sol}: score {r['score']}" + (f", fails {failed}" if failed else "") + (f", collateral {r['collateral']}" if r["collateral"] else ""))
            if a.only:
                print(json.dumps(dict(core=r["core"], calls=r["calls"]), indent=1, ensure_ascii=False))
    if out.get("reading"):
        print(f"discovery: {out['reading']['calls']} calls, {out['reading']['characters']:,} characters, precedents seen {out['reading']['precedents']}")
    if out["problems"]:
        print(f"\n{len(out['problems'])} problems:\n" + "\n".join("- " + x for x in out["problems"]))
    if out["accepted"]:
        print("\nACCEPTED")
    elif out["accepted"] is False:
        print("\nREJECTED")
    if a.only and a.keep:
        print(f"\nThe instance try-{a.task} is still running. Stop it with: python3 -m synth.env down --name try-{a.task}")
    sys.exit(0 if out["accepted"] or (a.only and not out["problems"]) else 1)


if __name__ == "__main__":
    main()
