#!/usr/bin/env python3
"""Zero-dependency verification for the EditFadeWarp static site.

Run from the project root:  python3 tools/check.py
Exit 0 = all checks pass. Exit 1 = at least one failed.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKS = []


def check(name):
    def wrap(fn):
        CHECKS.append((name, fn))
        return fn
    return wrap


def read(path):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        raise AssertionError(f"missing file: {path}")
    with open(full, encoding="utf-8") as fh:
        return fh.read()


@check("required files exist")
def _files():
    for path in ("index.html", "styles.css", "script.js"):
        read(path)


def main():
    failed = 0
    for name, fn in CHECKS:
        try:
            fn()
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {name}\n      {exc}")
        else:
            print(f"pass  {name}")
    total = len(CHECKS)
    print(f"\n{total - failed}/{total} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
