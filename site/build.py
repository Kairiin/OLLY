"""Build the Olly site from content/pages.json into dist/.

    python3 build.py

Inputs : content/pages.json (extracted from olly.ee), src/*.css, src/js/*.js, src/home.body.html, assets/img
Output : dist/*.html, dist/assets/{css,js,img}
One template per page type (see SITE-SCHEME.md). Tokens and components live in src/css/ (tokens, base, components, pages).
"""
import hashlib, html, json, os, re, shutil, sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
P = json.load(open("content/pages.json"))
IMGOUT = json.load(open("content/imgout.json"))
IMGSIZE = json.load(open("content/imgsize.json"))
E = lambda s: html.escape(str(s), quote=True)
# colour tokens from tokens.css: the page background for theme-color, and each paint shade by hex for the swatches
_TOK = dict(re.findall(r"--([\w-]+):\s*(#[0-9A-Fa-f]{3,8})", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src/css/tokens.css"), encoding="utf-8").read()))
BG = _TOK["bg"]
PAINT = {v.upper(): k for k, v in _TOK.items() if k.startswith("paint-")}


def paint(hexv):
    """A product colour as its token; a shade missing from tokens.css stops the build."""
    if hexv.upper() not in PAINT:
        sys.exit(f"colour {hexv} has no --paint-* token in src/css/tokens.css")
    return f"var(--{PAINT[hexv.upper()]})"
_seen = set()
for _d in P.values():  # some scraped pages carry another product's description: those fall back to their own lead
    if isinstance(_d, dict) and _d.get("desc"):
        # also when the description names nothing from the page's own title (e.g. a roof-bridge text on a flashing page)
        own = any(w[:6].lower() in _d["desc"].lower() for w in re.findall(r"\w{5,}", _d.get("h1") or _d.get("title", "")))
        if (_d["desc"] in _seen or (_d.get("type") == "product" and not own)) and _d.get("lead"):
            _d["desc"] = _d["lead"][0] if isinstance(_d["lead"], list) else _d["lead"]
        _seen.add(_d["desc"])

CATS = ["katuse-ja-seinaprofiilid", "lisaplekid-ja-liistprofiilid", "katusetarvikud", "katuse-turvatooted", "vihmaveesusteem"]
# articles: the product category they belong to (prefills the quote form) and the next step for a reader still researching
PROF = "katuse-ja-seinaprofiilid"
ARTICLES = {
    "uudised/katuseprofiili-valimine": (PROF, [("Võrdle profiilitüüpe", "/katuse-ja-seinaprofiilid#vordlus"), ("Vaata katuseprofiile", "/katuse-ja-seinaprofiilid")]),
    "uudised/mis-on-pur-pinnakate": (PROF, [("Võrdle profiilitüüpe", "/katuse-ja-seinaprofiilid#vordlus"), ("Vaata katuseprofiile", "/katuse-ja-seinaprofiilid")]),
    "uudised/top-10-pohjust-miks-paigaldada-teraskatus": (PROF, [("Võrdle profiilitüüpe", "/katuse-ja-seinaprofiilid#vordlus"), ("Vaata katuseprofiile", "/katuse-ja-seinaprofiilid")]),
    "uudised/terasprofiilide-lai-kasutus": (PROF, [("Vaata katuse- ja seinaprofiile", "/katuse-ja-seinaprofiilid")]),
    "uudised/uus-tehas-ja-klassikprofiil": (PROF, [("Vaata Klassikprofiile", "/katuse-ja-seinaprofiilid/klassikprofiil")]),
    "uudised/klassik-profiili-tootmisliin-soomes-valmis": (PROF, [("Vaata Klassikprofiile", "/katuse-ja-seinaprofiilid/klassikprofiil")]),
    "uudised/katusetarvikud-juhend": ("katusetarvikud", [("Vaata katusetarvikuid", "/katusetarvikud"), ("Aluskatted", "/katusetarvikud/aluskate")]),
    # company news: no product of their own, so the next step is the range or a person to talk to
    "uudised/terminal-maekula-teenindusjaam": (PROF, [("Vaata katuseprofiile", "/katuse-ja-seinaprofiilid"), ("Ettevõttest ja tehtud tööd", "/ettevottest#tehtud-tood")]),
    "uudised/uus-tehas-peaaegu-valmis": ("", [("Vaata tooteid", "/tooted"), ("Ettevõttest", "/ettevottest")]),
    "uudised/kauba-transport": ("", [("Vaata tooteid", "/tooted"), ("Kontakt ja müügiesindajad", "/kontakt")]),
}
SITE_URL = "https://www.olly.ee"  # production domain: canonical, sitemap and share previews
GA_ID = os.environ.get("OLLY_GA_ID", "").strip()  # Google Analytics 4 measurement ID (G-XXXXXXX); empty = no analytics
PROD = os.environ.get("OLLY_TARGET") == "prod"
FORM_ENDPOINT = os.environ.get("OLLY_FORM_ENDPOINT", "").strip()  # where the quote form posts (form service or Olly's server)
# without an endpoint: preview builds show the confirmation as if sent (demo); production falls back to the visitor's mail app
FORM_MODE = "" if FORM_ENDPOINT else ("" if PROD else ' data-demo="1"')
if PROD and not FORM_ENDPOINT:
    print("WARNING: OLLY_FORM_ENDPOINT is empty, the quote form will open the visitor's mail app instead of sending")  # prod: landing page as a full HTML document; default: fragment for the artifact preview
OG_IMAGE = "assets/img/dji-0471-scaled-514626.jpg"


def head_extra(slug, title, desc, depth):
    """Icons, manifest, canonical and share-preview tags for one page."""
    root = "../" * depth
    url = SITE_URL + "/" + ("" if slug == "index" else slug + ".html")
    return (f'<link rel="icon" href="{root}assets/img/favicon-48.png" type="image/png" sizes="48x48">'
            f'<link rel="icon" href="{root}assets/img/icon-512.png" type="image/png" sizes="512x512">'
            f'<link rel="apple-touch-icon" href="{root}assets/img/apple-touch-icon.png">'
            f'<link rel="manifest" href="{root}manifest.webmanifest">'
            f'<link rel="canonical" href="{url}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="Olly Terasprofiilid"><meta property="og:locale" content="et_EE">'
            f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc[:300])}"><meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{SITE_URL}/{OG_IMAGE}"><meta property="og:image:alt" content="Olly Terasprofiilid">'
            f'<meta name="twitter:card" content="summary_large_image">' + ld(ORG) + ga_tag())


def ga_tag():
    """Google Analytics 4, only with consent: nothing from Google loads until the visitor says "Luba" (as the privacy policy promises).
    ollyGA() sets up gtag and adds gtag.js; it runs at once when consent is already stored, otherwise from the banner (nav.js)."""
    if not re.fullmatch(r"G-[A-Z0-9]{4,12}", GA_ID):
        return ""
    return ("<script>function ollyGA(){if(window.gtag)return;window.dataLayer=window.dataLayer||[];"
            "window.gtag=function(){dataLayer.push(arguments)};"
            "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'granted'});"
            f"gtag('js',new Date());gtag('config','{GA_ID}');"
            f"var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id={GA_ID}';document.head.appendChild(s)}}"
            "try{if(localStorage.getItem('olly-consent')==='granted')ollyGA()}catch(e){}</script>")


ORG = {"@type": "Organization", "@id": SITE_URL + "/#org", "name": "Olly Terasprofiilid AS", "alternateName": "Olly", "url": SITE_URL + "/",
       "logo": SITE_URL + "/assets/img/icon-512.png", "foundingDate": "2001", "email": "olly@olly.ee", "telephone": "+3727362549",
       "address": {"@type": "PostalAddress", "streetAddress": "Tähe 110", "postalCode": "51013", "addressLocality": "Tartu", "addressCountry": "EE"},
       "areaServed": "EE"}
MONTHS = ["jaanuar", "veebruar", "märts", "aprill", "mai", "juuni", "juuli", "august", "september", "oktoober", "november", "detsember"]


def ld(obj):
    """Structured data (JSON-LD) for search engines and AI assistants."""
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", **obj}, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def page_url(path):
    """Absolute URL of a site path such as /tooted or /."""
    path = path.split("#")[0].strip("/")
    return SITE_URL + "/" + (path + ".html" if path else "")


def iso_date(et):
    """'6. juuni 2026' -> '2026-06-06'; empty when the text is not a date."""
    m = re.match(r"(\d{1,2})\.\s*(\w+)\s+(\d{4})", et or "")
    if not m or m.group(2).lower() not in MONTHS:
        return ""
    return f"{m.group(3)}-{MONTHS.index(m.group(2).lower()) + 1:02d}-{int(m.group(1)):02d}"


def meta_desc(t):
    """Search snippet: at most 160 characters, cut at a sentence end when one is close, else at a word."""
    t = " ".join(t.split())
    if len(t) <= 160:
        return t
    cut = t[:160]
    end = cut.rfind(". ")
    if end >= 80:
        return cut[:end + 1]
    return cut[:157].rsplit(" ", 1)[0].rstrip(",;:–-") + "…"


def page_title(t):
    """Title tag of at most 60 characters: brand suffix when it fits, a long headline cut at a word."""
    if len(t) + 22 <= 60:
        return f"{t} | Olly Terasprofiilid"
    if len(t) <= 60:
        return t
    return t[:59].rsplit(" ", 1)[0].rstrip(",;:–-") + "…"


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600&display=swap" rel="stylesheet">')
CONTACT = {"phone": "+372 736 2549", "tel": "+3727362549", "mail": "olly@olly.ee"}
DOC_IDS = {"Paigaldusjuhendid": "paigaldusjuhendid", "Kasutus- ja hooldusjuhendid": "kasutus-ja-hooldusjuhend",
           "Toimivusdeklaratsioonid ja sertifikaadid": "toimivusdeklaratsioonid-ja-sertifikaadid",
           "Garantiitingimused": "garantiitingimused", "ISO sertifikaadid": "iso-sertifikaadid", "Muud dokumendid": "muud"}


def go_buttons(page):
    """Primary buttons: the label and a plain diagonal arrow."""
    # every primary button gets the arrow, except the compact header button
    def f(m):
        label = re.sub(r"\s*(?:<span[^>]*>→</span>|→)\s*$", "", m.group(3)).strip()
        return f'<a class="btn btn-accent btn-go{m.group(1)}"{m.group(2)}><span class="bt">{label}</span><span class="bd" aria-hidden="true">↗</span></a>'
    def fb(m):
        return f'<button class="btn btn-accent btn-go{m.group(1)}"{m.group(2)}><span class="bt">{m.group(3).strip()}</span><span class="bd" aria-hidden="true">↗</span></button>'
    page = re.sub(r'<button class="btn btn-accent((?: (?!nav-cta)[\w-]+)*)"([^>]*)>(.*?)</button>', fb, page, flags=re.S)
    return re.sub(r'<a class="btn btn-accent((?: (?!nav-cta)[\w-]+)*)"([^>]*)>(.*?)</a>', f, page, flags=re.S)


def with_dims(page):
    """Give every local <img> its real width and height so the layout does not jump while images load."""
    page = go_buttons(page)
    def f(m):
        tag = m.group(0)
        if " width=" in tag:
            return tag
        sz = IMGSIZE.get(os.path.basename(re.search(r'src="([^"]+)"', tag).group(1)))
        return tag if not sz else tag[:-1] + f' width="{sz[0]}" height="{sz[1]}">'
    return re.sub(r'<img [^>]*src="[^"]*assets/img/[^"]+"[^>]*>', f, page)


def asset(part):
    return next(v for k, v in IMGOUT.items() if part in k)


def rel(path, depth, home=False):
    """site path ('/x/y', '/', '/#tooted') -> relative file link"""
    root = "../" * depth
    if path.startswith("http") or path.startswith("mailto:") or path.startswith("tel:"):
        return path
    anchor = ""
    if "#" in path:
        path, anchor = path.split("#", 1)
        anchor = "#" + anchor
    if path in ("", "/"):
        return (anchor or "#top") if home else f"{root}index.html{anchor}"
    return f"{root}{path.strip('/')}.html{anchor}"


# ---------- shared chrome
def nav_links(depth, home):
    return [("Avaleht", rel("/", depth, home)), ("Tooted", rel("/tooted", depth)), ("Uudised", rel("/uudised", depth)),
            ("Ettevõttest", rel("/ettevottest", depth)), ("Dokumendid", rel("/dokumendid", depth)), ("Kontakt", rel("/kontakt", depth))]


def nav_html(depth, home=False, cur=()):
    """cur: the crumb labels after "Avaleht" (["Tooted", "Katusetarvikud", ...]), so the header shows where you are."""
    root = "../" * depth
    links = nav_links(depth, home)
    cat_links = [(P[c]["title"], rel("/" + c, depth)) for c in CATS]
    cur = ["Avaleht"] if home else list(cur)

    def at(label, level):  # aria-current: "page" on the page itself, "true" on the section it sits in
        if len(cur) <= level or cur[level] != label:
            return ""
        return ' aria-current="page"' if len(cur) == level + 1 else ' aria-current="true"'
    pill = ""
    for t, h in links:
        if t == "Tooted":  # dropdown with the five product categories
            sub = "".join(f'<a href="{ch}"{at(ct, 1) if cur[:1] == ["Tooted"] else ""}>{E(ct)}</a>' for ct, ch in cat_links)
            pill += f'<div class="pdrop"><a href="{h}" aria-haspopup="true"{at(t, 0)}>Tooted</a><div class="submenu"><div class="sm-in">{sub}</div></div></div>'
        else:
            pill += f'<a href="{h}"{at(t, 0)}>{t}</a>'
    panel = ""
    for t, h in links:
        subs = ""
        if t == "Tooted":
            subs = "".join(f'<a class="sub" href="{ch}"{at(ct, 1) if cur[:1] == ["Tooted"] else ""}>{E(ct)}</a>' for ct, ch in cat_links)
        if t == "Ettevõttest":
            subs = f'<a class="sub" href="{rel("/ettevottest", depth)}#tehtud-tood">Tehtud tööd</a>'
        if subs:  # parent link plus a chevron that opens its sub-links
            sid = "menu-sub-" + ("tooted" if t == "Tooted" else "firma")
            panel += f'<div class="menu-row"><a href="{h}"{at(t, 0)}>{t}</a><button type="button" class="menu-toggle" aria-expanded="false" aria-controls="{sid}" aria-label="Näita: {t}"></button></div><div class="menu-sub" id="{sid}" hidden>{subs}</div>'
        else:
            panel += f'<a href="{h}"{at(t, 0)}>{t}</a>'
    logo = root + asset("olly-logo-transparent")
    return f'''<nav class="top" aria-label="Peamenüü">
    <div class="nav-l">
      <button type="button" class="burger" id="burger" aria-label="Ava menüü" aria-expanded="false" aria-controls="menuPanel"><span aria-hidden="true"><i></i><i></i></span></button>
      <a class="logo" translate="no" href="{rel('/', depth, home)}" aria-label="Olly avaleht"><img width="586" height="182" src="{root}assets/img/olly-wordmark.png" alt="Olly"></a>
      <div class="pill">{pill}</div>
      <div class="menu-panel" id="menuPanel" aria-hidden="true">{panel}</div>
    </div>
    <a class="btn btn-accent nav-cta" href="{rel('/kusi-pakkumist', depth)}">Küsi pakkumist</a>
  </nav>'''


def consent_on():
    return bool(re.fullmatch(r"G-[A-Z0-9]{4,12}", GA_ID))


# with Google Analytics: a banner asks once (both answers equal weight), "Küpsiste seaded" in the footer reopens it (nav.js)
CONSENT_LINK = '<button type="button" class="f-link" data-consent-open>Küpsiste seaded</button>' if consent_on() else ""
CONSENT_BOX = ('<div class="consent" id="consent" role="region" aria-label="Küpsiste nõusolek" hidden><p>Kasutame Google Analyticsi, et näha, kuidas saiti kasutatakse. '
               'Analüütikaküpsised lähevad tööle ainult sinu loal.</p><div class="acts"><button type="button" class="btn btn-tone" data-consent="denied">Keeldu</button>'
               '<button type="button" class="btn btn-tone" data-consent="granted">Luba</button></div></div>') if consent_on() else ""


def footer_html(depth):
    root = "../" * depth
    certs = root + asset("footer-logos")
    prods = "".join(f'<li><a href="{rel("/" + c, depth)}">{E(P[c]["title"])}</a></li>' for c in CATS)
    return f'''<footer>
  <div class="in">
    <div class="f-grid">
      <div class="f-brand">
        <div class="f-logo" role="img" aria-label="Olly Terasprofiilid"><div class="metal f-metal" data-src="{root}assets/img/olly-wordmark.svg" data-scale="1" data-dispersion=".08"><span class="metal-flat" style="-webkit-mask-image:url({root}assets/img/olly-wordmark.svg);mask-image:url({root}assets/img/olly-wordmark.svg)"></span></div></div>
        <p>Preemiumklassi katusematerjalid aastast 2001.</p>
        <img width="495" height="67" class="cert" src="{certs}" alt="Sertifikaadid ja liikmelisused: CE, ISO 9001 Bureau Veritas, Eesti Katuse- ja Fassaadimeistrite Liit" loading="lazy">
      </div>
      <nav aria-label="Tooted"><h2>Tooted</h2><ul>{prods}</ul></nav>
      <nav aria-label="Ettevõte"><h2>Ettevõte</h2><ul><li><a href="{rel('/ettevottest', depth)}">Ettevõttest</a></li><li><a href="{rel('/ettevottest', depth)}#tehtud-tood">Tehtud tööd</a></li><li><a href="{rel('/uudised', depth)}">Uudised</a></li><li><a href="{rel('/dokumendid', depth)}">Dokumendid</a></li><li><a href="{rel('/kontakt', depth)}">Kontakt</a></li></ul></nav>
      <div class="k"><h2>Kontakt</h2>
        <div class="top"><a href="mailto:{CONTACT['mail']}">{CONTACT['mail']}</a><a href="tel:{CONTACT['tel']}">{CONTACT['phone'].replace(' ', '&nbsp;')}</a></div>
        <h3>Müügikontor</h3><p>E–R 9.00–17.00</p><p>Tähe 110, 51013 Tartu, Eesti</p>
        <h3>Tootmine ja ladu</h3><p>E–R 8.00–16.00</p><p>Kassinurme, 48410 Jõgevamaa, Eesti</p></div>
    </div>
    <div class="f-bottom"><span>© 2026 Olly Terasprofiilid. Kõik õigused kaitstud.</span><span class="f-legal"><a href="{rel('/privaatsus', depth)}">Privaatsuspoliitika</a>{CONSENT_LINK}</span></div>
  </div>
</footer>{CONSENT_BOX}'''


def document(title, desc, body, depth, js=()):
    root = "../" * depth
    m = re.search(r"<h1>(.*?)</h1>", body)
    if m:
        n = len(html.unescape(m.group(1)))
        cls = "t1" if n <= 24 else "t2" if n <= 40 else ""
        if cls:
            body = body.replace(m.group(0), f'<h1 class="{cls}">{m.group(1)}</h1>', 1)
            body = body.replace('<div class="ph"><h1', '<div class="ph xl"><h1', 1)
    # photo head: the page starts with the photo (as the landing page) and the crumbs sit in it, above the title
    body = re.sub(r'(<nav aria-label="Asukoht">.*?</nav>)(<script type="application/ld\+json">.*?</script>)?\s*(<div class="cat-hero">.*?<div class="in">)', r'\2\3\1', body, count=1, flags=re.S)
    ol = re.search(r'<ol class="crumbs">(.*?)</ol>', body)  # the crumbs tell the header which section is open
    trail = re.findall(r"<li>(?:<a [^>]*>|<span [^>]*>)([^<]+)<", ol.group(1))[1:] if ol else []
    scripts = "".join(f'<script src="{root}assets/js/{j}"></script>' for j in ("nav.js", "specular.js", "rows.js", "site.js")) + f'<script src="{root}assets/js/metal.js" defer></script>'
    return with_dims(f'''<!doctype html>
<html lang="et" class="inner">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(page_title(title))}</title><meta name="description" content="{E(meta_desc(desc))}">
<meta name="theme-color" content="{BG}">{FONTS}
<link rel="stylesheet" href="{root}assets/css/olly.css"></head>
<body>
<a class="skip" href="#main">Mine põhisisu juurde</a>
<header>{nav_html(depth, cur=[html.unescape(t) for t in trail])}</header>
{body}
{footer_html(depth)}
{scripts}
</body></html>''')


def crumbs(trail, depth):
    items = [("Avaleht", "/")] + trail
    out = []
    for n, (t, p) in enumerate(items):
        if n == len(items) - 1:
            out.append(f'<li><span aria-current="page">{E(t)}</span></li>')
        else:
            out.append(f'<li><a href="{rel(p, depth)}">{E(t)}</a></li>')
    data = ld({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": t, "item": page_url(p)} for n, (t, p) in enumerate(items)]})
    return f'<nav aria-label="Asukoht"><ol class="crumbs">{"".join(out)}</ol></nav>{data}'


def cta_band(depth, title="Plaanid uut katust?", text="Aitame valida sinu katusele õige lahenduse ja koostame personaalse pakkumise järgmiseks tööpäevaks.", ticks=()):
    """Closing call to action: the same component as the landing page (.cta)."""
    tk = ('<ul class="ticks">' + "".join(f"<li>{E(t)}</li>" for t in ticks) + "</ul>") if ticks else ""
    return f'''<div class="cta-shell"><div class="cta"><h2>{E(title)}</h2><p>{E(text)}</p>{tk}
<div class="hero-cta"><a class="btn btn-accent" href="{rel('/kusi-pakkumist', depth)}">Küsi pakkumist</a><a class="btn btn-glass" href="tel:{CONTACT['tel']}">Helista {CONTACT['phone']}</a></div>
<p class="cta-more"><a href="{rel('/kontakt', depth)}">Kõik kontaktid ja müügiesindajad</a></p></div></div>'''




def icon(name, size=None):
    """One icon pack for the whole site: Lucide (ISC), files in src/icons/."""
    raw = open(f"src/icons/{name}.svg", encoding="utf-8").read()
    inner = re.sub(r"\s+", " ", raw[raw.index(">", raw.index("<svg")) + 1:raw.rindex("</svg>")]).strip()
    dim = f' width="{size}" height="{size}"' if size else ""
    return f'<svg class="i" viewBox="0 0 24 24"{dim} fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{inner}</svg>'


ICON_EYE = icon("eye", 18)
ICON_DL = icon("download", 18)


def docs_grid(files):
    rows = "".join(
        f'<div class="doc"><span><b>{E(f["label"])}</b><small>{E(f["file"])}</small></span>'
        f'<span class="acts"><a class="dbtn" href="{E(f["href"])}" target="_blank" rel="noopener" aria-label="Vaata: {E(f["label"])} (PDF, avaneb uues aknas)">{ICON_EYE}Vaata</a>'
        f'<a class="dbtn dl" href="{E(f["href"])}" download aria-label="Lae alla: {E(f["label"])} (PDF)">{ICON_DL}Lae alla</a></span></div>'
        for f in files)
    return f'<div class="docs">{rows}</div>'


def link_card(href, img, title, h=3, sub="", alt="", size="sm"):
    """The one card that leads to another page: the photo tile of the landing page (title on the picture, arrow in the corner)."""
    sub = f'<p>{E(sub)}</p>' if sub else ""
    return (f'<a class="tile {size}" href="{href}"><img width="1100" height="800" loading="lazy" src="{img}" alt="{E(alt)}">'
            f'<span class="go" aria-hidden="true">↗</span><h{h}>{E(title)}</h{h}>{sub}</a>')


def others_row(depth, exclude):
    tiles = "".join(link_card(rel("/" + c, depth), "../" * depth + (P[c]["hero"] or P[c]["cards"][0]["image"]), P[c]["title"]) for c in CATS if c != exclude)
    return f'<section><div class="wrap"><h2 class="sec-h">Vaata ka teisi tooteid</h2><div class="others">{tiles}</div></div></section>'


def siblings_row(cat, slug, depth):
    """Product page: the other products of the same category, so a visitor can move sideways, not only back up."""
    cards = [k for k in P[cat]["cards"] if k["href"].strip("/") != slug]
    if not cards:
        return ""
    tiles = "".join(link_card(rel(k["href"], depth), "../" * depth + k["image"], k["title"]) for k in cards)
    return f'<section><div class="wrap"><h2 class="sec-h">Veel kategoorias {E(P[cat]["title"])}</h2><div class="others">{tiles}</div></div></section>'


def ph_to_hero(node_html, img):
    """Turn a plain page head (.ph) into the photo hero used on the landing page and category pages."""
    m = re.search(r"<h1>(.*?)</h1>", node_html, re.S)
    rest = node_html[m.end():].rsplit("</div>", 1)[0]
    return f'<div class="cat-hero"><img width="1600" height="900" src="{img}" alt=""><div class="in"><h1>{m.group(1)}</h1>{rest}</div></div>'


def dark_band(inner):
    """A dark rounded section, like the works band on the landing page."""
    return f'<div class="dshell"><div class="dband"><div class="wrap">{inner}</div></div></div>'


VOID = {"img", "br", "input", "hr", "meta", "link", "source"}
TOK = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)([^>]*?)(/?)>")


def top_level(s):
    """Split an HTML fragment into its top-level elements."""
    out, depth, start, tag, cls, open_end, eid = [], 0, 0, "", "", 0, ""
    for m in TOK.finditer(s):
        closing, name, attrs, selfc = m.groups()
        name = name.lower()
        if name in VOID or selfc:
            if depth == 0:
                out.append({"tag": name, "cls": "", "html": m.group(0), "inner": ""})
            continue
        if not closing:
            if depth == 0:
                start, tag, open_end = m.start(), name, m.end()
                cm = re.search(r'class="([^"]*)"', attrs)
                cls = cm.group(1) if cm else ""
                im = re.search(r'\bid="([^"]*)"', attrs)
                eid = im.group(1) if im else ""
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                out.append({"tag": tag, "cls": cls, "id": eid, "html": s[start:m.end()], "inner": s[open_end:m.start()]})
    return out


def page_wrap(inner, hero=None):
    """One page structure for every inner page: a head block, then content blocks, then the closing CTA.
    Every block is a top-level child of <main>, so CSS spaces them all with the same gap (--sp-section)."""
    flat = []
    for n in top_level(inner):
        if n["tag"] == "div" and "wrap" in n["cls"].split():
            flat += top_level(n["inner"])
        else:
            flat.append(n)
    head, blocks, in_head = [], [], True
    for n in flat:
        c = set(n["cls"].split())
        if in_head and (n["tag"] in ("nav", "h1", "script") or c & {"ph", "cat-hero", "meta-line"}):
            head.append(ph_to_hero(n["html"], hero) if hero and "ph" in c else n["html"])
            continue
        in_head = False
        blocks.append(n)
    out = []
    if head:
        out.append(f'<section class="head"><div class="wrap">{"".join(head)}</div></section>')
    i = 0
    while i < len(blocks):
        n = blocks[i]
        c = set(n["cls"].split())
        h = n["html"]
        if "filters" in c and i + 1 < len(blocks):  # a filter bar belongs to the list under it
            h += blocks[i + 1]["html"]
            i += 1
        if c & {"cta-shell", "dshell"}:
            out.append(n["html"])
        elif n["tag"] == "section":
            kids = top_level(n["inner"])
            sid = f' id="{n["id"]}"' if n.get("id") else ""  # keep anchors such as #tooted-list
            if len(kids) == 1 and "wrap" in kids[0]["cls"].split():
                out.append(f'<section class="blk"{sid}>{n["inner"]}</section>')
            else:
                out.append(f'<section class="blk"{sid}><div class="wrap">{n["inner"]}</div></section>')
        else:
            out.append(f'<section class="blk"><div class="wrap">{h}</div></section>')
        i += 1
    return f'<main id="main" tabindex="-1" class="page">{"".join(out)}</main>'


# ---------- templates
GUIDE = json.load(open("content/guide.json", encoding="utf-8"))  # hand-written additions; texts need Olly's check


def profile_guide(slug, d, depth):
    """Profile types side by side (text from guide.json, figures from each product's data) and an FAQ."""
    g = GUIDE.get(slug)
    if not g:
        return ""
    out = ""
    c = g.get("compare")
    if c:
        cols = [(k, k["href"].rsplit("/", 1)[1]) for k in d["cards"]]

        def fig(key, ps):
            vals = []
            for v in P[slug + "/" + ps]["groups"][0]["variants"]:
                for sp in v.get("specs") or []:
                    if sp["k"] == key:
                        for x in re.split(r";\s*|,\s+(?=[A-Z])", sp["v"]):
                            if x.strip() and x.strip() not in vals:
                                vals.append(x.strip())
            return " / ".join(vals) or "–"
        head = '<th scope="col"><span class="sr">Omadus</span></th>' + "".join(
            f'<th scope="col"><a href="{rel(k["href"], depth)}"><img loading="lazy" src="{k["image"]}" alt=""><span>{E(k["title"])}</span></a></th>' for k, _ in cols)
        body = "".join(f'<tr><th scope="row">{E(r)}</th>' + "".join(f'<td>{E(t.get(ps, "–"))}</td>' for _, ps in cols) + "</tr>" for r, t in c["rows"].items())
        body += "".join(f'<tr class="fig"><th scope="row">{E(key)}</th>' + "".join(f"<td>{E(fig(key, ps))}</td>" for _, ps in cols) + "</tr>" for key in c["specs"])
        # phone: the same facts as one card per profile type, as a wide table shows one column at a time
        cards = "".join(
            f'<article class="gcard"><a href="{rel(k["href"], depth)}"><img loading="lazy" src="{k["image"]}" alt=""><h3>{E(k["title"])}</h3></a><dl>'
            + "".join(f'<div><dt>{E(r)}</dt><dd>{E(t.get(ps, "–"))}</dd></div>' for r, t in c["rows"].items())
            + "".join(f'<div class="fig"><dt>{E(key)}</dt><dd>{E(fig(key, ps))}</dd></div>' for key in c["specs"])
            + "</dl></article>" for k, ps in cols)
        out += (f'<section id="vordlus"><div class="wrap"><h2 class="sec-h">{E(c["title"])}</h2><p class="lede-p guide-lead">{E(c["lead"])}</p>'
                f'<div class="guide-wrap"><table class="guide"><caption class="sr">{E(c["title"])}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div><div class="gcards">{cards}</div>'
                f'<p class="guide-foot">{E(c["foot"])} <a href="{rel("/kusi-pakkumist", depth)}">Küsi pakkumist</a></p></div></section>')
    if g.get("faq"):
        items = "".join(f'<details class="faq-i"><summary><h3>{E(f["q"])}</h3>{icon("chevron-down")}</summary><div><p>{E(f["a"])}</p>'
                        + (f'<p><a href="{rel(f["link"][1], depth)}">{E(f["link"][0])}</a></p>' if f.get("link") else "") + "</div></details>" for f in g["faq"])
        faq = ld({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in g["faq"]]})
        out += f'<section id="kkk"><div class="wrap"><div class="faq"><h2 class="sec-h">Korduma kippuvad küsimused</h2><div class="faq-list">{items}</div></div>{faq}</div></section>'
    return out


# the roof-profile category: its own hero is the landing building and its main-hero file is the Klassikprofiil card photo, so use an aerial of finished roofs
CAT_HERO = {"katuse-ja-seinaprofiilid": asset("dji-0230")}


def t_category(slug, d):
    depth = 0
    hero = CAT_HERO.get(slug) or d["hero"] or d["cards"][0]["image"]
    cards = "".join(link_card(rel(c["href"], depth), c["image"], c["title"], 2, c["kicker"], c["alt"], "md") for c in d["cards"])
    docs = dark_band(f'<h2 class="sec-h">{E(d["docs_title"])}</h2><p class="lede-p sec-lead">{E(d["docs_lead"])}</p>{docs_grid(d["docs"])}') if d["docs"] else ""
    body = f'''<div class="wrap">{crumbs([("Tooted", "/tooted"), (d["title"], "/" + slug)], depth)}
<div class="cat-hero"><img width="1600" height="900" src="{hero}" alt=""><div class="in"><h1>{E(d["h1"])}</h1><p>{lead_short(d["lead"])}</p><div class="acts"><a class="btn btn-accent" href="{rel('/kusi-pakkumist', depth)}">Küsi pakkumist</a></div></div></div></div>
<section id="tooted-list"><div class="wrap"><div class="pcards">{cards}</div>
<nav class="page-nav" aria-label="Tagasi"><a href="{rel("/tooted", depth)}">{icon("arrow-up-left")}Kõik tooted</a></nav></div></section>
{profile_guide(slug, d, depth)}{docs}{others_row(depth, slug)}{cta_band(depth)}
{ld({"@type": "ItemList", "name": d["title"], "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": c["title"], "url": page_url(c["href"])} for n, c in enumerate(d["cards"])]})}'''
    return document(d["title"], d["desc"], page_wrap(body), depth)


KEYFACTS = ["Kasulik laius", "Profiili kõrgus", "Materjali paksus", "Minimaalne katusekalle"]
CMP_KEYS = KEYFACTS + ["Pinnakattematerjal"]


TIP_IDS = __import__("itertools").count(1)


def spec_row(s, val):
    """One data row; a note on the value sits behind an info button (same pattern as the form)."""
    if not s.get("tip"):
        return f'<div><dt>{E(s["k"])}</dt><dd>{val(s["v"])}</dd></div>'
    n = next(TIP_IDS)
    return (f'<div><dt>{E(s["k"])}<button type="button" class="info" aria-expanded="false" aria-controls="stip-{n}" aria-label="Lisainfo: {E(s["k"])}">'
            f'<span aria-hidden="true">i</span></button></dt><dd>{val(s["v"])}</dd><p class="tip" id="stip-{n}" role="note" hidden>{E(s["tip"])}</p></div>')


def perk_list(v):
    return [p for s in v.get("specs") or [] if s["k"] == "Eelised" for p in s["v"].split("\n") if p.strip()]


def perks_html(items):
    return '<p class="lbl perks-h">Eelised</p><ul class="ticks perks">' + "".join(f"<li>{E(p)}</li>" for p in items) + "</ul>"


def variant_html(v, root, cat="", single=False, shared=()):
    """One product variant as on olly.ee: pictures with captions, the full technical data, named colours and notes."""
    imgs = [dict(i, alt=i["alt"] or i["cap"] or (f'{v["title"]}, pilt {n + 1}' if v["title"] else "")) for n, i in enumerate(v["images"])]
    specs = v.get("specs") or []
    solo = " solo" if not (specs or v.get("colors") or v.get("notes") or v["title"]) else ""
    gallery = ""
    if imgs:
        first = imgs[0]
        sz = IMGSIZE.get(os.path.basename(first["src"]))
        ratio = f' style="aspect-ratio:{sz[0]}/{sz[1]}"' if sz else ""
        nav = thumbs = ""
        if len(imgs) > 1:
            # compact gallery: arrows on the picture, position dots and the caption below, small thumbnails show what comes next
            nav = (f'<button type="button" class="vnav prev" aria-label="Eelmine pilt">{icon("arrow-left")}</button>'
                   f'<button type="button" class="vnav next" aria-label="Järgmine pilt">{icon("arrow-right")}</button>')
            thumbs = '<div class="thumbs">' + "".join(
                f'<button type="button" class="thumb" aria-pressed="{"true" if n == 0 else "false"}" aria-label="{E(i["cap"] or "Pilt " + str(n + 1))}" '
                f'data-src="{root}{i["src"]}" data-alt="{E(i["alt"])}" data-cap="{E(i["cap"])}"><img loading="lazy" src="{root}{i["src"]}" alt=""></button>'
                for n, i in enumerate(imgs)) + "</div>"
        pos = ('<span class="vpos" aria-hidden="true">' + '<i class="on"></i>' + "<i></i>" * (len(imgs) - 1) + "</span>") if len(imgs) > 1 else ""
        cap = f'<p class="vbar">{pos}<span class="vcap" aria-live="polite">{E(first["cap"])}</span></p>' if (pos or first["cap"]) else ""
        gallery = f'<div class="vgal"><div class="vmain"{ratio}><img loading="lazy" src="{root}{first["src"]}" alt="{E(first["alt"])}">{nav}</div>{cap}{thumbs}</div>'

    def val(x):
        parts = [p for p in x.split("\n") if p.strip()]
        return E(parts[0]) if len(parts) == 1 else "<ul>" + "".join(f"<li>{E(p)}</li>" for p in parts) + "</ul>"
    def rows(items):
        return '<dl class="specs">' + "".join(
            spec_row(s, val) for s in items) + "</dl>"
    # all technical data in the source order, each note behind its info button; benefits as a list
    rest = [s for s in specs if s["k"] != "Eelised"]
    dl = ""
    if specs:
        # decision order: why this one (benefits) first, then the full technical data
        own = [p for p in perk_list(v) if p not in shared]  # shared benefits are listed once, above the variants
        if own:
            dl = perks_html(own)
        dl += '<h4 class="lbl">Tehnilised andmed</h4>' + (rows(rest) if rest else "")

    colors = ""
    if v.get("colors"):
        colors = '<div><p class="lbl">Lai värvivalik</p><ul class="dots">' + "".join(
            f'<li><i style="background:{paint(c["hex"])}" aria-hidden="true"></i>{E(c["name"])}</li>' for c in v["colors"]) + "</ul></div>"
    notes = ('<div class="notes">' + "".join(f"<span>{E(n)}</span>" for n in v["notes"]) + "</div>") if v.get("notes") else ""
    # all data is open on the page; the client wants no "Loe rohkem"
    ask = f'<div class="vacts"><a class="btn btn-accent vask" href="{root}kusi-pakkumist.html?teenus={cat}&amp;toode={quote(v["title"])}">Küsi pakkumist selle kohta</a></div>' if (specs and v["title"]) else ""
    det = f'<div class="vdet">{dl}{colors}{notes}{ask}</div>' if specs else f"{dl}{colors}{notes}"
    if single and not (specs or colors or notes):
        # only pictures on olly.ee: the free side says how to order instead of standing empty
        # the form takes files only when it posts to a server (OLLY_FORM_ENDPOINT); otherwise the drawing goes by e-mail
        send = ("Saada joonis ja mõõdud. Faili saad lisada päringuvormis." if FORM_ENDPOINT else
                f'Saada joonis ja mõõdud e-postiga <a class="ul" href="mailto:{CONTACT["mail"]}">{CONTACT["mail"]}</a> või kirjelda neid päringus.')
        det = (f'<p class="lbl">Kuidas tellida</p><ol class="steps-mini"><li>{send}</li>'
               '<li>Koostame pakkumise järgmiseks tööpäevaks.</li></ol>'
               f'<div class="vacts"><a class="btn btn-accent" href="{root}kusi-pakkumist.html?teenus={cat}&amp;toode={quote(v["title"])}">{"Saada joonis" if FORM_ENDPOINT else "Küsi pakkumist"}</a></div>')
    body = f'<div class="vbody">{"<h3>" + E(v["title"]) + "</h3>" if v["title"] else ""}{det}</div>' if (v["title"] or specs or colors or notes) else ""
    return f'<article class="variant{solo}" data-title="{E(v["title"].lower())}">{gallery}{body}</article>'


def compare_table(d):
    """Comparison of the main dimensions, opened on request in a dialog (not shown up front)."""
    vs = [v for g in d["groups"] for v in g["variants"] if v.get("specs")]
    keys = [k for k in CMP_KEYS if sum(1 for v in vs if any(s["k"] == k for s in v["specs"])) >= 2]
    if len(vs) < 3 or len(keys) < 2:
        return "", ""
    head = '<th scope="col">Variant</th>' + "".join(f'<th scope="col">{E(k)}</th>' for k in keys)
    rows = ""
    for v in vs:
        def cell(sp, k):
            lab = f' data-k="{E(k)}"'  # phone: the table becomes one card per variant, each value under its label
            if not sp:
                return f'<td class="na"{lab}><span aria-hidden="true">–</span><span class="sr">pole</span></td>'
            if not sp.get("tip"):
                return f'<td{lab}>{E(sp["v"])}</td>'
            n = next(TIP_IDS)
            return (f'<td{lab}><span class="cmp-v">{E(sp["v"])}<button type="button" class="info" aria-expanded="false" aria-controls="stip-{n}" '
                    f'aria-label="Lisainfo: {E(sp["k"])}, {E(v["title"])}"><span aria-hidden="true">i</span></button></span>'
                    f'<p class="tip" id="stip-{n}" role="note" hidden>{E(sp["tip"])}</p></td>')
        cells = "".join(cell(next((s for s in v["specs"] if s["k"] == k), None), k) for k in keys)
        # grip on the left: drag the row, or focus it and move with the arrow keys; the bin removes the row
        grip = f'<button type="button" class="cmp-grip" aria-label="Liiguta rida: {E(v["title"])}" aria-describedby="cmpHow">{icon("grip-vertical")}</button>'
        rows += (f'<tr><th scope="row"><div class="cmp-row">{grip}<span>{E(v["title"])}</span>'
                 f'<button type="button" class="cmp-ctl" data-act="del" aria-label="Eemalda võrdlusest: {E(v["title"])}">{icon("trash-2")}</button></div></th>{cells}</tr>')
    button = f'<button type="button" class="btn btn-tone cmp-open" data-dialog="cmpDialog">{icon("columns-3")}Võrdle variante</button>'
    dialog = (f'<dialog class="cmp-dlg" id="cmpDialog" aria-labelledby="cmpTitle"><div class="cmp-head"><div><h2 id="cmpTitle">Võrdle variante</h2>'
              f'<p>{len(vs)} varianti, peamised mõõdud kõrvuti. <span id="cmpHow">Lohista ridu vasakust servast (klaviatuuril nooleklahvidega), eemalda prügikastiga.</span> Kõik andmed on iga variandi juures.</p>'
              f'<button type="button" class="cmp-reset" hidden>Taasta kõik read</button></div>'
              f'<button type="button" class="cmp-close" aria-label="Sulge võrdlus">{icon("x")}</button></div>'
              f'<div class="tablewrap"><table class="cmp"><caption class="sr">Variantide peamised mõõdud</caption><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
              f'<div class="cmp-foot"><p>Eemalda read, mis ei sobi. Alles jäänud variandid lähevad päringusse kaasa.</p><a class="btn btn-accent cmp-ask" href="../kusi-pakkumist.html?teenus={d["path"].strip("/").split("/")[0] if d.get("path") else ""}">Küsi pakkumist nende kohta</a></div></dialog>')
    return button, dialog


def t_product(slug, d):
    depth = 1
    root = "../"
    cat = slug.split("/")[0]
    total = sum(len(g["variants"]) for g in d["groups"])
    named = [g for g in d["groups"] if g["heading"]]
    outline = '' if d["groups"] and d["groups"][0]["heading"] else '<h2 class="sr">Tootevariandid</h2>'  # keeps h1 > h2 > h3 for variant names
    single = total == 1  # one variant: nothing to choose from, show its details open
    def kind(g):  # several variants with data: two side by side, everything open
        return " single" if single else " pairs" if any(v.get("specs") for v in g["variants"]) else ""
    # benefits that every variant with benefits has: said once for the whole page
    lists = [l for g in d["groups"] for v in g["variants"] if (l := perk_list(v))]
    shared = [p for p in lists[0] if all(p in l for l in lists)] if len(lists) > 1 else []
    common = f'<div class="shared-perks">{perks_html(shared)}</div>' if shared else ""
    groups = outline + "".join(f'<div class="vgroup" data-g="{n}">{"<h2>" + E(g["heading"]) + "</h2>" if g["heading"] else ""}<div class="variants{kind(g)}">{"".join(variant_html(v, root, cat, single, shared) for v in g["variants"])}</div></div>' for n, g in enumerate(d["groups"]))
    tools = ""
    if total > 6:
        chips = ""
        if len(named) > 1:
            chips = '<div class="filters" id="vgroups" role="group" aria-label="Filtreeri rühma järgi"><button type="button" data-g="*" aria-pressed="true">Kõik</button>' + "".join(
                f'<button type="button" data-g="{n}" aria-pressed="false">{E(g["heading"])}</button>' for n, g in enumerate(d["groups"]) if g["heading"]) + "</div>"
        tools = f'<div class="vtools">{chips}<p class="vcount" id="vcount" aria-live="polite">{total} varianti valikus</p></div>'
    cmp_btn, cmp_dialog = compare_table(d)
    if cmp_btn:
        tools = tools.replace('</p></div>', '</p>' + cmp_btn + '</div>', 1) if tools else f'<div class="vtools">{cmp_btn}</div>'
    lead = "".join(f'<p class="lede-p">{E(p)}</p>' for p in d["lead"])
    docs = dark_band(f'<h2 class="sec-h">Paigaldusjuhendid ja dokumendid</h2><p class="sec-lead">{E(d["docs_lead"])}</p>{docs_grid(d["docs"])}') if d["docs"] else ""
    body = f'''<div class="wrap">{crumbs([("Tooted", "/tooted"), (P[cat]["title"], "/" + cat), (d["h1"], "/" + slug)], depth)}
<div class="ph"><h1>{E(d["h1"])}</h1><div><div>{lead}</div><div class="acts"><a class="btn btn-accent" href="{rel('/kusi-pakkumist', depth)}?teenus={cat}&amp;toode={quote(d["h1"])}">Küsi pakkumist</a></div></div></div></div>
<section><div class="wrap">{common}{tools}{groups}{cmp_dialog}
<nav class="page-nav" aria-label="Edasi"><a href="{rel("/" + cat, depth)}">{icon("arrow-up-left")}Tagasi: {E(P[cat]["title"])}</a><a href="{rel("/tooted", depth)}">Kõik tooted{icon("arrow-up-right")}</a></nav></div></section>{docs}{siblings_row(cat, slug, depth)}{cta_band(depth)}'''
    title = d["title"] if d["title"] != P[cat]["title"] else d["title"] + ": tootevalik"  # a product named like its category gets its own title
    return document(title, d["desc"], page_wrap(body, "../" + next((k["image"] for k in P[cat]["cards"] if k["href"].strip("/") == slug), CAT_HERO.get(cat) or P[cat]["hero"] or P[cat]["cards"][0]["image"])), depth)  # the product's own photo


def lead_short(text):
    """First sentence always; the rest only from tablet width up, so on phones the first product shows sooner."""
    first, _, rest = text.partition(". ")
    return E(first + ".") + (f' <span class="more">{E(rest)}</span>' if rest else "") if rest else E(text)


def card_news(n, depth):
    return f'''<a class="ncard" data-tag="{E(n["tag"])}" href="{rel(n["href"], depth)}"><span class="nimg"><img width="1200" height="800" loading="lazy" src="{"../" * depth}{n["image"]}" alt=""><span class="go" aria-hidden="true">↗</span></span>
<p class="meta"><span class="tag">{E(n["tag"])}</span>{E(n["date"])}</p><h3>{E(n["title"])}</h3></a>'''


def t_products():
    """Tooted: every category with all of its products on one page."""
    depth = 0
    blocks = ""
    for c in CATS:
        cat = P[c]
        cards = "".join(link_card(rel(k["href"], depth), k["image"], k["title"], 3, k["kicker"], k["alt"], "md") for k in cat["cards"])
        blocks += (f'<section id="{c}"><div class="wrap"><div class="sec-row"><h2 class="sec-h">{E(cat["title"])}</h2>'
                   f'<a class="who-links" href="{rel("/" + c, depth)}"><span class="ul">Vaata kategooriat</span></a></div><div class="pcards">{cards}</div></div></section>')
    n_all = sum(len(P[c]["cards"]) for c in CATS)
    cat_filter = ('<section class="tight"><div class="wrap"><div class="filters secfilters" role="group" aria-label="Filtreeri kategooria järgi">'
                  f'<button type="button" data-sec="*" aria-pressed="true">Kõik <span>{n_all}</span></button>'
                  + "".join(f'<button type="button" data-sec="{c}" aria-pressed="false">{E(P[c]["title"])} <span>{len(P[c]["cards"])}</span></button>' for c in CATS)
                  + f'</div><p class="fstat" aria-live="polite" data-all="Kõik {n_all} toodet, {len(CATS)} kategooriat" data-unit="toodet">Kõik {n_all} toodet, {len(CATS)} kategooriat</p></div></section>')
    body = f'''<div class="wrap">{crumbs([("Tooted", "/tooted")], depth)}
<div class="ph"><h1>Tooted</h1><p class="lede-p">Lai värvi- ja stiilivalik katuseprofiile eramutele ja nõudlikele objektidele. Vastab Eesti ja Euroopa standarditele. Vali kategooria ja leia sobiv toode.</p></div></div>
{cat_filter}{blocks}{dark_band('<h2 class="sec-h">Kvaliteet, mida saab kontrollida</h2><ul class="ticks lg"><li>ISO 9001, Bureau Veritas alates 2009. aastast</li><li>Testitud VTT (Soome) ja SP (Rootsi) laborites</li><li>Tooraine tarneahel dokumenteeritud</li><li>Eesti Kaubandus-Tööstuskoja liige</li></ul>')}{cta_band(depth)}'''
    return document("Tooted", "Olly tooted: katuse- ja seinaprofiilid, lisaplekid ja liistprofiilid, katusetarvikud, katuse turvatooted ja vihmaveesüsteemid.", page_wrap(body, asset("dji-0495-scaled")), depth)


def t_news(slug, d):
    depth = 0
    tags = ["Tooted", "Tehtud töö", "Tootmine", "Hea teada"]
    filt = '<div class="filters" id="filters" role="group" aria-label="Filtreeri uudiseid"><button type="button" data-tag="*" aria-pressed="true">Kõik</button>' + "".join(f'<button type="button" data-tag="{t}" aria-pressed="false">{t}</button>' for t in tags) + "</div>"
    grid = '<div class="ngrid">' + "".join(card_news(n, depth) for n in d["items"]) + "</div>"
    body = f'<div class="wrap">{crumbs([("Uudised", "/uudised")], depth)}<div class="ph"><h1>{E(d["h1"])}</h1><p class="lede-p">{E(d["lead"])}</p></div>{filt}<h2 class="sr">Kõik uudised</h2>{grid}</div>{cta_band(depth)}'
    return document(d["title"], d["desc"], page_wrap(body, asset("uus-tehas-ja-klassikprofiil")), depth, ("site.js",))


def blocks_html(blocks, root=""):
    out = []
    for b in blocks:
        t = b["t"]
        if t == "ul":
            out.append("<ul>" + "".join(f"<li>{E(i)}</li>" for i in b["items"]) + "</ul>")
        elif t == "img":
            out.append(f'<figure><img loading="lazy" src="{root}{b["src"]}" alt="{E(b["alt"])}"></figure>')
        elif t in ("h2", "h3", "p"):
            out.append(f"<{t}>{E(b['text'])}</{t}>")
        elif t == "blockquote":
            q = f"<blockquote><p>{E(b['text'])}</p></blockquote>"
            if b.get("cite"):
                ini = "".join(w[0] for w in b["cite"].split()[:2])
                role = f"<span>{E(b['role'])}</span>" if b.get("role") else ""
                q = f'<figure class="quote">{q}<figcaption><span class="ava" aria-hidden="true">{E(ini)}</span><span><b>{E(b["cite"])}</b>{role}</span></figcaption></figure>'
            out.append(q)
    return "".join(out)


def article_ld(slug, d):
    data = {"@type": "Article", "headline": d["title"][:110], "description": meta_desc(d["desc"]), "mainEntityOfPage": page_url(slug),
            "inLanguage": "et", "author": {"@id": SITE_URL + "/#org"}, "publisher": ORG}
    if iso_date(d.get("date")):
        data["datePublished"] = iso_date(d["date"])
    if d.get("cover"):
        data["image"] = SITE_URL + "/" + d["cover"]["src"]
    return ld(data)


def t_article(slug, d):
    depth = 1
    root = "../"
    others = [n for n in P["uudised"]["items"] if n["href"] != "/" + slug][:3]
    more = '<section><div class="wrap"><h2 class="sec-h">Loe veel</h2><div class="ngrid">' + "".join(card_news(n, depth) for n in others) + "</div></div></section>"
    cover = f'<div class="cover"><img width="1600" height="700" src="{root}{d["cover"]["src"]}" alt="{E(d["cover"]["alt"])}"></div>' if d.get("cover") else ""
    cta = cta_band(depth, d["cta"]["title"], d["cta"]["text"]) if d.get("cta") else cta_band(depth)
    nxt = ARTICLES.get(slug, ("", []))[1]
    nxt = ('<nav class="page-nav" aria-label="Edasi">' + f'<a href="{rel("/uudised", depth)}">{icon("arrow-up-left")}Kõik uudised</a>'
           + "".join(f'<a href="{rel(h.split("#")[0], depth)}{"#" + h.split("#")[1] if "#" in h else ""}">{E(l)}{icon("arrow-up-right")}</a>' for l, h in nxt) + "</nav>")
    body = f'''<div class="wrap">{crumbs([("Uudised", "/uudised"), (d["title"], "/" + slug)], depth)}
<h1 class="art">{E(d["title"])}</h1><p class="meta-line art-meta"><span class="tag">{E(d.get("tag", ""))}</span>{E(d.get("date", ""))}</p>
<article class="art-body">{cover}<div class="prose">{blocks_html(d["blocks"], root)}</div>{nxt}</article></div>
{cta}{more}{article_ld(slug, d)}'''
    return document(d["title"], d["desc"], page_wrap(body), depth)


def t_documents(slug, d):
    depth = 0
    secs = "".join(f'<div class="dsec" id="{DOC_IDS.get(s["title"], "")}"><h2 class="sec-h">{E(s["title"])}</h2><p>{E(s["lead"])}</p>{docs_grid(s["files"])}</div>' for s in d["sections"])
    total = sum(len(s["files"]) for s in d["sections"])
    chips = f'<button type="button" data-sec="*" aria-pressed="true">Kõik <span>{total}</span></button>' + "".join(
        f'<button type="button" data-sec="{DOC_IDS.get(s["title"], "")}" aria-pressed="false">{E(s["title"])} <span>{len(s["files"])}</span></button>' for s in d["sections"])
    filt = (f'<div class="filters secfilters" id="docfilters" role="group" aria-label="Filtreeri dokumente liigi järgi">{chips}</div>'
            f'<p class="fstat" aria-live="polite" data-all="Kõik {total} dokumenti, {len(d["sections"])} rühma" data-unit="dokumenti">Kõik {total} dokumenti, {len(d["sections"])} rühma</p>')
    body = f'<div class="wrap">{crumbs([("Dokumendid", "/dokumendid")], depth)}<div class="ph"><h1>{E(d["h1"])}</h1><p class="lede-p">{E(d["lead"])}</p></div></div>{dark_band(filt + secs)}{cta_band(depth)}'
    return document(d["title"], d["desc"], page_wrap(body, asset("katuseprofiilid-hero")), depth)


def t_prose(slug, d):
    depth = 0
    body = f'<div class="wrap">{crumbs([(d["h1"], "/" + slug)], depth)}<h1>{E(d["h1"])}</h1><div class="prose mt-6">{blocks_html(d["blocks"])}</div></div>'
    return document(d["title"], d["desc"], page_wrap(body), depth)


VAL_ICONS = ("shield-check", "wrench", "users")  # trust, professionalism, people


def works_block():
    """The works row from the landing page, reused as is on the About page (one source: src/home.body.html)."""
    h = open("src/home.body.html", encoding="utf-8").read()
    block = re.search(r'<div class="works-shell">.*?<div class="rbar"[^>]*><span></span></div>\s*</div></div>', h, re.S).group(0)
    block = re.sub(r"https://meedia\.olly\.ee/[^\"')\s]+", lambda m: IMGOUT.get(m.group(0), m.group(0)), block)  # local copies, as home() does
    return block.replace(" rv", "")  # the rise-in reveal belongs to home.js; here it would leave the row invisible


def accordion(photos, key):
    """Photo accordion: the open panel is wide with its caption; a button over a closed one opens it (site.js)."""
    out = []
    for n, (src, alt) in enumerate(photos):
        on, pid = n == 0, f"{key}-{n + 1}"
        out.append(f'<figure class="acc-i{" on" if on else ""}" id="{pid}"><img loading="lazy" src="{src}" alt="{alt}">'
                   f'<button type="button" class="acc-open" aria-expanded="{"true" if on else "false"}" aria-controls="{pid}"><span class="sr">Näita: {alt}</span></button>'
                   f'<figcaption class="acc-txt"><p>{alt}</p></figcaption></figure>')
    return f'<div class="acc">{"".join(out)}</div>'


def t_about(slug, d):
    depth = 0
    sec, cur = {}, None
    for b in d["blocks"]:
        if b["t"] == "h2":
            cur = b["text"]
            sec[cur] = []
        elif cur:
            sec[cur].append(b)
    intro = next(b["text"] for b in d["blocks"] if b["t"] == "p")
    stats = "".join(f'<div class="b stat {"accent" if n == 0 else ""}"><b>{E(m.group(1).strip())}{"<sup> " + E(m.group(2).strip()) + "</sup>" if m.group(2).strip() else ""}</b><small>{E(l)}</small></div>'
                    for n, (a, l) in enumerate(d["stats"]) for m in [re.match(r"([\d\s\u00a0]+\+?)(.*)", a)])
    ps = lambda k: "".join(f"<p>{E(b['text'])}</p>" for b in sec.get(k, []) if b["t"] == "p")
    vals = ""
    vb = sec.get("Väärtused", [])
    for n in range(0, len(vb) - 1, 2):
        vals += f'<div class="b"><span class="ico" aria-hidden="true">{icon(VAL_ICONS[(n // 2) % 3])}</span><div><h3>{E(vb[n]["text"])}</h3><p>{E(vb[n + 1]["text"])}</p></div></div>'
    qk = sec["Kvaliteet ja sertifikaadid"]
    iso_note = qk[-1]["text"]
    eu_k = next(k for k in sec if k.startswith("Valtsprofiili"))
    eu_ps = [b["text"] for b in sec[eu_k] if b["t"] == "p" and not b["text"].startswith("Rahastanud")]
    LOGOS = {"https://www.koda.ee": "partners/koda.svg", "https://www.katuseliit.ee": "partners/katuseliit.png"}
    members = "".join(
        f'<div class="b steel"><span class="mlogo"><img src="assets/img/{LOGOS[m["href"]]}" alt="{E(m["name"])}"></span><div><h3>{E(m["name"])}</h3><p>{E(m["role"])}</p>'
        f'<a class="who-links mt-3" href="{E(m["href"])}" target="_blank" rel="noopener"><span class="ul">{E(m["href"].replace("https://www.", ""))}<span class="sr"> (avaneb uues aknas)</span></span></a></div></div>'
        for m in d["memberships"])
    body = f'''<div class="wrap">{crumbs([("Ettevõttest", "/ettevottest")], depth)}
<div class="ph"><h1>Ettevõttest</h1><p class="lede-p">{E(intro)}</p></div>
<div class="stat3">{stats}</div>
<section><h2 class="sec-h">Meie tootmine</h2><div class="prose">{ps("Meie tootmine")}</div>
{accordion([(asset("uus-tehas-peaaegu-valmis"), "Olly uus tootmishoone ehitusel"), (asset("uus-tehas-ja-klassikprofiil"), "Olly uus tehas ja Klassikprofiil"), (asset("klassik-profiili-tootmisliin-soomes-valmis"), "Uus Klassik-profiili tootmisliin")], "tootmine")}</section>
<section><h2 class="sec-h">Kvaliteet ja sertifikaadid</h2><div class="prose">{ps("Kvaliteet ja sertifikaadid").replace("<p>" + E(iso_note) + "</p>", "")}</div>
<div class="iso mt-6"><img width="300" height="200" src="{d["images"]["iso"]}" alt="ISO 9001 sertifikaat"><p>{E(iso_note)}</p></div>
<div class="chips">{"".join(f"<span>{E(s)}</span>" for s in d["standards"])}</div></section>
<section id="tehtud-tood">{works_block()}
<div class="works-cta"><p>Sul on ka projekt mõttes? Räägime lähemalt.</p><div class="acts"><a class="btn btn-accent" href="{rel('/kusi-pakkumist', depth)}">Küsi pakkumist</a><a class="btn btn-tone" href="tel:{CONTACT['tel']}">Helista {CONTACT['phone']}</a></div></div></section>
{dark_band('<h2 class="sec-h">Väärtused</h2><div class="stat3 vals">' + vals + "</div>")}
<section><h2 class="sec-h">Kuuluvus</h2><div class="two">{members}</div></section>
<section><h2 class="sec-h">{E(eu_k)}</h2><div class="prose">{"".join(f"<p>{E(t)}</p>" for t in eu_ps)}</div>
<div class="eu mt-6"><img width="200" height="135" src="{d["images"]["eu"]}" alt="Euroopa Liidu embleem"><p>Rahastanud Euroopa Liit</p></div></section></div>
{cta_band(depth, "Küsi oma katusele täpne hind", "Kirjelda, mida vajad. Personaalne pakkumine täpse hinna ja tarneajaga on sul järgmiseks tööpäevaks.")}'''
    return document(d["title"], d["desc"], page_wrap(body, d["images"]["factory"]), depth)


REPS = [("Ain Mägi", "AM", "+372 5698 0949", "+37256980949", "ain@olly.ee"), ("Oskar Tamm", "OT", "+372 5620 2188", "+37256202188", "oskar@olly.ee"),
        ("Kalle Lattik", "KL", "+372 5360 0757", "+37253600757", "kalle@olly.ee")]


def reps_html():
    return "".join(f'<div class="b rep"><span class="ava" aria-hidden="true">{i}</span><h3>{n}</h3><p>Müügiesindaja</p><a href="tel:{t}">{icon("phone")}{p.replace(" ", "&nbsp;")}</a><a href="mailto:{m}">{icon("mail")}{m}</a></div>' for n, i, p, t, m in REPS)


def t_contact(slug, d):
    depth = 0
    reps = reps_html()
    body = f'''<div class="wrap">{crumbs([("Kontakt", "/kontakt")], depth)}
<div class="ph"><h1>Võta ühendust</h1><p class="lede-p">Helista meile pakkumise või toodete kohta nõu saamiseks numbril <a class="ul" href="tel:{CONTACT['tel']}">{CONTACT['phone']}</a>. Teenindame telefonitsi tööpäeviti kell 9.00–17.00. Pakkumise küsimiseks täida vorm ja võtame sinuga peagi ise ühendust.</p></div>
{cta_band(depth, "Küsi personaalset pakkumist", "Täida kontaktivorm ja Olly müügiesindaja võtab sinuga ühendust ning koostab personaalse hinnapakkumise. Pole veel kindel, mida täpselt vajad? Kirjelda katuseprojekti ja aitame leida parima lahenduse.", ("Personaalne nõustamine ja eelarvestus", "Otse tootjalt, ilma vahendajateta", "Eesti tehas ja tootmine alates 2001. aastast", "ISO 9001 sertifitseeritud kvaliteet"))}
{dark_band('<h2 class="sec-h">Müügiesindajad</h2><div class="reps">' + reps + '</div>')}
<section><h2 class="sec-h">Kontorid ja tehas</h2><div class="offices">
<div class="b office"><h3>Müügikontor</h3><ul><li><a href="https://maps.app.goo.gl/GsxzxevGB43rLFPd8" target="_blank" rel="noopener">{icon("map-pin")}Tähe 110, 51013 Tartu<span class="sr"> (avaneb uues aknas)</span></a></li><li>{icon("clock")}E–R 9.00–17.00</li><li><a href="tel:{CONTACT['tel']}">{icon("phone")}{CONTACT['phone']}</a></li><li><a href="mailto:olly@olly.ee">{icon("mail")}olly@olly.ee</a></li></ul></div>
<div class="b office"><h3>Tootmine ja ladu</h3><ul><li><a href="https://maps.app.goo.gl/tYo2fb9Cq54PnQCs5" target="_blank" rel="noopener">{icon("map-pin")}Kassinurme, 48410 Jõgevamaa<span class="sr"> (avaneb uues aknas)</span></a></li><li>{icon("clock")}E–R 8.00–16.00</li><li><a href="tel:+3727344413">{icon("phone")}+372 734 4413</a></li><li><a href="mailto:ladu@olly.ee">{icon("mail")}ladu@olly.ee</a></li></ul></div></div></section>
<section><h2 class="sec-h">Ettevõtte rekvisiidid</h2><dl class="kv"><dt>Ettevõte</dt><dd>Olly Terasprofiilid AS</dd><dt>Registrikood</dt><dd>10767553</dd><dt>KMKR nr</dt><dd>EE100720280</dd><dt>IBAN (Swedbank)</dt><dd>EE282200221035694480</dd></dl></section></div>'''
    return document(d["title"], d["desc"], page_wrap(body, asset("ettevottest/tehase-vaade")), depth)


SERVICE_HINTS = {
    "Katuse- ja seinaprofiilid": "Kirjelda katust: kuju ja mõõdud, kas vana katus tuleb maha ning milliseid lisaplekke ja tarvikuid veel vajad.",
    "Lisaplekid ja liistprofiilid": "Milliseid plekke ja kui palju vajad? Lisa pikkused ja värvitoon, joonise saad saata vastuskirjaga.",
    "Katusetarvikud": "Milliseid tarvikuid ja kui palju vajad? Kirjuta ka oma katuseprofiil, et sobitada kinnitused.",
    "Katuse turvatooted": "Mis profiil on katusel ja mida vajad: redel, sild, lumetõke? Lisa vajalikud pikkused.",
    "Vihmaveesüsteemid": "Ümar või kandiline süsteem? Kirjuta räästaste pikkus, nurkade ja vihmaveetorude arv.",
    "Paigaldus": "Kirjelda objekti: hoone tüüp, katuse pindala, asukoht ja millal soovid tööd teha.",
    "Muu": "Kirjelda, millega saame aidata. Mida täpsem kirjeldus, seda kiiremini vastame.",
}
# country codes for the phone field: Estonia first (default), then the neighbours and countries Olly has delivered to
PHONE_CODES = [("EE", "+372"), ("FI", "+358"), ("LV", "+371"), ("LT", "+370"), ("SE", "+46"), ("NO", "+47"), ("DK", "+45"), ("DE", "+49"), ("PL", "+48"), ("GB", "+44")]
COATINGS = ["PE (polüester)", "PE matt", "PUR (polüuretaan)", "AZ (alutsink, värvimata)"]
SERVICES = ["Katuse- ja seinaprofiilid", "Lisaplekid ja liistprofiilid", "Katusetarvikud", "Katuse turvatooted", "Vihmaveesüsteemid", "Paigaldus", "Muu"]


def t_quote(slug, d):
    depth = 0
    cat_of = {P[c]["title"]: c for c in CATS}
    # services as checkbox pills: a visitor often needs several things at once (profiles, gutters, installation)
    hints = {k: v.replace("joonise saad saata vastuskirjaga", "joonise saad lisada allpool") if FORM_ENDPOINT else v for k, v in SERVICE_HINTS.items()}
    opts = "".join(f'<label><input type="checkbox" name="service" value="{sv}" data-cat="{cat_of.get(sv, "")}" data-hint="{E(hints[sv])}"><span>{sv}</span></label>' for sv in SERVICES)
    svc_tip = "Võimaldab müügispetsialistil pakkuda kiiremat ja täpsemat teenust. Kui pole kindel, vali „Muu“."
    services = ('<fieldset class="fld full svc" id="service" aria-describedby="svcHint err-service">'
                '<legend class="lblrow">Mida vajad? <span class="req" aria-hidden="true">*</span><span class="sr"> (kohustuslik)</span>'
                '<button type="button" class="info" aria-expanded="false" aria-controls="tip-service" aria-label="Lisainfo: Mida vajad?"><span aria-hidden="true">i</span></button></legend>'
                f'<p class="tip" id="tip-service" role="note" hidden>{svc_tip}</p><p class="hint" id="svcHint">Vali üks või mitu.</p>'
                f'<div class="seg">{opts}</div><p class="err" id="err-service" hidden></p></fieldset>\n')


    def field(fid, label, control, req=False, full=False, tip=""):
        star = ' <span class="req" aria-hidden="true">*</span>' if req else ""  # optional fields carry no marker; the intro explains the star
        info = (f'<button type="button" class="info" aria-expanded="false" aria-controls="tip-{fid}" aria-label="Lisainfo: {label}"><span aria-hidden="true">i</span></button>' if tip else "")
        tp = f'<p class="tip" id="tip-{fid}" role="note" hidden>{tip}</p>' if tip else ""
        err = f'<p class="err" id="err-{fid}" hidden></p>' if req else ""
        cls = "fld" + (" full" if full else "")
        return f'<div class="{cls}"><div class="lblrow"><label for="{fid}">{label}{star}</label>{info}</div>{tp}{control}{err}</div>\n'

    def inp(fid, extra="", req=False):
        r = f' required aria-describedby="err-{fid}"' if req else ""
        return f'<input id="{fid}" name="{fid}"{r} {extra}>'

    # roof profiles: which profile, coating, colour and roof area (from the product data); shown only for that service
    prof = "".join(f'<optgroup label="{E(P["katuse-ja-seinaprofiilid/" + k["href"].rsplit("/", 1)[1]]["h1"])}">'
                   + "".join(f"<option>{E(v['title'])}</option>" for g in P["katuse-ja-seinaprofiilid/" + k["href"].rsplit("/", 1)[1]]["groups"] for v in g["variants"] if v["title"])
                   + "</optgroup>" for k in P["katuse-ja-seinaprofiilid"]["cards"])
    colours = []
    for c in P["katuse-ja-seinaprofiilid"]["cards"]:
        for g in P["katuse-ja-seinaprofiilid/" + c["href"].rsplit("/", 1)[1]]["groups"]:
            for v in g["variants"]:
                for col in v.get("colors") or []:
                    if col["name"] not in colours:
                        colours.append(col["name"])
    sel = lambda fid, first, inner: f'<select id="{fid}" name="{fid}"><option value="">{first}</option>{inner}</select>'
    # roof profiles: first ask whether the visitor already knows the details; the fields open only on "yes"
    roof = ('<fieldset class="full sub" id="roofFields" data-cat="katuse-ja-seinaprofiilid" hidden disabled><legend>Kas tead juba täpsemaid detaile?</legend>'
            '<p class="hint full">Profiil, pinnakate, värv ja pindala aitavad hinda täpsemalt arvutada. Kui ei tea, aitame valida.</p>'
            '<div class="seg full" role="radiogroup" aria-label="Kas tead juba täpsemaid detaile?">'
            '<label><input type="radio" name="known" value="ei" checked><span>Ei, vajan nõu</span></label>'
            '<label><input type="radio" name="known" value="jah"><span>Jah, tean</span></label></div>'
            '<fieldset class="full sub-in" id="roofDetails" hidden disabled><legend class="sr">Katuse andmed</legend>'
            + field("profile", "Profiil", sel("profile", "Vali profiil", prof))
            + field("coating", "Pinnakate", sel("coating", "Vali pinnakate", "".join(f"<option>{o}</option>" for o in COATINGS)),
                    tip="PE on polüesterkate, PUR on paksem ja vastupidavam polüuretaankate, AZ on värvimata alutsink. Kui pole kindel, jäta valimata.")
            + field("colour", "Värvitoon", sel("colour", "Vali värvitoon", "".join(f"<option>{E(c)}</option>" for c in colours)))
            + field("area", "Katuse pindala, m²", inp("area", 'inputmode="decimal" autocomplete="off"') + '<p class="hint">Ligikaudne arv sobib. Kui ei tea, jäta tühjaks.</p>')
            + "</fieldset></fieldset>")
    # drawings go in the form when it has a server to receive them, otherwise in the reply email
    att = "Joonised, fotod ja mõõdulehed saad lisada allpool." if FORM_ENDPOINT else "Joonised, fotod ja mõõdulehed lisa vastuskirjale."
    # one short page: required fields first, the roof details open only on "Jah, tean", the rest is optional and always visible
    fields = (field("name", "Nimi", inp("name", 'autocomplete="name" placeholder="Mari Maasikas"', True), True)
              + field("email", "E-posti aadress", inp("email", 'type="email" inputmode="email" autocomplete="email" placeholder="nimi@näide.ee"', True), True)
              + services
              + roof
              + field("phone", "Telefon", '<div class="tel"><select name="phone_cc" aria-label="Riigikood" autocomplete="tel-country-code">'
                      + "".join(f'<option value="{c}">{n} {c}</option>' for n, c in PHONE_CODES)
                      + '<option value="">Muu riik</option></select>' + inp("phone", 'type="tel" inputmode="tel" autocomplete="tel-national"') + "</div>",
                      tip="Välismaa numbri puhul vali riik või kirjuta number koos suunakoodiga, näiteks +44. Helistame ainult siis, kui on vaja midagi täpsustada.")
              + field("city", "Objekti asukoht", inp("city", 'autocomplete="address-level2"'))
              + field("message", "Sõnum", f'<textarea id="message" name="message" aria-describedby="msgHint"></textarea><p class="hint" id="msgHint">{E(SERVICE_HINTS["Muu"])}</p>', False, True,
                      tip="Mida täpsem on kirjeldus, seda tõhusamalt saame teha pakkumise. " + att))
    body = f'''<div class="wrap">{crumbs([("Küsi pakkumist", "/kusi-pakkumist")], depth)}
<div class="ph"><h1>Küsi personaalset katusepakkumist</h1><p class="lede-p">Kirjelda, mida vajad, ja koostame sulle pakkumise. Eelistad rääkida? Helista <a class="ul" href="tel:{CONTACT['tel']}">{CONTACT['phone']}</a>, tööpäeviti 9.00–17.00.</p></div>
<section id="vorm"><div class="formrow"><form class="form" id="quoteForm" novalidate data-endpoint="{E(FORM_ENDPOINT)}"{FORM_MODE}>
<p class="full hint form-intro">Tärniga (<span class="req" aria-hidden="true">*</span>) märgitud väljad on kohustuslikud, ülejäänud võid jätta tühjaks. Vastame järgmiseks tööpäevaks.</p>
{fields}<div class="hp" aria-hidden="true"><label>Jäta see väli tühjaks<input name="_gotcha" tabindex="-1" autocomplete="off"></label></div><div class="full fld" id="fileField"><div class="lblrow"><label for="files">Lisa failid</label></div><input id="files" name="attachments" type="file" multiple accept=".pdf,.jpg,.jpeg,.png,.heic,.dwg,.dxf"><p class="hint">Joonised, fotod ja mõõdulehed: PDF, JPG, PNG, HEIC, DWG või DXF.{"" if FORM_ENDPOINT else " Demo: faile veel ei saadeta, lisa need e-kirjale."}</p></div><p class="full hint">Päringu esitamisega nõustud, et Olly Terasprofiilid töötleb sinu esitatud andmeid pakkumise koostamiseks ja sinuga ühenduse võtmiseks. Loe lähemalt <a class="ul" href="{rel('/privaatsus', depth)}">privaatsuspoliitikast</a>.</p>
<p class="full form-err" id="formErr" role="alert" hidden>Mõni väli vajab täitmist. Kontrolli märgitud välju.</p>
<div class="full"><button class="btn btn-accent" type="submit">Saada päring</button></div>
<div class="full form-ok" role="status"><h2>Päring jõudis meieni</h2><p>Aitäh! Vaatame sinu päringu üle ja vastame järgmiseks tööpäevaks.</p></div>
</form><figure><img width="900" height="1100" loading="lazy" src="{asset("dji-0471-scaled")}" alt="Olly klassikprofiiliga kaetud eramaja katus"></figure></div></section></div>
{dark_band('<h2 class="sec-h">Mis juhtub pärast päringut</h2><ul class="ticks lg"><li>Koostame personaalse pakkumise hiljemalt järgmiseks tööpäevaks</li><li>Pakkumises on täpne hind ja tarneaeg</li><li>Tarne üle Eesti kokkulepitud ajaks, kuni 7 päeva</li></ul>')}'''
    return document(d["title"], d["desc"], page_wrap(body), depth, ("site.js",))


TEMPLATES = {"category": t_category, "product": t_product, "news": t_news, "article": t_article, "documents": t_documents,
             "prose": t_prose, "about": t_about, "kontakt": t_contact, "kusi-pakkumist": t_quote}


# ---------- names Olly itself publishes: customers (testimonials, news) and partners (documents, news, certificates)
PARTNERS = [
    ("AS Lasita", "partners/lasita.svg", "w"), ("Briketipoisid OÜ", "partners/briketipoisid.png", ""), ("RAO Metall OÜ", "partners/raometall.png", ""),
    ("Terminal", None, ""), ("AJV-Machine Oy", "partners/ajv.png", ""), ("Roto", "partners/roto.png", "m"),
    ("Klöber", None, ""), ("Gunnebo", None, ""), ("VTT Expert Services", None, ""), ("Bureau Veritas", None, ""),
]


def partners_strip():
    def items():
        out = ""
        for name, logo, kind in PARTNERS:
            inner = f'<img src="assets/img/{logo}" alt="{E(name)}" height="36">' if logo else f"<span>{E(name)}</span>"
            out += f'<li class="{("mq-" + kind) if kind else ""}">{inner}</li>'
        return out
    return (f'<section id="partnerid" aria-labelledby="ptitle"><div class="wrap"><h2 id="ptitle" class="mq-title">Kliendid ja koostööpartnerid</h2></div>'
            f'<div class="marquee"><ul class="mq-track">{items()}</ul><ul class="mq-track" aria-hidden="true">{items()}</ul></div></section>')


# ---------- home (landing page reused, chrome and links rewritten)
HOME_DESC = "Olly Terasprofiilid: kodumaine teraskatuste tootja aastast 2001. Pakkumine järgmiseks tööpäevaks, tarne üle Eesti 7 päevaga, ka paigaldus."


# Landing intro: the OLLY wordmark over a small square of the hero photo; the photo opens to full size on the first
# scroll, key, tap or click, or after 2.2 s. Once per session, never with reduced motion, a #link or a scrolled page.
# Inline in <head> so the first paint is already the intro; without JS the page is the plain hero.
# landing intro: wordmark and a small square of the photo; after a short beat (or the first scroll, tap or key) the square opens and
# the wordmark flies into the menu logo (transform only, so it runs on the GPU), where it hands over to the real logo
INTRO = """<link rel="preload" as="image" type="image/webp" href="HERO_WEBP" fetchpriority="high">
<script>(function(){var d=document.documentElement,t;try{if(sessionStorage.getItem('olly-intro')||matchMedia('(prefers-reduced-motion: reduce)').matches||location.hash||scrollY>0)return;sessionStorage.setItem('olly-intro','1')}catch(e){return}
d.classList.add('intro');function go(){if(t===0)return;clearTimeout(t);t=0;
var w=document.querySelector('.hero-intro .metal'),l=document.querySelector('nav.top .logo img');
if(w&&l){var a=w.getBoundingClientRect(),b=l.getBoundingClientRect();if(a.width&&b.width)d.style.setProperty('--fly','translate('+(b.left-a.left)+'px,'+(b.top-a.top)+'px) scale('+b.width/a.width+')')}
d.classList.add('intro-go');setTimeout(function(){d.classList.remove('intro','intro-go');d.style.removeProperty('--fly')},1300)}
t=setTimeout(go,1400);['wheel','touchstart','keydown','pointerdown'].forEach(function(e){addEventListener(e,go,{once:true,passive:true})})})()</script>""".replace("HERO_WEBP", os.path.splitext(IMGOUT["https://meedia.olly.ee/main-page/dji-0327-scaled.jpg"])[0] + ".webp")  # same photo as .hero-bg in pages.css


def home():
    body = open("src/home.body.html", encoding="utf-8").read()
    body = re.sub(r'<nav class="top".*?</nav>', lambda m: nav_html(0, True), body, count=1, flags=re.S)
    body = re.sub(r"<footer>.*?</footer>", lambda m: footer_html(0), body, count=1, flags=re.S)

    def img(m):
        u = m.group(0)
        return IMGOUT.get(u, u)
    body = re.sub(r"https://meedia\.olly\.ee/[^\"')\s]+", img, body)

    def loc(m):
        kind, name = m.group(2), m.group(3)
        if kind == "small":
            stem = os.path.splitext(name)[0]
            for v in IMGOUT.values():
                if re.fullmatch(re.escape(stem) + r"-[0-9a-f]{6}\.\w+", os.path.basename(v)):
                    return f'{m.group(1)}="{v}"'
        return f'{m.group(1)}="assets/img/gal/{name}"'
    body = re.sub(r'(src|href)="(small|gal)/([^"]+)"', loc, body)
    # news cards -> article pages by image name; works cards -> news list; other olly.ee links -> local pages
    body = re.sub(r'<a class="ncard" href="https://olly\.ee/uudised"[^>]*>(<img[^>]*src="assets/img/([a-z0-9-]+?)-[0-9a-f]{6}\.jpg")',
                  lambda m: f'<a class="ncard" href="uudised/{m.group(2)}.html">{m.group(1)}', body)
    body = body.replace('href="https://olly.ee/uudised" target="_blank" rel="noopener">Vaata kõiki', 'href="uudised.html">Vaata kõiki')
    body = body.replace('class="wimg" href="https://olly.ee/uudised"', 'class="wimg" href="uudised.html"')
    body = re.sub(r'href="https://olly\.ee/(?:kusi-pakkumist)"', 'href="kusi-pakkumist.html"', body)
    body = re.sub(r'href="https://olly\.ee/([a-z-]+)"', lambda m: f'href="{m.group(1)}.html"', body)
    body = body.replace('(avaneb uues aknas)', '')
    body = body.replace('href="#kontakt"><div><h3 translate="no">SheldCUBE', 'href="https://sheldcube.ee/" target="_blank" rel="noopener"><div><h3 translate="no">SheldCUBE')
    body = re.sub(r'<section id="kontakt">.*?</section>', lambda m: f'<section id="kontakt"><div class="wrap"><h2 class="rv">Müügiesindajad</h2><div class="reps rv">{reps_html()}</div></div></section>', body, count=1, flags=re.S)
    body = body.replace("</main>", partners_strip() + "</main>", 1)
    body = re.sub(r'(<a class="ncard[^"]*"[^>]*>)(<img [^>]*>)', r'\1<span class="nimg">\2<span class="go" aria-hidden="true">↗</span></span>', body)
    body = body.replace('href="#tooted"', 'href="tooted.html"').replace('href="#pakkumine"', 'href="kusi-pakkumist.html"')
    body = re.sub(r'<p class="meta">([^<]*?) · ([^<]*)</p>', r'<p class="meta"><span class="tag">\2</span>\1</p>', body)
    if PROD:
        return with_dims(f'''<!doctype html>
<html lang="et">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Teraskatused ja katuseprofiilid | Olly Terasprofiilid</title><meta name="description" content="{HOME_DESC}">
<meta name="theme-color" content="{BG}">{FONTS}
<link rel="stylesheet" href="assets/css/olly.css">{INTRO}</head>
<body>
{body}
<script src="assets/js/home.js"></script>
<script src="assets/js/rows.js"></script>
<script src="assets/js/nav.js"></script>
<script src="assets/js/specular.js"></script>
<script src="assets/js/site.js"></script>
<script src="assets/js/metal.js" defer></script>
</body></html>''')
    return with_dims(f'''<meta charset="utf-8">
<meta name="theme-color" content="{BG}">
<title>Teraskatused ja katuseprofiilid | Olly Terasprofiilid</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{HOME_DESC}">
{FONTS}
<script>document.documentElement.lang='et'</script>
<link rel="stylesheet" href="assets/css/olly.css">{INTRO}
{body}
<script src="assets/js/home.js"></script>
<script src="assets/js/rows.js"></script>
<script src="assets/js/nav.js"></script>
<script src="assets/js/specular.js"></script>
<script src="assets/js/site.js"></script>
<script src="assets/js/metal.js" defer></script>
''')


# ---------- run
ROBOTS_BLOCKED = ['Amazonbot', 'Applebot-Extended', 'Bytespider', 'CCBot', 'ClaudeBot', 'Diffbot', 'Google-Extended', 'GPTBot', 'omgili', 'anthropic-ai', 'Claude-Web', 'cohere-ai', 'MistralAI-Training', 'meta-externalagent', 'GoogleOther', 'Baiduspider', 'PetalBot', 'AwarioSmartBot', 'Google-CloudVertexBot', 'QualifiedBot', 'Cotoyogi', 'ICC-Crawler', 'atlassian-bot', 'FishBot', 'BorderxBot', 'NavuBot', 'SemrushBot-SWA', 'WARDBot', 'magpie-crawler', 'KimiBot', 'CitibotSiteCrawler']


def write_site_files(out):
    """manifest, robots.txt and sitemap.xml (same policy as olly.ee: search allowed, AI training not)."""
    icon_json = '[{"src":"assets/img/icon-512.png","sizes":"512x512","type":"image/png"}]'
    open(f"{out}/manifest.webmanifest", "w", encoding="utf-8").write(
        '{"name":"Olly Terasprofiilid","short_name":"Olly","description":"Eesti teraskatuste, katuse- ja seinaprofiilide, vihmaveesüsteemide ja katuse turvatoodete tootja alates 2001. aastast.",'
        f'"start_url":"/","display":"standalone","background_color":"{BG}","theme_color":"{BG}","lang":"et","icons":{icon_json}}}')
    robots = "User-agent: *\nContent-Signal: search=yes,ai-train=no,use=reference\nAllow: /\n\n"  # no Disallow for 404 and vaata: they carry noindex, which Google only sees when it may crawl them
    robots += "".join(f"User-agent: {b}\nDisallow: /\n\n" for b in ROBOTS_BLOCKED)
    robots += f"Sitemap: {SITE_URL}/sitemap.xml\n"
    open(f"{out}/robots.txt", "w", encoding="utf-8").write(robots)
    urls = []
    for root, _, files in os.walk(out):
        for f in sorted(files):
            if f.endswith(".html") and f not in ("404.html", "vaata.html"):
                rel_p = os.path.relpath(os.path.join(root, f), out).replace(os.sep, "/")
                urls.append(rel_p)
    urls.sort(key=lambda u: (u != "index.html", u.count("/"), u))
    dates = {n["href"].strip("/") + ".html": iso_date(n["date"]) for n in P["uudised"]["items"]}
    rows = "".join(f"<url><loc>{SITE_URL}/{'' if u == 'index.html' else u}</loc>{'<lastmod>' + dates[u] + '</lastmod>' if dates.get(u) else ''}<priority>{'1.0' if u == 'index.html' else '0.7' if '/' not in u else '0.5'}</priority></url>\n" for u in urls)
    llms = ["# Olly Terasprofiilid", "", f"> {HOME_DESC}", "",
            f"Kontakt: {CONTACT['phone']}, {CONTACT['mail']}. Müügikontor: Tähe 110, 51013 Tartu (E–R 9–17). Tootmine ja ladu: Kassinurme, Jõgevamaa.",
            f"Hinnapäring: {SITE_URL}/kusi-pakkumist.html (vastus järgmiseks tööpäevaks).", ""]
    for c in CATS:
        llms += [f"## {P[c]['title']}", "", f"- [{P[c]['title']}]({page_url(c)}): {meta_desc(P[c]['desc'])}"]
        llms += [f"- [{k['title']}]({page_url(k['href'])}): {meta_desc(P[k['href'].strip('/')]['desc'])}" for k in P[c]["cards"] if k["href"].strip("/") in P]
        llms.append("")
    llms += ["## Juhendid ja uudised", ""] + [f"- [{n['title']}]({page_url(n['href'])}): {n['date']}" for n in P["uudised"]["items"]]
    llms += ["", "## Ettevõte", "", f"- [Ettevõttest]({page_url('ettevottest')})", f"- [Dokumendid ja sertifikaadid]({page_url('dokumendid')})", f"- [Kontakt]({page_url('kontakt')})", ""]
    open(f"{out}/llms.txt", "w", encoding="utf-8").write("\n".join(llms))
    open(f"{out}/sitemap.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n')


# ---------- images: every JPEG/PNG gets WebP copies at a few widths; small marks are cut to twice their display size
WEBP_W = (480, 960)  # plus the image's own width (the sources are at most 1400 px wide)
FIT = {"badge": (176, 176), "olly-logo-transparent": (400, 112), "olly-wordmark": (400, 40), "footer-logos": (900, 88),
       "partners/": (600, 112), "iso-9001": (400, 120), "el-embleem": (400, 128)}  # largest box (w, h) on a 2x screen
VARIANTS = {}  # "x.jpg" (path under assets/img) -> [(width, "x-480.webp"), ..., (width, "x.webp")]


def build_images(src, dst):
    """Resize and encode into a cache (an image is redone only when its source is newer), then copy what the site uses to dst."""
    from PIL import Image, ImageOps  # build-time dependency: pip install Pillow
    cache = ".imgcache/" + hashlib.md5(repr((FIT, WEBP_W, 82, 80)).encode()).hexdigest()[:8]  # new settings, new cache
    os.makedirs(cache, exist_ok=True)
    open(".imgcache/.gitignore", "w").write("*\n")  # the cache ignores itself in git
    for root, _, files in os.walk(src):
        for f in files:
            p = os.path.join(root, f)
            name = os.path.relpath(p, src).replace(os.sep, "/")
            stem, ext = os.path.splitext(name)
            outs = [name]
            if ext in (".jpg", ".png") and not f.startswith(("favicon", "icon-", "apple-touch")):
                c = f"{cache}/{stem}.webp"
                if not os.path.exists(c) or os.path.getmtime(c) < os.path.getmtime(p):
                    encode(Image, ImageOps, p, name, cache)
                w0 = Image.open(c).width
                VARIANTS[name] = [(w, f"{stem}-{w}.webp") for w in WEBP_W if w < w0] + [(w0, f"{stem}.webp")]
                outs += [fn for _, fn in VARIANTS[name]]
            for n in outs:
                os.makedirs(os.path.dirname(f"{dst}/{n}"), exist_ok=True)
                shutil.copy(p if n == name and n not in VARIANTS else f"{cache}/{n}", f"{dst}/{n}")


def encode(Image, ImageOps, p, name, cache):
    stem, ext = os.path.splitext(name)
    o = f"{cache}/{name}"
    os.makedirs(os.path.dirname(o), exist_ok=True)
    im = ImageOps.exif_transpose(Image.open(p))
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info else "RGB")
    icc = Image.open(p).info.get("icc_profile")
    box = next((b for k, b in FIT.items() if name.startswith(k)), None)
    if box:
        im.thumbnail(box, Image.LANCZOS)
    # fallback for browsers without WebP, under the same name so CSS, OG and JSON-LD links keep working
    if ext == ".jpg":
        im.save(o, quality=82, optimize=True, progressive=True, icc_profile=icc)
    if box and ext == ".png":
        im.save(o, icc_profile=icc)
    if not os.path.exists(o) or os.path.getsize(o) > os.path.getsize(p):  # a full-size PNG is not re-encoded: slow, and barely smaller
        shutil.copy(p, o)
    w0, h0 = im.size
    for w in [w for w in WEBP_W if w < w0]:
        im.resize((w, round(h0 * w / w0)), Image.LANCZOS).save(f"{cache}/{stem}-{w}.webp", quality=80, icc_profile=icc)
    im.save(f"{cache}/{stem}.webp", quality=80, icc_profile=icc)  # written last: its date marks the set as done


def pictures(page):
    """Wrap each local <img> in <picture> with a WebP srcset; the <img> keeps its JPEG/PNG src and width/height."""
    def f(m):
        tag, pre, name = m.group(0), m.group(1), m.group(2)
        if name not in VARIANTS:
            return tag
        v = VARIANTS[name]
        if len(v) == 1:  # small marks: one file, nothing to choose
            return f'<picture><source type="image/webp" srcset="{pre}{v[0][1]}">{tag}</picture>'
        srcset = ", ".join(f"{pre}{fn} {w}w" for w, fn in v)
        sizes = "auto, (max-width: 700px) 100vw, 50vw" if 'loading="lazy"' in tag else "100vw"
        return f'<picture><source type="image/webp" srcset="{srcset}" sizes="{sizes}">{tag}</picture>'
    return re.sub(r'<img [^>]*?src="((?:\.\./)*assets/img/)([^"]+\.(?:jpg|png))"[^>]*>', f, page)


def main():
    out = "dist"
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(f"{out}/assets/css")
    os.makedirs(f"{out}/assets/js")
    build_images("assets/img", f"{out}/assets/img")
    css = "\n".join(open(f"src/css/{n}.css", encoding="utf-8").read() for n in ("tokens", "base", "components", "pages"))
    css = re.sub(r"url\((https://meedia\.olly\.ee/[^)]+)\)", lambda m: "url(../img/" + os.path.basename(IMGOUT.get(m.group(1), m.group(1))) + ")", css)
    # background photos: WebP through image-set(); the plain declaration before it stays for older browsers
    css = re.sub(r"background:([^;}]*?)url\(\.\./img/([\w-]+)\.(jpg|png)\)([^;}]*)", lambda m:
                 f'{m.group(0)};background:{m.group(1)}image-set(url(../img/{m.group(2)}.webp) type("image/webp"),'
                 f'url(../img/{m.group(2)}.{m.group(3)}) type("image/{"jpeg" if m.group(3) == "jpg" else "png"}")){m.group(4)}', css)
    open(f"{out}/assets/css/olly.css", "w", encoding="utf-8").write(css)
    for j in ("home.js", "rows.js", "nav.js", "specular.js", "site.js", "metal.js", "pdfview.js"):
        shutil.copy(f"src/js/{j}", f"{out}/assets/js/{j}")
    VER = {os.path.relpath(os.path.join(d, f), out).replace(os.sep, "/"): hashlib.md5(open(os.path.join(d, f), "rb").read()).hexdigest()[:8]
           for d in (f"{out}/assets/css", f"{out}/assets/js") for f in os.listdir(d)}
    open(f"{out}/index.html", "w", encoding="utf-8").write(home())  # links to the form are rewritten below
    n = 1
    for slug, d in P.items():
        fn = f"{out}/{slug}.html"
        os.makedirs(os.path.dirname(fn), exist_ok=True)
        key = d["type"]
        page = TEMPLATES[key](slug, d)
        # nav in inner pages needs the depth-correct image prefix for card images already handled in templates
        open(fn, "w", encoding="utf-8").write(page)
        n += 1
    open(f"{out}/tooted.html", "w", encoding="utf-8").write(t_products())
    n += 1
    body404 = ('<div class="wrap"><div class="ph"><h1>Lehte ei leitud</h1><p class="lede-p">Aadress ei ole õige või leht on liigutatud. Vali allpool, kuhu soovid minna.</p>'
               '<div class="acts"><a class="btn btn-tone" href="index.html">Avalehele</a><a class="btn btn-tone" href="tooted.html">Vaata tooteid</a>'
               '<a class="btn btn-accent" href="kusi-pakkumist.html">Küsi pakkumist</a></div></div></div>')
    open(f"{out}/404.html", "w", encoding="utf-8").write(document("Lehte ei leitud", "Lehte ei leitud.", page_wrap(body404), 0))
    # PDF viewer for phones without a built-in one (site.js sends "Vaata" there); not indexed
    bodypdf = ('<div class="wrap"><div class="ph"><h1>Dokument</h1><p class="pdf-bar"><span id="pdfStatus" aria-live="polite">Laen dokumenti…</span>'
               f'<a class="dbtn dl" id="pdfDl" href="#" download>{ICON_DL}Lae alla</a></p></div><div class="pdfv" id="pdfv"></div></div>')
    open(f"{out}/vaata.html", "w", encoding="utf-8").write(document("Dokument", "Dokumendi vaatamine.", page_wrap(bodypdf), 0).replace("<head>", '<head><meta name="robots" content="noindex">', 1).replace("</body>", '<script src="assets/js/pdfview.js"></script></body>', 1))
    for root, _, files in os.walk(out):  # every link to the quote page lands on the form itself
        for f in files:
            if f.endswith(".html"):
                p = os.path.join(root, f)
                t = open(p, encoding="utf-8").read()
                pslug = os.path.relpath(p, out).replace(os.sep, "/")[:-5]
                pcat = next((c for c in CATS if pslug == c or pslug.startswith(c + "/")), ARTICLES.get(pslug, ("",))[0])
                if pcat:  # links without a query get the page's category, so the form opens with that service chosen
                    t = re.sub(r'href="((?:\.\./)*kusi-pakkumist\.html)"', rf'href="\1?teenus={pcat}"', t)
                t2 = re.sub(r'href="((?:\.\./)*kusi-pakkumist\.html(?:\?[^"#]*)?)"', r'href="\1#vorm"', t)
                arrow = icon("arrow-up-right")
                t2 = re.sub(r'(<span class="(?:go|bd)" aria-hidden="true">)↗(</span>)', lambda m: m.group(1) + arrow + m.group(2), t2)
                t2 = t2.replace('<span aria-hidden="true">↗</span>', f'<span aria-hidden="true">{arrow}</span>')
                t2 = re.sub(r'<i data-ic="([\w-]+)"></i>', lambda m: icon(m.group(1)), t2)
                t2 = re.sub(r'(assets/(?:css|js)/[\w-]+\.(?:css|js))"', lambda m: f'{m.group(1)}?v={VER[m.group(1)]}"', t2)  # new file, new URL: no stale cache after a deploy
                t2 = pictures(t2)
                is404 = f == "404.html"
                if not is404:  # icons, canonical and share preview on every real page
                    rel_p = os.path.relpath(p, out).replace(os.sep, "/")
                    slug = rel_p[:-5]
                    tm = re.search(r"<title>(.*?)</title>", t2, re.S)
                    dm = re.search(r'name="description" content="([^"]*)"', t2)
                    extra = head_extra(slug, html.unescape(tm.group(1)) if tm else "Olly Terasprofiilid", html.unescape(dm.group(1)) if dm else HOME_DESC, slug.count("/"))
                    if "</head>" in t2:
                        t2 = t2.replace("</head>", extra + "</head>", 1)
                    else:  # landing page fragment (preview)
                        t2 = t2.replace('<link rel="stylesheet" href="assets/css/olly.css">', extra + '<link rel="stylesheet" href="assets/css/olly.css">', 1)
                else:  # served at any depth, so resolve every link from the site root
                    t2 = t2.replace("<head>", '<head><base href="/"><meta name="robots" content="noindex">', 1)
                if t2 != t:
                    open(p, "w", encoding="utf-8").write(t2)
    write_site_files(out)
    print(f"built {n} pages")
    # every build ends with the site check: a broken link or missing image fails the build instead of shipping
    if __import__("subprocess").run([sys.executable, "-I", "tools/check.py", out]).returncode:
        sys.exit("site check failed, see above")


if __name__ == "__main__":
    main()
