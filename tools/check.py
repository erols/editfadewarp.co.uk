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


COVERS = [
    "blood-town", "changing-places", "the-open-div", "the-celtic-ride",
    "fairways-to-leadership", "e17-art-trail", "moms-get-it-done",
    "cedar-lewisohn-stories", "designed-for-learning", "pipelines-turbines",
    "wisconsin-legends", "built-tough", "in-between-charges",
]


def _assert_image(path, label):
    """Magic-byte check: JPEG starts FF D8 FF; WebP is RIFF....WEBP."""
    with open(path, "rb") as fh:
        head = fh.read(12)
    if path.endswith(".jpg"):
        assert head[:3] == b"\xff\xd8\xff", f"not a valid JPEG: {label}"
    elif path.endswith(".webp"):
        assert head[:4] == b"RIFF" and head[8:12] == b"WEBP", \
            f"not a valid WebP: {label}"


@check("all 13 covers present as webp + jpg")
def _covers():
    assert len(COVERS) == 13, f"expected 13 cover slugs, got {len(COVERS)}"
    for slug in COVERS:
        for ext in ("webp", "jpg"):
            path = os.path.join(ROOT, "assets", "covers", f"{slug}.{ext}")
            assert os.path.exists(path), f"missing cover: {slug}.{ext}"
            assert os.path.getsize(path) > 1024, f"cover too small: {slug}.{ext}"
            _assert_image(path, f"{slug}.{ext}")


@check("portrait and hero present as webp + jpg")
def _photos():
    for name in ("portrait", "hero"):
        for ext in ("webp", "jpg"):
            path = os.path.join(ROOT, "assets", f"{name}.{ext}")
            assert os.path.exists(path), f"missing photo: {name}.{ext}"
            assert os.path.getsize(path) > 1024, f"photo too small: {name}.{ext}"
            _assert_image(path, f"{name}.{ext}")


if __name__ == "__main__":
    sys.exit(main())
