#!/usr/bin/env python3
"""Lazy one-liner entry for make.fun's funniest-lazy-line contest.

The program carries one original joke about laziness, checks it
against the contest gate, and drops it into the output file the
judge reads. The write goes through a temporary sibling file plus
a rename, so the graded file never holds a half-written line, and
the bytes are read back and hashed before the program reports
success. Nothing beyond the standard library is imported.
"""

import hashlib
import os
import sys
from pathlib import Path

GATE_MAX = 200
JOKE = "I was going to get up and be productive today, but my couch whispered, \u2018Stay \u2014 we have so much nothing to do together.\u2019"


def abort(problem):
    """Report a gate failure and stop with a non-zero exit."""
    sys.stderr.write("lazy entry rejected: %s\n" % problem)
    raise SystemExit(1)


def check_gate(line):
    """Refuse any line the contest gate would refuse."""
    if not line:
        abort("the line is empty")
    if len(line) > GATE_MAX:
        abort("the line is %d characters, over the %d cap" % (len(line), GATE_MAX))
    for bad in ("\n", "\r", "\u2028", "\u2029"):
        if bad in line:
            abort("the line must stay on one line")
    if line != line.strip():
        abort("the line must not start or end with blank space")
    if any(ord(mark) < 32 or ord(mark) == 127 for mark in line):
        abort("the line must not hold control characters")


def digest(payload):
    """Hex SHA-256 of a bytes object."""
    return hashlib.sha256(payload).hexdigest()


def place(payload, folder):
    """Store payload atomically as entry.txt inside folder."""
    folder.mkdir(parents=True, exist_ok=True)
    scratch = folder / ".entry.txt.tmp"
    target = folder / "entry.txt"
    try:
        scratch.write_bytes(payload)
        scratch.replace(target)
    except OSError as exc:
        abort("could not store the entry: %s" % exc)
    if digest(target.read_bytes()) != digest(payload):
        abort("the stored entry does not match the joke")
    return target


def run():
    """Validate the joke, store it, and report the result."""
    check_gate(JOKE)
    payload = JOKE.encode("utf-8")
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    target = place(payload, folder)
    print("stored %d characters (%d bytes) in %s" % (len(JOKE), len(payload), target))
    print("sha256 %s" % digest(payload))


if __name__ == "__main__":
    run()
