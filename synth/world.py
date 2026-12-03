"""Build a world: the base database plus the precedents that carry a set of conventions.

    python3 -m synth.world build --world <world> [--task <task>] [--out <seed.db>]
    python3 -m synth.world check --world <world> [--keep <instance>]

A world is `worlds/<world>/patch.py` with a function `apply(w)`. `w` is a `World`: it
writes into a copy of the base database, before any instance starts. A task may add its
own `tasks/<task>/setup.py` with the same `apply(w)`; it runs after the world's patch.

`check` builds the world, starts an instance from it and runs the probes of
`worlds/<world>/evidence.json` through the tools the solving agent has.
"""
import argparse, hashlib, importlib.util, json, os, re, shutil, sqlite3, sys, time
from datetime import datetime, timedelta
from . import config, env, mcp

ME = "deborah.hamilton@cultivacore.com"
ME_ID = 24
NOW = "2025-10-14T00:00:00Z"          # the date inside the application


def iso(value):
    """'2025-09-18 14:05' or '2025-09-18T14:05:00Z' -> '2025-09-18T14:05:00Z'."""
    s = value.strip().replace(" ", "T").rstrip("Z")
    if len(s) == 16:
        s += ":00"
    datetime.strptime(s, "%Y-%m-%dT%H:%M:%S")
    return s + "Z"


def shift(value, minutes=0, days=0):
    d = datetime.strptime(iso(value), "%Y-%m-%dT%H:%M:%SZ") + timedelta(minutes=minutes, days=days)
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


class World:
    """Writes precedents into a database file. Every method checks what it is given and
    raises ValueError with the reason, so a wrong patch fails when it is built."""

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.log = []

    # ---- reading -------------------------------------------------------------
    def q(self, sql, *params):
        """Rows of a query, as dicts."""
        return [dict(r) for r in self.db.execute(sql, params)]

    def columns(self, table):
        cols = [r[1] for r in self.db.execute(f'pragma table_info("{table}")')]
        if not cols:
            raise ValueError(f"no table named {table}")
        return cols

    def person(self, who):
        """A user of the company by mail address or exact name: {id, displayName, email, department, jobTitle}."""
        rows = self.q("select id, displayName, email, department, jobTitle from users where lower(email)=lower(?) or displayName=?", who, who)
        if len(rows) != 1:
            raise ValueError(f"{len(rows)} users match {who!r}; give the mail address of an existing user")
        return rows[0]

    def team(self, name):
        """Members of a team: list of {id, displayName, email, roles}."""
        rows = self.q("select m.userId id, m.displayName, m.email, m.roles from team_members m join teams t on t.id=m.teamId where t.displayName=?", name)
        if not rows:
            raise ValueError(f"no team named {name!r}: " + ", ".join(r["displayName"] for r in self.q("select displayName from teams")))
        return rows

    # ---- writing -------------------------------------------------------------
    def _check_fields(self, table, fields):
        bad = set(fields) - set(self.columns(table))
        if bad:
            raise ValueError(f"{table} has no column {sorted(bad)}; its columns are {self.columns(table)}")

    def rewrite(self, table, where, params=(), **fields):
        """UPDATE rows of an existing table. Returns the number of rows changed; raises when it is 0."""
        self._check_fields(table, fields)
        sets = ", ".join(f'"{k}"=?' for k in fields)
        n = self.db.execute(f'update "{table}" set {sets} where {where}', [*fields.values(), *params]).rowcount
        if n == 0:
            raise ValueError(f"rewrite({table}, {where!r}) matched no row")
        self.log.append(f"rewrite {table} where {where}: {n} rows, {fields}")
        return n

    def run(self, sql, *params):
        """Any other SQL statement (for example an UPDATE that computes the new value). Returns the row count."""
        n = self.db.execute(sql, params).rowcount
        self.log.append(f"run {sql[:120]}: {n} rows")
        return n

    def shift_events(self, where, minutes, params=()):
        """Move the start and the end of the matching events by some minutes. Returns the number of events."""
        rows = self.q(f"select id, startDateTime, endDateTime from calendar_events where {where}", *params)
        if not rows:
            raise ValueError(f"shift_events({where!r}) matched no event")
        for r in rows:
            self.db.execute("update calendar_events set startDateTime=?, endDateTime=? where id=?",
                            (shift(r["startDateTime"], minutes), shift(r["endDateTime"], minutes), r["id"]))
        self.log.append(f"shift_events where {where}: {len(rows)} events by {minutes} min")
        return len(rows)

    def _insert(self, table, row):
        self._check_fields(table, row)
        cols = ", ".join(f'"{c}"' for c in row)
        return self.db.execute(f'insert into "{table}" ({cols}) values ({", ".join("?" * len(row))})', list(row.values())).lastrowid

    def set_attendees(self, event_id, attendees, when=NOW, include_me=True):
        """Replace the attendees of an event. `attendees` are mail addresses of existing users."""
        people = [self.person(a) for a in attendees]
        if include_me and ME not in [p["email"] for p in people]:
            people.insert(0, self.person(ME))
        self.db.execute("delete from calendar_attendees where eventId=?", (event_id,))
        for p in people:
            self._insert("calendar_attendees", dict(eventId=event_id, name=p["displayName"], email=p["email"],
                                                    type="required", status="accepted", responseDateTime=when))

    def add_event(self, title, start, end, attendees=(), organizer=ME, calendar_id=1, include_me=True, **fields):
        """A new calendar event with its attendee rows, as the application would have written it.
        `fields` are columns of calendar_events (showAs, responseRequested, reminderMinutes, importance,
        location, description, categories, isOnlineMeeting ...). With include_me (the default) Deborah
        attends, so the event is in her default listing. Returns the event id."""
        start, end = iso(start), iso(end)
        if end <= start:
            raise ValueError(f"event {title!r} ends before it starts")
        org = self.person(organizer)
        created = shift(start, days=-7)
        row = dict(calendarId=calendar_id, title=title, startDateTime=start, endDateTime=end, isAllDay=0,
                   organizer=json.dumps(dict(name=org["displayName"], address=org["email"])),
                   importance="normal", sensitivity="normal", showAs="busy", isOnlineMeeting=1, reminderMinutes=15,
                   responseRequested=1, allowNewTimeProposals=0, hideAttendees=0, isAllowForwarding=0, isRecurring=0,
                   createdDateTime=created, lastModifiedDateTime=created, changeKey=created)
        if "description" in fields and "bodyHtml" not in fields:
            fields["bodyHtml"] = fields["description"]
        row.update(fields)
        if not self.q("select 1 from calendars where id=?", calendar_id):
            raise ValueError(f"no calendar with id {calendar_id}")
        eid = self._insert("calendar_events", row)
        self.set_attendees(eid, [org["email"], *attendees], when=created, include_me=include_me)
        self.log.append(f"add_event {eid} {title!r} {start}")
        return eid

    def add_calendar(self, name, color="#0078d4", owner=None):
        """A new calendar. owner=None makes it Deborah's own; owner='shared' makes it a shared calendar."""
        cid = self._insert("calendars", dict(name=name, color=color, isDefault=0, canEdit=1, canShare=1, isRemovable=1,
                                             isHidden=0, owner=owner, createdDateTime=NOW, lastModifiedDateTime=NOW))
        self.log.append(f"add_calendar {cid} {name!r}")
        return cid

    def add_mail(self, sender, subject, body, received, to=(ME,), cc=(), folder="Inbox", read=True,
                 importance="normal", conversation=None, categories=()):
        """A mail in one of Deborah's folders (Inbox, Sent Items, Archive ...). `sender`, `to` and `cc` are
        mail addresses; a sender outside the company is allowed. `received` must be before 2025-10-14,
        because the mail tools hide mail that is later than the application's clock. `conversation` is
        the id that an earlier add_mail returned, to put this mail in the same thread. `body` is HTML or
        plain text. Returns the message id; its thread id is in .conversation_of(id)."""
        received = iso(received)
        if received >= NOW:
            raise ValueError(f"mail {subject!r}: received {received} is not before {NOW}; the mail tools would hide it")
        fid = self.q("select id from folders where userId=? and displayName=?", ME_ID, folder)
        if not fid:
            raise ValueError(f"Deborah has no folder {folder!r}: " + ", ".join(r["displayName"] for r in self.q("select displayName from folders where userId=?", ME_ID)))

        def addr(a):
            rows = self.q("select displayName from users where lower(email)=lower(?)", a)
            return dict(emailAddress=dict(name=rows[0]["displayName"] if rows else a.split("@")[0], address=a))
        s = addr(sender)["emailAddress"]
        conv = conversation if conversation is not None else self.q("select max(conversationId)+1 n from messages")[0]["n"]
        html = body if "<" in body else "".join(f"<p>{line}</p>" for line in body.split("\n") if line.strip())
        text = re.sub(r"<[^>]+>", " ", html)
        text = re.sub(r"\s+", " ", text).strip()
        nid = self.q("select max(id)+1 n from messages")[0]["n"]
        mid = self._insert("messages", dict(
            id=nid, odata_etag=f'W/"{nid}"', changeKey=f"ck-{nid}", createdDateTime=received, lastModifiedDateTime=received,
            receivedDateTime=received, sentDateTime=shift(received, minutes=-1), hasAttachments=0,
            isDeliveryReceiptRequested=0, isReadReceiptRequested=0, isRead=int(read), isDraft=0,
            categories=json.dumps(list(categories)), importance=importance, internetMessageId=f"<{nid}@cultivacore.com>",
            subject=subject, bodyPreview=text[:250], parentFolderId=fid[0]["id"], conversationId=conv,
            conversationIndex=received, inferenceClassification="focused", flagStatus="notFlagged",
            body_contentType="html", body_content=html, sender_name=s["name"], sender_address=s["address"],
            from_name=s["name"], from_address=s["address"], toRecipients=json.dumps([addr(a) for a in to]),
            ccRecipients=json.dumps([addr(a) for a in cc]), bccRecipients="[]", replyTo="[]"))
        self._insert("email_folders", dict(userId=ME_ID, emailId=mid, folderId=fid[0]["id"], isRead=int(read)))
        self.log.append(f"add_mail {mid} {subject!r} {received} in {folder}")
        return mid

    def conversation_of(self, message_id):
        return self.q("select conversationId from messages where id=?", message_id)[0]["conversationId"]

    def add_channel_message(self, team, channel, sender, text, when, subject=None):
        """A message in a team channel, from an existing user, at a time before 2025-10-14."""
        when = iso(when)
        ch = self.q("select c.id, c.teamId from channels c join teams t on t.id=c.teamId where t.displayName=? and c.displayName=?", team, channel)
        if not ch:
            raise ValueError(f"team {team!r} has no channel {channel!r}")
        p = self.person(sender)
        mid = self._insert("channel_messages", dict(channelId=ch[0]["id"], teamId=ch[0]["teamId"], createdDateTime=when,
                           lastModifiedDateTime=when, subject=subject, bodyContentType="text", bodyContent=text,
                           fromUserId=p["id"], fromDisplayName=p["displayName"], fromEmail=p["email"], messageType="message", importance="normal"))
        self.log.append(f"add_channel_message {mid} in {team}/{channel}")
        return mid

    def close(self):
        self.db.commit()
        bad = self.db.execute("pragma foreign_key_check").fetchall()
        ok = self.db.execute("pragma integrity_check").fetchone()[0]
        self.db.close()
        if bad or ok != "ok":
            raise ValueError(f"the database is broken after the patch: integrity {ok}, {len(bad)} foreign key violations, first {bad[:3]}")


def load(path):
    spec = importlib.util.spec_from_file_location(f"patch_{hashlib.md5(str(path).encode()).hexdigest()[:8]}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "apply"):
        raise ValueError(f"{path} has no function apply(w)")
    return mod.apply


def build(world, task=None, out=None, quiet=False):
    """Returns the path of the built seed database."""
    patches = [config.worlds_dir() / world / "patch.py"]
    if task and (config.tasks_dir() / task / "setup.py").exists():
        patches.append(config.tasks_dir() / task / "setup.py")
    # A fresh file for every build: several agents build the same world at the same time.
    out = out or config.WORK / "_seeds" / f"{world}{'__' + task if task else ''}-{os.getpid()}.db"
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(config.BASE_WORLD / "seed.db", out)
    w = World(out)
    for p in patches:
        if not p.exists():
            raise SystemExit(f"{p} does not exist")
        try:
            made = load(p)(w)
            if p.name == "setup.py":       # {"name": id} of the items the setup made; solutions say $name
                (p.parent / "setup_ids.json").write_text(json.dumps(made if isinstance(made, dict) else {}, indent=1) + "\n")
        except Exception as e:
            raise SystemExit(f"{p.relative_to(config.REPO)} failed: {type(e).__name__}: {e}")
    log = w.log
    try:
        w.close()
    except ValueError as e:
        raise SystemExit(str(e))
    if not quiet:
        print("\n".join("  " + l for l in log))
        print(f"built: {out}")
    return out


# ---- evidence probes ---------------------------------------------------------
def dig(item, path):
    for part in path.split("."):
        if isinstance(item, list):
            item = [dig(x, part) for x in item]
            continue
        if not isinstance(item, dict) or part not in item:
            return None
        item = item[part]
    return item


def holds(value, expect):
    if "equals" in expect:
        return value == expect["equals"]
    if "regex" in expect:
        return value is not None and re.search(expect["regex"], json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value) is not None
    if "contains" in expect:
        return value is not None and str(expect["contains"]).lower() in json.dumps(value, ensure_ascii=False).lower()
    raise ValueError("expect needs equals, regex or contains")


def probe_calls(probe):
    each = probe.get("each")            # {"argument": "emailId", "values": [...]}: one call per value
    base = probe.get("arguments", {})   # one object, or a list of objects: one call for each
    return [{**base, each["argument"]: v} for v in each["values"]] if each else base if isinstance(base, list) else [base]


def evaluate(probe, items):
    """Applies a probe's `select`, `field` and `expect` to items that some calls returned.
    Returns (chosen, good): the items the probe is about, and those with the expected value."""
    chosen = [i for i in items if all(holds(dig(i, f), {"contains": v}) for f, v in probe.get("select", {}).items())]
    return chosen, [i for i in chosen if holds(dig(i, probe["field"]), probe["expect"])]


def run_probe(client, probe, reads=None):
    """Returns (ok, message). A probe reads items with one or a few tool calls, keeps those that match
    `select`, and wants at least `min` of them, all with the expected value in `field`.
    `reads` collects {call: characters returned}: what an agent has to read to see this evidence."""
    if not probe.get("select"):
        return False, f"{probe.get('tool')}: the probe has no 'select'. It must pick the precedents by what they are (a word of the subject), because the same probe is later applied to whatever a solving agent reads"
    items, cut = [], 0
    for arguments in probe_calls(probe):
        ok, text = client.call(probe["tool"], arguments)
        if not ok:
            return False, f"{probe['tool']} failed: {text[:200]}"
        if reads is not None:
            reads[probe["tool"] + " " + json.dumps(arguments, sort_keys=True)] = len(text)
        if len(text) > config.TOOL_OUTPUT_LIMIT:      # the agent gets the first part only; so does the probe
            cut += 1
            text = text[:config.TOOL_OUTPUT_LIMIT]
        data = mcp.items_of(text)
        if data is None:
            return False, f"{probe['tool']} did not return JSON items: {text[:120]}"
        items += data
    chosen, good = evaluate(probe, items)
    need = probe.get("min", 3)
    label = (f"{probe['tool']} {json.dumps(probe.get('arguments', {}))[:110]} select {probe.get('select', {})}: {len(chosen)} items (min {need}), "
             f"{len(good)} with {probe['field']} as expected" + (f" [{cut} result(s) cut off at {config.TOOL_OUTPUT_LIMIT:,} characters; only the first part counts]" if cut else ""))
    if len(chosen) < need:
        return False, label + f" (need at least {need} items; the tool returned {len(items)} in all)"
    if len(good) != len(chosen):
        bad = [dig(i, probe["field"]) for i in chosen if i not in good][:3]
        return False, label + f"; other values: {bad}"
    return True, label


def precedents_seen(spec, pool):
    """For each convention of a task spec: (precedents, counter-examples) among the items that some
    reading returned. `pool` is {tool: [items]}. A convention's probes of evidence.json say which
    items are its precedents (`select`) and what they must show (`field`, `expect`)."""
    ev = json.loads((config.worlds_dir() / spec["world"] / "evidence.json").read_text())
    by_rule = {c["rule"]: c for c in ev.get("conventions", [])}
    out = {}
    for r in spec["rules"]:
        good_ids, bad = set(), 0
        for probe in by_rule.get(r["rule"], {}).get("probes", []):
            chosen, good = evaluate(probe, pool.get(probe["tool"], []))
            good_ids |= {json.dumps(i.get("id", i), sort_keys=True, default=str) for i in good}
            bad += len(chosen) - len(good)
        out[r["rule"]] = (len(good_ids), bad)
    return out


def span_days(arguments):
    """The length in days of the date range in a call's arguments, or None when it has no range."""
    days = sorted(datetime.strptime(v[:10], "%Y-%m-%d") for v in arguments.values() if isinstance(v, str) and re.match(r"\d{4}-\d{2}-\d{2}", v))
    return (days[-1] - days[0]).days if len(days) >= 2 else None


def ways_problems(rule, probes):
    """A convention must be visible in more than one way of looking, because nobody knows how a
    solving agent will look. With a tool that lists a date range: a short look back and a long one."""
    out = []
    for pr in probes:
        if pr.get("min", 3) < 3:
            out.append(f"{rule}: a probe has min {pr.get('min')}. An agent needs at least 3 precedents in one look to see a convention; when a look shows fewer, put more precedents where that look finds them")
    if len(probes) < 2:
        out.append(f"{rule}: give at least 2 probes: two different ways in which an agent might look for these items")
    spans = [d for p in probes for a in probe_calls(p)[:1] for d in [span_days(a)] if d is not None and not isinstance(p.get("arguments"), list) and not p.get("each")]
    if any(span_days(a) is not None for p in probes for a in probe_calls(p)):
        if not any(d <= 8 for d in spans):
            out.append(f"{rule}: add a probe that is one call for the last week (a range of at most 8 days that ends today)")
        if not any(d >= 50 for d in spans):
            out.append(f"{rule}: add a probe that is one call for the last two months (a range of at least 50 days that ends today). "
                       "Its result is cut off, and the precedents must be in the part that is left")
    return out


def check(world, keep=None):
    wdir = config.worlds_dir() / world
    spec = json.loads((wdir / "world.json").read_text())
    try:
        ev = json.loads((wdir / "evidence.json").read_text())
    except (OSError, ValueError) as e:
        raise SystemExit(f"worlds/{world}/evidence.json: {e}")
    seed = build(world, quiet=True)
    name = keep or f"wcheck-{world}"
    env.down(name, quiet=True)
    env.up(name, seed, quiet=True)
    problems, lines, reads = [], [], {}
    try:
        client = mcp.Client(env.info(name)["mcp_url"])
        by_rule = {c["rule"]: c for c in ev.get("conventions", [])}
        for conv in spec["conventions"]:
            entry = by_rule.get(conv["rule"])
            if not entry or not entry.get("probes"):
                problems.append(f"{conv['rule']}: evidence.json has no probes for it")
                continue
            if conv["scope"] != "company" and not entry.get("contrast"):
                problems.append(f"{conv['rule']}: its scope is {conv['scope']}, so it needs a contrast probe: items of the same kind outside the scope that do it differently")
            if conv.get("condition") and not entry.get("unless"):
                problems.append(f"{conv['rule']}: it is conditional, so it needs an 'unless' probe: items of the same kind in the scope that do not meet the condition and are done the ordinary way")
            problems += ways_problems(conv["rule"], entry.get("probes", []))
            mine = reads[conv["rule"]] = {}
            for kind in ("probes", "contrast", "unless"):
                for probe in entry.get(kind, []):
                    try:
                        ok, msg = run_probe(client, probe, mine if kind == "probes" else None)
                    except (ValueError, KeyError) as e:
                        ok, msg = False, f"bad probe: {e}"
                    lines.append(f"{'ok ' if ok else 'BAD'} {conv['rule']} {kind}: {msg}")
                    if not ok:
                        problems.append(f"{conv['rule']} {kind}: {msg}")
            lines.append(f"    {conv['rule']}: {len(mine)} calls, {sum(mine.values()):,} characters to read")
    finally:
        if not keep:
            env.down(name, quiet=True)
    digest = hashlib.sha256((wdir / "patch.py").read_bytes() + (wdir / "evidence.json").read_bytes()).hexdigest()[:16]
    (wdir / "check.json").write_text(json.dumps(dict(ok=not problems, digest=digest, problems=problems, probes=lines, reads=reads), indent=1))
    print("\n".join(lines))
    if problems:
        print(f"\n{len(problems)} problems:\n" + "\n".join("- " + p for p in problems))
        sys.exit(1)
    print("\nThe world is built and every convention can be read through the tools.")


def checked(world):
    """True when the world's last check passed and its files did not change since."""
    wdir = config.worlds_dir() / world
    try:
        c = json.loads((wdir / "check.json").read_text())
        digest = hashlib.sha256((wdir / "patch.py").read_bytes() + (wdir / "evidence.json").read_bytes()).hexdigest()[:16]
        return c["ok"] and c["digest"] == digest
    except (OSError, ValueError, KeyError):
        return False


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--world", required=True); b.add_argument("--task"); b.add_argument("--out")
    c = sub.add_parser("check"); c.add_argument("--world", required=True); c.add_argument("--keep")
    a = p.parse_args()
    if a.cmd == "build":
        from pathlib import Path
        build(a.world, a.task, Path(a.out) if a.out else None)
    else:
        check(a.world, a.keep)


if __name__ == "__main__":
    main()
