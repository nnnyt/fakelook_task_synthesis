"""Stages 3 and 5. Sample worlds from a rule set, and plan tasks for the worlds that are written.

    python3 -m synth.sample start --run <name> --rules <set>      # a new run folder, made the current one
    python3 -m synth.sample worlds --n 3 [--conventions 2-5] [--areas calendar,mail] [--kinds value,process]
                                   [--only <rule>,<rule>] [--teams Sales,Product] [--cohesion 0.6] [--seed 0]
    python3 -m synth.sample tasks  --per-world 4 [--world w01] [--k 1-4] [--compound 0.2] [--hint-rate 0.5] [--seed 0]
                                   # without --world: every checked world that has no tasks yet; with it: more tasks for that world
    python3 -m synth.sample status

Everything is drawn at random; the options only narrow what is drawn from.

A **world** is a team and a set of conventions. The team is drawn from the teams of the
base database. The number of conventions is drawn from --conventions. Each convention is
a rule, drawn from the rules that pass --areas, --kinds and --only and that this team can
use, with one of its scopes and one of its values. Two rules that decide the same thing
are never in one world. With probability --cohesion a rule is drawn from those that share
a function with a rule already chosen, so that several conventions meet in one piece of
work; otherwise from all.

A **task** is planned after its world is written, because only then is it known which
kinds of item the world has and which conventions cover each (`kinds` in the world's
evidence.json). A task is a piece of work: one function done on one kind of item. It
needs every convention that covers the kind and lists the function; k is their number.
All (kind, function) pairs with k in --k are candidates; tasks are drawn from them
without repeating one until all were used (a repeat gets the next `variant` number).
With probability --compound a task is two pieces of work in one request.

Nothing existing is overwritten.
"""
import argparse, collections, hashlib, json, random, sqlite3, subprocess, sys
from . import config, rules as rules_mod


def span(text):
    lo, _, hi = text.partition("-")
    return int(lo), int(hi or lo)


def existing():
    specs = [json.loads(p.read_text()) for p in sorted(config.tasks_dir().glob("*/spec.json"))]
    worlds = [json.loads(p.read_text()) for p in sorted(config.worlds_dir().glob("*/world.json"))]
    return worlds, specs


def meta(update=None):
    path = config.run_dir() / "run.json"
    m = json.loads(path.read_text())
    if update:
        m["samples"].append(update)
        path.write_text(json.dumps(m, indent=1) + "\n")
    return m


def start(run, rules_set):
    d = config.RUNS / run
    if d.exists():
        raise SystemExit(f"{d} exists")
    rules = rules_mod.load(rules_set)
    if not rules:
        raise SystemExit(f"rule set {rules_set} is empty; run stage 2 first")
    (d / "worlds").mkdir(parents=True); (d / "tasks").mkdir()
    hashes = {rid: hashlib.sha256((config.RULES / rules_set / f"{rid}.json").read_bytes()).hexdigest()[:12] for rid in rules}
    (d / "run.json").write_text(json.dumps(dict(run=run, rules=rules_set, rule_hashes=hashes, tool_output_limit=config.TOOL_OUTPUT_LIMIT, samples=[]), indent=1) + "\n")
    (config.RUNS / "CURRENT").write_text(run + "\n")
    print(f"run {run}: {d} (now the current run), rule set {rules_set} with {len(rules)} rules")


def commit():
    return subprocess.run(["git", "-C", str(config.REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def teams_of_base():
    db = sqlite3.connect(f"file:{config.BASE_WORLD / 'seed.db'}?mode=ro", uri=True)
    return [r[0] for r in db.execute("select displayName from teams order by id")]


def convention(rule, value, scope, team):
    where = {"company": "every team", "team": f"the {team} team", "user": f"{config.ME['name']}'s own work"}[scope]
    says = f"In {where}, for {rule['applies_to']['kind']}: " + (rule["condition"]["says"] + ", " if rule.get("condition") else "") + value["says"]
    c = dict(rule=rule["id"], area=rule["area"], kind=rule["kind"], scope=scope, value=value["id"], says=says, applies_to=rule["applies_to"],
             functions=rule["functions"], parameters=rule.get("parameters", []), check=value["check"],
             leak=sorted({p for v in rule["values"] for p in v["leak"]}),      # the patterns of every value: a request may not hint at any
             naive=rule["naive"], evidence=rule["evidence"], applies_when=rule["applies_when"])
    for key in ("action", "condition"):
        if rule.get(key):
            c[key] = rule[key]
    return c


def worlds(a):
    rng = random.Random(a.seed)
    m = meta()
    rules = rules_mod.load(m["rules"])
    lo, hi = span(a.conventions)
    areas, kinds, only = (set(x.split(",")) if x else None for x in (a.areas, a.kinds, a.only))
    pool = [r for r in rules.values() if (not areas or r["area"] in areas) and (not kinds or r["kind"] in kinds) and (not only or r["id"] in only)]
    if not pool:
        raise SystemExit("no rule passes --areas, --kinds and --only")
    teams = a.teams.split(",") if a.teams else teams_of_base()
    done, _ = existing()
    number = 1 + max([int(w["id"][1:]) for w in done] or [0])
    for _ in range(a.n):
        team = rng.choice(teams)
        mine = [r for r in pool if team in r.get("teams", [team])]
        chosen, taken = [], set()
        for _ in range(rng.randint(lo, hi)):
            free = [r for r in mine if r not in chosen and not rules_mod.slots(r) & taken]
            near = [r for r in free if any(set(r["functions"]) & set(c["functions"]) for c in chosen)]
            if not free:
                break
            r = rng.choice(near if near and rng.random() < a.cohesion else free)
            chosen.append(r); taken |= rules_mod.slots(r)
        convs = []
        for r in chosen:
            scope = rng.choice(sorted(r["scopes"]))
            value = rng.choice([v for v in r["values"] if scope in v.get("scopes", r["scopes"])])
            convs.append(convention(r, value, scope, team))
        wid = f"w{number:02d}"
        (config.worlds_dir() / wid).mkdir(parents=True)
        (config.worlds_dir() / wid / "world.json").write_text(json.dumps(dict(id=wid, team=team, rules=m["rules"], conventions=convs), indent=1) + "\n")
        number += 1
        print(f"world {wid} ({team}): " + ", ".join(f"{c['rule']}={c['value']}[{c['kind']}, {c['scope']}]" for c in convs))
    meta(dict(command="worlds", commit=commit(), arguments=vars(a)))


def tasks(a):
    from . import world as world_mod
    rng = random.Random(a.seed)
    cat = rules_mod.catalog()
    lo, hi = span(a.k)
    done, specs = existing()
    for w in done:
        wid = w["id"]
        have = [s for s in specs if s["world"] == wid]
        if (a.world and wid != a.world) or (have and not a.world):       # more tasks for a world that has some: name it
            continue
        if not world_mod.checked(wid):
            print(f"world {wid}: not checked; no tasks planned")
            continue
        ev = json.loads((config.worlds_dir() / wid / "evidence.json").read_text())
        by_rule = {c["rule"]: c for c in w["conventions"]}
        cands = []
        for kind in ev["kinds"]:
            mine = [by_rule[r] for r in kind["conventions"]]
            for fn in sorted({f for c in mine for f in c["functions"]}):
                need = [c for c in mine if fn in c["functions"]]
                if lo <= len(need) <= hi:
                    cands.append(({"kind": kind["name"], "is": kind["is"], "function": fn, "tools": cat.get(fn, {}).get("tools", [])}, need))
        if not cands:
            print(f"world {wid}: no piece of work needs between {lo} and {hi} conventions; no tasks planned")
            continue
        order, used = [], collections.Counter(tuple((x["kind"], x["function"]) for x in s["work"]) for s in have)
        while len(order) < a.per_world:                # every candidate once before any twice
            order += rng.sample(cands, len(cands))
        for i, (work, need) in enumerate(order[:a.per_world], 1 + len(have)):
            works, convs = [work], list(need)
            other = [c for c in cands if c[0]["kind"] != work["kind"]]
            if other and rng.random() < a.compound:
                w2, n2 = rng.choice(other)
                works.append(w2); convs += [c for c in n2 if c not in convs]
            key = tuple((x["kind"], x["function"]) for x in works)
            used[key] += 1
            tid = f"{wid}-t{i}"
            spec = dict(id=tid, world=wid, team=w["team"], work=works,
                        variant=used[key], hint="as_usual" if rng.random() < a.hint_rate else "none", k=len(convs), conventions=convs)
            (config.tasks_dir() / tid).mkdir(parents=True)
            (config.tasks_dir() / tid / "spec.json").write_text(json.dumps(spec, indent=1) + "\n")
            print(f"task {tid}: " + " + ".join(f"{x['function']} on {x['kind']!r}" for x in works) + f" (case {used[key]}) k={len(convs)} hint={spec['hint']}: {', '.join(c['rule'] for c in convs)}")
    meta(dict(command="tasks", commit=commit(), arguments=vars(a)))


def status():
    from . import world as world_mod
    done, specs = existing()
    m = meta()
    print(f"run {config.run_name()} ({config.run_dir()}): rule set {m['rules']}, {len(done)} worlds, {len(specs)} task specs\n")
    for w in done:
        wdir = config.worlds_dir() / w["id"]
        state = "checked" if world_mod.checked(w["id"]) else ("written, not checked" if (wdir / "patch.py").exists() else "spec only")
        if (wdir / "reject.json").exists():
            state = "rejected by its writer: " + json.loads((wdir / "reject.json").read_text()).get("reason", "")[:90]
        print(f"world {w['id']} ({w['team']}, {len(w['conventions'])} conventions): {state}")
    print()
    counts = collections.Counter()
    for s in specs:
        tdir = config.tasks_dir() / s["id"]
        state = "spec only"
        if (tdir / "reject.json").exists():
            state = "rejected by its writer: " + json.loads((tdir / "reject.json").read_text()).get("reason", "")[:90]
        elif (tdir / "accept.json").exists():
            state = "ACCEPTED" if json.loads((tdir / "accept.json").read_text()).get("accepted") else "not accepted"
        elif (tdir / "verify.py").exists():
            state = "written, not checked"
        counts[state.split(":")[0]] += 1
        print(f"task {s['id']}: " + " + ".join(f"{x['function']} on {x['kind']!r}" for x in s["work"]) + f" k={s['k']} [{', '.join(c['rule'] for c in s['conventions'])}] {state}")
    print("\n" + ", ".join(f"{v} {k}" for k, v in counts.items()))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("start"); st.add_argument("--run", required=True); st.add_argument("--rules", required=True)
    w = sub.add_parser("worlds"); w.add_argument("--n", type=int, default=1); w.add_argument("--conventions", default="2-5")
    w.add_argument("--areas"); w.add_argument("--kinds"); w.add_argument("--only"); w.add_argument("--teams")
    w.add_argument("--cohesion", type=float, default=0.6); w.add_argument("--seed", type=int, default=0)
    t = sub.add_parser("tasks"); t.add_argument("--per-world", type=int, default=3); t.add_argument("--world"); t.add_argument("--k", default="1-4")
    t.add_argument("--compound", type=float, default=0.2); t.add_argument("--hint-rate", type=float, default=0.5); t.add_argument("--seed", type=int, default=0)
    sub.add_parser("status")
    a = p.parse_args()
    {"start": lambda: start(a.run, a.rules), "worlds": lambda: worlds(a), "tasks": lambda: tasks(a), "status": status}[a.cmd]()


if __name__ == "__main__":
    main()
