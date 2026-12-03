"""Stage 3. Sample worlds and task specs from the rule library and the task families.

    python3 -m synth.sample start --run <name>      # a new run folder runs/<name>/, made the current one
    python3 -m synth.sample new --worlds 2 --tasks 3 [--seed 0] [--no-pair]
    python3 -m synth.sample status

A world is a team plus a set of conventions (rule, value, scope). By default each world
comes with a twin: the same rules with other values, and twin tasks with the same request.

A task is one family in one world. It needs every convention of the world that is about
the family's work: the family does one of the rule's functions on one of the rule's kinds
of item. k is the number of these conventions, and all of them are graded. So k is set
when the world is sampled: the sampler decides how many conventions each kind of item
gets (1, 2 or 3, the count that tasks so far have least), then fills them with the rules
that worlds so far use least.

A world is the costly part of a run, so it carries several tasks: each family that needs
conventions there, and the same family again with another case (`variant` 1, 2, ...) until
--tasks are planned. All of them share the world's precedents.

Nothing existing is overwritten.
"""
import argparse, collections, hashlib, json, random, shutil, subprocess, sys
from . import config, rules as rules_mod

TEAMS = ["Engineering", "Product", "Sales", "Marketing", "Operations"]
MAX_K = 4


def existing():
    specs = [json.loads(p.read_text()) for p in sorted(config.tasks_dir().glob("*/spec.json"))]
    worlds = [json.loads(p.read_text()) for p in sorted(config.worlds_dir().glob("*/world.json"))]
    return worlds, specs


def start(run):
    d = config.RUNS / run
    if d.exists():
        raise SystemExit(f"{d} exists")
    (d / "worlds").mkdir(parents=True); (d / "tasks").mkdir()
    (d / "run.json").write_text(json.dumps(dict(run=run, samples=[]), indent=1) + "\n")
    (config.RUNS / "CURRENT").write_text(run + "\n")
    print(f"run {run}: {d} (now the current run)")


def record(args):
    """Keeps what the run was made from: the commit, the arguments, and a copy of the rules."""
    d = config.run_dir()
    (d / "rules").mkdir(exist_ok=True)
    hashes = {}
    for path in sorted((config.REPO / "rules").glob("*.json")):
        shutil.copyfile(path, d / "rules" / path.name)
        hashes[path.stem] = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    commit = subprocess.run(["git", "-C", str(config.REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = json.loads((d / "run.json").read_text()) if (d / "run.json").exists() else dict(run=config.run_name(), samples=[])
    meta["samples"].append(dict(commit=commit, arguments=args, rules=hashes, tool_output_limit=config.TOOL_OUTPUT_LIMIT))
    (d / "run.json").write_text(json.dumps(meta, indent=1) + "\n")


def convention(rule, value, scope, team):
    where = "every team" if scope == "company" else f"the {team} team"
    says = f"In {where}, for {rule['applies_to']['kind']}: " + (rule["condition"]["says"] + ", " if rule.get("condition") else "") + value["says"]
    c = dict(rule=rule["id"], kind=rule["kind"], scope=scope, value=value["id"], says=says, applies_to=rule["applies_to"],
             parameters=rule.get("parameters", []), functions=rule["functions"], tools=rules_mod.tools_of(rule), check=value["check"], leak=value["leak"],
             naive=rule["naive"], evidence=rule["evidence"], applies_when=rule["applies_when"])
    for key in ("action", "condition"):
        if rule.get(key):
            c[key] = rule[key]
    return c


def needs(family, conventions):
    """The conventions that a task of this family needs."""
    return [c for c in conventions if rules_mod.applies(c, family)]


def new(n_worlds, n_tasks, seed, pair, teams=None):
    rng = random.Random(seed)
    rules, fams, kinds = rules_mod.load(), rules_mod.families(), list(rules_mod.items())
    if not rules:
        raise SystemExit("rules/ is empty; run stage 2 first")
    worlds, specs = existing()
    rule_use = collections.Counter(c["rule"] for w in worlds for c in w["conventions"])
    fam_use = collections.Counter(s["family"]["id"] for s in specs)
    k_use = collections.Counter(s["k"] for s in specs)
    number = 1 + max([int(w["id"][1:3]) for w in worlds] or [0])
    for _ in range(n_worlds):
        team = min(teams or TEAMS, key=lambda t: (sum(w["team"] == t for w in worlds), rng.random()))
        # How many conventions each kind of item gets: the count that tasks have least so far.
        chosen, taken, target = [], set(), {}
        for kind in rng.sample(kinds, len(kinds)):
            target[kind] = min((1, 2, 3), key=lambda x: (k_use[x] + sum(v == x for v in target.values()), rng.random()))
        for kind in target:
            for rid in sorted(rules, key=lambda r: (rule_use[r], rng.random())):
                r = rules[rid]
                have = sum(kind in c["applies_to"]["items"] for c in chosen)
                if have >= target[kind]:
                    break
                over = any(sum(k2 in c["applies_to"]["items"] for c in chosen) >= target[k2] for k2 in r["applies_to"]["items"])
                if r in chosen or kind not in r["applies_to"]["items"] or over or rules_mod.slots(r) & taken or team not in r.get("teams", [team]):
                    continue                  # two conventions on one parameter would contradict
                chosen.append(r); taken |= rules_mod.slots(r); rule_use[rid] += 1
        letters = "ab" if pair else "a"
        # A value may limit the scopes it makes sense in ("the team's own calendar" is a team
        # convention). Pick the scope first, then values that allow it; twins share the scope.
        scopes = {r["id"]: rng.choice(sorted(r["scopes"])) for r in chosen}
        fit = {r["id"]: [v for v in r["values"] if scopes[r["id"]] in v.get("scopes", r["scopes"])] or r["values"] for r in chosen}
        first = {r["id"]: rng.randrange(len(fit[r["id"]])) for r in chosen}
        group = []
        for li, letter in enumerate(letters):
            wid = f"w{number:02d}{letter}"
            convs = [convention(r, fit[r["id"]][(first[r["id"]] + li) % len(fit[r["id"]])], scopes[r["id"]], team) for r in chosen]
            w = dict(id=wid, team=team, twin=(f"w{number:02d}{'b' if letter == 'a' else 'a'}" if pair else None), conventions=convs)
            (config.worlds_dir() / wid).mkdir(parents=True)
            (config.worlds_dir() / wid / "world.json").write_text(json.dumps(w, indent=1) + "\n")
            worlds.append(w); group.append(w)
        # Tasks. A world is the costly part, so it carries several tasks: every family that needs
        # 1..MAX_K conventions here, and the same family again with another case (`variant`) until
        # n_tasks are planned. Two families that need the same conventions count as one.
        usable, seen = [], []
        for fid, fam in fams.items():
            n = {c["rule"] for c in needs(fam, group[0]["conventions"])}
            if 1 <= len(n) <= MAX_K and n not in seen:
                usable.append(fid); seen.append(n)
        plan, times = [], collections.Counter()
        for _t in range(n_tasks if usable else 0):
            fid = min(usable, key=lambda f: (times[f], k_use[len(needs(fams[f], group[0]["conventions"]))], fam_use[f], rng.random()))
            times[fid] += 1
            k = len(needs(fams[fid], group[0]["conventions"]))
            plan.append((fid, "as_usual" if (len(specs) // len(letters) + len(plan)) % 2 == 0 else "none", times[fid]))
            fam_use[fid] += 1; k_use[k] += 1
        for w in group:
            for i, (fid, hint, variant) in enumerate(plan, 1):
                tid = f"{w['id']}-t{i}"
                mine = needs(fams[fid], w["conventions"])
                spec = dict(id=tid, world=w["id"], team=w["team"], twin=(f"{w['twin']}-t{i}" if w["twin"] else None),
                            family=fams[fid], variant=variant, k=len(mine), hint=hint, scopes=sorted({c["scope"] for c in mine}),
                            kinds=sorted({c["kind"] for c in mine}), rules=mine)
                (config.tasks_dir() / tid).mkdir(parents=True)
                (config.tasks_dir() / tid / "spec.json").write_text(json.dumps(spec, indent=1) + "\n")
                specs.append(spec)
        number += 1
        print(f"world {' / '.join(w['id'] for w in group)} ({team}): " + ", ".join(f"{c['rule']}[{c['kind']}, {c['scope']}]" for c in group[0]["conventions"]))
        for i, (fid, hint, variant) in enumerate(plan, 1):
            n = needs(fams[fid], group[0]["conventions"])
            print(f"  t{i}: {fid} (case {variant}) k={len(n)} hint={hint}: {', '.join(c['rule'] for c in n)}")
    record(dict(worlds=n_worlds, tasks=n_tasks, seed=seed, pair=pair, teams=teams))


def status():
    worlds, specs = existing()
    rules, fams = rules_mod.load(), rules_mod.families()
    from . import world as world_mod
    print(f"run {config.run_name()} ({config.run_dir()}): {len(rules)} rules, {len(fams)} families, {len(worlds)} worlds, {len(specs)} task specs\n")
    for w in worlds:
        wdir = config.worlds_dir() / w["id"]
        state = "checked" if world_mod.checked(w["id"]) else ("written" if (wdir / "patch.py").exists() else "spec only")
        if (wdir / "reject.json").exists():
            state = "rejected by its writer: " + json.loads((wdir / "reject.json").read_text()).get("reason", "")[:90]
        print(f"world {w['id']} ({w['team']}): {state}")
    print()
    counts = collections.Counter()
    from . import solve as solve_mod
    for s in specs:
        tdir = config.tasks_dir() / s["id"]
        acc = tdir / "accept.json"
        state = "spec only"
        if (tdir / "reject.json").exists():
            state = "rejected by its writer: " + json.loads((tdir / "reject.json").read_text()).get("reason", "")[:90]
        elif acc.exists():
            ok = json.loads(acc.read_text()).get("accepted")
            f = solve_mod.feasible(s["id"])
            state = "not accepted" if not ok else "accepted, feasibility not tried" if f is None else "USABLE" if f else "accepted, NOT FEASIBLE"
        elif (tdir / "rubric.json").exists():
            state = "written"
        counts[state.split(":")[0]] += 1
        print(f"task {s['id']}: {s['family']['id']} k={s['k']} hint={s['hint']} [{', '.join(r['rule'] for r in s['rules'])}] {state}")
    print("\n" + ", ".join(f"{v} {k}" for k, v in counts.items()))
    print("\nrule x family (task specs; '.' = the family cannot use the rule):")
    use = collections.Counter((r["rule"], s["family"]["id"]) for s in specs for r in s["rules"])
    for rid, r in rules.items():
        cells = [(str(use[(rid, fid)]) if rules_mod.applies(r, f) else ".") for fid, f in fams.items()]
        print(f"  {rid:32s} " + "  ".join(f"{fid[:14]}={c}" for fid, c in zip(fams, cells)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("start"); st.add_argument("--run", required=True)
    n = sub.add_parser("new"); n.add_argument("--worlds", type=int, default=1); n.add_argument("--tasks", type=int, default=3)
    n.add_argument("--seed", type=int, default=0); n.add_argument("--no-pair", action="store_true")
    n.add_argument("--teams", help="comma-separated team names to choose from (default: all)")
    sub.add_parser("status")
    a = p.parse_args()
    if a.cmd == "start":
        start(a.run)
    elif a.cmd == "new":
        new(a.worlds, a.tasks, a.seed, not a.no_pair, a.teams.split(",") if a.teams else None)
    else:
        status()


if __name__ == "__main__":
    main()
