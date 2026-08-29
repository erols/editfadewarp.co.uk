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


@check("single h1")
def _one_h1():
    n = len(re.findall(r"<h1\b", read("index.html")))
    assert n == 1, f"expected exactly 1 <h1>, found {n}"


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
    "e17-art-trail", "cedar-lewisohn-stories", "wisconsin-legends",
    "built-tough", "in-between-charges", "business-owners-journey",
    "did-ya-know", "french-culture-podcast", "age-tech-innovators",
    "net-effective", "skipping-stones",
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


@check("all 15 covers present as webp + jpg")
def _covers():
    assert len(COVERS) == 15, f"expected 15 cover slugs, got {len(COVERS)}"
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
        "--ink-label": "#6B6559", "--accent": "#C2410C", "--accent-deep": "#9A330A",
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
        ("--ink-label", "--paper", 4.5, "mono label on paper"),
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


@check("hero carries spec copy")
def _hero():
    html = read("index.html")
    assert 'id="home"' in html, "no #home section"
    assert "Let&rsquo;s bring your" in html, "hero tagline missing"
    assert "to life" in html, "hero tagline incomplete"
    assert "PODCAST EDITING" in html.upper(), "hero kicker missing"
    assert "personalised attention" in html, "hero lede missing"
    assert "hero-meta" not in html, "the 20+ years / 13 shows trust row was removed"
    # Audio Restoration is still not a separate offer — it lives inside
    # Podcast Audio Editing as the iZotope RX bullet.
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


@check("showcase contains all 15 covers, in a carousel")
def _showcase():
    html = read("index.html")
    assert 'id="showcase"' in html, "no #showcase section"
    for slug in COVERS:
        assert f"assets/covers/{slug}.webp" in html, f"cover not referenced: {slug}"
    assert "podcasts that we&rsquo;ve worked on" in html \
        or "podcasts that we've worked on" in html, "showcase heading copy missing"
    assert 'tabindex="0"' in html, \
        "showcase track must be keyboard-focusable (WCAG 2.1.1)"
    assert 'aria-label="Podcast cover artwork"' in html, \
        "showcase track needs an accessible name"
    # The strip is a carousel inside .wrap, not a full-bleed parallax drift.
    assert "data-carousel-prev" in html and "data-carousel-next" in html, \
        "carousel needs both arrow controls"
    assert 'aria-label="Previous covers"' in html \
        and 'aria-label="Next covers"' in html, \
        "carousel arrows need accessible names"
    assert "data-parallax-x" not in html, \
        "showcase no longer drifts — the carousel owns horizontal movement"
    assert html.index('class="wrap"', html.index('id="showcase"')) \
        < html.index('class="showcase-track"'), \
        "carousel must sit inside .wrap so it matches the page content width"


@check("all four podcast services present with verbatim copy")
def _services():
    html = read("index.html")
    assert 'id="services"' in html, "no #services section"
    for name in ("Podcast Audio Editing", "Podcast Video Editing",
                 "Short Form Social Media Clips", "Show Notes"):
        assert f">{name}<" in html, f"service card missing: {name}"
    for name in ("Mixing", "Mastering"):
        assert f">{name}<" not in html, f"withdrawn service still listed: {name}"
    for phrase in (
        "edit filler words, level the sound, and add intro/outro music",
        "full video edit from your multi or single cam footage",
        "short-form social media clips for your episodes",
        "SEO Optimised show notes for your episodes.",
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


@check("all six testimonials present and attributed")
def _testimonials():
    html = read("index.html")
    assert 'id="testimonials"' in html, "no #testimonials section"
    for who in ("Penny Dearmin", "Louise Rawlins Traynor", "Matt Black",
                "Courtney Traub", "Casey Rosengren", "Age Tech Innovators"):
        assert who in html, f"testimonial attribution missing: {who}"
    for who in ("Leslie Osborn", "Bryan Sheard", "n2oukdnb"):
        assert who not in html, f"withdrawn testimonial still present: {who}"
    n = len(re.findall(r"<blockquote\b", html))
    assert n == 6, f"expected 6 blockquotes, found {n}"


@check("contact offers exactly one route: the email address")
def _contact():
    html = read("index.html")
    assert 'id="contact"' in html, "no #contact section"
    assert "info@editfadewarp.co.uk" in html, "contact email missing"
    assert "mailto:info@editfadewarp.co.uk" in html, "email not a mailto link"
    assert "tel:" not in html, "no phone number is published — nothing should link to tel:"
    assert "contact-link-pending" not in html, "the phone placeholder was removed"
    assert "CONTACT DETAILS" in html, \
        "contact block must carry the CONTACT DETAILS comment marker"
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


@check("every in-page anchor resolves to an id")
def _anchors():
    html = read("index.html")
    ids = set(re.findall(r'\sid="([^"]+)"', html))
    for href in re.findall(r'href="#([^"]+)"', html):
        assert href in ids, f'href="#{href}" has no matching id'


@check("motion respects prefers-reduced-motion and mobile")
def _motion():
    css = read("styles.css")
    js = read("script.js")
    assert "prefers-reduced-motion" in css, "no reduced-motion media query in CSS"
    assert "prefers-reduced-motion" in js, "JS does not check prefers-reduced-motion"
    assert "860" in js, "JS parallax gate must align with the 860px CSS layout breakpoint"
    assert "NARROW_QUERY.matches" in js, "parallax width gate must be evaluated per frame, not once at load"
    assert "requestAnimationFrame" in js, "scroll work must be rAF-throttled"


@check("reveal targets exist and default to visible without JS")
def _reveal():
    html = read("index.html")
    css = read("styles.css")
    assert 'class="svc reveal"' in html or "reveal" in html, "no .reveal elements"
    assert ".js-motion .reveal" in css, \
        "reveal must only hide when JS has flagged motion support"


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
    for line in text.splitlines():
        parts = line.split()
        if parts and parts[0] == "/*":
            raise AssertionError(
                "bare /* catch-all redirects every asset request on Cloudflare Pages "
                "(redirects are followed even when a static asset matches) — remove it"
            )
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


@check("internal docs and tooling are not publicly reachable")
def _private_paths():
    text = read("_redirects")
    for path in ("/CLAUDE.md", "/docs/*", "/tools/*"):
        assert any(l.split()[:1] == [path] for l in text.splitlines()), \
            f"no redirect shielding {path} — it would be served publicly"


if __name__ == "__main__":
    sys.exit(main())
