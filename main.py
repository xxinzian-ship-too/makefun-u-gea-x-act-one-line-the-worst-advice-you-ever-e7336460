#!/usr/bin/env python3
# Worst-advice one-liner: gate-check, then write entry.txt.
# handwritten dec18
#
# The output folder comes from MAKEFUN_OUTPUT_DIR when set and is
# /output otherwise. Writing is atomic (temp file + rename), the
# result is chmod 0644, and one readback pass confirms the bytes.

import os
import sys
from pathlib import Path

TEXT = "'Just wing the presentation' - I winged it into a new job title: former employee."
MAX_CHARS = 140


class GateError(Exception):
    """Raised when the entry line fails its pre-publication checks."""


def check(line, limit):
    if line.strip() == "":
        raise GateError("entry is empty")
    if line != line.strip():
        raise GateError("entry has leading/trailing whitespace")
    if any(ch in line for ch in "\r\n"):
        raise GateError("entry spans multiple lines")
    if len(line) > limit:
        raise GateError("entry length %d exceeds %d" % (len(line), limit))


def emit(folder, body):
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / "entry.txt"
    scratch = folder / ".entry.txt.part"
    scratch.write_text(body, encoding="utf-8", newline="\n")
    scratch.chmod(0o644)
    scratch.replace(destination)
    return destination


def main():
    try:
        check(TEXT, MAX_CHARS)
    except GateError as exc:
        print("gate: %s" % exc, file=sys.stderr)
        return 1
    body = TEXT + "\n"
    written = emit(Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"), body)
    if written.read_text(encoding="utf-8") != body:
        print("error: readback mismatch", file=sys.stderr)
        return 1
    print("wrote %s (%d of %d characters)" % (written, len(TEXT), MAX_CHARS))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
