#!/usr/bin/env python3
"""Self-check for BOTKIT.agent.md — run this before committing a runbook edit.

    python tools/check_runbook.py

This repo has no application code and no test suite: the runbook *is* the product,
and it writes every file inline. That means the four ways it has actually broken are
all checkable statically, and this script checks them:

  1. A ```python block that does not compile. The runbook copies those blocks
     straight into the bot, so a syntax error ships.
  2. An error path that is not `ephemeral=True`. The UX Directive's INVARIANT says
     the bot must never broadcast "❌ ..." to a whole channel, and five shipped
     error paths violated it once already.
  3. The README's line-count claims (badge + file index) drifting from the real
     length of BOTKIT.agent.md — they have gone stale more than once.
  4. A cog that is loaded but never written, or written but never loaded.

Stdlib only, no network, no writes. Exit code 0 = clean, 1 = problems found.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNBOOK = os.path.join(ROOT, "BOTKIT.agent.md")
README = os.path.join(ROOT, "README.md")

ERROR_GLYPHS = re.compile(r"[❌⚠]")
SEND_CALL = re.compile(r"(?:send_message|respond|edit)\(([^;]*?)\)\s*(?=\n|$)", re.S)
OPENER = re.compile(r"^```([A-Za-z0-9_+-]*)\s*$")


def parse_fences(text):
    """Every fenced block, as (language, first_line_number, body).

    Deliberately a real fence walker rather than a regex: a block may contain a
    literal triple-backtick inside its own string (the AI server designer's
    `_extract_json` regex does), and a naive non-greedy regex truncates it. A
    fence only closes on a bare ``` line.

    Returns (blocks, fence_lines, unclosed): fence_lines counts every fence delimiter
    line, so a deleted closing fence can be spotted (the total must be even) even when
    the rest of the document still looks well-formed.
    """
    blocks, lang, buf, start, fence_lines = [], None, [], 0, 0
    for number, line in enumerate(text.split("\n"), 1):
        opener = OPENER.match(line)
        if lang is None and opener:
            lang, buf, start = opener.group(1), [], number + 1
            fence_lines += 1
        elif lang is not None and line.strip() == "```":
            blocks.append((lang, start, "\n".join(buf)))
            lang = None
            fence_lines += 1
        elif lang is not None:
            buf.append(line)
    return blocks, fence_lines, lang is not None


def check_fences(blocks, problems, notes):
    """Compile every python block and scan its error paths."""
    python_blocks = [(l, s, b) for l, s, b in blocks if l in ("python", "py")]
    for _, start, body in python_blocks:
        try:
            compile(body, f"BOTKIT.agent.md line {start}", "exec")
        except SyntaxError as exc:
            problems.append(f"python block at line {start} does not compile: "
                            f"{exc.msg} (block line {exc.lineno})")

    for _, start, body in python_blocks:
        for match in SEND_CALL.finditer(body):
            call = match.group(0)
            if not ERROR_GLYPHS.search(call):
                continue
            if "ephemeral=True" not in call:
                line = start + body[: match.start()].count("\n")
                problems.append(f"error path at line {line} is not ephemeral=True: "
                                f"{' '.join(call.split())[:80]}")

    # A heading can never live inside a code block. If one does, a closing fence was
    # deleted and the walker silently re-paired the remaining fences around it.
    for _, start, body in blocks:
        for offset, line in enumerate(body.split("\n")):
            if line.startswith("## "):
                problems.append(f"block at line {start} swallows the heading "
                                f"'{line.strip()[:40]}' — a closing fence is missing")

    notes.append(f"{len(python_blocks)} python blocks compiled, "
                 f"{len(blocks)} fenced blocks parsed")


def check_line_count(text, problems, notes):
    """The README advertises an exact line count; make sure it is the real one."""
    actual = len(text.splitlines())
    try:
        readme = open(README, encoding="utf-8").read()
    except OSError as exc:
        problems.append(f"cannot read README.md: {exc}")
        return
    claims = []
    badge = re.search(r"docs-([\d,]+)_lines", readme)
    if badge:
        claims.append(("badge", int(badge.group(1).replace(",", ""))))
    index = re.search(r"BOTKIT\.agent\.md\s+←[^\n]*?\(([\d,]+) lines\)", readme)
    if index:
        claims.append(("file index", int(index.group(1).replace(",", ""))))
    if not claims:
        problems.append("README.md no longer advertises a line count — "
                        "restore the badge or drop this check")
        return
    for where, claimed in claims:
        if claimed != actual:
            problems.append(f"README {where} claims {claimed:,} lines but "
                            f"BOTKIT.agent.md is {actual:,}")
    notes.append(f"README line-count claims: "
                 + ", ".join(f"{w}={c:,}" for w, c in claims) + f" (actual {actual:,})")


def check_cogs(blocks, problems, notes):
    """Every load_extension() must have a block that writes that file, and vice versa."""
    loader = "\n".join(b for _, _, b in blocks if "async def load_cogs()" in b)
    loaded = set(re.findall(r'load_extension\("cogs\.(\w+)"\)', loader))

    written = set()
    for _, _, body in blocks:
        match = re.match(r'\s*"""\s*\ncogs/(\w+)\.py', body)
        if match:
            written.add(match.group(1))

    for name in sorted(loaded - written):
        problems.append(f'load_extension("cogs.{name}") but no python block writes '
                        f"cogs/{name}.py")
    for name in sorted(written - loaded):
        notes.append(f"cogs/{name}.py is written but never loaded — expected if it "
                     f"is an opt-in add-on")
    notes.append(f"cogs loaded: {', '.join(sorted(loaded)) or 'none'}")


def main():
    text = open(RUNBOOK, encoding="utf-8").read()
    blocks, fence_lines, unclosed = parse_fences(text)

    problems, notes = [], []
    if fence_lines % 2:
        problems.append(f"{fence_lines} code-fence delimiter lines — one fence is "
                        f"unclosed (the count must be even)")
    if unclosed:
        problems.append("a code fence is never closed — the parser walked off the "
                        "end of the file")

    check_fences(blocks, problems, notes)
    check_line_count(text, problems, notes)
    check_cogs(blocks, problems, notes)

    print(f"checking {os.path.relpath(RUNBOOK, ROOT)}")
    for note in notes:
        print(f"  ok    {note}")
    for problem in problems:
        print(f"  FAIL  {problem}")
    print(f"\n{len(problems)} problem(s) found")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
