#!/usr/bin/env python3
"""Check a text with DropSlop's free API (no key needed for a few checks a day) and print what reads as AI-written.

    python3 dropslop_check.py draft.txt
    python3 dropslop_check.py < draft.txt
    DROPSLOP_API_KEY=... python3 dropslop_check.py draft.txt     # optional: a free account's key, for more checks

Up to 300 words goes to GET /v1/check; longer text (up to 2,500 words without a key) to POST /v1/lint.
Standard library only. A mark is a signal, not a verdict on a person.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

SITE = "https://dropslop.ai"
HEADERS = {"User-Agent": "dropslop-check-skill/1.0", "Accept": "application/json"}


def call(text: str) -> dict:
    headers = dict(HEADERS)
    key = os.environ.get("DROPSLOP_API_KEY", "").strip()
    if key:
        headers["Authorization"] = "Bearer " + key
    if len(text.split()) <= 300:
        req = urllib.request.Request(SITE + "/v1/check?" + urllib.parse.urlencode({"text": text}), headers=headers)
    else:
        headers["Content-Type"] = "application/json"
        req = urllib.request.Request(SITE + "/v1/lint", data=json.dumps({"text": text}).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            return {"error": e.code, **json.loads(body)}
        except ValueError:
            return {"error": e.code, "message": body[:500]}


def main() -> int:
    text = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    text = text.strip()
    if not text:
        print("No text given.", file=sys.stderr)
        return 2
    try:
        out = call(text)
    except (urllib.error.URLError, TimeoutError) as e:
        print(f"Could not reach dropslop.ai ({e}). Open this instead and press Check:", file=sys.stderr)
        print(SITE + "/#text=" + urllib.parse.quote(text[:6000]))
        return 1
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if "error" not in out else 1


if __name__ == "__main__":
    sys.exit(main())
