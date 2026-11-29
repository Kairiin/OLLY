# Olly Terasprofiilid landing page: project notes

Single-page landing page for olly.ee (Estonian, copy paraphrased from the live site, check before publishing).
Published (private) artifact: https://claude.ai/artifact/GApNHGPfbhNjCxvDuEhKqG (republish the same file path to update it).

## Files
- `index.src.html`: the source. Edit this. Do NOT open `index.html` in a session (8-13 MB of data URIs).
- `build.py`: `python3 build.py` embeds images into `index.html`. Publish `index.html`.
- `small/`, `gal/`: shrunken images from meedia.olly.ee (downloaded with the user's permission).
- Older `index.src.before-*.html` snapshots and the original downloads (`dl/`, `dl2/`, `dl3/`) were removed on 2026-11-29; they are in git history.

- `SITE-SCHEME.md`: map of all 37 olly.ee pages, content and components. `site/`: the full site (content JSON, CSS/JS, `build.py` → `site/dist`). Landing page source of truth for the site is `site/src/home.body.html` (copied from `index.src.html` on 2026-11-23; keep both in step or retire one).
- `DESIGN-SYSTEM.md`: tokens, components and rules. Tokens live in `:root` of `index.src.html`.

## Design decisions (user's choices)
- Font Hanken Grotesk (Google Fonts). Only "SheldCUBE aiamajad" title uses Sora.
- Accent colour E09E58 (dark text on it). Light page, dark only as emphasis (user does not want big pure-black blocks).
- Keep the earlier "AI look": glass pill nav, rounded cards, a small label chip ("Kes me oleme?"). User liked it.
- Corner radii tokens: xl 32 / lg 20 / md 14 / sm 8, pills and circles 99px / 50%. All arrow buttons are circles, all buttons pills. Carousel controls are text buttons "Eelmine / Järgmine".
- Type tokens: 16 / 18 / 24 / 36 (lede) / 64 (h2) / 104 (display); headings weight 500.
- Sticky nav: full menu at top, collapses to logo + burger + "Küsi pakkumist" when scrolling down, full menu returns on scroll up (desktop). Burger opens a panel.
- Sections: hero (no logo above the headline since the user's updated frames),  intro, proof grid (3 promises, 2 verbatim quotes, trust strip; replaced the stats band and testimonial carousel), products (large tile + 4 category tiles with real olly.ee category images + green SheldCUBE banner), "Terviklahendus" bento, "Tehtud tööd" (dark, image+card joined as one unit, scrolling row), gallery (scrolling), news (scrolling, 6 items), CTA, sales reps (3), dark footer like olly.ee.
- Motion: GSAP + ScrollTrigger + Lenis (only smooth-scroll engine). Nothing runs under prefers-reduced-motion. No Three.js. The earlier flying-logo animation was removed on request.

## Known open points
- design-taste-frontend inspector: 1 FAIL (only 4 elements move on scroll, 8 needed), WARN no video clip (no honest roofing clip found in open collections), WARN sideways-scrolling rows (intentional).
- 2026-11-23 review fixed: unclosed `@media` (mobile/hover rules were reduced-motion only), missing `split()` (motion script crashed), undefined `--font`, focus ring contrast, `lang="et"`, dead links now point to real olly.ee pages, merged carousel controls.
- Checked in the built-in browser at about 980px: no console errors, motion runs, burger shows. Not checked: a true 375px phone render, a screen reader.
- SheldCUBE banner still links to `#kontakt` (no real page found).
- Photos of testimonial people and company logos are missing (not invented).
