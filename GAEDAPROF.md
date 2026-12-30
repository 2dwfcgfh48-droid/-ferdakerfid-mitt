# Sjálfvirkt efni 30.12.2026

Grunnur fa44416, PR #61. index.html, nearby-culture.js, nearby-photos.js og nearby-discovery.js á Pages voru bæti fyrir bæti eins og grunnur. Kóði 92bd512. Rannsóknir #51 og #62 nýttar án sameiningar. Eldri samþykktir haldast.

## Frávik og lagfæringar

- HUG-03/04 og myndakrafa CODEX-VERKEFNI. render í nearby-culture.js kallaði á yfirlitsmynd líka fyrir mat, menningu og útivist. checkedPhoto í nearby-photos.js gat samþykkt P18 án lýsingar á myndefni eða mynd af undirliggjandi stað með P131. Þetta var staðfest í kóða. Nákvæm eldri götumynd og ferð notanda liggja ekki fyrir. Yfirlit nú aðeins í kynningu, merkt og með beinu P180. Götunöfn í skráarheiti geta útilokað yfirlit. Leyfisathugun helst. P180 og orðasíur geta enn misst af rangri mynd eða hafnað réttri.
- P31, land, hnit, nafn og Q-auðkenni þegar gefið afmarka áfangastað. Hverfi hafa 2 km mörk, aðrir almennt 15 km. Tenerife Q40846 og Adeje Q353618 fengu hvor sín gögn. Tegundalistinn er ekki tæmandi. Óþekkt tegund án skýrrar enskrar lýsingar getur valdið brottfalli. Engin sjálfvirk yfirfærsla frá eyju til sveitarfélags.
- HUG-FROD-02. UNESCO-sían tók orð í heiti sem vísbendingu um mat. Wine Horses er hestahátíð í Caravaca de la Cruz. Nú er lýsing líka metin. Landshefðir eru áfram sérstaklega merktar og staðartenging óstaðfest.
- Útgáfa 2 á vali, nýjar skráartilvísanir í index.html og endurstaðfesting HTTP-svara. Úrelt útgáfa er ekki varasvar. Við næstu hleðslu nýja kóðans eru gömlu minniskortin horfin. Safn les guide-lykil aftur með nýjum reglum. Engin gagnagrunnsskrif við endurmat. Handvirkur texti og vistuð afrit einstakra staða eru ekki yfirskrifuð. Eldri opinn flipi þarf endurhleðslu.

## Fyrir og eftir í Chromium

Fjöldi efnisfyrirsagna í sjálfvirkum ferðafróðleik fyrir og eftir. Heimildatitlar og spjaldheiti undanskilin. Þetta mælir umfang. Efnisdæmi voru skoðuð sérstaklega.

| Áfangastaður | Upplifun | Matur | Menning | Kynning | Hagnýtt |
|---|---:|---:|---:|---:|---:|
| Tenerife | 5→5 | 5→5 | 4→4 | 7→7 | 4→7 |
| Adeje | 2→2 | 4→3 | 2→2 | 2→2 | 2→2 |
| Bologna | 7→5 | 7→9 | 8→8 | 8→8 | 1→2 |
| Salzburg | 5→3 | 5→5 | 5→5 | 7→7 | 2→3 |
| Lyon | 6→3 | 8→8 | 7→7 | 9→9 | 4→6 |

- Tenerife fékk Miel de Tenerife úr eAmbrosia í stað Wine Horses. Wikivoyage bætti við komu, tungumáli og staðarvenjum. Teide National Park frá UNESCO hélst. Bílastæði Montaña Blanca vék fyrir upplýsingum um svæði fyrir næturdvöl við Teide í Cabildo-skránni. Skráning staðfestir ekki leyfi til dvalar.
- Adeje missti Wine Horses. Cabildo gaf tvö bakarí og hjólhýsasvæði í stað bílastæðis í Las Lajas. Vantar enska Wikivoyage-grein og staðbundna tengingu í menningu og kynningu. Þar voru aðeins tveir landsliðir í þessu prófi.
- Bologna fékk Mortadella Bologna, Patata di Bologna og Olio dei Colli di Bologna úr eAmbrosia. Wikivoyage-lýsing Covo Club fjallar um rokk og tónleika. Hljómsveitin Beach House gat virkjað strandarsíu. Færslan féll úr útivist. Komuleið bættist við.
- Salzburg fékk vínheitið Salzburg úr eAmbrosia og komuleið úr Wikivoyage. Almennir inngangstextar féllu úr mat og útivist. Untersberg hélst. Ekki staðfest að vínið sé framleitt í borginni.
- Lyon fékk Opera house í stað götunnar Montée du Gourguillon í menningu. Brúðuleikhús í garði féll úr útivist. Komuleið og tungumál bættust við úr Wikivoyage. Engin nákvæm samsvörun við Lyon í upprunaskránni.

## Prófsönnun

Lifandi HTTP-sókn náði fimm Wikidata-færslum, Wikivoyage-réttindum og útgáfum Tenerife 5473570, Bologna 5472330, Salzburg 5431972 og Lyon 5458717. Adeje vantaði tengingu. eAmbrosia skilaði 3.940 einstökum auðkennum á tveimur síðum og v2 staðfesti Miel de Tenerife. 3.713 skráð heiti í útdrætti talið eftir auðkenni. Openverse skilaði 403. Engin ný mynd fengin þaðan.

Endurspilun notaði raunsvör og staðbundnar skrár við 393×852. Leitarbrú, Wikipedia-svör, landskóði og vistun hermd. 25 af 25 opnuð, stjörnumerkt og enduropnuð með samanburði á fyrirsögnum og enskum málsgreinum. Handvalin borgargögn ekki sett í appið. Fyrir-próf notaði upprunalegan kóða. Hægt er að sleppa beiðnabili í einangruðu prófi. Engin raunferð, raunpróf á iPhone eða lifandi Edge-próf.

Hermipróf á tómum ytri leitarsvörum með raunskrá Cabildo í Adeje gaf 0 kynningarstaði, 2 matarstaði, 0 viðburði, 0 útivistarstaði og 20 hagnýt spjöld í fyrstu sýn. Stjörnur í báðum ótómu flæðunum héldust við endurhleðslu. Á norðanverðri Tenerife mældust 185 einstakir staðir og 200 staðreyndir yfir fimm flokka. Kort, 1/5 km, safn og 429 prófuð. Röng útgáfa, samnefni, götur, myndlýsing, rangt land og bilun eftir rangt Wikivoyage-auðkenni prófuð með hermun.

```sh
python -B tests/nearby/quality.py collect
git show fa44416:nearby-culture.js >/tmp/before.js
BEFORE=/tmp/before.js python -B tests/nearby/quality.py
python -B tests/nearby/quality.py
node tests/nearby/quality-guards.cjs
python -B tests/nearby/quality_refresh.py
python -B tests/nearby/release61.py
TENERIFE=adeje python -B tests/nearby/favorites-browser.py
TENERIFE=search python -B tests/nearby/favorites-browser.py
python -B tools/stage_content.py /tmp/review-new heritage regional
```

## Endurnýjun og birtingarmat

stage_content.py tekur nýja möppu og valfrjálst heritage, origins, regional og open. Án vals keyrir allt í röð. Tímamörk, afmarkaðar síður, engin sjálfvirk endurtilraun eða birting. report.json sýnir breytingar eftir auðkennum. Yfirfara þarf brottfall, réttindi og aldur áður en skrár flytjast. Mistök skilja gildandi skrár eftir óbreyttar. Dagleg athugun dagskrár og mánaðarleg athugun grunnskráa kemur til greina. Ekkert virkjað.

Raunsókn heritage og regional gaf 1.270 WHC, 860 ICH, 4 Teide-leiðir, 25 Hub-staði og 11 Hub-viðburði óbreytt. Bretagne 20, þrír inn og þrír út. Úrtak eitt staðfestir ekki afbókun. Engin skipti á viðburðaskrám í pakkanum. Eldri open-keyrsla endurnýtt. Endurspilun origins gaf sömu skrá bæti fyrir bæti.

**Til samþykkis með fyrirvara.** Viðbótarrekstur 0 kr. Dagskrár úr #61 gilda til og með 31.12.2026. Eftir það skal endurnýja og yfirfara ef þær eiga að vera virkar. Athuga sérstaklega túlkun heitasamsvörunar og skort á staðbundnu efni í Adeje. Engin heimild til framleiðslubirtingar fylgir. Afturköllun eftir samþykkta dreifingu er að endurheimta index.html, nearby-discovery.css og fimm breyttar JS-skrár úr fa44416 saman og taka nearby-origins.json úr útgáfunni. Engin SQL-, lykla-, JWT- eða Edge-aðgerð.

## Viðbót 30.12.2026 · 9722819 ofan á e604238

Fyrir var endurmat við hleðslu og síðuskipting leitar. Nú má endurnýja á staðnum. Ný sókn hreinsar tímabundið efnisminni, endurmetur sjálfvirkt úrval og virðir bið veitna, myndamörk og hámark ferðahandbókar. Endurnýjun nær í nýjustu tiltæku útgáfu. Hún uppfærir ekki sjálf útgefnar JSON-skrár hjá útgefanda. Ekki er skrifað í vistaðar færslur.

- Áhugaverðir staðir, viðburðir, matur, útivist og hagnýtt hafa fróðleik. Sama aðgerð í vistuðum ferðafróðleik með staðfestu staðarauðkenni og landi. Eldri Wikivoyage-tenglar haldast. Sækja meira birtir allt að þrjú óbirt atriði úr tiltæku úrvali í senn. Tómt úrval, bilun og kvótatakmörkun fá aðskilin skilaboð.
- Endurnýja leit í öllum sex flokkum, þar með talið vefmyndavélum. Sækja meira þegar næsta síða eða fleiri staðbundnar færslur eru tiltækar. Vefmyndavélar hafa engan sjálfstæðan fróðleikskafla.
- Einangrað Chromium, python -Bu tests/nearby/reading_actions.py (hlutar guides, extra og wikipedia keyrðir í áföngum). Fimm flokkar × leit og safn á 320 px. Útgáfa 1 → 2 → 3, sex hermdir textar gáfu fimm ólíka, engin viðbótarsókn við stækkun. Stjarna, breytt heiti, athugasemd, útgáfuslóð í ⓘ og breidd aðgerðaröðar staðfest. Wikipedia sýndi eina nýja málsgrein úr tvíteknu inntaki.
- Sex endurnýjanir staðaleitar. Áhugaverðir staðir, matur og hagnýtt sóttu síður 0 → 20 → 0 með einni nýrri færslu og einni tvítekningu sleppt. Hinir þrír 0 → 0 án viðbótarsíðu. Hraðsmellur stöðvaður. HTTP 429 með 120 sek. bið hindraði nýtt kall eftir 16 sek. node --check á öllum fimm JS-skrám og git diff --check stóðust. Prófvísun í tests/nearby/favorites-browser.py uppfærð. Eldri próf endurnýtt. Engin ný raunveitu- eða tækjapróf.
- Við samþykki skal yfirfara dagskrárskilyrði að ofan, dreifa nearby-origins.json, nearby-discovery.css, nearby-culture.js, nearby-discovery.js, nearby-open.js, nearby-photos.js og nearby-reviewed.js ásamt index.html á Pages. Bera saman bæti og útgáfuvísanir. Afturköllun samkvæmt fyrri kafla. Engin breyting á Edge.
