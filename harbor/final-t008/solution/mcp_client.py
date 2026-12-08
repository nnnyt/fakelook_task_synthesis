"""A small MCP client over HTTP (standard library only)."""
import json, time, urllib.error, urllib.request


class Client:
    def __init__(self, url):
        self.url, self.seq = url, 0
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        for attempt in range(30):
            try:
                self.rpc("initialize", dict(protocolVersion="2025-03-26", capabilities={}, clientInfo={"name": "oracle", "version": "1"}))
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if attempt == 29:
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

    def call(self, tool, arguments):
        result = self.rpc("tools/call", dict(name=tool, arguments=arguments))
        text = "\n".join(c.get("text", "") for c in result.get("content", []))
        return (not result.get("isError") and not text.lower().startswith("error")), text
