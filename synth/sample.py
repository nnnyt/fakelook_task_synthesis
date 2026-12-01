"""Stage 3. Sample worlds and task specs from the rule library and the task families.

    python3 -m synth.sample new --worlds 1 --tasks 3 [--conventions 5] [--seed 0] [--no-pair]
    python3 -m synth.sample status

A world is a team plus a set of conventions (rule, value, scope). By default each world
comes with a twin: the same rules with other values. A task spec names a family, the k
rules it triggers (k = 1, 2, 3 in turn) and whether the request hints at "as usual".
Twin worlds get twin tasks: the same request, another correct answer.

Sampling prefers the rules, families and (rule, family) pairs that existing specs use least.
Nothing existing is overwritten.
"""
import argparse, collections, json, random, sys
from . import config, rules as rules_mod

TEAMS = ["Engineering", "Product", "Sales", "Marketing", "Operations"]
WORLDS, TASKS = config.REPO / "worlds", config.REPO / "tasks"


def existing():
    specs = [json.loads(p.read_text()) for p in sorted(TASKS.glob("*/spec.json"))]
    worlds = [json.loads(p.read_text()) for p in sorted(WORLDS.glob("*/world.json"))]
    return worlds, specs


def convention(rule, value, scope, team):
    where = "the whole company" if scope == "company" else f"the {team} team"
    return dict(rule=rule["id"], scope=scope, value=value["id"], says=f"In {where}: {value['says']}",
                parameters=rule["parameters"], functions=rule["functions"], check=value["check"], leak=value["leak"],
                naive=rule["naive"], evidence=rule["evidence"], applies_when=rule["applies_when"])


def new(n_worlds, n_tasks, n_conv, seed, pair):
    rng = random.Random(seed)
    rules, fams = rules_mod.load(), rules_mod.families()
    if not rules:
        raise SystemExit("rules/ is empty; run stage 2 first")
    worlds, specs = existing()
    rule_use = collections.Counter(c["rule"] for w in worlds for c in w["conventions"])
    fam_use = collections.Counter(s["family"]["id"] for s in specs)
    pair_use = collections.Counter((r["rule"], s["family"]["id"]) for s in specs for r in s["rules"])
    k_use = collections.Counter(s["k"] for s in specs)
    number = 1 + max([int(w["id"][1:3]) for w in worlds] or [0])
    made = []
    for _ in range(n_worlds):
        team = min(TEAMS, key=lambda t: (sum(w["team"] == t for w in worlds), rng.random()))
        chosen, params = [], set()
        for rid in sorted(rules, key=lambda r: (rule_use[r], rng.random())):
            r = rules[rid]
            if set(r["parameters"]) & params:
                continue                      # two conventions on one parameter would contradict
            chosen.append(r)
            params |= set(r["parameters"])
            if len(chosen) == n_conv:
                break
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
            (WORLDS / wid).mkdir(parents=True)
            (WORLDS / wid / "world.json").write_text(json.dumps(w, indent=1) + "\n")
            worlds.append(w); group.append(w)
            for c in convs:
                rule_use[c["rule"]] += 1
        # task specs: the same plan for both twins
        plan = []
        for t in range(n_tasks):
            k = min((1, 2, 3), key=lambda x: (k_use[x], x))
            options = []
            for fid, fam in fams.items():
                fit = [c["rule"] for c in group[0]["conventions"] if set(c["functions"]) & set(fam["functions"])]
                if len(fit) >= k and not any(p[0] == fid and len(p[1]) == k for p in plan):
                    options.append((fam_use[fid], rng.random(), fid, fit))
            if not options:
                continue
            _, _, fid, fit = min(options)
            picked = sorted(fit, key=lambda r: (pair_use[(r, fid)], rng.random()))[:k]
            hint = "as_usual" if (len(specs) + len(plan)) % 2 == 0 else "none"
            plan.append((fid, picked, hint))
            fam_use[fid] += 1; k_use[k] += 1
            for r in picked:
                pair_use[(r, fid)] += 1
        for w in group:
            for i, (fid, picked, hint) in enumerate(plan, 1):
                tid = f"{w['id']}-t{i}"
                spec = dict(id=tid, world=w["id"], team=w["team"], twin=(f"{w['twin']}-t{i}" if w["twin"] else None),
                            family=fams[fid], k=len(picked), hint=hint,
                            rules=[c for c in w["conventions"] if c["rule"] in picked])
                (TASKS / tid).mkdir(parents=True)
                (TASKS / tid / "spec.json").write_text(json.dumps(spec, indent=1) + "\n")
                specs.append(spec); made.append(tid)
        number += 1
        print(f"world {' / '.join(w['id'] for w in group)} ({team}): " + ", ".join(f"{c['rule']}[{c['scope']}]" for c in group[0]["conventions"]))
        for i, (fid, picked, hint) in enumerate(plan, 1):
            print(f"  t{i}: {fid} k={len(picked)} hint={hint}: {', '.join(picked)}")
    return made


def status():
    worlds, specs = existing()
    rules, fams = rules_mod.load(), rules_mod.families()
    from . import world as world_mod
    print(f"{len(rules)} rules, {len(fams)} families, {len(worlds)} worlds, {len(specs)} task specs\n")
    for w in worlds:
        wdir = WORLDS / w["id"]
        state = "checked" if world_mod.checked(w["id"]) else ("written" if (wdir / "patch.py").exists() else "spec only")
        print(f"world {w['id']} ({w['team']}): {state}")
    print()
    counts = collections.Counter()
    for s in specs:
        acc = TASKS / s["id"] / "accept.json"
        state = "spec only"
        if acc.exists():
            state = "accepted" if json.loads(acc.read_text()).get("accepted") else "rejected"
        elif (TASKS / s["id"] / "rubric.json").exists():
            state = "written"
        counts[state] += 1
        print(f"task {s['id']}: {s['family']['id']} k={s['k']} hint={s['hint']} [{', '.join(r['rule'] for r in s['rules'])}] {state}")
    print("\n" + ", ".join(f"{v} {k}" for k, v in counts.items()))
    print("\nrule x family (task specs; '.' = the family cannot use the rule):")
    use = collections.Counter((r["rule"], s["family"]["id"]) for s in specs for r in s["rules"])
    for rid, r in rules.items():
        cells = [(str(use[(rid, fid)]) if set(r["functions"]) & set(f["functions"]) else ".") for fid, f in fams.items()]
        print(f"  {rid:32s} " + "  ".join(f"{fid[:14]}={c}" for fid, c in zip(fams, cells)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new"); n.add_argument("--worlds", type=int, default=1); n.add_argument("--tasks", type=int, default=3)
    n.add_argument("--conventions", type=int, default=5); n.add_argument("--seed", type=int, default=0); n.add_argument("--no-pair", action="store_true")
    sub.add_parser("status")
    a = p.parse_args()
    if a.cmd == "new":
        new(a.worlds, a.tasks, a.conventions, a.seed, not a.no_pair)
    else:
        status()


if __name__ == "__main__":
    main()
