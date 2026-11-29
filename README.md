# Olly Terasprofiilid website

Static site, 38 pages, built by `python3 site/build.py` into `site/dist/`. Design rules: [DESIGN-SYSTEM.md](DESIGN-SYSTEM.md). Page list: [SITE-SCHEME.md](SITE-SCHEME.md). Checked 2026-11-23 with a script over the built HTML.

## Routes and flows (all verified)
- 38 pages, 0 broken internal links, 0 broken anchors, 0 missing images, CSS or scripts, every page has one `h1`, a skip link, `main`, `nav`, `footer`, title and description. Every page is reachable from the nav, a category, a card or a footer link. Every page also has icons, canonical and share-preview tags.
- Main path: Avaleht -> Tooted -> kategooria -> toode -> "Küsi pakkumist" -> `kusi-pakkumist.html#vorm` (the form itself, not the top of the page).
- Every "Küsi pakkumist" link (header, hero, category, product, CTA bands) ends at the form. Phone and mail links: `tel:` and `mailto:`.
- "Tehtud tööd" is a section of Ettevõttest (`ettevottest.html#tehtud-tood`). Footer document links open the matching filter on `dokumendid.html#...`.
- Images are local (`assets/img`). The only remote items are 198 PDF links on `meedia.olly.ee` (Olly's own documents, open in a new tab) and 4 outbound links (2 maps, koda.ee, katuseliit.ee).

## Build, run and deploy
- Needs Python 3 and Pillow (`pip install Pillow`).
- Build: `python3 site/build.py` writes the site to `site/dist/` and runs `site/tools/check.py`; any problem fails the build.
- Run locally: `python3 site/tools/serve.py 8765 site/dist`, then open http://localhost:8765/.
- Production build: `OLLY_TARGET=prod python3 site/build.py` (the landing page becomes a full document with `<!doctype>`, `lang="et"` and viewport).
- Deploy: every push to `main` builds with `OLLY_TARGET=prod` and publishes `site/dist/` to GitHub Pages (`.github/workflows/pages.yml`).
- Domain for canonical, sitemap and share previews: `SITE_URL` in `site/build.py` (now `https://www.olly.ee`).
- Optional build settings: `OLLY_FORM_ENDPOINT` (quote form server, see below), `OLLY_GA_ID` (analytics, see below).

## Project layout
| Path | What |
|---|---|
| `site/build.py` | One template per page type; builds every page from the content files |
| `site/content/` | `pages.json` (all page content), `guide.json` (profile guide and FAQ), `imgout.json` and `imgsize.json` (image map and sizes) |
| `site/src/css/` | `tokens.css`, `base.css`, `components.css`, `pages.css`, joined into `assets/css/olly.css` |
| `site/src/js/` | Page scripts, copied as they are |
| `site/src/icons/` | SVG icons inlined at build time |
| `site/assets/img/` | Local images |
| `site/tools/` | `check.py` (build checks), `serve.py` (local server), `scheme.py` (regenerates SITE-SCHEME.md) |

## Site files and metadata (taken from olly.ee where it exists)
| Item | Source | Where |
|---|---|---|
| Favicon, 512 icon, Apple touch icon | olly.ee `icon.png` | `site/assets/img/icon-512.png`, `apple-touch-icon.png`, `favicon-48.png`; linked on every page |
| Web manifest | olly.ee manifest (fields and name) | `manifest.webmanifest` |
| Canonical and Open Graph, Twitter card | olly.ee page head (same site name, locale `et_EE`, same share image) | generated per page by `head_extra()` |
| `robots.txt` | olly.ee policy: search allowed, AI training not, 31 crawlers blocked | generated in `write_site_files()` |
| `sitemap.xml` | the 38 pages | generated |
| `404.html` | new, in the site layout, `noindex` | generated |
| Landing page full document | production build (see above) | `OLLY_TARGET=prod` |
| Cookie wording | olly.ee has a cookie-settings button; this site sets no cookies, so the footer now says "Privaatsuspoliitika" only | add a consent tool if analytics or marketing cookies are added |

## Still open (could not be found on olly.ee)
| # | Item | Why |
|---|---|---|
| 1 | Quote form has no server. Without one, "Saada päring" opens the visitor's mail app (`mailto:olly@olly.ee`, message shortened to fit about 2000 characters). Build with `OLLY_FORM_ENDPOINT=<url>`: the form then posts `FormData` (with files) and shows the confirmation only after the server accepts it | No form service or server address yet |
| 2 | The four "Tehtud tööd" cards link to the news list | On olly.ee those cards link to `#` (nowhere). Point each to an article when one exists |
| 3 | Some product and category texts come from olly.ee (a few awkward phrases) | Copy owner to review |
| 4 | **Before launch, critical for Google:** live olly.ee URLs have no `.html` (`/katuse-ja-seinaprofiilid`), the new files do. Cloudflare Pages, Netlify or Vercel: serve without `.html` and switch canonical, sitemap and internal links to the same form in `build.py`. Other hosts: 301 from every old address (list in `SITE-SCHEME.md`) to the new one, and one of www / non-www to the other. Old names like `TrapetsprofiilT20` stay as they are on purpose, they are the live URLs | GitHub Pages is the preview; host for olly.ee not chosen yet |

## Analytics and consent
- Build with `OLLY_GA_ID=G-XXXXXXX`. Without it there is no Google code and no cookie banner.
- With it: a banner asks once ("Keeldu" / "Luba"), "Küpsiste seaded" in the footer asks again. Nothing from Google loads before "Luba" (`ollyGA()` in `build.py`, called from `nav.js`); "Keeldu" after "Luba" stops collection at once.
- Events: `quote_cta_click` (`location`: header, hero, category_hero, product, banner, intro, footer, content), `quote_form_start`, `generate_lead` (`method`, `service`, `product`; only real sends), `quote_mail_opened` (mail app opened, not a sent request), `click_phone`, `click_email`. No names, e-mails or phone numbers of visitors are sent.
- In GA: mark `generate_lead` as a key event; register `method`, `service`, `product`, `location` as event-scoped custom dimensions; turn off enhanced measurement's form interactions (the site sends its own).

## PDF viewer on phones (needs one change by Olly)

Android Chrome has no PDF viewer, so "Vaata" downloads the file. Where the browser reports no viewer (`navigator.pdfViewerEnabled === false`), site.js sends "Vaata" to `vaata.html`, which shows the PDF on the page with PDF.js (3.11.174 from cdnjs, loaded only there). Desktop and iPhone keep opening the PDF directly.

**To do for Olly:** meedia.olly.ee must let the site read the files. In Cloudflare for olly.ee: Rules → Transform Rules → Modify Response Header, when hostname is `meedia.olly.ee` and the path ends in `.pdf`, set `Access-Control-Allow-Origin: https://olly.ee` (use the site's real address; `https://www.olly.ee` too if it is served there). Until then the viewer says it cannot open the file and offers "Lae alla", so nothing gets worse. The viewer only opens files from this site or meedia.olly.ee.

## Spam protection

The quote form has a hidden trap field (`_gotcha`, Formspree reads it too) and ignores a send within 3 s of opening the page; both only matter once `OLLY_FORM_ENDPOINT` is set (without it the visitor's own mail app sends). The server should also drop requests where `_gotcha` is filled. If spam still gets through, add Cloudflare Turnstile (no puzzle for people, no Google cookies).

## Not-found page

`404.html` is built into `site/dist` and works at any depth (`<base href="/">`). Netlify, Cloudflare Pages and GitHub Pages use it on their own; on Apache add `ErrorDocument 404 /404.html`, on nginx `error_page 404 /404.html;`. The local preview (`python3 site/tools/serve.py`) serves it too; plain `python3 -m http.server` does not.

## Checks
`site/build.py` ends with `site/tools/check.py`: broken links and anchors, missing images and assets, unlabelled fields, empty links and buttons, heading skips, duplicate ids, orphan pages. Any problem fails the build.

## Breakpoints
640 (phone), 980 (tablet: nav collapses to burger), 981 and up (desktop). Verified 2026-11-29 on all 39 pages at 320, 360, 375, 390, 414, 480, 640, 641, 768, 820, 980, 981, 1024, 1280, 1440 and 1920: no sideways scroll, nothing outside the screen, no text under 13px, form fields 16px or larger (no iOS zoom), every tap target at least 24px (44px for buttons and the info "i").

## Motion
Reveal on scroll (landing page and inner page blocks), number count-up on the landing page and the About page (`--dur-count`), header morph between links and burger, hover nudge on arrows, marquee on the partner strip (paused while off screen), reviews change every 7 s only while in view and stop for good once the visitor picks one. Everything stops under `prefers-reduced-motion`; nothing stays hidden without script.

## Forms and states
Required fields: name, e-mail, service. Required fields carry a star; the intro above the form says that starred fields are required and the rest can stay empty. Optional fields have no marker. Errors appear under the field with a fix hint; a summary appears above the button. Fields, buttons and filter chips have hover, focus and disabled states.
