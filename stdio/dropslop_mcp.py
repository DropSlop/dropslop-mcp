#!/usr/bin/env python3
"""DropSlop MCP, stdio edition.

A small, dependency-free bridge: speaks MCP over stdio (newline-delimited JSON-RPC)
and forwards each message to the hosted DropSlop server (streamable HTTP).
Use it with clients that only launch local stdio servers.

    python3 dropslop_mcp.py            # or: docker run -i --rm dropslop-mcp

Env: DROPSLOP_MCP_URL (default https://dropslop.ai/mcp), DROPSLOP_API_KEY (optional).
MIT licence.
"""
import json, os, sys, urllib.request, urllib.error

URL = os.environ.get("DROPSLOP_MCP_URL", "https://dropslop.ai/mcp")
KEY = os.environ.get("DROPSLOP_API_KEY", "")
UA = "dropslop-mcp-stdio/1.0"
session = None


def out(msg):
    sys.stdout.write(json.dumps(msg, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def parse(body, ctype):
    if "text/event-stream" in ctype:
        msgs = []
        for line in body.splitlines():
            if line.startswith("data:"):
                d = line[5:].strip()
                if d:
                    msgs.append(json.loads(d))
        return msgs
    body = body.strip()
    if not body:
        return []
    d = json.loads(body)
    return d if isinstance(d, list) else [d]


def forward(msg):
    global session
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": UA}
    if session:
        h["Mcp-Session-Id"] = session
    if KEY:
        h["Authorization"] = "Bearer " + KEY
    req = urllib.request.Request(URL, data=json.dumps(msg).encode(), headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            session = r.headers.get("Mcp-Session-Id") or session
            return parse(r.read().decode("utf-8", "replace"), r.headers.get("Content-Type", ""))
    except urllib.error.HTTPError as e:
        try:
            got = parse(e.read().decode("utf-8", "replace"), e.headers.get("Content-Type", ""))
            if got:
                return got
        except Exception:
            pass
        err = f"DropSlop server returned HTTP {e.code}"
    except Exception as e:
        err = f"Could not reach DropSlop server: {e.__class__.__name__}"
    if "id" in msg:
        return [{"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32603, "message": err}}]
    return []


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            out({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        for m in (msg if isinstance(msg, list) else [msg]):
            for resp in forward(m):
                out(resp)


if __name__ == "__main__":
    main()
