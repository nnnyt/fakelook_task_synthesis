"""Row-level difference between two SQLite snapshots of the same schema.

    python3 -m synth.dbdiff <before.sqlite> <after.sqlite>
"""
import json, sqlite3, sys

SKIP = {"sqlite_sequence", "search_history", "login_activities"}


def diff(before, after, max_rows=20):
    db = sqlite3.connect(f"file:{after}?mode=ro", uri=True)
    db.execute("attach database ? as b", (f"file:{before}?mode=ro",))
    out = []
    tables = [r[0] for r in db.execute("select name from main.sqlite_master where type='table' and name not like 'sqlite_%'")]
    for t in tables:
        if t in SKIP or t.startswith("_"):
            continue
        cols = [r[1] for r in db.execute(f'pragma main.table_info("{t}")')]
        pk = [r[1] for r in db.execute(f'pragma main.table_info("{t}")') if r[5]]
        key = pk if pk else ["rowid"]
        on = " and ".join(f'a."{k}" = o."{k}"' for k in key)
        sel = ", ".join(f'a."{c}"' for c in cols)
        keysel = ", ".join(f'a."{k}"' for k in key)
        try:
            for row in db.execute(f'select {sel} from main."{t}" a where not exists (select 1 from b."{t}" o where {on}) limit {max_rows}'):
                out.append(dict(table=t, change="insert", row={c: v for c, v in zip(cols, row) if v is not None}))
            for row in db.execute(f'select {keysel} from b."{t}" a where not exists (select 1 from main."{t}" o where {on}) limit {max_rows}'):
                out.append(dict(table=t, change="delete", key=dict(zip(key, row))))
            other = [c for c in cols if c not in key]
            if other:
                differs = " or ".join(f'a."{c}" is not o."{c}"' for c in other)
                pairs = ", ".join(f'o."{c}", a."{c}"' for c in other)
                for row in db.execute(f'select {keysel}, {pairs} from main."{t}" a join b."{t}" o on {on} where {differs} limit {max_rows}'):
                    k = dict(zip(key, row[:len(key)]))
                    vals = row[len(key):]
                    changed = {c: [vals[2 * i], vals[2 * i + 1]] for i, c in enumerate(other) if vals[2 * i] != vals[2 * i + 1]}
                    out.append(dict(table=t, change="update", key=k, columns=changed))
        except sqlite3.OperationalError as e:          # table only on one side
            out.append(dict(table=t, change="error", error=str(e)))
    return out


def short(value, n=160):
    s = json.dumps(value, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + "…"


def render(changes):
    if not changes:
        return "DB changes: none"
    lines = ["DB changes:"]
    for c in changes:
        if c["change"] == "insert":
            lines.append(f"  + {c['table']}: " + ", ".join(f"{k}={short(v)}" for k, v in c["row"].items()))
        elif c["change"] == "delete":
            lines.append(f"  - {c['table']}: {c['key']}")
        elif c["change"] == "update":
            lines.append(f"  ~ {c['table']} {c['key']}: " + ", ".join(f"{k}: {short(v[0], 70)} -> {short(v[1], 70)}" for k, v in c["columns"].items()))
        else:
            lines.append(f"  ! {c['table']}: {c['error']}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(render(diff(sys.argv[1], sys.argv[2])))
