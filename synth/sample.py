"""Stage 3. Sample task specs from a rule set.

    python3 -m synth.sample start --run <name> --rules <set>      # a new run folder, made the current one
    python3 -m synth.sample tasks --n 10 [--k 1-3] [--areas calendar,mail] [--kinds value,process]
                                  [--only <rule>,<rule>] [--teams Sales,Product] [--cohesion 0.8]
                                  [--hint-rate 1.0] [--seed 0]
    python3 -m synth.sample status
    python3 -m synth.sample pending [--tasks t001-t050]           # the next step of every unfinished task, as JSON
    python3 -m synth.sample clear   [--tasks t001-t050]           # take the files of interrupted writers out of the run folder

Everything is drawn at random; the options only narrow what is drawn from.

A **task spec** is a team and k conventions. k is drawn from --k. The task that is
written from the spec gets its own world: a history that shows exactly these k
conventions, and a request whose work needs every one of them. So k is known before
anything is written, and no convention of the world is left out of the grading.

Each convention is a rule, drawn from the rules that pass --areas, --kinds and --only,
with one of its scopes and one of its values. The first rule is drawn from those that
this run used least, so that a run covers the rule set evenly. The team is then drawn
from the teams of the base database that this rule can have, and the other rules from
those that the team can use. Two rules that decide the same thing are
never in one spec. With probability --cohesion a further rule is drawn from those that
share a function with a rule already chosen (the conventions can then meet on one item),
or, when there is none, from the same area; otherwise from all rules, and the task is
then several pieces of work in one request.

With probability --hint-rate the request may say that there is a usual way ("as usual");
it never says what the usual way is.

Nothing existing is overwritten.
"""
import argparse, collections, hashlib, json, random, shutil, sqlite3, subprocess, sys
from . import config, rules as rules_mod


def span(text):
    lo, _, hi = text.partition("-")
    return int(lo), int(hi or lo)


def existing():
    return [json.loads(p.read_text()) for p in sorted(config.tasks_dir().glob("*/spec.json"))]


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
    (d / "tasks").mkdir(parents=True)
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


def tasks(a):
    rng = random.Random(a.seed)
    m = meta()
    rules = rules_mod.load(m["rules"])
    lo, hi = span(a.k)
    areas, kinds, only = (set(x.split(",")) if x else None for x in (a.areas, a.kinds, a.only))
    pool = [r for r in rules.values() if (not areas or r["area"] in areas) and (not kinds or r["kind"] in kinds) and (not only or r["id"] in only)]
    if not pool:
        raise SystemExit("no rule passes --areas, --kinds and --only")
    teams = a.teams.split(",") if a.teams else teams_of_base()
    specs = existing()
    used = collections.Counter(c["rule"] for s in specs for c in s["conventions"])
    number = 1 + max([int(s["id"][1:]) for s in specs] or [0])
    for _ in range(a.n):
        # The first rule: among those this run used least. Then a team that this rule can have
        # (some rules hold only for teams whose data the account reaches), and the other rules
        # from those the team can use.
        usable = [r for r in pool if set(r.get("teams", teams)) & set(teams)]
        least = min(used[r["id"]] for r in usable)
        first = rng.choice([r for r in usable if used[r["id"]] == least])
        team = rng.choice(sorted(set(first.get("teams", teams)) & set(teams)))
        mine = [r for r in pool if team in r.get("teams", [team])]
        chosen, taken = [], set()
        for _ in range(rng.randint(lo, hi)):
            free = [r for r in mine if r not in chosen and not rules_mod.slots(r) & taken]
            if not free:
                break
            if not chosen:
                free = [first]
            near = ([r for r in free if any(set(r["functions"]) & set(c["functions"]) for c in chosen)]
                    or [r for r in free if any(r["area"] == c["area"] for c in chosen)])
            r = rng.choice(near if near and rng.random() < a.cohesion else free)
            chosen.append(r); taken |= rules_mod.slots(r)
        convs = []
        for r in chosen:
            scope = rng.choice(sorted(r["scopes"]))
            value = rng.choice([v for v in r["values"] if scope in v.get("scopes", r["scopes"])])
            convs.append(convention(r, value, scope, team))
            used[r["id"]] += 1
        tid = f"t{number:03d}"
        spec = dict(id=tid, team=team, rules=m["rules"], k=len(convs), hint="as_usual" if rng.random() < a.hint_rate else "none", conventions=convs)
        (config.tasks_dir() / tid).mkdir(parents=True)
        (config.tasks_dir() / tid / "spec.json").write_text(json.dumps(spec, indent=1) + "\n")
        number += 1
        print(f"task {tid} ({team}) k={spec['k']} hint={spec['hint']}: " + ", ".join(f"{c['rule']}={c['value']}[{c['kind']}, {c['scope']}]" for c in convs))
    meta(dict(command="tasks", commit=commit(), arguments=vars(a)))


def state_of(tid):
    tdir = config.tasks_dir() / tid

    def read(name):
        try:
            return json.loads((tdir / name).read_text())
        except (OSError, ValueError):
            return None
    if read("reject.json"):
        return "rejected by its writer: " + read("reject.json").get("reason", "")[:90]
    from . import accept as accept_mod
    recorded = (read("accept.json") or {}).get("accepted")
    accepted, why = accept_mod.standing(tid)
    if recorded and not accepted:
        return "written, not accepted: " + why[:60]
    accepted = accepted if accepted else recorded
    if accepted and read("review.json"):
        v = read("review.json").get("verdict")
        return "ACCEPTED and reviewed: keep" if v == "keep" else "rejected in review: " + str(read("review.json").get("reason", ""))[:90]
    if accepted:
        return "ACCEPTED, tried, not reviewed" if list(tdir.glob("trials/*.json")) else "ACCEPTED, not tried"
    if accepted is False:
        return "not accepted"
    if (tdir / "verify.py").exists():
        return "written, not accepted"
    return "being written" if (tdir / "patch.py").exists() else "spec only"


def unfinished():
    """[(task, step, leftovers)] for every task that is not finished. A task is finished when its
    writer rejected the spec (reject.json), or it is accepted and has a review. Otherwise its next step is
      write    it is not accepted (no acceptance run, a failed one, or a file changed since);
      try      it is accepted and no attempt is recorded;
      review   an attempt is recorded.
    `leftovers`: a task whose step is `write` has files of an earlier writer that was interrupted."""
    from . import accept as accept_mod
    out = []
    for s in existing():
        tdir = config.tasks_dir() / s["id"]
        accepted = accept_mod.standing(s["id"])[0]
        if (tdir / "reject.json").exists() or (accepted and (tdir / "review.json").exists()):
            continue
        if not accepted:
            out.append((s["id"], "write", [p for p in tdir.iterdir() if p.name != "spec.json"]))
        else:
            out.append((s["id"], "review" if list(tdir.glob("trials/*.json")) else "try", []))
    return out


def within(task, span_text):
    lo, _, hi = (span_text or "").partition("-")
    return not span_text or lo <= task <= (hi or lo)


def pending(a):
    """Prints the next step of every unfinished task as JSON: [{"task", "step"}]. A batch runner
    starts from this, so a run can stop anywhere and go on."""
    print(json.dumps([dict(task=t, step=step) for t, step, _ in unfinished() if within(t, a.tasks)]))


def clear(a):
    """Takes the files of interrupted writers out of the run folder, so that the task is written
    again from its spec by a fresh agent and not repaired."""
    for t, step, left in unfinished():
        if left and within(t, a.tasks):
            dst = config.WORK / "_unfinished" / config.run_name() / t
            n = 1
            while (dst.parent / f"{t}-{n}").exists():
                n += 1
            dst = dst.parent / f"{t}-{n}"
            dst.mkdir(parents=True)
            for p in left:
                shutil.move(str(p), str(dst / p.name))
            print(f"{t}: {len(left)} files of an unfinished attempt moved to {dst}")


def status():
    specs = existing()
    m = meta()
    print(f"run {config.run_name()} ({config.run_dir()}): rule set {m['rules']}, {len(specs)} task specs\n")
    counts = collections.Counter()
    for s in specs:
        state = state_of(s["id"])
        counts[state.split(":")[0]] += 1
        print(f"task {s['id']} ({s['team']}) k={s['k']} hint={s['hint']} [{', '.join(c['rule'] for c in s['conventions'])}] {state}")
    print("\n" + ", ".join(f"{v} {k}" for k, v in counts.items()))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("start"); st.add_argument("--run", required=True); st.add_argument("--rules", required=True)
    t = sub.add_parser("tasks"); t.add_argument("--n", type=int, default=1); t.add_argument("--k", default="1-3")
    t.add_argument("--areas"); t.add_argument("--kinds"); t.add_argument("--only"); t.add_argument("--teams")
    t.add_argument("--cohesion", type=float, default=0.8); t.add_argument("--hint-rate", type=float, default=1.0); t.add_argument("--seed", type=int, default=0)
    sub.add_parser("status")
    for name in ("pending", "clear"):
        x = sub.add_parser(name); x.add_argument("--tasks", help="only these, for example t001-t050")
    a = p.parse_args()
    {"start": lambda: start(a.run, a.rules), "tasks": lambda: tasks(a), "status": status, "pending": lambda: pending(a), "clear": lambda: clear(a)}[a.cmd]()


if __name__ == "__main__":
    main()
