# Disainisüsteemi audit

Kuupäev: 2026-11-27. Allikad: `site/src/css` (tokens, base, components, pages), `DESIGN-SYSTEM.md` ja ehitatud lehed. Arvutatud stiile mõõdeti üheksal lehel: avaleht, Tooted, kategooria, tooteleht, artikkel, Ettevõttest, Kontakt, päringuvorm ja Dokumendid.

## Kokkuvõte

**Vaadatud komponente:** 14 | **Leide:** 11 | **Hinne:** 78/100

Alus on tugev:
- värvid, vahed, raadiused, kestused ja kirjapaksused tulevad tokenitest;
- CSS-is on ainult 6 kõvakodeeritud värvi (kõik `#000` maskides, kus see on õige);
- kõik kirjapaksused on tokenid;
- dokumentatsioon on olemas ja enamasti ajakohane.

Probleemid on rohkem **kasutuses** kui tokenites:
- sama tegevus näeb eri kohtades eri moodi välja;
- teisene nupp on tehtud fotode jaoks, aga seda kasutatakse valgel taustal;
- h1-l on kolm suurust;
- teist fonti laaditakse ühe pealkirja pärast.

## Nupud: kas loogilised?

| Nupp | Kasutus (tk) | Tähendus | Hinnang |
|---|---|---|---|
| `.btn-accent` (oranž) | 129 | Lehe põhitegevus: „Küsi pakkumist“, „Saada päring“ | ✅ reegel peab: oranž on ainult pakkumise küsimisel |
| `.btn-glass` (tume klaas) | 96 | Teisene tegevus: „Helista“, „Loe rohkem“, „Võrdle profiilitüüpe“, „Tutvu toodetega“ | ⚠️ vt N2 |
| Tekstilingid (`.who-links`, `.ul`, `.back`, `.cta-more`, murupuru) | ~40 | Kõrvaline liikumine | ⚠️ vt N3 |
| Väikesed juhtnupud (galerii nooled, pisipildid, info „i“, filtrikiibid, vormi valikud, võrdluse lohistus ja prügikast) | — | Lehe sees juhtimine | ✅ igaühel oma selge roll, tap-ala 44 px |

**N1. „Küsi pakkumist“ on kahes kujus.** 59 korral on nupul nool (`.btn-go`), 70 korral mitte. Sama silt ja sama tegevus, aga erinev nupp. Avalehel ja CTA-ribal on nool, lehe päises ja variandi paneelis pole. **Soovitus:** üks kuju, kõikidel oranžidel nuppudel nool (see on juba avalehe muster).

**N2. Tume klaasnupp valgel taustal.** `.btn-glass` on tehtud fotode ja tumedate ribade jaoks: poolläbipaistev must ja valgust peegeldav serv. Valgel kaardil („Loe rohkem“ 28×) ja heledal lehel („Võrdle profiilitüüpe“, „Tutvu toodetega“) muutub see halliks klotsiks, mis on peaaegu sama raske kui põhinupp. **Soovitus:** heledal taustal kasuta heledat teisest nuppu (`--tone` taust, tume tekst, sama kuju) ja jäta klaas ainult fotodele ja tumedale. Nii on tähendus sama, aga kaal õige.

**N3. Viis tekstilingi stiili.** `.who-links`, `.ul`, `.back`, `.cta-more`, murupuru ja kontoriaadressid: allajoon on igal pool, aga nihe on erinev (.2em, .25em, .3125rem), osadel on 44 px kõrgus, osadel mitte. **Soovitus:** üks `.link` klass (allajoon .2em, 44 px tap-ala, hover = värv), kõik teised selle peale.

## Fondid: kas liiga palju?

| Mõõdik | Leitud | Hinnang |
|---|---|---|
| Fondiperekonnad | Hanken Grotesk + Sora | ⚠️ Sora on ainult SheldCUBE bänneril (1 kord kogu saidil) |
| Laaditavad paksused | 300, 400, 500, 600, 700 | ⚠️ kasutusel 400, 500, 600 (700 ainult ekraanilugejale peidetud tekstil) |
| Suuruse ja paksuse paarid | 20 | ⚠️ ootuspärane oleks 10–12 |
| letter-spacing väärtused | 8 | ⚠️ võiks olla 3 (kuva, pealkiri, tavaline) |
| line-height väärtused | 11 | ⚠️ võiks olla 4 (1, 1.15, 1.3, 1.6) |

**N4. Sora font ühe pealkirja jaoks.** See on terve lisafaili allalaadimine (LCP ja privaatsus) ühe bänneripealkirja pärast. **Soovitus:** bänneri pealkiri Hanken Grotesk 600-ga, Sora maha. Laadida ainult 400, 500 ja 600.

**N5. Kolm h1 suurust.** Avalehe h1 on 104 px, siselehe lühike h1 (`.t1`, ≤24 märki) 107 px ja pikk h1 (`.t2`) 79 px. Siselehe pealkiri on suurem kui avalehe oma, ja pealkirja suurus sõltub selle pikkusest, nii et „Tooted“ ja „Katuse- ja seinaprofiilid“ näevad välja nagu eri taseme pealkirjad. **Soovitus:** kaks taset: avalehe kuvatekst ja siselehe h1 (üks suurus, nt 80 px, pikk pealkiri murdub kahele reale).

**N6. Väikesed üksikud suurused.** Avalehe tsitaadid on 21 px (ainus koht), Tooted lehe kvaliteedinimekiri 36 px (sama suur kui sissejuhatus, loeb nagu pealkiri), võrdlustabeli päis 14 px 600. **Soovitus:** tsitaadid `--fs-md` või `--fs-lede` peale; kvaliteedinimekiri `--fs-md` peale.

**N7. letter-spacing ja line-height pole tokenid.** 8 ja 11 eri väärtust, enamik erineb vaid 0,005 em võrra. **Soovitus:** lisada `--ls-display`, `--ls-head`, `--lh-tight`, `--lh-head`, `--lh-body` ja asendada.

## Kaardid: kas paigas?

| Kaart | Roll | Hinnang |
|---|---|---|
| `.tile` (lg, md, sm) | Viib teisele lehele, nool nurgas | ✅ ühtlustatud, üks komponent `link_card()` |
| `.ncard` | Uudis: pilt, kuupäev, pealkiri, nool | ✅ sama nool, oma kuju on põhjendatud |
| `.variant` | Avaneb samas, „Loe rohkem“ | ✅ roll erineb, noolt pole; ⚠️ nupp N2 |
| `.variant.solo` | Ainult galerii ja värvid | ✅ sama raam |
| `.b` (bento: stat, tsitaat, foto) | Info, ei vii kuhugi | ✅ |
| `.wpair` (tehtud töö) | Foto noolega ja tume tekstikaart | ⚠️ vt N8 |
| `.pcard` | Ainult Ettevõttest lehe tehtud tööd (info) | ⚠️ vt N9 |
| `.rep`, `.office`, dokumendirida, `.banner` | Kontakt, dokumendid, partner | ✅ |

**N8. Tehtud tööde nool viib uudiste nimekirja.** Avalehe neljal tehtud töö kaardil on nool, aga kõik viivad samale lehele `uudised.html`, mitte konkreetse töö juurde. Nool lubab rohkem, kui annab. **Soovitus:** viia nool vastava artikli juurde (Volta, Vantaa jt), kui see on olemas, ja muul juhul noolt mitte näidata.

**N9. `.pcard` jäi ühe koha komponendiks.** Pärast kaartide ühtlustamist kasutab seda ainult Ettevõttest lehe tehtud tööde loend, ja see näeb välja nagu avalehe `.wpair`, aga on eri komponent. **Soovitus:** kasutada mõlemas kohas üht tehtud töö kaarti.

## Tokenite katvus

| Kategooria | Defineeritud | Kõvakodeeritud |
|---|---|---|
| Värvid | 40+ | 6 × `#000` (maskides, õige) |
| Vahed | 20 (`--sp-*`, `--gap`, `--gutter`) | 32 / 379 väärtust (8 %), enamik `clamp()` sektsioonide vahedes |
| Kirjasuurused | 7 | 6 (kuvatekstide `clamp()`, `.4em`, `.42em` ülaindeksid) |
| Kirjapaksused | 3 | 0 |
| Raadiused | 5 | 0 (`50%` ringidel) |
| Kestused | 11 | 0 |
| letter-spacing / line-height | 0 | 8 / 11 (N7) |

**N10.** 16 kohta on märgitud `taste-skill-ignore` (põhjendatud erandid). Need on dokumenteeritud ja korras.

**N11.** `DESIGN-SYSTEM.md` mainib `.pcard`-i veel tootekaardina mõnes tabelis (olekud, kaardiloend). Need read tuleks uuendada.

## Komponentide täielikkus

| Komponent | Olekud | Variandid | Dok | Hinne |
|---|---|---|---|---|
| Nupp | ✅ hover, active, focus, disabled | ⚠️ kaks põhinupu kuju, klaas valgel | ✅ | 7/10 |
| Lingikaart `.tile` | ✅ hover, focus | ✅ lg, md, sm | ✅ | 9/10 |
| Variandikaart ja paneel | ✅ | ✅ | ✅ | 9/10 |
| Vormiväljad | ✅ viga, focus, disabled | ✅ | ✅ | 9/10 |
| Filtrikiibid | ✅ pressed, disabled | ✅ | ✅ | 9/10 |
| Tekstilink | ⚠️ tap-ala osaliselt | ❌ 5 stiili | ⚠️ | 5/10 |
| Tüpograafia | — | ⚠️ 20 paari, 3 h1 suurust | ⚠️ | 6/10 |

## Prioriteetsed tegevused

1. **Nupud (N1, N2):** üks „Küsi pakkumist“ kuju koos noolega; hele teisene nupp heledale taustale, klaas ainult fotodele. Kõige rohkem nähtav, väike töö.
2. **Fondid (N4, N5):** Sora maha, ainult 400, 500 ja 600; kaks h1 taset. Kiirem leht ja rahulikum hierarhia.
3. **Tekstilink (N3):** üks `.link` stiil.
4. **Tehtud tööd (N8, N9):** nool ainult siis, kui see viib konkreetse töö juurde; üks tehtud töö kaart.
5. **Tüpograafia tokenid (N6, N7):** letter-spacing ja line-height tokeniteks, üksikud suurused skaalale.
6. **Dokumentatsioon (N11).**

## Tehtud (2026-11-27)

- **N1:** kõikidel oranžidel nuppudel on nool (päise kompaktne nupp on ainus erand).
- **N2:** uus hele teisene nupp `.btn-tone` heledal taustal (Loe rohkem, Võrdle, Tutvu toodetega, Järgmine samm, 404); klaas jäi ainult fotodele ja tumedatele ribadele.
- **N3:** üks allajoone nihe (`--ul-offset`) kõikjal; kolm lingitüüpi: eraldiseisev (600, alati allajoon), tekstisisene ja navigatsioon (allajoon hiirega); kontoriaadresside lingid said 44 px tap-ala.
- **N4:** Sora font eemaldatud, laaditakse ainult Hanken Grotesk 400, 500 ja 600 (enne 5 paksust ja kaks perekonda).
- **N5:** siselehe h1 on üks suurus (kuni 92 px); avalehe kuvatekst ja artikli pealkiri jäävad eraldi.

Avatud: N6–N9 ja N11.
