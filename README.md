# Haldane — Interior Design Hero

A single-page editorial homepage for a fictitious interior-architecture studio,
**Haldane**, based in Damansara Heights, Kuala Lumpur, with a second studio in
Mayfair, London. The hero is driven by a 3D-rendered background video generated
directly from the Gemini API with Google's **Veo 3** model.

![Stack](https://img.shields.io/badge/stack-HTML%20%2B%20CSS%20%2B%20vanilla%20JS-%232a2826?style=flat-square)
![Video](https://img.shields.io/badge/hero%20video-Veo%203-8a5d3a?style=flat-square)
![Build](https://img.shields.io/badge/build-none%20required-f1ece2?style=flat-square&labelColor=2a2826)

---

## What this is

A premium, magazine-mood landing page inspired by editorial studios such as
Estudio Anónimo — large serif display type, restrained motion, warm neutral
palette, asymmetric-then-centered composition, and a slow 360° orbit around a
3D interior vignette as the hero background.

The entire site is **one HTML file** — no bundler, no framework, no install.
Open `index.html` in a browser and it runs.

## Project structure

```
.
├── index.html          Full homepage: nav, hero, 7 editorial sections, footer
├── hero.mp4            Veo 3 generated 3D orbit video (≈ 3.1 MB, 16:9, 8s loop)
├── generate_hero.py    Re-runnable Veo 3 generator (reads GEMINI_API_KEY env)
└── README.md
```

## Running locally

Any static server works. A one-liner with Python 3:

```bash
python -m http.server 8000
# open http://127.0.0.1:8000
```

## Regenerating the hero video

`generate_hero.py` calls Gemini's Veo 3 API (`veo-3.0-generate-001`) via its
long-running `predictLongRunning` endpoint, polls until ready, and streams the
result to `hero.mp4`.

```bash
# Windows (cmd)
set GEMINI_API_KEY=your-key && python generate_hero.py

# macOS / Linux / Git Bash
GEMINI_API_KEY=your-key python generate_hero.py
```

The prompt is tuned for a single, slow, continuous orbital dolly around a
centered interior arrangement on a seamless ivory-white infinity background,
with a negative-prompt that bans text, logos, cuts, push-ins and people.

Typical generation time: ~50–60 seconds. Falls back automatically from
`veo-3.0-generate-001` → `veo-3.0-fast-generate-001` if the primary model is
unavailable.

> **No API key is committed.** The script only reads `GEMINI_API_KEY` from the
> environment.

## Design system

| Token | Value |
|-------|-------|
| Cream (page bg) | `#f1ece2` |
| Cream (panels) | `#e7dfcf` |
| Hairline | `#d3c9b7` |
| Warm gray (captions) | `#a49989` |
| Body text | `#554f46` |
| Display text | `#262320` |
| Accent (desaturated) | `#8a5d3a` |
| Display type | Fraunces (variable) |
| UI / body type | Geist |
| Section gap | `clamp(7rem, 14vw, 14rem)` |
| Horizontal pad | `clamp(1.25rem, 4.2vw, 4rem)` |

## Hero behaviour

- `min-height: 100dvh` — uses the mobile-stable viewport unit, not `100vh`.
- `<video autoplay muted loop playsinline>` fills the hero via
  `object-fit: cover`.
- An inward radial-gradient scrim fades the video into the cream page
  background so the render feels framed, not bolted to the edges.
- The headline and meta use dark charcoal over the light 3D scene — no
  `mix-blend-mode: difference`, which can't generate contrast on a
  cream-on-cream page.
- Each headline row uses `white-space: nowrap` + `display: block` so lines
  cannot fragment into single characters at large font sizes.

## Editorial sections (below the hero)

1. **Colophon / §01** — studio manifesto, 7fr/4fr split
2. **Studio figures** — four-column stats row (years, residences, countries, practitioners)
3. **Current** — featured project (Janda Baik Retreat, Selangor) with metadata grid
4. **Selected Work** — 5-project zigzag over a 12-column grid with varied aspect ratios
5. **Pull quote** — large Fraunces with italic accent
6. **Practice** — services list separated by hairlines (no cards)
7. **Process** — four-phase commission workflow with timeline metadata
8. **Materials Library** — six signature materials with provenance notes
9. **Press marquee** — 48-second kinetic text loop
10. **Principals** — four team members with role and training notes
11. **Client voices** — three editorial testimonials
12. **Journal** — sticky-header dated index (six entries)
13. **FAQ** — six questions on engaging the studio
14. **Invitation** — oversized serif CTA on a `--cream-deep` panel with dual-studio addresses
15. **Footer** — giant wordmark + 2 columns of links with Malaysian/UK registrations

## Accessibility

- Respects `prefers-reduced-motion` — kills Ken Burns, reveals, and the
  marquee.
- Semantic landmarks (`<nav>`, `<header>`, `<section>`, `<footer>`).
- All decorative SVGs are `aria-hidden`.

## License

No license file included — treat this as a portfolio demo. If you'd like to
reuse the code, open an issue.

---

*Built as a design exercise exploring how far a single flat HTML file can go
when paired with an AI-generated background video.*
