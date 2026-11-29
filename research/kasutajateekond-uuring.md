# Kasutajateekond: lehele jõudmisest pakkumise päringuni

Uuring, 27.11.2026. Põhineb kohalikul versioonil (`site/dist`, haru `product-pages-quote-form`): kõigi 38 lehe lingid ja pakkumise nupud on läbi loetud skriptiga, vorm on mõõdetud brauseris arvuti (1280 px) ja telefoni (375 px) laiusel.
**Piirang:** päris kasutajate andmeid pole. Saidil puudub analüütika ja kasutajateste pole tehtud. Kõik allpool on ekspertide hinnang ja hüpoteesid, mida peab päris inimestega kontrollima (plaan on peatükis 6).

---

## 1. Kokkuvõte

- **Pakkumiseni on alati üks klikk.** Päises on igal lehel „Küsi pakkumist“, tootelehtedel on peale selle nupp igal variandil ja võrdlusdialoogis.
- **Teekond toote juurde on pikk, aga mõistetav.** Avalehelt tootelehe variandini on 3–4 sammu. Viimase vooru muudatused (madalam päis, tooted ettepoole, variandikaardid) lühendasid seda.
- **Suurim risk ei ole teekond, vaid saatmine.** Vormil pole serverit (`data-endpoint=""`). „Saada päring“ avab inimese e-posti rakenduse valmis kirjaga. Kes kasutab Gmaili brauseris või kelle telefonis pole meilirakendust seadistatud, sellel päring tõenäoliselt ei lähe teele, kuigi leht ütleb „Päring on valmis“.
- **Vorm ei ole liiga detailne, aga tundub pikk.** Kohustuslikke välju on 3, mis on hea. Valikulisi on 4 pluss katuse plokk (veel 4 välja). Saatmisnupp on 2–3,2 ekraani all.
- **Kolm kiiret parandust:**
  1. Kategoorialehtede pakkumise nupud eeltäidavad teenuse.
  2. Valikulised väljad lähevad lahti klõpsatava ploki taha.
  3. Enne avaldamist tuleb seadistada päris saatmine koos failide lisamisega.

---

## 2. Skillid selle töö jaoks

| Skill | Olek | Milleks |
|---|---|---|
| `design:user-research` | olemas | Uuringu plaan, intervjuu- ja testijuhend, sünteesi raamistik. Seda kasutasin peatükis 6. |
| `cro` (+ `references/form.md`) | olemas | Teekonna ja vormi hõõrdumise hindamine. Seda kasutasin peatükkides 3–5. |
| `design:research-synthesis` | olemas | Pärast teste: märkmed teemadeks ja leidudeks. |
| `customer-research` | olemas | Kliendiintervjuud: miks inimesed katust vahetavad ja kuidas valivad. |
| `anthropic-skills:deep-research` | olemas | Kuidas teised katusetootjad (Ruukki, Lindab jt) päringut korraldavad. |
| `ab-testing` | olemas | Kui saidil on liiklus ja analüütika: lühike vs pikk vorm. |
| `analytics` | olemas | Analüütika seadistamine. Ilma selleta pole hiljem midagi mõõta. |
| `ux-superpowers` (`user-journey`, `ux-validate`, `persona-builder`, `jobs-to-be-done`) | **pole paigaldatud** | Teekonnakaart etappide kaupa (mõtted, tegevused, tunded) ja personad. Paigalduskaardi näitasin varem. |

---

## 3. Kuidas inimesed lehele jõuavad (sisenemiskohad)

Liiklusallikaid me ei tea, sest analüütikat pole. Saidi ülesehituse järgi on tõenäolised need:

| Sisenemiskoht | Tõenäoline päritolu | Mida inimene juba teab |
|---|---|---|
| **Tooteleht** (nt Klassikprofiil) | Google'i otsing tootenime või „klassikprofiil hind“ järgi | Mida ta tahab, aga mitte hinda ega sobivust |
| **Avaleht** | Bränd, soovitus, reklaam | Olly nime, mitte toodet |
| **Uudis või juhend** (nt „Mis on PUR pinnakate“, „Katuseprofiili valimine“) | Google'i infootsing | Uurib, ei osta veel |
| **Kategooria** (nt Vihmaveesüsteemid) | Google, kategooria otsing | Toote liiki |
| **Kontakt** | Tahab helistada või tulla kohale | Tahab inimesega rääkida |

---

## 4. Teekonnad ja kas need on arusaadavad

### A. „Tean, mida tahan“: Google → tooteleht → päring
`Tooteleht → variant → Küsi pakkumist selle kohta → vorm (teenus ja variant eeltäidetud)`

- ✅ Lühim ja kõige paremini toetatud teekond: 2 klikki ning vorm teab teenust ja varianti.
- ✅ Kaardil on põhiandmed (kasutus, min kalle, laius), nii et variante saab võrrelda kaarte avamata.
- ⚠️ Klassik 475 neli varianti on põhiandmete poolest ühesugused (Katused, 8 kraadi, 475 mm). Erinevus on ainult nimes, nii et inimene ei saa aru, mille vahel ta valib. **Vaja on üht lauset iga variandi kohta: mille poolest see erineb.** Selle peab kirjutama Olly.
- ⚠️ Lisaplekkide, tarvikute ja turvatoodete kaartidel on 0–1 fakti, sest nende andmed on teised.

### B. „Vaatan, mis on“: avaleht → tooted → toode → päring
`Avaleht → tootekategooria plaat või Tooted → kategooria → toode → variant → vorm`

- ✅ Tooted on avalehel nüüd kohe pärast lühikest tutvustust.
- ✅ Tooted-lehe kaardid viivad otse tootele ja kategooria filter aitab.
- ⚠️ Avalehe kategooriaplaadid viivad **kategoorialehele**, kust on veel klikk tooteni. Katuseprofiilide puhul on see põhjendatud (võrdlustabel ja KKK), teistel kategooriatel mitte nii väga.
- ⚠️ **Kategoorialehtede pakkumise nupud ei eeltäida teenust** (profiilide kategoorias 4 nuppu, teistes 2 nuppu, kõigil puudub `?teenus=`). Inimene, kes tuleb Vihmaveesüsteemide lehelt, peab vormis teenuse uuesti valima.

### C. „Uurin veel“: juhend või uudis → ?
`Artikkel → (päise nupp või lõpu CTA) → vorm`

- ✅ Igal artiklil on lõpus pakkumise nupp.
- ⚠️ Artiklitest ei ole otseteed asjakohase tooteni. Näiteks „Mis on PUR pinnakate“ ei vii profiilide juurde ja „Katuseprofiili valimine“ ei vii võrdlustabelisse. **Uurimise faasis inimene tahab järgmise sammuna näha tooteid, mitte kohe pakkumist küsida.**
- ⚠️ Artikli pakkumise nupp ei eeltäida teenust.

### D. „Tahan rääkida“: telefon
- ✅ Vormi kohal on telefon „Helista … tööpäeviti 9–17“. Kontaktilehel ja avalehel on müügiesindajad koos telefoninumbritega.
- ⚠️ Tootelehtedel ega kategooriates telefoni ei ole. Kõhkleval inimesel on seal ainus valik vorm.

### E. Välismaa või äriklient
- ✅ Telefoniväljal on nüüd riigikood ja „Muu riik“.
- ⚠️ Sait on ainult eesti keeles. Kas inglise keelt on vaja, sõltub sellest, kui palju välismaa päringuid tuleb. Seda peab küsima Ollylt.

### Kas teekonnad on arusaadavad?

Ülesehitus on loogiline ja „Küsi pakkumist“ on alati käepärast. Kolm kohta, kus inimene võib kõhelda:
1. **Mille vahel ma valin?** Sarnased variandid (A).
2. **Mis edasi?** Artiklist edasi minek (C).
3. **Kas mu päring läks teele?** Saatmine (peatükk 5).

Need on hüpoteesid, mida peatüki 6 test kontrollib.

---

## 5. Vorm: mis on hea, mis puudu, kas liiga detailne

**Praegu vormis** (kohustuslikud tärniga):
Nimi\*, E-post\*, Mida vajad\* (üks või mitu) · [katuseprofiilide puhul: „Kas tead juba detaile?“ → profiil, pinnakate, värv, pindala] · Telefon (riigikoodiga) · Objekti asukoht · Sõnum

| Olukord | Välju | Saatmisnupp telefonis |
|---|---|---|
| Tühi vorm | 5 + teenuse valik | 2,3 ekraani all |
| Katuseprofiilid valitud | 5 + 2 valikugruppi | 2,7 ekraani all |
| Tootelehelt koos variandiga | 9 + 2 valikugruppi | 3,2 ekraani all |

### Hea
- **Ainult 3 kohustuslikku välja** ja selge tärni selgitus vormi alguses.
- **Mitu teenust korraga.** Katus, vihmaveesüsteem ja paigaldus on päris elus tihti üks projekt.
- **„Kas tead juba detaile?“** Vaikimisi „Ei, vajan nõu“, nii et teadmatus ei tekita survet.
- **Eeltäitmine tootelehelt.** Teenus ja variant on kohe valitud.
- **Telefon riigikoodiga**, vaikimisi +372.
- **Vead tulevad välja alla ja ütlevad, kuidas parandada**, ning nupu kohal on kokkuvõte.
- **Sõnumi vihje muutub vastavalt teenusele.**
- **„Mis juhtub pärast päringut“** (vastus järgmiseks tööpäevaks, hind ja tarneaeg) annab kindlust.

### Puudu või probleem
1. **Päris saatmine (kriitiline).** Ilma serverita jääb osa päringuid teele saatmata ja Olly ei saa sellest teada. Enne avaldamist on vaja vormiteenust (nt Formspree, Basin või Olly oma CRM).
2. **Failide lisamine.** KKK ütleb, et joonis või foto teeb eelarvestamise lihtsamaks, aga vorm palub need lisada vastuskirjale. Failiväli on koodis olemas ja ilmub, kui server on seadistatud.
3. **Ajakava** („Millal plaanid tööd teha?“: kohe / 1–3 kuu pärast / alles uurin). Müügile kõige kasulikum lisaküsimus, sest selle järgi saab päringuid järjestada. Üks valikurida, mitte väli.
4. **Eelistatud kontaktiviis** (e-post või helistage). Telefon on valikuline, aga inimene ei tea, kas talle helistatakse.
5. **Kinnitus pärast saatmist.** Kui server on olemas, võiks kinnitus näidata, mis edasi saab ja millal ning kellelt vastus tuleb.

### Kas vorm on liiga detailne?
**Sisu poolest ei ole.** Kohustuslikku on vähe ja katuse detailid on valikulised ning peidetud.
**Tunde poolest on**, sest kõik valikulised väljad on kohe näha ja nupp jääb kaugele. Vormijuhendites on rusikareegel, et iga lisaväli vähendab täitjate arvu. Täpseid numbreid Olly kohta meil pole.

**Soovitus: kõigepealt „esimene soov“, detailid soovi korral.**
- **Alati nähtav:** Mida vajad\* · Nimi\* · E-post\* · Telefon · **Saada päring**.
- **Lahti klõpsatav plokk „Lisa täpsemad andmed (aitab hinda täpsemalt arvutada)“:** asukoht, katuse andmed, ajakava, sõnum, failid.
- **Tootelehelt tulles** näidatakse valikut kokkuvõttena („Valitud: Valtsplekk · muuda“), mitte avatud väljadena.

Nii mahub vorm telefonis umbes ühele ekraanile ja võtab ka kõhkleva inimese vastu. Müügispetsialist küsib detailid nagunii üle, sest Olly käib tasuta mõõtmas.

---

## 6. Uuringu plaan: kontrollime päris inimestega

**Meetod:** modereeritud kasutatavustest (kaugtest videokõnes või kohapeal), 5–6 inimest, igaühega 30–40 minutit, ekraanijagamine ja valjusti mõtlemine.

**Kes:**
- 3–4 eramuomanikku, kes plaanivad lähiaastal katust vahetada või uut maja ehitada;
- 1–2 ehitajat või väikefirmat (korduvad tellijad).

Osalejad saab leida Olly klientide või paigaldajate kaudu. Väike tänukink on soovitatav.

**Ülesanded** (alati telefonis, sest suurem osa inimesi tuleb tõenäoliselt telefonist):
1. *„Sinu majal on vana eterniitkatus ja tahad teraskatust. Leia, milline Olly katus sobiks, ja küsi selle kohta pakkumist.“* Mõõdame: kas leiab profiili, kas saab aru variantide erinevusest, aega ja klikke, kus kõhkleb.
2. *„Sa ei tea veel, kas Klassik- või Kiviprofiil. Uuri, mis vahe neil on.“* Mõõdame: kas leiab võrdlustabeli ja kas „Loe rohkem“ paneel on arusaadav.
3. *„Tahad katust, vihmaveesüsteemi ja paigaldust. Küsi pakkumist.“* Mõõdame: kas mitme teenuse valik on arusaadav ja milliseid välju ta täidab.
4. *„Saatsid päringu. Mis nüüd juhtub?“* Mõõdame: kas saab aru, et päring läks teele, ja mida ootab.

**Pärast ülesandeid küsime:**
- Mis oli kõige segasem?
- Kas mõni küsimus vormis tundus liigne või mõni info puudu?
- Mida oleksid enne päringut tahtnud teada (hind, garantii, tarneaeg)?
- Kas helistaksid või täidaksid vormi? Miks?

**Mida jälgida ja kirja panna:**
- iga ülesande kohta: õnnestus / õnnestus abiga / ei õnnestunud;
- aeg;
- kohad, kus inimene peatub, kerib edasi-tagasi või ütleb „hmm“;
- väljad, mille ta vahele jättis või mille juures küsis.

**Süntees:** märkmed teemadeks (`design:research-synthesis`), siis mõju ja töömahu tabel ning parandused selle järgi.

**Pärast avaldamist:** analüütika (`analytics`), et näha liiklusallikaid, sisenemislehti, vormi avamisi ja saatmisi. Kui liiklust on piisavalt, saab teha A/B testi lühikese ja praeguse vormi vahel (`ab-testing`).

---

## 7. Soovitused tähtsuse järjekorras

| # | Muudatus | Mõju | Töö |
|---|---|---|---|
| 1 | Päris vormisaatmine koos failide lisamisega | Kriitiline: ilma selleta läheb osa päringuid kaduma | Vajab Olly otsust teenuse kohta, koodis väike |
| 2 | ✅ Tehtud (2026-11-27). Kategooria- ja artiklilehtede pakkumise nupud eeltäidavad teenuse | Keskmine | Väike |
| 3 | ✅ Tehtud (2026-11-27). Vorm: kohustuslik osa ette, valikulised lahti klõpsatava ploki taha | Suur (tunnetatud pikkus) | Keskmine |
| 4 | Variandi eristav lause (mille poolest erineb) | Suur sarnaste variantide juures | Teksti peab kirjutama Olly |
| 5 | ✅ Tehtud (2026-11-27). Artiklitest otsetee asjakohase toote või võrdluse juurde | Keskmine (uurimisfaas) | Väike |
| 6 | Ajakava valikurida vormi lisaandmetesse | Keskmine (müügile) | Väike |
| 7 | Telefon või „helistame sulle tagasi“ tootelehele | Väike kuni keskmine | Väike |
| 8 | Analüütika enne avaldamist | Ilma selleta ei saa midagi mõõta | Väike, vajab nõusolekubännerit |
