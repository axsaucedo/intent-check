"""Tries the problems of INTENT-REPORT.md on jrpcx itself.

git clone https://github.com/axsaucedo/jrpcx && git -C jrpcx checkout a0f31af
uv run --no-project --with ./jrpcx python try.py
"""
import http.server
import json
import logging
import threading
import time
from dataclasses import dataclass
from decimal import Decimal

import jrpcx


class Server(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        got = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        status, reply = answer(got, self.headers)
        body = json.dumps(reply).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def answer(got, headers):
    if isinstance(got, list):
        # In another order than asked, which JSON-RPC allows, and without the last one, which it does not.
        return 200, [{"jsonrpc": "2.0", "id": m["id"], "result": m["method"]} for m in reversed(got[:2])]
    ok = {"jsonrpc": "2.0", "id": got.get("id")}
    match got["method"]:
        case "slow":
            time.sleep(2)
        case "wrong_id":
            ok["id"] = 99
        case "empty":
            return 200, ok
        case "bad_error":
            return 200, ok | {"error": {}}
        case "error_400":
            return 400, ok | {"error": {"code": -32602, "message": "name is missing"}}
        case "error_lines":
            return 200, ok | {"error": {"code": -32000, "message": "no\nINFO a line of the server's own"}}
        case "who":
            return 200, ok | {"result": headers["Authorization"]}
        case "tool":
            return 200, ok | {"result": {"content": "found", "is_error": False}}
    return 200, ok | {"result": "done"}


def show(what, call):
    start = time.time()
    try:
        got = repr(call())
    except Exception as e:
        got = f"{type(e).__name__}: {e}"
    print(f"{what}\n    {got}, after {time.time() - start:.1f} s")


@dataclass
class ToolResult:
    content: str
    is_error: bool = False


class Encoder(json.JSONEncoder):
    def default(self, o):
        return str(o)


def batch(client, *params):
    with client.batch() as b:
        b.first(*params)
        b.second()
        b.third()
    return b.results


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}"
logging.basicConfig(level=logging.DEBUG, format="    log: %(message)s")
for noisy in ("httpx", "httpcore"):
    logging.getLogger(noisy).setLevel(logging.WARNING)
log = logging.getLogger("example")

c = jrpcx.Client(url)
show("1. A reply with another call's id", lambda: c.call("wrong_id"))
show("1. A reply with neither result nor error", lambda: c.call("empty"))
show("1. An error without a code", lambda: c.call("bad_error"))
show("1. A batch of three calls, two answered, in another order", lambda: batch(c).values())
show("2. An error of the server with HTTP status 400", lambda: c.call("error_400"))
show("3. The README's configuration: what arrives of 'Bearer token'",
     lambda: jrpcx.Client(url, headers={"Authorization": "Bearer token"}, auth=("user", "pass")).call("who"))
show("4. timeout=0.5 on a call that takes 2 s", lambda: c.call("slow", timeout=0.5))
show("5. result_type=ToolResult, then .content", lambda: c.call("tool", {}, result_type=ToolResult).content)
show("6. A Decimal in a batch, with an encoder for it", lambda: batch(jrpcx.Client(url, json_encoder=Encoder), Decimal("1.5")))
show("7. An error message with a line break, logged",
     lambda: jrpcx.Client(url, event_hooks={"response": [jrpcx.log_response(log)]}).call("error_lines"))
show("7. A password in a call, logged",
     lambda: jrpcx.Client(url, event_hooks={"request": [jrpcx.log_request(log)]}).call("login", {"password": "hunter2"}))
show("10. The first call of the README", lambda: c.call("tools/call", name="search", arguments={"query": "hello"}))
show("10. The README's notification", lambda: c.notify.log_event("user_login", user_id=42))
show("10. The README's encoder function", lambda: jrpcx.Client(url, json_encoder=lambda o: str(o)).call("add", [1, 2]))
show('10. by_id("1")', lambda: batch(c).by_id("1"))
show("10. jrpcx.BatchResults", lambda: jrpcx.BatchResults)
