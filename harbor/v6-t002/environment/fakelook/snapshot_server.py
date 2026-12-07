"""Gives the grader the database as it was at the start and as it is now. Needs the token."""
import http.server, os, sqlite3, tempfile

TOKEN = os.environ["SNAPSHOT_TOKEN"]
DATA = "/alloc/data"


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Authorization") != "Bearer " + TOKEN:
            self.send_error(403)
            return
        name = {"/before": "baseline.sqlite", "/after": "current.sqlite"}.get(self.path)
        if not name or not os.path.exists(os.path.join(DATA, name)):
            self.send_error(404)
            return
        with tempfile.NamedTemporaryFile(suffix=".sqlite") as tmp:
            src = sqlite3.connect("file:" + os.path.join(DATA, name) + "?mode=ro", uri=True)
            dst = sqlite3.connect(tmp.name)
            src.backup(dst)                      # a consistent copy, also while the application writes
            dst.close(); src.close()
            size = os.path.getsize(tmp.name)
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(size))
            self.end_headers()
            with open(tmp.name, "rb") as f:
                while chunk := f.read(1 << 20):
                    self.wfile.write(chunk)

    def log_message(self, *args):
        pass


http.server.ThreadingHTTPServer(("0.0.0.0", 8099), Handler).serve_forever()
