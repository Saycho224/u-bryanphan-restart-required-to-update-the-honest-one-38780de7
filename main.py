#!/usr/bin/env python3
"""Write the honest one-line update popup to the output directory.

Reads the entry line from entry.txt shipped beside this script, with the
same line as an in-code fallback. Stdlib only, no network, no secrets.
"""
import hashlib
import os
import sys

FALLBACK = (
    "Restart required to install updates. Your 40 unsaved tabs will be "
    "closed at 3 a.m. \u2014 you snoozed this 47 times, so at this point "
    "it is not an update, it is an intervention."
)


def load_entry():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "entry.txt")
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except OSError:
        text = FALLBACK
    if not text:
        text = FALLBACK
    return text


def main():
    text = load_entry()
    # Gate: UTF-8 text of 1 to 199 characters, not only white space.
    if not (1 <= len(text) <= 199):
        sys.exit("FAIL: entry is %d characters, gate requires 1-199" % len(text))
    if not text.strip():
        sys.exit("FAIL: entry is only white space")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    # Verify: re-read the output and compare its sha256 to entry.txt.
    here = os.path.dirname(os.path.abspath(__file__))
    entry_path = os.path.join(here, "entry.txt")
    with open(out_path, "rb") as f:
        out_hash = hashlib.sha256(f.read()).hexdigest()
    try:
        with open(entry_path, "rb") as f:
            entry_hash = hashlib.sha256(f.read()).hexdigest()
    except OSError:
        entry_hash = hashlib.sha256(FALLBACK.encode("utf-8")).hexdigest()
    if out_hash != entry_hash:
        sys.exit("FAIL: output sha256 %s != entry sha256 %s" % (out_hash, entry_hash))
    print("OK: wrote %d characters to %s (sha256 %s)" % (len(text), out_path, out_hash))


if __name__ == "__main__":
    main()
