# EditFadeWarp Single-Page Redesign — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the WordPress site at editfadewarp.co.uk with one static, parallax-scrolling page deployed on Cloudflare Pages.

**Architecture:** Hand-written static files, no build step and no runtime dependencies. `index.html` holds all markup and copy; `styles.css` holds design tokens then section styles in page order; `script.js` holds nav state, card expansion, scroll reveals and parallax. A zero-dependency Python harness (`tools/check.py`) provides the red/green test cycle — there is no test framework, because the spec forbids a build toolchain.

**Tech Stack:** HTML5, CSS custom properties, vanilla ES2020, Python 3 stdlib (checks) + Pillow (asset conversion, dev-only), Cloudflare Pages.

**Spec:** `docs/superpowers/specs/2026-08-28-editfadewarp-redesign-design.md`

## Global Constraints

- **No build step, no framework, no runtime dependencies.** Pillow and Python are dev-time only and never ship.
- **No third-party requests at runtime.** Fonts self-hosted `woff2`. No analytics, no CDN, no Google Fonts CDN.
- **No contact form, no server code.** Contact is email + phone only.
- **No invented services.** No Audio Restoration section, no Video Editing section. "Audio & video" appears only in the hero kicker.
- **Copy is verbatim from the spec.** The only new strings are the five listed in the spec's "New Copy" table.
- **Contact email and phone are placeholders** in one clearly-commented block: `hello@editfadewarp.co.uk` and `+44 ····· ······`.
- **Palette tokens** (exact): `--paper #F6F3ED`, `--paper-raised #FBF9F5`, `--border #E2DDD2`, `--ink #17150F`, `--ink-muted #57513F`, `--ink-faint #6B6559`, `--ink-label #8A8172`, `--accent #C2410C`, `--accent-deep #9A330A`, `--accent-tint #FBF4EF`.
- **Fonts:** Fraunces (display), Inter (body/UI), IBM Plex Mono (labels).
- **Motion disabled** under `prefers-reduced-motion: reduce` and below 768px.
- **Accessibility:** WCAG AA. Single `<h1>`. Every image has `alt`, `width`, `height`.
- **All 13 show covers, all 6 testimonials, all 4 podcast services, all 3 secondary services** must appear.

### Spec refinement adopted in this plan

The spec's `--accent` (`#C2410C`) scores **3.54:1 against `--ink`** — below AA for normal text on the dark bands (sections 05 and 07). This plan adds one token not in the spec:

- `--accent-on-ink: #E8763F` — 6.20:1 against `--ink`. Used for accent text on dark grounds only.

`--accent` remains unchanged on paper grounds (4.57:1, passes AA).

## File Structure

```
index.html          # all markup + copy; contact placeholders in one marked block
styles.css          # @font-face, tokens, base, then sections in page order
script.js           # nav, card expand, reveals, parallax; all motion behind guards
_redirects          # old WordPress URLs → anchors
_headers            # cache + security headers
robots.txt
sitemap.xml
favicon.svg
assets/
  fonts/            # subset woff2
  covers/           # 13 show covers, webp + jpg
  portrait.{webp,jpg}
  hero.{webp,jpg}
tools/
  check.py          # zero-dependency verification harness (dev only)
  fetch_assets.py   # one-shot image download + convert (dev only)
  fetch_fonts.py    # one-shot font download (dev only)
docs/superpowers/   # spec + this plan
```

`styles.css` and `script.js` stay single files per the approved spec. Each opens with a table-of-contents comment and uses section banners in page order so any section is findable at a glance.

---

### Task 1: Repository, skeleton, and the check harness

Establishes version control and the red/green cycle every later task depends on.

**Files:**
- Create: `.gitignore`, `tools/check.py`, `index.html`, `styles.css`, `script.js`
- Create dirs: `assets/fonts/`, `assets/covers/`, `tools/`

**Interfaces:**
- Consumes: nothing.
- Produces: `python3 tools/check.py` — exit 0 all pass, exit 1 any fail. Checks register via the `@check` decorator: `check(name: str) -> Callable[[Callable[[], None]], None]`. A check raises `AssertionError` to fail. Helpers produced for later tasks: `read(path: str) -> str`, `INDEX: str` (contents of index.html), `CSS: str`, `JS: str`.

- [ ] **Step 1: Initialise the repository**

This directory is not yet a git repo. Run from the project root:

```bash
cd /home/erols/PROJECTS/editfadewarp.co.uk
git init -b main
```

- [ ] **Step 2: Write `.gitignore`**

```
.superpowers/
companion-url.txt
__pycache__/
*.pyc
.DS_Store
```

- [ ] **Step 3: Write the failing test harness**

Create `tools/check.py`:

```python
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
```

- [ ] **Step 4: Run it to verify it fails**

Run: `python3 tools/check.py`
Expected: FAIL with `missing file: index.html`, exit code 1.

- [ ] **Step 5: Create the three skeleton files**

`index.html`:

```html
<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>EditFadeWarp — Podcast Editing</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <script src="script.js" defer></script>
</body>
</html>
```

`styles.css`:

```css
/* EditFadeWarp — stylesheet
   1. Fonts
   2. Tokens
   3. Base + utilities
   4. Nav
   5. Hero
   6. Showcase
   7. Services
   8. About
   9. Also offered
   10. Testimonials
   11. Contact + footer
   12. Media card
   13. Motion + responsive
*/
```

`script.js`:

```js
/* EditFadeWarp — behaviour
   1. Nav state
   2. Card expansion
   3. Scroll reveals
   4. Parallax
   All motion is behind prefers-reduced-motion and width guards.
*/
```

- [ ] **Step 6: Run the harness to verify it passes**

Run: `python3 tools/check.py`
Expected: `1/1 checks passed`, exit 0.

- [ ] **Step 7: Commit**

```bash
git add .gitignore tools/check.py index.html styles.css script.js
git commit -m "chore: scaffold static site and verification harness"
```

---

### Task 2: Download and optimise images

**Files:**
- Create: `tools/fetch_assets.py`, `assets/covers/*.{webp,jpg}`, `assets/portrait.{webp,jpg}`, `assets/hero.{webp,jpg}`
- Modify: `tools/check.py`

**Interfaces:**
- Consumes: `check`, `read`, `ROOT` from Task 1.
- Produces: 13 covers named `blood-town`, `changing-places`, `the-open-div`, `the-celtic-ride`, `fairways-to-leadership`, `e17-art-trail`, `moms-get-it-done`, `cedar-lewisohn-stories`, `designed-for-learning`, `pipelines-turbines`, `wisconsin-legends`, `built-tough`, `in-between-charges` — each `.webp` and `.jpg`, 600×600. Plus `portrait` (900×900) and `hero` (1400×1600).

- [ ] **Step 1: Add the failing asset check**

Append to `tools/check.py`:

```python
COVERS = [
    "blood-town", "changing-places", "the-open-div", "the-celtic-ride",
    "fairways-to-leadership", "e17-art-trail", "moms-get-it-done",
    "cedar-lewisohn-stories", "designed-for-learning", "pipelines-turbines",
    "wisconsin-legends", "built-tough", "in-between-charges",
]


@check("all 13 covers present as webp + jpg")
def _covers():
    assert len(COVERS) == 13, f"expected 13 cover slugs, got {len(COVERS)}"
    for slug in COVERS:
        for ext in ("webp", "jpg"):
            path = os.path.join(ROOT, "assets", "covers", f"{slug}.{ext}")
            assert os.path.exists(path), f"missing cover: {slug}.{ext}"
            assert os.path.getsize(path) > 1024, f"cover too small: {slug}.{ext}"


@check("portrait and hero present as webp + jpg")
def _photos():
    for name in ("portrait", "hero"):
        for ext in ("webp", "jpg"):
            path = os.path.join(ROOT, "assets", f"{name}.{ext}")
            assert os.path.exists(path), f"missing photo: {name}.{ext}"
            assert os.path.getsize(path) > 1024, f"photo too small: {name}.{ext}"
```

- [ ] **Step 2: Run to verify it fails**

Run: `python3 tools/check.py`
Expected: FAIL `missing cover: blood-town.webp`.

- [ ] **Step 3: Write the fetch script**

Create `tools/fetch_assets.py`:

```python
#!/usr/bin/env python3
"""One-shot: pull images off the live WordPress site, resize, write webp + jpg.

Run once from the project root:  python3 tools/fetch_assets.py
Dev-time only. Never runs in production.
"""
import os
import urllib.request
from io import BytesIO

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = "https://editfadewarp.co.uk/wp-content/uploads"

COVERS = {
    "blood-town": f"{UP}/2022/11/Blood-Town-S2-Logo.png",
    "changing-places": f"{UP}/2022/11/Changing-Places-Podcast-Cover.jpeg",
    "the-open-div": f"{UP}/2022/11/The-Open-Div-Podcast.jpeg",
    "the-celtic-ride": f"{UP}/2022/11/The-Celtic-Ride-Podcast.jpeg",
    "fairways-to-leadership": f"{UP}/2022/11/Fairways-To-Leadership-Podcast.png",
    "e17-art-trail": f"{UP}/2022/11/E17-Art-Trail.jpg",
    "moms-get-it-done": f"{UP}/2022/11/Moms-Get-It-Done-Podcast.jpeg",
    "cedar-lewisohn-stories": f"{UP}/2022/11/Cedar-Lewisohn-Stories.jpg",
    "designed-for-learning": f"{UP}/2022/11/Designed-for-Learning-Podcast.jpeg",
    "pipelines-turbines": f"{UP}/2022/11/Pipelines-Turbines-Podcast.jpeg",
    "wisconsin-legends": f"{UP}/2022/11/Wisconsin-Legends.jpeg",
    "built-tough": f"{UP}/2022/12/BUILT-TOUGH_FINAL_3000px_300ppp.jpeg",
    "in-between-charges": f"{UP}/2024/01/In-between-Charges.jpg",
}

PORTRAIT = f"{UP}/2022/10/PXL_20220724_191303189.PORTRAIT-2-copy.jpg"
# Placeholder hero. Replace with Engin's own mic/desk photograph before launch.
HERO = "https://images.unsplash.com/photo-1589903308904-1010c2294adc?w=1600&q=80"


def grab(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return Image.open(BytesIO(resp.read())).convert("RGB")


def square(img, size):
    side = min(img.size)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side))
    return img.resize((size, size), Image.LANCZOS)


def write(img, out_no_ext):
    os.makedirs(os.path.dirname(out_no_ext), exist_ok=True)
    img.save(f"{out_no_ext}.webp", "WEBP", quality=82, method=6)
    img.save(f"{out_no_ext}.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    print(f"  wrote {os.path.relpath(out_no_ext, ROOT)}.{{webp,jpg}}")


def main():
    print("covers:")
    for slug, url in COVERS.items():
        write(square(grab(url), 600), os.path.join(ROOT, "assets", "covers", slug))

    print("portrait:")
    write(square(grab(PORTRAIT), 900), os.path.join(ROOT, "assets", "portrait"))

    print("hero:")
    hero = grab(HERO)
    target_w, target_h = 1400, 1600
    scale = max(target_w / hero.width, target_h / hero.height)
    hero = hero.resize((round(hero.width * scale), round(hero.height * scale)), Image.LANCZOS)
    left = (hero.width - target_w) // 2
    top = (hero.height - target_h) // 2
    write(hero.crop((left, top, left + target_w, top + target_h)),
          os.path.join(ROOT, "assets", "hero"))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run it**

Run: `python3 tools/fetch_assets.py`
Expected: 15 "wrote ..." lines, no traceback. Needs network.

- [ ] **Step 5: Run the harness to verify it passes**

Run: `python3 tools/check.py`
Expected: `3/3 checks passed`.

- [ ] **Step 6: Commit**

```bash
git add tools/fetch_assets.py tools/check.py assets/
git commit -m "feat: fetch and optimise show covers, portrait, hero placeholder"
```

---

### Task 3: Self-hosted fonts and design tokens

**Files:**
- Create: `tools/fetch_fonts.py`, `assets/fonts/*.woff2`
- Modify: `styles.css`, `tools/check.py`

**Interfaces:**
- Consumes: `check`, `read`, `ROOT`.
- Produces: CSS custom properties on `:root` (names in Global Constraints, plus `--accent-on-ink`), and families `Fraunces`, `Inter`, `IBM Plex Mono` via `@font-face`. Later tasks reference `var(--paper)` etc. and the `--font-display / --font-body / --font-mono` shorthands.

- [ ] **Step 1: Add the failing token and contrast checks**

Append to `tools/check.py`:

```python
def _tokens():
    css = read("styles.css")
    return dict(re.findall(r"(--[a-z-]+):\s*(#[0-9A-Fa-f]{6})", css))


def _luminance(hex_colour):
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    chan = [(c / 12.92) if c <= 0.04045 else (((c + 0.055) / 1.055) ** 2.4)
            for c in (r, g, b)]
    return 0.2126 * chan[0] + 0.7152 * chan[1] + 0.0722 * chan[2]


def _ratio(fg, bg):
    a, b = _luminance(fg), _luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


@check("all palette tokens defined with exact spec values")
def _palette():
    expected = {
        "--paper": "#F6F3ED", "--paper-raised": "#FBF9F5", "--border": "#E2DDD2",
        "--ink": "#17150F", "--ink-muted": "#57513F", "--ink-faint": "#6B6559",
        "--ink-label": "#8A8172", "--accent": "#C2410C", "--accent-deep": "#9A330A",
        "--accent-tint": "#FBF4EF", "--accent-on-ink": "#E8763F",
    }
    got = _tokens()
    for name, value in expected.items():
        assert name in got, f"token not defined: {name}"
        assert got[name].upper() == value, f"{name} is {got[name]}, expected {value}"


@check("text contrast meets WCAG AA")
def _contrast():
    t = _tokens()
    # (foreground, background, minimum, description)
    pairs = [
        ("--ink", "--paper", 4.5, "body heading on paper"),
        ("--ink-muted", "--paper", 4.5, "body copy on paper"),
        ("--ink-faint", "--paper", 4.5, "small secondary on paper"),
        ("--accent", "--paper", 4.5, "accent on paper"),
        ("--ink-label", "--paper", 3.0, "large mono label on paper"),
        ("--paper", "--ink", 4.5, "body copy on ink band"),
        ("--accent-on-ink", "--ink", 4.5, "accent on ink band"),
    ]
    for fg, bg, minimum, label in pairs:
        got = _ratio(t[fg], t[bg])
        assert got >= minimum, f"{label}: {fg} on {bg} is {got:.2f}:1, need {minimum}:1"


@check("fonts self-hosted, no third-party font requests")
def _fonts():
    css = read("styles.css")
    assert "fonts.googleapis.com" not in css, "Google Fonts CDN referenced in CSS"
    assert "fonts.gstatic.com" not in css, "Google Fonts CDN referenced in CSS"
    for family in ("Fraunces", "Inter", "IBM Plex Mono"):
        assert f'font-family: "{family}"' in css, f"@font-face missing for {family}"
    font_dir = os.path.join(ROOT, "assets", "fonts")
    woff2 = [f for f in os.listdir(font_dir) if f.endswith(".woff2")] \
        if os.path.isdir(font_dir) else []
    assert len(woff2) >= 3, f"expected >=3 woff2 files, found {len(woff2)}"
```

- [ ] **Step 2: Run to verify it fails**

Run: `python3 tools/check.py`
Expected: FAIL `token not defined: --paper`.

- [ ] **Step 3: Write the font fetch script**

Create `tools/fetch_fonts.py`:

```python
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
```

- [ ] **Step 4: Run it**

Run: `python3 tools/fetch_fonts.py`
Expected: several "wrote assets/fonts/..." lines. Needs network.

- [ ] **Step 5: Write fonts and tokens into `styles.css`**

Replace the placeholder comment block's sections 1–3. Use the actual filenames `fetch_fonts.py` produced — list them with `ls assets/fonts/` and substitute. The Latin subset is usually the highest-numbered file per family.

```css
/* ---------- 1. Fonts ---------- */
@font-face {
  font-family: "Fraunces";
  src: url("assets/fonts/fraunces-0.woff2") format("woff2");
  font-weight: 400 600;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "Fraunces";
  src: url("assets/fonts/fraunces-1.woff2") format("woff2");
  font-weight: 400;
  font-style: italic;
  font-display: swap;
}
@font-face {
  font-family: "Inter";
  src: url("assets/fonts/inter-0.woff2") format("woff2");
  font-weight: 400 700;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "IBM Plex Mono";
  src: url("assets/fonts/plexmono-0.woff2") format("woff2");
  font-weight: 500 600;
  font-style: normal;
  font-display: swap;
}

/* ---------- 2. Tokens ---------- */
:root {
  --paper: #F6F3ED;
  --paper-raised: #FBF9F5;
  --border: #E2DDD2;
  --ink: #17150F;
  --ink-muted: #57513F;
  --ink-faint: #6B6559;
  --ink-label: #8A8172;
  --accent: #C2410C;
  --accent-deep: #9A330A;
  --accent-tint: #FBF4EF;
  /* Accent for dark grounds. --accent is only 3.54:1 on --ink; this is 6.20:1. */
  --accent-on-ink: #E8763F;

  --font-display: "Fraunces", Georgia, "Times New Roman", serif;
  --font-body: "Inter", system-ui, -apple-system, sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, Menlo, monospace;

  --gutter: clamp(1.25rem, 5vw, 5rem);
  --section-y: clamp(4rem, 10vw, 9rem);
  --measure: 62ch;
  --radius: 10px;
}

/* ---------- 3. Base + utilities ---------- */
*, *::before, *::after { box-sizing: border-box; }

body {
  margin: 0;
  background: var(--paper);
  color: var(--ink-muted);
  font-family: var(--font-body);
  font-size: clamp(1rem, 0.96rem + 0.2vw, 1.075rem);
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
}

h1, h2, h3 {
  font-family: var(--font-display);
  color: var(--ink);
  font-weight: 400;
  letter-spacing: -0.02em;
  line-height: 1.08;
  margin: 0;
}

h1 { font-size: clamp(2.5rem, 1.6rem + 4vw, 4.5rem); }
h2 { font-size: clamp(2rem, 1.5rem + 2.2vw, 3.1rem); }
h3 { font-size: clamp(1.15rem, 1.05rem + 0.5vw, 1.4rem); }

em { font-style: italic; color: var(--accent); }
a { color: var(--accent); }
a:hover { color: var(--accent-deep); }

img { max-width: 100%; height: auto; display: block; }

.wrap { width: min(1200px, 100%); margin-inline: auto; padding-inline: var(--gutter); }
.section { padding-block: var(--section-y); }

.label {
  font-family: var(--font-mono);
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--ink-label);
}

.skip {
  position: absolute; left: -9999px;
  background: var(--ink); color: var(--paper);
  padding: 0.75rem 1.25rem; z-index: 100;
}
.skip:focus { left: 1rem; top: 1rem; }

:focus-visible { outline: 3px solid var(--accent); outline-offset: 3px; }

.btn {
  display: inline-block;
  font-family: var(--font-body);
  font-size: 0.8rem; font-weight: 600;
  letter-spacing: 0.09em; text-transform: uppercase;
  padding: 0.95rem 1.7rem; border-radius: 999px;
  text-decoration: none; border: 1.5px solid transparent;
  transition: background-color 0.18s, color 0.18s, border-color 0.18s;
}
.btn-primary { background: var(--ink); color: var(--paper); }
.btn-primary:hover { background: var(--accent-deep); color: var(--paper); }
.btn-secondary { border-color: var(--border); color: var(--ink); }
.btn-secondary:hover { border-color: var(--ink); color: var(--ink); }

/* Dark bands: sections 05 and 07 */
.band-ink { background: var(--ink); color: #D8D3C6; }
.band-ink h2, .band-ink h3 { color: var(--paper); }
.band-ink em { color: var(--accent-on-ink); }
.band-ink a { color: var(--accent-on-ink); }
.band-ink .label { color: #9A9382; }
```

- [ ] **Step 6: Run the harness to verify it passes**

Run: `python3 tools/check.py`
Expected: `6/6 checks passed`. If the contrast check fails, a token was mistyped — fix the token, never the threshold.

- [ ] **Step 6b: Record the real font filenames**

Run `ls assets/fonts/` and note the actual filenames. Task 4 preloads `assets/fonts/fraunces-0.woff2` in `<head>` — if the Latin subset landed on a different index, correct both the `@font-face` `src` above and that preload. Task 5's asset-reference check will fail on any mismatch.

- [ ] **Step 7: Commit**

```bash
git add tools/fetch_fonts.py tools/check.py styles.css assets/fonts/
git commit -m "feat: self-hosted fonts and design tokens with AA-verified palette"
```

---

### Task 4: Document shell, SEO metadata, and nav

**Files:**
- Modify: `index.html`, `styles.css`, `script.js`, `tools/check.py`

**Interfaces:**
- Consumes: tokens and utilities from Task 3.
- Produces: `<header class="nav">` with `.nav-inner`, the wordmark markup (`.wordmark` with `.wordmark-fade` on "Fade"), `#nav-toggle` button, and `<main id="main">`. Section landmarks with ids `home`, `showcase`, `services`, `about`, `also-offered`, `testimonials`, `contact` are added by Tasks 5–11; the anchor check below only enforces links that exist.

- [ ] **Step 1: Add the failing structure checks**

Append to `tools/check.py`:

```python
@check("single h1")
def _one_h1():
    n = len(re.findall(r"<h1\b", read("index.html")))
    assert n == 1, f"expected exactly 1 <h1>, found {n}"


@check("every in-page anchor resolves to an id")
def _anchors():
    html = read("index.html")
    ids = set(re.findall(r'\sid="([^"]+)"', html))
    for href in re.findall(r'href="#([^"]+)"', html):
        assert href in ids, f'href="#{href}" has no matching id'


@check("SEO metadata present")
def _seo():
    html = read("index.html")
    required = [
        '<html lang="en-GB"',
        '<meta name="description"',
        '<meta property="og:title"',
        '<meta property="og:description"',
        '<meta property="og:image"',
        '<meta name="twitter:card"',
        '<link rel="canonical"',
        'application/ld+json',
    ]
    for needle in required:
        assert needle in html, f"missing from <head>: {needle}"


@check("JSON-LD is valid JSON naming Engin Hassan")
def _jsonld():
    import json
    html = read("index.html")
    blocks = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    assert blocks, "no JSON-LD block found"
    data = json.loads(blocks[0])
    assert "Engin Hassan" in json.dumps(data), "JSON-LD does not name Engin Hassan"


@check("no third-party runtime requests")
def _no_third_party():
    html = read("index.html")
    for url in re.findall(r'(?:src|href)="(https?://[^"]+)"', html):
        assert "editfadewarp.co.uk" in url, f"third-party runtime request: {url}"
```

- [ ] **Step 2: Run to verify it fails**

Run: `python3 tools/check.py`
Expected: FAIL `expected exactly 1 <h1>, found 0`.

- [ ] **Step 3: Write the document shell and nav into `index.html`**

Replace the whole file:

```html
<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>EditFadeWarp — Podcast Editing, Mixing &amp; Mastering</title>
  <meta name="description" content="Audio and video podcast editing, mixing and mastering by Engin Hassan. Over 20 years in audio production. Replies within 24 hours.">
  <link rel="canonical" href="https://editfadewarp.co.uk/">

  <meta property="og:type" content="website">
  <meta property="og:url" content="https://editfadewarp.co.uk/">
  <meta property="og:title" content="EditFadeWarp — Podcast Editing, Mixing &amp; Mastering">
  <meta property="og:description" content="Audio and video podcast editing, mixing and mastering by Engin Hassan. Over 20 years in audio production.">
  <meta property="og:image" content="https://editfadewarp.co.uk/assets/hero.jpg">
  <meta name="twitter:card" content="summary_large_image">

  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="preload" href="assets/fonts/fraunces-0.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="assets/hero.webp" as="image" type="image/webp">
  <link rel="stylesheet" href="styles.css">

  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    "name": "EditFadeWarp",
    "url": "https://editfadewarp.co.uk/",
    "description": "Audio and video podcast editing, mixing and mastering.",
    "areaServed": "Worldwide",
    "founder": {
      "@type": "Person",
      "name": "Engin Hassan",
      "jobTitle": "Podcast Editor & Audio Engineer"
    },
    "makesOffer": [
      { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Podcast Editing" } },
      { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Mixing" } },
      { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Mastering" } },
      { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Show Notes" } },
      { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Voice Over Editing" } },
      { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Track Warping / BPM Correction" } },
      { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Loop / Sample Editing" } }
    ]
  }
  </script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>

  <header class="nav" id="nav">
    <div class="nav-inner wrap">
      <a class="wordmark" href="#home">
        <span class="wordmark-name">Edit<span class="wordmark-fade">Fade</span>Warp</span>
        <span class="wordmark-sub">Podcast Editing</span>
      </a>
      <button class="nav-toggle" id="nav-toggle" aria-expanded="false" aria-controls="nav-menu">
        <span class="nav-toggle-bar"></span>
        <span class="sr-only">Menu</span>
      </button>
      <nav class="nav-menu" id="nav-menu" aria-label="Primary">
        <ul>
          <li><a href="#home">Home</a></li>
          <li><a href="#services">Services</a></li>
          <li><a href="#testimonials">Testimonials</a></li>
          <li><a href="#contact">Contact</a></li>
        </ul>
        <a class="btn btn-primary nav-cta" href="#contact">Get Started</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <h1 class="sr-only">EditFadeWarp — podcast editing, mixing and mastering</h1>
    <!-- Sections 01–07 are added by Tasks 5–11 -->
  </main>

  <script src="script.js" defer></script>
</body>
</html>
```

Note: the `<h1>` is temporarily `.sr-only` here so the single-h1 check passes now. Task 5 moves it into the hero as visible text and removes the class.

- [ ] **Step 4: Add nav styles to `styles.css` section 4**

```css
/* ---------- 4. Nav ---------- */
.sr-only {
  position: absolute; width: 1px; height: 1px;
  padding: 0; margin: -1px; overflow: hidden;
  clip: rect(0 0 0 0); white-space: nowrap; border: 0;
}

.nav {
  position: fixed; inset: 0 0 auto 0; z-index: 50;
  background: transparent;
  border-bottom: 1px solid transparent;
  transition: background-color 0.25s, border-color 0.25s;
}
.nav.is-stuck {
  background: color-mix(in srgb, var(--paper) 92%, transparent);
  backdrop-filter: blur(10px);
  border-bottom-color: var(--border);
}

.nav-inner {
  display: flex; align-items: center; justify-content: space-between;
  gap: 1.5rem; padding-block: 1rem;
}

.wordmark { text-decoration: none; display: block; }
.wordmark-name {
  display: block;
  font-family: var(--font-display);
  font-size: 1.3rem; color: var(--ink); letter-spacing: -0.01em;
}
.wordmark-fade {
  background: linear-gradient(90deg, var(--ink), color-mix(in srgb, var(--ink) 28%, transparent));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.wordmark-sub {
  display: block; margin-top: 0.3rem;
  font-family: var(--font-mono); font-size: 0.55rem; font-weight: 600;
  letter-spacing: 0.26em; text-transform: uppercase; color: var(--ink-label);
}

.nav-menu { display: flex; align-items: center; gap: 2rem; }
.nav-menu ul { display: flex; gap: 1.75rem; list-style: none; margin: 0; padding: 0; }
.nav-menu a {
  color: var(--ink-muted); text-decoration: none;
  font-size: 0.9rem; letter-spacing: 0.02em;
}
.nav-menu a:hover { color: var(--ink); }
.nav-cta { padding: 0.7rem 1.3rem; font-size: 0.72rem; }
.nav-cta:hover { color: var(--paper); }

.nav-toggle { display: none; }

@media (max-width: 860px) {
  .nav-toggle {
    display: grid; place-items: center;
    width: 44px; height: 44px; padding: 0;
    background: none; border: 1px solid var(--border); border-radius: 8px;
    cursor: pointer;
  }
  .nav-toggle-bar,
  .nav-toggle-bar::before,
  .nav-toggle-bar::after {
    content: ""; display: block;
    width: 18px; height: 2px; background: var(--ink);
  }
  .nav-toggle-bar::before { transform: translateY(-6px); }
  .nav-toggle-bar::after { transform: translateY(4px); }

  .nav-menu {
    position: absolute; inset: 100% 0 auto 0;
    flex-direction: column; align-items: stretch; gap: 0;
    background: var(--paper); border-bottom: 1px solid var(--border);
    padding: 1rem var(--gutter) 1.5rem;
    display: none;
  }
  .nav-menu.is-open { display: flex; }
  .nav-menu ul { flex-direction: column; gap: 0; }
  .nav-menu li { border-bottom: 1px solid var(--border); }
  .nav-menu ul a { display: block; padding: 0.9rem 0; }
  .nav-cta { margin-top: 1rem; text-align: center; }
}
```

- [ ] **Step 5: Add nav behaviour to `script.js` section 1**

```js
/* ---------- 1. Nav state ---------- */
(function nav() {
  var bar = document.getElementById("nav");
  var toggle = document.getElementById("nav-toggle");
  var menu = document.getElementById("nav-menu");
  if (!bar || !toggle || !menu) return;

  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      bar.classList.toggle("is-stuck", window.scrollY > 12);
      ticking = false;
    });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  toggle.addEventListener("click", function () {
    var open = menu.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
  });

  menu.addEventListener("click", function (event) {
    if (event.target.closest("a")) {
      menu.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
    }
  });
})();
```

- [ ] **Step 6: Run the harness to verify it passes**

Run: `python3 tools/check.py`
Expected: `11/11 checks passed`.

- [ ] **Step 7: Commit**

```bash
git add index.html styles.css script.js tools/check.py
git commit -m "feat: document shell, SEO metadata, JSON-LD and sticky nav"
```

---

### Task 5: Hero (section 01)

**Files:**
- Modify: `index.html`, `styles.css`, `tools/check.py`

**Interfaces:**
- Consumes: `.wrap`, `.label`, `.btn`, tokens.
- Produces: `<section id="home" class="hero">` containing `.hero-media` with `data-parallax="0.12"` — Task 13's parallax reads that attribute. The visible `<h1>`.

- [ ] **Step 1: Add the failing hero checks**

Append to `tools/check.py`:

```python
@check("hero carries spec copy and no separate video service")
def _hero():
    html = read("index.html")
    assert 'id="home"' in html, "no #home section"
    assert "Let&rsquo;s bring your story" in html or "Let's bring your story" in html, \
        "hero tagline missing"
    assert "to life" in html, "hero tagline incomplete"
    assert "PODCAST EDITING" in html.upper(), "hero kicker missing"
    assert "personalised attention" in html, "hero lede missing"
    # 'Audio & video' is a mention only — never a service heading.
    assert not re.search(r"<h[23][^>]*>\s*Video Editing", html), \
        "Video Editing must not be a service heading"
    assert not re.search(r"<h[23][^>]*>\s*Audio Restoration", html), \
        "Audio Restoration must not be a service heading"


@check("every image has alt, width and height")
def _images():
    html = read("index.html")
    for tag in re.findall(r"<img\b[^>]*>", html):
        assert "alt=" in tag, f"img without alt: {tag[:80]}"
        assert "width=" in tag and "height=" in tag, \
            f"img without width/height (causes layout shift): {tag[:80]}"


@check("referenced local assets exist on disk")
def _asset_refs():
    html = read("index.html")
    refs = re.findall(r'(?:src|srcset|href)="(assets/[^"\s]+)"', html)
    for ref in refs:
        assert os.path.exists(os.path.join(ROOT, ref)), f"missing asset: {ref}"
```

- [ ] **Step 2: Run to verify it fails**

Run: `python3 tools/check.py`
Expected: FAIL `no #home section`.

- [ ] **Step 3: Replace the `<main>` placeholder comment with the hero**

Remove the `.sr-only` `<h1>` and the placeholder comment; insert:

```html
    <section class="section hero" id="home">
      <div class="wrap hero-grid">
        <div class="hero-copy">
          <p class="label">Podcast Editing &middot; Audio &amp; Video</p>
          <h1>Let&rsquo;s bring your<br>story <em>to life!</em></h1>
          <p class="hero-lede">
            Clients of EditFadeWarp receive personalised attention that starts with
            the first contact. Engin ensures that a client&rsquo;s vision for their
            podcast is achieved with clear communication throughout the editing
            process.
          </p>
          <p class="hero-actions">
            <a class="btn btn-primary" href="#contact">Get Started</a>
            <a class="btn btn-secondary" href="#showcase">See the work</a>
          </p>
          <p class="hero-meta label">
            <span>20+ Years</span><span>13 Shows</span><span>Reply in 24h</span>
          </p>
        </div>

        <div class="hero-media" data-parallax="0.12">
          <picture>
            <source srcset="assets/hero.webp" type="image/webp">
            <img src="assets/hero.jpg" width="1400" height="1600"
                 alt="A host speaking into a condenser microphone in a home studio">
          </picture>
        </div>
      </div>
    </section>
```

- [ ] **Step 4: Add hero styles to `styles.css` section 5**

```css
/* ---------- 5. Hero ---------- */
.hero { padding-top: clamp(7rem, 12vw, 11rem); overflow: hidden; }

.hero-grid {
  display: grid; grid-template-columns: 1.05fr 0.95fr;
  gap: clamp(2rem, 5vw, 4.5rem); align-items: center;
}

.hero-copy .label { margin: 0 0 1.25rem; }
.hero-lede { max-width: 46ch; margin: 1.5rem 0 0; color: var(--ink-muted); }

.hero-actions { display: flex; flex-wrap: wrap; gap: 0.75rem; margin: 2rem 0 0; }

.hero-meta {
  display: flex; flex-wrap: wrap; gap: 1.5rem;
  margin: 2.25rem 0 0; font-size: 0.68rem;
}
.hero-meta span { position: relative; }
.hero-meta span + span::before {
  content: "·"; position: absolute; left: -0.85rem; color: var(--border);
}

.hero-media {
  border-radius: var(--radius); overflow: hidden;
  aspect-ratio: 7 / 8;
  will-change: transform;
}
.hero-media img { width: 100%; height: 100%; object-fit: cover; }

@media (max-width: 860px) {
  .hero-grid { grid-template-columns: 1fr; }
  .hero-media { order: -1; aspect-ratio: 4 / 3; }
}
```

- [ ] **Step 5: Run the harness to verify it passes**

Run: `python3 tools/check.py`
Expected: `14/14 checks passed`.

- [ ] **Step 6: Verify visually**

Open `index.html` in a browser at 1440px and 375px. Confirm: nav gains its background on scroll, headline wraps as two lines on desktop, photo sits above the copy on mobile, no horizontal scrollbar.

- [ ] **Step 7: Commit**

```bash
git add index.html styles.css tools/check.py
git commit -m "feat: hero section with mic photography and trust row"
```

---

### Task 6: Showcase (section 02)

**Files:**
- Modify: `index.html`, `styles.css`, `tools/check.py`

**Interfaces:**
- Consumes: `.wrap`, `.section`, cover slugs from Task 2.
- Produces: `<section id="showcase">` with `.showcase-track[data-parallax-x]`, consumed by Task 13.

- [ ] **Step 1: Add the failing check**

```python
@check("showcase contains all 13 covers")
def _showcase():
    html = read("index.html")
    assert 'id="showcase"' in html, "no #showcase section"
    for slug in COVERS:
        assert f"assets/covers/{slug}.webp" in html, f"cover not referenced: {slug}"
    assert "podcasts that we&rsquo;ve worked on" in html \
        or "podcasts that we've worked on" in html, "showcase heading copy missing"
```

- [ ] **Step 2: Run to verify it fails**

Run: `python3 tools/check.py` → FAIL `no #showcase section`.

- [ ] **Step 3: Add the section after the hero**

Write one `<li>` per cover — 13 in total, identical in structure to the example below, changing only the slug and the show name. Alt text is always `"<Show Name> podcast cover art"`. Use this exact slug → show name mapping, in this order:

| Slug | Show name (for alt text) |
|---|---|
| `blood-town` | Blood Town |
| `changing-places` | Changing Places |
| `the-open-div` | The Open Div |
| `the-celtic-ride` | The Celtic Ride |
| `fairways-to-leadership` | Fairways to Leadership |
| `e17-art-trail` | E17 Art Trail |
| `moms-get-it-done` | Moms Get It Done |
| `cedar-lewisohn-stories` | Cedar Lewisohn Stories |
| `designed-for-learning` | Designed for Learning |
| `pipelines-turbines` | Pipelines &amp; Turbines |
| `wisconsin-legends` | Wisconsin Legends |
| `built-tough` | Built Tough |
| `in-between-charges` | In-between Charges |

```html
    <section class="section showcase" id="showcase">
      <div class="wrap">
        <p class="label">Showcase</p>
        <h2>Here are a few podcasts that we&rsquo;ve worked on</h2>
      </div>
      <ul class="showcase-track" data-parallax-x="0.06">
        <li>
          <picture>
            <source srcset="assets/covers/blood-town.webp" type="image/webp">
            <img src="assets/covers/blood-town.jpg" width="600" height="600"
                 loading="lazy" alt="Blood Town podcast cover art">
          </picture>
        </li>
        <!-- repeat for the remaining 12 slugs, same structure -->
      </ul>
    </section>
```

- [ ] **Step 4: Add showcase styles to section 6**

```css
/* ---------- 6. Showcase ---------- */
.showcase { padding-bottom: calc(var(--section-y) * 0.7); }
.showcase h2 { margin-top: 0.75rem; max-width: 18ch; }

.showcase-track {
  display: flex; gap: 1rem; list-style: none;
  margin: clamp(2rem, 4vw, 3rem) 0 0; padding: 0 var(--gutter);
  overflow-x: auto; scrollbar-width: none;
  will-change: transform;
}
.showcase-track::-webkit-scrollbar { display: none; }
.showcase-track li { flex: 0 0 clamp(120px, 15vw, 172px); }
.showcase-track img {
  border-radius: var(--radius);
  border: 1px solid var(--border);
  aspect-ratio: 1; object-fit: cover;
  transition: transform 0.25s;
}
.showcase-track li:hover img { transform: translateY(-4px); }
```

- [ ] **Step 5: Run the harness** → `15/15 checks passed`.

- [ ] **Step 6: Commit**

```bash
git add index.html styles.css tools/check.py
git commit -m "feat: showcase strip with all 13 podcast covers"
```

---

### Task 7: Podcast services (section 03)

**Files:**
- Modify: `index.html`, `styles.css`, `script.js`, `tools/check.py`

**Interfaces:**
- Consumes: `.wrap`, `.section`.
- Produces: `<section id="services">`; each card is `<article class="svc">` with `<button class="svc-toggle" aria-expanded="false" aria-controls="svc-N-body">` and `<div class="svc-body" id="svc-N-body" hidden>`. Task 9 reuses this exact pattern and the same JS handler.

- [ ] **Step 1: Add the failing checks**

```python
@check("all four podcast services present with verbatim copy")
def _services():
    html = read("index.html")
    assert 'id="services"' in html, "no #services section"
    for name in ("Podcast Editing", "Mixing", "Mastering", "Show Notes"):
        assert f">{name}<" in html, f"service card missing: {name}"
    for phrase in (
        "edit filler words, level the sound, and add intro/outro music",
        "balance the levels of the speakers, music etc",
        "consistent and industry-specific loudness",
        "Descriptions and links for each episode",
        "iZotope RX7",
    ):
        assert phrase in html, f"verbatim service copy missing: {phrase!r}"


@check("expandable cards are accessible buttons")
def _expanders():
    html = read("index.html")
    toggles = re.findall(r'<button[^>]*class="[^"]*svc-toggle[^"]*"[^>]*>', html)
    assert toggles, "no .svc-toggle buttons found"
    for tag in toggles:
        assert 'aria-expanded="false"' in tag, f"toggle missing aria-expanded: {tag[:80]}"
        assert "aria-controls=" in tag, f"toggle missing aria-controls: {tag[:80]}"
    ids = set(re.findall(r'\sid="([^"]+)"', html))
    for controls in re.findall(r'aria-controls="([^"]+)"', html):
        assert controls in ids, f'aria-controls="{controls}" has no matching id'
```

- [ ] **Step 2: Run to verify it fails** → FAIL `no #services section`.

- [ ] **Step 3: Add the section**

```html
    <section class="section services" id="services">
      <div class="wrap">
        <p class="label">Services</p>
        <h2>Podcast Services</h2>

        <div class="svc-grid">
          <article class="svc reveal">
            <h3>Podcast Editing</h3>
            <p>We take your raw audio and edit filler words, level the sound, and add intro/outro music.</p>
            <button class="svc-toggle" aria-expanded="false" aria-controls="svc-1-body">
              <span class="svc-toggle-label">What&rsquo;s included</span>
            </button>
            <div class="svc-body" id="svc-1-body" hidden>
              <p>We can take your raw audio and edit it down to a finished Podcast. Service includes &mdash;</p>
              <ul>
                <li>Editing dialogue for unwanted ums and ahs, long pauses, mis starts, mistakes etc.</li>
                <li>Levelling for consistency in volume.</li>
                <li>Adding intro and outro music or effects if required.</li>
                <li>Using high end noise reduction software ( iZotope RX7 ) if needed to remove noise.</li>
                <li>EQ&rsquo;ing and mastering the audio to bring it up to industry standard level of loudness.</li>
              </ul>
            </div>
          </article>

          <article class="svc reveal">
            <h3>Mixing</h3>
            <p>We will balance the levels of the speakers, music etc, and use FX to get everything sounding broadcast ready</p>
          </article>

          <article class="svc reveal">
            <h3>Mastering</h3>
            <p>Final touch on the audio for consistent and industry-specific loudness</p>
          </article>

          <article class="svc reveal">
            <h3>Show Notes</h3>
            <p>Descriptions and links for each episode</p>
          </article>
        </div>
      </div>
    </section>
```

- [ ] **Step 4: Add styles to section 7**

```css
/* ---------- 7. Services ---------- */
.services h2 { margin-top: 0.75rem; }

.svc-grid {
  display: grid; gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
  margin-top: clamp(2rem, 4vw, 3rem);
}

.svc {
  background: var(--paper-raised);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.6rem 1.5rem;
}
.svc h3 { margin-bottom: 0.6rem; }
.svc p { margin: 0; font-size: 0.94rem; }

.svc-toggle {
  margin-top: 1rem; padding: 0; cursor: pointer;
  background: none; border: 0;
  font-family: var(--font-mono); font-size: 0.68rem; font-weight: 600;
  letter-spacing: 0.14em; text-transform: uppercase; color: var(--accent);
}
.svc-toggle::after { content: " +"; }
.svc-toggle[aria-expanded="true"]::after { content: " –"; }
.svc-toggle:hover { color: var(--accent-deep); }

.svc-body { margin-top: 1rem; font-size: 0.9rem; }
.svc-body ul { margin: 0.75rem 0 0; padding-left: 1.1rem; }
.svc-body li { margin-bottom: 0.4rem; }
```

- [ ] **Step 5: Add the toggle handler to `script.js` section 2**

```js
/* ---------- 2. Card expansion ---------- */
(function expanders() {
  document.addEventListener("click", function (event) {
    var toggle = event.target.closest(".svc-toggle");
    if (!toggle) return;
    var body = document.getElementById(toggle.getAttribute("aria-controls"));
    if (!body) return;
    var open = toggle.getAttribute("aria-expanded") === "true";
    toggle.setAttribute("aria-expanded", open ? "false" : "true");
    body.hidden = open;
  });
})();
```

- [ ] **Step 6: Run the harness** → `17/17 checks passed`.

- [ ] **Step 7: Verify by keyboard**

Tab to "What's included", press Enter. The list expands and `aria-expanded` flips. Press Enter again to collapse.

- [ ] **Step 8: Commit**

```bash
git add index.html styles.css script.js tools/check.py
git commit -m "feat: podcast services with accessible expandable detail"
```

---

### Task 8: About (section 04)

**Files:**
- Modify: `index.html`, `styles.css`, `tools/check.py`

**Interfaces:**
- Consumes: `.wrap`, `.section`, `assets/portrait.*`.
- Produces: `<section id="about">` with `.about-media[data-parallax="0.06"]`.

- [ ] **Step 1: Add the failing check**

```python
@check("about section carries the verbatim bio")
def _about():
    html = read("index.html")
    assert 'id="about"' in html, "no #about section"
    assert "About Engin Hassan" in html, "about heading missing"
    for phrase in (
        "worked in audio editing and production for over 20 years",
        "narrative styling, editing, music integration, and production",
        "best tone and sound for their unique story",
    ):
        assert phrase in html, f"verbatim bio copy missing: {phrase!r}"
    assert "assets/portrait.webp" in html, "portrait not referenced"
```

- [ ] **Step 2: Run to verify it fails** → FAIL `no #about section`.

- [ ] **Step 3: Add the section**

```html
    <section class="section about" id="about">
      <div class="wrap about-grid">
        <div class="about-media" data-parallax="0.06">
          <picture>
            <source srcset="assets/portrait.webp" type="image/webp">
            <img src="assets/portrait.jpg" width="900" height="900" loading="lazy"
                 alt="Engin Hassan wearing headphones at his studio desk, an audio editing session on screen behind him">
          </picture>
        </div>
        <div class="about-copy">
          <p class="label">About</p>
          <h2>About Engin Hassan: Podcast Editor &amp; Audio Engineer</h2>
          <p>Engin has worked in audio editing and production for over 20 years.</p>
          <p>As a fellow creative, he brings his unique perspective and approach to narrative styling, editing, music integration, and production to each podcast episode.</p>
          <p>As a podcast editor, he synthesises his passion for the medium of podcasting with his rich skill set to ensure that each client achieves the best tone and sound for their unique story.</p>
        </div>
      </div>
    </section>
```

- [ ] **Step 4: Add styles to section 8**

```css
/* ---------- 8. About ---------- */
.about-grid {
  display: grid; grid-template-columns: 0.85fr 1.15fr;
  gap: clamp(2rem, 5vw, 4rem); align-items: center;
}
.about-media { border-radius: var(--radius); overflow: hidden; will-change: transform; }
.about-copy h2 { margin: 0.75rem 0 1.25rem; max-width: 20ch; }
.about-copy p + p { margin-top: 1rem; }
.about-copy p:not(.label) { max-width: var(--measure); }

@media (max-width: 860px) {
  .about-grid { grid-template-columns: 1fr; }
}
```

- [ ] **Step 5: Run the harness** → `18/18 checks passed`.

- [ ] **Step 6: Commit**

```bash
git add index.html styles.css tools/check.py
git commit -m "feat: about section with studio portrait"
```

---

### Task 9: Also offered (section 05)

**Files:**
- Modify: `index.html`, `styles.css`, `tools/check.py`

**Interfaces:**
- Consumes: `.band-ink`, the `.svc` / `.svc-toggle` / `.svc-body` pattern and handler from Task 7.
- Produces: `<section id="also-offered" class="band-ink">` with sub-anchors `#voice-over`, `#warping`, `#loops`.

- [ ] **Step 1: Add the failing check**

```python
@check("all three secondary services present with their own anchors")
def _also():
    html = read("index.html")
    assert 'id="also-offered"' in html, "no #also-offered section"
    assert "band-ink" in html, "secondary services must sit on the ink band"
    for anchor, name in (
        ("voice-over", "Voice Over Editing"),
        ("warping", "Track Warping / BPM Correction"),
        ("loops", "Loop / Sample Editing"),
    ):
        assert f'id="{anchor}"' in html, f"missing anchor: #{anchor}"
        assert name in html, f"missing service: {name}"
    for phrase in (
        "mouth clicks, plosives, loud breaths",
        "Ableton Live Warp Markers",
        "loop smoothly with no clips or clicks",
    ):
        assert phrase in html, f"verbatim secondary copy missing: {phrase!r}"
```

- [ ] **Step 2: Run to verify it fails** → FAIL `no #also-offered section`.

- [ ] **Step 3: Add the section**

```html
    <section class="section band-ink also" id="also-offered">
      <div class="wrap">
        <p class="label">Also Offered</p>
        <h2>Beyond podcasting</h2>

        <div class="also-grid">
          <article class="svc" id="voice-over">
            <h3>Voice Over Editing</h3>
            <p>Editing recorded voice for instructional video, audio courses, online lectures, webinars, presentations and adverts.</p>
            <button class="svc-toggle" aria-expanded="false" aria-controls="vo-body">
              <span class="svc-toggle-label">What&rsquo;s included</span>
            </button>
            <div class="svc-body" id="vo-body" hidden>
              <p>If you have recorded your voice for any of the following &mdash; instructional video, audio course, online lecture, webinar or presentation, advert &mdash; then we can edit this down so it&rsquo;s ready for use. We can do the following &mdash;</p>
              <ul>
                <li>Remove unwanted words, ums, ahs etc</li>
                <li>Remove long awkward pauses</li>
                <li>Remove mis-starts so only the correct take remains</li>
                <li>Remove mouth clicks, plosives, loud breaths</li>
                <li>Where possible remove unwanted noises that interfere with the recording</li>
              </ul>
            </div>
          </article>

          <article class="svc" id="warping">
            <h3>Track Warping / BPM Correction</h3>
            <p>Adding warp markers to non-dance or free-tempo tracks so they lock to a beat grid.</p>
            <button class="svc-toggle" aria-expanded="false" aria-controls="warp-body">
              <span class="svc-toggle-label">What&rsquo;s included</span>
            </button>
            <div class="svc-body" id="warp-body" hidden>
              <p>We specialise in adding Warp Markers ( align music and tempo to beat grid ) to pre dance music tracks or tracks without a fixed tempo i.e. most non dance music tracks. We will Warp track from beginning to end using Ableton Live Warp Markers so that is plays against a metronome or so you can mix it with dance tracks. Also happy to add warp markers to dance or more modern more sequenced quantised music.</p>
            </div>
          </article>

          <article class="svc" id="loops">
            <h3>Loop / Sample Editing</h3>
            <p>Pulling usable loops and one-shots out of live jams and long recordings.</p>
            <button class="svc-toggle" aria-expanded="false" aria-controls="loops-body">
              <span class="svc-toggle-label">What&rsquo;s included</span>
            </button>
            <div class="svc-body" id="loops-body" hidden>
              <p>A service to listen through pre recorded pieces of audio ( live jams or recordings or anything that you might wish to pull some loops or samples from for use in other tracks ) and create samples and loops from that audio. The process can involve the following &mdash;</p>
              <ul>
                <li>Listening through long sections of audio and pulling out good loops and one shots to be used later on.</li>
                <li>Smoothing out the loops so that they loop smoothly with no clips or clicks at beginning or end.</li>
                <li>Using warp markers in the clips if required so that the material is tight to the grid.</li>
                <li>Exporting the loops / one shots for use in sample packs or elsewhere.</li>
                <li>If required naming the samples as per the clients requirements</li>
              </ul>
            </div>
          </article>
        </div>
      </div>
    </section>
```

- [ ] **Step 4: Add styles to section 9**

```css
/* ---------- 9. Also offered ---------- */
.also .wrap { width: min(1000px, 100%); }
.also h2 { margin: 0.75rem 0 0; }

.also-grid {
  display: grid; gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  margin-top: clamp(2rem, 4vw, 3rem);
}
.also .svc {
  background: color-mix(in srgb, var(--paper) 6%, transparent);
  border-color: color-mix(in srgb, var(--paper) 15%, transparent);
}
.also .svc p { color: #C6C0B2; }
.also .svc-toggle { color: var(--accent-on-ink); }
.also .svc-toggle:hover { color: var(--paper); }
```

- [ ] **Step 5: Run the harness** → `19/19 checks passed`.

- [ ] **Step 6: Commit**

```bash
git add index.html styles.css tools/check.py
git commit -m "feat: secondary services on ink band with per-service anchors"
```

---

### Task 10: Testimonials (section 06)

**Files:**
- Modify: `index.html`, `styles.css`, `tools/check.py`

**Interfaces:**
- Consumes: `.wrap`, `.section`, `.reveal`.
- Produces: `<section id="testimonials">` with `<figure class="quote">` items.

- [ ] **Step 1: Add the failing check**

```python
@check("all six testimonials present and attributed")
def _testimonials():
    html = read("index.html")
    assert 'id="testimonials"' in html, "no #testimonials section"
    for who in ("Penny Dearmin", "Leslie Osborn", "Louise Rawlins Traynor",
                "Bryan Sheard", "Casey Rosengren", "n2oukdnb"):
        assert who in html, f"testimonial attribution missing: {who}"
    n = len(re.findall(r"<blockquote\b", html))
    assert n == 6, f"expected 6 blockquotes, found {n}"
```

- [ ] **Step 2: Run to verify it fails** → FAIL `no #testimonials section`.

- [ ] **Step 3: Add the section**

Six `<figure class="quote">` blocks. Quote text is verbatim from the spec; the pattern for each:

```html
    <section class="section testimonials" id="testimonials">
      <div class="wrap">
        <p class="label">Testimonials</p>
        <h2>What clients say</h2>

        <div class="quote-grid">
          <figure class="quote reveal">
            <blockquote>Engin is a consummate professional. He has elevated the sound and tone of my voice and brought home the authenticity I&rsquo;m trying to achieve in my storytelling. I hired him for the second season of my podcast, and I was so impressed with his communication skills and abilities, as well as being all-around fun to work with, that I asked him to remaster my first season. I cannot recommend him highly enough!</blockquote>
            <figcaption><span class="quote-who">Penny Dearmin</span>Creator and Host, A True Crime Podcast</figcaption>
          </figure>

          <figure class="quote reveal">
            <blockquote>Engin has been so great to work with! He responds in a timely manner, does great work and gives suggestions on how to make my Podcast better. I&rsquo;m so happy to have him, and trust him to give me the feedback I need when dealing with technical issues. He&rsquo;s been so helpful as I&rsquo;m recording my podcasts and I would trust him with my work anytime!</blockquote>
            <figcaption><span class="quote-who">Leslie Osborn</span>Host, Moms Get it Done Podcast</figcaption>
          </figure>

          <figure class="quote reveal">
            <blockquote>Working with Engin has been absolutely fantastic. He is incredibly talented and everything has turned out beyond my expectations! I feel like I landed on my feet with him! He understood the style I wanted from the very onset, and wasn&rsquo;t afraid to ask questions and offer his opinion, which I admire. If you are looking for a Podcast editor I cannot recommend Engin enough!</blockquote>
            <figcaption><span class="quote-who">Louise Rawlins Traynor</span>Host, The Celtic Ride Podcast</figcaption>
          </figure>

          <figure class="quote reveal">
            <blockquote>One of my go-to&rsquo;s for taking care of professional, industry standard edits during crunch time. He over delivers! Humbled to be considered a partner.</blockquote>
            <figcaption><span class="quote-who">Bryan Sheard</span>Professional voice over talent</figcaption>
          </figure>

          <figure class="quote reveal">
            <blockquote>Engin has been awesome to work with! His quality and service are second to none. He is easy to communicate with, has solid experience with podcast editing and gets things done fast! I have really enjoyed working with Engin and would recommend him to anyone with a podcast. Looking forward to continuing this relationship. Cheers!</blockquote>
            <figcaption><span class="quote-who">Casey Rosengren</span>Opendiv.org</figcaption>
          </figure>

          <figure class="quote reveal">
            <blockquote>Brilliant service, saved time for me warping stuff which I&rsquo;m not even that good at and which totally ruins my creative flow usually. Very well done on a difficult song to align to a steady beat.</blockquote>
            <figcaption><span class="quote-who">n2oukdnb</span>UK Drum n Bass producer</figcaption>
          </figure>
        </div>
      </div>
    </section>
```

- [ ] **Step 4: Add styles to section 10**

```css
/* ---------- 10. Testimonials ---------- */
.testimonials h2 { margin-top: 0.75rem; }

.quote-grid {
  columns: 3 280px; column-gap: 1rem;
  margin-top: clamp(2rem, 4vw, 3rem);
}
.quote {
  break-inside: avoid; margin: 0 0 1rem;
  background: var(--paper-raised);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.6rem 1.5rem;
}
.quote blockquote {
  margin: 0; font-family: var(--font-display); font-style: italic;
  font-size: 1.02rem; line-height: 1.5; color: var(--ink);
}
.quote blockquote::before { content: "\201C"; color: var(--accent); }
.quote blockquote::after { content: "\201D"; color: var(--accent); }
.quote figcaption {
  margin-top: 1rem; font-size: 0.8rem; color: var(--ink-faint);
}
.quote-who {
  display: block; font-weight: 600; color: var(--ink);
  font-size: 0.85rem; margin-bottom: 0.15rem;
}
```

- [ ] **Step 5: Run the harness** → `20/20 checks passed`.

- [ ] **Step 6: Commit**

```bash
git add index.html styles.css tools/check.py
git commit -m "feat: testimonials in staggered masonry"
```

---

### Task 11: Contact, footer, and the media card component

**Files:**
- Modify: `index.html`, `styles.css`, `script.js`, `tools/check.py`

**Interfaces:**
- Consumes: `.band-ink`, `.btn`.
- Produces: `<section id="contact" class="band-ink">`, `<footer>`, `.media-card` CSS (defined, unused), and the `copyToClipboard` behaviour bound to `[data-copy]`.

- [ ] **Step 1: Add the failing checks**

```python
@check("contact has placeholder email and phone in one marked block")
def _contact():
    html = read("index.html")
    assert 'id="contact"' in html, "no #contact section"
    assert "hello@editfadewarp.co.uk" in html, "placeholder email missing"
    assert "mailto:hello@editfadewarp.co.uk" in html, "email not a mailto link"
    assert "tel:" in html, "phone not a tel link"
    assert "CONTACT PLACEHOLDERS" in html, \
        "placeholder block must carry the CONTACT PLACEHOLDERS comment marker"
    assert "Replies within 24 hours" in html, "response promise missing"
    assert "discuss pricing" in html, "pricing note missing"


@check("no contact form anywhere")
def _no_form():
    html = read("index.html")
    assert "<form" not in html, "spec forbids a contact form"
    assert "<input" not in html, "spec forbids form inputs"


@check("media card component defined but unused")
def _media_card():
    css = read("styles.css")
    html = read("index.html")
    assert ".media-card" in css, "media card component not styled"
    assert 'class="media-card' not in html, \
        "media card must not be used at launch — it is a component for later"
```

- [ ] **Step 2: Run to verify it fails** → FAIL `no #contact section`.

- [ ] **Step 3: Add contact and footer**

```html
    <section class="section band-ink contact" id="contact">
      <div class="wrap contact-inner">
        <p class="label">Contact</p>
        <h2>Let&rsquo;s talk about <em>your show.</em></h2>
        <p class="contact-note">
          Please contact me with project requirements to discuss pricing.
          Replies within 24 hours.
        </p>

        <!-- CONTACT PLACEHOLDERS — swap both values for the real ones before launch.
             These are the only two placeholder values on the page. -->
        <div class="contact-details">
          <a class="contact-link" href="mailto:hello@editfadewarp.co.uk"
             data-copy="hello@editfadewarp.co.uk">hello@editfadewarp.co.uk</a>
          <a class="contact-link" href="tel:+440000000000"
             data-copy="+44 0000 000000">+44 0000 000000</a>
        </div>
        <!-- /CONTACT PLACEHOLDERS -->

        <p class="contact-copied" id="copy-status" role="status" aria-live="polite"></p>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="wrap footer-inner">
      <a class="wordmark" href="#home">
        <span class="wordmark-name">Edit<span class="wordmark-fade">Fade</span>Warp</span>
        <span class="wordmark-sub">Podcast Editing</span>
      </a>
      <p class="footer-copy">&copy; 2026 EditFadeWarp. All rights reserved.</p>
    </div>
  </footer>
```

- [ ] **Step 4: Add styles to sections 11 and 12**

```css
/* ---------- 11. Contact + footer ---------- */
.contact-inner { text-align: center; }
.contact-inner h2 { margin: 0.75rem auto 0; max-width: 16ch; }
.contact-note {
  margin: 1.25rem auto 0; max-width: 46ch; color: #C6C0B2;
}
.contact-details {
  display: flex; flex-wrap: wrap; justify-content: center;
  gap: 0.75rem 2rem; margin-top: 2.25rem;
}
.contact-link {
  font-family: var(--font-display);
  font-size: clamp(1.25rem, 1rem + 1.4vw, 2rem);
  color: var(--paper); text-decoration: none;
  border-bottom: 1px solid color-mix(in srgb, var(--paper) 30%, transparent);
}
.contact-link:hover { color: var(--accent-on-ink); border-bottom-color: var(--accent-on-ink); }
.contact-copied {
  min-height: 1.4em; margin: 1rem 0 0;
  font-family: var(--font-mono); font-size: 0.7rem;
  letter-spacing: 0.14em; text-transform: uppercase; color: var(--accent-on-ink);
}

.footer { border-top: 1px solid var(--border); padding-block: 2.5rem; }
.footer-inner {
  display: flex; flex-wrap: wrap; gap: 1rem;
  align-items: center; justify-content: space-between;
}
.footer-copy { margin: 0; font-size: 0.8rem; color: var(--ink-faint); }

/* ---------- 12. Media card (component — unused at launch) ----------
   Drop one of these into any section when a SoundCloud or YouTube embed
   is ready. Set data-embed to the iframe URL; click-to-play keeps the
   third-party iframe off the page until the visitor asks for it.

   <div class="media-card" data-embed="https://www.youtube.com/embed/ID">
     <button class="media-card-play">Play episode</button>
   </div>
*/
.media-card {
  position: relative; aspect-ratio: 16 / 9;
  background: var(--accent-tint);
  border: 1px solid var(--border); border-radius: var(--radius);
  overflow: hidden;
}
.media-card[data-audio] { aspect-ratio: auto; min-height: 166px; }
.media-card iframe { width: 100%; height: 100%; border: 0; display: block; }
.media-card-play {
  position: absolute; inset: 0; width: 100%; cursor: pointer;
  background: none; border: 0;
  font-family: var(--font-mono); font-size: 0.75rem; font-weight: 600;
  letter-spacing: 0.14em; text-transform: uppercase; color: var(--accent);
}
.media-card-play:hover { background: color-mix(in srgb, var(--accent) 8%, transparent); }
```

- [ ] **Step 5: Add clipboard behaviour to `script.js` section 2b**

```js
/* ---------- 2b. Copy contact details ---------- */
(function copyContact() {
  var status = document.getElementById("copy-status");
  document.addEventListener("click", function (event) {
    var link = event.target.closest("[data-copy]");
    if (!link || !navigator.clipboard) return;
    event.preventDefault();
    navigator.clipboard.writeText(link.getAttribute("data-copy")).then(function () {
      if (status) status.textContent = "Copied to clipboard";
    }, function () {
      window.location.href = link.getAttribute("href");
    });
  });
})();
```

- [ ] **Step 6: Run the harness** → `23/23 checks passed`.

- [ ] **Step 7: Commit**

```bash
git add index.html styles.css script.js tools/check.py
git commit -m "feat: contact band, footer, and reusable media embed card"
```

---

### Task 12: Motion — reveals and parallax

**Files:**
- Modify: `script.js`, `styles.css`, `tools/check.py`

**Interfaces:**
- Consumes: `[data-parallax]` (hero, about), `[data-parallax-x]` (showcase), `.reveal` (services, testimonials).
- Produces: no new interfaces. Motion is additive only.

- [ ] **Step 1: Add the failing motion checks**

```python
@check("motion respects prefers-reduced-motion and mobile")
def _motion():
    css = read("styles.css")
    js = read("script.js")
    assert "prefers-reduced-motion" in css, "no reduced-motion media query in CSS"
    assert "prefers-reduced-motion" in js, "JS does not check prefers-reduced-motion"
    assert "768" in js, "JS does not gate parallax below 768px"
    assert "requestAnimationFrame" in js, "scroll work must be rAF-throttled"


@check("reveal targets exist and default to visible without JS")
def _reveal():
    html = read("index.html")
    css = read("styles.css")
    assert 'class="svc reveal"' in html or "reveal" in html, "no .reveal elements"
    assert ".js-motion .reveal" in css, \
        "reveal must only hide when JS has flagged motion support"
```

- [ ] **Step 2: Run to verify it fails** → FAIL `no reduced-motion media query in CSS`.

- [ ] **Step 3: Add motion CSS as section 13**

Elements are visible by default; they only start hidden once JS adds `.js-motion` to `<html>`. Without JS, or with reduced motion, nothing is ever hidden.

```css
/* ---------- 13. Motion + responsive ---------- */
.js-motion .reveal {
  opacity: 0;
  transform: translateY(18px);
  transition: opacity 0.6s ease, transform 0.6s ease;
}
.js-motion .reveal.is-visible { opacity: 1; transform: none; }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.001ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.001ms !important;
    scroll-behavior: auto !important;
  }
  .js-motion .reveal { opacity: 1; transform: none; }
}

html { scroll-behavior: smooth; scroll-padding-top: 6rem; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
```

- [ ] **Step 4: Add reveals and parallax to `script.js` sections 3 and 4**

```js
/* ---------- 3. Scroll reveals ---------- */
var REDUCED = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
var NARROW = window.matchMedia("(max-width: 768px)").matches;
var MOTION_OK = !REDUCED && "IntersectionObserver" in window;

(function reveals() {
  if (!MOTION_OK) return;
  document.documentElement.classList.add("js-motion");

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry, index) {
      if (!entry.isIntersecting) return;
      var el = entry.target;
      setTimeout(function () { el.classList.add("is-visible"); }, index * 70);
      observer.unobserve(el);
    });
  }, { rootMargin: "0px 0px -10% 0px", threshold: 0.1 });

  document.querySelectorAll(".reveal").forEach(function (el) {
    observer.observe(el);
  });
})();

/* ---------- 4. Parallax ---------- */
(function parallax() {
  if (!MOTION_OK || NARROW) return;

  var vertical = Array.prototype.slice.call(document.querySelectorAll("[data-parallax]"));
  var horizontal = Array.prototype.slice.call(document.querySelectorAll("[data-parallax-x]"));
  if (!vertical.length && !horizontal.length) return;

  var ticking = false;

  function frame() {
    var viewport = window.innerHeight;

    vertical.forEach(function (el) {
      var rect = el.getBoundingClientRect();
      if (rect.bottom < 0 || rect.top > viewport) return;
      var progress = (rect.top + rect.height / 2 - viewport / 2) / viewport;
      var strength = parseFloat(el.getAttribute("data-parallax")) || 0;
      el.style.transform = "translate3d(0," + (-progress * strength * 100).toFixed(2) + "px,0)";
    });

    horizontal.forEach(function (el) {
      var rect = el.getBoundingClientRect();
      if (rect.bottom < 0 || rect.top > viewport) return;
      var progress = (rect.top + rect.height / 2 - viewport / 2) / viewport;
      var strength = parseFloat(el.getAttribute("data-parallax-x")) || 0;
      el.style.transform = "translate3d(" + (-progress * strength * 300).toFixed(2) + "px,0,0)";
    });

    ticking = false;
  }

  window.addEventListener("scroll", function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(frame);
  }, { passive: true });

  window.addEventListener("resize", function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(frame);
  }, { passive: true });

  frame();
})();
```

- [ ] **Step 5: Run the harness** → `25/25 checks passed`.

- [ ] **Step 6: Verify motion behaviour**

1. Scroll the page — hero photo drifts slower than the copy, covers slide sideways, service and testimonial cards rise in.
2. Enable OS "reduce motion", reload. Nothing animates and **all content is visible**.
3. Disable JavaScript, reload. All content is visible.
4. Narrow to 375px — no parallax transforms applied, no horizontal scrollbar.

- [ ] **Step 7: Commit**

```bash
git add script.js styles.css tools/check.py
git commit -m "feat: scroll reveals and parallax, fully guarded"
```

---

### Task 13: Deployment files and launch verification

**Files:**
- Create: `_redirects`, `_headers`, `robots.txt`, `sitemap.xml`, `favicon.svg`
- Modify: `tools/check.py`

**Interfaces:**
- Consumes: the section ids from Tasks 5–11.
- Produces: the deployable artefact.

- [ ] **Step 1: Add the failing deployment checks**

```python
OLD_URLS = [
    "/services/podcast-editing/",
    "/services/voice-over-editing/",
    "/services/loop-sample-editing/",
    "/services/track-warping-bpm-correction/",
    "/testimonials/",
    "/contact/",
]


@check("every old WordPress URL is redirected")
def _redirects():
    text = read("_redirects")
    html = read("index.html")
    ids = set(re.findall(r'\sid="([^"]+)"', html))
    for old in OLD_URLS:
        line = next((l for l in text.splitlines() if l.split()[:1] == [old]), None)
        assert line, f"no redirect for {old}"
        parts = line.split()
        assert len(parts) >= 3 and parts[2] == "301", f"redirect for {old} must be 301"
        target = parts[1]
        if "#" in target:
            anchor = target.split("#", 1)[1]
            assert anchor in ids, f"{old} redirects to #{anchor}, which has no id"
    assert "/blog/*" in text, "no /blog/* redirect"


@check("favicon does not rely on gradient text")
def _favicon():
    svg = read("favicon.svg")
    assert "background-clip" not in svg, \
        "favicon must use flat colour — background-clip:text does not render in a favicon"


@check("deployment metadata present")
def _deploy_meta():
    assert "Sitemap:" in read("robots.txt"), "robots.txt missing Sitemap line"
    assert "editfadewarp.co.uk" in read("sitemap.xml"), "sitemap missing canonical URL"
    assert "Cache-Control" in read("_headers"), "_headers missing Cache-Control"
```

- [ ] **Step 2: Run to verify it fails** → FAIL `missing file: _redirects`.

- [ ] **Step 3: Write `_redirects`**

```
/services/podcast-editing/               /#services       301
/services/voice-over-editing/            /#voice-over     301
/services/loop-sample-editing/           /#loops          301
/services/track-warping-bpm-correction/  /#warping        301
/services/                               /#services       301
/testimonials/                           /#testimonials   301
/contact/                                /#contact        301
/blog/*                                  /                301
/*                                       /                301
```

Cloudflare Pages serves a matching static asset before consulting this file, so the catch-all cannot loop on `/`.

- [ ] **Step 4: Write `_headers`**

```
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: geolocation=(), microphone=(), camera=()

/assets/*
  Cache-Control: public, max-age=31536000, immutable

/styles.css
  Cache-Control: public, max-age=3600

/script.js
  Cache-Control: public, max-age=3600
```

- [ ] **Step 5: Write `robots.txt`, `sitemap.xml`, `favicon.svg`**

`robots.txt`:

```
User-agent: *
Allow: /

Sitemap: https://editfadewarp.co.uk/sitemap.xml
```

`sitemap.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://editfadewarp.co.uk/</loc>
    <lastmod>2026-08-28</lastmod>
    <changefreq>monthly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
```

`favicon.svg` — flat colour, since `background-clip: text` will not render here:

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="12" fill="#17150F"/>
  <text x="32" y="43" text-anchor="middle"
        font-family="Georgia, serif" font-size="30" fill="#F6F3ED">E<tspan fill="#E8763F">F</tspan>W</text>
</svg>
```

- [ ] **Step 6: Run the harness** → `28/28 checks passed`.

- [ ] **Step 7: Full launch verification**

1. `python3 tools/check.py` — all pass.
2. Serve locally and click every nav link and every anchor:
   ```bash
   python3 -m http.server 8000
   ```
   Visit `http://localhost:8000/`.
3. Confirm at 1440px, 1024px, 768px and 375px: no horizontal scrollbar at any width.
4. Confirm keyboard-only: skip link works, all four expanders open, focus is always visible.
5. Confirm the page loads with **zero third-party network requests** (DevTools → Network, filter by domain).

- [ ] **Step 8: Commit**

```bash
git add _redirects _headers robots.txt sitemap.xml favicon.svg tools/check.py
git commit -m "feat: Cloudflare Pages deployment config and launch checks"
```

- [ ] **Step 9: Deploy**

Cloudflare Pages → Create project → Direct Upload (or connect the git remote). **Build command: none. Output directory: `/` (project root).** Verify the deployed preview URL, then point DNS at it.

---

## Post-Launch Swaps

Each is a one-line edit; none requires a redesign.

| Swap | Where |
|---|---|
| Real email | `index.html`, `CONTACT PLACEHOLDERS` block (2 places: `href` and `data-copy`) |
| Real phone | `index.html`, `CONTACT PLACEHOLDERS` block (2 places) |
| Engin's own hero photo | Replace `assets/hero.{webp,jpg}`, keep 1400×1600 |
| First SoundCloud/YouTube embed | Copy the `.media-card` snippet from `styles.css` section 12 into any section |
