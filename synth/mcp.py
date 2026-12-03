"""Call the tools of a running instance, the same tools the solving agent gets.

    python3 -m synth.mcp tools --name <instance> [--area <area>] [--grep <text>]
    python3 -m synth.mcp show  --name <instance> <tool>            # full description and parameters
    python3 -m synth.mcp call  --name <instance> <tool> '<json arguments>' [--diff] [--max <chars>]

`call --diff` also prints which database rows the call inserted, updated or deleted.
Every call is appended to <work>/<instance>/calls.jsonl.
"""
import argparse, json, re, sqlite3, sys, time, urllib.error, urllib.request
from . import config, dbdiff, env


class Client:
    def __init__(self, url):
        self.url, self.seq = url, 0
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        for attempt in range(15):
            try:
                self.rpc("initialize", dict(protocolVersion="2025-03-26", capabilities={}, clientInfo={"name": "author", "version": "1"}))
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if attempt == 14:
                    raise
                time.sleep(2)
        self.rpc("notifications/initialized", {}, notify=True)

    def rpc(self, method, params, notify=False):
        self.seq += 1
        body = dict(jsonrpc="2.0", method=method, params=params)
        if not notify:
            body["id"] = self.seq
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(), headers=self.headers)
        with self.opener.open(req, timeout=120) as res:
            if res.headers.get("Mcp-Session-Id"):
                self.headers["Mcp-Session-Id"] = res.headers["Mcp-Session-Id"]
            raw = res.read().decode()
        if notify:
            return None
        try:
            reply = json.loads(raw)
        except ValueError:
            reply = json.loads([line[5:] for line in raw.splitlines() if line.startswith("data:")][-1])
        if "error" in reply:
            raise ValueError(reply["error"])
        return reply["result"]

    def tools(self):
        return self.rpc("tools/list", {})["tools"]

    def call(self, tool, arguments):
        """Returns (ok, text). A tool error is a result, not an exception."""
        try:
            result = self.rpc("tools/call", dict(name=tool, arguments=arguments))
        except ValueError as e:
            return False, f"protocol error: {e}"
        text = "\n".join(c.get("text", "") for c in result.get("content", []))
        ok = not result.get("isError") and not text.lower().startswith("error")
        return ok, text


def areas():
    path = config.REPO / "envs" / "fakelook" / "areas.json"
    return json.loads(path.read_text())


def area_of(tool, table=None):
    for area, patterns in (table or areas()).items():
        if any(re.search(p, tool) for p in patterns):
            return area
    return "other"


def backup(src, dst):
    a = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    b = sqlite3.connect(dst)
    a.backup(b)
    b.close(); a.close()


def summary(schema):
    props = schema.get("properties", {})
    req = set(schema.get("required", []))
    parts = []
    for k, v in props.items():
        t = v.get("type") or "/".join(x.get("type", "?") for x in v.get("anyOf", [])) or "?"
        if "enum" in v:
            t = "|".join(map(str, v["enum"]))
        d = f"={json.dumps(v['default'])}" if "default" in v else ""
        parts.append(f"{k}{'' if k in req else '?'}:{t}{d}")
    return ", ".join(parts)


def items_of(text):
    """The list of items in a tool result, or None. A result is a JSON list, an object that wraps
    one list, or one item. A result that was cut off is repaired up to its last complete item."""
    try:
        data = json.loads(text)
    except ValueError:
        # A result that was cut off: keep everything up to the last complete item of its list,
        # whether the list is the whole result or sits inside a wrapper object.
        data = None
        for mark in ("\n  },", "\n    },", "},{", "}, {"):      # the end of an item, at the depth of the list
            cut = text.rfind(mark)
            if cut < 0:
                continue
            head = text[:cut + text[cut:].index("}") + 1]
            for tail in ("]", "]}", "]}}"):
                try:
                    data = json.loads(head + tail)
                    break
                except ValueError:
                    pass
            if data is not None:
                break
        if data is None:
            return None
    if isinstance(data, dict):          # one item (it has an id), or a wrapper object around the list
        lists = [v for v in data.values() if isinstance(v, list) and v and isinstance(v[0], dict)]
        data = lists[0] if "id" not in data and len(lists) == 1 else [data]
    return data if isinstance(data, list) else None


def count_items(text):
    items = items_of(text)
    return f", {len(items)} items" if items is not None and len(items) != 1 else ""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tools"); t.add_argument("--name", required=True); t.add_argument("--area"); t.add_argument("--grep")
    s = sub.add_parser("show"); s.add_argument("--name", required=True); s.add_argument("tool")
    c = sub.add_parser("call"); c.add_argument("--name", required=True); c.add_argument("tool"); c.add_argument("arguments", nargs="?", default="{}")
    c.add_argument("--diff", action="store_true"); c.add_argument("--max", type=int, default=4000)
    a = p.parse_args()
    meta = env.info(a.name)
    client = Client(meta["mcp_url"])
    if a.cmd == "tools":
        for tool in client.tools():
            area = area_of(tool["name"])
            if a.area and area != a.area or a.grep and a.grep not in tool["name"]:
                continue
            print(f"[{area}] {tool['name']}({summary(tool.get('inputSchema', {}))})")
        return
    if a.cmd == "show":
        tool = next((x for x in client.tools() if x["name"] == a.tool), None)
        print(json.dumps(tool, indent=1, ensure_ascii=False) if tool else f"No tool named {a.tool}")
        return
    try:
        arguments = json.loads(a.arguments)
    except ValueError as e:
        raise SystemExit(f"The arguments are not valid JSON: {e}")
    home = config.WORK / a.name
    if a.diff:
        backup(meta["db"], home / "before.sqlite")
    ok, text = client.call(a.tool, arguments)
    changes = None
    if a.diff:
        time.sleep(0.3)
        backup(meta["db"], home / "after.sqlite")
        changes = dbdiff.diff(home / "before.sqlite", home / "after.sqlite")
    with open(home / "calls.jsonl", "a") as f:
        f.write(json.dumps(dict(time=time.time(), tool=a.tool, arguments=arguments, ok=ok, result=text[:20000], changes=changes), ensure_ascii=False) + "\n")
    print(("OK" if ok else "TOOL ERROR") + f" [{len(text):,} characters{count_items(text)}]")
    print(text if len(text) <= a.max else text[:a.max] + f"\n… [{len(text) - a.max} more characters; pass --max {len(text)} to see all]")
    if a.diff:
        print(dbdiff.render(changes))


if __name__ == "__main__":
    main()
