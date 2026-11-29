"""Fill gaps in product pages from olly.ee: image captions and multi-line spec values (lists such as "Eelised").
   python3 tools/enrich_products.py [cache_dir]   (fetches each product page once into cache_dir)"""
import html, json, os, re, subprocess, sys, urllib.parse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ollyp"
P = json.load(open(f"{HERE}/content/pages.json", encoding="utf-8"))


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def page(slug):
    os.makedirs(CACHE, exist_ok=True)
    f = f"{CACHE}/{slug.replace('/', '__')}.html"
    if not os.path.exists(f):
        subprocess.run(["curl", "-sL", f"https://www.olly.ee/{slug}", "-o", f], check=True)
    t = open(f, encoding="utf-8").read()
    return t[t.find("<main"):t.find("</main>")]


def stem(src):
    """File name without folder, hash suffix and extension: 'ots-kinnine-b77c15.png' -> 'ots-kinnine'."""
    b = os.path.splitext(os.path.basename(urllib.parse.unquote(src)))[0]
    return re.sub(r"-[0-9a-f]{6}$", "", b)


caps_set = lines_set = 0
for slug, d in P.items():
    if d["type"] != "product":
        continue
    m = page(slug)
    # thumbnails: <button> ... url=<encoded image> ... <p>caption</p></button>
    caps = {}
    for b in re.findall(r"<button[^>]*>(.*?)</button>", m, re.S):
        u = re.search(r"url=([^&\"]+)", b)
        c = re.search(r"<p[^>]*>([^<]+)</p>", b)
        if u and c:
            caps.setdefault(stem(u.group(1)), html.unescape(norm(c.group(1))))
    # spec values as written (whitespace-pre-line keeps one item per line)
    dds = [(html.unescape(norm(k)), html.unescape(v).strip())
           for k, v in re.findall(r"<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", m, re.S)]
    for g in d["groups"]:
        for v in g["variants"]:
            for i in v["images"]:
                if not i.get("cap") and stem(i["src"]) in caps:
                    i["cap"] = caps[stem(i["src"])]
                    caps_set += 1
            for s in v.get("specs", []):
                for k, raw in dds:
                    if k == s["k"] and "\n" in raw and norm(raw) == norm(s["v"]):
                        s["v"] = "\n".join(norm(x) for x in raw.split("\n") if x.strip())
                        lines_set += 1
                        break
json.dump(P, open(f"{HERE}/content/pages.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"captions added: {caps_set}, multi-line values: {lines_set}")
