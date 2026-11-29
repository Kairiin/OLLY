"""Extract olly.ee content into site/content/pages.json.

Usage: python3 extract.py <crawl_dir> <site_dir>
  crawl_dir/raw/*.html   pages saved from https://www.olly.ee (names: path with / -> __, home.html)
  crawl_dir/pages.json   flat item stream per page (headings, paragraphs, images, links)
  crawl_dir/imgout.json  remote image URL -> local path under site/assets/img
Run once after a re-crawl; build.py only reads the JSON.
"""
import html, json, re, sys, os
from urllib.parse import unquote, urlparse, parse_qs

CRAWL, SITE = sys.argv[1], sys.argv[2]
flat = json.load(open(f"{CRAWL}/pages.json"))
IMG = json.load(open(f"{CRAWL}/imgout.json"))
sitemap = [u.strip().replace("https://www.olly.ee", "") for u in open(f"{CRAWL}/urls.txt") if u.strip()]


def T(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def img_local(src):
    if src.startswith("/_next/image"):
        src = unquote(parse_qs(urlparse(src).query).get("url", [src])[0])
    return IMG.get(src) or IMG.get("https://meedia.olly.ee" + src if src.startswith("/") else src) or src


def slug_of(path):
    return path.strip("/") or "index"


def raw(slug):
    n = "home" if slug == "index" else slug.replace("/", "__")
    return open(f"{CRAWL}/raw/{n}.html", encoding="utf-8").read()


def items(slug):
    n = "home" if slug == "index" else slug.replace("/", "__")
    return flat[n]["items"]


def meta(slug):
    n = "home" if slug == "index" else slug.replace("/", "__")
    d = flat[n]
    return d["title"].replace(" | Olly Terasprofiilid", ""), d["desc"]


def pdfs_from(html_seg):
    out = []
    for m in re.finditer(r'<a[^>]+href="([^"]+\.pdf)"[^>]*>(.*?)</a>', html_seg, re.S):
        ps = [T(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", m.group(2), re.S)] or [T(m.group(2))]
        out.append({"label": ps[0], "file": ps[1] if len(ps) > 1 else os.path.basename(m.group(1)), "href": m.group(1)})
    return out


def internal(href):
    return href.startswith("/") and not href.startswith("//")


# ---------- products
def variants_from(h):
    body = h[h.find("<h1"):]
    groups, cur = [], {"heading": None, "variants": []}
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>|<article[^>]*>(.*?)</article>", body, re.S):
        if m.group(1) is not None:
            t = T(m.group(1))
            if t.startswith("Paigaldusjuhendid"):
                break
            if cur["variants"] or cur["heading"]:
                groups.append(cur)
            cur = {"heading": t, "variants": []}
            continue
        a = m.group(2)
        title_m = re.search(r"<h[23][^>]*>(.*?)</h[23]>", a, re.S)
        title = T(title_m.group(1)) if title_m else ""
        if not title:
            p = re.search(r"<p[^>]*uppercase[^>]*>(.*?)</p>", a, re.S)
            title = T(p.group(1)) if p else ""
        imgs, seen = [], set()
        for im in re.finditer(r"<img[^>]*>", a):
            tag = im.group(0)
            src = re.search(r'src="([^"]+)"', tag)
            alt = re.search(r'alt="([^"]*)"', tag)
            if not src:
                continue
            loc = img_local(html.unescape(src.group(1)))
            if loc in seen or not loc.startswith("assets/"):
                continue
            seen.add(loc)
            cap = next((c for k, c in (("uldvaade", "Üldvaade"), ("lahivaade", "Lähivaade"), ("joonis", "Joonis")) if k in loc), "")
            imgs.append({"src": loc, "alt": html.unescape(alt.group(1)) if alt else title, "cap": cap})
        specs = []
        for d in re.finditer(r"<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", a, re.S):
            dd = d.group(2)
            tip = re.search(r'role="tooltip"[^>]*>(.*?)</span>', dd, re.S)
            dd_main = re.sub(r'<span class="group relative.*?</span></span>', "", dd, flags=re.S)
            specs.append({"k": T(d.group(1)), "v": T(dd_main), **({"tip": T(tip.group(1))} if tip else {})})
        colors, notes = [], []
        for c in re.finditer(r'<span[^>]*title="([^"]+)"[^>]*>\s*<span[^>]*background-color:(#[0-9A-Fa-f]{3,6})[^>]*></span>', a):
            colors.append({"name": html.unescape(c.group(1)), "hex": c.group(2)})
        for c in re.finditer(r'<span class="inline-flex items-center rounded[^"]*"[^>]*>([^<]+)</span>', a):
            notes.append(T(c.group(1)))
        if not title and not imgs and not specs:
            continue
        v = {"title": title, "images": imgs}
        if specs:
            v["specs"] = specs
        if colors:
            v["colors"] = colors
        if notes:
            v["notes"] = notes
        cur["variants"].append(v)
    if cur["variants"] or cur["heading"]:
        groups.append(cur)
    return groups


def product(slug):
    it = items(slug)
    title, desc = meta(slug)
    h1 = next(i["text"] for i in it if i["t"] == "h1")
    k = next(n for n, i in enumerate(it) if i["t"] == "h1")
    lead = []
    for i in it[k + 1:]:
        if i["t"] == "a" or i["t"] in ("h2", "h3", "img"):
            break
        if i["t"] == "p":
            lead.append(i["text"])
    h = raw(slug)
    docs_seg = h[h.find("Paigaldusjuhendid ja dokumendid"):] if "Paigaldusjuhendid ja dokumendid" in h else ""
    docs_lead = ""
    for n, i in enumerate(it):
        if i["t"] in ("h2", "h3") and i["text"].startswith("Paigaldusjuhendid"):
            docs_lead = it[n + 1]["text"] if it[n + 1]["t"] == "p" else ""
    return {"type": "product", "title": title, "desc": desc, "h1": h1, "lead": lead,
            "groups": variants_from(h), "docs": pdfs_from(docs_seg), "docs_lead": docs_lead}


# ---------- categories
def category(slug):
    it = items(slug)
    title, desc = meta(slug)
    d = {"type": "category", "title": title, "desc": desc, "hero": None, "cards": [], "docs": [], "docs_title": "", "docs_lead": "", "others": []}
    ps, last_img, state = [], None, "top"
    for n, i in enumerate(it):
        t = i["t"]
        if t == "img" and state == "top" and "h1" not in [x["t"] for x in it[:n]]:
            d["hero"] = img_local(i["src"])
        if t == "h1":
            d["h1"] = i["text"]
            state = "lead"
            ps = []
            continue
        if state == "lead":
            if t == "p":
                ps.append(i["text"])
            if t == "a" or t == "img":
                d["tagline"], d["lead"] = (ps[0], " ".join(ps[1:])) if len(ps) > 1 else ("", ps[0] if ps else "")
                state = "cards"
        if state == "cards":
            if t == "img":
                last_img = (img_local(i["src"]), i["alt"])
            if t == "h3":
                kicker = next((it[m]["text"] for m in range(n - 1, 0, -1) if it[m]["t"] == "p"), "")
                desc_p = next((it[m]["text"] for m in range(n + 1, len(it)) if it[m]["t"] == "p"), "")
                href = next((it[m]["href"] for m in range(n + 1, len(it)) if it[m]["t"] == "a"), "")
                d["cards"].append({"kicker": kicker, "title": i["text"], "text": desc_p, "href": href, "image": last_img[0] if last_img else "", "alt": last_img[1] if last_img else ""})
        if t == "h2" and i["text"].startswith("Sertifikaadid"):
            d["docs_title"] = i["text"]
            d["docs_lead"] = it[n + 1]["text"]
            state = "docs"
        if t == "h2" and i["text"].startswith("Vaata ka teisi"):
            state = "others"
        if state == "others" and t == "img":
            href = next((it[m]["href"] for m in range(n + 1, len(it)) if it[m]["t"] == "a"), "")
            d["others"].append({"title": i["alt"], "image": img_local(i["src"]), "href": href})
    h = raw(slug)
    a = h.find("Sertifikaadid, garantii")
    b = h.find("Vaata ka teisi tooteid")
    d["docs"] = pdfs_from(h[a:b if b > a else None]) if a > 0 else []
    return d


# ---------- news
MONTHS = "jaanuar|veebruar|märts|aprill|mai|juuni|juuli|august|september|oktoober|november|detsember"
TAGS = ["Tehtud töö", "Tootmine", "Tooted", "Hea teada"]


def news_list():
    it = items("uudised")
    out, cur = [], None
    for n, i in enumerate(it):
        if i["t"] == "img":
            cur = {"image": img_local(i["src"]), "alt": i["alt"]}
            out.append(cur)
        elif cur is not None:
            if i["t"] == "txt":
                m = re.search(rf"(\d{{1,2}}\. (?:{MONTHS}) \d{{4}})", i["text"])
                if m and "date" not in cur:
                    cur["date"] = m.group(1)
                    pre = i["text"][: m.start()].strip()
                    cur["tag"] = next((t for t in TAGS if pre.endswith(t)), "")
            elif i["t"] in ("h2", "h3") and "title" not in cur:
                cur["title"] = i["text"]
            elif i["t"] == "p" and "title" in cur and "text" not in cur:
                cur["text"] = i["text"]
            elif i["t"] == "a" and "href" not in cur and i["href"].startswith("/uudised/"):
                cur["href"] = i["href"]
    return [c for c in out if c.get("href")]


def article(slug, meta_by_href):
    it = items(slug)
    title, desc = meta(slug)
    blocks, cover, state, cta = [], None, "pre", None
    for i in it:
        t = i["t"]
        if state == "pre":
            if t == "img":
                cover = {"src": img_local(i["src"]), "alt": i["alt"]}
                state = "body"
            continue
        if state == "body":
            if t == "h2" and i["text"].startswith("Loe veel"):
                break
            if t == "h2" and ("Plaanid" in i["text"] or "Küsi" in i["text"]) and False:
                pass
            if t in ("h2", "h3", "p", "li", "blockquote"):
                if blocks and t == "li" and blocks[-1]["t"] == "ul":
                    blocks[-1]["items"].append(i["text"])
                elif t == "li":
                    blocks.append({"t": "ul", "items": [i["text"]]})
                else:
                    blocks.append({"t": t, "text": i["text"]})
            elif t == "img":
                blocks.append({"t": "img", "src": img_local(i["src"]), "alt": i["alt"]})
    # split off closing CTA
    for n, b in enumerate(blocks):
        if b["t"] == "h2" and b["text"].startswith("Plaanid"):
            cta = {"title": b["text"], "text": blocks[n + 1]["text"] if n + 1 < len(blocks) else ""}
            blocks = blocks[:n]
            break
    return {"type": "article", "title": title, "desc": desc, "cover": cover, "blocks": blocks, "cta": cta, **meta_by_href.get("/" + slug, {})}


# ---------- text pages
def prose(slug):
    it = items(slug)
    title, desc = meta(slug)
    k = next(n for n, i in enumerate(it) if i["t"] == "h1")
    blocks = []
    for i in it[k + 1:]:
        t = i["t"]
        if t in ("h2", "h3", "p"):
            blocks.append({"t": t, "text": i["text"]})
        elif t == "li":
            if blocks and blocks[-1]["t"] == "ul":
                blocks[-1]["items"].append(i["text"])
            else:
                blocks.append({"t": "ul", "items": [i["text"]]})
    return {"type": "prose", "title": title, "desc": desc, "h1": it[k]["text"], "blocks": blocks}


def documents():
    h = raw("dokumendid")
    title, desc = meta("dokumendid")
    it = items("dokumendid")
    intro = next(i["text"] for i in it if i["t"] == "p")
    secs = []
    parts = re.split(r"(?=<h2[^>]*>)", h[h.find("<h1"):])
    for p in parts[1:]:
        m = re.match(r"<h2[^>]*>(.*?)</h2>", p, re.S)
        lead = re.search(r"<p[^>]*>(.*?)</p>", p, re.S)
        secs.append({"title": T(m.group(1)), "lead": T(lead.group(1)) if lead else "", "files": pdfs_from(p)})
    secs = [s for s in secs if s["files"]]
    return {"type": "documents", "title": title, "desc": desc, "h1": "Dokumendid ja sertifikaadid", "lead": intro, "sections": secs}


def about():
    d = prose("ettevottest")
    d["type"] = "about"
    d["stats"] = [("5+ miljonit", "müüdud ruutmeetrit"), ("110 000+", "täidetud tellimust"), ("25+", "aastat kogemust")]
    d["images"] = {"factory": next(img_local(i["src"]) for i in items("ettevottest") if i["t"] == "img" and "tehase" in i["src"]),
                   "iso": next(img_local(i["src"]) for i in items("ettevottest") if i["t"] == "img" and "iso-9001" in i["src"]),
                   "eu": next(img_local(i["src"]) for i in items("ettevottest") if i["t"] == "img" and "el-embleem" in i["src"])}
    d["standards"] = ["EVS 920-2:2013", "EVS-EN 508-1", "EVS-EN 14782:2007", "ISO 9001"]
    d["memberships"] = [{"name": "Eesti Kaubandus-Tööstuskoda", "role": "Koja liige", "href": "https://www.koda.ee"},
                        {"name": "Eesti Katuse- ja Fassaadimeistrite Liit", "role": "Liidu asutajaliige", "href": "https://www.katuseliit.ee"}]
    return d


# ---------- assemble
news = news_list()
by_href = {n["href"]: {"date": n.get("date", ""), "tag": n.get("tag", ""), "excerpt": n.get("text", ""), "cover_list": n["image"]} for n in news}
pages = {}
CATS = {"/katuse-ja-seinaprofiilid", "/lisaplekid-ja-liistprofiilid", "/katusetarvikud", "/katuse-turvatooted", "/vihmaveesusteem"}
for path in sitemap:
    s = slug_of(path)
    if s == "index":
        continue
    if path in CATS:
        pages[s] = category(s)
    elif path.count("/") == 2 and path.split("/")[1] in {c.strip("/") for c in CATS}:
        pages[s] = product(s)
    elif path == "/uudised":
        pages[s] = {"type": "news", "title": "Uudised", "desc": meta(s)[1], "h1": "Uudised", "lead": next(i["text"] for i in items(s) if i["t"] == "p"), "items": news}
    elif path.startswith("/uudised/"):
        pages[s] = article(s, by_href)
    elif path == "/dokumendid":
        pages[s] = documents()
    elif path == "/ettevottest":
        pages[s] = about()
    elif path == "/privaatsus":
        pages[s] = prose(s)
    elif path in ("/kontakt", "/kusi-pakkumist"):
        pages[s] = {"type": path.strip("/"), "title": meta(s)[0], "desc": meta(s)[1]}
    pages[s]["path"] = path
os.makedirs(f"{SITE}/content", exist_ok=True)
json.dump(pages, open(f"{SITE}/content/pages.json", "w"), ensure_ascii=False, indent=1)
for k, v in pages.items():
    n = sum(len(g["variants"]) for g in v.get("groups", [])) if v["type"] == "product" else len(v.get("cards", v.get("items", v.get("blocks", v.get("sections", [])))))
    print(f"{v['type']:10} {k:62} {n}")
