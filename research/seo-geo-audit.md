# SEO ja GEO audit: Olly Terasprofiilid (site/dist)

Kuupäev: 2026-11-27. Auditeeritud on kohalik build (38 lehte). Kasutatud skillid: `seo-audit` (Google'i otsing) ja `ai-seo` (GEO ehk nähtavus ChatGPT, Perplexity, Gemini ja Google AI Overviews vastustes). Search Console'i ega päris otsinguandmeid pole, seega see audit vaatab koodi, mitte asetust otsingutulemustes.

## Kokkuvõte

Tehniline alus on hea:
- igal lehel on üks h1, canonical, OG-sildid, `lang="et"`, viewport;
- sitemap ja robots.txt on olemas, 404 on `noindex`;
- pildid on lazy-load ja mõõtudega;
- URL-id on loetavad, eestikeelsed ja ilma parameetriteta.

Viis suurimat puudust:
1. **Struktureeritud andmeid (JSON-LD) pole üheski lehes.** Puuduvad Organization, LocalBusiness, Product, Article, FAQPage ja BreadcrumbList. See on suurim lünk nii Google'i kui ka AI-otsingu jaoks.
2. **robots.txt blokeerib osa AI-roboteid.** Blokeeritud on ClaudeBot, GPTBot, Google-Extended, GoogleOther, Applebot-Extended, meta-externalagent jt (Olly praeguse saidi poliitika: otsing lubatud, AI treenimine mitte). Otsingurobotid nagu OAI-SearchBot, ChatGPT-User, PerplexityBot ja Googlebot on lubatud, nii et ChatGPT ja Perplexity otsing ning Google AI Overviews näevad lehte. Claude'i ja Gemini nähtavus on aga piiratud. Otsus on Olly äriotsus, vt punkti G1.
3. **URL-ide vahetus avaldamisel.** Praegusel olly.ee-l on aadressid ilma `.html`-ita (`/katuse-ja-seinaprofiilid`), uuel saidil on need `.html`-iga. Ilma 301-ümbersuunamisteta kaotab iga vana link ja Google'i indeks oma väärtuse. See on avaldamise kõige riskantsem koht.
4. **Tooteluste galeriipiltidel on tühi `alt=""`.** Näiteks Klassikprofiili lehel on neid 25 ja standard-lisaplekkide lehel 31. Google'i pildiotsing ja AI ei saa aru, mida pilt näitab.
5. **Kirjeldused ja pealkirjad on liiga pikad ja osaliselt dubleeritud.** 20 lehe meta description on üle 160 märgi ja lõigatakse poolelt lauselt (kuni 300 märki). Uudiste pealkirjad on 76–147 märki, soovitus on alla 60. Kolm tootelehte jagavad kirjeldust oma kategooriaga ja „Katusetarvikud | Olly Terasprofiilid“ on kahe lehe pealkiri.

## Tehniline SEO

| # | Leid | Mõju | Parandus | Prioriteet |
|---|------|------|----------|-----------|
| T1 | Vanad URL-id (ilma `.html`) vs uued (`.html`) | Suur | Serveris 301 iga vana aadressi pealt uuele või serveeri uusi lehti ilma `.html`-ita (Netlify, Cloudflare Pages ja Vercel oskavad „pretty URLs“). Sel juhul muuda ka canonical ja sitemap. | Kriitiline enne avaldamist |
| T2 | Sitemapis pole `<lastmod>` | Väike | Lisa build.py-s faili muutmise või artikli kuupäev | Madal |
| T3 | Pildid kokku 37 MB, osad PNG-d 600–840 kB (toru-sirge, badge1, katusesild) | Keskmine (LCP mobiilis) | Teisenda suured PNG-d WebP-ks või AVIF-iks, tooteslaidid ≤200 kB | Keskmine |
| T4 | Google Fonts laetakse välisest serverist | Väike (LCP, privaatsus) | Hosti fondid ise (`assets/fonts`, `font-display:swap`) | Madal |
| T5 | Canonical kasutab `www.olly.ee`, sisulingid aga `olly.ee` | Väike | Server peab suunama ühe variandi teisele (301). Kontrolli avaldamisel. | Avaldamisel |

## On-page SEO

| # | Leid | Parandus |
|---|------|----------|
| O1 | 20 meta description'it on üle 160 märgi, lõigatud kuni 300 märgini | Kirjuta lehekaupa 140–160 märgi pikkused kirjeldused: mida leht pakub + Olly eelis + kutse (nt „Küsi pakkumist järgmiseks tööpäevaks“) |
| O2 | Uudiste `<title>` on 76–147 märki | Lühike pealkiri alla 60 märgi (eraldi väli `seo_title`), h1 võib jääda pikaks |
| O3 | Kahekordne pealkiri „Katusetarvikud“ (kategooria ja toode) | Toote pealkiri näiteks „Katusetarvikud: läbiviigud ja tihendid“, lõplik sõnastus Olly järgi |
| O4 | Redeli, katusesilla ja lumetõkke lehe kirjeldus = kategooria kirjeldus | Igale tootele oma kirjeldus |
| O5 | Galeriipiltide `alt=""` | Genereeri build.py-s alt toote ja variandi nimest ning pildi tüübist (üldvaade, lähivaade, joonis), nt „Klassikprofiil SoundControl, lähivaade“ |
| O6 | Uudiste listis on artikli kaanepiltidel `alt=""` | See on korrektne, sest link sisaldab pealkirja. Muutust pole vaja. |
| O7 | Märksõnad: kas „plekk-katus“, „teraskatus“, „katuseplekk“ on pealkirjades | Vajab märksõnauuringut (Search Console või Ahrefs). Praegu kasutatakse peamiselt Olly tootenimesid (Klassikprofiil), mida inimesed vähem otsivad. |

## GEO (AI-otsing)

| # | Leid | Parandus |
|---|------|----------|
| G1 | robots.txt blokeerib ClaudeBot, GPTBot, Google-Extended jt | **Olly otsus.** Kui eesmärk on, et AI soovitaks Olly katuseid, luba vähemalt otsingu- ja kasutajarobotid (OAI-SearchBot, ChatGPT-User, Claude-SearchBot, Claude-User, PerplexityBot, Perplexity-User) ja jäta treenimise blokk (`ai-train=no`, CCBot, GPTBot) alles. Google-Extended blokk AI Overviews'i ei mõjuta. |
| G2 | Struktureeritud andmed puuduvad | Vt allolevat skeemiplaani |
| G3 | `llms.txt` puudub | Lisa `dist/llms.txt`: kes on Olly, tootekategooriad, tehas, tarne Eestis ja Soomes, kontakt ja lingid peamistele lehtedele. Genereeri build.py-s pages.json'ist. |
| G4 | Hea: profiilitüüpide võrdlustabel ja KKK kategoorialehel, artiklid on kuupäevaga | Lisa KKK-le FAQPage skeem. Võrdlustabel on AI jaoks väga hästi loetav. |
| G5 | Tootelehtede esimene lõik on turundustekst, mitte vastus | Iga tooteleht võiks alata 40–60 sõnalise lausega „Mis see on ja kellele sobib“ (nt minimaalne kalle, kasulik laius, garantii). Faktid peavad tulema Olly andmetest, mitte välja mõeldud. |
| G6 | Artiklitel pole autorit | Lisa autor (nimi ja roll Ollys) ja „Uuendatud“ kuupäev. AI eelistab dateeritud ja autoriga sisu. |
| G7 | Kolmandad allikad | AI tsiteerib brände 6,5 korda sagedamini kolmandate allikate kaudu: Google Business Profile, ehitusportaalid, ehitajate foorumid, YouTube'i paigaldusvideod. See on turundustöö, mitte kood. |

## Skeemiplaan (JSON-LD, genereeritakse build.py-s)

| Leht | Skeem |
|------|-------|
| Kõik lehed | `Organization` (nimi, logo, url, telefon, e-post, sameAs sotsiaalmeedia), `BreadcrumbList` (avaleht › kategooria › toode) |
| Kontakt | `LocalBusiness` (aadress, lahtiolekuajad, geo) iga müügiesinduse kohta |
| Tooteleht | `Product` (nimi, kirjeldus, pilt, bränd Olly, `additionalProperty` tehnilistest andmetest). **Ilma hinnata**, sest hindu pole. Google ei näita Product rikastulemust ilma offers/review'ta, aga AI loeb tehnilisi andmeid. |
| Kategooria „Katuse- ja seinaprofiilid“ | `FAQPage` KKK-st, `ItemList` profiilidest |
| Uudis | `Article` (headline, datePublished, image, author, publisher) |

## Skillid

Kasutatud: `seo-audit`, `ai-seo`. Järgmiseks: `schema` (JSON-LD tegemiseks), `site-architecture` (URL-ide ja ümbersuunamiste plaan).

Välised, paigaldamata:
- [claude-seo](https://github.com/AgricIDaniel/claude-seo): lai SEO audit live saidile;
- [geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude): `/geo audit`, `citability`, `llmstxt`.

Mõlemad on kasulikud alles siis, kui leht on avalikult üleval.

## Tegevuskava

1. **Enne avaldamist (kriitiline):** URL-ide strateegia ja 301-ümbersuunamised (T1), www või mitte-www (T5).
2. **Koodis, kiire:** JSON-LD (G2), galeriipiltide alt-tekstid (O5), llms.txt (G3), sitemap'i lastmod (T2).
3. **Olly otsus:** AI robotite poliitika (G1).
4. **Tekst (vajab Olly heakskiitu):** meta description'id (O1, O4), lühikesed pealkirjad (O2, O3), tootelehtede vastuslõik (G5), artiklite autor (G6).
5. **Jõudlus:** piltide teisendus (T3), fondid (T4).
6. **Pärast avaldamist:** Search Console ja Bing Webmaster, sitemapi esitamine, kord kuus 20 päringu käsitsi kontroll ChatGPT-s, Perplexity's ja Google'is.

## Tehtud (2026-11-27, teine voor)

Koodis parandatud ja üle kontrollitud (skript `check.py` üle kõigi 39 lehe ning brauser):

- **Struktureeritud andmed:** Organization kõigil lehtedel, BreadcrumbList kõigil alamlehtedel, ItemList kategooriatel, FAQPage profiilide KKK-s, Article uudistel (kuupäev ISO-kujul). Kõik JSON-LD plokid on korrektne JSON. Product-skeemi ei lisatud, sest ilma hinnata näitab Google seda Search Console'is veana.
- **Pealkirjad ja kirjeldused:** kõik `<title>` on ≤60 märki, kõik kirjeldused ≤160 märki (lõigatud lause või sõna piirilt). Topeltpealkirju ega -kirjeldusi pole. Avalehe pealkiri on nüüd „Teraskatused ja katuseprofiilid | Olly Terasprofiilid“.
- **Andmeviga:** viis lehte (sileplekk, erikujulised ja standard-lisaplekid, ümar ja kandiline vihmaveesüsteem) kandsid turvatoodete kirjeldust. Nüüd võetakse nende kirjeldus lehe enda sissejuhatusest.
- **Pildid:** toote galeriipiltidel pole enam tühja alt-teksti (alt → pildiallkiri → „Toode, pilt N“).
- **llms.txt** loodud (firma, kontakt, kõik kategooriad, tooted ja artiklid). Sitemapis on artiklitel `lastmod`.
- **Pealkirjade järjekord:** igal lehel h1 → h2 → h3 ilma hüpeteta (jaluse pealkirjad h2/h3, tootelehel ja uudiste lehel peidetud h2).
- **Struktuur:** tootelehtedel on rida „Veel kategoorias …“ (külgsuunas liikumine), kolmel firmauudisel on plokk „Järgmine samm“, iga lehe CTA-ribal on link „Kõik kontaktid ja müügiesindajad“.
- **Vormi viga:** e-posti varuvariant saatis aadressile info@olly.ee, mujal on firma aadress olly@olly.ee. Nüüd kasutab vorm aadressi olly@olly.ee. **Olly peab kinnitama**, kumb aadress on õige.

Kontrollitud ja korras: katkisi linke, puuduvaid pilte, CSS- ja JS-faile pole; orbleheti pole (iga leht on vähemalt ühe lingiga kättesaadav); topelt-id-sid, tühje linke ja nuppe pole; kõik vormiväljad on sildistatud; `target="_blank"` lingid on `noopener`-iga; 404-leht on olemas ja `noindex`; ühegi lehe põhisisu pole teise koopia.

Jäi tegemata (vajab otsust või tööriista):
- URL-ide strateegia ja 301-ümbersuunamised (T1, T5): sõltub hostist.
- AI-robotite poliitika (G1): Olly otsus. Praegu on otsinguga seotud robotid lubatud ja treenimisrobotid blokeeritud.
- Piltide teisendamine WebP-ks (T3): masinas pole pilditööriista (Pillow/cwebp).
- Tekstid (G5, G6): vastuslõigud ja artiklite autorid vajavad Olly sisendit.
