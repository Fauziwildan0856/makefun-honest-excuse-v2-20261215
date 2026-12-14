#!/usr/bin/env python3
"""Entry generator for the make.fun bounty "The Honest Excuse".

Writes the chosen one-line excuse to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output), then reads it back and verifies the gate:
UTF-8, 1-280 characters, exactly one line, key artifacts present,
and the beats in the right order. Stdlib only.
"""

import os
import sys
from pathlib import Path

ENTRY = (
    "I'm late because I filed the extension on time, but the form "
    "named me approver and bars self-approval: three reminders, "
    "19 status checks, and HR logs the delay as "
    "'pending my own signature.'"
)

MIN_CHARS = 1
MAX_CHARS = 280

# The named artifacts that carry the premise; each must survive verbatim.
KEY_ARTIFACTS = (
    "named me approver",
    "19 status checks",
    "pending my own signature",
)

# Beat order: compliance first, then the form's trap, then the tally,
# and the paperwork verdict last.
BEATS = (
    "filed the extension on time",
    "named me approver",
    "bars self-approval",
    "three reminders",
    "19 status checks",
    "pending my own signature",
)


def fail(message: str) -> None:
    raise SystemExit(f"verification failed: {message}")


def verify(text: str) -> None:
    """Check the read-back entry against the gate and the premise."""
    if text != ENTRY:
        fail("read-back text does not match the chosen entry exactly")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        fail(f"entry is {len(text)} characters, gate is {MIN_CHARS}-{MAX_CHARS}")
    if "\n" in text or "\r" in text:
        fail("entry must be a single line")
    for artifact in KEY_ARTIFACTS:
        if artifact not in text:
            fail(f"key artifact missing: {artifact!r}")
    positions = []
    for beat in BEATS:
        index = text.find(beat)
        if index < 0:
            fail(f"beat missing: {beat!r}")
        positions.append(index)
    if positions != sorted(positions):
        fail(f"beats out of order: {positions}")
    # The paperwork verdict must close the entry: nothing after it may
    # dilute the final clause.
    if not text.endswith("'pending my own signature.'"):
        fail("entry must end on the HR verdict, 'pending my own signature.'")
    # The tally is the evidence; each count must appear exactly once.
    for tally in ("three reminders", "19 status checks"):
        if text.count(tally) != 1:
            fail(f"tally {tally!r} must appear exactly once")
    if text != text.strip() or "  " in text:
        fail("entry has leading/trailing or doubled whitespace")


def main() -> int:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    entry_path = output_dir / "entry.txt"
    entry_path.write_text(ENTRY + "\n", encoding="utf-8")

    raw = entry_path.read_bytes()
    text = raw.decode("utf-8")
    if not text.endswith("\n") or text.count("\n") != 1:
        fail("entry.txt must hold exactly one line ending in a newline")
    verify(text.rstrip("\n"))

    print(f"wrote {entry_path} ({len(ENTRY)} characters, verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
