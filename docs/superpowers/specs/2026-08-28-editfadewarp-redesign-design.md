# EditFadeWarp — Single-Page Redesign

**Date:** 2026-08-28
**Status:** Approved design, ready for implementation planning

## Goal

Replace the WordPress site at editfadewarp.co.uk with a single static page, deployed on Cloudflare Pages. The design should read as professional and creative, with a technical audio bent. Podcast editing must dominate the landing view; the other services stay on the page but sit below it.

All service and testimonial copy is carried over from the existing site verbatim. No new services are invented. A small amount of new connective text is required by the new layout — it is listed in full under "New Copy" below so nothing is smuggled in unreviewed.

## Non-Goals

- No blog, no search.
- No contact form. No server-side code of any kind.
- No CMS, no build step, no framework.
- No Audio Restoration service page. It is not on the current site; the iZotope RX capability stays where it already lives, as a bullet inside Podcast Editing.
- No Audio Restoration service page; the iZotope RX capability stays as a bullet inside Podcast Audio Editing.
- No SoundCloud or YouTube embeds yet. A reusable card component is built for them; it is used nowhere at launch.

## Audience

Primary: podcasters. Secondary, reachable by anchor link: voice-over clients, DJs and musicians needing track warping or loop/sample prep.

## Visual System

**Direction:** warm editorial. Bone paper, ink type, a single burnt-orange accent. Chosen over a dark studio treatment and a spectral-technical treatment.

### Palette

| Token | Value | Use |
|---|---|---|
| `--paper` | `#F6F3ED` | Page ground |
| `--paper-raised` | `#FBF9F5` | Cards |
| `--border` | `#E2DDD2` | Hairlines |
| `--ink` | `#17150F` | Headings, dark bands |
| `--ink-muted` | `#57513F` | Body copy |
| `--ink-faint` | `#6B6559` | Small secondary text |
| `--ink-label` | `#6B6559` | Uppercase mono labels only (≥12px) |
| `--accent` | `#C2410C` | Accent, links, italic emphasis |
| `--accent-deep` | `#9A330A` | Hover |
| `--accent-tint` | `#FBF4EF` | Accent card grounds |

`--ink-label` is 5.21:1 against paper. An earlier value (#8A8172, 3.47:1) was rejected: it was justified as acceptable for "large" uppercase labels, but WCAG large text means ≥24px (or ≥18.66px bold), and every label on this page is smaller than that.

### Type

Self-hosted `woff2`, subset to Latin. Self-hosted rather than Google's CDN — avoids a third-party request on every load and the GDPR question that comes with it for a UK business.

- **Display:** Fraunces — headings, the wordmark, italic emphasis.
- **Body/UI:** Inter — paragraphs, buttons, navigation.
- **Technical labels:** IBM Plex Mono — kickers, section numbers, metadata.

Headings use the italic cut of Fraunces for the accented phrase (`story *to life.*`).

### Wordmark

Serif `EditFadeWarp` with "Fade" rendered in a left-to-right gradient from `--ink` to ~28% opacity, so the word visibly fades. "Warp" stays in ink. Beneath it, `PODCAST EDITING` in mono at wide tracking.

No square monogram at launch. A flat-colour, non-gradient variant is required for the favicon and any dark-ground placement, since `background-clip: text` will not render there.

### Motion

Parallax is decoration and never load-bearing. Content is fully readable with all motion disabled.

- Hero photo translates slower than the hero copy.
- Showcase covers scroll in a carousel driven by arrow controls, not by page scroll.
- Service and testimonial cards fade and rise on entry, lightly staggered.
- About portrait scales up slightly on approach.

Implementation: `IntersectionObserver` for reveals, one `requestAnimationFrame`-throttled scroll handler driving `transform: translate3d()`. No animation of layout properties. No libraries.

Disabled entirely under `prefers-reduced-motion: reduce` and below 768px.

## Page Structure

Sticky nav, seven sections, footer. Section IDs are anchor targets and redirect destinations.

### Nav
Wordmark left; Home / Services / Testimonials / Contact right, plus a "Get Started" button. Transparent over the hero, gaining a paper background and hairline border once scrolled past it. Collapses to a toggle below 768px.

### 01 — Hero `#home`
Split: copy left, photograph right.

- Kicker: `PODCAST EDITING · AUDIO & VIDEO`
- Heading: "Let's bring your story *to life!*"
- Lede: "Clients of EditFadeWarp receive personalised attention that starts with the first contact. Engin ensures that a client's vision for their podcast is achieved with clear communication throughout the editing process."
- Buttons: "Get Started" → `#contact`; "See the work" → `#showcase`
- Photo: a host at a podcast microphone. Unsplash placeholder at launch, to be replaced with Engin's own mic/desk photograph.

### 02 — Showcase `#showcase`
Heading: "Here are a few podcasts that we've worked on". 15 real cover images in a **carousel** constrained to the same `.wrap` width as every other section, with a previous/next arrow either side. Arrows scroll by whole covers, a near-full page at a time, and disable at each end. The track stays swipeable and scroll-snapped, so touch and keyboard both work without the arrows.

Earlier this was a full-bleed row that drifted horizontally on scroll; that read as broken on desktop, where it visibly overran the content column. The horizontal parallax is gone.

Blood Town · Changing Places · The Open Div · The Celtic Ride · E17 Art Trail · Cedar Lewisohn Stories · Wisconsin Legends · Built Tough · In-between Charges · Business Owners Journey · Did Ya Know · French Culture Podcast · Age Tech Innovators · Net Effective · Skipping Stones

### 03 — Podcast Services `#services`
Heading: "Podcast Services". Four cards, expanding in place to reveal the detail list.

| Card | Summary |
|---|---|
| Podcast Audio Editing | "We take your raw audio and edit filler words, level the sound, and add intro/outro music." |
| Podcast Video Editing | "We provide a full video edit from your multi or single cam footage. We can add lower thirds, and any intro/outro graphics or animations you may wish to provide. We can work with video from any source, i.e. Riverside, Zoom, or your own camera footage. Editing within Riverside also available." |
| Short Form Social Media Clips | "We can provide a series of short-form social media clips for your episodes. Optimised for YouTube, TikTok, Reels, LinkedIn. Or Audiograms for audio only podcasts." |
| Show Notes | "SEO Optimised show notes for your episodes." |

Mixing and Mastering were withdrawn as separate cards. Mastering survives as a bullet inside Podcast Audio Editing, which is where the existing detail copy already put it.

Podcast Audio Editing expands to its full existing detail list:

> We can take your raw audio and edit it down to a finished Podcast. Service includes —
> - Editing dialogue for unwanted ums and ahs, long pauses, mis starts, mistakes etc.
> - Levelling for consistency in volume.
> - Adding intro and outro music or effects if required.
> - Using high end noise reduction software ( iZotope RX7 ) if needed to remove noise.
> - EQ'ing and mastering the audio to bring it up to industry standard level of loudness.

### 04 — About `#about`
Portrait (existing photo: headphones, Ableton on screen) beside the heading "About Engin Hassan: Podcast Editor & Audio Engineer" and the existing three-paragraph bio:

> Engin has worked in audio editing and production for over 20 years.
> As a fellow creative, he brings his unique perspective and approach to narrative styling, editing, music integration, and production to each podcast episode.
> As a podcast editor, he synthesises his passion for the medium of podcasting with his rich skill set to ensure that each client achieves the best tone and sound for their unique story.

### 05 — Also Offered `#also-offered`
Deliberately quieter: narrower column on an ink ground. Three cards, each expanding to its existing service-page copy, each with its own anchor so clients can be linked straight to it.

- **Voice Over Editing** `#voice-over` — for instructional video, audio course, online lecture, webinar or presentation, advert. Removes unwanted words and ums, long pauses, mis-starts, mouth clicks, plosives, loud breaths, and interfering noise.
- **Track Warping / BPM Correction** `#warping` — Ableton Live warp markers added across non-dance or free-tempo tracks so they play to a metronome or mix with dance tracks. Also offered for already-quantised material.
- **Loop / Sample Editing** `#loops` — pulling loops and one-shots from live jams or recordings, smoothing loop points, warping to grid, exporting and naming to the client's spec.

### 06 — Testimonials `#testimonials`
Six quotes, verbatim, in a staggered masonry layout.

1. **Penny Dearmin**, Creator and Host — A True Crime Podcast
2. **Louise Rawlins Traynor**, Host — The Celtic Ride Podcast
3. **Matt Black**, Coldcut
4. **Courtney Traub**, The French Culture Podcast
5. **Casey Rosengren**, Opendiv.org
6. **Age Tech Innovators**, Podcast team

Leslie Osborn, Bryan Sheard and n2oukdnb were withdrawn at the owner's request. Note that this removes the only testimonials evidencing the voice-over and track-warping services in `#also-offered`.

### 07 — Contact `#contact`
Full-bleed ink panel. No form.

- Heading: "Let's talk about your show."
- Email: `info@editfadewarp.co.uk`
- Phone placeholder: `+44 ····· ······`
- Note: "Please contact me with project requirements to discuss pricing. Replies within 24 hours."
- Click-to-copy on both email and phone.

The email is real. **The phone number is still a placeholder** — both live in one clearly-commented block in `index.html` so either can be swapped in a single edit.

### Footer
Wordmark, copyright, and room for social links when they exist.

## New Copy

Everything the new layout adds that is not on the current site. Needs sign-off before launch:

| String | Where |
|---|---|
| `PODCAST EDITING · AUDIO & VIDEO` | Hero kicker |
| "See the work" | Hero secondary button |
| "Also Offered" | Section 05 heading |
| "Let's talk about your show." | Contact heading |

Everything else — tagline, lede, bio, all four podcast service descriptions, all three secondary service descriptions, all six testimonials, the pricing note — is the existing site's wording, unchanged.

## Media Embed Card (component, unused at launch)

A bordered card matching the palette, sized for a SoundCloud player or a 16:9 YouTube frame. Lazy-loaded, click-to-play against a poster image so no third-party iframe loads until the visitor asks for it.

Built and documented but placed nowhere. Later it drops into Showcase, a service card, or beside a testimonial without any layout change.

## Technical Architecture

Static files, no build step, no dependencies.

```
index.html      # all markup, content, and the contact placeholder block
styles.css      # design tokens as custom properties, then sections in page order
script.js       # nav state, card expand/collapse, IntersectionObserver reveals, parallax
_redirects      # old WordPress URLs → new anchors
_headers        # cache and security headers
robots.txt
sitemap.xml
favicon.svg
assets/
  fonts/        # subset woff2
  covers/       # 15 show covers, webp + jpg fallback
  portrait.*    # Engin at the desk
  hero.*        # host at mic
```

Separate CSS and JS rather than one inline file: the page still deploys as a drag-and-drop, but stylesheet and script cache independently of the HTML, and future edits stay navigable.

### Assets

All images are pulled from the existing WordPress uploads, resized, converted to WebP with JPEG fallbacks via `<picture>`, and given explicit `width`/`height` to prevent layout shift. Everything below the fold is `loading="lazy"`.

### Redirects

The current site has real URLs that may hold inbound links and rankings. `_redirects` maps each to its new anchor (301):

```
/services/podcast-editing/            /#services        301
/services/voice-over-editing/         /#voice-over      301
/services/loop-sample-editing/        /#loops           301
/services/track-warping-bpm-correction/  /#warping      301
/testimonials/                        /#testimonials    301
/contact/                             /#contact         301
/blog/*                               /                 301
/*                                    /                 301
```

There is deliberately **no bare `/*` catch-all**. Cloudflare Pages follows redirects regardless of whether a static asset matches the request, so a catch-all would loop on `/` and hijack every CSS, JS, font and image request.

### SEO

Single `<h1>`. Semantic `<section>` landmarks. Meta description, Open Graph and Twitter card tags. `LocalBusiness` + `Person` JSON-LD naming Engin Hassan and the services. Descriptive `alt` text on every cover and photograph.

### Accessibility

- Visible focus rings throughout; skip-to-content link.
- Expanding service cards are real `<button>`s with `aria-expanded`, operable by keyboard.
- Contrast meets WCAG AA; the `--ink-label` restriction above exists for this reason.
- Motion fully disabled under `prefers-reduced-motion`.
- Click-to-copy announces success via a live region.

### Performance

Target: fully static, no third-party requests at launch, hero image preloaded, fonts `font-display: swap` and preloaded.

## Deployment

Cloudflare Pages, direct upload or Git-connected. No build command, output directory is the project root. Existing DNS points at the new deployment once verified.

## Open Items

| Item | Needed for |
|---|---|
| Real phone number | Contact section |
| Engin's own mic/desk photograph | Replacing the Unsplash hero placeholder |
| Social / SoundCloud / YouTube URLs | Footer links, and eventually the embed cards |

None of these block implementation. Placeholders ship, and each is a one-line swap.
