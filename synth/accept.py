"""Decide whether a written task is usable. No solving model is needed.

    python3 -m synth.accept --task <task> [--only <solution>] [--keep]

Checks, in order:
  1. the files exist;
  2. the instruction does not hint at a convention (the `leak` patterns of every value of its rules);
  3. the task's discovery path - reading that starts from the request alone, with results cut off
     as a solving agent gets them - shows at least 3 precedents of every convention and no item of
     the kind that does it differently (and, for a team or a conditional convention, at least one
     item of the kind outside the team or the condition that is done the ordinary way);
  4. doing nothing scores 0;
  5. the reference solution scores 1.0 with every leaf passed;
  6. the `naive` variant (the work done without looking at the past) passes the core and fails
     every convention;
  7. for each convention, some variant fails exactly that leaf.

Checks 3 to 7 run through the tools the solving agent has, each solution on a fresh instance.
The result is written to tasks/<task>/accept.json, with a hash of the task's files: later stages
take a task only when that file says accepted and the files did not change since. `--only reference --keep` runs one solution
and leaves its instance (named try-<task>) running, to look at what it did.
"""
import argparse, copy, hashlib, json, re, sys, time
from . import config, env, grade, mcp, world


FILES = ("spec.json", "patch.py", "evidence.json", "instruction.md", "verify.py", "solutions.json")


def digest(task):
    """A hash of the files that make up the task."""
    h = hashlib.sha256()
    for name in FILES:
        path = config.tasks_dir() / task / name
        h.update(name.encode() + b"\0" + (path.read_bytes() if path.exists() else b"") + b"\0")
    return h.hexdigest()[:16]


def standing(task):
    """(accepted, reason). A task is accepted when the last whole run of this program accepted it and
    its files did not change since. accept.json is written by this program only; the digest in it
    ties the verdict to the files, so nobody has to run the acceptance a second time."""
    tdir = config.tasks_dir() / task
    try:
        a = json.loads((tdir / "accept.json").read_text())
    except (OSError, ValueError):
        return False, "no acceptance run yet"
    if not a.get("accepted"):
        return False, "the last acceptance run did not accept it"
    if a.get("digest"):
        same = a["digest"] == digest(task)
    else:                                   # a record from before the digest: compare times
        when = (tdir / "accept.json").stat().st_mtime
        same = all((tdir / n).stat().st_mtime <= when for n in FILES if (tdir / n).exists())
    return (True, "") if same else (False, "a file of the task changed after the acceptance run; run `python3 -m synth.accept --task " + task + "` again")


def load_task(task):
    tdir = config.tasks_dir() / task
    problems, files = [], {}
    if not (tdir / "verify.py").exists():
        problems.append("verify.py does not exist")
    for name in ("patch.py", "evidence.json"):
        if not (tdir / name).exists():
            problems.append(f"{name} does not exist")
    for name in ("spec.json", "solutions.json"):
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
    spec, sols, text = files["spec.json"], files["solutions.json"], files["instruction.md"]
    problems = []
    rules = {c["rule"] for c in spec["conventions"]}
    for c in spec["conventions"]:
        for pattern in c.get("leak", []):
            m = re.search(pattern, text, re.I)
            if m:
                problems.append(f"the instruction hints at {c['rule']}: it contains {m.group(0)!r}")
    if not sols.get("reference"):
        problems.append("solutions.json has no reference")
    ids = [v.get("id") for v in sols.get("variants", [])]
    if "naive" not in ids:
        problems.append("solutions.json has no variant with id 'naive'")
    for v in sols.get("variants", []):
        unknown = set(v.get("fails", [])) - rules - {"core", "nothing_else"}
        if unknown:
            problems.append(f"variant {v.get('id')}: 'fails' names unknown leaves {sorted(unknown)}")
    for leaf in sorted(rules):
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
    """{"$name": "id"} for the items that the task's patch.py named in the world that was just built."""
    path = config.tasks_dir() / task / "ids.json"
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
    seed = world.build(task, quiet=True)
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
        result = grade.grade(task, home / "before.sqlite", home / "after.sqlite")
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
    seed = world.build(task, quiet=True)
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
            text = text[:config.TOOL_OUTPUT_LIMIT]      # what the agent gets
            seen += "\n" + text.lower()
            pool.setdefault(call["tool"], []).extend(mcp.items_of(text) or [])
    finally:
        if not keep:
            env.down(name, quiet=True)
    counts = world.seen(task, spec, pool)
    for rule, c in counts.items():
        if c["differ"]:
            problems.append(f"discovery: for {rule} the path shows {c['precedents']} precedents and {c['differ']} items that its marks pick and that do it differently; the agent cannot tell which is the convention. "
                            "Either the history has two readings, or `select` picks items the convention is not about, or `expect` is not what holds for every one of them")
        elif c["precedents"] < 3:
            problems.append(f"discovery: the path shows {c['precedents']} precedents of {rule}; an agent needs at least 3 to see a convention. "
                            "Put the precedents where the reading that follows from the request finds them")
        for key, what in (("contrast", "of the same kind in another team"), ("unless", "of the kind that does not meet the condition")):
            if c[key] == 0:
                problems.append(f"discovery: the path shows no item {what} done the ordinary way ({rule}, '{key}'). Without one, what the agent reads does not show where the convention ends")
    return problems, dict(calls=len(path), characters=sum(sizes), seen=counts)


def accept(task, only=None, keep=False):
    tdir, files, problems = load_task(task)
    if problems:
        return dict(accepted=False, problems=problems)
    spec, sols = files["spec.json"], files["solutions.json"]
    problems = static_checks(files) + world.evidence(task)[1]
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
    conv = {c["rule"] for c in spec["conventions"]}
    plan = ["noop", "reference"] + [v["id"] for v in sols.get("variants", [])]
    for sol in plan:
        r = runs[sol] = run_solution(task, spec, sols, sol, f"acc-{task}-{sol}"[:40].replace(":", "-"))
        if r["score"] is None:
            problems.append(f"{sol}: {r['error']}")
            continue
        if set(r["leaves"]) != conv | {"core", "nothing_else"}:
            problems.append(f"verify.py grades the conventions {sorted(set(r['leaves']) - {'core', 'nothing_else'})}, but the spec has exactly {sorted(conv)}")
            break
        failed = sorted(k for k, ok in r["leaves"].items() if not ok)
        bad_calls = [c for c in r["calls"] if not c["ok"]]
        if bad_calls:
            problems.append(f"{sol}: a tool call failed: {bad_calls[0]['tool']}: {bad_calls[0]['result'][:160]}")
        if sol == "noop":
            if r["score"] != 0:
                problems.append(f"doing nothing scores {r['score']}, not 0")
        elif sol == "reference":
            if not r["success"]:
                problems.append(f"the reference solution fails {failed} (unexpected changes: {r['unexpected']})")
        else:
            v = next(x for x in sols["variants"] if x["id"] == sol)
            if sol == "naive" and (not r["leaves"]["core"] or not conv <= set(failed)):
                problems.append(f"naive must pass the core and fail every convention leaf; it fails {failed}")
            if failed != sorted(v.get("fails", [])):
                problems.append(f"variant {sol} says it fails {sorted(v.get('fails', []))}, but it fails {failed}")
    return dict(accepted=not problems, problems=problems, reading=reading, runs=runs)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--task", required=True); p.add_argument("--only"); p.add_argument("--keep", action="store_true")
    a = p.parse_args()
    out = accept(a.task, a.only, a.keep)
    if not a.only:
        out["digest"] = digest(a.task)
        (config.tasks_dir() / a.task / "accept.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for sol, r in out.get("runs", {}).items():
        if r["score"] is None:
            print(f"{sol}: {r['error']}")
        else:
            failed = [k for k, ok in r["leaves"].items() if not ok]
            print(f"{sol}: score {r['score']}" + (f", fails {failed}" if failed else "") + (f", unexpected {r['unexpected']}" if r["unexpected"] else ""))
            if a.only:
                print(json.dumps(dict(core=r["core"], calls=r["calls"]), indent=1, ensure_ascii=False))
    if out.get("reading"):
        print(f"discovery: {out['reading']['calls']} calls, {out['reading']['characters']:,} characters, seen {out['reading']['seen']}")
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
