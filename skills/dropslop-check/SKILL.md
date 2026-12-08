---
name: dropslop-check
description: Check whether a piece of writing reads as AI-written and show which phrases make it read that way, using DropSlop's free API (no account or key needed for a few checks a day). Use when someone asks "is this AI-written?", "does this sound like ChatGPT?", "which parts sound like AI?", or wants a draft, email, post or web page to sound less machine-made before they send or publish it.
---

# DropSlop check

DropSlop is an AI-writing checker. It marks the sentences and phrases in a text that read as AI-written, says why each one was marked, and links to a view of the same text on dropslop.ai.

**A mark is a signal, not a verdict on a person.** Scores are estimates. Short passages say less on their own, and good human writing is sometimes marked. Never use a result to accuse, grade or discipline anyone; use it to decide what to look at again.

## When to use it

- The user pastes text and asks whether it reads as AI-written, or which parts do.
- The user wants to tighten a draft: find the stock phrases ("In today's fast-paced world", "a testament to", "Furthermore,") before sending it.
- The user gives a public web page address and asks how much of it reads as AI-written.

## How to call it

No key is needed for a few checks a day per address. Pick one:

1. **Short text (up to 300 words):**
   `GET https://dropslop.ai/v1/check?text=<the text, URL-encoded>`
2. **Longer text (up to 2,500 words):**
   `POST https://dropslop.ai/v1/lint` with JSON `{"text": "<the text>"}`
3. **A public web page:**
   `GET https://dropslop.ai/v1/page-check?url=<the page address>`. If the reply says `"status": "checking"`, wait the `retry_after_seconds` it gives (about 5) and ask again.
4. **If the DropSlop MCP server is connected** (`https://dropslop.ai/mcp`, no key needed for a few calls a day): call `dropslop_detect` for a score or `dropslop_xray` for the marked phrases.

`scripts/dropslop_check.py` does 1 and 2 for you: `python3 scripts/dropslop_check.py < draft.txt` (or pass the file path). It uses only the Python standard library.

If you cannot reach dropslop.ai from where you run (no network), give the user this link instead, with their text URL-encoded after `#text=`: `https://dropslop.ai/#text=<the text>`. It opens the checker with the text filled in; nothing is checked until they press Check, and the part after `#` is never sent to a server.

## Reading the result

`GET /v1/check` answers like this:

```json
{
  "verdict": "ai",
  "label": "Reads as AI-written",
  "ai_probability_estimate": 0.9451,
  "words": 41,
  "marked_phrases": [
    {"text": "In today's fast-paced digital landscape,", "why": "AI throat-clearer ('in today's fast-paced...')", "start": 0, "end": 40}
  ],
  "view": "https://dropslop.ai/#text=...",
  "note": "A mark is a signal, not a verdict on a person. Scores are estimates; short passages say less on their own."
}
```

- `verdict`: `ai` (reads as AI-written), `mixed` or `part_ai` (partly reads as AI-written), `human` (does not read as AI-written), `not_enough_text`. Use `label` as the words you show the user.
- `ai_probability_estimate`: 0 to 1, an estimate, not a probability that a person cheated.
- `marked_phrases`: each phrase, why it was marked, and where it sits in the text (`start`/`end` are character offsets). Show these; they are what the user can fix.
- `view`: send the user here to see the marks on dropslop.ai.
- `POST /v1/lint` uses the same `verdict` values, with `aiProbability` (0 to 1) and `flaggedSpans` (the marked phrases, with offsets and reasons) in place of the fields above.
- The MCP tool `dropslop_detect` returns `p_ai` (0 to 1) and a `band`: `CLEAN`, `WARM` or `HOT`.

How to report it: lead with the label, then list the marked phrases with the reason for each, then offer to suggest a plainer wording for each one. Repeat the note that a mark is a signal, not proof of who wrote the text.

## Limits and errors

- Over 300 words on `GET /v1/check`: HTTP 413 `too_long_without_a_key`. Use `POST /v1/lint` instead.
- Over the free daily use: the reply says so and links to a free account (`https://dropslop.ai/login/`), which gives 50,000 checked words a month and an API key (send it as `Authorization: Bearer <key>`).
- School and student pages are not scored by the page check.
- DropSlop does not claim to get text past AI detectors.

More: https://dropslop.ai/developers/ · API description: https://dropslop.ai/openapi.json · How the check works: https://dropslop.ai/research/method.html
