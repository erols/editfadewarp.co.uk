# EditFadeWarp — Launch Checklist

Everything still outstanding on `feat/single-page-redesign`. The site is complete and all 29 automated checks pass (`python3 tools/check.py`), but these items need a human before it goes live.

## Blocking — must be done before launch

**1. Replace the two contact placeholders.**
They live in one marked block in `index.html` — search for `CONTACT PLACEHOLDERS`.
- The email is currently `hello@editfadewarp.co.uk`, which does not resolve.
- The phone is deliberately rendered as non-clickable dotted placeholder text, so nobody taps it and calls nothing. Once you have a real number, restore it as a link:
  ```html
  <a class="contact-link" href="tel:+44XXXXXXXXXX" data-copy="+44 XXXX XXXXXX">+44 XXXX XXXXXX</a>
  ```
  Then remove the `assert "tel:+440000000000" not in html` line from `_contact` in `tools/check.py`.

Your current WordPress site publishes neither an email nor a phone number, which is why these had to be invented. Until they are real, the page has no working way to contact you.

**2. Replace the hero photograph.**
`assets/hero.{webp,jpg}` is an Unsplash stock image of someone who is not you, at a microphone that is not yours. The Unsplash licence permits commercial use with no attribution, so there is no legal blocker — but it does not convey a model release, and the alt text describes an identifiable person. Shoot your own mic and desk; the layout takes a 1400×1600 portrait crop directly.

**3. Nobody has seen this page in a browser.**
The browser extension was not connected during the build, so every visual claim rests on static analysis. Before launch, open it and check, in this order:
   1. The nav **Get Started** button at rest and on hover, above 861px. This had a cascade bug that made it invisible on hover; it is fixed, but it is the fix most worth seeing.
   2. Scroll slowly past the podcast-cover strip at ~1440px, watching for a horizontal scrollbar.
   3. The contact email colour and its hover state.
   4. Resize across 860px in both directions — nav collapse, hero/about stacking and parallax all switch there, and the resize path has never been exercised live.
   5. Confirm no service or testimonial card is ever stuck invisible, including with "reduce motion" enabled, where all ten must appear immediately.

## Recommended soon

- **Sign off the new copy.** These strings are not from your old site: the hero kicker `PODCAST EDITING · AUDIO & VIDEO`, the trust row `20+ YEARS · 13 SHOWS · REPLY IN 24H`, the "See the work" button, the headings "Beyond podcasting" and "What clients say", and the one-line summaries on the three secondary service cards.
- **The meta description says "Audio and video podcast editing."** That is the sentence Google quotes. You asked for video not to be a separate service; it is confined to the hero kicker everywhere else, but this is the most public place it appears. Your call.
- **Social share image.** `og:image` currently points at the 7:8 hero, which social platforms crop to roughly 1.91:1 and will cut badly. A 1200×630 image would fix it.
- **Old service URLs land on collapsed cards.** `/services/voice-over-editing/` now scrolls to a card whose full copy sits behind a "What's included" toggle. Inbound search traffic gets a one-liner. A small script could auto-open the targeted card.
- **JSON-LD has no address**, which Google's Rich Results Test flags. Needs a decision about publishing one.
- **No `favicon.ico`** — browsers request it and get a 404. The SVG covers modern browsers.

## Deferred, genuinely fine to leave

Thirteen minor findings were reviewed and judged safe to defer: dev-tooling roughness in `tools/`, brittle substring assertions in the check harness, screen readers announcing decorative quote marks, no Escape-to-close on the mobile menu (it is a disclosure, not a modal), and the scroll-reveal stagger only being visible on fast scrolls. None affect a visitor.

## Deploying

Cloudflare Pages, **no build command**, output directory `/`. `_redirects` and `_headers` must sit at the deploy root to be read.

Two things to know:
- `_redirects` shields `CLAUDE.md`, `docs/*` and `tools/*` from being served publicly. Do not remove those three rules — without them your internal spec and plan are readable at `editfadewarp.co.uk/docs/...`.
- `tools/fetch_assets.py` pulls images from the live WordPress site. Once DNS points at Cloudflare, that source is gone. Everything it fetched is already committed, so you will not need it again.
