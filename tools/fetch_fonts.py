#!/usr/bin/env python3
"""One-shot: download woff2 files for the three families. Dev-time only."""
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "fonts")
# A modern UA makes the Google CSS endpoint serve woff2 rather than ttf.
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/120.0 Safari/537.36")

FAMILIES = {
    "fraunces": "Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;1,9..144,400",
    "inter": "Inter:wght@400;500;600;700",
    "plexmono": "IBM+Plex+Mono:wght@500;600",
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def main():
    os.makedirs(OUT, exist_ok=True)
    for short, spec in FAMILIES.items():
        css = fetch(f"https://fonts.googleapis.com/css2?family={spec}&display=swap")
        css = css.decode("utf-8")
        urls = sorted(set(re.findall(r"url\((https://[^)]+\.woff2)\)", css)))
        assert urls, f"no woff2 found for {short}"
        for index, url in enumerate(urls):
            path = os.path.join(OUT, f"{short}-{index}.woff2")
            with open(path, "wb") as fh:
                fh.write(fetch(url))
            print(f"  wrote assets/fonts/{short}-{index}.woff2")


if __name__ == "__main__":
    main()
