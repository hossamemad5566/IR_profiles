#!/usr/bin/env python3
"""Fail if any tracked path cannot be checked out on Windows.

Windows refuses: reserved device names (CON, PRN, AUX, NUL, COM1-9, LPT1-9,
with or without an extension), the characters < > : " | ? * \\, names ending
in a dot or a space, and two paths that differ only in letter case.

Usage:  python3 scripts/check_windows_paths.py      (from the repo root)
Exit code 1 lists every bad path.
"""
import re
import subprocess
import sys

RESERVED = re.compile(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?$", re.I)
BAD_CHARS = re.compile(r'[<>:"|?*\\\x00-\x1f]')
MAX_PATH = 200  # leave room under 260 for the clone folder itself


def main():
    out = subprocess.check_output(["git", "ls-files", "-z"])
    files = [f for f in out.decode("utf-8").split("\0") if f]
    errors, seen = [], {}
    for f in files:
        for part in f.split("/"):
            if RESERVED.match(part):
                errors.append("reserved Windows name '%s': %s" % (part, f))
            if BAD_CHARS.search(part):
                errors.append("character Windows refuses: %s" % f)
            if part.endswith((".", " ")):
                errors.append("name ends in a dot or space: %s" % f)
        if len(f) > MAX_PATH:
            errors.append("path longer than %d characters: %s" % (MAX_PATH, f))
        key = f.lower()
        if key in seen:
            errors.append("differs only in case: %s / %s" % (seen[key], f))
        seen[key] = f
    for e in errors:
        print(e)
    print("%d paths checked, %d problems" % (len(files), len(errors)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
