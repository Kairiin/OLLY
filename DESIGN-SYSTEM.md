# Olly landing page: design system

Source of truth: `site/src/css/tokens.css` (one `:root` block). Every value below is a CSS variable there. Change a token, not the places that use it.
Version 4.0 (2026-11-27). Breaking changes (renamed or removed token) get a line in the changelog at the bottom.

## 1. Principles
1. **Tokens first.** No new hex, px spacing or timing literal in a component. Add a token instead.
2. **Light page, dark as emphasis.** Pure-black areas stay small: works band, testimonial cards, footer.
3. **One accent.** Blue `--accent` marks actions and one highlight per block. Primary button text is white.
4. **Round everything the same way.** Cards use the radius scale, buttons are pills, arrow buttons are circles.
5. **Content never depends on motion.** The page is complete without JS. Nothing animates under `prefers-reduced-motion`.
6. **The glass look is a choice.** Glass pill nav, rounded cards and the small label chip stay; the owner asked to keep them.

## 2. Colour tokens

### Brand
| Token | Value | Use |
|---|---|---|
| `--accent` | `#1B4F8A` | Primary buttons, header action and focus ring (white button text: 8.3:1) |
| `--accent-deep` | `#17406D` | Accent text on light surfaces and required-field markers (about 8:1 on `--bg`) |
| `--accent-photo` | `#6EA0E0` | Brighter blue for the shimmer phrase over dark photos |
| `--accent-soft` | `#EAF1F8` | Pale blue surface for confirmation messages and selected rows (`--ink` text: about 17:1) |
| `--green` | `#0f4d1a` | SheldCUBE banner only (subsidiary brand colour) |
| `--error` / `--error-soft` | `#a1261a` / `#fbe9e6` | Validation messages and invalid fields (text about 7:1 on white) |

### Neutral, light surfaces
| Token | Value | Use |
|---|---|---|
| `--white` | `#fff` | Cards, logo pill, light text on dark |
| `--bg` | `#f1f1f2` | Page background |
| `--tone` | `#e4e4e7` | Chips, stat band, steel bento tile |
| `--ink` | `#121214` | Body text, headings, burger, dark pill nav; also the dark surface (works band, footer, dark bento tile, dark bands) |
| `--muted` | `#33333a` | Secondary text on light (about 11:1) |
| `--ink-3` | `#6b6b73` | De-emphasised large text only (lede second sentence, about 4.6:1) |

### Dark surfaces
| Token | Value | Use |
|---|---|---|
| `--dark2` | `#222226` | Cards on dark (work cards, testimonials) |
| `--on-dark-2` | `#b9b9c0` | Secondary text on dark (about 9:1 on `--ink`) |

### Translucent
| Token | Value | Use |
|---|---|---|
| `--glass` | `--white` at 14% | Nav pill over the hero photo, menu hover and current item, carousel arrows |
| `--glass-hi` | `--white` at 20% | Hover on `--glass` |

Photo overlays: `--scrim` (cards and tiles with a title at the bottom), `--scrim-text` (page headers with a paragraph over the photo), `--scrim-band` (sideways, the CTA band). Do not add new ones without checking text contrast over the photo.

### Pairing rules
- Text on `--accent` primary buttons: `--white`.
- Text on `--tone`: `--ink` or `--accent-deep`.
- Text on `--ink` (as a surface) / `--dark2`: `--white`, `--on-dark-2`.
- `--ink-3` only at 24px and above. It is about 4.6:1 on `--bg`, but it is meant as a quieter tone for large text, not for body copy.

## 3. Typography

Family: **Hanken Grotesk** (`--font`) for all text, weights 400, 500 and 600 only (nothing else is loaded). Sora was dropped: it loaded a whole font for one banner title.

| Token | Mobile | Desktop (981px+) | Used for |
|---|---|---|---|
| `--fs-sm` | 16px | 16px | Labels, buttons, captions, chips |
| `--fs-md` | 18px | 18px | Body copy, nav menu, footer, carousel buttons |
| `--fs-h3` | 24px | 24px | Card titles |
| `--fs-lede` | 24px | 36px | Intro paragraph, "Moodne tehas" title |
| `--fs-h2` | 40px | 64px | Section headings, stat numbers, hero glass number |
| `--fs-display` | 52px | 104px | Hero h1, big bento number |
| `--fs-title` | 40px | 92px (fluid) | Inner page h1 |
| `--fs-quote` | 18px | 21px (fluid) | Review quote on the landing page |

Weights: `--fw-regular` 400 (body text, tip text inside bold cells), `--fw-medium` 500 (headings, nav, buttons in carousel controls), `--fw-semibold` 600 (buttons, names, banner title). Always the token, never the number.

Rules
- Line height, always a token: `--lh-none` 1 (figures, page titles), `--lh-tight` 1.05 (h1, h2, section headings), `--lh-snug` 1.2 (card titles, lede, quotes, short labels), `--lh-text` 1.5 (body, prose, tips).
- Letter spacing, always a token: `--ls-figure` -.05em (big numbers), `--ls-tight` -.035em (h1, h2, lede), `--ls-snug` -.02em (card titles, small headings).
- Headings: weight 500, `--ls-tight`, `--lh-tight`, `text-wrap:balance`. Paragraphs use `text-wrap:pretty`.
- Icons: `--icon` 20px next to text and in buttons, `--icon-sm` 16px in compact controls, `--icon-lg` 28px for card icons. Round icon buttons are `--tap` (44px); header controls are `--nav-ctl` (46px). `--nav-clear` (5.5rem) is the room a photo leaves at its top for the fixed menu (landing hero, `.cat-hero`).
- Numbers use `font-variant-numeric:tabular-nums`.
- Never go below 16px.

## 4. Space

4px base. Use the scale, not literals.

| Token | Value | Typical use |
|---|---|---|
| `--sp-1` | 4px | Nav pill gap, footer link padding |
| `--sp-2` | 8px | Control gap, small stacks |
| `--sp-3` | 12px | Paragraph gaps in contact, chip padding |
| `--sp-4` | 16px | Carousel gap (works, gallery, testimonials) |
| `--sp-5` | 20px | Top margin of carousel controls |
| `--sp-6` | 24px | Card padding on mobile |
| `--sp-7` | 32px | Large card padding, section head gaps |
| `--sp-8` | 40px | Section head bottom margin, `.pt-8` |
| `--sp-9` | 48px | Footer bottom block |
| `--sp-10` | 64px | Section padding on mobile (640px and below) |
| `--sp-section` | 96px | Vertical padding of every section (64px on mobile) |
| `--gap` | 16px phone, 24px from 641px | Gap between cards in grids (column gutter), outer shell padding |
| `--gutter` | 16px phone, 24px from 641px | Minimum side padding of the page container (page margin) |
| `--container` | 1240px | Max content width |
| `--tap` | 44px | Minimum height of interactive controls |
| `--ctl-pad` | 14px | Horizontal padding of text controls (also their negative margin so text lines up) |

Helper classes for section spacing: `.pt-0`, `.pt-8`, `.p-0`. Do not use inline `style="padding..."`.

## 5. Radius, borders, depth

| Token | Value | Use |
|---|---|---|
| `--r-xl` | 32px | Hero, works band, CTA (big shells) |
| `--r-lg` | 20px | Cards, tiles, banner, glass card, work pairs |
| `--r-md` | 14px | Anything inside a `--r-lg` box: menu items, images in cards, gallery thumbnails, the roof-details box and message field in the form, FAQ rows |
| `--r-pill` | 99px | Buttons, chips, filters, nav pill, logo pill, single-line form fields |
| circle | `50%` | Arrow buttons, burger |

Three sizes and the pill. Nesting rule: a box inside another box takes the next size down (xl → lg → md), never the same size. Standalone images (news cards, photo strips, article figures) take `--r-lg`.

Depth: flat. The only shadow is `--shadow-float` on the cookie notice; focus rings are drawn with outline and `box-shadow` rings, not depth.

## 6. Motion

Rule: motion only where it gives something. Allowed: feedback on controls (hover, press, focus), things that appear on request (burger menu, Tooted dropdown, info tips), the carousel glide, and the three effects asked for on purpose (shimmer on key phrases, the specular rim on secondary buttons, the primary button with an inner round arrow). Exceptions asked for on purpose: content blocks rise in once as they reach the screen (landing page and inner pages), and the figures in `.stat` count up once in view (landing page and About page, `--dur-count`). Not allowed: other entrance fades, other scroll-triggered effects, parallax, word-by-word headings, image zoom on hover, smooth-scroll libraries. Content is simply there when the page loads.

| Token | Value | Use |
|---|---|---|
| `--dur-fast` | .15s | Hover, press, colour changes |
| `--dur` | .25s | Dropdown, button merge, tile arrow |
| `--dur-slow` | .8s | Not used now (kept for future) |
| `--dur-count` | 1.2s | Figure count-up (`.stat`), read by site.js |
| `--dur-shimmer` | 2.4s | One sweep of the shimmer highlight (loops) |
| `--ease-out` | ease-out | Short transitions |
| `--ease-slow` | cubic-bezier(.2,0,0,1) | Not used now |

No animation libraries are loaded (GSAP, ScrollTrigger and Lenis were removed on 2026-11-23). Under `prefers-reduced-motion`: transitions drop to about 0, `scroll-behavior` is `auto`, shimmer stops, carousel buttons jump.

## 7. Layout

- Container: `.wrap` = `max-width: var(--container)`, side padding `max(var(--gutter), safe-area)`.
- Breakpoints: **640px** (phone), **980px** (tablet, nav turns into burger, grids collapse), **981px+** (desktop type scale).
- Grids: proof grid 4 → 2 → 2 columns; product tiles 4 → 2 → 1; bento 3 → 2 → 1; contact 3 → 1; footer 5 → 2 → 1.
- Shells: hero, works and CTA sit inside a `--gap` padded shell so the rounded `--r-xl` shape floats off the screen edge.
- Page order: hero, intro, proof grid (stats + client quotes), products, bento, works (dark), gallery, news, CTA, sales reps, footer.

## 8. Components

### Button `.btn`
| Variant | Class | Use when |
|---|---|---|
| Primary | `.btn-accent` | The one main action in a block ("Küsi pakkumist") |
| Glass | `.btn-glass` | Secondary action **on a photo or dark band only** ("Helista" in the CTA band, landing page hero). Turns amber in the nav after scrolling |
| Tone | `.btn-tone` | Secondary action on a light background: "Loe rohkem", "Võrdle profiilitüüpe", "Võrdle variante", "Järgmine samm" links, 404 page. `--tone` fill, ink text, hover `--tone-hover` |

Specular rim light: only secondary buttons (`.btn-glass`, which includes the header button) have a thin light rim (1.2px, `::after`) and a soft inner glow (`::before`) that follow the pointer (`specular.js`). The bright spot sits on the edge nearest the pointer, full strength at the button and 0.35 idle beyond 250px; shine core 10px, fade 34px, tint 4% white. Touch devices and reduced motion keep the idle state. Settings come from the SpecularButton recipe; the shape stays a pill (not radius 18).
Shape: pill, padding 13 × 22, 16px / 600. States: default; hover (lift 2px, accent gets glow, hover devices only); active (scale .96); focus (two-tone ring); disabled (`:disabled` / `[aria-disabled]`: 45% opacity, no pointer).
Accessibility: always an `<a>` (navigation) or `<button>` (action). Label says the action.

### Carousel controls `.ctl`
Text buttons "Eelmine / Järgmine". Default: margin-top 20, pulled left by `--ctl-pad`.
Size: min-height `--tap` (44px). Colour inherits from the surface, so one class works on light and dark.
States: default, hover (opacity .6, hover devices), disabled (opacity .35, set by script at the ends).
Used by three rows: works, gallery, news. One script drives all of them (`[row, prev, next, item]` list); the step is one item width plus the row's `column-gap`.
Accessibility: each button has an `aria-label`; the row is a focusable `role="group"` with a label and scrolls with arrow keys.

### Shimmer text `.shimmer`
Highlights the one key phrase in a heading with a light sweep that loops. CSS recreation of the animate-ui `ShimmeringText` (default, no wave): a gradient with `background-clip:text` slides across the words.
Use: max one phrase per section, 2 to 3 words, in headings only. Currently: "põlvkondi." (hero), "täidame" (proof grid), "Meie lahendus." (CTA).
Markup: `<span class="shimmer">key phrase</span>` inside the heading. The heading splitter keeps it, gives each word the class and staggers the words by .18s.
Colours (set per surface with `--sh-base` / `--sh-hi`): on light surfaces base `--accent-deep`, sweep `--ink`; on photo and dark surfaces (`.hero`, `.cta`) base `--accent-photo`, sweep `--white`. The sweep never makes the text lighter than its base on a light surface, so contrast stays at 4.5:1 or more.
Reduced motion: no animation, plain `--sh-base` text. Not used for body copy, numbers or links.

### Inner page kit (all pages except the landing page)
Defined in `site/src/css/components.css` and `pages.css`; same tokens as the landing page. Inner pages have a permanently dark top bar (`html.inner`), breadcrumbs, a head row (`.ph`) and a closing CTA band; the only scroll effects are the block rise-in and the `.stat` count-up (see Motion).

| Component | Class | Use |
|---|---|---|
| Breadcrumbs | `.crumbs` | Avaleht / section / page; last item `aria-current="page"` |
| Page head | `.ph` | h1 on the left, lead text and actions on the right (stacks below 980px). Short titles get `.ph.xl`: h1 full width, lead and actions in a row below |
| Page title scale | `h1.t1`, `h1.t2` / `h1.art` | Two levels: the landing page hero (`--fs-display`) and one page title `clamp(40px, 6.2vw, 92px)` for every inner page, whatever its length. Article titles are long sentences and use `--fs-lede` |
| Category hero | `.cat-hero` | Starts at the top edge like the landing hero (full width, `--gap` round it), the menu sits on the photo; breadcrumbs, h1 and tagline in white at the bottom. Phone: short picture under the menu, text on ink below |
| Product listing | `.tile.md` in `.pcards` | The link card (see Link card): photo, title and the short note on the picture, arrow top right. `.pcard` (white, text below) only for cards that lead nowhere (About page work cards), without an arrow |
| Variant | `.variant` | Card in a grid; see "Product variants" below. Old description: gallery (`.vmain`, `.thumbs` with `.thumb` buttons, `aria-pressed`), title, `.specs`, `.swatches`, `.notes` |
| Specs | `.specs` | Label and value rows; a note on a value opens from an `.info` button next to the label (`.tip`) |
| Document row | `.doc` | PDF link: label, file name, "PDF" chip; opens in a new tab. The documents page has filter chips (`#docfilters`) per document type with counts |
| News grid | `.ngrid` + `.ncard` + `.tag` + `.filters` | Filter buttons toggle `hidden` on cards by `data-tag` |
| Prose | `.prose` | 72ch reading column for articles and the privacy policy |
| Cover | `.cover` | Full-width article image |
| Closing CTA | `.cta` in `.cta-shell` | The same photo CTA as on the landing page, on every page (heading, text, optional `.ticks`, two buttons) |
| Facts | `.stat3`, `.chips`, `.iso`, `.eu` | About page figures, standards, badges |
| Contact | `.b.rep` (`.reps`), `.office`, `.ticks`, `.kv` | Sales reps (one component, used on the landing page and the contact page), offices, promise list, company details |
| Form | `.form` | 2-column grid, visible labels, 44px controls, `.form-ok` message. Messages share the site's tones and type: field errors (`.err`, `--error`, Estonian text, shown on blur and submit, cleared on input), a form summary (`.form-err`, `role="alert"`) and the success card (`.form-ok`, `role="status"`); the browser's own validation bubbles are switched off (`novalidate`). Field hints sit behind an info button (`.info` + `.tip`): click toggles, Escape or an outside click closes; the button has `aria-expanded` and `aria-controls` |

### Partner strip `#partnerid` (landing page, last block before the footer)
Slow moving row of names and logos that Olly itself publishes: customers (AS Lasita, Briketipoisid OÜ, RAO Metall OÜ, Terminal) and partners named in its documents and articles (AJV-Machine Oy, Roto, Klöber, Gunnebo, VTT Expert Services, Bureau Veritas). Logos are shown only where found on the company's own site (Lasita, Briketipoisid, RAO Metall, AJV-Machine, Roto); the rest are text. Logos are grey (`grayscale`), white ones are turned dark. Pauses on hover and focus; with reduced motion it is a static wrapped list. The second copy of the list is `aria-hidden`. The logos belong to their owners: get permission before launch.

### Product variants (2026-11-27, panel under the row)
Variants with technical data are cards, three per row (two below 980px, one below 640px): picture, name, the deciding facts (`.vkeys`: use, minimum roof pitch, useful width, when the data has them; a tinted `--bg` block, one fact per row with the label left and the value right, so it reads as a small spec table and never wraps into uneven columns) and one glass "Loe rohkem" button; the whole card also opens it. The details open in one panel (`.vpanel`) inserted under the card's row, so the clicked card and its row stay in place (2px ink outline, `.on`; amber stays for the primary action) and only the rows below move down. Below 640px the panel takes the card's place. The panel holds the full gallery, the name, a close button and the details in decision order: benefits (`.perks`) first, then all technical data with notes behind info buttons, colours, notes and "Küsi pakkumist selle kohta" (the only primary button, opens the form with this variant chosen). One panel at a time; Escape or "Sulge" closes it and returns focus to the card's button. Without JS all details are visible in the card. Variants without data (accessories) stay as plain cards. No name search: there are few variants and their names are specific. Pages with several groups get group chips. Classes: `vgal`, `vkeys`, `vdet`, `vacts`, `vmore`, `vask`, `vpanel`, `vp-media`, `vp-info`, `vp-head`, `vp-close`, `perks`, `perks-h`.

### Gallery `.vgal`
The picture keeps its own proportions (`aspect-ratio` from the image size, no empty bands). Arrow buttons on the picture (`.vnav.prev` / `.vnav.next`, 44px glass circles, loop at the ends), under it the position and caption (`.vbar`: `.vpos` "2 / 5" and `.vcap`, `aria-live`), then small thumbnails (`.thumb`, 56px, `aria-pressed`, scroll sideways) that show what comes next. Closed variant cards show the picture only.

### Comparison dialog `.cmp-dlg`
Opened from "Võrdle variante" (`.cmp-open`) on product pages with three or more variants. Native `<dialog>`, closes with the cross, Escape or a click on the backdrop (`--backdrop`). Table `.cmp` with sticky header and first column. Each row starts with a grip (`.cmp-grip`, grip-vertical icon): drag it with mouse or touch to reorder (the row turns `--accent-soft` while dragged), or focus it and use the arrow keys; a screen-reader line announces the new place ("2. rida 8-st"). The bin at the end of the name (`.cmp-ctl`, trash-2 icon, labelled with the variant name) removes the row; removed rows go to the end and "Taasta kõik read" (`.cmp-reset`) brings them back. Values with a note get an info button (`.cmp-v`). Footer (`.cmp-foot`): "Küsi pakkumist nende kohta" sends the remaining rows to the quote form.

### Profile guide `.guide` and FAQ `.faq-i`
Category page "Katuse- ja seinaprofiilid" only. The table puts the four profile types side by side: picture and name link in the header, text rows (looks, benefits, suits) from `content/guide.json`, figure rows (`tr.fig`, `--bg` fill) read from the product data. First column sticky when the table scrolls sideways. Foot note links to the quote form; no prices. FAQ: `<details>` per question (`.faq-i`, question as `h3` in `summary`, chevron turns on open), answers and optional link from `content/guide.json`. Texts are drafts until Olly checks them.

### Section filter `.secfilters` + `.fstat`
Filter chips that show one section (documents page, Tooted page). The sections are found by the chip's `data-sec` id. A status line under the chips (`.fstat`, `aria-live`) says what is shown ("Paigaldusjuhendid: 14 dokumenti"), so a choice is visible even when that section was already first.

### Back link `.back`
Small text link at the top of an article, above the title: the diagonal button arrow turned to point back (`arrow-up-right` with `scaleX(-1)`). Product pages use the breadcrumb instead.

### Quote form additions
"Mida vajad?" is a group of checkbox pills (`fieldset.svc` with `.seg`, "Vali üks või mitu."): a visitor can pick several services, at least one is required (error under the group, red inner ring on the pills). One choice sets that service's hint under the message (`#msgHint`, `SERVICE_HINTS`); several choices show a shared hint. The mail fallback lists all chosen services. Phone: a country-code select (`.tel`, default EE +372, neighbours and "Muu riik") beside the number; a number typed with its own `+` or `00` wins over the select. When roof profiles is among the choices a group of optional fields appears (`fieldset.sub`: profile, coating, colour, roof area; `hidden` and `disabled` otherwise, so nothing is sent). Links can prefill the form: `?teenus=<category>&toode=<variant>|<variant>` Every quote link on a category page, its product pages and the product-related articles carries `?teenus=<category>` (build.py post-process; articles map through `ARTICLES`).

Short form: name, e-mail, services and phone stay open; roof details, city, message and file sit in `<details class="more" id="moreFields">` ("Lisa täpsemad andmed", chevron turns on open). After a prefill `#picked` (`.picked`, `--bg` box) shows "Valitud: …" or "Võrdlesid: …" with an underlined "Muuda või lisa andmeid" button that opens the details and focuses the first useful field.

### Article next step
Product-related articles end with the shared `.page-nav` links to the related products or the profile comparison (`ARTICLES` in build.py). Other articles have none.

### Helpers instead of inline styles
`.ul` (underlined link), `.mt-3`, `.mt-6`, `.sec-lead` (62ch lead before a grid, `.lg` for a larger gap), `.art-meta`, `.form-intro`. Inline `style` is left only for data: image `aspect-ratio` and colour swatches.

### Photo hero and dark sections on every sub-page
Every sub-page opens with the photo hero (`.cat-hero`: photo, dark scrim, white title and lead, primary button and a glass secondary button) and has at least one dark section (`.dband` inside `.dshell`, like the works band on the landing page): documents on category and product pages, the whole document list, sales reps on Contact, values on About, the quality points on Tooted, "what happens after your request" on the quote page. Components inside a dark band switch to dark tones (`.doc`, `.b`, `.dbtn`, filters, avatars, ticks). Pages without a hero: articles (cover image), privacy policy, quote page head.

### Chip `.chip`
Label above the intro ("Kes me oleme?"). `--tone` background, pill, 16px.

### Nav `nav.top`
Fixed. Two colours only: solid ink pills and one amber button, so it reads on any photo (no glass). Desktop: logo pill, link pill (Avaleht, Tooted with a dropdown of the five categories, Uudised, Ettevõttest, Dokumendid, Kontakt) and the amber "Küsi pakkumist" button. Scrolling down collapses it to one ink pill holding the burger (left) and the logo, plus the amber button; scrolling up restores it. Below 980px it is always the collapsed form. The burger opens `.menu-panel` with the same links, the categories under Tooted and Tehtud tööd under Ettevõttest.
Menu panel: a disclosure, not an ARIA menu. Closed = `visibility:hidden` (so Tab and screen readers skip it). Escape and outside click close it and focus returns to the burger.

### Hero `.hero`
Photo with gradient, h1 at `--fs-display`, one sentence, two buttons, one glass stat card (hidden below 980px). No logo above the headline: the nav logo is the only one.

### Proof grid `.proof` (promises, client quotes, trust strip)
One section ("Lubadused, mida täidame") with a header row (`.proof-head`: heading left, lead text and "Vaata tehtud töid" link right) and a 6-column grid of `.b` tiles. Content is limited on purpose: three promises, two quotes, one strip.

| Tile | Classes | Content |
|---|---|---|
| Promise | `.b.stat.span2` (first one `.accent`) | Figure at `clamp(40px, 5.2vw, --fs-h2)`, superscript unit, label: "7 päeva" delivery, "1 tööpäev" to a quote, "110 000+" orders |
| Quote | `.b.quote.span3` (one `.dk`) | Verbatim client quote, initials avatar, name, role, company |
| Trust strip | `aside.b.steel.trust.span6` | Four checked facts: ISO 9001 (Bureau Veritas since 2009), tested at VTT and SP, documented supply chain, Chamber of Commerce member |

Responsive: tablet 2 columns (promises in pairs, last promise, quotes and strip full width); phone 1 column.
Content rules: only claims that are on olly.ee or in Olly's documents. Quotes are copied word for word from olly.ee with the role as written there. No invented ratings, review counts or logos. Avatars are initials, not portraits.
Accessibility: quotes are `<figure>` with `<blockquote>` and `<figcaption>`; the avatar is `aria-hidden`; the strip is an `<aside>` with a list.

### Link card `.tile` (`.lg`, `.md`, `.sm`) and banner `.banner`
**The link card.** Every card that leads to another page is the photo tile of the landing page, built by `link_card()` in build.py: landing page categories (`.lg`, `.sm`), category and Tooted listings (`.md`, title plus a short line), and the rows "Vaata ka teisi tooteid" and "Veel kategoorias" (`.sm`). Rule: an arrow means the card opens another page; a button (`Loe rohkem` on variant cards) means something opens in place. News cards (`.ncard`) keep their own layout (picture, date, title below) but carry the same white arrow on the picture (`.nimg .go`).

Photo filling the card with a dark fade at the bottom (`--scrim`), title and short line on the picture, white 44px arrow circle top right (`.go`); no white text area. Hover: image zooms 4%, arrow nudges. The banner is the same pattern in `--green` with a 600-weight title; its arrow is also top right (24px from top, 18px from right).

**Alignment (one rule):** text is always left-aligned, never centred. In a header row (page head, section head, product toolbar) the main text is on the left and the side item (buttons, link, count) sits at the right edge on the row's bottom line. Inside a card the content runs from the top and the card's button is at the bottom left. A panel's closing action ("Küsi pakkumist selle kohta") sits at the right edge under the data. Label and value in a spec row start on the same line.

**Arrows:** one Lucide set. Diagonal arrow (`arrow-up-right`) = goes to another page (buttons, link cards, news); straight arrows (`arrow-left`, `arrow-right`) = move within the page (gallery) or back/forward between pages (page end). All 20px, stroke 2.

**What opens where (one rule):** a card with an arrow (link card) opens another page. On a product page the variants open in place: "Loe rohkem" opens the details under the card's row, "Sulge" (with a cross) closes them. A product with only one variant shows its details open right away. A card without a link has no arrow.

### Bento `.b`
Content card. Variants: default (white), `.dk` (dark), `.steel` (`--tone`), `.big` (large figure), `.photo` (photo background, spans 2 rows).

### Work pair `.wpair` (`.wimg` + `.wcard`)
Image card and dark text card joined as one unit with the same height and a shared `--r-lg` outline. Arrow circle (52px, amber) sits in the top right corner of the dark card, 21px from the edges. The whole image is the link. Scrolls horizontally with snap.

### Gallery `.gpic`, News card `.ncard`
- Gallery pictures: width per picture via `--w`, drag to scroll with a mouse.
- News card: 4:3 image, meta line (date · category), title. External link, so the title ends with a hidden "(avaneb uues aknas)".

### CTA `.cta`
Photo with a left dark gradient, h2, sentence and two buttons: primary "Küsi pakkumist" (olly.ee quote form) and glass "Kirjuta e-kiri" (mailto).

### Footer
`--ink`, five columns. Links `--on-dark-2`, hover amber. Link rows have 4px vertical padding for a larger tap area.

## Class reference (layers and families)

CSS lives in four layers, concatenated by `site/build.py` in this order: `src/css/tokens.css` (custom properties, rem-based), `base.css` (reset, type, helpers), `components.css`, `pages.css` (page-specific layout). Later layers may override earlier ones; inside a layer each selector is written once.

| Family | Classes | Role |
|---|---|---|
| Header | `nav-l`, `nav-cta`, `nav-compact`, `burger`, `pill`, `pdrop`, `submenu`, `sm-in`, `logo` | Top bar: ink pills, amber button, Tooted dropdown, burger below 980px. `html.nav-compact` is set by nav.js when links do not fit |
| Button | `btn`, `btn-go` (`bt` text, `bd` arrow), `go` | Amber pill with label and a plain ↗ arrow that nudges on hover. `:disabled` / `[aria-disabled]` fade to 45% and ignore the pointer |
| Card | `card`, `b` (`dk`, `steel`), `pcard`, `variant`, `ncard`, `tile`, `rep`, `office` | `.card,.b,.pcard,.variant` share one white surface (radius `--r-lg`); the others add layout only. Modifiers: `.dk` dark, `.steel` grey. `.pcard` gets a ring on hover and focus-within |
| Section | `sec-h`, `sec-head`, `sec-row`, `news-head`, `works`, `works-head`, `works-shell`, `others`, `docs`, `dsec`, `two`, `offices`, `tiles` | Section heads and wrappers; spacing from `--sp-section` |
| Hero | `hero-in`, `hero-shell`, `hero-side`, `hero-cta`, `lede`, `lede-p` | Landing hero parts |
| Works | `wrow`, `wlabel`, `wstate`, `wl`, `wi`, `wctl` | Finished-works pairs and their controls |
| Reviews | `quote-car`, `qstack`, `qslide`, `qbar`, `qdots`, `qarrows` | Three reviews in one card; change every 7 s, pause on hover or focus; dots and arrow buttons pick one |
| Marquee | `marquee`, `mq-track`, `mq-m`, `mq-w`, `mq-title`, `mlogo` | Partner strip, pauses on hover and focus |
| Footer | `f-grid`, `f-brand`, `f-bottom`, `k`, `who`, `who-top`, `who-row`, `who-links` | Footer columns and sales reps |
| Product | `vbody`, `vgroup`, `vtools`, `vcount`, `vgal`, `vmain`, `vnav`, `vbar`, `vpos`, `vcap`, `thumbs`, `thumb`, `vkeys`, `vdet`, `vacts`, `vmore`, `vask`, `vpanel`, `vp-*`, `perks`, `dots`, `cmp-*`, `guide`, `faq-i`, `cert` | Variant cards with a detail view, gallery, comparison dialog, profile guide and FAQ (see "Product variants") |
| Form | `fld`, `lblrow`, `lbl`, `hint`, `req`, `formrow`, `sent` | Field, label row, hint, required marker, success state |
| Solution band | `solution`, `bento`, `big`, `photo`, `card-icon` | Bento of `.b` cards: dark card with the 25+ figure, white cards with a 1.75rem icon at the top, photo card spanning two rows |
| Trust | `trust`, `hero-badges` | Quality checklist in the proof grid; the two award badges sit on the hero photo (above the 5 mln card on desktop, under the buttons on phone and tablet) |
| Burger menu | `menu-panel`, `menu-row`, `menu-toggle`, `menu-sub` | Top-level links; the chevron opens the sub-links (Tooted, Ettevõttest) |
| Layout | `span2`, `span4`, `acts`, `ngrid`, `all` | Column spans in the proof grid, button group, news grid, "see all" link |
| Motion | `rv` | Reveal on scroll: `.js .rv` starts hidden; script adds `.in` as soon as the first pixel enters the screen, then removes both so hover styles apply. Blocks on the first screen are never hidden |
| Icons | `i` | Inline Lucide svg, sized by context |
| Helpers | `sr` (screen-reader only), `skip`, `full`, `open`, `meta`, `meta-line`, `ico`, `dl`, `in`, `l`, `w`, `page` | Utility and state classes |

## Tokens added in 3.3

| Group | Tokens | Use |
|---|---|---|
| Spacing grid | 8px rhythm, 4px half step | `--sp-1` 4, `--sp-2` 8, `--sp-3` 12, `--sp-4` 16, `--sp-5` 20, `--sp-6` 24, `--sp-7` 32, `--sp-8` 40, `--sp-9` 48, `--sp-10` 64, `--sp-section` 96 (64 on phones). No other spacing values: every padding, margin and gap uses one of these. |
| Overlays on dark and photos | `--glass-faint` .04, `--glass` .14, `--glass-hi` .2 (hover), `--on-photo` .9 text | White alpha steps |
| Dark glass | `--glass-dark` .7 | Header pills, secondary button, gallery arrows |
| Dark glass, flat | `--glass-dark-flat` | Tooted dropdown and burger menu: the header glass as it looks over the page, opaque (a blur inside the blurred bar cannot see the page) |
| Backdrop | `--backdrop` `--ink` at 55% | Behind open dialogs |
| Scrims on photos | `--scrim`, `--scrim-text`, `--scrim-band` | The only gradients besides the logo metal: dark fades under text |
| Edges | `--edge` `--ink` at 40% | Colour swatch outline (3:1 against the page) |
| Mask ink | `--mask` `#000` | Mask gradients (glass rim, marquee fade); only its alpha counts |
| Product paints | `--paint-must`, `-tumehall`, `-helehall`, `-valge`, `-alutsink`, `-bez`, `-tumepruun`, `-punane`, `-telliskivipunane`, `-okkaroheline`, `-sinine` | The swatch beside each colour name on product pages. `build.py` maps each hex in the product data to its token and stops if a shade has none |

Every colour goes through a token. The specular rim mixes `--white` at `--si` strength (`color-mix`), the metal wordmark reads `--white`, and `theme-color` and the web manifest take `--bg` from `tokens.css` at build time. Literal values that remain on purpose: eight one-off paddings in rem (.8125, .3125, 1.625, 1.875, 2.25, .1875, 3.5, 7) used once or twice each.

## Icons

One pack for the whole site: Lucide (ISC licence), 24px grid, 2px round stroke, `currentColor`. Files live in `site/src/icons/`, `build.py` inlines them with `icon("name")`. In use: arrow-up-right (every arrow), arrow-left and arrow-right (reviews), phone, mail (sales reps), eye, download (documents), messages-square, factory, truck, hard-hat (solution band), chevron-down (FAQ, dropdowns), columns-3 (comparison button), x (close), trash-2 (remove a comparison row), grip-vertical (drag a comparison row), map-pin, clock (contact offices), shield-check, wrench, users (About page values). Add new icons from the same pack only; do not draw or mix other sets. Size with the tokens: `--icon` next to text and in arrow circles, `--icon-sm` in compact controls, `--icon-lg` on cards and in `.ico` circles.

## States

| Control | Hover | Focus | Disabled |
|---|---|---|---|
| `.btn` | lift 2px (accent, glass) | 3px ink ring (global `:focus-visible`) | 45% opacity, no pointer |
| Form fields | none | ring | 50% opacity, grey fill, `not-allowed` |
| Filter chip `.filters button` | ink fill when not pressed (dark bands: white) | ring | 40% opacity |
| `.pcard` | 2px ink ring on focus-within | ring on `:focus-within` | n/a |

## 9. Accessibility standards (WCAG 2.1 AA)
- **Focus ring (global):** 3px `--ink` outline, 3px offset, plus a 3px `--white` gap. On dark surfaces (hero, works, CTA, footer) the colours swap. Scroll rows draw it inside.
- **Contrast:** text on every surface pair listed in section 2 is at least 4.5:1 (large text 3:1). Text over photos relies on the gradient: re-check when a photo changes.
- **Tap targets:** controls are at least 44px tall (`--tap`) except inline text links and footer links.
- **Language:** `lang="et"` is set by the script at the top (the source is a fragment without an `<html>` tag).
- **Landmarks:** skip link, `<header>`, `<main tabindex="-1">`, `<footer>`, labelled `<nav>`s.
- **Images:** informative images have Estonian alt text. Decorative images (`alt=""`): hero logo, tile and news photos inside links that already have text.
- **Links:** every link goes to a real page. Open-in-new-window links announce it.
- **Motion:** see section 6.

## 10. Rules for changes
1. Need a new colour, size or spacing? Add a token to `:root` in `site/src/css/tokens.css` and document it here first.
2. New component? Reuse `.btn`, `.ctl`, `.chip`, `.tile`, `.b` before writing a new class.
3. Run `python3 site/build.py`, then open the page and check: nav collapse, carousels, 980px and 640px widths, keyboard focus, reduced motion.

## 11. Open decisions (not fixed by code)
- Quotes are copied from olly.ee and name real people (Jaak Võsu, Andre Abel). Confirm with Olly that the page may repeat them.
- No public rating found for Olly (no Google, Trustpilot or similar score). Add the real Google rating and review count once Olly has them; never estimate.
- Warranty years per coating (PE, PUR, AZ) are in Olly's PDFs but not on the page. Competitors lead with numbers (Ruukki: 30 to 50 years technical). Add the real figures.
- Not yet verified: a real 375px phone render, a screen reader pass, contrast of white text over each photo.

## Audit 2026-11-23 (design-system and design-taste-frontend)
**Score about 82/100.**
| Area | Result |
|---|---|
| Tokens | Colour: 0 hex literals outside `:root`. Type, radius, motion: tokenised. Spacing: scale exists, about 250 px literals remain (mostly landing page CSS); migrate when touched |
| Landing vs inner consistency | Fixed: sales reps (one card component), closing CTA (one component), news meta (tag chip + date), section headings (`--fs-h2` everywhere), section spacing (`--sp-section` everywhere) |
| taste-skill lint | 0 FAIL after fixes. Kept on purpose (your decisions): glass nav, shimmer text on key phrases, photo scrims, two-tone focus ring (accessibility), rounded cards and pills |
| taste-skill inspector | Product, category, news, about, contact: 0 to 1 FAIL left, all defended: long real article titles wrap to 3 lines at 390px; utility pages (documents, quote form) carry fewer than 4 pictures; no honest video clip found; three sideways rows on the landing page are intentional |
| Fixed from the inspector | Uppercase micro-labels, shadows on thumbs and buttons, hairline rules (spec rows now zebra tone, links underlined), eyebrow above the article title, card kicker moved below the title, icon-topped document rows, 14px grey body text, focal point (large page titles), no motion on inner pages (entrances and hover feedback added; reveals are transform-only so content is always visible) |

## Audit against ui-ux-pro-max (2026-11-23)
Checked in a 390px frame across 20 page types. Rules from the skill's 10 priority categories.
| Category | Result |
|---|---|
| Accessibility | Pass: every image has alt text, every control has a name or label, no unlabeled inputs, focus ring on all controls, zoom not blocked |
| Touch | Fixed: footer links, intro links, crumbs, sales rep phone and mail links, news "Vaata kõiki" and legal link now 44px tall. Info buttons are 24px with a 44px hit area (`::after`) |
| Performance | Fixed: all 156 local images without size now carry real width and height (no layout shift); below-fold images are lazy |
| Layout | Pass: no horizontal scroll on any checked page, viewport meta present |
| Typography and colour | Pass: body 16 to 18px, no text under 14px, no raw hex outside `:root` |
| Forms | Pass: visible labels, errors next to the field, hints behind an info button, no placeholder-only labels |
| Animation | Pass: three timings, reduced motion respected, transform and opacity only |
| Navigation | Pass: 6 links, breadcrumbs on every inner page, every page has its own URL |
Not covered: the skill's search tool (palettes, font pairings) was not run; app-only rules (safe areas, native icons) do not apply.

## Spacing system
- Blocks of a page (head, each content section, closing CTA, footer) are separated by one gap: `--sp-section` (96px, 64px on phones). Same on the landing page and every inner page; measured 96px between every block on 9 page types.
- Inside a block: heading to content `--sp-8` (40px), card gap `--gap` (16/24px), small groups `--sp-4` or less.
- Structure: sections have no padding of their own. Spacing comes from `main > * + *`. Inner pages are normalised by `page_wrap()` in `build.py` (a head block, content blocks, the CTA), so a new page cannot break the rhythm.

## Accent rule
Blue (`--accent`) marks primary buttons, the header button once the page is scrolled, and focus rings. The brighter `--accent-photo` is used for the shimmer phrase over photos. Tiles, arrows, avatars, tags and check marks are neutral. Overrides sit in the ACCENT RULE block of `site/src/css/components.css`.

## Changelog
- 4.8 (2026-11-28): images are built light (`build_images` in build.py, needs Pillow): every JPEG/PNG gets WebP at 480, 960 and its own width, and pages use `<picture>` with `srcset`/`sizes` (`picture{display:contents}`, so the `<img>` keeps its place and width/height); badges and logos are cut to twice their display size; CSS background photos use `image-set()`. Resized files are cached in `site/.imgcache`. The image weight of the home page goes from about 6.2 MB to 1.5 MB.
- 4.9 (2026-11-28): the landing intro's OLLY is a sharp SVG (`olly-wordmark.svg`, drawn from the logo's shapes) in liquid metal (`metal.js`, a plain-JS port of React Bits MetallicPaint, WebGL2). It is metal from the first frame: a still chrome gradient in the logo's shape (`.metal-flat`, CSS mask) shows until the moving metal is ready (about 0.3 s, no fade-in, `data-instant`) and stays without WebGL; the intro holds 2.8 s. Landing page only, decorative (`aria-hidden`).
- 4.10 (2026-11-28): the footer logo on every page has the same liquid metal on OLLY (`.f-logo`, `.f-metal`, the SVG wordmark, light chrome until ready or without WebGL), as wide as the brand column, without the "TERASPROFIILID" line; `metal.js` loads with `defer` on all pages and starts only when the footer comes near.
- 4.11 (2026-11-28): footer in 4 columns (brand, Tooted, Ettevõte, Kontakt). The six document links became one "Dokumendid" link under Ettevõte; "Privaatsuspoliitika" (and "Küpsiste seaded" with analytics) sits once, in the bottom bar. The metal logo is at most 20rem wide with softer colour fringes. On phones Tooted and Ettevõte stay side by side (footer 1819 → 1190 px). The landing page footer is the shared `footer_html()`; its hand copy in `home.body.html` is gone.
- 4.12 (2026-11-28): the header's glass pills have the same rim light as the secondary button (`.btn-glass`): the logo and link pills on wide screens, the joined burger+logo pill when compact or under 980px. Same CSS rules and the same `specular.js` pointer light; off on touch and with reduced motion.
- 4.13 (2026-11-28): link rule made consistent: a standalone text link in content is always underlined; links in the header, footer, crumbs, menus and cards are not (the place shows they are links). Fixed the two that broke it: "Vaata kõiki" in the news head and the sales reps' phone and e-mail on the landing page (underlined only on hover; the contact page already underlined them).
- 4.14 (2026-11-28): the header shows where you are. `nav_html()` reads the page's crumbs: the open section gets `aria-current` ("page" on the page itself, "true" on pages below it) and is a white chip in the header pill; the open category is tinted in the Tooted dropdown and the burger menu, as is the section in the burger menu. Static HTML, no script; pages outside the menu (quote form, privacy) mark nothing.
- 4.15 (2026-11-28): the production photos on the About page are an accordion (`.acc`, `accordion()` in build.py). The open panel is wide with its caption, the others are narrow strips in full colour (no greyscale, tilt or glow); hover, tap, Tab or Enter opens one (`site.js`), `aria-expanded` follows; phones get a sideways scroll-snap row. Tehtud tööd on the About page is the same works row as on the home page (`works_block()` copies it from `home.body.html`). Scrolling rows live in `rows.js` (home and inner pages): prev/next, a progress bar under the works row (`.rbar`, thumb width = visible share) and mouse drag-to-scroll with a grab cursor.
- 4.16 (2026-11-28): quote form without the fold. "Lisa täpsemad andmed" is gone: Sõnum and Objekti asukoht are always visible (optional), the roof details sit right after the services behind their own "Kas tead juba täpsemaid detaile?" question. The service group says "(kohustuslik)" to screen readers. Hints about drawings point to the file field when the form has an endpoint, otherwise to the reply email. `site.js` sends `quote_form_start` on the first input (own name, so GA4's automatic `form_start` is not counted twice); with `generate_lead` it shows how many leave half-way.
- 4.28 (2026-11-29): article page. Breadcrumbs stay on one line: the current page (it repeats the h1) ends in an ellipsis, and on phones a long parent is capped at 9em; links keep a 44px tap area through padding. The top "Tagasi uudiste juurde" link is gone (it repeated the Uudised crumb and its arrow pointed the wrong way); the article ends with a page-nav, "Kõik uudised" first, like "Kõik tooted" on category pages. Cover, text and page-nav are one block (`.art-body`), 32px under the title, so the text starts in the first screen on a phone.
- 4.29 (2026-11-29): fewer tokens. Removed: `--dark` (use `--ink`), `--on-dark-1`, `--on-dark-hover`, `--glass-lo`, `--field-border`, `--swatch-edge` (now `--edge`), `--scrim-photo`/`--scrim-tile`/`--scrim-cat`/`--scrim-hero` (now `--scrim` for cards and `--scrim-text` for page headers with text), and `--r-sm` (its uses take `--r-md`). Product colour swatches, `theme-color` and the manifest read tokens (`--paint-*`, `--bg`). Carousel arrows fade when disabled. The select chevron keeps `#121214` (`--ink`) inside its data-URI SVG, where a CSS variable cannot reach.
- 4.35 (2026-11-29): inner pages with a photo head (25 of them) open like the landing page: the photo starts at the top edge, full width with `--gap` round it, the menu sits on it and the breadcrumbs move into it above the title (`document()` in build.py moves them; on phones the last crumb is hidden, the title names the page). Taller head (`min(64svh,36rem)`). New token `--nav-clear`. Dark bands (`.cta-shell`, `.dshell`, works band) are as wide as the content on every page.
- 4.36 (2026-11-30): the news row on the home page keeps to the content width on both sides, like the works row: three cards fill it on desktop, two on tablets. On phones it runs edge to edge on both sides and the next card peeks in. Figma: inner photo heads, phone menu colour (`neutral/glass-dark-flat`) and the news row match the site; `brand/accent-ink` is an alias of ink.
- 4.37 (2026-11-30): CSS and JS links carry a content hash (`olly.css?v=…`), so after a deploy every visitor gets the new files at once instead of a cached copy.
- 4.38 (2026-11-30): fix for 4.35: `.cta-shell` and `.dshell` centre with `margin-inline` only, so the section spacing above a dark band is back (it had dropped to 0).
- 4.39 (2026-11-30): the home page news no longer scrolls: the three newest in the same `.ngrid` as the news page, "Vaata kõiki" for the rest. Removed `.nrow`, the `.ctl.flush` variant and the news entry in rows.js.
- 4.40 (2026-11-30): phones show the inner photo head like desktop (text on the photo, menu on top, `min(60svh,30rem)`), no more short picture over a dark block. The hero button is hidden on phones on every page (it sits in the top bar).
- 4.34 (2026-11-29): reveal starts at the first visible pixel (was 5–8% into the block and 8% above the screen edge, so tall blocks like the product rows looked like an empty page). On inner pages the blocks of the first screen are not hidden, so nothing fades out after load.
- 4.33 (2026-11-29): the Tooted dropdown and burger menu are the same grey as the header pills (`--glass-dark-flat`), no longer solid `--ink`. The landing page works band sits in `.wrap` like every section (it was full width; on the About page it already was in `.wrap`); `.works-shell` padding rules removed.
- 4.32 (2026-11-29): fewer neutrals. Removed `--accent-ink` (looked the same as `--ink`; text on amber is `--ink`). Every see-through colour is now `color-mix()` of `--ink` or `--white` (glass, edge, backdrop, scrims, shadow); before they used four bases (pure black, 18/18/20, 20/20/22, white). Solid neutrals: `--white`, `--bg`, `--tone`, `--tone-hover` (light), `--ink-3`, `--on-dark-2` (mid), `--muted`, `--dark2`, `--ink` (dark). Tick marks (`.ticks`, `.trust`) are the Lucide check as a CSS mask (`--check`), no longer the ✓ font glyph; the select arrow stroke is 2 like every icon.
- 4.31 (2026-11-29): code review. The About page value icons were hand-drawn (1.8px stroke); they are now Lucide shield-check, wrench and users from `src/icons/` at `--icon-lg`. The landing page loads `site.js` like every other page, so the figure count-up exists once (it reads `--dur-count`; the copy in home.js with a fixed 1200 ms is gone). Partner marquee pauses off screen, reviews rotate only in view and stop after a manual pick. Last timing and spacing literals moved to tokens (`--dur-fast`, `--sp-6`, `--tap`). Removed unused `depth_of()` and `ICON` from build.py.
- 4.30 (2026-11-29): article quotes. A `blockquote` block in pages.json takes `cite` and `role`; with them it renders as the `.quote` figure (initials, name, role), like the client quotes. In `.prose` the quote is `--fs-h3` medium with a 4px `--ink` rule on the left (neutral, per the accent rule). The first paragraph of an article is set at `--fs-quote` as a lead.
- 4.27 (2026-11-28): audience and language pass. The home page Tooted head has a link for homeowners under its intro text, "Milline profiil sobib sinu hoonele?", to the profile comparison (`katuse-ja-seinaprofiilid.html#vordlus`). Phone numbers are shown as +372 5698 0949 (mobile, 4+4) and +372 736 2549 (landline, 3+4); `tel:` links are unchanged. Estonian copy follows `.claude/skills/eesti-keel`: a space between number and unit (96 fixes, e.g. 475 mm), „…“ quotes, "alates 2001. aastast", "Preemiumklassi", and no agentive "poolt".
- 4.26 (2026-11-28): design system audit. Line height had 11 values and letter spacing 8; both are now four and three tokens (`--lh-*`, `--ls-*`). Icons use `--icon`, `--icon-sm`, `--icon-lg` (doc and back-link icons grow from 18 to 20px); round icon buttons use `--tap`, header controls `--nav-ctl`; the inner page title and review quote sizes are `--fs-title` and `--fs-quote`. Figure superscripts are one size (.4em).
- 4.25 (2026-11-28): clean-up after a full visual pass. Removed unused code: `.pcard`/`.pimg`/`.ptxt`, `.sw`, the old `html.lenis` rule and the unused `file-text` icon. Every colour outside tokens.css is now a token: `--metal-dark` (hero wordmark), `--metal-light` (footer wordmark), `--shadow-float` (consent card); font sizes and radii use `--fs-*` and `--r-*` (header button 16px, info dot `--fs-xs`, bars `--r-pill`). Fourteen selectors that were defined twice are merged into one rule each. The FAQ block starts at the same left edge as every other block on desktop.
- 4.24 (2026-11-28): PDF viewer page (`vaata.html`, `.pdf-bar`, `.pdfv`): title, page count and "Lae alla", then the pages full width as white cards. Phones without a built-in PDF viewer get it from "Vaata"; it needs the CORS header from README.md before it can show files from meedia.olly.ee.
- 4.23 (2026-11-28): the FAQ on category pages is as wide as the other blocks on phones (its data script had made the page wrap it twice). Quote form has an invisible spam trap (`.hp`).
- 4.22 (2026-11-28): one spacing grid, as Material 3, IBM Carbon and Atlassian do: 8px rhythm with a 4px half step. The five half-steps (6, 10, 18, 22, 28px) are gone and fixed literals in the header, buttons, cards and tiles now use `--sp-*`. Page margin and column gutter follow Material 3: 16px on phones, 24px from 641px; layouts divide 12 columns into 2, 3, 4 or 6. Buttons are 48px tall (was 50). FAQ questions no longer underline on hover (the box is the control, not a link); the arrow gets a tone circle instead.
- 4.21 (2026-11-28): on phones (≤640px) the variant comparison is one card per variant with every value under its label in two columns, instead of a wide table that showed one column at a time (Baymard: desktop comparison tables fail on narrow screens). Drag and remove work the same. The profile-type guide on category pages does the same: on phones the table is replaced by one card per type (`.gcards`, photo and name as the link, each fact under its label). Info buttons in spec rows sit on the first line of a wrapped label, not in its middle.
- 4.20 (2026-11-28): one slide indicator: position dots (reviews light on dark, product gallery `.vpos` ink on light); the gallery's "1 / 4" text is gone. Text buttons ("Eelmine", "Järgmine" under the landing rows) are underlined like every other text link.
- 4.19 (2026-11-28): link arrows are diagonal everywhere: forward up-right, back up-left (`arrow-up-left`); only gallery prev/next keep left/right. One page-end navigation (`.page-nav`, underlined links) on product, category and article pages, with no divider line; the article's "Järgmine samm" pill buttons are gone. Filter chips wrap on phones instead of scrolling sideways. Phone header: burger pill and button share one height, and below 380px the burger stands alone (no wordmark).
- 4.18 (2026-11-28): the menu folds and unfolds on one curve (`--ease-slow`, `--dur-nav`) for width, gap, padding and logo; the pill animates to its measured width (`--pill-w`), not a guessed max. Scroll has hysteresis: 24 px down folds it, 60 px up unfolds it (desktop), and small wobble does nothing. Article pages keep the back link inside the page head, so crumbs, back link, title and date sit together (12/8/12 px).
- 4.17 (2026-11-28): landing intro is shorter and hands over to the menu. The square opens after 1.4 s (was 2.8 s) or at the first scroll, tap or key; the metal wordmark flies into the menu logo with one transform (`--fly`, measured by INTRO) and fades as the menu fades in, so there is no jump. The hero photo is preloaded. Buttons never wrap (`.btn` white-space nowrap) and the hero keeps 5.5rem clear under the fixed header.
- 4.7 (2026-11-28): cookie consent, built only with `OLLY_GA_ID`: a small bottom-left card asks once ("Keeldu" and "Luba" have the same weight, answer kept in localStorage `olly-consent`), and "Küpsiste seaded" in the footer asks again, as the privacy page promises. The order steps on a product with only pictures promise a file upload only when the form has a server (`OLLY_FORM_ENDPOINT`); otherwise the drawing goes by e-mail.
- 4.8 (2026-11-28): every page type has its own hero photo (landing: the building; Tooted: the red barn; roof-profile category: an aerial of finished roofs; a product: its own card photo). On phones the category head is one block, a short photo with the text below it on dark, and its "Küsi pakkumist" is left to the top bar; filter chips sit on one row that scrolls sideways. Landing: the products section is titled "Tooted", the SheldCUBE banner is a slim bar, each figure (25+ years, 110 000 orders) is said once, and "25+" is white, as orange is kept for primary actions and the one shimmer phrase.
- 4.6 (2026-11-28): landing intro (inspired by React Bits ScrollExpand, as CSS plus a small inline script, `INTRO` in build.py): the OLLY wordmark over a small rounded square of the hero photo; the first scroll, key, tap or click, or 2.2 s, opens the photo to the full hero, then the menu and hero text fade in. Once per session; skipped with reduced motion, a #link or a scrolled page; no JS = plain hero. The hero photo is its own layer (`.hero-bg`) so the fixed menu is never clipped. Smoothness: keyframe animation on composited layers (`will-change`), and `scrollbar-gutter:stable` while scrolling is locked, so the page does not shift when the scrollbar returns.
- 4.5 (2026-11-27): the closing action of a card or panel (ask button) sits in its bottom-right corner, however short the content; a variant with only pictures shows "Kuidas tellida" (numbered steps) and "Saada joonis"; inner pages get their photo hero again (the breadcrumb data script had ended the page head early); form fields show grey example text; product descriptions that name nothing of their own title fall back to the lead.
- 4.4 (2026-11-27): the link card is the photo tile again (text on the picture, no white area), on the landing page and everywhere else; the white `.pcard` stays only for cards without a link. "Võrdle profiilitüüpe" removed from product page heads ("Võrdle variante" is on the same view; the profile-type comparison stays on the category page).
- 4.3 (2026-11-27): alignment rule written down and applied (page head, product toolbar, spec rows, panel action); arrows one size (20px) and centred in buttons; info notes open on hover with a mouse (click pins, touch taps); "N varianti valikus" left, "Võrdle variante" right; product pages end with "Tagasi: kategooria" and "Kõik tooted"; About page works end with "Sul on ka projekt mõttes? Räägime lähemalt."
- 4.2 (2026-11-27): one opening rule (below); open variant card is tinted `--tone`, no black frame on card or panel; "Sulge" carries a cross; a product with one variant shows its details open; spec rows round their own corners so info notes are not clipped; landing page work cards have no arrow or link (they all led to the news list); CTA strengths in white `--fs-md`, two columns; Tooted quality list at `--fs-md`; page-head buttons sit at the right edge; optional Google Analytics (`OLLY_GA_ID`, Consent Mode, events `generate_lead`, `click_phone`, `click_email`).
- 4.1 (2026-11-27): the link card is the white card (photo with arrow, title and line below) everywhere; the photo tile `.tile` is gone. "Tutvu toodetega" removed from category pages (the products follow right below). Variant card titles keep two lines so the spec boxes start on one line.
- 4.0 (2026-11-27): audit fixes. Docs point to `site/src/css/tokens.css`; phone breakpoint documented as 640px; product variant section rewritten and new components documented (gallery, comparison dialog, profile guide, FAQ, section filter, back link, form additions). New tokens `--fw-regular`, `--backdrop`; removed unused `--glass-dark-lo`. `99px` → `--r-pill`, numeric weights → `--fw-*`, scale-equal spacing literals → `--sp-*`. 16 inline styles moved to helper classes. Old one-per-row variant rules and duplicate `.specs` rules removed.
- **3.0 (2026-11-23):** Tooted overview page (menu, breadcrumbs and the landing button go there instead of scrolling the landing page); photo heroes and dark sections on all sub-pages; stronger hero scrim for readable text.
- **2.9 (2026-11-23):** header shows the OLLY wordmark only (`olly-wordmark.png`, cropped from the full logo); promise and About tiles are as tall as their content with the unit next to the figure; proof grid no longer overflows on phones (`minmax(0,1fr)` tracks); value cards have icons; membership cards carry the logos from the organisations' own sites.
- **2.8 (2026-11-23):** header redone: solid ink pills and one amber button, burger and logo in one pill on the left, no glass; primary button is one pill with an inner arrow circle that fills on hover; document buttons with icons and a steady row layout.
- **2.7 (2026-11-23):** from the Laws of UX review: variant key facts, collapsible specs, colour dots, search, group filters and comparison table; amber limited to primary actions; landing page cut to 8 sections (gallery and bento removed, no repeated figures); form button as two bubbles, required-fields note and a send path for a real endpoint (`data-endpoint` on the form, empty until a backend exists); partner strip with names and logos before the footer.
- **2.6 (2026-11-23):** spacing system (one block gap everywhere), menu bar with Avaleht and a Tooted dropdown, Tehtud tööd moved under Ettevõttest, reviews carousel with a companies strip, primary button with an inner round arrow, documents view / download actions, more opaque secondary button, and a strict motion rule: all entrance and scroll animations, GSAP and Lenis removed.
- **2.5 (2026-11-23):** ui-ux-pro-max pass: 44px touch targets on list and row links, image dimensions on every `<img>` (`content/imgsize.json`, `with_dims()` in `build.py`), global `img{height:auto}`.
- **2.4 (2026-11-23):** specular rim light limited to secondary buttons; form validation and messages restyled in the site's design (`--error`, `.err`, `.form-err`, `.form-ok`).
- **2.3 (2026-11-23):** form hints moved behind info buttons (`.info`, `.tip`).
- **2.2 (2026-11-23):** specular rim-light on all buttons (`specular.js`, `.btn::before/::after`).
- **2.1 (2026-11-23):** consistency pass and taste review: shared reps and CTA components, compact product and variant grids, document filter chips, page title scale, inner page motion, `.btn-ink`, `.strip` photo row, form beside a photo. Removed `.cta-band`, `.contact-grid`, `.kicker`.
- **2.0 (2026-11-23):** full olly.ee rebuilt in this system (37 pages, see [SITE-SCHEME.md](SITE-SCHEME.md)). Added the inner page kit (`site/src/inner.css`) and `site/` build. Tokens unchanged.
- **1.4 (2026-11-23):** proof grid cut down after a competitor and claims review: three promises (7 days delivery, offer in 1 working day, 110 000+ orders), two verbatim client quotes, one trust strip. Removed the photo tile, the duplicate 5 mln+ and 25+ figures and the third quote. Quotes now match olly.ee word for word.
- **1.3 (2026-11-23):** shimmer text on three key phrases (hero, proof grid, CTA). Added `.shimmer`, `--dur-shimmer`; `split()` now preserves shimmer words.
- **1.2 (2026-11-23):** stat band and testimonial carousel merged into one proof grid (stats and client quotes as bento tiles, like the Corda / Jasper references). Added `--accent-soft`, `.proof`, `.quote`, `.ava`, `.b.accent`. Removed `.stat-grid`, `.vrow`, `.vcard` and the testimonial arrows.
- **1.1 (2026-11-23):** from the user's design frames: hero logo above the headline removed, nav logo pill is glass with a white logo (ink after scroll), banner arrow and works-card arrow moved to the top right.
- **1.0 (2026-11-23):** tokens introduced for colour, type, space, radius, motion, layout. Type tokens renamed (`--s/--b/--h3/--lede/--h2/--d` → `--fs-sm/--fs-md/--fs-h3/--fs-lede/--fs-h2/--fs-display`). Undefined `--font` defined. Closed the broken `@media` block. Merged four carousel control styles and scripts. Removed unused `.btn-white`, `.case*`, `.stack`, `.t-grid`. Focus ring changed to two-tone.
- 3.1 (2026-11-23): CSS split into tokens/base/components/pages; 13 unused classes and duplicate rules removed; rem tokens for type, spacing, z-index and motion; one `.card` surface; disabled, hover and focus states added; class reference and state table documented.
- 3.2 (2026-11-23): audit cleanup. Removed the reviews carousel CSS and script, `.span6` and the unused `.card` alias (`.b` is the card base); breakpoints reduced to 640 / 980 / 981; new tokens `--tone-hover`, `--on-dark-hover`, `--dur-nav`, `--dur-reveal`; abbreviated class names renamed (`solution`, `solution-grid`, `card-icon`, `menu-toggle`, `menu-sub`, `menu-row`); 21 classes documented. Layout verified identical on 38 pages at 390, 820 and 1280 px.
- 3.3 (2026-11-23): all rgba colours moved to tokens (overlays, dark glass, scrims, edges); spacing in padding, margin and gap now uses `--sp-*` / `--gap` with five new half-steps. Layout verified identical on 38 pages at 390, 820 and 1280 px.
- 3.7 (2026-11-26): product pages match olly.ee: full technical data visible (no key-facts summary or "show more"), list values such as Eelised one per line, tips under the value, picture captions (87 added from olly.ee by `site/tools/enrich_products.py`), colour names next to the swatches.
- 3.8 (2026-11-26): each variant shows up to four key figures (`KEY_SPECS` in build.py: kasutusala, kasulik laius, materjali paksus, katusekalle, profiili kõrgus), benefits as a tick list, and the rest under "Täpsemad tehnilised andmed" (`details.more-specs`). The comparison table opens from a "Võrdle variante" button in a dialog (`.cmp-dlg`): dark header row, variant names stay in view while columns scroll, zebra rows, '–' read as "pole" by screen readers. In use icons: chevron-down, columns-3, x.
- 3.9 (2026-11-26): notes on a technical value (e.g. "Kasulik laius võib jääda…") open from an info button next to the label, same `.info` + `.tip` pattern as the quote form.

### SEO, structured data and page outline (2026-11-27)
Every page: one h1, then h2 and h3 without skipping a level. Footer column titles are h2, office names h3 (styles unchanged). A product page whose variants have no group heading gets a hidden `h2.sr` "Tootevariandid"; the news list has a hidden "Kõik uudised". `<title>` is built by `page_title()` (brand suffix only when it fits in 60 characters), the description by `meta_desc()` (≤160). JSON-LD comes from `ld()`: Organization (every page), BreadcrumbList (from `crumbs()`), ItemList (category), FAQPage (profile FAQ), Article (news). `llms.txt` and the sitemap `lastmod` are written in `write_site_files()`.

Product pages end with "Veel kategoorias …" (`siblings_row`, the same `.others` tiles as the category page). The CTA band has a text link to the contact page under its buttons (`.cta-more`, full tap height).

### Buttons and links (2026-11-27)
Every blue button carries the arrow (`.btn-go`, added by `go_buttons()` for any `btn btn-accent…` class list); the compact header button (`.nav-cta`) is the one exception. Primary button text is white. Secondary: `.btn-tone` on light, `.btn-glass` on photos and dark bands.

Text links, three kinds, one underline offset (`--ul-offset`, .2em): **standalone** links (`.who-links`, `.cta-more`, FAQ and guide links, "Muuda või lisa andmeid") are 600 weight and always underlined; **in-text** links (`.prose a`, office addresses) keep the text weight and are underlined; **navigation** links (breadcrumbs, footer, sales reps) are underlined on hover only. Every link outside running text has a 44px tap height.
