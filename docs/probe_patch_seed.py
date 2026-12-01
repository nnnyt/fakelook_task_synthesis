"""Feasibility probe: write precedents straight into a copy of seed.db (no MCP)."""
import shutil, sqlite3, sys
src, dst = sys.argv[1], sys.argv[2]
shutil.copyfile(src, dst)
db = sqlite3.connect(dst)
db.row_factory = sqlite3.Row

def clone(table, row_id, **over):
    row = dict(db.execute(f"select * from {table} where id=?", (row_id,)).fetchone())
    row.pop("id"); row.update(over)
    cols = ",".join(f"`{c}`" for c in row)
    cur = db.execute(f"insert into {table} ({cols}) values ({','.join('?'*len(row))})", list(row.values()))
    return cur.lastrowid

# 1. a back-dated email in user 24's inbox
mid = clone("messages", 4011, subject="[PROBE] Atlas weekly notes - Sept",
            receivedDateTime="2025-09-20T15:00:00Z", sentDateTime="2025-09-20T14:59:50Z",
            createdDateTime="2025-09-20T14:59:50Z", lastModifiedDateTime="2025-09-20T15:00:00Z",
            from_address="ops.probe@cultivacore.com", sender_address="ops.probe@cultivacore.com",
            body_content="<p>PROBE body: Atlas sync starts five past as usual.</p>", bodyPreview="PROBE body",
            internetMessageId="<probe-1@cultivacore.com>", conversationId=990000001, isRead=0)
db.execute("insert into email_folders (userId,emailId,folderId,isRead) values (24,?,169,0)", (mid,))

# 2. rewrite an existing series: +5 min start, no RSVP
n = db.execute("""update calendar_events set
   startDateTime=replace(startDateTime,':30:00',':35:00'), endDateTime=replace(endDateTime,':00:00',':05:00'),
   responseRequested=0, reminderMinutes=30 where title='Engineering Sync'""").rowcount

# 3. a new past event cloned from an existing one
src_ev = db.execute("select id from calendar_events where title='Engineering Sync' limit 1").fetchone()[0]
eid = clone("calendar_events", src_ev, title="PROBE Atlas sync", startDateTime="2025-09-18T14:05:00Z",
            endDateTime="2025-09-18T14:30:00Z", changeKey="probe")
db.commit()
print("message", mid, "| series rows rewritten", n, "| event", eid)
print(db.execute("pragma integrity_check").fetchone()[0], db.execute("pragma foreign_key_check").fetchall()[:3])
