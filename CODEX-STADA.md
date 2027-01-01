## Óvirk viðburðaendurnýjun · 5df4250

GitHub og git fetch staðfestu PR #71 á 911ade5. Ný grein codex/event-refresh-prep. Eldri frumafhending Vinnsluspjalls 6 enn ekki í aðgengilegum verkefnisskrám. Byggt á CODEX-AFHENDING.md og birtingarmati 911ade5. Engin breyting á staðfestingum, viðmóti eða gagnaskrám.

- tools/event_cycle.py samnýtir tools/regional.py og tools/refresh_open.py með event_guard og samanburði stage_content. Óvirk dæmi í tools/scheduling/event-review.{timer,service}.example. [Mörk, samþykki og afturköllun](tools/scheduling/README.md).
- python -B tests/nearby/event_cycle_test.py stóðst fjögur einangruð próf með hermdum HTTP-svörum. Uppfærsla allra fjögurra, aflýsing í Hub, staðfest tæming allra og bilun eftir tæmingu, hlutasvör, HTTP 206, rofin lengd, gamalt svar, tímamörk, 429 og bið yfir sólarhring, 503, endurheimt, gildislok, lás og þök.
- python -B tests/nearby/guard_editions.py stóðst í Chromium með staðbundnum skrám og hermdum villum fyrir Hub 178, Bretagne 20, Helsinki 30 og París 11. Það staðfestir einnig útilokun útrunninna gagna. Engin ný gögn sótt. Óbreytt fyrri próf á öðrum flæðum standa.
- systemd-analyze calendar og systemd-analyze --user verify á tímabundnum afritum án .example stóðust. Hvorki kerfisþjónusta né tímastillir ræst. Næst þarf samþykki á rekstrarforsendum og raunsókn. Engin breyting á Edge, gagnagrunni, lyklum eða raunferðum.

## PR #71 · Birtingarmat 01-01-2027 · dd00df2

Staðfestur grunnur 0549ca5. Þetta mat kemur í stað eldri talninga, mats á tómum svörum og birtingarstöðu. Eldri próf og samþykktir halda upphaflegu umfangi. Aðeins þróunargrein, ósameinað og óbirt.

### Staðfest og prófað

- Raungögn Open Data Hub. Sex síður með 2.815 svæðisfærslum, viðbótarleit eftir heiti og WebcamInfo. Eftir síun og sameiningu eru 1.615 færslur með staðfestum upprunahnitum, þar af níu úr viðbótarleit og sex myndavélartenglar. Leiðir nota skráðan upphafspunkt. Radíus og árstíð takmarka birtingu. Flokkar skarast. Áhugaverðir staðir 334, matur 561, útivist 281, hagnýtt 496 og vefmyndavélar 6. Viðburðir eru sér, 178 Hub, 20 Bretagne, 30 Helsinki og 11 París, alls 239.
- [Talvera Promenade](https://tourism.api.opendatahub.com/v1/ODHActivityPoi/smgpoi9d8303db3a717695474ba519ecd49c75) við 46,50190° N og 11,34680° A. Merkin parks, playgrounds, football fields og beach volleyball styðja „Garður með leikvelli og íþróttasvæði“. [Waltherpark](https://tourism.api.opendatahub.com/v1/ODHActivityPoi/smgpoid2cd1a05543c08502554df238ed3d204) við 46,49640° N og 11,35550° A. Groceries, brauð, kjöt og ávextir styðja matvörusíu. Fatnaður, íþrótta- og gæludýravörur skýra „Verslanir með matvöru og öðrum vörum“.
- Fimm pör sameinuð innan flokka eftir nafni, nálægð og vefgögnum þegar tiltæk. Hocheppan Castle, Winery Kettmeir, Winery Nicolussi-Leck, Wine shop Veritas og Widum Baumann. Öll 1.620 fyrri auðkenni og upphafleg 25 finnast beint eða meðal 20 samheita. Samanburður varðveitti síur, 185 lýsingar og eina CC0-mynd. Tengdar frumslóðir fylgja ⓘ. Eldri stjörnur fá nýja merkingu í sýn án endurritunar.
- Staðfest núll eða fullur listi með ótvíræðum aflýsingum gefur endurskoðunarskrá með complete=true og count=0. Óstaðfest tómt svar, ósamræmi eða gölluð gögn fá ekki að tæma útgáfu. Vafrinn gefur til kynna ófullnægjandi svar og býður endursókn. Við þjónustubilun má sýna síðasta gilda svar í minni merkt eldra, innan gildistíma. Staðfest tæming kemur í stað þess. Staðfest borgarsvar í sömu leit hefur forgang yfir eldri svæðisskrá í minni síðunnar. Afrit í previous er aðeins til yfirferðar. Engin sjálfvirk birting eða tímasetning.
- Hermipróf í Chromium 393 × 852 með tímabundnu safni staðfestu leit, stjörnu, endurnýjun, enduropnun, lýsingu, heimildir, höfund og myndslóð. Myndsvörun var hermd. Eldri raunpróf myndar og óbreyttra flæða endurnýtt. Prófaðar allar 239 dagsettu færslurnar, gildismörk, tómt svar, ófullnægjandi svar, 429 og 503, þar á meðal bilun eftir tæmingu. Kort, leiðsögn og B01–B02 úr dec134b stóðust við 320 og 393 px.

### Óstaðfest en hindrar ekki birtingu

Raun-iPhone er óprófaður. Hermir staðfestir breytta flæðið en sannar ekki hegðun Safari í tæki. Raunaflýsing var ekki framkölluð hjá veitu. Greining svara var prófuð með hermigögnum. Engin fullyrðing um tæmandi þekju, opnun, alla hugsanlega tvífara eða virka myndavélarstrauma. Eldri myndvöntun í Adeje og þrjár myndir í Palermo eru áfram óloknar utan breytingarinnar.

### Hindrar birtingu

Engin þekkt óleyst kóðahindrun við matið. Athuga skal gildistíma á birtingardegi. Hub, Bretagne og Helsinki gilda til og með 02-01-2027, París til og með 03-01-2027. Eftir það þarf nýja staðfesta útgáfu fyrir viðkomandi dagskrá því vörn felur útrunnin gögn. Samþykki fyrir sameiningu og birtingu liggur ekki fyrir.

### Næsta sjálfstæða sjálfvirknilota

Sækja næstu fjórar dagskrár handvirkt í nýja yfirferðarmöppu, bera saman brottfall og afbókanir eftir auðkennum og staðfesta gildistíma fyrir samþykki. Engin tímasetning. Eldri könnun Europeana og DATAtourisme stendur óbreytt. Aðgangur, réttindi og tryggt 0 kr. kostnaðarþak eru áfram forsenda virkjunar.

Breyttar skrár í dd00df2 eru index.html, nearby-hub.json, nearby-open.js, nearby-favorites.js, nearby-reviewed.js, tools/{hub_places,event_guard,refresh_open,regional,stage_content}.py og eftirfarandi þrjár prófskrár. Afturköllun með git revert dd00df2 varðveitir dec134b.

```
OFFLINE=1 python -B tests/nearby/coverage_ui.py outdoors-park practical-shop sights outdoors-photo events
python -B tests/nearby/legacy_hub.py
python -B tests/nearby/guard_editions.py
python -B tests/nearby/regional.py --coverage
python -B tests/nearby/saved_actions_dates.py
for f in nearby-{open,favorites,reviewed}.js; do node --check "$f"; done
git diff --check
```

### Eldri afhending og prófsönnun

## PR #71 · Sjálfvirkni sex flokka · 01-01-2027 · ca75c3d og 13f26da

Grunnur 5ad5cfa með viðgerðum dec134b. Aðeins vinnugrein. Engin birting, tímasetning, reikningsstofnun, lykilbreyting, Edge- eða gagnagrunnsvinna. Öll vistunarpróf notuðu tímabundið safn án raunferða. Samþykkt viðmót og afmörkun HUG-03/04 haldast.

### Þekja og eftirstöðvar

Raunsókn úr Open Data Hub, 15 km frá 46,5° N, 11,35° A og áfram eldri heitaleit á eigin hnitum hverrar færslu. 2.815 svæðisfærslur lesnar á sex síðum. Sameiginleg skrá stækkaði úr 25 í 1.620 aðgreindar færslur með hnitum, þar af sex myndavélartenglar. Eldri 25 auðkenni varðveitt beint eða sem samheiti. Talning hér er úr skránni, fyrir síun eftir leitarmiðju, radíus og árstíð. Færslur geta átt heima í fleiri en einum flokki. Viðburðir eru í sérskrám.

| Flokkur | Viðbót og próf | Ólokið |
|---|---|---|
| Áhugaverðir staðir | 5 → 335, þar af 70 með enskri lýsingu. Söfn, kirkjur og sögustaðir. Prófuð ítarlýsing, Ferðafróðleikur, heimildir og stjarna úr eldri safnskrá | Vantar leyfi einstakra safnmynda. Fyrri atriði Santander, Cork og Bristol áfram opin |
| Viðburðir og markaðir | 71 → 239 í fjórum skrám. Dagaval, gildistími, tímar, endursókn við villu, vistun og viðvörun í safni. Yfirfarin viðgerð B01–B02 | Gildir aðeins til 02-01-2027 hjá Hub, Bretagne og Helsinki, til 03-01-2027 hjá París. Markaðir í Adeje og bein landsleit Frakklands óstaðfest |
| Matur og drykkur | 5 → 565, þar af 115 með enskri lýsingu. Veitingastaðir, vínbarir og kaffihús prófuð í síum. Samantekt í lokuðum Ferðafróðleik og safni | Engin ályktun um einstaka rétti á matseðli. Þriðji drykkur Adeje enn ófundinn |
| Afþreying og útivist | 5 → 281, 138 göngu- og 22 hjólaleiðir með skráðan upphafspunkt. Hjólasamantekt, árstíðamerking, staðalisti, ljósmynd og safn | Engin ályktun um færð, leiðarlínu eða leiðsögn. Engin ný staðfest hjólaleið í Adeje eða Galway |
| Vefmyndavélar | Sex nýjar feratel-síður úr WebcamInfo með hnitum og samhljóða vélarnúmeri. Sex HTTP 200, þrjár í 5 km leit í Bolzano. Tengill í leit og safni | Engin ný innfelling eða staðfesting á straumi. CC0 gildir um lýsigögn. Eldri takmörk Windy óbreytt |
| Hagnýtt nálægt mér | 10 → 496. Sjö síur fyrir apótek, lækna, tannlækna, hraðbanka, matvöru, vatn og hleðslu. Staðalisti og safn. Þrjár tvíræðar færslur teknar úr matvörusíu | Engin staðfesting á opnun, þjónustu í rauntíma eða algildri þekju salerna, hárgreiðslu, farangursgeymslu og hjólaviðgerða |

Tölur eiga við afmarkað svæðisúrtak. Yfirlit í fróðleik notar 10 km frá staðfestri miðju áfangastaðar og tilgreinir það sérstaklega. Staðalisti fylgir völdum radíus. Sjálfvirkni sækir engin einkahnit í innflutningi. Raun-iPhone og íslensk vélþýðing áfram óstaðfest. Fyrri prófsönnun fyrir aðra staði og óbreytt flæði heldur upphaflegu umfangi.

### Endurnýjun og prófsönnun

Keyra má handvirkt með python -B tools/regional.py NY_MAPPA hub bretagne helsinki paris. Mappan verður að vera ný. Staðaskráin er nú sjálfstætt verkefni með viðfanginu places. Engin keyrsla sett á tíma. tools/stage_content.py hunsar previous við samanburð. Engin sjálfvirk færsla í appið.

Hver viðburðaveita fær afrit fyrri útgáfu í previous áður en sókn hefst. Ný skrá verður aðeins til eftir vel heppnaða sókn, sannprófun og fulla ritun í tímaskrá. status.json greinir árangur hvers hluta og villa gefur útgangsgildi 1. Fyrri skrá helst óhreyfð. Varnir í tools/event_guard.py, tools/refresh_open.py og tools/regional.py hafna m.a. HTTP-svari eldra en klukkustund eða meira en fimm mínútur fram í tímann, röngum degi, tómri skrá, röngum hnitum, heimildum, tímum, tvítekningum og meira en helmingsrýrnun á móti enn viðeigandi færslum. Tímamörk og rýrnunarmörk eru varfærin innri viðmið fyrir yfirferð. HTTP-dagur sannar ekki að skipuleggjandi hafi nýlega uppfært hverja færslu.

nearby-reviewed.js varðveitir síðasta staðfesta svar í minni sömu síðu við mistök, merkir það sem eldra og athugar dagsetningu aftur við hverja leit. Útrunnir viðburðir falla út. Nýjar viðburðafærslur úr svæðisskrám í Geymt til seinna varðveita gildismörk og fá viðvörun eftir lok þeirra. Eldri vistunum án gildismarka er ekki gefinn tilbúinn lokadagur.

- Raunsókn 01-01-2027. Hub 11 → 178, öll fyrri auðkenni héldust. Bretagne 19 → 20, tólf ný auðkenni og ellefu féllu út. Helsinki 30 og París 11 með óbreyttum auðkennum. Helsinki var óbreytt bæti fyrir bæti. Gildistími var ekki lengdur. Engin skrá gefur tæmandi dagskrá.
- Chromium, tímabundið safn, raunskrár, engin tenging við ferðagögn. Undir tests/nearby voru keyrð python -B regional.py --coverage fyrir 239 dagsettar færslur, land, radíus og 13 síur og python -B coverage_ui.py fyrir sex flokka og mynd. Einnig voru prófuð viðföng sights-guide food-guide outdoors-guide með Wikimedia og enduropnun. Fyrir matvöru kom 81 færsla fram eftir þrengingu. Síupróf nota fasta fjarlægð til að bera saman heila skrá. Viðmótspróf nota reiknaða fjarlægð.
- python -B guard_editions.py staðfesti höfnun ófullnægjandi gagna, varðveislu fyrri skráa við hermt rof, eldri gögn við hermd 429, 503 og tómt svar og útilokun útrunninna gagna hjá fjórum veitum. python -B legacy_hub.py enduropnaði raunfærslu úr d99c3e6 eftir sameiningu safnheita og staðfesti óbreyttan lykil og innihald.
- Við uppfærslu grunns í 5ad5cfa voru varðveittar dagsetningar og kortaaðgerðir úr dec134b. python -B saved_actions_dates.py stóðst í 320 og 393 CSS-pixlum. Staðalistar, eldri stjarna, mynd og hjólafræðsla prófuð saman við viðgerðina. node --check á breyttum JS-skrám og git diff --check stóðust.
- Skrár í appinu eru index.html, nearby-open.js, nearby-reviewed.js, nearby-discovery.js, nearby-favorites.js, nearby-photos.js, nearby-culture.js, nearby-hub.json og dagatalsskrár Hub, Bretagne og Parísar. Staða við afhendingu er óbirt. Staðfesta þarf ferskleika aftur við mögulega birtingu. Afturköllun kóða og gagna á vinnugrein er git revert 13f26da ca75c3d. Grunnviðgerðir dec134b haldast.

[Prófun, heimildir og skjámyndir](tests/nearby/screenshots/coverage/README.md)

### Eldri staða og prófsönnun

## PR #71 · Birtingarmat 01-01-2027 · dec134b

**Báðar skráðar hindranir lagfærðar á vinnugrein.** Til yfirferðar, ósameinað og óbirt. Þetta mat leysir af hólmi stöðuna á f5f8947. Eldri staðfestingar halda upphaflegu umfangi.

- **Kort og leiðsögn.** Geymt til seinna samnýtir staðaraðgerðir á fróðleiksspjöldum með gildum staðarhnitum í áhugaverðum stöðum og útivist. Prófað var að kortið fengi réttu hnitin og að leiðsagnarslóð vísaði á sama stað. Almenn spjöld án hnita og ógild hnit gáfu engar aðgerðir. Tilvísunarpunktur fékk kort án leiðsagnar.
- **B01–B02.** Bolzano Old Town sýndi 01-01-2027 kl. 14:00 og 15:00 aðskilið í leit og eftir vistun og enduropnun. Hvor dagsetning í þröngu dagabili hélst heil. ISO-gildi í vistuðum lýsingum og stjörnulyklar óbreytt. Sama snið fyrir tímabil, markaðsskrár, heimildadaga og sóknardaga.
- **Prófað í Chromium með einangruðum gögnum.** Nýtt próf við 320 og 393 CSS-pixla með tímabundnu safni, stjörnu, enduropnun og fjarlægingu. Engin ný raunveitupróf, ekkert raun-iPhone-próf eða staðfesting á birtu appi. Eldri raunveitupróf gilda aðeins fyrir óbreytt flæði.
- **Fyrir birtingu.** Engin af tveimur skráðum hindrunum stendur eftir í prófuðum tilvikum. Athuga gildistíma viðburðaskráa aftur við samþykki. Bretagne, Hub og Helsinki gilda til og með 02-01-2027, París til og með 03-01-2027. Ólokin sjálfvirkni, myndþekja og þýðingar í VEITUR.md standa áfram.

### Umfang og próf á dec134b

Grunnur f5f8947. nearby-favorites.js samnýtir kortaaðgerðir og les óbreyttar vistaðar færslur. nearby-discovery.js sniðar dagsetningar við birtingu með time, datetime og date-nowrap úr index.html. nearby-culture.js og nearby-open.js nota sama snið fyrir heimildir. Fjórar uppfærðar skráarvísanir í index.html. Engin breyting á CSS, veitum eða vistunarsniði.

Eftirfarandi afmörkuð próf stóðust. Python-skrárnar voru keyrðar með python -B undir tests/nearby.

- saved_actions_dates.py — staðbundið viðburðaúrtak og tilbúin fróðleiksspjöld, hermd kortamóttaka, hnit í Google Maps-slóð, stjörnur, endurlestur, dagabil yfir áramót og sóknardagur. Engin ytri leiðsögn ræst.
- market-season.py og PARIS=pairs python -Bu tests/nearby/favorites-browser.py — tímabil Højbro, samrunafærslur Parísar, leit, safn og dagaval.
- municipal-browser.py án viðfanga — París með fullri síðu, venjulegu svari, tómu svari og villu, auk Brussel. Eldri prófvæntingar um falinn heimildahnapp og slepptar frumslóðir samræmdar gildandi sameiginlegu ⓘ. Heimildakóði óbreyttur.
- coverage.py án viðfanga — fjögur hermd tilvik í leit og safni. guide_scope.py — Valencia og Adeje, þar á meðal snið heimildadags í Valencia í fróðleik og eftir enduropnun úr safni.
- node --check á fjórum breyttum JS-skrám og git diff --check stóðust.

Afturköllun viðgerða ef þörf verður á með git revert dec134b á vinnugrein. Engin gagnabreyting fylgir.

## Birtingarmat PR #71 · 01-01-2027 · eldra mat, leyst af hólmi með dec134b

Yfirfarinn haus d99c3e663189913298923f09bf83a4c5c3ab4bb2 á codex/local-guides miðað við main a683f87. Síðasta keyrslubreyting 3a869e8. d99c3e6 bætti við reglum, skráningu og sönnun. Engin sameining eða birting.

### Fyrri hindranir · báðar leystar

1. **Kort og leiðsögn tapast í safni.** nearby-culture.js 1311–1312 og 1432–1433 vista hnit og readingSection fyrir stað með greinarheimild. nearby-favorites.js 95–102 lýkur þá færslunni áður en kort og leiðsögn bætast við í 155–160. Frávik frá A14 og varðveislu kortaaðgerða í AGENTS.md. Næst þarf að samnýta sömu aðgerðir fyrir gild staðarhnit, halda undantekningum fyrir tilvísunarpunkta og prófa enduropnun og afstjörnun í báðum flokkum. Ekki breyta vistuðum gögnum.
2. **Dagsetningar viðburða fylgja ekki B01–B02.** nearby-discovery.js 1245 og 1249–1250 setur punkta í leit og ISO í vistaða lýsingu. nearby-favorites.js 151 birtir lýsinguna óbreytta. index.html 982–989 ver aðeins dd-mm-yyyy. Eldri sniðvandi nær til nýju tímabirtingarinnar. Næst þarf að samræma sýnilegar dagsetningar í báðum sýnum, verja gegn línuskiptingu og varðveita klukku, innri ISO-gildi, lykla og frjálsan texta.

### Nýjar afmarkaðar athuganir á d99c3e6

- Chromium 393 × 852 án nets, tímabundið safn og prófunarsíða úr tests/nearby/live_food.py. Samanburður á tveimur gerðum vistaðra færslna í sights og outdoors með sama auðkenni og hnitum 28.12, −16.73. Eldra snið með Wikidata-slóð sýndi bæði kort og Google Maps. Með readingSection, readingLanguage=is, grein og leyfi hélt spjaldið ★ og heimildum en hvorugri kortaaðgerð. Hermd gögn, engin skrif í raunferð.
- Staðbundið Bolzano-úrtak í prófunarumhverfi edition_ui.py, 46.5, 11.35, fastur dagur 01-01-2027. Opna og stjörnumerkja bæði Bolzano Old Town spjöld og opna þau í safni. Kl. 14:00 og 15:00 héldust aðskildar með tveimur stjörnum. Leit sýndi 01.01.2027 og safn 2027-01-01. protectVisibleDates bjó til engin date-nowrap stök. Enginn nýr veitulestur.
- node --check á öllum sex breyttu JS-skránum og git diff --check stóðust. Staðbundin yfirferð á 71 færslu í fjórum viðburðaskrám staðfesti einkvæm auðkenni innan hverrar skráar, HTTPS-slóðir, dagsetningar frá söfnunardegi og samsvörun tímalykla við daga. Athuga gildistíma aftur fyrir birtingu. Ekki færa dagsetningar fram án nýrrar sóknar.

### Gildi eldri sannana

- index.html uppfærir sjö vísanir. nearby-discovery.css og nearby-culture.js samnýta matarspjöld, opnanlegan texta og myndaramma. Í samanburðarmyndum Adeje og Cheltenham sjást hægri stjörnur, sameiginlegt ⓘ, lokaður Ferðafróðleikur og opinn ítartexti. Sex flokkar og fjórir inngangar haldast. Þetta staðfestir afmarkað útlit í símahermi.
- **Raunveitur í fyrri lotu.** live_relevance.py og screenshots/relevance eiga við dd4b157 og 3a869e8. Tvær hátíðir í Adeje leysa af hólmi stöðu um mótið 2012. Kilkenny bætti við þriðju hátíð. Cheltenham sýnir tvær hátíðir og hestamót. Endurtekning staðfestir enga ferðadagskrá. Cheltenham.json sýnir Philip Halling (CC BY-SA 2.0) og lhourahane (CC BY 2.0) í stað profile. Myndatenging og réttindi í nearby-photos.js eru aðeins staðfest fyrir úrtak.
- **Endurnýtt að hluta.** live_guides.py, live_catalogues.py og live_food.py úr af13581 og 44c01b8 styðja óbreytt flæði. Eldri niðurstöður um efnisval viðburða, myndaval og fjölda Cabildo-skráa staðfesta ekki nýju leiðirnar. Staðartenging byggir m.a. á landi og staðarheiti eða yfirfarinni UNESCO-tengingu, heimsminjar á punkti innan 15 km. Íslenska fyrst, merkt enska til vara. nearby-open.js síar skráarlýsingar. Spænskar hátíðarstaðreyndir í íslensku sniði eru ekki almenn þýðing.
- **Hermipróf og staðbundnar skrár.** guide_scope.py og reading_actions.py guides styðja óbreytta síun, villusvör og val. edition_ui.py notaði raunskrár með Edge óvirkt og stilltri klukku, ONLY=Adeje staðfesti nýju upplýsingastaðina. nearby-reviewed.js síar gildistíma, radíus og ferðadaga. Forgangur gilds borgarsvars, líka tóms, er lesinn úr kóða. Nýr samanburður við lifandi Edge liggur ekki fyrir.
- **Óstaðfest.** Raun-iPhone, full þekja eldri vistaðra lýsinga, íslensk vélþýðing, allar myndir og framleiðslusýn. Sérstök afhending Vinnsluspjalls 6 fannst ekki í geymslunni, stuðst við CODEX-AFHENDING.md og skráða sögu. Afturköllun allrar keyrslubreytingar fyrir sameiningu væri í öfugri röð 3a869e8, dd4b157, 44c01b8, af13581. Ekkert afturkallað.

## Eldri lotur PR #71 · stöðumat leyst af hólmi, prófsönnun varðveitt

Eldri lýsingar á stöðu Adeje, heimild til annars frumtungumáls og mat á útgáfuhæfi gilda ekki lengur. Fyrri staðfestingar halda upphaflegu umfangi.

## PR #71 · 1. janúar 2027 · dd4b157 og 3a869e8

Á codex/local-guides. Sex flokkar, fjórir inngangar og samþykkt matarútlit óbreytt. nearby-culture.js velur endurteknar hátíðir og færir söguleg Ólympíudæmi í Saga og menning. nearby-photos.js sannreynir samhljóða mynd, heiti, stað, lýsingu og réttindi og varðveitir höfund. tools/tenerife.py, nearby-tenerife.json og nearby-discovery.js bæta 28 ferðamannaupplýsingastöðum í þjónustu. index.html vísar á uppfærðar skrár.

Prófað með lifandi Wikimedia-gögnum í Chromium 393 × 852 með python -B tests/nearby/live_relevance.py og staðbundnum Cabildo-gögnum með ONLY=Adeje python -B tests/nearby/edition_ui.py. Fyrsta opnun, opin atriði, einn lokaður Ferðafróðleikur, eitt ⓘ, endurnýjun, val á kafla, stjarna og lestur úr tímabundnu safni stóðust. Tvær hátíðir í Adeje, tvær í Kilkenny og sú þriðja með Sækja meira, tvær í Cheltenham auk árlegs hestamóts. Tvær myndir í Cheltenham. Ítartexti bókmenntahátíðar og spjald mældust bæði 346,22 CSS-pixlar. Fyrri sönnun fyrir óbreyttum flæðum gildir áfram. Sjá tests/nearby/screenshots/relevance/README.md og VEITUR.md.

Ólokið. Íslensk vélþýðing og raunpróf á iPhone. Myndir vantar fyrir hátíðir í Adeje og Kilkenny og tónlistarhátíð Cheltenham. Endurteknar hátíðir staðfesta enga dagskrá ferðadaga. Eldri opnir liðir hér að neðan gilda að öðru leyti. Engin breyting á Edge, raunferðum eða gagnagrunni. Til yfirferðar, ósameinað og óbirt. Afturköllun kóða með git revert 3a869e8 dd4b157 á vinnugrein.

## Uppgötva nágrennið · PR #71 · 44c01b8 · 1. janúar 2027

Sex aðalflokkar, fjórir inngangar. Íslenska fyrst og merkt enska til vara. Virkni í Chromium á vinnugrein codex/local-guides. Í Adeje birtist íþróttasaga frá 2012 og fróðleikur um garð við Arona. Þrír réttir og tveir drykkir urðu fjórir og tveir. Staðalistar og safn staðfest í sex flokkum. Fjögur nýsótt viðburðaúrtök með 71 færslu. Sjá VEITUR.md og tests/nearby/screenshots/automation/README.md.

Ólokið eftir flokkum
- Áhugaverðir staðir. Staðarfróðleikur í Cork og Bristol var breytilegur milli sókna. Ekki tókst að fá myndspjald í öllum endurtekningum. Í Santander vantaði þrjá sérkafla.
- Viðburðir. Endursækja viðburðaúrtök við lok gildistíma 2.–3. janúar. Engin tímasett birting. Staðbundnar hátíðir og markaðir í Adeje vantar á heimiluðum tungumálum. Europeana og DATAtourisme þarfnast lykla.
- Matur. Þriðji heimildastuddi drykkurinn fannst ekki í Adeje. Engin ályktun um sölustað.
- Útivist. Hjólaferðir og leiðsögn fundust ekki í Adeje eða Galway. Ekki fannst nothæf mynd af garðinum í prófi.
- Vefmyndavélar. Aðeins yfirfarin tenging í Bardolino. Engin staðfesting á sjálfu streymi.
- Hagnýtt. Staðfest staðalistasýn í Bolzano. Engin ný alþjóðleg þjónustuskrá.
- Sameiginlegt. Vélþýðing en→is ótiltæk í prófvafra. Openverse svaraði 403. Nýtt raunpróf á iPhone og sannprófun í birtri útgáfu bíða. Engin breyting á Edge, ferðagögnum eða lyklum. Ekki sameinað eða birt.

### Útfærsla og sönnun

nearby-culture.js síar tungumál, finnur tengt efni, sameinar brot og notar sömu spjöld í safni. nearby-photos.js víkkar P180-leit með afmörkuðum kvóta og útilokar fleiri götuheiti. nearby-discovery.js og nearby-open.js staðfæra færslur og halda heimildum í sameiginlegu ⓘ. nearby-discovery.css aðgreinir forskoðun frá opnum texta. index.html uppfærir sex útgáfuvísanir. tools/regional.py og nearby-reviewed.js lesa viðburðaskrár fyrir Bretagne, Open Data Hub, Helsinki og París. Þær innihalda opin gögn og fylgja leyfum í VEITUR.md.

- Raunsókn með python -Bu tools/regional.py í nýja möppu, hlutum endursótt sérstaklega. python -Bu tools/heritage.py og python -Bu tools/origins.py með nýrri úttaksskrá. Óbreytt efni ekki dagsett upp á nýtt.
- python -Bu tests/nearby/edition_ui.py og sérkeyrslur með ONLY fyrir breyttar sýnir. Allir sex flokkar í símahermi, 393 × 852. Raunskrár í staðalista með Edge óvirkt. python -Bu tests/nearby/regional.py --editions staðfesti dagsetningar og brottfall allra 71. Eldri hluti regional.py sem væntir staða í fróðleik er ekki notaður til staðfestingar.
- python -Bu tests/nearby/live_guides.py keyrt fyrir Adeje-events, Adeje-outdoors, Santander-sights, Galway-events, Galway-outdoors, Cork-sights, Bristol-sights og Brighton-sights. Upphaf, viðbót þegar tiltæk, endurnýjun, stjörnur og safn. Brighton 10 → 13 → 10, Galway-menning 4 → 5 → 4. Mæling með WAIT_FOR_PHOTO=1 í Brighton. Royal Pavilion 128 px mynd með 12 px hornum. Opinn texti 346,22 px yfir 346,22 px spjald, einnig í Adeje án myndar. Eldri mæling tók forskoðun með vegna ytri details. Ný mæling afmarkar opinn ítartexta.
- python -Bu tests/nearby/live_food.py Adeje og python -Bu tests/nearby/live_catalogues.py í hlutum fyrir Parma, Valencia og Galway. Enduropnun endurnýtti 3, 4 og 3 greinalestra. Prófin notuðu raunveitur með tímabundnu safni. Eldra Napólí-viðmið endurnýtt.
- Aðskilin hermipróf með python -Bu tests/nearby/guide_scope.py fyrir landstengingu og bilun og python -Bu tests/nearby/reading_actions.py guides fyrir fjóra innganga, viðbætur, opnunarval, handvirkt breytt heiti og athugasemd. Ekki talin sem veitustaðfesting.
- Birtingarmat. Til yfirferðar. Sækja nýja dagskrá ef úrtök eru útrunnin við samþykki. Bera saman skrár og vísanir í birtri útgáfu eftir heimild. Afturköllun kóðalotu með git revert 44c01b8 á vinnugrein. Engar gagnagrunnsaðgerðir.

## Staðbundinn fróðleikur · af13581 · codex/local-guides
Menning, útivist og yfirlit sækja efni í fyrirliggjandi kafla. Staðaskrár fylgja radíus staðalistans. Landskóði einn heimilar ekki hefðir. Sex lifandi próf í Chromium fyrir Adeje og Santander stóðust. Engin breyting á raungögnum eða Edge. Bíður samþykkis og raunprófs á iPhone.

Grunnur a683f87 eftir PR #70. Skjámyndir notanda sýndu Las Lajas í 10 km fróðleiksleit við 5 km stillingu, landsval í tveimur inngöngum, endurtekin tóm skilaboð og opinn texta. nearby-culture.js leiðréttir vörpun, landfræðisíu, kaflaval, birtingu og viðbætur. nearby-discovery.js og nearby-favorites.js tengja sama spjald við safn. nearby-photos.js og nearby-discovery.css annast staðfestar myndir og uppsetningu. index.html vísar á nýjar útgáfur þessara fimm skráa. GILDANDI-AKVARDANIR.txt, VEITUR.md og verkefnisskrár uppfærðar.

[Skjámyndir og heimildir](tests/nearby/screenshots/local-guides/README.md). Prófað með Chromium í 393 × 852. Engin heimild til birtingar. Síðari breyting á leit að yfirlitsmyndum var prófuð í báðum yfirlitum.
- `python -Bu tests/nearby/live_guides.py` keyrt eftir borg og flokki. Lifandi Wikimedia, tímabundið safn og staðbundin skrá Tenerife. Adeje þrjár hátíðir og ein íþróttafærsla í upphafi, Semana Santa bættist við. Santander fjórar menningarfærslur, sjö eftir viðbót. Náttúra, saga og menning birtust á báðum stöðum. Sérkaflar opnir, einn lokaður Ferðafróðleikur, eitt ⓘ, viðbætur þegar tiltækar, endurnýjun og enduropnun stóðust. Las Lajas kom ekki upp við 5 eða 10 km frá 28,12 og −16,73. Fjórar aðgreindar færslur við 11 km.
- `python -Bu tests/nearby/guide_scope.py` staðfesti Fallas í Valencia, síun í Adeje og rof í sókn. `CASES='food sights events outdoors' python -Bu tests/nearby/guide_sections.py` í hlutum og `python -Bu tests/nearby/reading_actions.py guides` stóðust. Tímabundnar stjörnur, breytt heiti og athugasemdir varðveittust. Fyrri matarpróf endurnýtt fyrir óbreytta spjaldavirkni. `node --check` á fjórum JS-skrám og `git diff --check` stóðust.
- Eftirstöðvar í úrtakinu eru markaðir og messur, hjólaferðir og leiðsagðar ferðir á báðum stöðum og Vinsælir staðir í Santander. Engin samþykkt yfirlitsmynd Adeje eða smámynd nýju sjálfvirku færslanna í þessum prófum. Myndbirting yfir Santander staðfest. Raun-iPhone og þýðingarþjónusta Edge ekki prófuð. Fyrirliggjandi gögn óbreytt.
- Birtingarmat er að breytingin sé tilbúin til yfirferðar. Eftir sérstakt samþykki þarf að bera birtar skrár og vísanir saman. Afturköllun fyrir sameiningu með `git revert af13581` á vinnugrein og leiðréttingu stöðuskráningar. Engin gagnamigrering.

## Upphafsfjöldi í Smakkaðu · 5793fe0 · codex/food-first-three
Allt að þrír réttir og þrír drykkir í upphafi og við endurnýjun. Bakarí aðeins í staðalista matar og drykkjar. Matarhefðir áfram í Ferðafróðleik. Prófað í Chromium með gögnum frá Wikimedia, staðaskrá Tenerife og einangruðu safni. Bíður samþykkis. Raun-iPhone óstaðfestur.

Birtar index.html, nearby-culture.js, nearby-discovery.js, nearby-favorites.js og sw.js samsvöruðu main 1003a28 við samanburð eftir PR #69. automatic í nearby-culture.js kallaði sérstaklega á localContext með 10 km leit og útbjó bakaríakaflann. guide_sections.py krafðist sömu birtingar í safni. Eldri stjarna endurles efni eftir auðkenni. Engin varanleg geymsla fannst á samsettum kafla í skyndiminni þjónustuferlis. HTTP hámarksaldur 600 sekúndur. Ný skráarvísun í index.html og útgáfa 3 í efnisminni. Engin hreinsun notandagagna. Skyndiminni í síma notanda var ekki skoðað.

- nearby-culture.js, index.html, GILDANDI-AKVARDANIR.txt og þrjú próf undir tests/nearby ásamt screenshots/first-three. Skráning í CODEX-STADA.md, VEITUR.md, VERKEFNISSKRA.txt og VERKEFNALISTI.txt.
- `FOOD_SHOTS=/tmp/three python -Bu tests/nearby/live_food.py` í aðskildum borgarkeyrslum. Adeje 3+2, svo 4+2, endurnýjun 3+2 og viðbót 4+2. Palermo 2+2 í lokaúrtaki, engin viðbót við sérkafla. Í fyrri sókn breyttist fjöldi rétta úr þremur í tvo. Prófið ber nú viðbætur saman innan hvers lesturs. Ciarduna án myndar og Marsala wine með hafnaðri mynd birtust bæði. Eitt ⓘ, vistun og enduropnun. `FOOD_OUTAGE=1 python -Bu tests/nearby/live_food.py Adeje` staðfesti skýringu við rof.
- `CASES='food naples rome' python -Bu tests/nearby/guide_sections.py` og viðbótarpróf á endurnýjun í safni fyrir Adeje stóðust. Báðar bakarísstjörnurnar varðveittar. `python -Bu tests/nearby/naples-food.py` staðfesti 3+3 og 4+3 á fyrirliggjandi Napólí-efni. Símaútlit 320, 393 og 852 px við 100% og 150%. Eldri myndmæling leiðrétt fyrir samþykktu hæðarhámarki og skilalínu. CSS óbreytt. `node --check nearby-culture.js` og `git diff --check` stóðust.
- Birtingarmat er afmörkuð breyting á tveimur keyrsluskrám án Edge eða gagnabreytinga. Eftir samþykki þarf að staðfesta nýja vísun og birtar skrár. Afturköllun með `git revert 5793fe0` og uppfærðri stöðuskrá.

## PR #69 · Forsíðumynd og báðir fellihnappar · d7c9a27
„Hvar fæst þetta?“ er alltaf sýnilegt á rétta- og drykkjarspjöldum, líka í safni. Engin staðfest matseðilsheimild í sjálfvirkum svörum fyrir Adeje og Palermo. Forsíðumynd sjálfvirkt úr sömu heimildum, myndir í samræmdum römmum með upprunalegum hlutföllum. Ósameinað og óbirt.

Viðbót við 6c004af. Ný fyrirmæli um hnappinn ganga framar eldri niðurstöðu hér fyrir neðan. nearby-culture.js samnýtir forsíðu og fellikafla. nearby-photos.js velur úr allt að þremur sóttum færslum með sömu réttinda- og myndefnisskoðun, skyndiminni og aðgerð við afturköllun sóknar. nearby-discovery.css miðjar heilar myndir í jöfnum römmum og skilur eftir bil fyrir háar myndir í safni. index.html vísar á uppfærðar skrár.

- Chromium með lifandi Wikimedia, `FOOD_SHOTS=/tmp/compare python -Bu tests/nearby/live_food.py` í aðskildum keyrslum fyrir Adeje, Palermo og Napólí. Samanburður við samþykkt Napólí-efni í 393 × 852. [Forsíður](tests/nearby/screenshots/shared-food/cover.png) og [opinn sölustaðakafli](tests/nearby/screenshots/shared-food/availability.png). Puchero á forsíðu Adeje, jtoledo, CC BY-SA 2.0. Ein heimild þótt sama mynd sé einnig smámynd. Báðir hnappar opnast undir mynd í fullri breidd. Prófað með og án mynda, viðbót, endurnýjun og safn í minni.
- `CONTEXT_CARDS=1 python -Bu tests/nearby/naples-food.py` og `CASES='naples food' python -Bu tests/nearby/guide_sections.py` stóðust. Endurmæling eftir skjásnúning bíður tveggja teikniramma. `node --check` á breyttum JS-skrám og `git diff --check` stóðust.
- Raun-iPhone óstaðfestur. Heimildir og framboð mynda geta breyst. Næst yfirferð notanda. Afturköllun þessarar viðbótar með `git revert d7c9a27` og uppfærslu skráningar. Raungögn og Edge óbreytt.

## Sameiginleg Napólí-spjöld · e6d39c0 · codex/shared-food-cards
Sjálfvirkir réttir og drykkir nota sama spjald í fyrstu sókn, viðbót, endurnýjun og safni. Samanburður Adeje og Napólí í 393 × 852 með lokaðan og opinn ítartexta í tests/nearby/screenshots/shared-food. Raun-iPhone óstaðfestur. Ósameinað og óbirt.

Grunnur d4cbd80 eftir #68. Í nearby-culture.js fóru sóttar færslur í specialtyCard eða renderFoodExample og safnið notaði almennt spjald. Nú deila þær renderFoodItem, foodFrame, stærðarmælingu og felliköflum með Napólí. nearby-discovery.css losnar við sérreglur. nearby-photos.js setur staðfestar myndir í sama ramma. nearby-favorites.js endurnotar birtinguna og index.html vísar á uppfærðar skrár. Eldri vistun notar tiltækan texta. Engin endurskrifun geymdra gagna, breyting á Edge eða breyting á leitarskilyrðum.

- `FOOD_SHOTS=/tmp/compare python -Bu tests/nearby/live_food.py` keyrt fyrir Napólí, Adeje og Palermo með Chromium í aðskildum keyrslum og samanburðarmyndir endurgerðar með paired_screenshots úr sömu tökum. Skrár bornar saman með cmp. Sjá [lokað](tests/nearby/screenshots/shared-food/closed.png) og [opið](tests/nearby/screenshots/shared-food/open.png). Báðar sýnir óskalaðar. Sama myndrammamál, 12 px horn, myndhlutföll varðveitt, stjarna efst til hægri. Ítartexti mældur undir mynd og upphafstexta, allt að 5 px vikmörk á breidd. Fyrri mæling bar saman skjáhnit fyrir og eftir skrun. Endanlegt próf mælir stöðu efnis í sama ramma.
- [Adeje](tests/nearby/screenshots/shared-food/Adeje.json) og [Palermo](tests/nearby/screenshots/shared-food/Palermo.json) með lifandi Wikimedia, útgáfum og myndleyfum. Engin sjálfvirk matseðilsgögn í þessum svörum. „Hvar fæst þetta?“ birtist áfram við yfirfarna sölustaði Napólí. Heimildaútdráttur undir „Saga og uppruni“ getur verið almenn lýsing á viðkomandi rétti eða drykk. Engin viðbótarsaga samin.
- Viðbót, endurnýjun, opnunarval, eitt ⓘ, myndir og texti í safni með stjörnum í minni, lárétt 852 × 393 og 150% letur lóðrétt stóðust. Palermo sýndi Ciarduna án myndar og Marsala wine með mynd sem féll á síu. Enginn tómur dálkur.
- `CASES=naples python -Bu tests/nearby/guide_sections.py` og `CONTEXT_CARDS=1 python -Bu tests/nearby/naples-food.py` stóðust í einangruðum prófum, þar á meðal eldri sjálfvirka leiðin. `node --check` á þremur JS-skrám og `git diff --check` stóðust.
- Næst yfirferð notanda. Afturköllun á vinnugrein með `git revert e6d39c0` og uppfærsla stöðuskráa. Engin gagnabreyting nauðsynleg.

## PR #68 · Sameiginlegar myndheimildir eftir cbf4874
nearby-photos.js og útgáfuvísun í index.html. Höfundur, leyfi og frumslóð fylgja heiti færslu undir sameiginlegu ⓘ. Sýnileg lína aðeins við skýra staðsetningarkröfu í enskum Commons-lýsigögnum. Orðalag kröfunnar fylgir undir ⓘ. Engin slík krafa fannst fyrir myndirnar sjö. Óbreytt sjálfvirk sókn og CSS.

- `python -Bu tests/nearby/live_food.py` í Chromium með Wikimedia stóðst fyrir Adeje og Palermo. Fyrsta sókn, Sækja meira, endurnýjun og safn. Sjá tests/nearby/screenshots/live-food.
- `PHOTO_SOURCES=1 python -Bu tests/nearby/naples-food.py` og afmarkaður myndmerkingarhluti favorites-browser.py með tilbúnum gögnum stóðust. Bein krafa um merkingu við mynd skráð, almenn aukaskilyrði undir ⓘ. Eldra hæðarpróf leiðrétt eftir samanburð við cbf4874. Rammi 80–120 px, mynd heldur hlutföllum. Mælingar óbreyttar við 320 og 393 px.
- `node --check nearby-photos.js` og `git diff --check` stóðust. Fyrri próf óbreyttra atriða gilda áfram. Afturköllun með git revert á heimildabreytingunni.
- Ólokið í Palermo — Ciarduna án myndar, Crocetta di Caltanissetta og Marsala wine féllu á myndsíu. Raun-iPhone óstaðfestur. Bíður yfirferðar, ósameinað og óbirt.

## Sjálfvirk öflun rétta og drykkja · codex/automatic-specialties · 8d4ec5d
Raunpróf í Chromium með Wikimedia fyrir Adeje og Palermo. Eftir eina notkun „Sækja meira“ birtust fimm nafngreindar færslur fyrir hvorn stað. Sjö myndir af tíu. Þrjár textafærslur án myndar á Sikiley. Svæðismerking fylgir efni. Almenn myndþekja og raun-iPhone áfram opin. Sameining og birting bíða samþykkis.

Grunnur 7561efc með samþykktu útliti #67. Fyrri leið í nearby-culture.js krafðist matarhlekkja í borgar- eða landslýsingu, íslenskrar greinar og texta um framreiðslu. Adeje-greinin hafði engan matarkafla. Nú leitar regionalFood sjálfstætt, foodLead síar og specialtyCard birtir. nearby-photos.js sannreynir viðfang og myndréttindi sérstaklega. Stílar í nearby-discovery.css, heimildir safns í nearby-favorites.js og útgáfuvísanir í index.html.

- `python -Bu tests/nearby/live_food.py` í Chromium. Aðeins staðarheiti, hnit og landskóði sem inntak. Wikimedia-svör í beinni. Staðalisti utan prófs, stjörnur í vinnsluminni. Sjá tests/nearby/screenshots/live-food fyrir úttak úr viðmóti, nákvæmar fyrirspurnir, útgáfur, myndhöfunda og leyfistengla. Engin handvalin gögn notuð sem inntak í matarleit.
- Adeje → Santa Cruz de Tenerife Province → Kanaríeyjar. Frangollo og Ron miel. Fyrsta viðbót gaf Conejo en salmorejo, Puchero og Barraquito. Fimm myndir. Fyrsta mynd Ron miel vísaði á annað Q-númer í P180. Frjáls greinamynd stóðst.
- Palermo → Metropolitan City of Palermo → Sikiley. Biscotti regina og Limoncello. Viðbót gaf Ciarduna án myndatilvísunar, Crocetta di Caltanissetta án staðfestrar myndtengingar og Marsala wine án samþykktrar myndar. Commons merkti síðastnefndu myndina Public domain án LicenseUrl. Engin rýmkun á leyfalista.
- Báðir undirflokkar opnir, einn lokaður Ferðafróðleikur og eitt ⓘ. „Sækja meira“ forgangsraðar réttum og drykkjum. Endurnýjun sótti aftur og hélt stjörnu og lokun notanda. Fyrsta spjaldið birtist með mynd og heimildum í safni. 393 × 852 skjámyndir, breiddarathugun 852 × 393 og 150% letur lóðrétt.
- `FOOD_OUTAGE=1 python -Bu tests/nearby/live_food.py Adeje` rauf leitarbeiðnir í vafra og staðfesti villuskilaboð í báðum köflum. `CASES=naples python -Bu tests/nearby/guide_sections.py` staðfesti eldra viðmið sérstaklega í einangruðu prófi. `node --check` á breyttum JS-skrám og `git diff --check` stóðust.
- Takmarkanir eru breytileg röðun, enskir útdrættir og takmörkuð svæðisdýpt. Borgarleit Adeje var tóm eftir síun, svæðisleit skilaði efni. Ekki staðfest á raun-iPhone. Næst yfirferð notanda. Afturköllun með `git revert 8d4ec5d` á vinnugrein og uppfærslu stöðuskráa. Gagnageymsla, bókanir og Edge óbreytt.

## PR #67 · UI-HEIMILDIR-I-01 · 85f7939
Eitt sameiginlegt ⓘ fyrir ofan fyrsta spjald í hverri sýn. Heimildir færslna og mynda fylgja heitum í sex flokkum, fjórum fróðleiksinngöngum og safni. Sýnilegar skyldumerkingar haldast. Ósameinað og óbirt. Myndvöntun í Adeje áfram ólokin og nýtt raunpróf á iPhone óstaðfest.

Á codex/guide-layout eftir ce6639f. Uppfærð regla í GILDANDI-AKVARDANIR.txt, AGENTS.md og CODEX-VERKEFNI.md. nearby-discovery.js safnar heimildum úr virkri sýn, nearby-culture.js og nearby-favorites.js tengja þær við færslur. Staðsetning í nearby-discovery.css og útgáfuvísanir í index.html. Sjá tests/nearby/screenshots/guide-layout. Engin breyting á Edge, gagnageymslu, bókunum eða raunferðum.

Afmörkuð staðbundin Chromium-próf í tests/nearby stóðust með prófunargögnum.

- `OPEN_DATA=sources python -Bu tests/nearby/favorites-browser.py` prófaði sex flokka og safn, snertiflöt, staðsetningu, fókus, lokun, þrjár skjástærðir og 100/150% letur.
- `python -Bu tests/nearby/guide_sections.py` prófaði meðal annars átta myndheimildir í Napólí, matseðla og nöfn í Adeje. `CASES='naples food'` staðfesti að sami hnappur færist aftur við lokun og enduropnun.
- `python -Bu tests/nearby/reading_actions.py guides` staðfesti einn hnapp og nýja heimild án eldri útgáfu eftir endurnýjun í fjórum inngöngum og safni.
- `python -Bu tests/nearby/naples-food.py` með `CONTEXT_CARDS=1` og sér með `PHOTO_SOURCES=1` staðfesti spjöld, tengla og myndleyfi. Eldri prófvísun í pr48-cities.py uppfærð án endurkeyrslu allrar borgaröðarinnar.
- `node --check` á þremur breyttum JS-skrám og `git diff --check` stóðust. Fyrri staðfestingar óbreyttra atriða gilda áfram.

Næst bíður yfirferðar notanda. Afturköllun þessarar breytingar á vinnugrein með `git revert 85f7939`. Uppfæra stöðuskrár um leið. Hvorki þarf að flytja gögn né breyta Edge.

## PR #67 · skjámyndayfirferð · 0bafec3
Sex aðalflokkar, fjórir inngangar, opnir sérkaflar og einn lokaður Ferðafróðleikur. Leiðrétt brottfall sérkafla þegar eingöngu viðbótarheimildir svara. Almennur texti helst undir yfirlitshnappi við endurnýjun. Ósameinað og óbirt. Nýtt raun-iPhone-próf óstaðfest og myndvöntun áfram opin.

Viðbót við 8d57878. Í nearby-culture.js sleppti load sérköflum ef einungis ferðahandbók eða viðbótargögn bárust. Fyrra próf athugaði opnun án þess að telja kaflana. Almennar málsgreinar gátu farið í sérkafla út frá stöku orði. Nú gilda efnisheiti um þá flokkun. Staðbundið breytuheiti skyggði á myndafall í hlutaprófílum. Leiðrétt og innfelldar myndir hlaðnar strax. Útgáfuvísun í index.html uppfærð.

- `python -B tests/nearby/reading_actions.py guides` stóðst með viðbótarathugunum á kaflafjölda, röð, opnunarvali og textastaðsetningu í fjórum flokkum. Hermd ný heimildasvör, endurnýjun og Sækja meira. Engin ný tímastýrð sókn.
- `CASES='naples sights events outdoors' python -B tests/nearby/guide_sections.py` og `CASES='naples rome' python -B tests/nearby/guide_sections.py` stóðust. Napólí-skjámyndir fjórar voru eins bæti fyrir bæti eftir fulla myndhleðslu. Ný yfirlitsmynd categories.png. Fyrri Adeje-, þjónustu-, myndavéla- og safnpróf endurnýtt. Chromium með hermdum símasniðum.
- Afturköllun viðbótar með `git revert 0bafec3` á vinnugrein, síðan 8d57878 ef afturkalla á fyrstu breytinguna líka. Engin gagnabreyting.

## Uppgötva · fjórir inngangar · til yfirferðar

Grunnur 5c7b9a0 (#66), breyting 8d57878 á codex/guide-layout. Ný fyrirmæli og afhending 158 í GILDANDI-AKVARDANIR.txt gilda um fjóra innganga. Skráning fimm innganga neðar lýsir fyrri útgáfu.

- nearby-culture.js setti áður almenna undirliði utan við sérstakan yfirlitshnapp og gat flutt almenna málsgrein um mat inn í sérkafla eftir orðaleit. Nú er einn lokaður hnappur með fána og heiti. Undir honum eru m.a. almennur Wikivoyage-texti, bakarí og aðgreindar UNESCO-hefðir. Hagnýtur staðalisti er áfram í aðalflokki sínum. Samgöngur og annað almennt hagnýtt efni fylgja kynningu áfangastaðar. Eldri vistaðir lyklar haldast lesanlegir.
- nearby-discovery.js og nearby-culture.js staðsetja sýn við opnun. Gagnasvör skruna ekki. nearby-discovery.css leiðréttir horn og myndrými. nearby-favorites.js endurnýtir matarspjald með vistuðu heiti og lýsingu, sögu, framboði og sameiginlegu ⓘ. index.html vísar á fjórar breyttar útgáfur.
- Breytt flæði stóðst í Chromium með einangruðum gögnum. `python -B tests/nearby/guide_sections.py` prófaði sex aðalflokka, fjóra innganga, Napólí og Adeje, síðbúna hleðslu, stjörnur, staðsetningu texta, ⓘ, myndhorn og fulla breidd í leit og safni. Skjámyndir við 393×852 í tests/nearby/screenshots/guide-layout. Einnig mælingar við 852×393. Wikivoyage-svör og vistun hermd. Napólí-myndir og Cabildo- og UNESCO-útdrættir úr verkefninu.
- `CONTEXT_CARDS=1 python -B tests/nearby/naples-food.py` staðfesti samgöngutengla og spjöld í leit og safni við sex samsetningar breiddar og leturs. `python -B tests/nearby/reading_actions.py guides` staðfesti endurnýjun, viðbætur og varðveislu breytts heitis og athugasemdar í fjórum inngöngum. `node tests/nearby/quality-guards.cjs`, setningafræði breyttra JS-skráa og `git diff --check` í lagi.
- Fyrri prófsönnun um óbreytt flæði stendur. Þrjár eldri Adeje-skjámyndir úr samtalinu voru tiltækar. Ný staðfesting á raun-iPhone/iPad bíður og myndvöntun er áfram ólokin. Engar nýjar veitur, breytingar á Edge eða skrif í raunferðagögn og bókanir. Birting bíður sérstaks samþykkis. Afturköllun kóða á vinnugrein með `git revert 8d57878`. Engin breyting á gagnasniði.

## Fróðleikur í fimm inngöngum og Geymt til seinna

Vinnugrein `codex/content-quality`, staðbundin breyting 710080a. Fyrri grein 928efe5 færð áfram að grunni a4c4775 sem inniheldur afhendingarskráningu #64 og #65. Engri breytingu skilað á aðalgrein eða Pages.

### Kröfur og útfærsla

Ný fyrirmæli um opnun innri kafla, HUG-03/04 og UI-HEIMILDIR-I-01. Fyrri ákvarðanir og staðfestingar haldast að öðru leyti. Í nearby-culture.js stýrði röð áður opnun. Viðbætur opnuðu lokaða kafla og Ferðafróðleikur gat opnast sjálfkrafa. Nú hafa sérkaflar opna upphafsstöðu, Ferðafróðleikur lokaða. Val fylgir sömu opnun við endurnýjun og fleiri niðurstöður. Ytri hnappar og innri spjaldupplýsingar halda eigin reglum.

| Inngangur | Aðgreining |
| --- | --- |
| Upplifðu áfangastaðinn | Náttúra, hjól, leiðsögn og einstakir útivistarstaðir |
| Smakkaðu áfangastaðinn | Réttir, drykkir, matarhefðir, upprunaheiti og matarstaðir. Framboð tiltekins réttar þarf sjálfstæða staðfestingu |
| Upplifðu menninguna | Viðburðir, markaðir, staðir og hefðir |
| Kynntu þér áfangastaðinn | Saga, staðir, heimsminjar og hefðir |
| Hagnýtur ferðafróðleikur | Samgöngur, þjónusta og önnur hagnýt efni eftir heimildum |

Sama efnisval ferðahandbókar í safni og leit. Vistuð handbók endurles heimildir sínar. Sérstakir stjörnumerktir staðir og réttir eiga áfram sínar eigin færslur. Flokkun ensks texta notar kafla, nafn og orðasambönd og er ekki tæmandi. Óljósar almennar málsgreinar geta áfram lent í yfirliti.

nearby-discovery.js setur staði í eigin spjöld. Cabildo-skýringar gátu tapast þegar spjald beið annarra gagna utan skjalsins. Nú má fylla það á meðan beðið er. nearby-discovery.css tryggir pláss fyrir stjörnu og línuskiptingu. index.html vísar á nýjar útgáfur þessara þriggja skráa.

### Adeje og myndir

Þrjár skjámyndir frá notanda sýna lokaðan ytri inngang, opinn réttakafla með almennum skortstexta, lokaðan drykkjakafla og opinn Ferðafróðleik þar sem tvö bakarí og UNESCO-texti renna saman. Landsmerkingin var þegar til staðar. Myndirnar sýna eldri birtingu á Pages. Þær staðfesta ekki nýja vinnugrein á síma.

- Panaderia Pasteleria Arca de Noe og Horno de Pan eru tvær sjálfstæðar Cabildo-færslur í nearby-tenerife.json með tegundinni panaderia pasteleria. Þær fara í „Bakarí og aðrir matarstaðir“. Hvorug staðfestir dæmigerðan rétt eða framboð hans.
- Mediterranean diet, UNESCO 00884 frá 2013 í nearby-heritage.json, fer í „Matarhefðir“. Land (ES) og óstaðfest staðartenging eru sýnileg.
- Engin þessara þriggja færslna hefur myndtilvísun eða leyfisgögn fyrir mynd. localContext í nearby-discovery.js og heritageText í nearby-culture.js senda þær ekki í myndasókn. Fyrir þessi atriði verður því hvorki höfnun myndar né fall í birtingu samþykktrar myndar í þessu flæði. Engin götu- eða yfirlitsmynd sett í staðinn. Eldri staðfesting í GAEDAPROF.md frá #64 sýnir einnig að enska Wikivoyage-tengingu vantaði fyrir Q353618.
- Óháð þessum skjámyndum var fastagildið null sent í myndasætið fyrir hluta matarprófíla. Nú er sama leyfisathugun notuð og í renderFood. Núverandi hlutaprófílar hafa engar slíkar myndir. savedFoodPicture fjarlægir ramma ef mynd opnast ekki.

### Próf og endurnýting

Öll neðangreind ný próf stóðust. Vafrapróf voru í Chromium með hermdum skjástærðum.

- `python -B tests/nearby/guide_sections.py` prófar Adeje í öllum fimm flokkum, leit, vistun, safn, endurnýjun og viðbætur þar sem tiltækar. Prófið ber saman bæði nöfnin, aðgreind spjöld, UNESCO-heiti, ártal og auðkenni, skortstexta, myndaramma og upphafsstöðu ytri hnapps. Staðbundin gögn, hermd auðkenning og vistun. Prófunarmiðja fyrir mat er 28,12° N og 16,73° V til að fá sömu bakarí í sömu röð. 393×852 og 852×393 við 100 og 150%, 320×568 við 150%.
- `python -B tests/nearby/reading_actions.py` prófar viðbætur án nýrrar sóknar, endurnýjun, varðveislu athugasemdar og breytts heitis, heimildir, kvótavörn og síðbúinn Wikipedia-texta. Óbreytt próf.
- `python -B tests/nearby/naples-food.py` prófar sjö matarspjöld, myndhlutföll, opna texta og safn. `CONTEXT_CARDS=1 python -B tests/nearby/naples-food.py` prófar einnig stutt og löng spjöld með og án mynda í sex stærðum í leit og safni, stjörnur og ⓘ. context_cards.py miðar nú við opna sérkafla og gildandi myndareglu #64 um yfirlit eingöngu í kynningu.
- `node tests/nearby/quality-guards.cjs`, `python -B tests/nearby/quality_refresh.py`, `node --check nearby-culture.js`, `node --check nearby-discovery.js` og `git diff --check`. Viðbót í quality-guards.cjs fyrir rétt, drykk, matarhefð, bakarí og almenna umfjöllun.
- Eldri 25 endurspilanir í GAEDAPROF.md og fyrri raunveitusvör eru fyrri sönnun. Engin ný veiturannsókn, raunferðaskrif eða gagnabreyting. Sérstök upprunaleg afhending Vinnsluspjalls 6 fannst ekki, sjá CODEX-AFHENDING.md.

### Birtingarmat og afturköllun

Halda í yfirferð. Fyrir birtingu þarf sérstakt samþykki. Eftir stendur að staðfesta nýju útgáfuna á iPhone/iPad og á Pages eftir samþykki. Eftir heimila birtingu þarf að staðfesta index.html og útgáfuslóðir skráanna þriggja. Opnir flipar þurfa endurhleðslu. Til að afturkalla allan pakkann á óbreyttum greinarenda má keyra `git revert --no-edit a4c4775..HEAD`. Þetta tekur til þriggja færslna í pakkanum, þar með talið skjámyndaprófs og skráningar. Engin þörf er á gagnaflutningi eða hreinsun geymslu.

## 30.12.2026 · PR #64 sameinað · Pages í bið · b7de42d

[PR #64](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/pull/64) sameinað kl. 17:42:45 UTC. Grunnur fa44416, kóði 9722819. Í 928efe5 breyttust aðeins CODEX-STADA.md, VERKEFNALISTI.txt og GAEDAPROF.md. Engar óyfirfarnar viðbætur. Sameining b7de42d1aa63b08d32d4975e18968215a7c47831 og samþykkt 928efe5ea909721d94e9fa913c1241355cf93547 hafa sama skráatré.

[Þriðja tilraun](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52805136130/attempts/3) hófst kl. 20:31:51 UTC á óbreyttu b7de42d eftir rúmlega 100 mínútna bið í annarri tilraun. Kl. 20:35 UTC var build 163551683856 enn í bið eftir ubuntu-latest, án úthlutaðrar vélar, skrefa, villuskýrslu eða samþykkisbeiðni. [Tilkynning GitHub](https://stspg.io/8nth7qgx66br) fjallar um eigin keyrsluvélar notenda og stærri vélar. Tengsl við þessa bið eru óstaðfest.

Appslóð og index.html staðfest aftur kl. 20:35 UTC. Bæði svör voru eins og fa44416 með átta eldri tilvísunum. nearby-origins.json?v=2 skilaði HTTP 404. Birting #64 óstaðfest.

[Pages-keyrsla 52805136130, tilraun 2](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52805136130/attempts/2). Fyrri tilraun beið í rúma klukkustund án keyrsluvélar. Beiðni um nýja Pages-byggingu fékk HTTP 403 (Resource not accessible by integration). GitHub Actions samþykkti endurræsingu á sama b7de42d kl. 18:48:27 UTC eftir að fyrri bið var stöðvuð. Engin ný sameining eða breyting á kóða.

Kl. 18:52 UTC beið [build 163491825803](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52805136130/job/163491825803) enn eftir ubuntu-latest. GitHub skilaði queued, runner_name=null, engum keyrðum skrefum, engri villuskýringu og engri samþykkisbeiðni. Ástæða þess að vél fæst ekki er ótilgreind.

Appslóð og index.html skiluðu HTTP 200, bæti fyrir bæti eins og fa44416. Allar átta tilvísanir fylgdu þeirri útgáfu. Sex af átta þurfa að breytast fyrir #64. nearby-origins.json?v=2 skilaði HTTP 404. Eftir dreifingu þarf að staðfesta 28 skrár á 29 slóðum, þ.m.t. eftirfarandi væntanlegar tilvísanir.

- `nearby-discovery.css?v=187.2.1.1.1.1.1.1.1.1`
- `nearby-photos.js?v=175.1.2.1.1.1.1.1.1.1.1.1.1.1.2.1`
- `nearby-food-data.js?v=170`
- `nearby-culture.js?v=177.4.1.1.1.1.1.1.1.1.1.1.1.1.2.1.2.1`
- `nearby-reviewed.js?v=15.2.2.1.1.1.2.1.2.1.1`
- `nearby-open.js?v=1.1.2.2.1`
- `nearby-favorites.js?v=6.6.1.1.1.1.1.1.1.1.1.1.2`
- `nearby-discovery.js?v=159.23.1.10.1.1.2.1.1.1.1.1.1.1.1.1.1.1.1.1.2.1.1.1.1.1.2.2.1`

Dagskrár Bretagne og Hub með v=20261230.2 gilda til og með 31.12.2026. Áður en þær verða aftur virkar eftir þann dag þarf ný gögn og yfirferð. Engar tímasettar keyrslur virkjaðar. Engin Edge-, lykla- eða gagnagrunnsaðgerð. Stjörnur, athugasemdir, handvirkar breytingar og raunferðir ósnertar. Fyrri próf endurnýtt. Ný raun-iPhone-staðfesting ólokin. Fyrri staðfestingar og opin verk haldast. Fyrri birtingarskrá fyrir #61 er í PR #63. Afturköllun samkvæmt GAEDAPROF.md með framenda úr fa44416.

## 30.12.2026 · PR #64 · Endurnýjun og meira efni · 9722819

Endurnýja fróðleik og Sækja meira í fimm fróðleiksflokkum og vistuðum ferðafróðleik. Endurnýja leit í sex flokkum. Einangruð viðbótarpróf stóðust. Skrár, próf og afturköllun í GAEDAPROF.md. Bíður samþykkis. Engin birting eða ný raun-iPhone-staðfesting.

## 30.12.2026 · Gæðasíun og upprunaskrá · 92bd512

Grunnur fa44416 staðfestur við Pages. Breytt index.html, nearby-culture.js, nearby-discovery.js, nearby-open.js, nearby-photos.js, nearby-origins.json, tools og tests/nearby. [Mælingar, skipanir, fyrirvarar og afturköllun](GAEDAPROF.md). 25 endurspilanir í Chromium. Engin dreifing eða notandastaðfesting.

## 30.12.2026 · PR #61 · 96f50d8 · Tilbúið til samþykkis til og með 31.12.2026

[Sjá endanlegan pakka, réttindi, próf, birtingu og afturköllun](SJALFVIRKT-EFNI.md#birtingarmat-pr-61--30122026). Endurnýjuð dagskrá, 20 + 11. Breytt nearby-bretagne-events.json, nearby-reviewed.js, nearby-culture.js og index.html. Hub-skráin endurbyggð og óbreytt. tests/nearby/release61.py stóðst. Eftir gildistíma þarf nýja sókn og yfirferð. Áfram óbirt. Eldri staðfestingar standa, þar á meðal birtingarskrá #59 í PR #60.

## 30.12.2026 · Sjálfvirkur fróðleikur · 2c36fc6 · Til yfirferðar

Grunnur c4fa994 og rannsóknarminni PR #51. index.html, nearby-culture, nearby-discovery, nearby-open, nearby-reviewed og nearby-favorites tengja saman fimm innganga. Nýjar skrár fyrir UNESCO, OpenAgenda, Open Data Hub og Waymarked Trails. Verkfæri í tools og próf í tests/nearby. [Skipanir, birtingarmat og afturköllun](SJALFVIRKT-EFNI.md), [staða hverrar veitu](VEITUR.md).

Chromium 15/15 á þremur nýjum stöðum, myndaleyfispróf, fjögur villutilvik og fjögur svæðispróf í safni. Raungögn endurspiluð með einangraðri ferð. Óstaðfest á raun-iPhone. Sjá lokamat 96f50d8 að ofan. Engin breyting á framleiðslu eða fyrri staðfestingum.

## 30.12.2026 · UI-HEIMILDIR-I-01 · dd39f6d · Vinnugrein

**Afmörkuð staðfesting notanda á raun-iPhone, birt 4b928e4.** Sameiginlegt ⓘ er fyrir ofan listann og mynd Vesúvíusar teygist ekki. Staðfestingin nær ekki til alls útlits eða kortaflæðis. Notandi lýsti sérkafla með „Own work“ og skráartitli og dökkbláum tenglum við Astroni og í heimildaglugga. Nýju myndskrárnar voru ekki aðgengilegar í þessari lotu. Ekki er fullyrt hvaða Commons-skrá eða leyfi sást á símanum.

**Frávik og breyting.** Í 4b928e4 gat staðlað CC-leyfi fallið utan sérreglu fyrir ákveðna flokka og yfirlitsmynd fékk engan sameiginlegan glugga. nearby-photos.js notar nú sama heimildaferli í öllum sex flokkum óháð tegund spjalds. nearby-culture.js tengir yfirlitsmyndir, líka matarfróðleik, við sömu gerð glugga. Myndhöfundur, frumslóð, titill, leyfistengill, smámyndamerking og viðbótarupplýsingar varðveitast. Enginn aukafellikafli í appinu. nearby-discovery.css notar --blue (#67aaff í dökku þema) og undirstrikun á venjulegum tenglum í spjöldum og gluggum. index.html uppfærir þessar þrjár útgáfuvísanir. Leiðartexti, varúðarmerkingar, vistunarsnið og gögn óbreytt.

**Próf með einangruðum gögnum í Chromium.** Skipanir miðast við tests/nearby.
- CONTEXT_CARDS=1 python -Bu naples-food.py með context_cards.py. Raunverulegur lesari Commons-lýsigagna með tilbúnum CC BY-SA 3.0 svörum. Yfirlit, Vesúvíus, undirlistar, fróðleikur og enduropnun í safni. Enginn sérkafli, „Own work“ og skráartitill í ⓘ. Skoðað við 393 × 852, 852 × 393 og 320 × 568, 100% og 150%.
- PHOTO_SOURCES=1 python -Bu naples-food.py með photo_sources.py. Yfirlit matar, lokun og fókus, tíu CC-samsetningar, sérfyrirmæli og höfnun takmarkaðrar myndar.
- OPEN_DATA=astroni python -Bu favorites-browser.py með astroni_links.py. Astroni úr nearby-wmt.json, leit og enduropnun úr safni. Reiknaður litur tengla rgb(103, 170, 255) á spjaldi og í glugga. Viðvörun um óstaðfest upphaf og færð sýnileg á báðum stöðum.
- Afmarkaður myndahluti favorites-browser.py stóðst með hermdum Commons-svörum, einnig við sérkröfu um nafngift, óljósa skilmála, síun safns og óstutt landbundið leyfi. node --check á báðum breyttum JS-skrám og git diff --check stóðust. Engin ný raunveitu-, korta- eða raun-iPhone-staðfesting á vinnugrein.

**Staða.** Engin sameining eða birting. Fyrri staðfestingar og ólokin verk haldast. Sjá leyfisstoð í VEITUR.md. Aðeins eftir samþykki má birta breyttu framendaskrárnar saman. Afturköllun er fyrri framendi 4b928e4.

## 30.12.2026 · PR #57 birt á GitHub Pages

[PR #57](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/pull/57) sameinað eftir samþykki. Grunnur fb8a5c0, kóði 17a57ec, einungis CODEX-STADA.md og VERKEFNALISTI.txt bættust við í 0b928b9. Engar síðari breytingar. Sameining 4b928e46ea7e3e133348be66cf8519e5b967eb51 hefur nákvæmlega sama skráatré og 0b928b99037e5ccf600228a59d38ceb679a41947. [Pages-keyrsla 52645666558](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52645666558) tókst. Pages skráði built kl. 00:26:50 UTC.

**Staðfest eftir birtingu.** [Appið](https://2dwfcgfh48-droid.github.io/-ferdakerfid-mitt/), index.html, sw.js, átta útgáfumerktar tilvísanir úr index.html og allar fimm gagnaskrár úr nearby-open.js skiluðu HTTP 200. Allar 15 skrár á 16 slóðum báru nákvæmlega saman við 0b928b9. JSON lesið án villu.

- `nearby-discovery.css?v=187.2.1.1.1.1.1.1`
- `nearby-photos.js?v=175.1.2.1.1.1.1.1.1.1.1.1.1`
- `nearby-food-data.js?v=170`
- `nearby-culture.js?v=177.4.1.1.1.1.1.1.1.1.1.1.1`
- `nearby-reviewed.js?v=15.2.2.1.1.1.2.1`
- `nearby-open.js?v=1.1`
- `nearby-favorites.js?v=6.6.1.1.1.1.1.1.1.1.1.1`
- `nearby-discovery.js?v=159.23.1.10.1.1.2.1.1.1.1.1.1.1.1.1.1.1.1.1.2.1.1.1.1.1`
- `nearby-roma.json?v=1`
- `nearby-napoli.json?v=1`
- `nearby-wmt.json?v=1`
- `nearby-odh.json?v=1`
- `nearby-madrid.json?v=1`

**Afmarkað birtingarpróf.** Chromium með sóttum framendaskrám, einangruðum vistunum og hermdum þjónustusvörum í próframma favorites-browser.py. Fyrsta síða í Napólí sýndi 20 spjöld og 20 pinna, útivist á Tenerife 5 spjöld og 5 pinna. Eitt sýnilegt ⓘ ofan við hvorn lista. Area archeologica di Carminiello ai Mannesi og Las Lajas vistuð og opnuð úr safni eftir endurhleðslu. Ekkert nýtt raunveitupróf. Eldri staðfestingar gilda áfram innan síns umfangs.

**Óstaðfest** er nýtt útlit á raun-iPhone þar til notandi skoðar birtinguna. TfL-frávikið við 320 px og fyrri ólokin verk standa. Engin breyting á raunferðum, eldri vistunum, Edge, lyklum eða aðgangsvörnum. Afturköllun ef þörf krefur er endurbirting fyrri framenda fb8a5c0 án gagnabreytinga.

## PR #57 · 30.12.2026 · UI-SPJALD-FYRIRMYND-01 og UI-HEIMILDIR-I-01 · 17a57ec

**Vinnugrein. Ekki sameinað eða birt.** Samanburður á kóða fb8a5c0 (birt) og c978a1c (fyrri staða greinar). Í báðum náði myndarammi almenns spjalds yfir alla hæðina, með skurði (cover) og vinstri inndrætti á öllu spjaldinu í nearby-discovery.css. Því stækkaði ramminn með textanum. Sama nearby-culture.js í báðum. Á c978a1c var ⓘ þegar sameiginlegt fyrir efstu leitar- og safnlista. Napólí-matur og tvískipt viðburðaspjöld höfðu þegar sérreglur fyrir opnun. Þetta er kóðasamanburður við lýst einkenni, engin ný mæling á síma notanda.

| Skoðaður flokkur | Leit og Geymt til seinna | Fróðleikur og undirlistar | Frávik og lagfæring | Prófað í Chromium |
|---|---|---|---|---|
| Afþreying og útivist | Almenn spjöld og vistaðar færslur | Náttúra og upplifanir, Náttúrustaðir við áfangastað | Hæð, mjór texti og heimildir. Sameiginleg upphafsröð og ⓘ í hvorum kafla | Leitar- og safnpróf, Vesúvíus, Villa Comunale, Parco Virgiliano og Botanical Garden of Naples |
| Áhugaverðir staðir | Staðir og safn | Vinsælir staðir, Saga og menning, Saga | Sami myndvandi. Ný röð, staðartenglar varðveittir, sama heimild aðeins einu sinni á stað | Leitar- og safnpróf, kennileiti og Saga |
| Matur og drykkur | Staðir og vistaðir réttir | Réttir, drykkir, sjálfvirkt dæmi, uppruni, sölustaðir | Samræmd upphafsröð og ⓘ. Tveir fellikaflar Napólí héldust | Leitar- og safnpróf, Napólí-matarspjöld og sjálfvirkt dæmi |
| Viðburðir og markaðir | Tveir fellikaflar í báðum sýnum | Menningarfróðleikur, hefðir og frumtexti | Mynd þegar afmörkuð. Kaflaheimildir í ⓘ, frumtextatengill við færsluna | Leitar- og safnpróf og fróðleiksspjald |
| Hagnýtt nálægt mér | Staðir og safn | Wikivoyage-tenglar | Almenn mynd lagfærð, myndlaus röð fyrir tengla | Leitar- og safnpróf og myndlaus ferðatenglaspjöld |
| Vefmyndavélar | Niðurstöður, svæðislistar og safn | Enginn sérstakur fróðleikskafli í CONFIG | Almennar heimildamyndir fylgja nýju reglunni. Sérstýringar og skyldumerkingar óbreyttar | Leitar- og safnpróf. Eldra TfL-frávik við 320 px stendur |

**Breytingar.** index.html með nýjum útgáfuvísunum, nearby-discovery.css, nearby-discovery.js (observeSources), nearby-culture.js (contextCard og appendSection) og nearby-photos.js. Inndráttur nær aðeins yfir fyrirsögn með mynd. Myndir halda hlutföllum (contain). Sameiginlegt ⓘ ofan við efni fylgir einnig síðbúnum myndum og texta. Stjörnuhnappur er sjálfstæður. Aðgerðir eins og Afrita texta og staðartenglar eru áfram við efnið. Sérstök staðbundin leyfisskilyrði haldast sýnileg.

**Prófsönnun.** Keyrt í Chromium með einangruðum gögnum og hermdum skjástærðum 393 × 852, 852 × 393 og 320 × 568 við 100% og 150% letur.

- `OPEN_DATA=sources python -Bu tests/nearby/favorites-browser.py` keyrir shared_sources.py. Sex flokkar × tvær birtingarleiðir × þrjár stærðir × tvær leturstærðir. 72 próf á ⓘ, opnun, lokun og fókus. Fjögur útlit á afritum birtra prófspjalda í hverri samsetningu (stutt og langt, með og án myndramma), alls 288. Þetta mælir útlit, ekki lifandi gagnasókn.
- `CONTEXT_CARDS=1 python -Bu tests/nearby/naples-food.py` keyrir context_cards.py. Stýrð inntök í raunveruleg birtingarföll með mynd og án, vistun og opnun úr safni. Athugað að stjarna sé efst til hægri, texti fái breiddina og mynd haldist óbreytt þegar spjaldið opnast. Staðanöfnin eru prófdæmi. Hvorki texti né myndir eru fullyrðingar um staðina.
- `python -Bu tests/nearby/naples-food.py` prófar Napólí-fyrirmyndina, báða fellikafla, langan texta, stjörnur og tengla. `python -Bu tests/nearby/culture-browser.py` skilaði PASS 90. `python -Bu tests/nearby/favorites-browser.py` staðfesti m.a. tvo viðskiptavini, ferðaskipti, enduropnun og höfundarmerkingar. Staðbundin mynd við 393 px var 124,8 × 94,3 px fyrir og eftir opnun. Fyrsta hleðsla prófs fór einu sinni yfir 4,5 sekúndur í samhliða keyrslu. Bið í prófi lengd í 15 sekúndur.
- Engin ný raunveitu- eða raun-iPhone-staðfesting. Eldri staðfestingar, gögn, opnar rannsóknir og TfL-frávikið að neðan standa óbreytt. Engin breyting á Edge, lyklum, gagnaskrám, vistunarsniði eða raunferðum.

**Næst** þarf að yfirfara nýja grein. Aðeins eftir samþykki má birta samstæðan framenda PR #57 með nearby-culture.js og öllum fimm JSON-skránum, index.html síðast eða samtímis. Sannreyna útgáfuvísanir og skrár á Pages. Afturköllun er endurbirting fb8a5c0 í heild án gagnabreytinga.

## PR #57 · 29.12.2026 · Birtingarmat · c331fac á grunni fb8a5c0

**Tilbúið til samþykkis fyrir framenda.** Engin sameining eða birting. Gögn og mælingar 1d61087 hér á eftir eiga áfram við. Breytingin færir heimildir í sameiginlegan glugga og skýrir tegundir við Las Lajas. Engir nýir staðir taldir vegna þeirrar breytingar. Engin breyting á Edge, Pages í rekstri, SQL, bókunum, raunferðum, lyklum, JWT, kvótum eða tímasetningum. Viðbótarrekstur 0 kr.

**UI-HEIMILDIR-I-01.** Eitt 22 px ⓘ á 44 × 44 px hnappi hægra megin ofan við niðurstöður þegar bakgrunnsheimildir eru tiltækar. „Heimildir og leyfi“ opnar glugga. „Loka heimildum“ og Escape skila fókus. Nöfn og tegundir greina samnefndar færslur. Fjórar færslur Cabildo heita Las Lajas. Hnit og skráðar tegundir aðgreina bílastæði, útivistarsvæði, tjaldsvæði og hjólhýsasvæði. Parque Natural de Corona Forestal er áfram á spjaldinu. Fyrri notandastaðfestingar standa óbreyttar. Engin ný notandastaðfesting eða próf á raun-iPhone.

**Breyttar skrár.** index.html og nearby-discovery.{js,css}, nearby-favorites.js, nearby-open.js og nearby-photos.js. Prófin í tests/nearby breyttust í shared_sources.py, favorites-browser.py, coverage.py, open_search.py, open-catalogues.mjs, tenerife.py, tenerife_search.py, paris_search.py, municipal-browser.py, saved-trail-browser.py, windy-browser.py og tfl-browser.py. Sjá einnig VEITUR.md og VERKEFNALISTI.txt.

**Prófsönnun.** Skipanir miðast við rót verkefnis. Vafrapróf eru í Chromium með einangruðum ferðum og stýrðum svörum. Prófanir á gögnum endurspila varðveittar skrár. Engin ný beiðni til framleiðsluveitu.

- OPEN_DATA=sources python -Bu tests/nearby/favorites-browser.py staðfesti alla sex flokka í leit og safni. 393 × 852, 852 × 393 og 320 × 568 við 100% og 150%. Samtals 72 samsetningar. Mæld hægri brún, staðsetning fyrir ofan spjald, snertiflötur, heiti, efni, yfirflæði, lokun og fókus. Fjögur aðskilin Las Lajas-spjöld í útivist.
- Sama Python-próf án umhverfisbreytu staðfesti myndir, höfundarmerkingar, stjörnur, tvo viðskiptavini og ferðaskipti. OPEN_DATA=search staðfesti tíu tilvik, heimildir eftir 429, enga mynd á prófuðum MiC-spjöldum og 5 km mælingarnar að neðan. TENERIFE=search staðfesti 185 ólíka staði, 200 efnisatriði og seinkaða tvítekningu. TENERIFE=1 og TENERIFE=areas staðfestu samsvörun og þrjú markaðssvæði. Endurhleðsla í samhliða prófum fór fyrst yfir 4,5 sekúndur. Endurkeyrsla með lengri bið í prófhugbúnaði stóðst.
- PARIS=pairs og python -Bu tests/nearby/municipal-browser.py staðfestu samsettar færslur, síur, pinna, merkimiða og villusvör. Síðarnefnda prófið með --calendar 2027-01-15 og vistuðum Parísar- og Helsinki-svörum skilaði 25 og 21 niðurstöðu. Þetta eru endurspilanir.
- node tests/nearby/open-catalogues.mjs, python -Bu tests/nearby/saved-trail-browser.py og python -Bu tests/nearby/open_map.py DIR með MapLibre 6.11.2 staðfestu m.a. að eldri leiðarpunktar verði ekki leiðsagnarmarkmið og að línan teiknist og hverfi. Ekkert lagt að jöfnu milli línu, staðfests upphafs og núverandi færðar.
- python -Bu tests/nearby/windy-browser.py staðfesti sýnilega Windy-merkingu, Skyline og Fintraffic í hermiprófi. USGS-flæðið stóðst sérstaklega með python -Bu tests/nearby/tfl-browser.py --usgs.
- **Þekkt frávik.** Óstytt tfl-browser.py stöðvast í 320 × 568 við 263 px myndbreidd í stað minnst 266 px. Sama niðurstaða í óbreyttu fb8a5c0 og PR #57. Fyrstu fjórar mælingar í sömu röð voru 343 × 281, 436 × 357, 347 × 284 og 263 × 215. Hvorki myndstærð né viðmið var breytt. Frávikið er óháð staðsetningu heimildahnappsins. Fullt TfL-próf er ekki grænt.

**Birting og afturköllun.** Bíða samþykkis. Birta síðan allan samstæðan framenda með útgáfumerkjum og fimm JSON-skrám eins og lýst er neðar. Sannreyna virka útgáfu, staðbundnar skrár, einn heimildahnapp við Las Lajas og vistun með enduropnun. Engin Edge-uppsetning. Ef heimildir vantar eða óstaðfest leið býður leiðsögn skal stöðva birtingu eða endurbirta fb8a5c0 í heild án breytinga á vistuðum gögnum.

## 29.12.2026 · Menningarstaðir, leiðir og markaðir · 1d61087 á fb8a5c0

Til yfirferðar á codex/culture-routes. Óbirt. Óbreyttar fyrri notandastaðfestingar á leit í París og Helsinki, stjörnum og „Sýna á korti“ eru varðveittar neðar ásamt samanburði PR #56. Engin ný staðfesting á iPhone.

**Raungögn.** Opinber niðurhöl og endurbygging samkvæmt VEITUR.md. Allar fimm skrár eins bæti fyrir bæti við endurkeyrslu. Sjálfvirkir útdrættir án handskráðra staðapara. Engin ný mynd. Engin ný API-köll til ytri veitna við leit vegna gagnaskránna. Engin tímasetning eða nýr rekstrarkostnaður.

**Endurspilun í venjulegri leit.** Einangraðar ferðir í Chromium. Tóm önnur veitusvör, skrá fyrst ótiltæk (503), svo raunskrá, allir skammtar, 5 km. Grunnur 0 í hverri röð. Þetta mælir hvað útdrátturinn skilar einn og sér. Nettóaukning gagnvart fullri lifandi leit óþekkt.

| Miðja (lengd, breidd) | Niðurstöður við 5 km | Við 1 km | Reitir |
|---|---:|---:|---|
| Róm 12.48, 41.90 | 138 | 51 | 138 ítalskar lýsingar og tegundir, 93 með tíma |
| Napólí 14.26, 40.85 | 44 | 23 | 44 ítalskar lýsingar og tegundir, 31 með tíma |
| Róm 12.48, 41.90 | 17 | 7 | 13 hjóla- og 4 gönguleiðir með línu og lengd |
| Astroni vestan við Napólí 14.15, 40.84 | 1 | 1 | Gönguleið með línu og lengd |
| Bolzano 11.35, 46.50 | 4 | 2 | 3 hjólaleiðir og 1 gönguleið með upphafspunkt og árstíð |
| Madríd −3.70, 40.42 | 36 | 4 | 36 spænskar lýsingar og tímar, 43 vörumerkingar á 12 mörkuðum |

218 staðafærslur og 22 leiðir. Innifalin eru 9 og 2 bókasöfn sem komu einnig í Hagnýtt í Róm og Napólí og 12 markaðir í bæði Mat og Hagnýtt í Madríd. Í sérstöku hermiprófi voru þrjár fyrirliggjandi færslur smíðaðar úr raunheitum, heimilisföngum og hnitum. Þrjár fengu viðbætur með tímum, engin tvítekning. Ein eldri vistun fékk viðbætur án skrifa. Ekki mælt í ferðum notanda.

**Próf sem stóðust**

- OPEN_DATA=search python -Bu tests/nearby/favorites-browser.py og tests/nearby/open_search.py. Tíu leitartilvik, fjöldi pinna, síur, minni radíus, stjarna og enduropnun með 429, eldri skrá eftir 90 daga. Hermt kort í flæðinu. Breidd opins leitarspjalds við 393×852, 852×393 og 320×568, 100% og 150% letur.
- python -Bu tests/nearby/open_map.py DIR með staðbundnum MapLibre GL JS 6.11.2 úr dist. Raunvél kortsins á auðum grunni í Chromium teiknaði hjólaleið og fjarlægði hana við skipti.
- node tests/nearby/open-catalogues.mjs prófaði m.a. rangar samsvaranir, land, árstíð, sunnudag, leiðarhnit og skyndiminni. Node-próf events.mjs, calendar-edge.mjs og products.mjs í sömu möppu stóðust, þ.m.t. varðveisla markaða við brottfall. favorites-db.mjs með PGLITE_MODULE í tímamöppu staðfesti fyrirliggjandi ferðaaðgang og synjun óauðkenndra í einangruðum gagnagrunni.
- PARIS=pairs python -Bu tests/nearby/favorites-browser.py og python -Bu tests/nearby/municipal-browser.py --calendar 2027-01-15 PARIS HELSINKI með varðveittum svörum. París 25, Helsinki 21. Engin ný auðkennd framleiðsluleit.

**Skrár og birtingarmat.** index.html, nearby-discovery.js, nearby-favorites.js, nearby-open.js, nearby-{roma,napoli,wmt,odh,madrid}.json, tools/{italy_culture,open_routes}.py og prófin favorites-browser.py, open_search.py, open_map.py, open-catalogues.mjs. Hindranir og réttindi eftir flokki í VEITUR.md og VERKEFNALISTI.txt. Áhættan felst einkum í aldri tímaskráa, ófullkomnum leiðarlínum og mögulegum ólíkum heitum milli veitna. Engin ályktun um inngang, færð eða ljósmyndarétt.

Aðeins eftir sérstakt samþykki má sameina og birta framenda og skrár saman á Pages. Staðfesta þá að réttar útgáfur JS og fimm JSON skila 200 og endurtaka afmarkaða leit, kort og enduropnun með prófgögnum. Engin breyting á Edge, SQL, JWT, lyklum eða kvótum. Til afturköllunar birta fyrri framenda fb8a5c0 í heild. Halda vistunum óbreyttum. Eldri framendi nýtir ekki nýja record-reiti eða leiðarlínur.

## P4/H1 · 29.12.2026 · f993325 á grunni cbb7f4e

### 1. Staðfest í uppsettri útgáfu

PR #53 er sameinuð og framendi birtur samkvæmt notanda. Tveir aflestrar með Supabase get_edge_function sýndu sama nearby-supplement v16, ACTIVE, verify_jwt=true. EZBR SHA-256 b9a3c16eadc50a90c52a1549079f1c9e4fd28602c20926bf6982d77dec3c9ca9. index.ts samsvarar GitHub. handler.mjs og providers.mjs voru borin saman við niðurhalaðan kóða. V16 velur þegar báðar borgir, sannreynir notanda og ferð, notar skyndiminni, kvóta og allt að þrjá Parísarglugga. V16 vantar staðarlínur beggja borga og Parísarvinnslu occurrences úr PR #53. Engin ný veitulyklastilling fannst nauðsynleg. Samantekt úr skyndiminni sýndi engar varðveittar færslur frá þessum tveimur veitum við athugun. Almenn Edge-köll staðfesta enga tiltekna borg.

### 2. Raunveitur, endurspilun og hermipróf

15.01.2027, 5 km, París 48.86/2.35 og Helsinki 60.17/24.94. Edge leitar í 6 km vegna námundunar, appið síar í 5 km. Chromium-flís, staðbundinn Edge-kóði, hermt auðkenni, ferð, gagnagrunnur og geymsla. Opinber HTTPS-köll með curl í prófmillilagi, 3,8 sekúndur og 1 MB. Hrá veitugögn ekki vistuð í Git. Prófið staðfestir ekki tengingu frá hýstu Supabase-umhverfi.

| Mæling | París | Helsinki |
|---|---:|---:|
| Sóttur v16-kóði, staðbundin endurspilun fyrir 5 km | 9 | 22 |
| Þar af staðarlínur | 0 | 0 |
| Nýr Edge-kóði, raunveita, fyrir lokasíu | 25 | 25 |
| Spjöld innan 5 km | 25 | 21 |
| Þar af með staðarlínu | 25 | 21 |
| Vistuð og enduropnuð með staðarlínu | 3 | 3 |

París notar sitt hvora opinberu fyrirspurnina fyrir v16 og tillögu. 4 heimildir sameiginlegar, 4 eldri utan 25 næstu og ein með öfugum tímum. 13 af 25 eru sýningar úr lotum sem hófust fyrir leitardag. Munur +16 spjöld í úrtaki. Helsinki notar sama svar fyrir báðar útgáfur. Allar 21 staðbundnu færslurnar héldust. Einn netviðburður féll út vegna helsinki:internet sem fékk borgarmiðjuhnit. Þetta mælir viðburði, ekki nýja fasta staði.

Keyrt frá rót. Allt eftirfarandi stóðst.
- python -Bu tests/nearby/municipal-browser.py --calendar 2027-01-15 með einu opinberu kalli í hvorri borg. Sama skipun með tveimur JSON-slóðum í lokin endurspilaði sömu niðurstöður. --replay FR FI endurnýtti eldri svör PR #53, 6 Parísarspjöld og 1 Helsinki-spjald. Án viðfanga stóðust mettun, tómt svar, brottfall, París og Brussel.
- node tests/nearby/calendar-compare.mjs V16 FR16 FRNEW FI með slóðum á providers.mjs v16 og opinber svör. SHA-256 FR16 cedb23894248eb7746aca77460798270f1b556af8c1bc9d595d9689ccae01814, FRNEW b8176e9985d3cd255a9268129733664095e3ea839be7906388df4deb95efd958 og FI edb86eb37e0960993fde44fb8038da15c1930e1276d4a64f7129a1a9c39db855. Lifandi gögn breytast.
- node tests/nearby/calendar-edge.mjs prófaði m.a. 401/403, 30 daga mörk, kvótastopp, öfug hnit, rangar dagsetningar, þrjá glugga, langa lotu, tvítekningar og varðveislu markaða í báðum borgum við 503, tómt svar og kvótastopp. Einnig node fyrir event-fields.mjs, events.mjs, municipal-fixtures.mjs og products.mjs í sömu möppu.
- PARIS=search python -Bu tests/nearby/favorites-browser.py sýndi áfram 69 markaði með kortapunktum í vikuleit. Eldri brottfallspróf PR #53 endurnýtt. Ekkert nýtt raun-iPhone próf.

### 3. Tilbúið til samþykkis, ekkert birt

1. Staðfesta óbreytta v16 og varðveita frumskrár hennar fyrir afturköllun. Ef útgáfa hefur breyst skal bera saman fyrst. GitHub main er ekki nákvæm endurheimt v16.
2. Eftir samþykki setja aðeins upp supabase/functions/nearby-supplement úr f993325 með index.ts, handler.mjs og providers.mjs saman. Halda verify_jwt=true, umhverfisbreytum, CORS, ferðaaðgangi og kvótum óbreyttum. V16 hreinsun greiningarreita úr eldri skyndiminni varðveitt. Engin greining virkjuð. Engar SQL-, Pages- eða lykilbreytingar. Viðbótarrekstur 0 kr.
3. Sannreyna virka útgáfu, skrár og JWT-vörn eftir uppsetningu. Nota ferska leit þegar prófaðgangur liggur fyrir. Eldri viðburðasvör geta haldist fersk í 30 mínútur og varasvör í tvær klukkustundir. Ekki tæma skyndiminni. Við afturför endursetja allar þrjár varðveittar v16 skrár með sömu vörnum. Engin eyðing vistana.

### 4. Hindranir og mörk

Engin staðfest gild app-próflota með einangraðri prófferð tiltæk. Stjórnunaraðgangur Supabase er ekki innskráning í ferð. Engin auðkennd framleiðsluleit, stofnun ferðar eða notanda. Endanleg sönnun frá uppsettri útgáfu bíður samþykkis og prófaðgangs. Allt að 100 valdar línur á Parísarglugga innan sömu kallamarka. Stórir gluggar geta mettast, t.d. 644 samsvaranir 15.–25.01.2027, aðeins 100 sóttar. Helsinki sækir áfram mest 50 línur. Báðar leiðir skila mest 25 viðburðum hvor. Engin fullyrðing um tæmandi dagskrá.

## Markaðir og dagskrá · b9fe0d2 · grunnur b314d98 · 29.12.2026

**Birtingarmat**. Til yfirferðar. Ekkert sameinað eða birt. Pages þarf index.html, nearby-discovery.js, nearby-reviewed.js, nearby-tenerife.json og nearby-paris.json saman. Edge nearby-supplement/providers.mjs sér, eftir samþykki og lifandi staðfestingu. Engin SQL-breyting, tímasetning, lyklar eða nýr kostnaður. Endurheimta fyrri Pages og Edge óháð hvor annarri. Halda vistunum og ODbL útdrætti aðgengilegum. Eldri viðmót þekkja ekki nýja Parísarveitumerkingu. Staðfesta merkingar á eldri vistunum við afturköllun.

**Raunlestur og staðbundin leit**. Opnar skrár sóttar beint, útdrættir byggðir með tools/{paris_markets,market_groups,tenerife}.py (Tenerife uppfært úr GeoJSON verslana með óbreyttum öðrum skrám). Chromium, raunveruleg flís og kortakóði, hermt gagnageymsluviðmót og tóm ytri leit. Engin mæling á nettóaukningu með öllum lifandi veitum.

- PARIS=search python -B tests/nearby/favorites-browser.py, 48.8566, 2.3522, 5 km. 29.12.2026 0→22. Til 04.01.2027 1→69, +68. Á 69 spjöldum eru tegund, vikudagar og klukkustundir, hver reitur talinn einu sinni á stað. Bastille áður með tíma og vörur, áfram eitt spjald og eldri lýsing. 404, kort, viðburðasía, vistun, enduropnun, ODbL, útrunnin skrá og breidd vistaðs spjalds við 320×568, 393×852 og 852×393, 100/150%, stóðust.
- TENERIFE=areas sama skipun, 28.47, -16.28, 5 km. 0→3 markaðssvæði með 3 heimilisföngum og 22 flokkunargildum (7+7+8) úr eldri söluskrá. Engir nýir staðfestir inngangar eða tímar. Vistun og enduropnun með 429 stóðust. TENERIFE=search sama skipun, 28.37, -16.55. Fimm flokkar, 185 ólíkir staðir áfram, 199→200 gildi, eitt heimilisfang til viðbótar í leit. Þrjú bændamarkaðsheimilisföng alls í skránni. 1/5 km, síur og síðbúin tvítekning stóðust. Prófanir í tests/nearby/{paris_search,tenerife_search}.py.

**Viðburðir**. Beint --sample í municipal-browser.py gaf network_error. Opinber GET svör fengust sérstaklega frá opendata.paris.fr/api/explore/v2.1/catalog/datasets/que-faire-a-paris-/records?limit=25 og api.hel.fi/linkedevents/v1/event/?include=location&data_source=helsinki. Hrá svör ekki endurbirt. Endurspilun sannar vinnslu eftir móttöku, ekki að lifandi dagasía skili sömu röðum.

- node tests/nearby/event-fields.mjs OLD PARIS HELSINKI með algildum slóðum á providers.mjs úr grunni og svörin. 5 km París 29.12–05.01 0→6 viðburðir, 15 viðburðardagar og 6 staðarlínur. Helsinki 01.–28.02.2027 2→2, staðarlínur 0→2.
- python -B tests/nearby/municipal-browser.py --replay PARIS HELSINKI með sömu JSON skrám gegnum municipal-edge.mjs, staðbundinn Edge-kóða og flís. París 6 spjöld eftir samruna, fyrstu 3 vistuð. Helsinki 01.–07.02 eitt spjald, vistað. Staðarlínur í leit og safni stóðust.
- Hermipróf stóðust með sömu Python-skipun án viðfanga (mettun, tómt svar, villa, Brussel) og node tests/nearby/ fyrir hverja skrá events.mjs, products.mjs, municipal-fixtures.mjs og event-fields.mjs. Rangar dagsetningar, fjarlægð og aflýsing prófuð. Engin raun-iPhone staðfesting eða próf á raunferðum. Engin beiðni um endurpróf óbreyttra flæða.

## Myndheimildir og markaðir · ce419ca

Grunnur ae18a0f. Ný iPhone-athugun og skjáskot staðfesta að færslur finnast á Tenerife og í Róm. Notandi staðfesti ekki efnisgæði eða nýtt viðmót.

**Myndheimildir.** Eitt ⓘ hægra megin ofan við niðurstöður í leit og safni. Myndheimildin er merkt heiti færslu. Höfundur, leyfi, tenglar og séróskir fylgja. Óviss eða bundin staðsetning helst við mynd. Snertiflötur 44 × 44 CSS-pixlar. Engin breyting á stærð myndar eða stjörnu.

**Mæling.** Endurspilun í Chromium með 29 ólíkum opinberum OSM-færslum úr Geoapify-skyndiminni, 13 á Tenerife og 16 í Róm. Ekki hægt að rekja allar færslur til einnar símalotu. Tölur eiga jafnt við leit og enduropnað safn. Sérflokkun telur einnig merkingu söluaðila. Lýsing merkir staðbundinn texta umfram tegund og getur verið um staðsetningu. Tími merkir að minnsta kosti eina skráða klukkustund, ekki staðfestingu á opnun í dag.

| Úrtak | Spjöld | Sérflokkun | Lýsing | Tími |
|---|---:|---:|---:|---:|
| Tenerife, birt útgáfa | 12 | 2 | 0 | 0 |
| Tenerife, sömu gögn eftir breytingu | 12 | 9 | 8 | 4 |
| Róm, birt útgáfa | 16 | 0 | 0 | 0 |
| Róm, sömu gögn eftir breytingu | 14 | 6 | 4 | 1 |
| Tenerife, með OSM-vikutímum í prófinu | 12 | 9 | 8 | 9 |
| Róm, með OSM-vikutímum í prófinu | 14 | 6 | 4 | 9 |

**Gagnaleið.** nearby-supplement v13 var ACTIVE með JWT og providers.mjs samsvaraði ae18a0f. Skyndiminnisfærslur staðfesta virka Geoapify-markaðsleið. Engin hafði sérflokk, lýsingu, vörur, tímabil eða tíma. Ein hafði Wikidata-auðkenni. Engin upprunaleg Geoapify-svör voru varðveitt. Samanburður við [OpenStreetMap](https://www.openstreetmap.org/copyright) eftir tegund og auðkenni sýndi vikulega tíma fyrir 19/29, enga af studdu marketplace- eða description:is/en-merkingunum og tvær ómerktar lýsingar. Eldri Edge-sían tók aðeins dagsett tímabil. Nýja sían les heilar einfaldar vikureglur úr datasource.raw.opening_hours eða opening_hours og varðveitir PH off. Hún ályktar hvorki tímabil né opnun á ferðadegi. Óstuddar reglur falla út í heild.

**Mismunandi heimildir.** Yfirfarin tenging krefst OSM-slóðar, heitis, lands og staðsetningar. [Adeje](https://www.adeje.es/agromercado/el-agromercado-de-adeje/223-agromercado) tilgreinir helgar, miðvikudagar óstaðfestir. [San Miguel](https://www.sanmigueldeabona.es/areas-municipales-y-concejalias/) hefur aðra tíma en OSM. [Fañabé](https://www.mercadillosemanal.com/en.tenerife/mercadillo-de-costa-adeje) og OSM eru ósammála um lokun. Ekki ályktað út frá nöfnum um vörur. Ubuntu Bitcoin Project hefur enga staðfesta vikudagskrá eða sérflokkun í úrtakinu.

**Tvítekningar.** Tvær [Esquilino](https://turismoroma.it/it/page/mercati-rionali)-færslur (97833535 og 97833537) eru svæði og verslunarbygging með sameiginlegum jaðri. [Tuscolano I](https://romasitrasforma.it/intervento/sostenibilita/riqualificazione-del-mercato-tuscolano-i-di-orvieto) á [Via Orvieto](https://www.mercatidiroma.com/mercati-d-abbigliamento/17-mercato-tuscolano-1) nær yfir tvo hluta götunnar (124873519 og 124873522), um 122 m á milli miðpunkta og sömu skráðir tímar. Eitt spjald hvor markaður. MagicBelt er skráð sem söluaðili. Tvö nálæg auðkenni í Los Cristianos hafa sama rekstraraðilatexta, skráningardag og tíma. Fañabé er sér. Óþekkt OSM-auðkenni sameinast ekki vegna samnefnis og nálægðar. Fyrri vistunum er hvorki breytt né eytt.

**Próf.** Í tests/nearby stóðust python market-replay.py með prófúrtaki og staðbundnum skyndiminnisfærslum, python favorites-browser.py, python market-season.py, python coverage.py með --fields, --guide og --pages sitt í hvorri keyrslu, node events.mjs, node products.mjs og node geo-market-edge.mjs. Einnig node --check og git diff --check. Prófaðar voru stjörnur, hnit korta og leiðsagnar, stærðir, sérmerkingar, síðbúnar myndir og enduropnun. Engin ytri kortaþjónusta opnuð.

**Eftir stendur** að mæla raunhlutfall vikureglna sem berast í nýju Geoapify-svari eftir sérsamþykkta birtingu og endurnýjun skyndiminnis. Sannreyna á iPhone snertiflöt og heimildir efst í báðum sýnum og samanburð við skjáskot. Engin ný iPhone-staðfesting, lyklaöflun, kvótabreyting eða skrif í raunferðir. Engin sameining eða birting.

Breytt í nearby-discovery.js, nearby-discovery.css, nearby-reviewed.js, nearby-photos.js, index.html, supabase/functions/nearby-supplement/providers.mjs og tests/nearby. Prófunarskráin market-sample.tsv inniheldur afmarkaðar opinberar staðreyndir með námunduðum hnitum og upplýsingum frá © OpenStreetMap contributors, ODbL, 28.12.2026. Engin leitarmiðja eða ferðagögn fylgja.

### PR #48 og #47 · Birt · ae18a0ff60084cc8946478a463bd3e20371afab5

Samþykki notanda náði til birtingar ae18a0f. #47 (2faec3f) er forveri þess. Grunnur #48 færður á main og main fært frá f85c2f4 beint á ae18a0f. GitHub staðfesti bæði PR sameinuð. Engin tvítekning.

1. Supabase nearby-supplement fór úr v12 í v13 á undan vef. ACTIVE og verify_jwt=true. Endurlestur index.ts, handler.mjs og providers.mjs samsvaraði samþykkta commitinu bæti fyrir bæti. Aðeins providers.mjs breyttist. Óauðkennd POST-beiðni fékk HTTP 401. Í tests/nearby stóðust node geo-market-edge.mjs, node products.mjs og node events.mjs, þar á meðal aðgangs- og kvótapróf.
2. [GitHub Pages](https://2dwfcgfh48-droid.github.io/-ferdakerfid-mitt/) staðfesti built fyrir ae18a0ff60084cc8946478a463bd3e20371afab5 í [keyrslu 52363025229](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52363025229). Birt index.html, nearby-culture.js, nearby-discovery.css, nearby-discovery.js, nearby-favorites.js, nearby-photos.js, nearby-reviewed.js og nearby-unesco.json samsvöruðu Git-útgáfunni bæti fyrir bæti eftir birtingu.

Engar færslur í raunferð, gagnagrunnsbreytingar eða ný aðgangsgögn. Engin ný innskráð prófun eða iPhone-staðfesting. Sjá VERKEFNALISTI.txt og VEITUR.md. Skráning birtingar er á sérstakri grein svo Pages haldist á samþykktri útgáfu.

Afturköllun beggja breytingasafna ef þörf krefur eftir heimild. Endurbirta fyrri vef úr f85c2f4 og síðan samsvarandi nearby-supplement úr sömu útgáfu með verify_jwt=true (kóði v12). Varðveita gögn og kvóta.

## Fyrri afhendingar og staðfestingar

### PR #48 · Til samþykktar · 46ec32f

**W2 lokið.** Leit, vistun og enduropnun í safni prófuð fyrir Vín, Basel og Valencia í fimm flokkum hverrar borgar. Stjarna huldi texta í Vín. Tvær vísanir í sömu Fallas-hefð í Valencia birtust saman. Lagfært í nearby-culture.js og nearby-discovery.css, útgáfumerki í index.html. Handvalið UNESCO-efni er merkt og heimildir og leyfi undir ⓘ. Sjá [VEITUR.md](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/blob/codex/market-seasons/VEITUR.md) og VERKEFNALISTI.txt.

**Sönnun.** Í tests/nearby stóðust python pr48-cities.py (15 samsetningar, bæði skjásnið, 100% og 150%), python naples-food.py, python favorites-browser.py og python culture-browser.py (90 athuganir, endurtekið vegna breyttrar UNESCO-birtingar). node --check nearby-culture.js og git diff --check stóðust. Kortapunktar hermdir og ytri smellir stöðvaðir. Sérstakur opinber Wikivoyage-lestur staðfesti efni 21 kafla í tengdum útgáfum. Engin breyting á raunferðum. Engar nýjar aðgangsbeiðnir.

**Birting eftir samþykki.** Tryggja grunn #47 (codex/event-photo-info). Varðveita fyrri útgáfur. Uppfæra nearby-supplement með óbreyttum aðgangsvörnum áður en kóði vefsins sem nýtir gögnin fer út. Birta JSON, JS og CSS saman, index.html síðast eða í sömu heild. Sannreyna útgáfumerki og endurprófa eftir endurnýjun skyndiminnis. W2 eitt og sér breytir aðeins framenda og prófum/skjölum.

**Afturköllun.** Endurheimta fyrri vefheild og síðan samsvarandi Edge-útgáfu ef henni var breytt. Halda #47, vistunum og ferðagögnum óbreyttum. Fyrir eingöngu W2 er fyrri greinarstaða 9059147.

**Ný raun-iPhone-próf eftir birtingu.** Athuga snertiflöt stjörnu og ⓘ með stækkuðu letri í báðum skjásniðum, eina Fallas-færslu eftir enduropnun safns og að Wikivoyage opnist á réttum kafla í Safari með eðlilegri endurkomu í appið. Fyrri staðfestingar gilda áfram.

## Fyrri afhendingar

### PR #48 · Til samþykktar · 4e8aa39

**Tilbúið** Starfstímabil og sérflokkun markaða, sameiginlegur fróðleikur í leit og safni. HUG-VEITUR-SAMEIGINLEGAR-01 í GILDANDI-AKVARDANIR.txt og AGENTS.md. [Veita × flokkur](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/blob/codex/market-seasons/VEITUR.md) og sjálfstæð verkefni í VERKEFNALISTI.txt.

- **UNESCO** · Fimm yfirfarnar ICH001-færslur fyrir fjórar borgir. Staðir og viðburðir nota sama staðbundna lestur, staðfestingu og heimildir. Engin dagskrárloforð.
- **Wikivoyage** · Staðfest kaflaauðkenni fyrir Brussel, Vín, Basel og Valencia. Tenglar fyrir staði, viðburði og markaði, mat, útivist og hagnýtt. Markaðsleit endurheimt að beiðni notanda sem valfrjáls aðgerð með kvótavörn. Engin sjálfvirk Wikivoyage-köll við leit. Raunlestur á Torvehallerne skilaði engri öruggri samsvörun. Jákvætt raunpróf bíður.
- Skráð fyrri höfnun var „Sjálfvirk heimildaryfirferð hafnaði beinni Wikivoyage-sókn vegna fyrirmæla um engin veitusamskipti.“ Notandi heimilaði síðan afmarkaðan opinberan gagnalestur. Ný yfirferð hafnaði engu prófi. Engin samskipti við rekstraraðila, skráning eða áskrift.
- **Europeana** · [Lyklar](https://www.europeana.eu/account/api-keys). Óvirk. Persónulykill fyrir þróun og verkefnislykill fyrir app, miðlaréttindi og kvótavörn óstaðfest.
- **DATAtourisme** · [Ókeypis lykill](https://www.datatourisme.fr/utiliser-les-donnees/) fyrir API v1, habituel. Óvirk. Lykil, raunform og kvótavörn vantar.
- **OpenAgenda** · Sjálfstæð leið. Bretagne-auðkenni, NEARBY_OPENAGENDA og útflutningur óstaðfest.

**Próf** í tests/nearby. python culture-browser.py (90 athuganir, Brussel eftir flokki í leit og safni), python coverage.py --guide og --products sitt í hvoru lagi, python market-season.py og python favorites-browser.py (320, 393 og 1024 px) stóðust í einangruðu Chromium. python wikivoyage-index.py með fjórum raunverulegum parse-svörum staðfesti 7 kafla í hverri borg. python -B -m unittest test_provider_candidates test_openagenda_feed, node events.mjs, node products.mjs, node geo-market-edge.mjs, node --check og git diff --check stóðust. Breyttar vefskrár eru nearby-culture.js, nearby-discovery.js, nearby-favorites.js og útgáfumerki í index.html. Engin ný iPhone-staðfesting. Engin sameining eða birting.

## Eldri afhendingar · staða við þáverandi útgáfu

### PR #48 · Til samþykktar · d5281f5

**Tilbúið** Starfstímabil, sérflokkun markaða og handvaldar UNESCO-heimildir. Fyrri endurspilun á 45 færslum gaf 13 sérflokkanir í stað 5. Engin mæld aukning í lýsingum, vörum, myndum eða nákvæmum tenglum.

**Óvirkar veitur**

- **Wikivoyage** — Skráð ástæða í fyrri afhendingu er „Sjálfvirk heimildaryfirferð hafnaði beinni Wikivoyage-sókn vegna fyrirmæla um engin veitusamskipti.“ Frumskilaboð yfirferðarinnar fylgdu ekki. Engin endurtilraun. Sókn og birting fjarlægð úr nearby-culture.js, óþarfar breytur úr nearby-discovery.js og útgáfumerki uppfærð í index.html. Ný heimild þarf fyrir lifandi próf á svari, leyfi og þekju.
- **Europeana** — [Ókeypis reikningur og API-lyklar](https://www.europeana.eu/account/api-keys) · [leiðbeiningar](https://api.europeana.eu/en). Persónulykill fyrir þróunarpróf á Search API. Sækja um Project key fyrir sameiginlegt app. Staðfesta myndréttindi sérstaklega.
- **DATAtourisme** — [Recevoir votre clé API](https://www.datatourisme.fr/utiliser-les-donnees/). Ókeypis lykill fyrir lesaðgang að [API v1](https://api.datatourisme.fr/v1/docs), stig habituel. Staðbundinn JSON-LD lesari staðfestir ekki API-snið. Varðveita HasBeenCreatedBy og uppfærsludag.
- **OpenAgenda** — Sjálfstæð innflutningsleið. Vantar staðfesta dagskrá Bretagne, tölulegt auðkenni, NEARBY_OPENAGENDA og sannprófun útflutnings. Eldra dæmi sannar enga beina DATAtourisme-tengingu.

Fyrir báða lykla þarf að staðfesta kvóta og stöðvun án kostnaðar fyrir virkjun. Geyma eingöngu í leyndarmálageymslu bakenda. Engin lyklaöflun eða ný hermitenging.

**Ný próf** í tests/nearby stóðust. python coverage.py --guide athugar nú að engin köll fari til þessara fjögurra veitna í leit eða safni og að vöntun lýsingar sé sýnileg. Einnig python coverage.py --products, python market-season.py, python culture-browser.py (65), python -B -m unittest test_provider_candidates test_openagenda_feed (5), node events.mjs, node products.mjs, node geo-market-edge.mjs, node --check á báðum JS-skrám og git diff --check. Einangrað Chromium, engin ný raunveitu- eða iPhone-próf. Engin sameining eða birting.

## Eldri afhendingar · staða við þáverandi útgáfu

### Evrópskir markaðir og ferðafróðleikur · b8974d4 · PR #48

Grunnur 7af987d á codex/market-seasons með #47. Engin birting, sameining, ný áskrift, samskipti við veitendur, lyklaöflun eða skrif í raunferðir. 0 kr. viðbótarrekstur. Sjá einnig HUG-VEITUR-NAEST-01 og HUG-VEITA-UNESCO-01 í #46. Sérstök afhending Vinnsluspjalls 6 fannst ekki í safninu. Stuðst við CODEX-AFHENDING, fyrri stöðu og kóða.

**Mæling í Chromium 393 × 852.** Endurspilun allra 45 evrópskra markaðsfærslna úr fjórum vistuðum Geoapify-leitum í nearby-generated.json. Sama inntak fyrir og eftir. Vefkallalokanir, hermdur leitarbakendi og óbreyttar vistuðu færslurnar einangra áhrif viðmótskóðans. Úrtakið er eldra og getur innihaldið sama nafn á fleiri en einni færslu. Þetta mælir hvorki nýja lifandi leit né núverandi opnun.

|Sjálfvirkt, án marketPages|Fjöldi|Sértæk tegund|Gagnleg lýsing|Vörur|Leyfileg mynd|Nákvæm upplýsingasíða|
|---|---:|---:|---:|---:|---:|---:|
|Kaupmannahöfn|5|1 → 2|0 → 0|0 → 0|0 → 0|0 → 0|
|París|25|0 → 6|0 → 0|0 → 0|0 → 0|0 → 0|
|Helsinki|8|3 → 3|0 → 0|0 → 0|0 → 0|0 → 0|
|Ljubljana|7|1 → 2|0 → 0|0 → 0|0 → 0|0 → 0|
|Samtals|45|5 → 13|0 → 0|0 → 0|0 → 0|0 → 0|

Sértæk heiti í nearby-discovery.js greina m.a. yfirbyggða markaði, lífræna markaði og blómamarkaði. Heiti staðfestir ekki framboð. Talið er staðbundið efni umfram tegund og heimilisfang, tilgreindar vörur, birt staðarmynd og sérstakur nánari tengill. Kort og almennar heimildir teljast ekki. Engin mynd eða lýsing frá lifandi auðgun getur komið í þessari mælingu. Vöruleit prófsins miðast við texta úrtaksins. Nýtt úrtak krefst nýs efnislegs mats.

**Handvirkt yfirfarið.** Fjórar sömu færslur í báðum útgáfum með staðfestu nafni og hnitum í marketPages. Højbro og Torvehallerne í Kaupmannahöfn, Vanha og Hakaniemi í Helsinki. Í sömu röð mælikvarða 4 → 4, 4 → 4, 3 → 3, 0 → 0 og 4 → 4. Hlutmengi hinna 45. Hvorki nýjar viðbætur né aukning sjálfvirkrar þekju.

**Wikivoyage.** nearby-culture.js notar MediaWiki Action API fyrir enskan varatexta á opnu markaðsspjaldinu. Íslenska og staðfestar vörur hafa forgang. Allt að þrjár leitarniðurstöður, aðeins ein gild einföld buy/listing-færsla með nákvæmu heiti, sama Wikidata-auðkenni, staðfestu landi og hnitum innan 100 m frá markaði og 150 m frá Wikidata. Leit sendir opinbert heiti, engin GPS-hnit. Staðfest rightsinfo fyrir CC BY-SA 4.0 er skilyrði vegna mismunandi útgáfa í [endurnotkunarleiðbeiningum](https://en.wikivoyage.org/wiki/Wikivoyage:How_to_re-use_Wikivoyage_guides). Óbreyttur enskur útdráttur með afritun, uppruna, útgáfu, sögu og leyfi undir ⓘ. Engin yfirfærsla í dagskrá eða vörusvið. Ekki telja borgargrein sem nákvæman markaðstengil. Flókin snið og vöntun auðkenna geta gefið enga niðurstöðu. Útgáfumerki í index.html. Sjálfvirk heimildaryfirferð hafnaði beinni Wikivoyage-sókn vegna fyrirmæla um engin veitusamskipti. Ný lifandi API-svör og raunþekja leiðarinnar eru óstaðfest.

**Europeana.** [API](https://api.europeana.eu/en) og [lýsigögn](https://www.europeana.eu/en/rights/usage-guidelines-for-metadata). Enginn stilltur lykill. Staðfesta þarf verkefnisheimild, kvóta og stöðvun við gjaldfrjáls mörk. tests/nearby/provider_candidates.py undirbýr titilleit í safnlýsigögnum og yfirferð mynda. Aðeins CC0 með sérstakri staðfestingu á auðkenni, nákvæmri miðlaslóð og leyfi, samsvarandi titli og nálægum hnitum. Merking „Söguleg mynd“ er fyrir yfirferð. Enginn staðfestur miðill, ekkert sótt eða birt. Sannreyna þarf einnig aldur og myndefni sjálft.

**DATAtourisme.** [Notkun](https://www.datatourisme.fr/utiliser-les-donnees/) og [API](https://api.datatourisme.fr/v1/docs). Vantar stilltan lykil, staðfestan kvóta, ókeypis stöðvun og raunprófun gagnasniðs. Staðbundinn lesari fyrir hluta JSON-LD útflutnings varðveitir franskan texta til yfirferðar, HasBeenCreatedBy og uppfærsludag. Stakir dagar, engin ályktun um samfellda dagskrá. Engin mynd eða sjálfvirk þýðing. Engin bein fyrri tenging fannst. Endurnýttur openagenda-feed.py með stuðningi við undirstrik í færsluslóð. NEARBY_OPENAGENDA óstillt og staðfest dagskrá með tölulegu auðkenni vantar.

[Marché de Saint-Léger-des-Prés](https://openagenda.com/fr/datatourisme-region-bretagne/events/35149814_marche-de-saint-leger-des-pres) í leitarvísi OpenAgenda, DataTourisme – Région Bretagne, SPL Destination Saint-Malo Baie du Mont-Saint-Michel, uppfært 10.11.2026, Licence Ouverte 2.0. Rue de la Tourelle, bein sala staðbundinna afurða. 13. og 27. nóvember, 11. og 25. desember 2026 kl. 16–19. Endurbirt gögn með raunheiti, slóð og tímum í hermdum ramma með tilbúnum hnitum og auðkennum. Prófið útilokar millidaga, liðna og aflýsta viðburði. Engin ný færsla sett í appið.

**UNESCO.** Fimm handvaldar ICH001-færslur, fjórar yfirfarnar borgartengingar, nú skýrt undir ⓘ. Engin almenn sjálfvirk borgarleit eða nýr innflutningur. WHC001, syndication, myndréttindi og sjálfvirkar staðatengingar bíða staðfestingar.

**Próf sem stóðust** í tests/nearby
- python europe.py 7af987d og python europe.py. Kortahnappur vísaði á rétta færslu og leiðsagnartengill var til staðar. Engin opnun ytri kortaveitu.
- python coverage.py --guide með átta hermitilvikum í leit og safni. Jákvætt dæmi með heimildaglugga, rangt leyfi, tvítekning, fjarlæg hnit, rangt land, rangt auðkenni, opnunartími og 429. Einnig coverage.py án rofa og með --fields, --products og --pages sitt í hvorri keyrslu.
- python market-season.py, python favorites-browser.py (320, 393 og 1024 px), python culture-browser.py (65 athuganir í culture.html). Hermd skjábreidd, engin ný iPhone-prófun.
- python -B -m unittest test_provider_candidates test_openagenda_feed (5 próf). node events.mjs, node products.mjs og node geo-market-edge.mjs. node --check á báðum breyttum vefskrám og git diff --check.

### Viðburðir og markaðir · 25111d3 · Til yfirferðar

Grunnur er opin grein #47 við 2faec3f. Nýja greinin miðast við codex/event-photo-info svo breytingar á myndaheimildum fylgja aðeins einu sinni. #46 er verkefnalýsing HUG-VEITA-UNESCO-01. Hvorugt PR var sameinað. Engin birting, breyting á raunferðum, lyklum eða áskriftum.

**Tímabil.** nearby-reviewed.js notar reviewedOn og validUntil aðeins fyrir ferskleika skráningar. Starfstímabil og vikudagar skera valda daga, báðir endar meðtaldir. nearby-discovery.js geymir tímabil og vikudaga með stjörnu, ber saman við dagaval við opnun safns og merkir óþekkt tímabil óstaðfest. Eldri færslur án véllæsilegra dagsetninga fá óstaðfesta stöðu nema auðkenni tengi þær við yfirfarna útgáfu. [Højbro](https://kbhjulemarked.dk/) 13.11.–20.12.2026 samkvæmt [tilkynningu 13. nóvember](https://www.cirkus-dk.dk/htm/dk/nyheder2026.htm) og lokadegi skipuleggjanda. Engin yfirfærsla á næsta ár. supabase/functions/nearby-supplement/providers.mjs les eina ótvíræða dagsetta OSM opening_hours reglu með ártölum og fleiri vörugildi. Flóknar undantekningar og ódagsettar árstíðir bíða frekari heimilda.

**Raunþekja.** Chromium 393 × 852, einangraðar færslur úr raunleit í nearby-generated.json, lifandi Wikimedia. Sama niðurstaða í leit og safni. Þetta er endurspilun, engin ný Geoapify-leit. nearby-photos.js bætir við tegundum blóma- og fiskmarkaða og kannar frjálsa Wikipedia-mynd með samsvörun í Commons P180. Sömu auðkennis-, hnita- og leyfisskilyrði. nearby-culture.js nýtir fleiri vörukafla og inngang greinar með heimild. Útgáfumerki í index.html.

- Allar tíu Sydney-færslurnar, 4,5 sekúndur á sýn í þróunarprófi. Sértæk tegund 0 → 2 (Fish Market og Farmers Market), mynd 0 → 0 og staðbundin lýsing umfram tegund 0 → 0. Sydney Fish Market á tvær mögulegar samsvaranir í Wikidata. Engin mynd valin á ágiskun.
- Sérvalið samanburðarpar með 20 sekúndna bið í hvorri sýn, borið saman við 2faec3f. Marché aux fleurs Reine-Elizabeth-II og Paddy’s Markets (einnig í Sydney). Sértegund 0/2 → 1/2 og mynd 0/2 → 1/2 í París. Wikipedia-inngangur 0/2 → 2/2. Aðeins Paddy’s bætir við upplýsingum umfram tegund og borg (tveir smásölumarkaðir), því efnislýsing 0/2 → 1/2. „building in Australia“ taldist ekki lýsing. Vöruúrval 0/2 → 0/2. Ekki leggja úrtökin saman eða yfirfæra hlutföll á aðrar borgir.

**UNESCO.** [ICH001 lýsigögn](https://data.unesco.org/api/explore/v2.1/catalog/datasets/ich001) og [útflutningur](https://data.unesco.org/api/explore/v2.1/catalog/datasets/ich001/exports/json?select=title_en%2Chttp_url_en%2Ccountries%2Cich_public_ref) aðgengileg án lykils. 903 færslur. tests/nearby/unesco.py les tvær staðbundnar JSON-skrár, sannreynir [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), land, titil, númer og tengil. nearby-unesco.json geymir fimm íslenskar aðlaganir undir sama leyfi fyrir Brussel, Basel, Valencia og Vín. Aðeins við staðfest borgarauðkenni og land í menningarfróðleik. Uppruni, breytingar og leyfi undir ⓘ. Engin dagskrá, skráningarár eða sjálfvirk staðsetning eftir landi. main_image_copyright tilgreinir sérstaka rétthafa og leyfi einstakra ljósmynda óstaðfest. Hvorki myndir né myndskeið flutt inn. 0 kr. viðbótarrekstur, staðbundið úrtak án UNESCO-kalla í appi. Engin samskipti eða áskrift. Heimsminjar utan lotunnar.

**Próf.** Í tests/nearby stóðust node events.mjs, products.mjs og geo-market-edge.mjs. municipal-edge.mjs með fixture fyrir Brussel skilaði réttum vikudögum. python market-season.py staðfesti lokadag, brottfall næsta dag, óstaðfest tímabil og stjörnu með stöðu í safni. favorites-browser.py staðfesti leit og safn, enduropnun, heimildir, stærðir og aðgangsvillur. culture-browser.py með culture.html stóðst 65 athuganir. coverage.py án rofa og með --fields, --products, --pages, --live --sydney og --live --pair. UNESCO-innflutningur endurtók skrána og hafnaði breyttu leyfi, röngu safni, tvítekningu og vöntun. node --check á breyttum vefskrám og git diff --check stóðust.

**Eftir stendur** að mæla nýtt veitusvar eftir samþykkta uppfærslu á Edge og vef og endurskoða útgáfur næsta árs. Engin ný iPhone-staðfesting. Fyrri staðfestingar varðveittar hér á eftir. Afturköllun með því að afturkalla þessa lotu án breytinga á #47.

### Myndheimildir viðburða og markaða · 44548dc · UI-HEIMILDIR-I-01

Í leit og safni opnar 22 px ⓘ í myndhorni með 44 × 44 CSS-pixla snertifleti sama upplýsingaglugga og aðrar staðbundnar heimildir. Höfundur, titill með slóð á mynd, leyfistengill og viðbótarupplýsingar eru saman. Engin endurtekning í sameiginlegum heimildum eða undir „Staður og tenglar“. Sérkröfur um staðsetningu og óþekkt fyrirmæli halda sýnilegri merkingu. Viðvörun um að mynd staðfesti ekki viðburð helst sýnileg.

Stoð fyrir aðgengilega nafngift í samhengi við myndina er [CC BY-SA 3.0 §4(c)](https://creativecommons.org/licenses/by-sa/3.0/legalcode), [CC BY-SA 4.0 §3(a)(2)](https://creativecommons.org/licenses/by-sa/4.0/legalcode) og [CC BY 4.0 §3(a)(2)](https://creativecommons.org/licenses/by/4.0/legalcode). [CC0](https://creativecommons.org/publicdomain/zero/1.0/) er aðeins samþykkt með staðfestri undanþágu frá nafngift. [Torvehallerne](https://commons.wikimedia.org/wiki/File:Torvehallerne_2011-09-09.jpg) notar styttri nafngift sem ljósmyndarinn tilgreinir, „Knud Winckelmann - commons.wikimedia.org“, ásamt tenglum á frumskrá og CC BY-SA 3.0.

Breytt í nearby-photos.js, nearby-discovery.js, nearby-discovery.css, útgáfumerkjum index.html og tests/nearby/{coverage.py,favorites-browser.py}. Engin Edge- eða gagnabreyting. Fyrri iPhone-staðfesting 28.12.2026 kl. 15:55 á f85c2f4 nær til myndar Torvehallerne, Markaðshallar og vörulýsingar eftir endurleit. Nýi glugginn er ekki staðfestur á raunverulegum iPhone. Óskyld árstíðasíun Højbro Plads úr PR #45 stendur áfram opin.

Próf stóðust. python tests/nearby/favorites-browser.py í Chromium með einangruðum gögnum, 320 × 568, 393 × 852 og 852 × 393 við 100% og 150% letur. Opnun og lokun, Escape, fókus, tenglar, skyldumerking, myndlaus færsla, stjörnur og enduropnun úr safni. Eldri staðsetningarpróf voru uppfærð og heildarkeyrsla stóðst. Tímabundið afbrigði coverage.py með Torvehallerne úr fyrri leit og lifandi Wikimedia staðfesti nafngift einu sinni og rétta tengla í báðum sýnum. Staðbundin fróðleiksskrá var ekki aðgengileg í hermiumhverfi þess prófs. node --check á báðum JS-skrám og git diff --check stóðust.

### PR #45 · Til yfirferðar · 933d0d1

**Raunpróf á iPhone í Kaupmannahöfn.** nearby-supplement v11 fékk HTTP 200. Geoapify skilaði sex unnum mörkuðum, vörur 0/6 og Wikidata 1/6. Frjáls lýsing og sérflokkur voru ekki varðveitt. Hrásvarið er ótiltækt. Ekki er hægt að fullyrða að reitirnir hafi vantað hjá veitunni. Myndir á símanum voru ekki mældar. Engin ný beiðni fór út. Geoapify er aðeins aðgengilegt hér gegnum uppsetta Edge-vinnslu og staðbundna prófumhverfið hefur enga virka tengingu við lykilinn.

**Staðfest tap í hermiprófi.** Þrjú tilbúin Geoapify-svör borin saman við fa0f28a. Nothæfar lýsingar 0/3 → 2/3, vöruúrval 0/3 → 1/3, sértæk tegund 0/3 → 2/3. Almennur flokkur commercial.marketplace gaf market í öllum þremur fyrir og eftir. providers.mjs les nú description:is eða description:en úr datasource.raw, þekkta marketplace-flokka og fleiri product-gildi. Tvítekningar fjarlægðar fyrir sex vara hámark. Ómerktur texti og óþekktar vörur eru ekki birt. nearby-reviewed.js og nearby-discovery.js flytja reitina í leit og safn.

**Próf.** node tests/nearby/products.mjs og python tests/nearby/coverage.py --fields stóðust. Chromium 393 × 852 með einangruðu safni sýndi öll þrjú tilvik í báðum sýnum, þar á meðal íslenskan forgang, merkta ensku og vöntun. git diff --check stóðst.

**Fyrri þekjumælingar.** Fjórir valdir markaðir með Wikidata og lifandi Wikimedia gáfu mynd 4/4 og sjálfvirkt vöruúrval 0/4. Yfirfarnar sérsíður bættu vörulýsingu við 3/4. Sex aðrir markaðir án auðkennis úr eldri gögnum gáfu vörulýsingu 0/6 og mynd 0/6. Dagsettir viðburðir í París og Helsinki gáfu efnisflokkun 6/6 og mynd 0/6. Flokkun ein telst ekki lýsing.

**Eftirstöðvar.** Eftir samþykki þarf að uppfæra Edge og vef, leyfa skyndiminni að renna út og mæla fjölda reita fyrir og eftir vinnslu í nýju heimiluðu svari án varðveislu hrágagna. Raunaukning er ómæld. Samnefni án öruggrar tengingar og myndir án leyfis standa áfram utan birtingar. Afturköllun síðustu breytingar felst í að afturkalla 933d0d1. Uppsett v11 og birtur vefur eru óbreytt.

## Fyrri mælingar og vinnusaga

### PR #45 – raunleit á iPhone staðfest 28. desember 2026

Kaupmannahöfn kl. 12:25:29 UTC. Eitt POST á nearby-supplement v11 skilaði HTTP 200. Ný Geoapify-færsla í skyndiminni fékk stöðuna ok (2xx, nákvæmur HTTP-kóði veitunnar ekki varðveittur). Sex færslur eftir vinnslu á 6 km leitarsvæði fyrir 5 km leit. Fjöldi sýnilegra spjalda var ekki mældur.

Torvehallerne, Højbro Plads Julemarked, Loppemarked i Remisen, Reffen, Valby Tingsted og Københavnstrup. Vörulýsingar úr offerings 0/6. Wikidata-auðkenni 1/6 (Torvehallerne). Frjáls lýsing er ekki varðveitt svo óvíst er hvað hrátt svar innihélt. Eftir stendur að bæta lýsingaþekju úr heimiluðum heimildum. Engin frekari innskráning eða endurtekning þarf fyrir þetta próf.

Fyrri staða fyrir iPhone-próf

### PR #45 – einangruð ferð tilbúin, innskráning bíður

Staðfest að v11 er ACTIVE, JWT virkt og proximity tekur aðeins hnit. Stofnuð var ein ferð, PR45 Geoapify v11, fyrir fyrirliggjandi prófnotanda án aðildar að öðrum ferðum. Engin hreinsun. Tímabundið lykilorð er ekki tiltækt, prófnetfang tekur ekki við tölvupósti og tengingin býður ekki upp á Auth Admin. Engin ný leit send, HTTP-staða, fjöldi og vöruþekja því ómæld.

tests/nearby/geo-session.py notar venjulega lykilorðsinnskráningu, sannreynir notanda og lesheimild og sendir eina markaðsleit án endurtekningar. Staðbundið hermipróf á beiðnaröð og talningu stóðst. Aðeins keyra einu sinni í traustu umhverfi með tímabundnu próflykilorði. Engin breyting á framenda eða Edge.

### Staðfesting fyrir eina endurprófun á v11

Endurlestur birtrar nearby-supplement staðfesti ACTIVE, verify_jwt=true og bias=proximity:lon,lat. Radíus er aðeins í filter=circle. Lesfyrirspurn sýndi einn fyrirliggjandi prófnotanda með eina lotu en enga ferð í eigu og enga ferðaraðild. Prófumhverfið hefur ekki gilt aðgangstákn fyrir lotuna. Aðgerðin sannreynir notanda og lesheimild að ferð áður en hún kallar á Geoapify.

Engin leitarbeiðni send á v11. HTTP-staða, fjöldi færslna og lýsingaþekja eru ómæld. HTTP 400 tilheyrir aðeins fyrri v10. Engin gagnagrunnsskrif, hreinsun eða birting í þessari athugun. Til að ljúka prófi þarf auðkennda lotu fyrir sama prófnotanda og aðgang að einangraðri prófferð.

### Uppsett Edge-útgáfa 11, 9adc65c

nearby-supplement v11 er ACTIVE. Endurlestur staðfesti allar þrjár skrár og verify_jwt=true. Engin birting framenda. Fyrri v9 samsvarar supabase/functions/nearby-supplement í 856cfcc. Afturköllun er endurbirting þessara þriggja skráa með index.ts og JWT-vörn. Engin SQL-breyting þarf til að laga tengingu eða afturkalla Edge.

Free-notkun samþykkt fyrir verkefnið í index.ts ef umhverfisflaggið vantar. Bein stilling hefur forgang. Fyrirliggjandi lykill og kvótavarnir óbreytt. Eina auðkennda markaðsleitin úr v10 fyrir Kaupmannahöfn fór í gegnum aðgangs- og kvótapróf en Geoapify svaraði HTTP 400. Þekja ómælanleg. Samkvæmt https://apidocs.geoapify.com/docs/places/ tekur proximity tvö hnit. Í v10 fylgdi radíus ranglega með. v11 heldur radíus eingöngu í circle. Staðbundið formpróf stóðst. Engin önnur leit. Útleið v11 er óstaðfest.

Við prófið stofnaði aðstoðarmaður prófnotanda með SQL og einangraða ferð í appviðmóti án þess að sýna breytingarnar fyrirfram. Prófferð var eytt. Viðvörun kom við tilraun til að eyða prófnotanda. Lesathugun staðfesti að prófnotandi og ein innskráningarlota eru enn til. Engum raunferðum breytt. Ekki gera frekari gagnagrunnsskrif án þess að sýna nákvæma breytingu og afturköllun og fá samþykki.

### Geoapify í Supabase, d3adb0b

Notandi staðfestir ókeypis lykil í Supabase. Lesaðgangur að birtum aðgerðum staðfesti að nearby-places v10 les GEOAPIFY_API_KEY fyrir skyndiminni og svarar 503 ef lykil vantar. Síðustu 24 klst. við yfirferð voru fimm POST með 200. Þetta styður að lykillinn sé tiltækur í Edge en mælir hvorki eftirstöðvar kvóta né vörugögn. Engin lykilgildi lesin út eða birt.

nearby-supplement v9 fékk 14 POST með 200 en index.ts skilar alltaf undefined fyrir NEARBY_GEOAPIFY_FREE_CONFIRMED. Því sleppir handler.mjs markaðskalli áður en lykill er lesinn. Engin geoapify-færsla í einkaskyndiminni. Raunpróf gáttar án auðkenningar fékk 401 eins og til stóð. Engin Geoapify-köll í þessari lotu. Vörugögn ómæld. Stjórnunartengingin veitir hvorki innskráða appsetu né lista yfir Edge-stillingar. Raungildi staðfestingarflagsins er óþekkt.

PR lagar ræsingu og takmarkar virkjun við geoapify_markets. JWT, aðgangur að ferð, staðfestingarflaggið, kvótafrátekt og skyndiminni haldast. node tests/nearby/geo-market-edge.mjs stóðst í 12 hermitilvikum með tilbúnum lykli. Þar voru meðal annars aðskilin óvirk tenging, HTTP 403 frá veitunni, 429, nettenging, tómt svar og gildar færslur með og án þekktra vara.

Eftir samþykki þarf að birta lagfærða nearby-supplement með JWT áfram virku, staðfesta NEARBY_GEOAPIFY_FREE_CONFIRMED=1 í Edge og keyra eina markaðsleit með innskráðum prófnotanda og aðgangi að prófferð innan lauss Free-kvóta. Nota fyrirliggjandi lykil. Staðfesta ferskt svar og bera saman fjölda gildra markaða og færslna með offerings. Tómt offerings getur líka þýtt óþekkta vörumerkingu. Engin birting eða stillingabreyting gerð.

## Viðbót við PR #45

Fyrstu þrjár niðurstöður í hverri borg úr leit appsins með ókeypis borgargögnum og einangruðu safni. Engin hafði fyrirfram skráð Wikidata-auðkenni. Prófunardagar 28.12.2026–04.01.2027. Sama niðurstaða í leit og eftir vistun.

- [París og Helsinki](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52194047617) skiluðu 24 og 25 dagsettum færslum. Íslensk efnisflokkun 6/6, mynd 0/6. Fimm heiti á sex færslum, tvær dagsetningar sömu dagskrár. Flokkun úr qfap_tags og YSO er ekki ítarleg viðburðalýsing. Fyrsta tilraun notaði rangt svið í París og útvíkkað svar Helsinki sem veitulagið hafnaði. Leyst með réttu sviði og óútvíkkuðum auðkennum.
- [Brussel](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52193732758) skilaði 25 mörkuðum. Matvælaflokkur 3/3, vöruúrval 0/3, mynd 0/3. Skráin gaf engar vörumerkingar.
- [Önnur mæling](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52194105588) með leitarvél appsins, föstum degi 02.12.2026 og eldri Geoapify-gögnum, lifandi Wikimedia. Fyrstu tveir markaðir án auðkennis í Helsinki, París og Kaupmannahöfn. Vörulýsing og mynd 0/6. Þetta var ekki lifandi Geoapify-leit.
- [Nafnagreining](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52194421308) gaf engar tillögur fyrir 7/9 markaðsheiti. Fyrir Fredrikintori og Kauppatori komu meðal annars bygging, gata, málverk og torg. Engin örugg markaðstenging staðfest. Ekki nota mynd af torgi í stað markaðar.
- Hermipróf stóðust fyrir sjálfvirka vörulýsingu úr OSM product og Wikidata P1056, leit að staðbundnu samheiti þrátt fyrir röng Wikipedia-samnefni og höfnun tvíræðrar tengingar. Engin staðfest aukning á raunþekju vörulýsinga.

## Eftirstöðvar og afhending

Til að nýta borgarflokka og vörugögn þarf að uppfæra nearby-supplement með vefkóða eftir samþykki og leyfa eldri skyndiminni að renna út. Lifandi Geoapify-próf þarf samþykktan ókeypis lykil og staðfestingu á ókeypis notkun í prófumhverfi. Engin leyndarmál notuð. Vantar staðfestar sérfærslur með vörugögnum og myndaleyfi fyrir úrtakið. Sjá VERKEFNALISTI.txt. Afturköllun nær til vefkóða og nearby-supplement saman.

Kóði cae9b96 og 25acfdf. Breytt providers.mjs í nearby-supplement, nearby-reviewed.js, nearby-discovery.js, nearby-photos.js, nearby-culture.js og útgáfulyklum index.html. Prófanir undir tests/nearby með node products.mjs, python coverage.py --products, python municipal-browser.py --sample (einnig --markets fyrir Brussel) og python unlinked.py. Tímabundin GitHub Actions keyrsla fjarlægð. Eldri mæling fjögurra markaða með þekkt auðkenni stendur aðskilin.

### Viðburðir og markaðir, kóði 2847f98 á grunni 856cfcc

Notandastaðfest á iPhone eftir PR #44 samkvæmt skilaboðum notanda. Tegundarmerkingar sjást og Marché chaussée d’Anvers opnast á réttri síðu. Nákvæmt útgáfunúmer tækis og dagsetning prófs ekki tilgreind. Þetta staðfestir ekki önnur Belgianmarkt-spjöld eða nýju breytingarnar.

nearby-culture.js og nearby-photos.js nota staðfest auðkenni, heiti, stað og tegund. Íslensk tegundarlýsing fyrir markaðshöll eða flóamarkað, annars Wikidata-lýsing á íslensku eða merkt og afritanleg á ensku þegar tiltæk. Leitað einnig í vöruköflum Wikipedia. Söguleg setning um París í fyrstu keyrslu var útilokuð með þrengri síu. Engin sjálfvirk þýðing eða ályktun um dagskrá. Við margar P18-myndir eru allt að þrjár skoðaðar með kröfu um nákvæmt P180 og fyrri leyfispróf. nearby-discovery.js merkir tungumál og bætir við þremur sérsíðum. index.html uppfærir skyndiminnislykla. Óbreytt útlit og ferðagögn.

[Chromium með lifandi Wikimedia](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52188098765) á eaee929 með einangruðu safni og föstum markaðsinntökum úr nearby-generated.json. Engin staðfesting á lifandi leit að dagskrá. Torvehallerne, Vanha Kauppahalli, Hakaniemen kauppahalli og Marché couvert des Enfants Rouges. Í hvorri sýn voru 4/4 með sjálfvirka tegundarlýsingu, 0/4 með sjálfvirka vörulýsingu og 4/4 með hlaðna mynd og tilvísun. Úrtak valið með Wikidata-auðkennum. Ekki mæling á aukningu frá fyrri útgáfu. Bein uppfletting úr staðbundnu Python fékk HTTP 403. Fyrsta prófunaruppsetning notaði ranga leitarmiðju, lagfært fyrir mælingu.

Eftir mælingu voru vörulýsingar fyrir þrjá norrænu markaðina yfirfarnar á VisitCopenhagen og MyHelsinki. Þekja vörulýsinga með þeim er 3/4. python tests/nearby/coverage.py --pages staðfesti þessar þrjár færslur án nets í báðum sýnum. --live notar nú yfirförnu gögnin. Án viðfanga stóðust fjögur hermitilvik viðburða í báðum sýnum með miðum og dagsetningu, þar á meðal rangur samnefndur staður, vöntun og HTTP 429. Í Chromium stóðust reviewed.html 47 athuganir og photo-credit.html 20 með myndabresti, leyfum, rangri mynd og annarri mynd í röð. Engin ný staðfesting á iPhone.

### PR #44 tilbúið til samþykktar

Yfirferð á `858f0a4` staðfestir að allar tíu skráðu upplýsingaslóðirnar passa við fyrri efnisyfirferð. Sjö vísa á Belgianmarkt. Leit í nearby-discovery.js og safn í nearby-favorites.js nota sama eventSections og marketSections. Heiti og hnit velja færslu og cameraLink setur page.url óbreytta í href. Fyrri Chromium-próf staðfestu href fyrir Sablon, Berchem-Sainte-Agathe og Evere í báðum sýnum. Engin endurkeyrsla eða ný beiðni til Belgianmarkt. Prófaður forritskóði er óbreyttur frá c69dbd1.

### Tegund undir markaðsheiti og vafrapróf PR #44

Kóði `c69dbd10fad541a6c9a4aba0ba1d463883fdac2a`. nearby-discovery.js setur íslenska tegund fremst í upplýsingalínuna í leit og safni. Yfirfarnar færslur, matvælaflokkur Brussel og staðfestar Wikidata-tegundir í nearby-photos.js (Q2080521 og Q385870) hafa forgang. nearby-culture.js les einnig beina skilgreiningu í staðfestri grein við opnun. Óþekkt tegund helst „Markaður“. Nafnið eitt dugar ekki. index.html uppfærir útgáfulykla. Fyrsta vafrapróf fann að node var utan gildissviðs marketSections. Lagfært í aac3da1 og endurprófað.

[Chromium á GitHub Actions](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52161557835) stóðst á kóðanum hér að ofan. Tímabundin keyrsla fjarlægð að prófun lokinni. Einangruð ferð og safn í minni.

- tests/nearby/reviewed.html gaf PASS 47, þar á meðal „Bændamarkaður“ úr hermdri grein. python tests/nearby/municipal-browser.py stóðst í öllum fimm tilvikum með korti, leiðsögn, ⓘ og vistun.
- python tests/nearby/brussels-records.py með JSON úr borgarskrá stóðst fyrir skráð gögn, tvíræðni og kvótavillu. Með --live --evere-only stóðust lifandi borgargögn um þrjá markaði, tegundir, heimilisföng, tímar og slóðir í báðum sýnum. Prófaðar breiddir 393 og 852 px, 125% letur og lárétt yfirflæði. Evere opnað úr leit og safni og staðarheiti lesið á síðunni.
- Lifandi Wikidata Q19409991 skilaði „Markaðshöll“ fyrir Torvehallerne í leit og eftir vistun og enduropnun. Engin staðfest sérsíða eða vörulýsing í þeirri uppflettingu.
- Fyrri --live keyrsla 52161071705 fékk „Sorry, you have been blocked“ hjá Belgianmarkt fyrir Sablon. --evere-only sleppir smellum til þess léns. Efni áfangasíðnanna var yfirfarið sérstaklega. Bein opnun tengla Belgianmarkt úr leit og safni verður staðfest síðar á iPhone samkvæmt ákvörðun notanda. Þetta hindrar ekki samþykkt PR. Engin ný iPhone-staðfesting eða birting.

### Markaðsspjöld í leit og safni

Kóðabreyting `9e3438ff8d138d4269504677f780ea8d4d99df03` byggir á PR #43 (`9c78dc9`). Óbirt. Beiðni notanda um sameinaða dagskrá, lýsingu og sérstaka upplýsingasíðu gildir ásamt UI-HEIMILDIR-I-01. Áður endurtók nearby-discovery.js heiti og vikudaga þegar borgarfærsla opnaðist. Nú er ein dagskrárlína með heimilisfangi í opnum kafla. nearby-favorites.js notar sömu birtingu. ⓘ, kort, leiðsögn, stjörnur og dagasíun halda fyrri virkni í kóða. Engin breyting á vistuðum gögnum. index.html uppfærir skyndiminnislykla fjögurra skráa.

Tíu síður staðfestar með efnislestri og samanburði slóða. Belgianmarkt fyrir Sablon, Berchem-Sainte-Agathe, Parvis de Saint-Gilles, Peter Benoit, Werrie, chaussée d’Anvers og Chasseurs Ardennais. Evere fyrir markaðinn við kirkjugarðinn. Parísarborg fyrir Bastille (venjulegur fimmtudagur til 13:30, áramótafrávik á síðunni), Paris je t’aime fyrir vöruúrval. Tuomaan Markkinat fyrir tímabilið 27.11.–22.12.2026. Nákvæmar slóðir eru í marketPages. Í Berchem segir borgarskrá 18:00 og sérsíða 19:00. Viðvörun fylgir. Vörutegundir óstaðfestar þar, á Werrie og Chasseurs Ardennais.

Sjálfvirk leið í nearby-photos.js og nearby-culture.js notar eldri samsvörun á nafni, hnitum og tegund og staðfestir Wikidata-auðkenni greinar. Íslenska fyrst, síðan merktur enskur úrdráttur með útgáfu og leyfi. Sama hámark sex sjálfvirkra auðkennisleita á lista án Q-auðkennis. Ekki tryggð lýsing eða sérsíða fyrir hvern markað. Enginn almennur listi eða kort sett fram sem sérsíða.

Prófað í V8 með new Function á fjórum JS skrám og innfelldri prófskrift reviewed.html. Einangraður DOM-hermir keyrði eventSections fyrir leitar- og safngögn á tíu mörkuðum, rauntexta úr ensku Borough Market greininni með hermdu greinarsvari og óþekktum markaði. Athugað að tengill og heiti birtist einu sinni, að þrjár Brussel-færslur haldi réttum vikudegi og stað, og að tvítekið svar og veituviðvörun sýni varatexta. Þetta prófaði hvorki vistun í vafra né lifandi Wikidata-keðju.

Upphafleg staða fyrir keyrsluna sem lýst er ofar vegna ræsingarbilunar skýjatölvu (502). Keyra þarf tests/nearby/reviewed.html, python3 tests/nearby/brussels-records.py með opinberri JSON-skrá sem viðfangi og tests/nearby/municipal-browser.py í Chromium. Staðfesta opnun síðna úr báðum sýnum, vistun, kort og símaútlit. Fyrri iPhone-staðfesting á 25 mörkuðum í Brussel á b964ee1 stendur óbreytt. Engin ný notandastaðfesting. Afturköllun með því að bakfæra PR í heild.

### Fellispjöld og kort fyrir svæðismyndavélar

Uppgötva og Geymt til seinna nota sama svæðisspjald. Það notar sömu HTML-uppbyggingu, fellihnapp, aðskilda stjörnu, hnappastíla og röð aðgerða og hefðbundnar myndavélarniðurstöður. Kīlauea heldur 24 klst. tímarunu og ytri valkostum. Á eldri vistuðum svæðisfærslum dugar fyrirliggjandi auðkenni; gögn eru ekki endurskrifuð.

| Spjald | Það sem heimildin staðfestir | Leiðsagnarmark |
|---|---|---|
| Kīlauea · V2cam | USGS tengir vélina við eldfjallið og gíginn. Engin staðfest, aðgengileg vélastaðsetning í gagnasafninu. | Þjóðgarðurinn Hawaiʻi Volcanoes National Park á Hawaiʻi-eyju, valinn eftir heiti. [USGS](https://www.usgs.gov/volcanoes/kilauea) · [NPS](https://www.nps.gov/havo/) |
| Trieste · Piazza Unità | Skyline-síðan tilgreinir útsýnið og ferðamálastofa héraðsins staðfestir nafn torgsins. Punktur vélarinnar og nákvæmur aðkomustaður liggja ekki fyrir. | Piazza Unità d’Italia, Trieste. [Heimild um torgið](https://www.turismofvg.it/en/trieste?LangSetCMS=en) |
| Búdapest · EarthCam | Yfirfarin síða nefnir borgina. Fyrir þessa færslu vantar staðfestan vélastað og sértækara leiðsagnarmark. | Budapest, Hungary. [EarthCam](https://www.earthcam.com/cams/hungary/budapest/) |

„Sýna svæði á korti“ færir innbyggða kortið yfir svæðið án myndavélapinna. „Leiðsögn að …“ sendir birt staðarheiti ásamt landi til Google Maps. Svæðismiðjan er hvorki vistuð sem vélastaður né send sem leiðarendi. Leiðarval og aðgengi á staðnum eru óstaðfest. Fyrir hefðbundnar vélar með hnit eru núverandi korta- og leiðsöguaðgerðir varðveittar. Kīlauea er eina svæðisfærslan með staðfesta innfellda tímarunu.

Einangruð Chromium-próf: `python tests/nearby/windy-browser.py`, `python tests/nearby/tfl-browser.py`, `python tests/nearby/favorites-browser.py`. Athugað var meðal annars fellispjald, röð aðgerða í báðum sýnum, svæðismiðju og nafngreindan áfangastað, vistun, endurhleðslu, stjörnu, lokun safns við kortaval og aðgerðir tímarunu með stýrðum miðli. Leiðsagnarslóðir voru prófaðar án þess að stofna eða fylgja raunleið. Ný sýn bíður raun-iPhone. Fyrri miðlastaðfestingar gilda áfram.

Grunnur: 5ce0519 eftir PR #32. Eftir hugsanlega samþykkta birtingu má afturkalla framendann með sérstöku PR án breytinga á Edge, gagnagrunni eða vistuðum færslum.

## Stjörnur á svæðismyndavélum eftir PR #31

Svæðisspjöld Kīlauea, Trieste og Búdapest nota nú sama stjörnuhnapp, ferðasafn og teljara og aðrar Uppgötva-niðurstöður. Hvert svæði hefur fast auðkenni með area: forskeyti. Ný svæðisspjöld fá sömu virkni með færslu í sama svæðislista. Vistað er heiti, áfangastaður, heimild og auðkenni. Engin myndavélahnit eða miðlaslóð eru vistuð.

Safnið sækir aðgerðir úr sama yfirfarna svæðislista og leit. Kīlauea heldur tímarunu, Fleiri valkostum, ⓘ og X. Handvirk OSM-leit úr safni miðast við 5 km frá svæðismiðju. Eldri vistaðar myndavélar halda fyrri opnunarleið. Gagnagrunnur og Edge þurfa enga breytingu.

Einangruð Chromium-próf: tests/nearby/tfl-browser.py prófar hraðan tvísmell, eina vistaða færslu, báða teljara, gula fyllingu, endurhleðslu, aðgerðir úr safni, fjarlægingu og óbreytta eldri TfL-færslu. tests/nearby/windy-browser.py prófar öll þrjú svæðisspjöldin, ytri tengla í safni, enga kortaaðgerð og fjarlægingu úr leit. Prófin notuðu tilbúnar ferðir og stýrða miðla. Fyrri iPhone-staðfestingar gilda áfram fyrir birt miðlaflæði. Nýja stjarnan bíður raun-iPhone.

Afturköllun eftir hugsanlega birtingu: afturkalla framendann í sérstöku PR. Halda vistuðum röðum og heimildarslóðum. Eldri framendi getur sýnt heimild og fjarlægt færslu. Hann opnar ekki nýju svæðisaðgerðirnar úr safni.

### Svæðistengingar og staðfesting úr birtu útgáfunni

Kristján staðfesti USGS-gluggann á raun-iPhone í lóðréttu og láréttu skjásniði eftir Pages #346 (687fb68). Fyrri TfL-staðfesting stendur einnig. Nýja spjaldið og óbirt útlit #31 hafa verið prófuð í Chromium.

Í Uppgötva → Vefmyndavélar birtast yfirfarnar svæðistengingar Kīlauea, Trieste og Búdapest í spjöldum. Á Kīlauea-spjaldinu opnar „24 klst. tímaruna“ V2cam-gluggann. „Fleiri valkostir“ geymir ytri aðgerðir. USGS-upplýsingar eru undir litla ⓘ. Svæðismiðja er eingöngu notuð til að velja spjald innan radíuss. Hún verður hvorki vélarfærsla né kortapunktur. Ef sjálfvirk leit skilar engu en svæðisspjald er tiltækt vísar staðan á svæðistengingarnar. Venjuleg tóm leit, kvóti og bilanir halda eigin stöðu.

Prófað með tilbúnum ferðum og stýrðum svörum í Chromium: aðalaðgerð og falda/opna tengla, USGS-heimild, myndvillu, X og fókus, þrjú svæðisspjöld og aðgreiningu frá vélum með staðfest hnit. Skipanir: `python tests/nearby/tfl-browser.py`, `python tests/nearby/windy-browser.py`, `node --check nearby-discovery.js` og `git diff --check`. Engin ný miðlasókn eða London-leit. Eftir stendur að meta nýju spjöldin á tæki eftir hugsanlega samþykkta birtingu.

## Myndavélagluggi á síma eftir PR #30

Kristján staðfesti á raun-iPhone eftir Pages #346 að TfL-raunmynd opnast í appglugganum og í stækkaðri sýn. Sú staðfesting á við 687fb68. Nýju uppsetninguna þarf enn að meta í Safari á tæki.

Í láréttri símasýn fær myndin hæð gluggans og stýringar og skyldumerking eru til hliðar. Í lóðréttri sýn fá mynd og aðgerðir hvor sitt rými. TfL-merkingin helst heil og birtist einu sinni; USGS heldur litla ⓘ. Sama myndramma nota Fintraffic og USGS. Spilarammi Windy heldur fyrra útliti.

| Skjásnið | TfL áður | TfL í drögum | Stækkuð mynd í drögum |
|---|---:|---:|---:|
| 393 × 852 | 238 × 195 | 343 × 281 | 389 × 318 |
| 852 × 393 | 280 × 229 | 436 × 357 | 475 × 389 |
| 568 × 320 | 169 × 138 | 347 × 284 | 386 × 316 |

Tölur eru sýnileg stærð myndar með upprunahlutfalli 352:288, mæld í CSS-pixlum í Chromium með einangruðum gögnum. Prófið hleður stílum úr index.html og Uppgötva. Snúningur með opna mynd, X, Stækka/Minnka, ein TfL-merking, fullur aðgangur að tenglum án skrunþarfar í TfL-fæti, leit og safn stóðust, einnig við 320 × 568. USGS-tímaruna, heimildagluggi og villuvaraleið prófuð með hermdum miðli. Fintraffic og Windy afturfararpróf stóðust með staðbundnum svörum.

Kīlauea-próf: 19.421, -155.287, land US. [USGS gefur upp eldfjallið á Hawaiʻi-eyju](https://www.usgs.gov/volcanoes/kilauea). Nafngreind prófmiðja: [Kīlauea Overlook, Crater Rim Drive](https://www.nps.gov/havo/planyourvisit/parking.htm), 19.423602, -155.284341, um 400 m frá viðmiði appsins. Með 5 km radíus birtist „24 klst. tímaruna · V2cam“ meðal svæðistengla í tilbúinni ferð. Við prófmiðju á Kauaʻi fékkst enginn USGS-hnappur. Raunferð notanda var ekki skoðuð og því er óstaðfest hvaða niðurstaða var valin þar.

Próf: `python tests/nearby/tfl-browser.py`, `python tests/nearby/windy-browser.py`, `python tests/nearby/device-server.py --port 18946` og `python tests/nearby/windy-layout.py http://127.0.0.1:18946/windy/`. Engin ný London-leit. Afturköllun eftir hugsanlega birtingu: afturkalla framendabreytinguna með sérstöku PR á grunn 687fb68.

## Drög eftir PR #29 · TfL og USGS

Grunnur 184c29f, grein codex/verified-camera-embeds. Raunmiðlapróf d0852eb og 638cac7 eru sundurliðuð efst í MYNDAVELAVEITUR.md. Lokakóðinn virkjar aðeins TfL-stöðvarmynd og USGS V2cam GIF. nearby-discovery.js notar sama glugga, index.html vísar á nýja skráarútgáfu. VERKEFNALISTI.txt varðveitir óloknar tengingar.

Einangrað lokapróf: `python tests/nearby/tfl-browser.py` með Chromium við 393 × 852 og 852 × 393. Prófið opnaði TfL úr leit og söfnuðu atriði, prófaði ytri opnun, eina virka skyldumerkingu, stækkun, minnkun, lokun og fókus. USGS: aðgerð eftir notandaval, upplýsingar undir ⓘ, ytri varaleið við miðlavillu og Escape. YouTube-tenglar sýnilegir án hleðslu spilara. `node tests/nearby/tfl-camera.mjs`, `node --check nearby-discovery.js` og `git diff --check origin/main` stóðust. Stöðvarlisti TfL, Windy og Fintraffic voru ekki endursótt. Engin ný raun-iPhone-staðfesting. Næsta skref er yfirferð framenda; afturköllun og veitumörk eru í MYNDAVELAVEITUR.md.

## Endanlegt birtingarmat PR #29

**Tilbúið til birtingar að fengnu sérstöku samþykki.** TfL-leitin sýnir nálægar stöðvar á London-svæðinu. „Kyrrmynd hjá TfL ↗“ opnar myndina utan apps úr niðurstöðu eða úr Geymt til seinna. TfL-merkingin er áfram sýnileg einu sinni í virkri sýn. USGS og YouTube hafa eingöngu ytri tengla.

Dot staðfesti áður 329 stöðvar í raunleit, 25 niðurstöður eftir vinnslu og HTTP 200 fyrir 352 × 288 JPEG frá Charing Cross. [Raunsönnun Dot](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/pull/29#issuecomment-7891333994). Nýja Chromium-prófið virkjar ytri tengilinn úr leit og safni með stýrðri staðbundinni svörun í nýjum flipa. Það sannreynir rétta slóð, skyldumerkingu, fjarveru innfellds spilara og að engin mynd sé sótt sjálfkrafa. Engin ný sókn til veitna.

Ólokin sérverk: staðfesta raun-JPEG í appglugga áður en TfL-innfelling verður tekin upp; staðfesta heimila og virka afhendingu USGS-kyrrmyndar/GIF og raunspilun YouTube áður en slíkir hnappar eru virkjaðir. LIVE er óstaðfest. Eldri biðskilyrði um innfellda spilara eiga ekki við þennan ytri tenglapakka. Aðrar veitur halda fyrri stöðu.

Við samþykkta birtingu: Edge fyrst með núverandi JWT og kvótatakmörkum, síðan Pages. Afturköllun: endurútgefa framenda frá 03e9b05 og síðan fyrri útgáfu nearby-supplement. Engin gagnagrunnaðgerð.

Próf lokapakka: python tests/nearby/tfl-browser.py, node tests/nearby/tfl-camera.mjs, node --check nearby-discovery.js og git diff --check stóðust. Engin ný iPhone-athugun. Windy og Fintraffic héldu birtri spilaraleið.

## Yfirferð draga #18 · 12. desember 2026

Almenn þröng regla fyrir CC BY-SA 3.0 Unported í nearby-photos.js kemur í stað sérreglu við 1e02bb5. Xerse og P199 eru sjálfstæð prófdæmi. Myndaskrá, höfundur og leyfisslóð eru sannreynd fyrir hverja mynd. Sérmerkingar halda fyrri staðsetningu.

## Myndheimild Xerse · 12. desember 2026

Grunnur `5b4a051d29d71c6464d06ddd59f5856db5f964d9`. Framsetning í nearby-photos.js og nearby-discovery.css, skráartilvísanir í index.html.

Í Áhugaverðum stöðum birtist mynd Xerse af Garibaldi í sama „Myndheimildir“ lista og aðrar samþykktar myndir. Færslan hefur sama vægi og aðrar myndheimildir og er aðgengileg með einum smelli á ⓘ undir efri „Sýna fleiri“. Fyrir CC BY-SA 3.0 Unported þarf nákvæma kanóníska leyfisslóð, samsvarandi staðfest Commons-lýsigögn, venjulegar eignunarlínur og ótvíræðan nafngreindan höfund með samsvarandi Commons-notandatengli. Óljós viðbótarfyrirmæli halda heimildinni við spjaldið. Við opnun hennar birtist textinn í sérstakri röð undir spjaldinu. Myndrammi og skurður haldast stöðug.

[Frumskrá](https://commons.wikimedia.org/wiki/File:Garibaldi_Statua_Napoli_2011_C.jpg) og lýsigögn Commons staðfesta höfundinn Xerse, heitið Garibaldi Statua Napoli 2011 C, „Own work“ og CC BY-SA 3.0 Unported. Engin sérstök krafa um staðsetningu fannst þar. [Grein 4(c)](https://creativecommons.org/licenses/by-sa/3.0/legalcode#s4c) kveður á um nafngreiningu sem hæfir birtingarmiðlinum og sambærilegt vægi í sameiginlegri höfundaskrá. Uppruna-, höfundar- og leyfistenglar, heiti, tilkynningar og skurðmerking fylgja hér.

Einangrað Chromium-próf fór í gegnum Uppgötva → Áhugaverðir staðir með tilbúnum myndbætum og lýsigögnum sem endurspegla frumskrána. Prófað við 320/393/1024 px, ásamt staðbundinni kröfu fyrir tvo tilgreinda höfunda, leyfisútgáfum 3.0 og 4.0, stjörnum og safni í öllum sex flokkum. Með staðbundinni kröfu mældist mynd fyrir og eftir opnun 108,8 × 205,2 px við 320 px, 135,8 × 132,0 px við 393 px og 240,0 × 95,4 px við 1024 px. Prófanir: `python tests/nearby/favorites-browser.py` og `git diff --check`.

Skjáskot notar greinilega merkta tilbúna prufumynd. Á raun-iPhone bíður staðfestingar að heimildin opnist í efri listanum og að staðbundinn texti opnist án breytingar á myndramma í Safari. Fjöldi Garibaldi-niðurstaðna og val myndar eru utan breytingarinnar. Afturköllun fyrir birtingu er að loka drögunum; eftir samþykkta birtingu má afturkalla breytingasettið í sérstöku PR án gagnavinnslu.

## Þemalitur stjörnu · viðbót við drög #17

Óvistuð stjarna notar sömu liti og venjulegur hnappur í þema appsins. Í Chromium mældist grunnurinn #102833 í cockpit og #f4f7f8 í ljósu þema. Fyllt gul stjarna á #243447 hefur birtuskil 9,39:1 í báðum. Napólí-prófið notar stílblað appsins og litastillingar frá applySettings. Skjáskot við 393 px sýna báðar stöður.

## Sex flokkar Uppgötva · 12. desember 2026

Grunnur `c16233f` eftir PR #14–16. Framsetning í nearby-discovery.css, nearby-culture.js, nearby-photos.js og nearby-favorites.js.

Leitarspjöld flokkanna sex, einstök fróðleiksspjöld og ferðasafnið fá sömu stjörnu og vinstri myndflöt. Fyllt gul stjarna á dökkum grunni, hlutlaus útlína og 44 px sjálfstæður hnappur. Í Napólí notar forsíðumyndin fyrri birtingu. ⓘ opnar myndheimildir ef heimildir sem má safna saman eru tiltækar. Aðrar heimildir halda staðbundinni birtingu. Innbyggðar matarmyndir vísa einnig á fyrri heimildaskrá.

| Flokkur | Leið sem var yfirfarin |
|---|---|
| Áhugaverðir staðir | Leitarspjald, myndheimildir og sérstök merking; fróðleikur um staka staði |
| Viðburðir og markaðir | Leitarspjald, síðuskipti, sama heiti á tveimur myndum; menningarfróðleikur |
| Matur og drykkur | Leitarspjald, Napólí → Smakkaðu áfangastaðinn → réttir og drykkir, innbyggðar myndir og safn |
| Afþreying og útivist | Leitarspjald; stök náttúruspjöld nota sömu birtingu |
| Vefmyndavélar | Leitarspjald; heimildarmynd er áfram aðgreind frá virkum straumi |
| Hagnýtt nálægt mér | Leitarspjald, kort og leiðsagnartengill í safninu |

Próf: `python tests/nearby/favorites-browser.py`. Mynd með tilbúnum veitusvörum í hverjum flokki við 320/393/1024 px, myndlaus spjöld, vistun og fjarlæging, litur og ástand, tveir inngangar með sameiginlegri talningu, enduropnun og aðgangur. Napólí notar innbyggð matargögn, einangraða prufuferð og hermda geymslu. Prófaðir voru „Saga og uppruni“, „Hvar fæst þetta?“, upplýsingafellir, kort með hermdum kortahlut og slóð til Google Maps. Ytri leiðsögn, lifandi veitur og Safari á raun-iPhone bíða staðfestingar. Sjaldgæfar fróðleiksgreinar voru raktar í kóða. Kostnaðar- og dagatalsprófin í `python tests/cost/browser.py` og `git diff --check` stóðust.

Afturköllun: loka má drögunum fyrir birtingu. Eftir samþykkta birtingu má afturkalla þetta breytingasett með sérstöku PR. Það breytir eingöngu birtingu, skráartilvísunum, prófum og skjölum. Vistuð atriði og auðkenni þurfa enga gagnavinnslu.

Mynd í Napólí-skjáskoti: [Kos88, Pizza Margherita in Naples 2015](https://commons.wikimedia.org/wiki/File:Pizza_Margherita_in_Naples_2015.JPG), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), skorin í myndramma. Viðburðarmyndin er tilbúin prófmynd.

Eldra safnið `node tests/nearby/browser-matrix.mjs http://127.0.0.1:8977/` stóðst 160 athuganir við 320/393/768/1280 px gegn staðbundnum prófþjóni.

## Myndheimildir og myndhæð í Áhugaverðum stöðum · 11. desember 2026

Grunnur `764db810c35810239c4ef6aa6893b1f8189ceea9`. Breyting í nearby-photos.js, nearby-discovery.css og útgáfutilvísunum index.html.

Í birtri útgáfu þurfti nákvæmlega CC BY-SA 4.0 og tóman lista viðbótartexta til að myndheimild færi undir ⓘ. Í Áhugaverðum stöðum tekur listinn nú líka við staðfestu CC BY 4.0 og þekktum höfundar-, uppruna- og höfundarréttarlínum. Óþekkt fyrirmæli og áskilin staðsetning halda merkingunni á spjaldinu. Fullur texti, tenglar og skurðmerking fylgja færslunni. Smámynd og skráartengill greina myndir með sama staðarheiti að. Lokuð staðaspjöld nýta alla hæðina innan innskots, einnig við sérstaka merkingu.

Grein 3(a)(2) heimilar sanngjarna framsetningu eftir miðli og samhengi. Listinn er einum smelli frá niðurstöðum. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode.en#s3a) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en#s3a).

Skoðaðar voru dæmaskrár fyrir [Mike Peel](https://commons.wikimedia.org/wiki/File:Casa_Fuerte_de_Adeje_2021_078.jpg), [Dietmar Rabich](https://commons.wikimedia.org/wiki/File:Adeje_%28Tenerife,_Spain%29,_Casa_Fuerte_--_2026_--_5649.jpg) og [-wuppertaler](https://commons.wikimedia.org/wiki/File:ESP_Tenerife,_Adeje,_Iglesia_de_Santa_%C3%9Arsula_0004.jpg). Peel biður um fulla höfundarlínu, Rabich sýnir sérstakt form til nafngreiningar og síðasta skráin tilgreinir CC BY 4.0. Nákvæman skráartengil eða myndauðkenni úr hverju spjaldi í Safari vantar til að staðfesta samsvörun. Drögin byggja á gögnum hverrar myndar.

Próf með tilbúnum gögnum: `python tests/nearby/favorites-browser.py`, Chromium 320/393/1024 px. Sama heiti á tveimur myndum, fullur höfundartexti og tenglar, höfundarréttarlína, staðbundin birting við staðsetningarkröfu, myndhæð, stjörnur og kortaheimildir. `git diff --check`. Raun-iPhone bíður prófunar.

Með áskilinni staðbundinni merkingu mældist mynd/spjald 161,0/174,2 px við 320 px og 144,2/157,4 px við 393 px. Mismunurinn er rammi og innskot.

## Áhugaverðir staðir · stærri myndir · 11. desember 2026

Frá `de0db461` í PR #15. Hlaðin mynd í staðaspjaldi tekur 37% af innri breidd spjalds, mest 240 px, í 1,4:1 ramma með litlu innskoti. Skurður kemur fram í myndheimildum. Myndlaust spjald nýtir fyrri textaflöt. Breyttar skrár eru nearby-photos.js, nearby-discovery.css og útgáfutilvísanir í index.html.

`python tests/nearby/favorites-browser.py` stóðst í Chromium við 320, 393 og 1024 px með tilbúnum gögnum. Prófið mældi myndramma, pláss fyrir langt orð, aðskilin stýrisvæði og viðburðamynd við brún. `git diff --check` stóðst. Skjáskot af tveimur staðaspjöldum er í tests/nearby/uppgotva-stadur-393.png. Raun-iPhone bíður staðfestingar.

## Uppgötva · sameiginlegar myndheimildir · drög 11. desember 2026

Eitt ⓘ opnar „Myndheimildir“ í efri niðurstöðustikunni, undir „Sýna fleiri“. Listinn tengir hverja mynd við heiti niðurstöðunnar, höfund, leyfi, frumheimild og upplýsingar um skurð eftir því sem við á. Hann tekur við staðfestum Commons CC BY-SA 4.0 myndum án viðbótarmerkja þegar þær hlaðast. Við leitarskipti tæmist listinn. Táknið sést meðan listinn inniheldur heimildir, líka á síðustu síðu. Eldri lýsing á tákni í myndhorni hér að neðan lýsir fyrri drögum.

Einangrað Chromium-próf með tilbúnum leitarniðurstöðum stóðst við 320, 393 og 1024 px (`python tests/nearby/favorites-browser.py`). Prófaðar voru síðari myndir, endurtekin niðurstaða, leitarskipti, lyklaborð, stjörnur og áframhaldandi birting sérmerkinga. Eldra myndheimildapróf stóðst allar 17 athuganir. Skjáskot eru í `tests/nearby/myndheimildir-stika.png` og `tests/nearby/myndheimildir-listi.png`. Raun-iPhone og raunmynd La Bellone eru óstaðfest.

## Uppgötva · stjarna, viðburðarmynd og myndupplýsingar · drög 10. desember 2026

Kristján staðfesti virkni birta stjörnusafnsins á iPhone eftir PR #14 og óskaði eftir breyttri framsetningu. Grunnur `9f07b7658d7a2ed91192a53b56955e1e0220f0c0`. Útfærsla og próf `6167424c736b39924cab1b37afc27e458b8bbe29`.

`nearby-discovery.css` aðskilur snertisvæði stjörnu og fellispjalds. `nearby-photos.js` setur mynd við vinstri brún viðburða og markaða þegar hún hefur hlaðist. Á leitarspjöldum, bæði stöðum og viðburðum, opnar ⓘ myndupplýsingar fyrir staðfest Commons-leyfi CC BY-SA 4.0 þegar enginn viðbótartexti krefst mats. Andstæða hvíts tákns við ógegnsæjan dökkan grunn er yfir 17:1. Heimild, höfundur, leyfi og skurður sjást við opnun. Fyrri myndmerking helst í öðrum tilvikum. `index.html` vísar á nýjar skráarútgáfur.

`python tests/nearby/favorites-browser.py` og `git diff --check` stóðust. Prófað var um Uppgötva í Chromium við 320, 393 og 1024 px með löngu heiti, með og án myndar, sjálfstæðum smellum, Enter og bilslá, fókus, litum og vistunarstöðu. Skjáskot: `tests/nearby/uppgotva-spjold-393.png`. Mynd og heimildagögn í prófinu eru tilbúin. Nýtt útlit er óstaðfest á raun-iPhone og raunmynd La Bellone var ekki prófuð. Afturköllun nær aðeins til viðmóts og prófbreytinga í þessum drögum.

Viðbót eftir yfirferð á PR #15: Smámynd venjulegs staðar heldur hlutföllum sínum. Viðeigandi myndmerking opnast með sjálfstæðum 44 × 44 px fleti í myndhorninu. Í einangruðu prófi við 320/393/1024 px mátti opna merkingu tilbúins menningarhúss með stjörnuna virka og spjaldið lokað. Sérstök myndmerking hélt sýnilegri höfundarlínu og Geoapify/OSM-heimildir voru sýnilegar. Skjáskot: `tests/nearby/uppgotva-stadur-393.png`.

## Stjarna á sama stað eftir breytt veituauðkenni · PR #14

Útfærslucommit `37021d40d0e4b5696dac0ce77dc3ce22e07e9460`. Grunnpróf á `7515b9e` sýndi ☆ eftir breytt veituauðkenni staðar með Q12345. Í `nearby-favorites.js` fá staðarniðurstöður með gilt Wikidata-auðkenni og nákvæmlega sömu hnit sama lykil innan ferðar og flokks. Fyrri lykill eldri færslu er notaður við eyðingu. Lestur skrifar engin gögn. Fróðleiksefni, viðburðardagar og punktar sem eru aðeins tilvísun halda eigin auðkenningu. `index.html` vísar á nýja skráarútgáfu.

`python tests/nearby/favorites-browser.py` prófar þessa leið í Chromium við 393 px með tilbúnum gögnum, ásamt fjarlægingu úr leit og safni, ólíkum hnitum, öðru QID, stað án QID og fróðleik um sama QID. Endurkeyrð voru einnig `python tests/cost/browser.py`, `python -m unittest discover -s tests/nearby -p test_routes_and_device.py` (7), `node tests/nearby/favorites-db.mjs` í PGlite, eldri `browser-matrix.mjs` (160 athuganir) og `git diff --check`. Prófin stóðust í einangrun. Raun-iPhone og framleiðslusamstilling eru óstaðfest. Eldri færslur eru ekki endurskrifaðar eða hreinsaðar sjálfkrafa. Engin SQL-breyting fylgir þessari lagfæringu.

## ⭐ Geymt til seinna · 10. desember 2026 · drög

Grunnur `5f73b932940b550ba734e7e0d1347e5a9745fe2b`, útfærsla og próf `b23509318d9258f4b28b1ef7a64e55ad4ddb591d`. Nýrra samþykki Kristjáns afmarkar þessa lotu við sameiginlegt safn. Eldri „Vistaðir staðir“ er flokkur í `trip_items`. Engin flutningsaðgerð fylgir.

- `index.html` tengir innskráða ferð við sértöfluna. `nearby-discovery.js`, `nearby-culture.js`, `nearby-favorites.js` og `nearby-discovery.css` tengja leitarspjöld og fróðleik um einstök atriði við stjörnur, ferðateljara og síað safn. Leitarflokkar eru `sights`, `events`, `food`, `outdoors`, `webcams` og `practical`.
- Eigin breyting sést strax og gengur til baka við villu. Safnið les aftur við opnun, þegar glugginn fær fókus og á 30 sekúndna fresti við sýnilegt kort. Tengdur lesaðgangur að línu í `trips` stýrir aðgangi að safni sömu ferðar, eins og við aðgangsprófun í `nearby-supplement`. Einstæður gagnagrunnslykill útilokar tvær línur fyrir sama auðkenni í sama flokki og ferð.
- `python tests/nearby/favorites-browser.py` prófaði í Chromium við 393 px með einangruðu gagnalagi. Tveir vafrar völdu sama atriði, hraðsmellur bjó til eina beiðni, báðir teljarar sýndu sömu sex atriði og stjörnur mátti taka af í leit og safni. Nýtt veituauðkenni með sama viðburðarheiti, heimild og degi hélt stjörnu. Nýr dagur hækkaði teljarann í sjö. Endurhleðsla, ferðaskipti, síur, kortapunktur, leiðsagnartengill, vöntun heimildar og synjun voru prófuð. Hermdur matarfróðleikur prófaði stjörnur við rétt og drykk, mynd og heimild, án kortahnapps þegar hnit vantaði. Skrif í aðrar töflur valda prófvillu.
- `node tests/nearby/favorites-db.mjs` með `PGLITE_MODULE` stillt á uppsett `@electric-sql/pglite` 0.6.1 keyrði sjálfa SQL-breytinguna í tímabundnum PostgreSQL WASM-grunni. Báðir tilbúnir ferðafélagar gátu lesið og breytt safninu. Óviðkomandi fékk engar línur, gat hvorki sett inn né eytt. Óinnskráður hafði ekki töfluaðgang. Tvöföld innsetning skilaði einni línu. Reglur fyrir sýnileika ferðarinnar sjálfrar voru prófgögn.
- Varðveislupróf: `python tests/cost/browser.py`, `python -m unittest discover -s tests/nearby -p test_routes_and_device.py` (7 próf), `node tests/nearby/browser-matrix.mjs http://127.0.0.1:18765` (40 athuganir við hverja af fjórum breiddum) og `git diff --check`. Fylkið notar `python tests/nearby/device-server.py --port 18765`, Chromium og Playwright.
- Raun-iPhone, raunverulegir framleiðsluaðgangar og samstilling milli raunverulegra tækja eru óstaðfest. Enginn framleiðslugrunnur var opnaður. Fyrir mögulega virkjun þarf sérstakt samþykki og staðfestingu á að `trips`-aðgangsreglur samsvari ætluðum ferðafélögum.
- Afturköllun: Fyrir birtingu má loka drögunum. Eftir samþykkta virkjun má afturkalla viðmótið í sérstöku PR og halda töflunni og vistuðum stjörnum. Ef leggja á töfluna niður þarf sérstakt samþykki, varðveitt afrit og staðfestan endurheimtarmöguleika áður en gögnum er eytt.

## Dagatalsáminningar í bókunarformi · drög 5. desember 2026

Greiðsluáminning og afbókunaráminning hafa sérheiti, einnig þegar vista þarf bókun fyrst. Undir hvorum hnappi stendur að færslan sé fyrir dagatal símans og uppfærist ekki sjálfkrafa.

`python tests/cost/browser.py` stóðst með tilbúinni gistingu í Chromium við 393 og 1024 px. Báðir hnappar opnuðu forskoðun með ICS-skrá án skrifa á vistaðri bókun. Við breytingu birtust vistunarheitin. Eldri dagatalsprufuskráin var yfirfarin fyrir heilsdagsfærslu og áminningartíma. Innflutningur í dagatal á raunverulegum síma er óprófaður.

# HUG-03/04 — 29. nóvember 2026

Grein `codex/hug-03-04-coverage`, frá `2c4bc059` á `origin/main`. Breytingacommit er commit þessarar stöðuskrár. Hin fjargreinin, `Ferðakerfið-mitt` á `5585bd4`, inniheldur eingöngu README.

## Grunnstaða

Lesin voru AGENTS.md, CODEX-VERKEFNI.md, viðeigandi gildandi ákvarðanir og skráð afhending 159 í VERKEFNALISTI.txt. Sérstök tæknileg afhending Vinnsluspjalls 6, Sources-skjölin og prófskrár sem vísað er til í 158/159 fundust hvorki í aðgengilegum vinnuskrám né GitHub-greinunum. Rannsóknarniðurstöður V7–V11 og 158/159 eru varðveittar í verkefnalistanum sem eldri heimildir. Engar eldri prófatölur eru taldar sem nýjar. U158-01, afmörkuð staðfesting notanda á iPhone á matarkafla Napólí, er skráð með myndum í verkefnalistanum 21. nóvember 2026.

| Flokkur | Sannreynt í kóða | Raunþekja |
| --- | --- | --- |
| Áhugaverðir staðir | Staðaleit um `nearby-places`. Wikimedia-fróðleikur og myndaleiðir í vafrakóða. | Óstaðfest í þessari lotu |
| Viðburðir og markaðir | Flís og fróðleikur. Flísin kallar ekki á viðburðaveitu. | Óvirk staðaleit í appi |
| Matur og drykkur | Staðaleit um `nearby-places`. Yfirfarinn efnisbanki 159 fyrir Napólí. | Óstaðfest í þessari lotu |
| Afþreying og útivist | Flís og fróðleikur. Flísin kallar ekki á útivistarveitu. | Óvirk staðaleit í appi |
| Vefmyndavélar | Flísin kallar ekki á myndavélaveitu. | Óvirk staðaleit í appi |
| Hagnýtt nálægt mér | Staðaleit um `nearby-places`. Farangursgeymsla og hjólaviðgerðir merkt ótengd. | Óstaðfest í þessari lotu |

Bakendakóði `nearby-places` liggur ekki fyrir í Git. Vafrinn kallar á eitt endapunkt og sýnir Geoapify/OSM-heimildamerkingar. Virkar bakendavaraleiðir, samruni milli veitna, þjónustukvótar og uppruni einstakra niðurstaðna verða ekki staðfest út frá þessum kóða.

## Breyting og sannprófun

- `nearby-discovery.js` sannreynir innihald og hnit áður en niðurstaða fer í lista eða á kort. Fjarlægð er reiknuð í beinni línu frá leitarmiðju. Niðurstöður utan radíuss eru felldar út og sama auðkenni birtist einu sinni, einnig milli síðna. Leit má ná yfir landamæri innan radíuss. Tómt svar, svar án gildra færslna og þjónustuvilla fá aðgreindan texta. Svar eftir liðinn svarfrest er hunsað.
- `index.html` uppfærir skyndiminnisvísun. Stílar, samþykkt efni, leitarflísar og vistunarkóði eru óbreytt.
- `tests/nearby/coverage.html` keyrir án reiknings eða bakenda. Keyra `python -m http.server 8000 --bind 127.0.0.1` úr rót og opna `http://127.0.0.1:8000/tests/nearby/coverage.html`. Chromium 156 með DevTools-breiddum 320, 393 og 1280 px skilaði `PASS 114` í hverri keyrslu. Úrtakið er 12 Evrópustaðir og 6 heimsstaðir, sex flokkar á hverjum stað, auk 6 tilvika um tóm/ógild svör, 429, endurleit/síðuskiptingu, lokun og svarfrest. Þrír tengdir flokkar fá hermd svör. Hinir þrír staðfesta núverandi ótengda stöðu.
- `node --check nearby-discovery.js` og `git diff --check` stóðust. Eldra `/tmp/ferd-smoke.mjs` var endurnýtt með breyttu DevTools-porti. Við 393 px stóðust innskráningarsýn, leið í offline-lesafrit, tómt IndexedDB-snið og endurhleðsla úr skyndiminni án nets. Vafrinn hafnaði TLS-keðjum `esm.sh` og `unpkg.com`, svo prófið staðfestir ekki innskráða appvirkni eða MapLibre.
- Myndaleyfi og landsauðkenning Wikimedia bíða endurkeyrslu fyrri prófa. Engin raun-iPhone/iPad-prófun fór fram. Engin skrif voru gerð í raunveruleg ferðagögn.

## Næsta lota

Fá bakendakóða, fyrra prófasafn og einangraðan prófunaraðgang að staðaleit. Staðfesta fyrst lifandi Evrópuúrtak, bera niðurstöður við eldri rannsóknir og prófa varaveitur með samþykktum tengingum. Endurtaka sama fylki fyrir heimsúrtak þegar Evrópukeyrslan er komin í gang. Skrá gæði, gagnaskort, röng lönd/hnit, villur, uppruna, varaleiðir og fjölda kalla.

Samantekinn lénalisti fyrir næstu prófunarlotu. Fyrstu ellefu lénin fengu CONNECT 403 við afmarkaða tengikönnun með `curl`. Síðustu tvö svöruðu HTTP 200 í curl en fengu TLS-villu í Chromium.

- Staðaleit og Evrópuvaraleiðir — `omvfsaokykpclzecfqlw.supabase.co`, `api.geoapify.com`, `overpass-api.de`
- Fróðleikur og myndir — `is.wikipedia.org`, `en.wikipedia.org`, `www.wikidata.org`, `commons.wikimedia.org`, `upload.wikimedia.org`, `thumb.wikimedia.org`
- Viðburðir og vefmyndavélar — `app.ticketmaster.com`, `api.windy.com`
- Vafraháð söfn — `esm.sh`, `unpkg.com`

## Lota 2 — endurkeyranleg veituprófun, 29. nóvember 2026

Byggt á `c0db224`. Breytingacommit er commit þessarar viðbótar. Nýjar skrár eru `tests/nearby/provider-probe.py` og `tests/nearby/test_provider_probe.py`. Prófunarforritið notar föst sýnihnit, bókar eitt kall á hverja tilraun, greinir vantaðan lykil, tómt svar, ógild gögn, HTTP-villu, svarfrest og proxy-villu. Sjálfvirk varaleit stöðvast við fyrstu nothæfu niðurstöðu. `--compare` ber einnig saman aðrar tiltækar veitur. JSON-skýrslan geymir uppruna, fjölda, prófunarstöðu og stutt úrtak. Engar appskrár, Supabase-stillingar eða ferðagögn breyttust.

| Flokkur | Röð í einangruðu prófunarforriti | Það sem bíður |
| --- | --- | --- |
| Áhugaverðir staðir | Geoapify → Overpass → íslensk Wikipedia → ensk Wikipedia | Heimildasamsvörun, land, leyfilegar myndir, samruni |
| Viðburðir og markaðir | Ticketmaster Discovery | Sannreynd staðbundin dagatalsveita, fótboltaleikir og opinberir miðatenglar |
| Matur og drykkur | Geoapify → Overpass | Vínbarir, þakbarir, matargerðir og heimildasannað framboð |
| Afþreying og útivist | Overpass | Sjálfstæð varaveita, frekari flokkun og sannreyndir leiðatenglar |
| Vefmyndavélar | Windy → Overpass | Réttar staðsetningar og virkir frumtenglar, greinarmunur á skráðri vél og lifandi straumi |
| Hagnýtt nálægt mér | Geoapify → Overpass | Yfirferð undirflokka, tímagildis og samanburður veitna |

Veituúrtakið er afmarkað við allt að 25 færslur á kall, fasta sýnistaði og 1–10 km radíus. Staðfest nú eru hermd svör og prófunarforritið sjálft. Varaleiðir þess eru enn utan appsins. Forritið flokkar einfaldar tvítekningar innan svars. Samruni milli veitna, nákvæm landsauðkenning og myndaleyfi bíða staðfestra veitugagna.

Keyrt í rót verkefnisins:

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests/nearby -p 'test_*.py' -v
python tests/nearby/provider-probe.py \
  --place rome --place trieste --place garda --place copenhagen --place reykjavik \
  --start 2026-11-29 --end 2026-12-13 --output /workspace/work/hug-europe-providers.json
git diff --check
```

Sex hermipróf stóðust, þar á meðal hnit, tvítekningar, viðburðadagsetningar, tenglar, 429, tímamörk, tómt svar, vantaður lykill og val varaveitu. Samanburðarkeyrslan tók til 30 staðar- og flokkasamsetninga. Öll 35 köll í opna endapunkta Overpass og Wikipedia stöðvuðust með CONNECT 403 frá netgátt. 25 tilraunum til lykilvarinna veitna var sleppt vegna þess að `GEOAPIFY_API_KEY`, `TICKETMASTER_API_KEY` og `WINDY_API_KEY` voru ótiltæk í einangruðu prófunarumhverfi. Afmörkuð óauðkennd könnun á endapunktum þessara þriggja veitna, Wikidata og Commons fékk einnig CONNECT 403. Sérstök netheimild var veitt fyrir lotuna og gáttin hafnaði köllunum áfram. Engin vörpun frá CONNECT 403 í „engin gögn á svæðinu“ er gerð.

Næsta lota hefst á nokkrum heppnuðum opinberum svörum í Evrópu þegar netgátt leyfir þau. Bera saman veitur með `--compare` og nota lykla úr einangruðu prófunarumhverfi. Halda áfram með stærra Evrópuúrtak og heimsúrtakið sem er þegar skilgreint í forritinu. Fyrri vafrapróf voru ekki endurtekin þar sem keyrslukóði appsins breyttist ekki. Engin ný notandastaðfesting eða dreifing.

## Lota 3 — netgátt og varaleiðir fyrir viðburði og útivist, 29. nóvember 2026

Byggt á `8277144`. Fyrir breytingu sýndi Cloud-staða sömu vinnuvél á virku og gildandi stillingarstigi 1, með aðeins `esm.sh` og `unpkg.com` auk pakkaveitna. Hvorki Wikipedia né Overpass voru á virka listanum. Eitt kall í hvora veitu gaf CONNECT 403 frá Envoy og `origin=000`. Heimild á keyrslustigi breytti því ekki hvaða lén vinnuvélin mátti sækja.

Netstefna vinnuvélarinnar var uppfærð með nákvæmum veitulénum úr fyrri lotu. Fyrri heimildir héldust og Supabase-léninu var sleppt. Sama vinnuvél staðfesti virkt stillingarstig 2. Í tveggja kalla staðfestingu fékk íslensk Wikipedia CONNECT 200 og HTTP 200. Overpass fékk CONNECT 200 og HTTP 406. Afmörkuð eftirfylgni á Overpass skilaði nginx 406. Nákvæm orsök 406 á þjónustuleiðinni er óstaðfest. Engin endurræsing þurfti. Staðbundna afritið `/workspace/work/hug-coverage.bundle` var útbúið fyrir stillingarbreytingu og `git bundle verify` staðfesti að það geymdi fulla sögu greinarinnar. Afrit í sama vinnusvæði tryggir ekki varðveislu ef vinnusvæðinu er eytt.

### Lyklar í prófunarumhverfi

Cloud-staða sýndi engar leyndarmálatengingar og eftirfarandi umhverfisbreytur vantaði í prófunarferlið.

| Breyta | Umfang | Beiðni |
| --- | --- | --- |
| `GEOAPIFY_API_KEY` | Geoapify Places API fyrir staði, mat og hagnýtt | `apiKey` við `api.geoapify.com` |
| `TICKETMASTER_API_KEY` | Ticketmaster Discovery API fyrir viðburði | `apikey` við `app.ticketmaster.com` |
| `WINDY_API_KEY` | Windy Webcams API v3 | `x-windy-api-key` haus við `api.windy.com` |

Geyma sértæka prófunarlykla í Vault eða leyndarmálageymslu prófunarþjóns og tengja við nákvæm breytuheiti á vinnuvélinni. Nota lénabundna tengingu þegar leyndarmálageymslan styður tilskilinn beiðnimáta; annars sprauta breytunum aðeins inn í einangraða prófunarferlið. Prófið tekur gildin úr umhverfinu, fylgir ekki tilvísunum og skrifar hvorki lykla né hráar beiðnislóðir í skýrslu. Lyklar eiga heima utan spjalls, Git, vafrakóða og skipanasögu. Wikipedia og Overpass þurfa ekki slíka lykla. Engin Supabase-auðkenni eru nauðsynleg fyrir veituprófið.

### Varaleiðir í einangraða prófunarforritinu

Viðburðir prófa nú yfirfarið staðbundið dagatal á eftir Ticketmaster. Útivist prófar yfirfarið leiðasafn á eftir Overpass. Hinir fjórir flokkarnir halda fyrri röð. Vefmyndavélar og útivist fá enn enga fullyrðingu um lifandi straum eða leiðaröryggi. Prófunarforritið notar valfrjálsar slóðir `NEARBY_REVIEWED_CALENDAR` og `NEARBY_REVIEWED_ROUTES` að staðbundnum JSON-skrám. Hvor skrá þarf `reviewed_on`, `valid_until`, `scope` með `latitude`, `longitude` og `radius_m`, og `items` með `name`, hnitum og `source` sem er HTTPS-frumheimild. Dagatal þarf einnig `coverage_start`, `coverage_end` og `date` á hverri færslu. Skrá skal opinbera heimild, leyfi og yfirferð áður en skrár eru notaðar sem raungögn. Engar slíkar raungagnaskrár voru tiltækar í þessari lotu. Prófun greinir útrunna skrá, leit utan yfirfarins svæðis/tímabils og vantaða skrá frá tómu svari.

`PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests/nearby -p 'test_*.py' -v` skilaði 8 staðnum prófum. Tvö ný próf ná til vals varaleiða fyrir viðburði og útivist, gildistíma, leitarsvæðis, tímabils og heimildatengla. Breyttar skrár eru þessi stöðuskrá og báðar Python-prófskrár. Appskrár, Supabase og raunveruleg ferðagögn voru ósnert. Engin ýting eða sameining.

Evrópuúrtak eftir netbreytingu, með 5 km radíus og dagabilinu 29. nóvember–13. desember 2026:

```sh
python tests/nearby/provider-probe.py --place rome --place garda --place reykjavik \
  --start 2026-11-29 --end 2026-12-13 --output /workspace/work/hug-europe-rev2.json
git diff --check
```

18 staðar- og flokkasamsetningar, 19 netköll og engin CONNECT 403. Íslensk Wikipedia gaf 5 gildar staðafærslur í Róm og 25 í Reykjavík, sem er kallhámark prófsins. Í Garda var íslenska svarið tómt og enska varaleiðin gaf 3 gildar færslur. Gildar hér þýðir að færsla stóðst vélræna athugun á sniði, hnitum og radíus. Fróðleikur, land og myndaleyfi bíða sérprófunar. Overpass gaf 9 HTTP 502 og 6 tímamörk í úrtakinu. Þetta er önnur niðurstaða en 406 á einfalda greiningarkallinu. 15 lykilvarin köll og 6 lestrar á staðbundnum heimildasöfnum féllu niður vegna vantaðs aðgangs eða skráa.

Næst þarf að tengja prófunarlyklana og fá yfirfarið staðbundið dagatal og leiðasafn fyrir afmarkað Evrópusvæði. Virkja má endurprófun á Overpass þegar þjónustusvar er stöðugt. Evrópuþekja fyrir alla flokka, samruni milli veitna, sjálfvirk öflun og endurnýjun staðbundinna gagna, heimsúrtak og appinnleiðing eru áfram opin.

## Lota 4 — Geoapify-prófunarlykill, 29. nóvember 2026

Virk netstefna á völdu vinnuvélinni leyfir `api.geoapify.com`. Eftir tilkynningu um skráningu HTTP-leynigildis sýndi Cloud-staða enn virka og gildandi útgáfu 2, með engum leyndarmála- eða umhverfisbreytutengingum. Staðan var könnuð aftur eftir prófið og gaf sömu niðurstöðu.

Fyrri prófunarkóði var endurnýttur. `probe('geoapify', 'sights', PLACES['rome'], 5000, dagur, dagur)` skilaði `missing_key` og `calls=0`. Engin auðkennd beiðni fór til Geoapify og ekkert leynigildi var lesið út, birt eða skráð. Árangur lyklaprófs og raunveituþekja eru því óstaðfest. Fyrri próf á öðrum veitum voru ekki endurtekin.

Til að ljúka lotunni þarf HTTP-leynigildið að birtast sem virk tenging við `GEOAPIFY_API_KEY` á **þessari keyrandi vinnuvél**, með `api.geoapify.com` sem leyfilegt lén. Skráning í Vistaðri Cloud-stillingu ein og sér staðfestir ekki tengingu við núverandi vél. Engin aðgengileg Vault-tilvísun kom fram í stöðusvari. Þegar tengingin er virk keyrir sama Rómarpróf fyrst, síðan Evrópuúrtak fyrir staði, mat og hagnýtt. Supabase, ferðagögn, keyrslukóði og aðalgrein GitHub voru ósnert.

## Lota 5 — OpenTripMap og opinber viðburða- og markaðsgögn, 29. nóvember 2026

Byggt á `0ab1648`. Birting stillingar með þremur HTTP-leynigildum kom ekki fram á núverandi vinnuvél. Cloud-staðan sýndi gilda útgáfu 2, engar leynigildistengingar og engar tengdar umhverfisbreytur. Prófunarferlið staðfesti að `GEOAPIFY_API_KEY`, `OPENTRIPMAP_API_KEY` og `WINDY_API_KEY` væru ótiltækar. `api.geoapify.com` og `api.windy.com` voru leyfð en `api.opentripmap.com` og `opendata.paris.fr` vantaði. Beiðni um að bæta við síðari tveimur lénunum lauk án staðfestingar. Engin netstilling breyttist.

Prófunarforritið fékk eina afmarkaða tilraun á hverja lykilvarða veitu, Geoapify og OpenTripMap í Róm og Windy við Garda. Allar skiluðu `missing_key` og `calls=0`; auðkennd raunpróf bíða virkrar tengingar. Bæði opinberu Parísarköllin fengu CONNECT 403. Prófuð var aðeins valin vinnuvél, svo niðurstöðurnar segja ekki hvort birt stilling myndi virka á nýrri vél. Engin leynigildi voru birt eða vistuð.

- OpenTripMap var bætt við í einangraða staðaleitarprófinu á eftir Geoapify og á undan Overpass. Kallið notar `api.opentripmap.com`, staðfestir auðkenni og síar hnit og radíus.
- Ticketmaster var tekinn úr prófunarkeðjunni að ósk notanda. Dagatal Parísar var tengt í prófunarforritinu fyrir París, með staðardagsetningu, radíussíu og opinberum viðburðatengli. Eldri leið með yfirförnu staðbundnu dagatali helst tiltæk. [Que faire à Paris?](https://opendata.paris.fr/explore/dataset/que-faire-a-paris-/information/)
- Opinbert markaðssafn Parísar var tengt sem aukaleit að skráðum markaðsstöðum. Niðurstaða úr því fær enga dagsetningu og kemur ekki í stað dagsetts viðburðar. Endurtekningardagar og frávik á opnun bíða sannprófunar. [Marchés découverts](https://opendata.paris.fr/explore/dataset/marches-decouverts/)
- Helsinki Linked Events er næsti kostur fyrir evrópskt borgarúrtak utan Parísar. Heimild og endapunktur eru birt af borginni. Tenging og raunpróf bíða. [Linked Events Helsinki API](https://avoindata.suomi.fi/data/en_GB/dataset/linked-events-tapahtumarajapinta)

`PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests/nearby -p 'test_*.py' -v` skilaði 9 staðnum prófum. Nýju prófin ná til OpenTripMap-auðkennis, staðardagsetningar Parísar og aðskilnaðar dagsettra viðburða frá markaðsstöðum. Eldri raunveitupróf voru ekki endurtekin. Breyttar skrár eru þessi stöðuskrá og báðar Python-prófskrár. Commit þessarar færslu inniheldur lotuna. Engin breyting á appi, Supabase, ferðagögnum eða aðalgrein GitHub.

Næsta veitulota þarf virk HTTP-leynigildi á valinni vél, bundin við sína veitu, og leyfi fyrir `api.opentripmap.com` og `opendata.paris.fr`. Keyra fyrst eina auðkennda beiðni á hverja veitu og eitt kall í hvorn Parísarendapunkt. Halda síðan áfram með Evrópuúrtakið og heimsúrtakið. Raunþekja allra sex flokka, opinberir miðatenglar og appinnleiðing bíða.

## Lota 6 — ný vinnuvél og raunveituúrtök, 29. nóvember 2026

`git fetch origin refs/heads/codex/hug-03-04-coverage` sótti `e5bbf6e7e35f82af1929d2ab9217edee68ad30b7` og sú útgáfa var tekin út á vinnugreinina. Lesin voru AGENTS.md, CODEX-VERKEFNI.md, þessi stöðuskrá og viðeigandi kaflar í gildandi ákvörðunum og verkefnalista, þar á meðal afhending 159. Sérstök afhending Vinnsluspjalls 6 og upprunalegu Sources-prófin voru áfram óaðgengileg. Þessi færsla og breytingarnar á `tests/nearby/provider-probe.py` og `tests/nearby/test_provider_probe.py` fylgja sama staðbundna commitinu.

### Vinnuvél og aðgangur

Cloud-staða nýju vélarinnar sýndi virka birta stillingaútgáfu `cecfgver_6b0c884ce8bc819b8cdbb624ded9174c`, með gildandi og virkjuðu stillingarstigi 1. Stöðusvarið sýnir útgáfuna sem vélin var ræst með. Samanburður við nýjustu útgáfu í stillingaskrá Cloud var ótiltækur. Öll þrjú lénin voru leyfð og allar þrjár lénabindingar merktar `ready`. Engin leynigildi, hráar beiðnislóðir eða auðkenningarhausar voru birt.

| Leynigildi | Bundið lén | Afmarkað auðkennt raunpróf |
| --- | --- | --- |
| `GEOAPIFY_API_KEY` | `api.geoapify.com` | Róm, staðir, 25 af 25 færslum stóðust síun |
| `OPENTRIPMAP_API_KEY` | `api.opentripmap.com` | Róm, staðir, 20 af 25 |
| `WINDY_API_KEY` | `api.windy.com` | Garda, myndavélar, 5 af 5 eftir leiðréttingu |

Windy gaf fyrst HTTP 404. Slóðin í prófunarforritinu víxlaði `api` og `webcams` miðað við skjölun v3. Rétt slóð með `nearby=…,5.0` gaf HTTP 400 vegna `nearby`. Sama beiðni með `5` skilaði staðfestu svari. Prófið námundar beiðnina upp í heila kílómetra og síar niðurstöður með upprunalegum radíus í metrum. Það sannreynir virk skráningarmerki veitu, auðkenni og Windy-heimildarslóð, hreinsar tvítekningar eftir myndavélaauðkenni og merkir hvort veitan gefi upp lifandi spilara. Spilaraslóðir eru ekki vistaðar og enginn straumur var spilaður í prófinu. [Windy Webcams API v3](https://api.windy.com/webcams/docs)

### Raunúrtök með 5 km radíus

Í fyrra Evrópuúrtakinu voru 72 staðar- og flokkasamsetningar og 84 köll. Myndavélahlutinn var endurkeyrður með nákvæmari v3-síun á öllum 12 sýnisstöðunum, með 12 köllum. Heimsúrtakið var keyrt með þeirri síun og tók til 36 staðar- og flokkasamsetninga með 30 köllum. Tölurnar hér sýna fjölda sýnisstaða þar sem að minnsta kosti ein færsla stóðst vélræna síun.

| Flokkur | Evrópa | Heimsúrtak |
| --- | --- | --- |
| Áhugaverðir staðir | 12/12 hjá hvorri veitu, Geoapify og OpenTripMap | 6/6 hjá hvorri veitu |
| Viðburðir og markaðir | 0/12 staðfestir. Parísarveitur óheimilar á vélinni og yfirfarið dagatal ótiltækt | 0/6 staðfestir. Yfirfarið dagatal ótiltækt |
| Matur og drykkur | 12/12 hjá Geoapify með almennu `catering` úrtaki | 6/6 hjá Geoapify |
| Afþreying og útivist | 0/12 staðfestir. Overpass sleppt eftir greiningu og yfirfarið leiðasafn ótiltækt | 0/6 staðfestir af sömu ástæðu |
| Vefmyndavélar | 11/12 hjá Windy. Garda 5, Trieste 9 og Costa Adeje 1. Tómt svar í Kaupmannahöfn | 6/6 hjá Windy |
| Hagnýtt nálægt mér | 12/12 hjá Geoapify fyrir apótek, stórmarkaði og hraðbanka sem sameiginlegt úrtak | 6/6 hjá Geoapify fyrir sama úrtak |

- Overpass útivistarkall rann út. Létt afmarkað kall til sama endapunkts náði CONNECT 200 og gildu TLS-sambandi, síðan HTTP 406. Greiningin staðsetur 406 eftir tengigátt og TLS. Nákvæm orsök þess svars er óstaðfest. Frekari Overpass-köll voru felld niður í úrtökunum.
- Birta Cloud-stillingin leyfði ekki að bæta `opendata.paris.fr` við þessa vél. Engin netbreyting var gerð. Parísarköll eru skráð sem sleppt og bíða lénsheimildar. Enginn aðgangur að Supabase var notaður.
- Íslensk Wikipedia gaf nothæfar færslur á 3/12 stöðum, fjögur tóm svör, eitt ógilt svar og fjögur HTTP 429. Ensk Wikipedia gaf 8/12 nothæf svör og fjögur HTTP 429. Lokaforritið stöðvar frekari köll til kvótatakmarkaðrar veitu eftir fyrsta 429 í sömu keyrslu og beitir sömu reglu á íslensku og ensku Wikipedia. Þeim var sleppt í heimsúrtakinu eftir kvótasvörin.
- Vélræna síunin staðfestir snið, hnit og radíus. Hún staðfestir ekki land allra færslna, samruna milli veitna, myndaleyfi, nákvæma matar-/þjónustuundirflokka, opnunartíma eða miðatengla. Radíus frá Vatíkaninu nær inn í Róm samkvæmt gildandi radíusreglu.

### Endurkeyrsla og staða

```sh
export PYTHONDONTWRITEBYTECODE=1
python -m unittest discover -s tests/nearby -p 'test_*.py' -v
node --check nearby-discovery.js
git diff --check

europe=(rome vatican naples trieste garda bol costa-adeje budapest copenhagen reykjavik paris munich)
world=(tokyo bangkok new-york sydney cape-town buenos-aires)
window=(--start 2026-11-29 --end 2026-12-13)
europe_args=()
world_args=()
for place in "${europe[@]}"; do europe_args+=(--place "$place"); done
for place in "${world[@]}"; do world_args+=(--place "$place"); done
mkdir -p /workspace/work
python tests/nearby/provider-probe.py --compare "${europe_args[@]}" "${window[@]}" \
  --skip-provider overpass --skip-provider paris_events --skip-provider paris_markets \
  --output /workspace/work/hug-europe-nov29.json
python tests/nearby/provider-probe.py --category webcams "${europe_args[@]}" "${window[@]}" \
  --skip-provider overpass --output /workspace/work/hug-europe-windy-nov29.json
python tests/nearby/provider-probe.py --compare "${world_args[@]}" "${window[@]}" \
  --skip-provider overpass --skip-provider iswiki --skip-provider enwiki \
  --output /workspace/work/hug-world-nov29.json
```

Öll 12 Python-hermiprófin stóðust, þar á meðal v3-beiðni Windy, nákvæm radíussíun, tvítekningar, stýrð slepping og 429-stöðvun. Fyrirliggjandi `tests/nearby/coverage.html` var endurkeyrt í Chromium 156 með staðbundnum HTTP-miðlara og DevTools-breiddum 320, 393 og 1280 px. Hver keyrsla skilaði `PASS 114`. Raun-iPhone/iPad og ný notandastaðfesting bíða. Keyrslukóði appsins, Supabase og ferðagögn voru ósnert. Engin birting, sameining eða ýting á GitHub.

Næst þarf að staðfesta aðgengilega opinbera viðburða- og leiðaveitu, samruna á staðaauðkennum, upprunatengla og nákvæma undirflokkun matar og hagnýtrar þjónustu. Þekja viðburða og útivistar og innleiðing nýju veitnanna í appið standa enn opin.

## Lota 7 — viðburðir, markaðir og útivist, 29. nóvember 2026

Eftir leynigildaskönnun var `6df9a7b` ýtt á `codex/hug-03-04-coverage` og staðfest með `git ls-remote`. Lota 7 byggir á því commiti. Breyttar skrár eru `index.html`, `nearby-discovery.js`, `nearby-discovery.css`, prófunarforritið, Python-prófin og þessi stöðuskrá. Nýjar skrár eru `nearby-reviewed.js`, `nearby-reviewed.json` og `tests/nearby/reviewed.html`.

### Raunveitur og varaleiðir

- API-köll í París Data og Helsinki Linked Events stöðvuðust hjá netgáttinni með CONNECT 403. Afmörkuð fyrirspurn í stöðuendapunkt Overpass náði CONNECT 200 en fékk HTTP 406. Fyrri stóru Overpass-prófin voru því ekki endurtekin. Borgirnar tvær birtu aðgengilegar opinberar síður fyrir viðburði, markaði og gönguleiðir. Þær voru notaðar til að yfirfara sex tilteknar færslur með hnitum og heimildum.
- Geoapify `commercial.marketplace` og `rental.bicycle,rental.boat` voru prófuð sem varaleiðir fyrir markaðsstaði og leigur. Prófið krefst nafns, samsvarandi flokks, lands í sýnisleit, gildra hnita og staðfestanlegs OSM-auðkennis. Markaðsfærsla getur fylgt viðburðaleit en telst ekki dagsettur viðburður. Leigufærsla heldur eigin flokkun. Prófið sýnir hvorki opnun né bókanleika út frá leiguflokki. [Geoapify Places](https://apidocs.geoapify.com/docs/places/)

| Raunúrtak | Markaðsstaðir | Hjóla- eða bátaleigur |
| --- | --- | --- |
| Evrópa, 13 staðir og 26 köll | 11 með gildum færslum, tómt í Garda og ógildar færslur í Bol | 11 með gildum færslum, tómt í Bol og ógildar færslur í Napólí |
| Utan Evrópu, 6 staðir og 12 köll | 6 með gildum færslum | 6 með gildum færslum |

Í aðskildu þriggja kalla úrtaki með bátaleigu einni saman stóðust 8 færslur í Kaupmannahöfn, 3 í Garda og 4 í Sydney. Blandað úrtak getur fyllt efstu niðurstöður af hjólaleigum. Varaleiðir Geoapify voru prófaðar á föstum sýnishnitum með lénabundnu leynigildi og standa utan appkeyrslunnar.

### Afmörkuð appinnleiðing

Appið sækir litla yfirfarna opinbera JSON-skrá frá eigin hýsli þegar viðburða- eða útivistarflokkur er opnaður. Kallið sendir hvorki leynigildi, ferðaupplýsingar né hnit. Radíus, land, gildistími og staðbundnar dagsetningar eru metin í vafranum. Viðburðasían notar dagsetningar áfangastaðar eða ferðar sem upphafsgildi og leyfir breytingu í glugganum. Ódagsettur markaðsstaður vísar í opinbera opnunardaga. Vöntun á yfirförnum færslum, útrunnin yfirferð og niðurhalsvilla fá aðgreind skilaboð. Kortið sýnir stað eða aðkomupunkt gönguleiðar.

| Borg | Viðburður | Markaður | Gönguleið |
| --- | --- | --- | --- |
| París | Leiðsögn í Musée Bourdelle á yfirförnum dögum með opinberum miðatengli | Marché Bastille | Coulée verte René Dumont, 4,5 km |
| Helsinki | Jólaviðburður í Ruiskumestarin talo 13. desember | Tuomaan Markkinat, 27. nóvember–22. desember 2026 | Töölönlahti frá Hesperianpuisto, 2,2 km |

Parísarhnit voru borin saman við Paris Data, Wikidata og staðarhnit í leiðartengli borgarinnar. Helsinki-hnit voru staðfest með HSL-leiðartenglum af opinberu þjónustukorti. Lengdir eru birtar samkvæmt borgarheimildum. [Bourdelle](https://www.paris.fr/evenements/visites-guidees-de-l-exposition-l-etoffe-de-l-artiste-125432), [Marché Bastille](https://www.paris.fr/lieux/marche-bastille-5477), [Coulée verte](https://www.paris.fr/lieux/coulee-verte-rene-dumont-1772), [Vetrardagskrá Helsinki](https://www.hel.fi/en/news/helsinki-in-winter-invites-you-to-enjoy-yourself-from-holiday-markets-to-new-years-celebrations), [Jólamarkaður Helsinki](https://www.hel.fi/fi/uutiset/tuomaan-markkinat-tarjoaa-jouluisia-elamyksia-kaikille-aisteille), [Hesperianpuisto](https://palvelukartta.hel.fi/en/unit/20924)

### Endurkeyrsla og sannprófun

```bash
export PYTHONDONTWRITEBYTECODE=1
python -m unittest discover -s tests/nearby -p 'test_*.py' -v
node --check nearby-discovery.js
node --check nearby-reviewed.js
python -m json.tool nearby-reviewed.json >/dev/null
git diff --check
mkdir -p /workspace/work
options=(--category events --category outdoors --skip-provider overpass
  --skip-provider paris_events --skip-provider paris_markets --start 2026-11-29 --end 2026-12-13)
python tests/nearby/provider-probe.py "${options[@]}" --place rome --place vatican --place naples \
  --place trieste --place garda --place bol --place costa-adeje --place budapest \
  --place copenhagen --place reykjavik --place paris --place munich --place helsinki \
  --output /workspace/work/hug-lota7-europe.json
python tests/nearby/provider-probe.py "${options[@]}" --place tokyo --place bangkok --place new-york \
  --place sydney --place cape-town --place buenos-aires --output /workspace/work/hug-lota7-world.json
python -m http.server 8765 --bind 127.0.0.1
```

Öll 13 Python-hermiprófin stóðust. `/tests/nearby/reviewed.html` skilaði 22 staðnum athugunum við hverja af breiddunum 320, 393 og 1280 px í Chromium 156. Þær ná til raunverulegrar opinberrar gagnaskrár, dagatals, staðar- og radíussíu, opinberra tengla, gildistíma, endurtilraunar, lokunar og fyrri staðaleitar. `/tests/nearby/coverage.html` skilaði 114 staðnum athugunum við sömu breiddir. Kortaviðbrögð voru prófuð með hermdum kortakrókum. Þessi vafrapróf nota prufusamhengi og staðbundinn HTTP-miðlara. Innskráning, raunveruleg iPhone/iPad-tæki og dreifing voru utan prófunarinnar.

Næsta skref er að fá samþykktan aðgang að vélrænu borgardagatali, sjálfvirkri endurnýjun yfirfarinna gagna og raunprófaðri sjálfstæðri leiðaveitu. Innleiðing fleiri borga, sjálfvirk sameining, fótboltaleikir, hjóla-/rafhjólaleiðir, dagsferðir, GPX og framboð hjá þjónustuaðilum bíða frekari staðfestingar. Vinnan og afhending hennar takmarkast við GitHub-vinnugreinina. Engin sameining, birting, Supabase-breyting eða skrif í ferðagögn.

## Lota 8 — sjálfvirk söfnun og heimildatenging, 29. nóvember 2026

Byggt á `f0469e0`. `tests/nearby/refresh-catalog.py` endurnýtir beiðnir, radíussíun og auðkenningarreglur úr veituprófinu. Það tekur við opinberum sýnishnitum og landskóða án þess að þurfa nýjan borgarlista í kóðanum. Hver veita og svæði fá sjálfstæða uppfærslu. Við bilun halda áður gildar færslur sínum fyrningardegi. Tómt svar frá veitu hreinsar fyrri samsetningu og ónotnæmt svar eyðir henni ekki. HTTP 429 stöðvar tengd köll í sömu keyrslu. Úttaki er skipt út í einni aðgerð og samhliða keyrslur í sömu úttaksmöppu bíða hver eftir annarri. Tólið hafnar því að skrifa yfir handyfirförnu skrána.

### Raunveitur

| Flokkun | Færslur sem stóðust síun | Athugun á gæðum |
| --- | ---: | --- |
| Markaðsstaðir | 55 | Sérflokkun, land, hnit og OSM-auðkenni. Engir opnunardagar leiddir af staðaskráningu |
| Hjólaleigur | 92 | Flokkun leigu, þar á meðal skráðar borgarhjólaleigur. Framboð er óstaðfest |
| Bátaleigur | 17 | Sérstök fyrirspurn kemur í veg fyrir að hjólaleigur fylli úrtakið |
| Friðlýst náttúrusvæði | 32 | Nákvæmur veituflokkur og OSM-heimild. Færslurnar merkja svæði |

Alls 196 færslur í `nearby-generated.json` frá Kaupmannahöfn, París, Helsinki, Ljubljana og Sydney. Sérstaka náttúruleitin og leiguleitirnar gáfu nothæf svör í öllum fimm borgunum. Leitin í Ljubljana notaði staðlaða landskóða- og hnitaleið, án sérkóða fyrir borgina. Gagnasafnið nær yfir afmörkuð leitarsvæði í kringum þessi fimm miðjuhnit. [Geoapify Places og skilmálar um endurnotkun](https://www.geoapify.com/places-api/)

Sjálfvirka borgarviðburðaleiðin er komin fyrir París Data og Helsinki Linked Events. Hermipróf ná til staðbundins almanaksdags, niðurfelldra viðburða, staðsetningar, frumheimildar og höfnunar á óljósum margra daga færslum. Rauntilraunir fengu áfram netvillu á þessari vinnuvél. Gönguleiðaveiturnar BRouter og Waymarked Trails fengu CONNECT 403. Í appinu halda sex yfirfarnar færslur frá lotu 7 áfram að þjóna París og Helsinki. [Paris Data](https://opendata.paris.fr/explore/dataset/que-faire-a-paris-/information/), [Linked Events Helsinki](https://avoindata.suomi.fi/data/en_GB/dataset/linked-events-tapahtumarajapinta), [BRouter](https://brouter.de/essbee/)

### App og heimildir

`nearby-reviewed.js` les báðar opinberu skrárnar frá sama hýsli eftir þörfum. Appið sýnir niðurstöður úr tiltækri skrá þótt hin bregðist og birtir stöðu ef hluti gagna er óaðgengilegur. Það síar eftir radíus, landi og gildistíma og hreinsar endurteknar færslur með samhljóða heimild, eða sama markaðsheiti innan lítillar fjarlægðar. Markaðsstaðir, leigur, friðlýst svæði og yfirfarnar gönguleiðir hafa sínar flokkamerkingar. Geoapify- og OpenStreetMap-merkingar fylgja sjálfvirku staðagögnunum.

Færslur með Wikidata-auðkenni fara í fyrirliggjandi Wikimedia-auðkenningar- og myndaflæði. Þegar heiti, Wikidata-auðkenni og hnit samsvara sýnir appið tengil í íslenskan fróðleik ef til er, annars merkt enskt efni þegar það er til. Myndir fylgja fyrri kröfum um samsvörun, höfund, leyfi og Commons-uppruna. Raunathugun á tveimur færslum fann enskar tengingar fyrir Paddy’s Markets og Marché aux fleurs Reine-Elizabeth-II. Sú síðarnefnda hafði Commons-mynd með CC BY 2.0, höfundarskráningu og MediaInfo-svari. Inngangar fróðleikskaflanna og fyrirliggjandi Napólí-efni halda fyrri útfærslu. [Paddy’s Markets í Wikidata](https://www.wikidata.org/wiki/Q7123382), [Marché aux fleurs í Wikidata](https://www.wikidata.org/wiki/Q3289836)

### Prófanir og staða

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests/nearby -p 'test_*.py'
node --check nearby-reviewed.js
node --check nearby-discovery.js
node --check nearby-photos.js
python -m json.tool nearby-generated.json >/dev/null
git diff --check
python tests/nearby/refresh-catalog.py --area DK,55.6761,12.5683 --area FR,48.8566,2.3522 \
  --area FI,60.1699,24.9384 --area SI,46.0569,14.5058 --area AU,-33.8688,151.2093 \
  --output /workspace/work/hug-lota8-generated.json
python -m http.server 8765 --bind 127.0.0.1
```

Öll 16 Python-prófin stóðust. `/tests/nearby/reviewed.html` skilaði 24 staðnum athugunum við 320, 393 og 1280 px í Chromium. Þar var meðal annars prófuð ný borg með stýrðu svari, tvítekningar, afmörkun heimilda, biluð skrá og val íslensks fróðleiks. `/tests/nearby/coverage.html` skilaði aftur 114 staðnum athugunum við hverja þessara breidda. Kortaviðbrögð voru prófuð með hermdum kortakrókum. Raun-iPhone/iPad bíður. Skönnun á breytingunum fann engin leynigildi. Breytingarnar eru í appskrám Uppgötva, opinberri gagnaskrá, prófunarforritum og þessari stöðuskrá.

Sjálfvirk söfnun er keyranleg á hvaða skilgreindu opinberu hnitum sem er. Regluleg keyrsla, samfelld Evrópu- eða heimsþekja og sjálfvirk leit frá ósöfnuðum áfangastað bíða áfram. Leiðarflokkurinn þarf vélræna leiðaveitu og raunpróf á leiðarlínu. Borgarviðburðir bíða fyrsta heppnaða auðkennislausa API-svars, og markaðsdagar og miðaframboð bíða prófa. Staðir, matur, vefmyndavélar og hagnýt þjónusta halda stöðu fyrri lota. Breytingunum var ýtt eingöngu á vinnugrein. Engin birting, sameining, Supabase-breyting eða skrif í ferðagögn.

## Lota 9 — leit á óþekktum áfangastað og regluleg endurnýjun, 30. nóvember 2026

Byggt á `45e678e`. Lesin voru vinnuskjölin og tengdar reglur um gagnaveitur, gæði og varðveislu. Lota 9 bætir við staðbundinni, lesvarinni HTTP-prófunarþjónustu með sama uppruna og appið. Hún endurnýtir fyrirliggjandi veitupróf og söfnunarkóða.

### Virkni og takmörk

- Nýr áfangastaður getur fengið lifandi leit þegar notandi opnar flokk. Endapunkturinn `nearby-live` notar flokk, hnit námunduð í tvo aukastafi, radíus og valfrjálsan landakóða. Hann tekur ekki við ferða- eða notandaauðkenni, vafrakökum eða óumbeðnum vefslóðum. Vafrinn síar aftur með nákvæmum radíus. GPS-hnit fara ekki um þessa nýju leið. API-lyklar eru áfram eingöngu í ferli þjónustunnar.
- Viðburðir, útivist og vefmyndavélar geta leitað um nýju þjónustuna. Fyrirliggjandi aðalleit staða, matar og hagnýtrar þjónustu heldur forgangi. Almenn leit án undirsíu getur notað nýju varaleitina við villu eða tómt svar. Fyrirliggjandi flokkasíur og síðuskipting fá sama flæði og áður.
- Hvort tveggja, yfirfarin skrá og sjálfvirk skrá, er áfram tiltækt fyrir viðburði og útivist. Markaðsstaðir eru sýndir með eigin merkingu þegar dagsett dagskrá er ótiltæk. Skrá um lifandi spilara frá Windy segir aðeins frá því sem veitan skráir. Appið heldur hinum samþykktu merkingum fyrir skráðan stað, upphafspunkt leiðar og leigu.
- Skyndiminnið geymir allt að 128 veitu-/svæðissamsetningar í vinnsluminni. Bakgrunnskeyrsla athugar á mínútu fresti hvort endurnýja þurfi svæði sem voru notuð síðasta sólarhring, allt að fjögur í hverri umferð. Ferskleiki er eftir veitu, til dæmis 5 mínútur hjá Windy og 6 klukkustundir hjá Geoapify. Tóm svör eru vistuð í 10 mínútur. Við bilun eru eldri færslur merktar og birtar fram að hörðum gildismörkum. Stjórnun leyfir 18 köll á mínútu og 240 á UTC-sólarhring á hvert veitulyklasvið á hvert ferli. Samhliða sóknir á sömu samsetningu eru sameinaðar og HTTP 429 virkjar bið með `Retry-After` þegar það fylgir. Teljarar og skyndiminni lifa innan ferlisins.
- Heimildaleit Wikimedia nýtist nú einnig fyrir fyrirliggjandi staðaleit þegar færslan inniheldur Wikidata-auðkenni. Fyrri samsvörun á nafni, auðkenni og hnitum gildir, ásamt leyfis- og höfundarskilyrðum Commons. Fróðleikstengill velur íslensku fyrst og merkir ensku sérstaklega. Breytingin bætir tenglum við staðfesta heimild og felur ekki í sér sjálfvirka ritun sögu.

### Raunpróf

Prófuð voru fjögur ný sýnisleitarsvæði án borgarlista í kóðanum. Tölurnar eru gildar færslur úr staðbundna endapunktinum fyrir 5 km leit með 1 km öryggisauka vegna námundunar. Vafrinn beitir síðan nákvæma radíusnum. Þetta er úrtak með gæðasíun á auðkenni, flokkun, hnit og heimild.

| Svæði | Áhugaverðir staðir | Markaðsstaðir | Matur og drykkur | Útivist og leigur | Vefmyndavélar | Hagnýtt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Innsbruck | 25 | 4 | 25 | 25 | 24 | 16 |
| Funchal | 25 | 4 | 14 | 3 | 4 | 7 |
| Bergen | 25 | 1 | 25 | 25 | 22 | 18 |
| Montevideo | 25 | 14 | 25 | 8 | 1 | 21 |

Aðskilið raunpróf í Innsbruck með Geoapify ótiltækt skilaði 22 staðafærslum frá OpenTripMap. Auðkenni og radíus voru prófuð. Sýnishorn úr sama flæði var endurkeyrt í Chromium með staðbundnu sama-uppruna tengi í stað hermdrar veitu. Raunflæðið birti markaðsstaði og Windy-skráningar og merkti vantaða dagsetta dagskrá.

Ný tilraun í Overpass á leyfðu léni, með venjulegri POST-beiðni, náði CONNECT 200 en fékk HTTP 406. Dagsetta viðburðaúrtakið bíður enn aðgangs að Paris Data og Helsinki Linked Events. Skráning Fáilte Ireland gefur til kynna opið leyfi og staðsetningar- og dagsetningarreiti. Niðurhalsendapunktur hennar og opna Come Alone-veitan fengu CONNECT 403 í vinnuvélinni og voru því látin bíða framhaldsprófa. Leiguskráningar og friðlýst svæði ná yfir hluta útivistar. Vélrænar gönguleiðir þurfa heppnað leiðarpróf og heimildastaðfestingu. [Fáilte Ireland](https://data.gov.ie/en_GB/dataset/dbb0dc5c-370e-48d4-a89b-650cd7cead4f/resource/61b9eab1-45a6-41be-9c4b-80496b544de0), [Come Alone](https://comealone.app/developers/), [OpenTripMap](https://dev.opentripmap.org/product)

### Endurkeyrsla

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests/nearby -p 'test_*.py'
node --check nearby-discovery.js
node --check nearby-reviewed.js
git diff --check
PYTHONDONTWRITEBYTECODE=1 python tests/nearby/live-discovery.py --port 8766
curl 'http://127.0.0.1:8766/nearby-live?category=events&lat=47.27&lon=11.40&radius=5&country=AT'
```

21 Python-próf stóðust, m.a. samhliða beiðnir, kvótaþak, HTTP 429, tómt svar, tímamörk, regluleg endurnýjun, hörð fyrning og OpenTripMap-varaleit. Chromium skilaði 26 stýrðum athugunum á nýja flæðinu, 114 fyrri varðveisluathugunum og 5 samþættum raunathugunum, hverju sinni við 320, 393 og 1280 px. Kortaviðbrögð voru prófuð með stýrðum kortakrókum og raun-iPhone/iPad þarf síðar.

`live-discovery.py` hlustar aðeins á `127.0.0.1`. Staðbundið sama-uppruna tengi vísar `nearby-live` í þjónustuna. Núverandi stöðugi vefhýsill þarf samsvarandi leið fyrir virka söfnun, eða notar fyrirliggjandi skrár og veitur. Bakgrunnsuppfærsla er virk meðan þetta ferli er í gangi. Engin ný hýsing eða dreifing var virkjað. Full dagsett viðburðaþekja, almenn göngugögn og full sjálfvirk efnisþekja eru áfram opin. Breytingarnar takmarkast við vinnugreinina og leynigildaskönnun er framkvæmd fyrir ýtingu.

## Lota 10 — leiðir, heimildastudd saga og tækjaprófun, 30. nóvember 2026

Byggt á `771d22c` á `codex/hug-03-04-coverage`. Lesin voru vinnuskjölin og viðeigandi ákvæði verkefnalista um heimildir, göngu- og hjólaleiðir og varðveislu. Sérstök afhending Vinnsluspjalls 6 var áfram ótiltæk.

### Veitur og gögn

- Geoapify Routing stóðst tvö raunpróf með tveimur opinberum endapunktum í hvoru. Gönguleið í Dólómítafjöllum var 3.949 m, með 268 línumótum og 31/12 m fráviki við endapunkta. Hjólaleið við Konstanz var 4.738 m, með 195 línumótum og 26/146 m fráviki. Nýtt prófunartól hafnar rofinni línu, ógildum hnitum, of miklu fráviki frá tiltækum endapunktum og ósamræmi í lengd. Þetta sannreynir reiknaðar leiðarlínur á sýnisstöðum. Aðgengi, öryggi og opinber leiðamerking standa utan prófsins. [Geoapify Routing](https://apidocs.geoapify.com/docs/routing/routing/)
- Viðbótarleið sem notar Wikipedia og Wikidata fyrir skráðar göngu- og hjólaleiðir er útfærð sem stillanleg prufa. Hún krefst skýrrar Wikidata-tegundar og samsvörunar hnita við Wikipedia. Tilvísunarpunktur í appi fær heimild og sérstaka merkingu. Raunleit skilaði frambjóðendum og Wikidata-tegundir voru lesnar fyrir Laugaveg, West Highland Way og EV6. Enda-í-enda keyrslan fékk HTTP 429. Prufan er óvirk sjálfgefið og notar tvö kvótaköll þegar hún er virkjuð. [Wikidata Laugavegur](https://www.wikidata.org/wiki/Q151268), [Wikidata EV6](https://www.wikidata.org/wiki/Q3060537)
- OpenAgenda birtir dagsetningar og staðsetningu, meðal annars fyrir opinber dagskrársöfn Toulouse og Bordeaux. Birtur gagnastaðall er tiltækur en API-aðgangur fékk CONNECT 403. Markaðsskrá Brussel inniheldur staðsetningar og skráða opnunartíma. Sama netgátt stöðvaði vélrænt próf. Menningarstaðaskrá Brussel er staðaskrá og staðfestir enga viðburðadagsetningu. Fyrri varaleiðir halda áfram. [OpenAgenda JSON](https://developers.openagenda.com/en/evenements/export-json/), [Toulouse](https://openagenda.com/en/toulouse), [Markaðir Brussel](https://opendata.brussels.be/explore/assets/marches-plein-air-vbx/view/)

Nýtt raunúrtak á tveimur áfangastöðum sem standa utan borgarlista. Tölurnar eru samþykktar færslur við þjónustuendapunkt fyrir 5 km leit með 1 km námundunarauka. Nákvæm fjarlægð er áfram síuð í viðmótinu.

| Áfangastaður | Staðir | Markaðsstaðir | Matur | Útivist og leigur | Vefmyndavélar | Hagnýtt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aarhus | 25 | 1 | 25 | 6 | 5 | 11 |
| Valparaíso | 25 | 5 | 25 | 6 | 2 | 17 |

Markaðsfærslur gefa ekki dagsetta dagskrá. Hermipróf ná til reglulegrar endurnýjunar, samhliða beiðna, tóms svars, útrunninna gagna, villu og kvótatakmörkunar. Viðmótið sýnir nú kvótastöðu sérstaklega og býður handvirka endurtilraun þegar leitin er tóm vegna tímabundinnar þjónustuvillu.

### Staðarsaga og heimildir

Nákvæm samsvörun á Wikidata-auðkenni, heiti og hnitum opnar fyrir hnitmiðaðar íslenskar staðreyndalínur um upphaf eða opinbera opnun. Aðeins ótvírætt ár með tilvitnun í heimild er birt. Færslan vísar í nákvæma Wikidata-eigind. Ósamhljóða ár og dagsetningar án heimilda birtast ekki. Fyrirliggjandi myndasíun fyrir rétt viðfangsefni, höfund, leyfi og uppruna heldur sér. Wikidata-raunsvör fyrir Louvre og Eiffelturninn sýndu tímasetningar með heimildum. Íslensk heiti og tilvísanir voru prófuð í vafra með stýrðum svörum. [Louvre P1619](https://www.wikidata.org/wiki/Q19675#P1619), [Eiffelturninn P571](https://www.wikidata.org/wiki/Q243#P571)

### Hýsing og einangrað umhverfi

GitHub staðfesti `main` sem sjálfgefna grein. Fyrri skjöl tilgreina GitHub Pages. Opinbera Pages-slóðin fékk CONNECT 403 frá vinnuvélinni og núverandi Pages-birtingarstilling var ótiltæk í GitHub-tenglinum. Kyrrstæð Pages-hýsing styður ekki Python-lesferlið. Þessi grein bætir við valfrjálsum HTTPS-endapunkti í HTML og nákvæmri CORS-afmörkun í lesþjónustunni. Lyklarnir eru eingöngu á þjóninum. Núverandi HTML-reitur er tómur og heldur sama uppruna. Hægt er að tengja þjónustu á fyrirliggjandi HTTPS-hýsli síðar án breytinga á Supabase. [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)

`tests/nearby/device-server.py` og tækjasýnin endurnýta raunverulega Uppgötva-einingu og stíla með tilbúnum áfangastöðum. Serverinn afhendir eingöngu leyfðar prófunarskrár, setur CSP með söfnun innan eigin uppruna og hafnar appforsíðu og `.git`-slóðum. Hann býður staðbundinn ham og sérstaklega valinn LAN-ham fyrir Safari á eigin tölvu og tæki á sama neti. Engar viðskiptatengingar, innskráning eða lyklar eru nauðsynleg. Kortaviðbrögð eru hermd. Uppsetning og prófskref eru í `tests/nearby/README.md`.

### Lokaprófanir

- `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests/nearby -p 'test_*.py'` skilaði 26 staðnum prófum. Viðbæturnar ná til leiðarlína, samræmingar Wikipedia/Wikidata, CORS gegn röngum uppruna og tækjaprófunargagna.
- `node --check` fyrir breyttar JavaScript-skrár og `git diff --check` stóðust.
- Fyrirliggjandi `reviewed.html` skilaði 27 og `coverage.html` 114 staðnum Chromium-athugunum við hverja breidd, 320, 393 og 1280 px. Einangraða tækjasýnin skilaði 11 athugunum við hverja breidd, 393, 768 og 1024 px. Hún var prófuð í Chromium. Raunpróf á Safari í iPhone og iPad bíður.
- Lota 10 er afmörkuð við vinnugreinina. Engin hýsing, dreifing, sameining, áskrift, Supabase-breyting eða skrif í raunveruleg ferðagögn.

## Lota 11 — prófunarferð, dönsk matarmenning og opnar dagskrár, 30. nóvember 2026

Byggt á `ad7b3ce`. Wikimedia-flæði, fyrirliggjandi veitupróf, einangraða tækjasýnin og varðveisluflæði voru endurnýtt. Gildandi ákvarðanir um íslenskt efni, myndir, framboð og HUG-03/04 voru hafðar til hliðsjónar. Sérstök afhending Vinnsluspjalls 6 er áfram ótiltæk.

### Gagnaveitur og leiðir

- OpenAgenda-lesari hefur verið tengdur valfrjálst við lesþjónustuna. Hann tekur við yfirförnum opinberum dagskrám úr þjónustustillingu án breytinga á borgarlista í vafranum. Gögn þurfa skráðan útgefanda, opinbert leyfi, samsvarandi dagskrárauðkenni, gild hnit og staðfestan staðardag. Niðurfelldar, ósamsvarandi og óljósar margra daga færslur eru felldar út. Útgefandi og heimild fylgja niðurstöðu. Prófin herma gilt svið, leyfi og nákvæma dagsetningu. JSON-útflutningurinn fékk CONNECT 403 við raunpróf og sjálfgefin þjónusta er án slíkra dagskráa. [OpenAgenda JSON-útflutningur](https://developers.openagenda.com/en/evenements/export-json/), [Bordeaux Métropole](https://openagenda.com/fr/bordeaux-metropole)
- Lifandi viðburðagögn Livesic, ferðaþjónustugögn Open Data Hub og hjólaleitarendapunktur Cycling Commons voru könnuð sem nýjar veitur. Vinnuvélin fékk CONNECT 403 fyrir hvert sýniskall. Eyjarstjórn Tenerife gefur út merktar göngu- og hjólaleiðir á GeoJSON-sniði. CONNECT 403 hindraði CKAN-raunpróf. Gagnaveiturnar eru skráðar sem næstu kostir út frá birtum skjölum. [Livesic](https://livesic.com/datos-abiertos), [Open Data Hub](https://docs.opendatahub.com/use-data/content-api/reference/), [Cycling Commons](https://cyclingcommons.org/developers), [Leiðaskrá Tenerife](https://datos.tenerife.es/es/datos/conjuntos-de-datos/itinerarios-de-la-isla-de-tenerife)
- Wikipedia og Wikidata gefa ólík hnit fyrir Laugaveg/Q151268. Fyrri gæðareglan útilokaði þá niðurstöðu í nýju raunprófi. Skráð leið heldur tilvísunarpunkti og heimild. Reiknuð leið á milli punkta fær sérstaka tegund og ferðamáta í leiðarprófinu. Geoapify-hjólaleit frá Garda í átt að Bardolino skilaði 3.800 m samfelldri línu með 146 hnitapunktum og 26/16 m fráviki í endum.
- Marché Bastille birtir staðfesta venjulega opnunardaga með tilvísun til markaðarins fyrir frávik. Venjuleg vikudagskrá fær áfram aðra merkingu en dagsettur viðburður. [Markaður Bastille](https://www.paris.fr/lieux/marche-bastille-5477)

### Raunúrtak allra sex flokka

Raunúrtak beint í lesþjónustuna með 5 km leit og 1 km námundunarauka. Tölurnar sýna færslur sem stóðust vélsíun. Mantova var valin með hnitum og landskóða utan skilgreinds borgarlista.

| Áfangastaður | Staðir | Markaðsstaðir | Matur | Útivist og leigur | Vefmyndavélar | Hagnýtt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Napólí | 25 | 11 | 24 | 1 | 5 | 15 |
| Róm | 25 | 19 | 25 | 6 | 9 | 18 |
| Costa Adeje, Tenerife | 14 | 7 | 25 | 12 | 3 | 10 |
| Garda | 10 | 1 | 25 | 6 | 6 | 6 |
| Kaupmannahöfn | 25 | 6 | 24 | 23 | 0 | 14 |
| Mantova | 25 | 0 | 22 | 4 | 1 | 17 |

Windy skilaði tómu svari í Kaupmannahöfn. Markaðsveita skilaði færslum sem stóðust ekki síun í Mantova. Útivistarniðurstöður eru leigur og náttúrusvæði í þessu fylki. Dagsett dagskrá var óstaðfest í raunúrtakinu.

### Menning, myndir og tækjapróf

Nýr yfirfarinn Kaupmannahafnarkafli í `nearby-food-data.js` fjallar á íslensku um smørrebrød, frikadeller, flæskesteg og snaps/akvavit. Opinberir matseðlar Schønnemann styðja afmarkaðar upplýsingar um stað og drykki. Tvær Commons-myndir voru skoðaðar og fylgja með höfundi og leyfi. Myndirnar sýna viðkomandi rétt. Próf með samanburði við `ad7b3ce` staðfesti óbreytt Napólí-efni og allar átta fyrri myndaskráningar. SHA-256 gildi allra tíu JPEG-mynda stemma. [VisitDenmark](https://www.visitdenmark.com/denmark/things-to-do/eat-drink/traditional-danish-food), [Schønnemann](https://www.restaurantschonnemann.dk/en/menu/), [Smørrebrød, Nillerdk](https://commons.wikimedia.org/wiki/File:Sm%C3%B8rrebr%C3%B8d_4.jpg), [Frikadeller, Kenneth Jorgensen](https://commons.wikimedia.org/wiki/File:Frikadeller.jpg)

Einangraða prófunarferðin nær til Napólí, Rómar, Tenerife, Garda, Kaupmannahafnar og Parísar. Hún notar samþykktu Uppgötva-eininguna, tilbúin veitusvör og innfelldu matarmyndirnar. Hún sýnir skráða leið í leitinni og hermda reiknaða leið í sérstöku prófi. LAN-hýsing á tölvu sem er á sama Wi-Fi og Safari-tækið er ókeypis og krefst engrar opinberrar birtingar. `python3 tests/nearby/device-server.py --lan` birtir slóðina. [Prófunarleiðbeiningar](tests/nearby/README.md)

### Lokaprófanir

`PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests/nearby -p 'test_*.py'` skilaði 28 staðnum prófum. `node --check`, JSON-lestur og `git diff --check` stóðust. Chromium skilaði 27 stýrðum athugunum á yfirförnu flæði og 114 varðveisluathugunum við hverja af breiddunum 320, 393 og 1280 px. Einangraða tækjasýnin skilaði 20 athugunum við hverja af breiddunum 393, 768 og 1024 px. Raunpróf á iPhone og iPad bíða. Lokaskönnun fer fram fyrir ýtingu. Vinnan er eingöngu á GitHub-vinnugreininni. Engin opinber birting, gjaldskyld þjónusta, sameining, breyting á Supabase eða skrif í raunveruleg ferðagögn.

## Viðgerð á LAN-tækjaprófi, 30. nóvember 2026

Grunncommit `ba622aa`. Notandi komst að þjóninum á raunverulegum iPhone en fékk tómt JSON í Safari á `/` og `/uppgotva-tengiprof.html`. MacBook með Python 3.9.6 skráði einnig `ConnectionResetError` (errno 54).

Á grunncommit endurgerði HTTP-próf `404 application/json` með `{}` á `/uppgotva-tengiprof.html`. `/` svaraði með 302 og eftir áframsendingu skilaði `/fresh/` HTML í vinnuumhverfinu. Tóma svarið á `/` var ekki endurgert þar. Stýrt TCP-rof við lestur hauslína endurgerði sams konar undantekningu á Linux (errno 104). Fyrri villumeðhöndlun náði aðeins til skrifa á svarbol.

- `tests/nearby/device-server.py` skilar nú einangruðu HTML beint á `/` og `/uppgotva-tengiprof.html`. Hlutfallslegar slóðir að JavaScript, CSS og tilbúnum gögnum virka bæði frá inngönguslóðunum og undir sviðsmyndum. `HEAD` skilar réttum hausum. Þjónninn afgreiðir eðlilegt tengingarrof í beiðnimeðhöndlun og heldur áfram að svara.
- `tests/nearby/device.js` notar nú `new Response(...)` fyrir hermd Wikimedia-svör, svo þau virki í vöfrum án `Response.json()`. `tests/nearby/test_routes_and_device.py` prófar HTTP-svör, MIME-gerðir, tengingarrof og lokun á slóðum að appforsíðu og `.git`. `tests/nearby/README.md` skráir uppfærð ræsiskref og slóð.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/nearby -p 'test_*.py'` skilaði 31 staðnu prófi í Python 3.12.14. Í Python 3.9.6 stóðust öll sex prófin í `test_routes_and_device.py`. Ræst var með `--lan` í 3.9.6 og athugað að báðar inngönguslóðir og `/fresh/` skiluðu HTTP 200 og réttu HTML. Stýrt TCP-rof skilaði engri villurakningu og næstu beiðnir tókust. Fjögur eldri dagsetningapróf veitusvara brugðust í heildarsafninu á 3.9.6, bæði á grunncommit og eftir viðgerð.
- Chromium með `Response.json()` fjarlægt skilaði 20 staðnum athugunum á tækjasýninni við hverja breidd, 393, 768 og 1024 px, gegn þjóninum á Python 3.9.6. Fyrirliggjandi `reviewed.html` skilaði 27 og `coverage.html` 114 staðnum athugunum við hverja breidd, 320, 393 og 1280 px. `node --check tests/nearby/device.js` og `git diff --check` stóðust.

Næsta staðfesting er endurpróf á iPhone í Safari eftir að eldri þjónn hefur verið stöðvaður og ný útgáfa ræst með `python3 tests/nearby/device-server.py --lan`. Slóð á MacBook með sama Wi-Fi-vistfang er `http://10.0.1.65:8765/uppgotva-tengiprof.html`. Fyrirsögnin er **Uppgötva nágrennið — tækjapróf**.

## Sjálfvirk heimildatenging áfangastaða — 30. nóvember 2026

Grunncommit `28d421a`. Notandi staðfesti að LAN-prófun opnaðist á iPhone og að Napólí og Kaupmannahöfn virkuðu í sýninni. Róm fékk skilaboðin „Ekki tókst að tengja áfangastaðinn örugglega við heimild.“ Fyrra samþykki Napólí, þar á meðal afmörkuð U158-01-staðfesting, er viðmið. Sérstök afhending Vinnsluspjalls 6 var áfram ótiltæk.

### Orsök og breytingar

- Sjálfgefna tækjasýnin hermdi aðeins Wikimedia-auðkenni Napólí og Kaupmannahafnar. Róm gat því ekki fengið auðkenni þar. Í raunprófi gaf íslenska Wikipedia `Q220` og Wikidata EntityData staðfesti nafnið Róm, nálæg hnit og Ítalíu sem land með forgangsyfirlýsingu. Wikidata Action API svaraði `maxlag` fyrir tafða WDQS-þjónustu. Ensk Wikipedia fann Costa Adeje þar sem íslensk grein fannst ekki.
- `nearby-culture.js` reynir staðfestan Wikipedia-titil á íslensku og ensku, síðan afmarkaða Wikidata-nafnaleit á báðum tungumálum og enskan Wikipedia-leitarvísitölu þegar leitin gefur enga staðfesta samsvörun. Bein auðkennisgögn koma frá opinberu Wikidata EntityData með einfaldri CORS-beiðni. `wbgetentities` er varaleið við villu í gagnasvarinu. Nafn, auðkenni, land og heildstæð jarðhnit halda áfram að vera skilyrði. Styttra nafn úr kommuaðgreindu heiti krefst einnig skýrrar svæðistilvísunar í lýsingu Wikidata og hnits innan 2 km. Tvíræðar niðurstöður eru felldar út. Engin borgarregla var sett í appið.
- Fróðleikslesari getur haldið áfram á ensku við bilun í íslenskri heimild og merkir tungumál. HTTP 429/503 stöðvar köll á viðkomandi lén og `maxlag` stöðvar viðkomandi API. `nearby-photos.js` hafði sömu háðni við `wbgetentities` við staðarmyndir og notar nú sama beina gagnasnið með varaleið. Fyrri 250 m regla fyrir staðarmynd, myndaleyfi, höfundur og staðfesting viðfangsefnis gilda áfram. `index.html` uppfærir skyndiminnisvísanir þessara tveggja skráa. Yfirfarið Napólí-efni og CSS eru óbreytt.
- Afmörkuð `/sources/` tækjasýn sækir raunheimildir og leyfir Wikimedia-lénin sem kóðinn notar. Hún notar tilbúna áfangastaði og hermir staðaleit og kortaaðgerðir. Sjálfgefinn hermir heldur staðbundnu gagnaneti. Sjá [tækjaprófun](tests/nearby/README.md).

### Staðfest raunpróf

Chromium við 393 px sótti raunveruleg Wikipedia-, Wikidata- og Commons-svör úr `/sources/`. Engar svörunarbætur eða heimildagögn voru hermd fyrir þennan hluta. Chromium þurfti undanþágu fyrir TLS-vottorð Cloud-netgáttar í prófunarkeyrslunni. Vefkóðinn notar áfram hefðbundna TLS-sannprófun.

| Áfangastaður | Staðfest Wikidata-auðkenni | Fróðleikur í Áhugaverðum stöðum | Mynd birt |
| --- | --- | --- | --- |
| Róm | `Q220` | 4 kaflar, íslenska og enska | Já í sérprófi |
| Trieste | `Q546` | 4 kaflar, íslenska og enska | Já |
| Búdapest | `Q1781` | 4 kaflar, íslenska og enska | Óstaðfest |
| Madríd | `Q2807` | 4 kaflar, íslenska og enska | Já |
| Costa Adeje, Tenerife | `Q2998365` | 2 kaflar á ensku | Já |
| Tókýó | `Q1490` | 4 kaflar, íslenska og enska | Já |
| Montevideo | `Q1335` | 4 kaflar, íslenska og enska | Óstaðfest |

Sérpróf í Róm staðfesti að sameiginlegi auðkennarinn skilaði mynd og heimildastuddum texta í öllum fjórum fróðleikssýnum. Áhugaverðir staðir sýndu 4 kafla, Viðburðir og markaðir 1, Matur og drykkur 2 og Afþreying og útivist 1. Napólí sýndi áfram 7 yfirfarin matar-/drykkjaatriði með mynd og Kaupmannahöfn 4 með mynd. Sýndar heimildir eru m.a. [Róm á íslensku](https://is.wikipedia.org/w/index.php?oldid=1985405), [Róm á ensku](https://en.wikipedia.org/w/index.php?oldid=1388505652) og [Costa Adeje á ensku](https://en.wikipedia.org/w/index.php?oldid=1256581602). Almennir heimildaúrdrættir staðfesta hvorki dagsetta viðburði né matseðla. Nýir áfangastaðir eru áfram mislangt frá efnisviðmiði Napólí.

Vefmyndavélar og Hagnýtt nálægt mér hafa engan fróðleikskafla sem kallar á áfangastaðaauðkennarann. Afmarkað raunpróf gegn lesþjónustunni, 5 km með 1 km námundunarauka, skilaði gildum færslum í öllum sex leitarflokkum. Í röð staðir/markaðsstaðir/matur/útivist/myndavélar/hagnýtt voru þær **25/25/25/29/25/9 í Madríd** og **25/8/25/25/25/15 í Tókýó**. Tvær útivistarveitur voru tómar í Tókýó og hjólaleigur skiluðu færslum. Dagskrárþekja, skráðar leiðalínur, undirflokkar aðalleitar og virk spilun eru áfram utan þess prófs.

### Hermipróf og næsta staðfesting

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/nearby -p 'test_*.py'` skilaði 31 staðnu prófi á 3.12.14. Sex leiða- og tækjapróf stóðust á 3.9.6. `node --check` og `git diff --check` stóðust.
- Í Chromium við 320, 393 og 1280 px stóðust `culture.html` 9, `reviewed.html` 27 og `coverage.html` 114 athuganir á hverri breidd. Ný fróðleikspróf ná til staðfests svæðisheitis, röngs lands og hnita, tvíræðni, enskrar varagreinar við 429 og sjálfstæðrar leitar við `maxlag`. Tækjahermirinn stóðst 20 athuganir við hverja breidd 393, 768 og 1024 px með `Response.json()` fjarlægt.
- Næsta raunstaðfesting er Róm í Safari á uppfærðu `/sources/` á iPhone. iPhone-próf notanda fyrir viðgerðina gildir um fyrri herminn. Engar breytingar á `main`, opinberri birtingu, Supabase eða raunferðagögnum.

## Íslenskur fróðleikur og vinsælir staðir — 30. nóvember 2026

Grunncommit `fdf760c`. Notandi staðfesti að myndir, fróðleikur og heimildir birtust í Róm í Safari á raunverulegum iPhone. Sú staðfesting gildir um fyrri `/sources/`-sýn. Nýrri fyrirmæli krefjast íslensku í öllum sambærilegum fróðleiksköflum, fræðsluefnis við rétta fyrirsögn og stakra staðarspjalda. Yfirfarið Napólí-efni og framsetning eru viðmið.

- Sameiginlegt val í `nearby-culture.js` notar efnisfyrirsögn hvers úrdráttar, sértækt val fyrir fjóra fróðleiksflokka og útilokar endurteknar málsgreinar og samhljóða langar setningar. Kafli um drykki endurnýtir ekki almenna matargerðarmálsgrein vegna stakra orða. HTML birtir íslenskan texta. Ef þýðing á viðeigandi enskum texta vantar birtist skýring á íslensku með frumheimildartengli. Birt vélþýðing fær merkta upprunalega útgáfu og leyfi.
- **Vinsælir staðir** sækir allt að þrjú aðskilin spjöld á eftirspurn. Frambjóðendur koma úr Wikipediatenglum í viðeigandi köflum, með afmarkaðri Wikimedia-hnitaleit sem varaleið út frá opinberum Wikidata-hnitum. Auðkenni, tegund, land, 15 km svæði og samsvörun Wikipediu- og Wikidata-hnita innan 250 m eru skilyrði. Sýnishorn velja íslenska greinarsögu eða heimildastudd ártöl. Myndir halda Commons-staðfestingu, höfundarmerkingu og leyfistengli. Takmörkuð Colosseum-mynd féll á leyfissíu og annað ótvírætt P18-val stóðst. Nýir stílar afmarkast við staðarspjöldin og endurnýta uppsetningu Napólí.
- Valfrjáls `POST /nearby-translate` og `--translation-model` í staðbundnu lesþjónustunum keyra CTranslate2/SentencePiece með OPUS-MT en→is. Hámark er 8 textabrot, 750 stafir í hverju, ein samtímis keyrsla og 512 skyndiminnisfærslur. Lesarinn hafnar óbreyttri þýðingu eða breyttum tölustöfum. Prófun á eiginlegu líkani er ólokið. Hugging Face og niðurhalsgeymsla OPUS fengu CONNECT 403. Stillingar, uppsetning og staðbundin prófun eru í [README](tests/nearby/README.md#valfrjáls-þýðing-á-íslensku).

### Þýðingarkostir

| Leið | Staðfest lágmark og takmörk | Staða |
| --- | --- | --- |
| OPUS-MT en→is | Apache 2.0 og enginn veitukvóti í staðbundinni keyrslu. Hraði, minni og gæði ráðast af líkani og vél. | Valfrjáls tenging útfærð. Líkan ekki niðurhalað eða raunkeyrt í Cloud. [Líkan](https://huggingface.co/Helsinki-NLP/opus-mt-en-is) |
| Azure Translator F0 | Íslenska studd og allt að 2 milljónir stafa á mánuði án gjalds í F0, með tímabundnum þjónustumörkum. | Kostur ef fyrirliggjandi F0-þjónusta er tiltæk. Enginn aðgangur stofnaður eða virk keyrsla prófuð. [Verð](https://azure.microsoft.com/en-us/pricing/details/translator/) · [Tungumál](https://learn.microsoft.com/azure/ai-services/Translator/language-support) · [Mörk](https://learn.microsoft.com/azure/ai-services/translator/service-limits) |
| Google Cloud NMT | Fyrstu 500.000 stafir á mánuði með inneign. Virk greiðslustilling nauðsynleg og notkun umfram inneign getur kostað. | Skoðað í opinberum skjölum. Engin virkjun. [Verð](https://cloud.google.com/products/translate/pricing) · [Uppsetning](https://docs.cloud.google.com/translate/docs/setup) |
| MyMemory | 5.000 stafir á dag nafnlaust, 50.000 með netfangi samkvæmt útgefanda. | Engin sjálfgefin samþætting samkvæmt fyrri ákvörðun. [Mörk](https://mymemory.translated.net/doc/usagelimits.php) |

### Prófanir

- Raunpróf Chromium á 393 px notaði Wikipedia, Wikidata og Commons í `/sources/`. Róm birti Colosseum, Forum Romanum og Pantheon með myndum. Fyrstu tvö spjöldin fengu staðfesta íslenska sögu og Pantheon heimild og skýra vöntunarmerkingu. Madríd birti þrjú safnspjöld með myndum og heimildastuddum upphafsárum. Tókýó birti þrjú staðarspjöld með heimildum. Mynd birtist á einu og saga beið framhalds. Engin ensk málsgrein birtist í þessum sýnum eða fjórum fróðleiksflokkum Rómar. Napólí sýndi áfram sjö yfirfarin atriði með myndum. Undanþága vegna Cloud-netgáttarvottorðs var bundin við Chromium-prófunina.
- Python-safnið hafði 32 staðin próf á 3.12.14 og sjö leiða-/tækjapróf stóðust á 3.9.6. Endurkeyranleg `culture.html` skilaði 16 staðnum athugunum við 320, 393 og 1280 px og prófar m.a. hermda þýðingu, bann við erlendum frumtexta í sýn, rétt efni eftir flokkum, tvítekningar og eigin heimild staðarspjalds. Varðveisla `reviewed.html` (27) og `coverage.html` (114) stóðst við 320, 393 og 1280 px. Tækjahermirinn stóðst 20 athuganir við 393, 768 og 1024 px.
- Næsta skref er að mæla gæði og afköst þýðingar á raunlíkani og prófa ný spjöld á iPhone. Gagnadýpt, myndir og saga eru breytileg eftir áfangastöðum. Engin virkjun í lifandi appi, sameining eða breyting á Supabase eða raunferðagögnum.

## Heimildagæði, myndatilvísanir og fjöltyngd þýðing — 30. nóvember 2026

Grunncommit `a57e1b8`. Notandi staðfesti sjálfvirka staðaleit, sjálfstæð spjöld og myndir í Róm í Safari á iPhone. Mat notanda á efnisgæðum var ófullnægjandi. Sú tækjastaðfesting gildir um grunncommit. Fyrri Napólí-afhending og ný fyrirmæli um fleiri þýðingarleiðir, vandaða íslensku og endurnýtingu réðu umfangi.

### Breytingar og heimildir

- Myndalínan sýnir stutt höfundarnafn, leyfi og beinan Commons-heimildartengil. Felliupplýsingar geyma fullan höfundartexta, myndarheiti, sérstaka tilvísun, réttindatilkynningu, upprunatengla og merkingu smámyndar. Stutt nafn er sótt í staðfesta Commons-, Flickr- eða höfundartengla þegar það á við. Samþykkt yfirfarið efni Napólí er óbreytt.
- Fróðleikur sækir samhengi innan undirkafla um sögu, menningu og uppruna. Textaval vegur tímabil, hlutverk og sögulega atburði og forðast að setja almenna skilgreiningu í sögukafla. Kaflinn „Vissir þú að?“ getur haldið nafnsögu, táknum og sögnum með réttri merkingu. Þegar borgargrein er rýr getur „Saga og menning“ sótt sérstakt íslenskt dæmi úr staðfestu staðarspjaldi án þess að endurbirta sömu setningu.
- Bætt er við afmörkuðum frumheimildatenglum sem fylgja tilvísun í textanum eða staðfestri Wikidata-staðhæfingu. Kóðinn styður heimsminjaskrá UNESCO, ítalska menningarminjaskrá, spönsk stjórnartíðindi og japönsku minjaskrána. Opinbera UNESCO-skráin var yfirfarin fyrir sögulega miðborg Rómar og opinberar skrár fyrir Prado og Tókýó-turninn. Beint HTTPS-svar ítölsku gagnaslóðarinnar var óstaðfest og Wikidata-tilvísun fylgir henni. [UNESCO](https://whc.unesco.org/en/list/91/) · [BOE Prado](https://www.boe.es/boe/dias/1962/03/09/pdfs/A03311-03313.pdf) · [Tókýó-turninn](https://kunishitei.bunka.go.jp/heritage/detail/101/00009591)

### Þýðingarleiðir og gæðamat

- Íslensk grein er í forgangi þegar hún gefur viðeigandi fróðleik. Næst er hugað að upprunatungumáli áfangastaðar ef stuðningur og grein eru til. Enska er viðbótarleið. Enskt og önnur erlend efni birtast í þýðingu eða með tengli í frumheimild og íslenskri vöntunarmerkingu. Þýðingar bera tilvísun í útgáfu og leyfi heimildar.
- Lesþjónustan styður staðbundið Marian/OPUS-MT og fyrirliggjandi Azure Translator F0 sem óháða varaleið. Niðurstaða sem fellur á tölu-, sérnafna- eða valfrjálsu GreynirCorrect-fallprófi fer í næstu tiltæku leið. Niðurstöður sem standast virkar athuganir nýtast úr minni og valfrjálsu SQLite-skyndiminni eftir endurræsingu. Aðgangslykill er eingöngu á þjóni. Lesþjónustan takmarkar Azure við 100.000 stafi á UTC-mánuði í þeirri gagnaskrá. F0 býður 2 milljónir stafa samkvæmt Azure. Engin áskrift var stofnuð. [Uppsetning](tests/nearby/README.md#valfrjáls-þýðing-á-íslensku) · [Azure F0](https://azure.microsoft.com/en-us/pricing/details/translator/)
- Stutt opinber dæmi á frönsku, spænsku og japönsku voru þýdd sem viðmið í þessari yfirferð og borin saman við frumheimildir. Þau héldu merkingu um þjóðsögn og árið 753 f.Kr., friðlýsingu Museo Nacional del Prado árið 1962 og byggingu, hæð og skráningu Tókýó-turnsins 1958, 333 m og 2013. Raunkeyrsla `reynir-correct` 4.3.1 samþykkti öll þrjú í fallprófinu, merkti spænska sérnafnið óþekkt án þess að breyta því og greindi „Mér langar“ frá „Mig langar“. Breyting á ártali féll á staðreyndavörn. Þetta mælir form- og fallpróf og samanburð við frumteksta.
- Raunkeyrsla þýðingarvélanna sjálfra er óstaðfest. Skýjagáttin hafnaði niðurhali OPUS-MT frá CSC og Hugging Face með CONNECT 403. Beiðni Cloud Runtime um afmarkaða lénsheimild lauk án breytinga. Azure F0-lykill er ótiltækur. Bæði veituflæði, fleiri upphafstungumál, sjálfvirk bilunarvaraleið og endurnýting eru prófuð með stýrðum svörum. Samanburður á náttúruleika og merkingarheldni milli tveggja raunvéla bíður.

### Prófanir í þessari lotu

- Raunpróf í Chromium við 393 px notaði Wikipedia, Wikidata og Commons. Róm sýndi íslenskt samhengi um hlutverk borgarinnar, notkun Colosseum fyrir skylmingar og arfsagnir um stofnun Rómar. Colosseum, Forum Romanum og Pantheon sýndu stök spjöld með myndum og heimildum. Söguhluti Pantheon sýndi minjaskráningu. Í myndalínu borgarmyndar birtist „Bert Kaufmann“ og full skráning var áfram í fellihluta. Prado fékk opinbera friðlýsingartilvísun. Í Madríd og Tókýó vantaði enn íslenskt efni í suma kafla. Napólí sýndi áfram sjö yfirfarin matar- og drykkjaratriði með myndum. Undanþága vegna vottorðs Cloud-netgáttar var bundin við Chromium-prófunina.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/nearby -p 'test_*.py'` skilaði 35 staðnum prófum. Sjö leiða- og tækjapróf stóðust á 3.9.6. Python-prófin ná meðal annars til varaleiðar við breytt ártal, varðveislu sérnafna, atómísks Azure-þaks og skyndiminnis eftir endurræsingu. `culture.html` 20, `photo-credit.html` 5, `reviewed.html` 27 og `coverage.html` 114 stýrðar athuganir stóðust við 320, 393 og 1280 px. Tækjahermirinn skilaði 20 staðnum athugunum á hverri breidd 393, 768 og 1024 px.
- Endurpróf á iPhone á nýjum myndatilvísunum og menningardæmum bíður. Lifandi app, Supabase og raunferðagögn voru utan keyrslunnar.

## Raunpróf þýðinga og staðfest varaleit — 1. desember 2026

Grunncommit `82e152f` á `codex/hug-03-04-coverage`. Þessi lota notar einangruðu lesþjónustuna og sjálfvirkar vafraprófanir. Fyrri iPhone-staðfesting gildir um commit `a57e1b8`.

### Staðfest í raunkeyrslum

- Þrjár óháðar ókeypis þýðingarvélar keyrðu á föstum útgáfum í GitHub Actions. OPUS-MT og HPLT voru prófaðar úr ensku og M2M100 úr ensku, frönsku, spænsku og japönsku. GreynirCorrect 4.3.1 fór yfir raunsvör og þau voru borin saman við frumtexta með tilliti til beyginga, sérnafna, ártala og merkingar. Engin vél náði efnisgæðaviðmiði Napólí í þessum sýnum. [Fyrsta keyrsla](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46712142294) · [Samanburður þriggja véla](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46712811647)

| Vél | Stóðst hert sjálfvirkt próf | Niðurstaða efnisyfirferðar |
| --- | ---: | --- |
| OPUS-MT | 0 af 3 | Ruglaði saman lýðveldi og keisaraveldi, þýddi heimsminjastað sem safn og sleppti hæð. |
| M2M100 | 1 af 6 | Felldi brott merkingu þjóðsagnar, skemmdi sérnafn Prado og skilaði stirðum texta með röngum beygingum. Eina sýnið sem fór í gegn innihélt „steiltorð“. |
| HPLT | 1 af 3 | Eina sýnið sem fór í gegn varðveitti tölurnar en var stirð íslenska. Hin sýnin misstu sögulegt samhengi. |

- Reglur um söguleg hugtök og hæðarmál voru hertar og útgáfa þýðingarskyndiminnis hækkuð. Röng niðurstaða reynir næstu stilltu veitu. Samþykkt svör eru endurnýtt í minni og valfrjálsu SQLite-skyndiminni. Nægilegt íslenskt frumefni hefur forgang. Varaleiðin sýnir íslenska vöntunarmerkingu og tengil ef gilt íslenskt efni fæst ekki. Þrjár samanburðarvélar voru virkjaðar í prófunum. Sjálfvirk birting úr þeim bíður frekara gæðamats. Þýðingarlyklar og áskriftir voru óþarfar í samanburðinum.
- Ný lykillaus varaleit í Wikipedia og Wikidata tekur við þegar Geoapify og OpenTripMap skila engu fersku um vinsæla staði. Hún sannreynir staðartegund, tvö hnit, leitarradíus og landskóða. Hún notar sameiginlegan kvóta með Wikimedia-leiðaleit, með allt að níu köllum á leit, og skilar Wikidata-auðkenni í fyrirliggjandi lesferli fyrir fróðleik og myndir. Raunpróf með lykilbundnar veitur óvirkar staðfesti Colosseum og hof Venusar og Rómar í Róm og Tókýó-turninn og Zōjō-ji í Tókýó. Engin borgarskrá stýrir leitinni.
- Hnitaleit innan 5 km á fjórum áfangastöðum skilaði eftirfarandi staðfestum fjölda. Geoapify skilaði staðaskráningum og Windy skráðum vefmyndavélum.

| Áfangastaður | Vinsælir staðir | Viðburðir og markaðir | Matur og drykkur | Útivist | Vefmyndavélar | Hagnýtt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Trieste | 25 | 6 | 24 | 20 | 11 | 18 |
| Reykjavík | 25 | 1 | 25 | 15 | 18 | 10 |
| Höfðaborg | 25 | 5 | 25 | 4 | 3 | 23 |
| Tókýó | 25 | 8 | 25 | 25 | 25 | 15 |

- Viðburðadálkurinn telur markaðsskráningar án dagsettrar dagskrár. Útivistartölurnar lýsa skráðum leigum og friðlýstum svæðum eftir staðsetningu. Þær staðfesta enga nafngreinda leið. Myndavélatölurnar staðfesta skráningu. Virkt myndstreymi var utan þessarar mælingar.

### Hermiprófanir og varðveisla

- `browser-matrix.mjs` stóðst 40 sjálfvirkar Chromium-athuganir á hverri breidd 320, 393, 768 og 1280 px. Napólí, Róm, Tenerife, Garda, Kaupmannahöfn og París fóru í gegnum alla sex undirflokkana. Stýrð svör prófuðu dagsetta dagskrá, tóm gögn, bilun, kvóta og úrelt gögn. Kortastýringar og yfirflæði voru jafnframt skoðuð.
- `reviewed.html` stóðst 28, `coverage.html` 114, `culture.html` 20 og `photo-credit.html` 5 athuganir við 320, 393 og 1280 px. Staðfest var að leyfileg Wikimedia-heimild birtist og óleyfileg gagnaslóð sé síuð frá. Samþykkta Napólí-efnið er varðveitt. Python-prófin voru 37. Sjö leiða- og tækjapróf stóðust á Python 3.9.6. Prófanir ná til þýðingarskyndiminnis eftir endurræsingu, kvóta, úreltra niðurstaðna og rangra landa og hnita. [Prófunarskipanir](tests/nearby/README.md)

### Óstaðfest og ólokið í forgangsröð

1. Mæla fleiri raunhæfar þýðingarleiðir og stærra sýni miðað við staðbundna sögu og menningu. Málfarsyfirferð ein greinir ekki merkingarbreytingar. Azure F0 bíður tiltæks aðgangs. Fleiri sjálfvirkar þýðingar í appinu bíða gæðastaðfestingar.
2. Auka staðfesta þekju fyrir dagsetta viðburði og markaðsdagskrá, sérstaklega í Evrópu. OpenAgenda fékk CONNECT 403 í skýjaumhverfinu. Dagsett stýrð sýni frá París staðfesta birtingarleiðina.
3. Bæta sjálfstæðum, staðfestum varaveitum fyrir nafngreindar göngu- og hjólaleiðir. Overpass svaraði 502 við stöðukalli og 406 við afmarkaðri fyrirspurn. Skráðar leiðir skulu áfram aðgreindar frá reiknuðum leiðum og hjólaleigum.
4. Mæla hversu oft heimild, mynd og viðeigandi íslenskur fróðleikur fylgja hverjum undirflokki. Dýptin er breytileg milli áfangastaða. Óháðar varaveitur fyrir mat, hagnýta staði og vefmyndavélar utan staðfestrar þekju eru áfram óstaðfestar.
5. Sjálfvirk WebKit-prófun stöðvaðist í ræsingu þar sem WebKitNetworkProcess vantaði á kerfisslóð. Tækjaprófun þessarar útgáfu bíður heildstæðrar lokaprófunar. Engin útgáfa, sameining við main eða breyting á Supabase og raunferðagögnum fór fram.

## Opin gagnasöfn og þýðingaryfirferð — 1. desember 2026

Vinnugrein `codex/hug-03-04-coverage`, grunnur `67b89d5`. Umfang náði til einangruðu lesþjónustunnar, sameiginlegs myndaflæðis og sjálfvirkra prófana.

### Raungögn og gæði

- NLLB-200 Distilled 600M og Qwen2.5 1.5B Instruct keyrðu á sömu sex opinberu sýnum og fyrri vélar, úr ensku, frönsku, spænsku og japönsku. GreynirCorrect 4.3.1, vélræna vörnin og sértækur samanburður við staðhæfingar frumtextans voru skráð fyrir hvert svar. NLLB fór í gegnum vélrænu vörnina í 2/6 sýnum. Annað þeirra varðveitti öll leitarorð og tölur um Tókýó-turninn en skilaði röngum beygingum. Hitt skipti um kyn og stafsetti sérnafn turnsins óeðlilega. GreynirCorrect gaf enga merkingarviðvörun við rangri þýðingu „heimsminjasafni“. Leyfi NLLB er CC BY-NC 4.0 og notkun þess afmarkaðist við samanburðinn.
- Qwen stóðst 0/6 í fyrstu þýðingu og 0/6 eftir að líkanið bar eigin drög saman við frumtexta. Yfirferð breytti einu sýni lítillega og lagaði enga af mældu merkingarvillunum. Þýðing tók 8–11 sekúndur á hverja málsgrein í CPU-keyrslu og yfirferð bætti við svipuðum tíma. NLLB tók um 5–8 sekúndur. Vélræn yfirferð hjálpar að hafna gölluðum svörum. Í þessum sýnum náði samsetningin ekki gæðaviðmiði Napólí. Hvorugt líkan fer í appið. [Raunkeyrsla beggja líkana](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46720967639) · [Leyfi NLLB](https://huggingface.co/facebook/nllb-200-distilled-600M)
- Svissneska alríkisgáttin gaf 7 skráða gönguáfanga og 12 hjólaáfanga í Bern og 9 gönguáfanga og 8 hjólaáfanga í Luzern í leit með allt að 6 km þjónusturadíus. Punktur er valinn á línu veitunnar og merktur sem tilvísun í spjaldinu. Nákvæm auðkenni, tegund og heimild fylgja. Dæmi eru Trans Swiss Trail, Aare-Route, Alpenpanorama-Weg og Nord-Süd-Route. Þjónustan leitar eftir hnitum í Sviss og vafrinn notar áfram nákvæman radíus notanda.
- Opinber markaðsskrá Brussel gaf 59 gildar staðaskráningar innan 6 km úr 64 færslum gagnasafnsins. Vikudagar eru sýndir sem venjuleg dagskrá þegar útgefandi gefur skýra daga. Opinber heimild og CC BY 4.0 fylgja. París gaf sex dagsetta viðburði. Toulouse gaf tómt svar fyrir næstu 30 daga frá 1. desember en 26 dagsettar færslur í sögulegu prófi frá 29. janúar 2026. Sögulegu færslurnar eru aðeins prófunarsönnun. Helsinki svaraði en engin færsla stóðst núverandi síun. [Raunngagnakeyrsla](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46722269585)
- Sameiginlega myndaflæðið getur nú leitað í Commons eftir skráðri mynd af nákvæmlega sama Wikidata-viðfangi þegar nothæf aðalmynd vantar. Það tekur að hámarki tvö myndasýni, krefst staðfestrar `P180`-staðhæfingar, athugar leyfi og varðveitir höfundarmerkingu. Sex slíkar leitir eru leyfðar í hverju eintaki myndakerfisins í vafra. Raunpróf á Colosseum fann tvær myndir með réttu viðfangi. Önnur hafði viðbótartakmörkun og var óhæf, hin hafði CC BY 4.0 án þeirrar takmörkunar. Sameiginlega leiðin nýtist spjöldum með staðfest Wikimedia-auðkenni. Yfirfarnar myndir Napólí og samþykkt framsetning héldust.

### Sjálfvirk próf og næsta vinna

- Python 3.12.14 stóðst 40 próf. Á Python 3.9.6 stóðust öll 38 prófin sem eru óháð SQLite, þar á meðal leiða- og tækjaprófin. Einnig var lagfærður lestur UTC-tímastimpla með `Z` fyrir eldri Python í París, Helsinki og OpenAgenda. Staðbundna 3.9.6-byggingin er án SQLite-viðbótar. Tvö þýðingarskyndiminnispróf nota þá viðbót og voru staðfest á 3.12.14.
- Chromium-fylkið stóðst 160 hermdar athuganir á fjórum skjábreiddum. `reviewed.html` stóðst 31, `coverage.html` 114, `culture.html` 20 og `photo-credit.html` 7 athuganir á 320, 393 og 1280 px. Ný próf staðfesta rétta gerð svissneskrar leiðar, vikulega markaðsdagskrá, að kortatilvísun verði ekki leiðsagnaráfangastaður og höfnun á mynd sem sýnir annan stað. [Prófunarskipanir](tests/nearby/README.md)
- Ólokið er að finna þýðingarleið sem stenst óháðan merkingar- og læsileikasamanburð, auka fersk dagatöl og göngu- og hjólaþekju utan prófuðu svæðanna og mæla hversu oft mynd og íslenskur fróðleikur fást í hverjum undirflokki. Raunvafrapróf með stýrðum gögnum staðfesta viðmótið. Raun-Safari á iPhone og iPad bíður heildstæðrar lokaprófunar. Engin birting eða greiðsluskyld þjónusta var virkjuð.

## Íslenskur fróðleikur úr staðreyndum og ný raunþekja — 1. desember 2026

Grunncommit `3c33b23` á `codex/hug-03-04-coverage`. Endurnýtt voru fyrri sýni frá UNESCO, spænsku stjórnartíðindunum og japönsku minjaskránni. Sex þýðingarsýnishorn urðu fjögur efnisverkefni eftir að tilvísanir í sama viðfangsefni voru sameinaðar. Líkanin sömdu texta úr staðfestum staðreyndum á ensku, frönsku, spænsku eða japönsku. GreynirCorrect, talnaathugun og yfirferð við frumheimildir voru notuð í samanburði.

| Leið | Mæld gæði | Hraði og kostnaður | Notkun í Ferðakerfinu |
| --- | --- | --- | --- |
| Qwen3-4B-Instruct-2507 | 4/4 varðveittu talnasett, 0/4 varðveittu öll mæld efnisatriði. Líkaninu tókst hvorki að greina lýðveldi frá keisaraveldi né segja á náttúrulegri íslensku hvað var friðlýst á Prado. | 54–93 sek. á sýni á CPU í samanburðarkeyrslunni. Engin greiðsla fyrir köll. 4B BF16 þarf um 8 GB fyrir vigtir, auk vinnsluminnis. | Hentar sem afmarkað samanburðarlíkan. Svörin náðu ekki birtingargæðum. |
| AMI Qwen3-4B frá Árnastofnun | 0/4 varðveittu talnasett og 0/4 stóðust efnisathuganir. Líkanið bætti við ósannreyndum ártölum og fjölda heimsminjastaða, endurtók sig og svaraði einu sinni á ensku. | 41–42 sek. á sýni eftir um 52 sek. hleðslu, með sambærilegu minnisþaki og án greiðslu fyrir köll. | Prófaður var íslensk-aðlagaður grunnur með upprunalega Qwen-orðgreininum. Sérstaka ensku–íslensku LoRA-viðbótin var utan þessa samanburðar. |
| Yfirfarið stöðugt efni | Fjórar handyfirfarnar málsgreinar með sömu frumheimildum eru í `tests/nearby/grounded-writing.json`. Þær varðveita stofnsögn og áratal Rómar, aðgreiningu rómverskra tímabila, friðlýsingu Prado-byggingarinnar og skráningu Tókýó-turnsins. | Engin ályktun eða veituþóknun við endurnýtingu. Viðhald ræðst af breytingum í frumheimild. | Efnið er til endurnýtingar og samanburðar á vinnugrein. Það er ekki sjálfvirkt sótt í appinu. |

- Qwen3-prófið sýndi að réttar tölur nægja ekki til að treysta merkingu. AMI-líkanið þurfti upprunalega orðgreininn sem framleiðandi tilgreinir. Ekkert hrátt líkansvar var sett í safn yfirfarins efnis. Öflugri hýst líkön eru rannsóknarkostir. Til dæmis kostar eitt fræðilegt Astra-kall með 600 inn- og 120 úttakseiningum um 0,012 USD við birt $10/$50 á milljón eininga fyrir staðlaða textavinnslu. Rauntöf, gæði á þessu sýni og kostnaður við umframlesningu eru ómæld. Gjaldfrjáls Google API-notkun er kvótabundin og skilmálar um notkun innsendra gagna þarf að kanna fyrir tiltekna keyrslu. Engin skýjaþjónusta fyrir líkön var virkjuð. [Raunkeyrsla](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46738343372) · [AMI-líkan](https://huggingface.co/arnastofnun/Qwen3-4B-wmt26-AMI-en-is) · [Stigatafla Miðeindar](https://mideind.is/en/greinar/ny-og-endurbaett-stigatafla) · [OpenAI](https://developers.openai.com/api/docs/models/gpt-6-astra) · [Google](https://ai.google.dev/gemini-api/docs/pricing)
- Helsinki skilaði 42 dagsettum færslum 1. desember og 43 hinn 2. desember í 6 km raunúrtaki við miðborgina. Fyrra almenna kallið skilaði 0 nothæfum færslum. Opinber útgefandi, hnit, hámarkslengd, staðardagur og staða eru athuguð. Fyrri og síðari leit geymast hvor fyrir sig og deila þjónustukvóta. Ný prófun nær til bilunar í fyrra kallinu. Færslum síðar í mánuðinum er enn hætt við að falla utan afmarkaðs síðufjölda.
- Brest Métropole skilaði nafngreindri opinberri gönguleið á hvoru leitarsvæði, Au fil de la Penfeld í Brest og Le circuit de la Fraise qu’île við Plougastel. Gagnaveitan var tengd við hnitaleit útivistar. Afmörkuð prófun á sérmerktum frönskum hjólaleiðum skilaði engu. Svissneska hjólaleitin heldur fyrra gildissviði. Franska landsviðburðaveitan skilaði svari sem stóðst ekki JSON-lestur. [Raunpróf](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46739409868) · [Opin landupplýsingagögn Brest Métropole](https://www.data.gouv.fr/datasets/les-donnees-geographiques-publiques-de-brest-metropole)
- Myndaleit spjalda samþykkir nákvæmlega sannreyndar CC0-skráningar og breytir eldri Commons-tenglum í staðlaða HTTPS-leyfisslóð. Höfundur, myndarheiti og heimild fylgja og viðbótartakmarkanir fella mynd út. Tvær raunhæfar Commons-myndir sýndu þetta gagnasnið. Sameiginleg spjöld með staðfestu Wikidata-auðkenni geta sýnt studdan íslenskan fróðleik um minjavernd með frumheimild, án viðbótarkalls. Samþykkta Napólí-efnið og uppsetning héldust.

Raunúrtak á Geoapify og Windy er í röðinni staðir, viðburðir/markaðir, matur, útivist, myndavélar og hagnýtt. Tölur í sviga sýna færslur með Wikidata-auðkenni sem er forsenda núverandi myndaflæðis. Auðkennið staðfestir enga mynd sjálft.

| Áfangastaður | Staðir | Viðburðir og markaðir | Matur | Útivist | Vefmyndavélar | Hagnýtt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Puerto de la Cruz | 25 (5) | 3 (0) | 22 (0) | 5 (1) | 1 (0) | 12 (0) |
| Wellington | 25 (1) | 2 (0) | 24 (0) | 22 (4) | 4 (0) | 14 (0) |

- Heimild fylgdi hverri færslu í þessum tveimur úrtökum. Viðburðadálkur mælir markaðsskráningar á þessum stöðum. Virkt myndstreymi var utan prófs. Viðbótarpróf á OSM Wikipedia-merkingum fann enga nýja samsvörun án Wikidata-auðkennis í þessu úrtaki.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/nearby -p 'test_*.py'` stóðst 42 próf á Python 3.12. Á Python 3.9.6 stóðust öll 40 prófin sem eru óháð SQLite. Chromium-fylkið stóðst 160 athuganir við 320, 393, 768 og 1280 px. `reviewed.html` 33, `coverage.html` 114, `culture.html` 20 og `photo-credit.html` 9 athuganir stóðust hver við 320, 393 og 1280 px. Nýjar athuganir ná til bilunar í fyrra Helsinki-kallinu, CC0-skráningar með og án viðbótartakmarkana og skráðrar leiðar með réttan tilvísunarpunkt.
- Næst þarf fleiri nákvæmar sjálfvirkar tengingar við viðfangsefni, einkum fyrir markaði, mat, myndavélar og hagnýta þjónustu. Auka þarf leiða- og dagskrárþekju og halda áfram að prófa birtingarhæfan fróðleik með óháðri staðreyndayfirferð. Raun-Safari á iPhone og iPad bíður heildstæðrar lokaprófunar. Engin virkjun í lifandi appi eða breyting á ferðagögnum fór fram.

## Sameiginlegur fróðleiksgrunnur og 0 kr. rekstur — 1. desember 2026

Grunncommit `c179b80`. Skilyrðið um engan viðbótarrekstrarkostnað er skráð í `CODEX-VERKEFNI.md`. Vinnugreinin virkjar enga nýja reiknings- eða greiðsluþjónustu.

### Framkvæmd og staðfesting

- `nearby-knowledge.json` geymir sex yfirfarnar íslenskar samantektir. Fjórar koma úr fyrri samanburði. Tvær nýjar komu úr sjálfvirkri, lykillausri hnitaleit að viðfangsefnum utan grunnsins. Hún fann Q181189, hringleikahúsið í Arles, og Q626535, Honnō-ji hofið í Kyoto. Codex bar auðkenni og staðhæfingar saman við opinberar frumheimildir og vistaði síðan yfirfarnar samantektir. Frumheimildir staðfesta skráningu Arles-minjanna árið 1981 og árásina á Oda Nobunaga árið 1582 ásamt flutningi hofsins síðar. [UNESCO](https://whc.unesco.org/en/list/164) · [Honnō-ji](https://kyoto-honnouji.jp/en/pages/about)
- Fróðleiksgrunnurinn er lesinn á eftirspurn með auðkennissamsvörun, viðeigandi staðar- eða áfangastaðskafla og leyfðum HTTPS-heimildum. Íslensk Wikipedia heldur forgangi í áfangastaðsköflum og samþykkta Napólí-efnið notar fyrri leið. Staðarspjöld og söguhluti kennileitisspjalds geta endurnýtt yfirfarinn texta. Einungis nákvæm staðasamsvörun fær slíkan texta. Myndaleiðin sannreynir áfram viðfangsefni, leyfi og höfund. Raunpróf fengu myndaskráningu með höfundarnafni og leyfum CC BY 3.0 fyrir Arles og CC BY-SA 3.0 fyrir Honnō-ji. Það próf mældi lýsigögn frá Commons.
- Undirbúningur með `knowledge-base.py prepare` skilar stöðugum auðkennum, opinberum heimildum og afmörkuðum áratalssönnunum til yfirferðar þegar þær eru tiltækar. Fyrir Arles og Kyoto fundust engar ótvíræðar áratalssönnur sem stóðust sjálfvirku síuna. Vistun með `merge` hafnar uppkasti, framtíðardagsetningu og villandi eða óleyfilegri slóð. Hún heldur fyrri efni, ver gegn samtímis skrifum og endurtekin keyrsla með sömu gögnum breytir engu. Vélrænar athuganir sýna lögun og uppruna. Codex-yfirferð við frumheimild staðfestir merkingu fyrir vistun.
- Undirbúningur opinbers leitarsvars nær til allra sex flokka og sleppir ferðagögnum og óstaðfestum lýsingum. Fyrstu sex yfirförnu samantektirnar eru allar um áhugaverða staði. Í raunsvörum Geoapify í Arles stóðust 25 færslur fyrir mat og drykk og 9 hagnýtar færslur með nákvæmri tegund, þar á meðal kaffihús, apótek, hraðbankar og salerni. Varaleit sýnir slík íslensk tegundarheiti þegar veitan gefur eina ótvíræða tegund. Óljós tegund fær áfram almennt heiti.

### Gjaldfrjálsir kostir

| Veita | Opinber kvóti og skilyrði | Staða |
| --- | --- | --- |
| Google Gemini 3.8 Flash | Ókeypis inn- og úttak þar sem gjaldfrjáls notkun er tiltæk. Virk mörk ráðast af verkefni. Skilmálar um notkun innsendra gagna gilda og gjaldfrjálst verkefni þarf að vera án greiðslutengingar. | Gæði íslensku, aðgangur og virkur kvóti verkefnisins óstaðfest. [Verð](https://ai.google.dev/gemini-api/docs/pricing) · [Kvótar](https://ai.google.dev/gemini-api/docs/rate-limits) |
| Groq Qwen3.8-27B | Birt Free Plan mörk eru 30 beiðnir/mín., 1.000 á dag, 8.000 einingar/mín. og 200.000 einingar á dag. Reikningsmörk geta verið önnur. | Gæði íslensku og aðgangur óstaðfest. [Gjaldfrjáls mörk](https://console.groq.com/docs/rate-limits) |
| Cloudflare Workers AI | Workers Free býður samtals 10.000 Neurons á UTC-sólarhring og stöðvar keyrslur við mörkin. Próf þarf að staðfesta að viðkomandi líkan sé fáanlegt á Free. | Aðgangur og íslensk gæði óstaðfest. [Verð og hegðun við kvótaþrot](https://developers.cloudflare.com/workers-ai/platform/pricing/) |

- Engin þessara hýstu gervigreindarveitna var virkjuð. Lesþjónustan hafnar eldri Azure-stillingu fyrir þýðingu. Sjálfvirk ýtikeyrsla eldri þýðingarprófa var tekin úr sambandi. Engin áður ófullnægjandi vél var endurkeyrð. Við val á nýrri veitu þarf Free-aðgang sem stöðvast við kvótaþrot, föst innri beiðnamörk og geymslu yfirfarinna svara. Samfelld gögn styðjast við opnar heimildir og geymdar samantektir.
- Næst þarf að staðfesta efnisgæði eins öflugra Free-líkans á föstu fyrra sýni þegar greiðslulaus aðgangur er tiltækur. Sjálfvirk efnisöflun þarf áfram fleiri gagnaveitur og staðarauðkenni í viðburðum og mörkuðum, mat, útivist, vefmyndavélum og hagnýtu. Raun-iPhone/iPad bíður heildstæðrar lokaprófunar.

### Prófanir

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/nearby -p 'test_*.py'` skilaði 49 staðnum prófum. Fimm sértæk próf á fróðleiksgrunninum stóðust einnig á Python 3.9.6. Chromium-fylkið stóðst 160 stýrðar athuganir við 320, 393, 768 og 1280 px. `culture.html` stóðst 22, og `reviewed.html` 33, við 320, 393 og 1280 px. Prófin ná m.a. til árekstra í staðaflokkun, höfnunar á rangri heimild, varðveislu íslensks frumtexta og endurnýtingar þegar greinarveita bilar. [Leiðbeiningar](tests/nearby/README.md#sameiginlegur-fróðleiksgrunnur)

## Efnisöflun við nýja leit og greiðslulaus prófun — 1. desember 2026

Grunnur `0f21e9d`. Við endurupptöku var fjargreinin á `e787c56` með raunprófuðu sniði drykkjarbrunna Vínar. Óinnritaðar breytingar á fróðleiksgrunni, vinnsluröð og prófunarforriti voru varðveittar og kláraðar.

- Fróðleiksgrunnurinn er kominn í 11 yfirfarnar færslur í öllum sex undirflokkunum. Ný viðfangsefni eru Fallas í Valensíu, Wiener Schnitzel, Aare-hjólaleiðin frá Spiez til Bern, myndavél við Rathauspark og skráður drykkjarbrunnur í Vín. Opinber skráningarheimild og nálæg hnit þurfa að passa fyrir spjöld sem hafa ekkert Wikidata-auðkenni. Ábending um hjólaleið er bundin við skráðan áfanga og lýsing á myndavél staðfestir enga virkni straums. [Fallas](https://ich.unesco.org/en/RL/fallas-of-valencia-00859) · [Vínaruppskrift](https://www.wien.info/en/dine-drink/viennese-cuisine/recipes/meat-fish/schnitzel-357484) · [SchweizMobil](https://schweizmobil.ch/en/cycling-in-switzerland/route-8/stage-3) · [Rathauspark](https://www.wien.gv.at/en/leisure/rathauspark)
- Valkvæð staðbundin SQLite-biðröð safnar sjálfkrafa opinberum færslum úr nýrri áfangastaðaleit í öllum flokkum. Upprunatengill og flokkur koma í veg fyrir tvítekna vistun. Ferðakenni, notandi, hnit, leynigildi og úrelt svör fara utan geymslu. Biðröðin heldur allt að 2.000 færslum og hreinsar færslur eldri en 120 daga við næstu vistun. Hún er endurnýtanlegt inntak í Codex-yfirferð. Útgáfa samantekta byggir áfram á yfirferð og gögn fyrir óþekktan stað fara áfram um núverandi sjálfvirka leit.
- Opinber WFS-veita Vínar skilaði 15 síuðum drykkjarbrunnum í 5 km prófleit. Nákvæm WFS-heimild fyrsta brunns skilaði einni færslu. Kóðinn styður leiðina í varaleit hagnýtra staða og heldur Drykkjarvatn-síunni þegar fyrirliggjandi leit skilar engu. Aðeins samþykkt opinber flokkun og hnit eru notuð. Vatnsrennsli og opnunartími voru utan prófs. [Raungagnakeyrsla](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46746142692) · [Rekstraraðili og leyfi](https://www.data.gv.at/datasets/2ed52078-7e55-40ea-8036-0d89118a06f4?locale=de)
- Fróðleiksgrunnurinn mældist 6.726 bæti, eða 2.370 bæti með gzip. Miðgildi 12 staðbundinna HTTP-lestra og JSON-vinnslu var 1,02 ms. Álagspróf á SQLite með 2.000 stýrðum dæmum tók 413.696 bæti og síðasta 100 færslna vistunin tók um 4,1 ms. Símahraði á farsímaneti og þjónustusvör hýstra líkana eru ómæld.
- Afmörkuð HTTPS-köll til Gemini, Groq og Cloudflare stoppuðu við netgátt og viðeigandi leyndarmál fundust ekki. Keyrsla prófunarforrits skilaði `missing_credentials` fyrir allar þrjár. Engin raunályktun, greiðsla eða veituvirkjun fór fram. Óstaðfest eru virk verkefnismörk og gæði íslensku. Aðskilið prófunarforrit notar opinberu sýnin, setur viðkomandi lyklana aðeins í beiðnihausa, krefst staðfests greiðslulauss reiknings og telur allt að fjögur upphafsköll á veitu á dag í SQLite. Stýrð prófun sýndi að næsta svar er aðeins valið ef það hefur nákvæmlega samþykkt svarauðkenni og stenst staðreyndaathuganir. Hýst líkan er utan keyrsluflæðis Ferðakerfisins. [Uppsetning leyndarmála og prófa](tests/nearby/README.md#opinber-gögn-í-biðröð-og-samanburður-á-free-líkönum)
- 54 Python-próf stóðust og sjö leiða- og tækjapróf stóðust á Python 3.9.6. Chromium-fylkið stóðst 160 athuganir á fjórum skjábreiddum. Stýrða heimildaprófið stóðst 35 athuganir við 320, 393 og 1280 px. Raun-Safari á iPhone og iPad bíður heildstæðrar lokaprófunar. Samþykkta Napólí-efnið er varðveitt. Engin birting eða breyting á lifandi Ferðakerfinu fór fram.

## Cloudflare Workers AI og þýðingarsýni — 2. desember 2026

Notandi staðfesti vistun `CLOUDFLARE_API_TOKEN` og `CLOUDFLARE_ACCOUNT_ID` í Supabase Edge Function Secrets. Tenging við Supabase verkefnaskrá og lista yfir Edge Functions tókst. Aðeins lifandi Ferðakerfisverkefnið var tiltækt og þar var engin aðskilin Cloudflare-prófunaraðgerð. Leyndarmálin voru ótiltæk í Codex Cloud þar sem útleið á `api.cloudflare.com` var jafnframt óheimil. Afmörkuð keyrsla í því umhverfi skilaði `missing_credentials`. Raunályktun, virkur kvóti reiknings og gæði svara eru enn óstaðfest. Engin aðgerð, gagnagrunnur eða leyndarmál var breytt í Supabase.

`hosted-writing-benchmark.py --task translate` endurnýtir fjögur fyrri opinber þýðingarsýni á ensku, frönsku, spænsku og japönsku. Prófið athugar varðveislu staðreynda, talna og sérnafna og skilar málfarsathugasemdum til yfirferðar á náttúrulegri íslensku þegar svör fást. Gemma 4 26B A4B IT er valið fyrir Cloudflare-prófið. Opinbera Playground-sýnið skilaði tengivillu í vafra og engin þýðing fékkst þar. Stýrð próf staðfestu haus fyrir leynilykil, hreinsaðar villustöður, mælingu táknanotkunar og höfnun á styttu svari eða breyttu ártali. Öll 56 Python-próf stóðust. [Lýsing á líkaninu](https://developers.cloudflare.com/workers-ai/models/gemma-4-26b-a4b-it/)

Cloudflare birtir 10.000 Neurons á UTC-sólarhring fyrir Workers Free. Opinber skilmálasíða segir að framhaldsköll mistakist þegar kvótinn þverr. Þetta er staðfest lýsing á Free-áætluninni. Staða reiknings notandans og eftirstöðvar voru óstaðfestar. Prófunin er sjálfstæð frá Ferðakerfinu og tekur fyrirfram frá mest fjögur köll á veitu á UTC-sólarhring, án endurtilrauna. [Cloudflare](https://developers.cloudflare.com/workers-ai/platform/pricing/) · [Prófunarskipun](tests/nearby/README.md#cloudflare-þýðingarpróf)

### Staða eftir birtingu skýjastillinga

- Grunnur `8323739` staðfestur á GitHub. Codex Cloud skráði nýjustu birtu stillingaútgáfuna með auðkennisendingu `1998703`, en virka vinnuvélin var áfram tengd eldri útgáfu með endinguna `ded9174c`. Virka netstefnan taldi ekki `api.cloudflare.com` upp og hvorugt Cloudflare-leynigildið var tiltækt í keyrsluumhverfinu. Lykilnöfn eru hástafanæm. Prófunarforritið les `CLOUDFLARE_API_TOKEN` og `CLOUDFLARE_ACCOUNT_ID`.
- Ein lesbeiðni án auðkenningar á `https://api.cloudflare.com/client/v4/user/tokens/verify` fékk CONNECT 403 frá netgátt Codex fyrir tengingu við Cloudflare. Staðfestingu á beiðni um að bæta léninu við virku vinnuvélina lauk án breytinga. Engin líkansbeiðni var send og ekkert leynigildi var birt.
- Gjaldskrá Cloudflare tilgreinir 10.000 Neurons á dag með endurstillingu kl. 00:00 UTC og fyrir Gemma 4 26B A4B IT mælist notkun sem 9.091 Neurons á milljón inntakstákna og 27.273 á milljón úttakstákna. Reikningsáætlun, eftirstöðvar kvótans, virkni líkansins, gæði íslensku, varðveisla staðreynda og svarhraði bíða raunprófs. [Gjaldskrá Cloudflare](https://developers.cloudflare.com/workers-ai/platform/pricing/)
- Næst skal nota nýja vinnuvél sem ræsist af nýjustu birtu umhverfisútgáfunni. Staðfestið lén og bæði leynigildi á vélinni og Workers Free á viðkomandi reikningi áður en fyrirliggjandi fjögurra sýna próf er keyrt. Aðeins stöðuskrá breyttist í þessari lotu.

### Aðgangspróf á nýjustu birtu Cloud-stillingu — 2. desember 2026

- Vinnugreinin `codex/hug-03-04-coverage` var sótt af GitHub á `dcc7215ff68efde2a327bdced8d5ac8be213849b`. Virka Cloud-stillingin samsvaraði nýjustu birtu útgáfunni (ending `9c6e030`). Netstefnan var virk og leyfði `api.cloudflare.com`. Cloud merkti báðar leynigildistengingar `ready` og Python staðfesti að `CLOUDFLARE_API_TOKEN` og `CLOUDFLARE_ACCOUNT_ID` væru báðar til staðar og ótómar. Gildin voru ekki birt.
- Ein auðkennd lesbeiðni með Python `urllib.request` á `GET /client/v4/accounts/{account_id}/subscriptions` náði til Cloudflare. Svarið bar `CF-Ray` og var HTTP 403 með Cloudflare-villukóða `10000` (`Authentication error`). Auðkenning við áskriftarendapunktinn tókst því ekki. Svarið greinir ekki milli vanda með auðkenni, staðgöngu leynigildis í beiðni og heimildir lykils. Endapunkturinn krefst `Billing Read` eða `Billing Write`. [Cloudflare API — List Subscriptions](https://developers.cloudflare.com/api/resources/accounts/subresources/subscriptions/methods/get/)
- Staðbundin sniðathugun sýndi jafnframt að gildið sem Python sér í `CLOUDFLARE_ACCOUNT_ID` stenst ekki kröfu fyrirliggjandi prófunarskriftu um 32 lágstafa sextándakerfisstafi. Athugunin sýnir hvaða gildi skriftan getur unnið með fyrir sendingu, en staðfestir ekki snið reikningsauðkennisins í leyndarmálageymslunni.
- Prófun var stöðvuð við 403 samkvæmt fyrirmælum. Engin endurtilraun fór fram og ekkert kall var sent í Gemma 4. Workers Free og eftirstöðvar kvótans eru óstaðfest. Gæði íslenskunnar, varðveisla staðreynda, svarhraði og raunnotkun kvóta eru ómæld. Aðeins þessi skrá breyttist. Engin gjaldskyld þjónusta var virkjuð, lifandi Supabase var ósnert og engin sameining í `main` fór fram.

### Ný birting Cloud-stillingar — 3. desember 2026

- GitHub-vinnugreinin geymdi síðustu stöðufærslu í commit `4143112`. Eftir að vinnuvélin var tilbúin sýndi stöðukönnun Codex Cloud að birting með endingu `01737ae` væri nýjust, en vinnuvélin keyrði enn útgáfu `9c6e030` á stillingastigi 1. Netstefna eldri útgáfunnar leyfði `api.cloudflare.com` og báðar Cloudflare-leynigildistengingarnar báru stöðuna `ready` þar. Sú staða staðfestir eingöngu tengingarnar á eldri útgáfunni.
- Engin Cloudflare-beiðni var send í þessari lotu. HTTP 403 í fyrri færslu á við eldri stillingar. Auðkenning, rétt reikningsauðkenni og Workers Free á reikningnum bíða lesprófs í vinnuvél sem ræsist af birtu útgáfunni `01737ae`. Fjögurra sýna Gemma 4 prófið bíður staðfestingar á auðkenningu og gjaldfrjálsri notkun. Engin leynigildi voru birt, engin gjaldskyld þjónusta virkjuð, lifandi Supabase var ósnert og engin sameining í `main` fór fram.

### Staðfesting á Cloud-útgáfu 01737ae og Cloudflare-aðgangi — 3. desember 2026

Fjargreinin `codex/hug-03-04-coverage` var sótt með `git fetch` og staðfest með `git ls-remote` á `5183c9ed7cd75e00f4f2a05b6cb8101ef27f1292`. Lesin voru `AGENTS.md`, `CODEX-VERKEFNI.md`, `CODEX-AFHENDING.md`, fyrri stöðufærslur og viðeigandi hlutar gildandi ákvarðana og verkefnalista. Sérstök afhending Vinnsluspjalls 6 og upprunaleg HUG-03/04 Sources-skjöl voru ótiltæk í vinnusvæðinu.

- Stöðukönnun eftir ræsingu staðfesti að útgáfa vinnuvélarinnar og nýjasta birta útgáfan væru báðar `01737ae`. Athuganir voru gildar, netstefnan virk og `api.cloudflare.com` leyft. Báðar lénabundnu Cloudflare-tengingarnar voru merktar `ready`.
- Fjögur auðkennd `GET` lesköll með Python `urllib.request` náðu til Cloudflare og fengu `CF-Ray`. `/client/v4/user/tokens/verify` skilaði HTTP 200, `success: true` og `status: active`. `/client/v4/accounts?per_page=2` skilaði HTTP 200 án reikningsauðkennis á gildu sniði í svari. `/client/v4/accounts/{account_id}` skilaði HTTP 403 (9109) og `/client/v4/accounts/{account_id}/subscriptions` skilaði HTTP 403 (10000).
- `CLOUDFLARE_ACCOUNT_ID` var til staðar í ferlinu en stóðst ekki sniðkröfu prófunarskriftunnar um 32 lágstafa sextándakerfisstafi, jafnvel eftir að bil voru fjarlægð af endum. Athugunin nær til gildisins sem forritið fær. Snið undirliggjandi gildis í leyndarmálageymslunni og staðganga þess í slóð eru óstaðfest. Réttur reikningur, Workers Free og eftirstöðvar kvóta eru því óstaðfest. [Cloudflare API — List Subscriptions](https://developers.cloudflare.com/api/resources/accounts/subresources/subscriptions/methods/get/)
- Engin Gemma 4 beiðni var send. Næst þarf að staðfesta að `CLOUDFLARE_ACCOUNT_ID` skili nothæfu auðkenni rétts reiknings til prófunarferlisins og staðfesta Workers Free og virkan kvóta á sama reikningi í stjórnborði eða með viðeigandi lesaðgangi. Að því loknu má keyra fyrirliggjandi `hosted-writing-benchmark.py --task translate` samkvæmt [prófunarleiðbeiningunum](tests/nearby/README.md#cloudflare-þýðingarpróf).
- Aðeins `CODEX-STADA.md` breyttist og `git diff --check` stóðst. Engin leynigildi voru birt, engin gjaldskyld þjónusta virkjuð, lifandi Supabase var ósnert og engin sameining í `main` fór fram.

### Cloudflare-aðgangur eftir leiðréttingu á Account ID — 3. desember 2026

Fjargreinin `codex/hug-03-04-coverage` var staðfest með `git ls-remote` og sótt með `git fetch` á `c39dc7f20012901247024d1b83f2a8a9e56fca7e`. Farið var yfir `AGENTS.md`, `CODEX-VERKEFNI.md`, `CODEX-AFHENDING.md`, stöðusöguna og viðeigandi ákvarðanir og verkefnaskrár HUG-03/04. Breytingar frá `8323739`, þar sem þýðingarprófið var undirbúið, voru eingöngu í stöðuskránni.

- Codex Cloud staðfesti eftir ræsingu að virk útgáfa og nýjasta birta útgáfan væru báðar `cecfgver_6b11b339f080819bb21904fcd3366485`. Athuganir voru gildar, netstefnan virk og `api.cloudflare.com` leyft. `CLOUDFLARE_ACCOUNT_ID` var tilbúin sem venjuleg umhverfisbreyta og `CLOUDFLARE_API_TOKEN` sem tilbúið HTTP-leynigildi bundið við lénið. Gildið sem Python fékk fyrir Account ID stóðst `[0-9a-f]{32}` án þess að fjarlægja bil eða breyta stafstöðu.
- Auðkennd lesköll með Python `urllib.request` náðu til Cloudflare og báru `CF-Ray`. Allar slóðir í töflunni eru undir `/client/v4`. GraphQL-beiðnin notaði HTTP POST fyrir lesfyrirspurn.

| Athugun | Niðurstaða |
| --- | --- |
| `GET /user/tokens/verify` | HTTP 200, `success: true`, `status: active` |
| `GET /accounts/{account_id}/ai/models/search` | HTTP 200, Gemma 4 fannst í líkanaskránni |
| `GET /accounts` | HTTP 200, engir reikningar sýnilegir lyklinum |
| `GET /accounts/{account_id}` og `GET /user/tokens/{token_id}` | HTTP 403, kóði `9109` |
| `GET /accounts/{account_id}/subscriptions` og `GET /accounts/{account_id}/entitlements` | HTTP 403, kóði `10000` |
| `POST /graphql`, lesfyrirspurn um Workers AI frá miðnætti UTC | HTTP 200, `data: null` og GraphQL-villan `not authorized for that account` |

Cloudflare veitti virka lyklinum aðgang að líkanaskrá en hafnaði lestri á áskrift og notkun fyrir stillta reikninginn. Áskriftarendapunkturinn krefst `Billing Read` eða `Billing Write`. Fyrir GraphQL tilgreinir Cloudflare `Account Analytics: Read` á viðkomandi reikningi. Þar sem lestur á lyklastefnunni fékk einnig 403 er óstaðfest hvort vanti tiltekna heimild, reikningsumfang eða hvort stillta auðkennið vísi á rangan reikning. Engin frekari breyting á Cloud-stillingum var gerð. [Áskriftir](https://developers.cloudflare.com/api/resources/accounts/subresources/subscriptions/methods/get/) · [GraphQL-lesheimildir](https://developers.cloudflare.com/analytics/graphql-api/getting-started/authentication/api-token-auth/)

Almenni Workers Free-kvótinn fyrir Workers AI er 10.000 Neurons á dag og endurstillist kl. 00:00 UTC. Cloudflare skráir Gemma 4 26B A4B IT sem tiltækt á Workers Free. Áætlun stillta reikningsins og eftirstöðvar dagskvótans eru óstaðfestar. Staðfesta þarf bæði á sama reikningi í stjórnborði eða með afmörkuðum lesaðgangi áður en fjögurra sýna prófið er keyrt. [Gjaldskrá Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/) · [Aðgengi að Gemma 4](https://developers.cloudflare.com/changelog/post/2026-07-28-models-require-workers-paid/)

`PYTHONDONTWRITEBYTECODE=1 python3 tests/nearby/hosted-writing-benchmark.py --task translate` lauk án netkalla og skilaði `free_plan_unverified` fyrir Cloudflare. Fjögur fyrirliggjandi sýni bíða raunprófs. Þýðingargæði, varðveisla staðreynda og svarhraði eru því ómæld. Fjöldi Gemma 4-ályktunarbeiðna í þessari lotu var 0 og prófið tók engan Workers AI-kvóta. Aðeins `CODEX-STADA.md` breyttist og `git diff --check` stóðst. Engin leynigildi voru birt, engin gjaldskyld þjónusta virkjuð, lifandi Supabase var ósnert og engin sameining í `main` fór fram.

## HPLT v2.0 á 20 ferðatextum — 3. desember 2026

Afmarkað próf á `codex/hplt-v2-translation-probe` frá `6dde0c8`. Eldra samanburðarprófið notaði HPLT v1.0 á þremur enskum sýnum. Nýja prófið notaði óbreyttar MarianNMT-þyngdir HPLT v2.0 á 20 nýjum sýnum úr sex flokkum. Cloud-vinnuvélin fékk `CONNECT 403` við niðurhal frá Hugging Face. Prófið keyrði á venjulegum CPU-keyrslubúnaði GitHub Actions í opinberu geymslunni. [Staðfest raunkeyrsla](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/47194824839)

- 20/20 þýðingar fengust. Líkanshleðsla tók 1,99 sek. Upphitun tók 0,26 sek. Miðgildi eftir upphitun var 1,49 sek. á sýni. Fjöldi sýna sem stóðust vélrænar athuganir var 17/20. Við efnis- og málfarsyfirferð féll hvert sýni á að minnsta kosti einu birtingarviðmiði. Dæmi eru breyttir ofnæmisfyrirvarar og brottfall verðs, afbókunargjalds og endurgreiðsluskilyrða.
- Endurkeyranlegt forrit, 20 frumtextar, óbreytt JSONL-raunúttak og skýrsla eru í `tests/nearby/hplt-v2/`. Keyrsluskref eru í `.github/workflows/hplt-v2-probe.yml`. Prófið og niðurstöðurnar eru varðveitt sem rannsóknargögn. [Skýrsla og endurkeyrsla](tests/nearby/hplt-v2/README.md)

**Ákvörðun notanda.** Þessi HPLT-útfærsla stenst ekki kröfur um sjálfvirka birtingu íslenskra þýðinga. HPLT verður hvorki tengt við appið né sett í hýsingu. Krafan um vandaða sjálfvirka íslensku með 0 kr. rekstrarkostnaði er áfram í gildi og óleyst.

## Leiðir að sjálfvirkri íslensku án rekstrarkostnaðar — 3. desember 2026

Rannsóknargrein `codex/icelandic-translation-research` frá `ced6d4c`. Fyrri próf á HPLT, OPUS-MT, NLLB, M2M100 og grunnlíkönum voru endurnýtt sem sönnunargögn. Ákvörðun um HPLT stendur. Appinu var ekki breytt og hvorki áskrift né hýsing stofnuð.

- **eTranslation.** Framkvæmdastjórn ESB býður gjaldgengum notendum ókeypis aðgang án birts heildarnotkunarþaks. Ísland er með í gildissviðinu og íslenska í API-tungumálalista. REST v2 krefst API-auðkenningar og móttöku á HTTPS-svarslóð. Ein beiðni má vera allt að 20 MB. Gjaldgengi Ferðakerfisins, raunveruleg álagsmörk og ferðatextagæði eru óstaðfest. [Aðgangur og kostnaður](https://translation.ec.europa.eu/tools-and-resources/ai-translation-and-language-tools_en) · [Íslenska og beiðnamörk](https://website-translation.language-tools.ec.europa.eu/automated-translation_en) · [REST v2](https://language-tools.ec.europa.eu/dev-corner/etranslation/rest-v2/introduction)
- **Hýst líkön.** Google Gemini Free notar verkefnissértæk mörk og skilar 429 við takmörkun. Groq birtir 30 köll á mínútu, 1.000 köll á dag og 8.000/200.000 tákn á mínútu/dag fyrir Qwen3.8-27B á Free. OpenRouter `:free` leyfir 20 köll á mínútu og 50 á dag án inneignarkaupa. Lyklar voru ótiltækir og íslensk gæði í ferðatexta óprófuð í þessari lotu. Hýst API leysir ekki geymslu lykils, skyndiminni eða hugsanlegan kostnað við rekstur bakenda. [Gemini](https://ai.google.dev/gemini-api/docs/rate-limits) · [Groq](https://console.groq.com/docs/rate-limits) · [OpenRouter](https://openrouter.ai/collections/free-models/)
- **Aðrar veitur.** Vefinneign Málstaðar nýtist ekki í API þar sem þýðing kostar 1 kr. á 100 stafabil auk aðgangsskilmála áskriftar. Azure F0 styður íslensku og hefur 2 milljónir stafa á mánuði en nýr venjulegur Azure-reikningur krefst korts. Google Cloud Translation styður íslensku og veitir mánaðarlega inneign fyrir fyrstu 500.000 stafi NMT en krefst virkrar greiðslutengingar. AWS Translate styður íslensku en birti tímabundið 12 mánaða tilboð með verðskrá utan marka. [Málstaður](https://mideind.is/is/greinar/forritaskil-api-a-malstad) · [Azure F0](https://azure.microsoft.com/en-us/pricing/details/translator/) · [Azure-aðgangur](https://azure.microsoft.com/en-us/pricing/purchase-options/azure-account) · [Cloud Translation](https://cloud.google.com/products/translate/pricing) · [AWS Translate](https://aws.amazon.com/translate/pricing/)
- **Opnar heimildir.** Nýr afmarkaður lestur sýndi íslenska Wikipedia-grein fyrir Mont-Saint-Michel (Q20892, útgáfa 1951527, 684 stafa inngangur). Bonn Hauptbahnhof, Guggenheim Bilbao og Pula Arena höfðu enga íslenska grein tengda í úrtakinu. Wikidata gaf 18. október 1997 fyrir formlega opnun Guggenheim. Safnið segir sjálft að það hafi fyrst opnað almenningi 19. október. Bonn-opnunardagur vísaði aðeins til Wikipedia og Pula-ártal var á ársnákvæmni í júlíanska tímatalinu. Athugunin mælir heimildagæði á fjórum völdum viðfangsefnum. Hún mælir ekki almenna áfangastaðaþekju. [Mont-Saint-Michel](https://is.wikipedia.org/w/index.php?oldid=1951527) · [Wikidata um Guggenheim](https://www.wikidata.org/wiki/Q179199#P1619) · [Opinber opnun almennings](https://www.guggenheim-bilbao.eus/en/exhibitions/the-guggenheim-museums-and-the-art-of-this-century)
- Fyrirliggjandi fróðleiksgrunnur geymir 11 færslur í 6.726 bætum. Um 1.000 sambærilegar færslur yrðu um 0,6 MB óþjappaðar miðað við sama meðaltal. Sjálfvirk leit getur fundið ný viðfangsefni án borgarlista, en staðreyndir og tiltækt íslenskt frumefni ráðast af heimildum. Geymsluminni eftir staðarauðkenni, heimildarútgáfu og gildistíma minnkar fjölda kalla. Verð, opnun, leiðir og viðburðir þurfa styttri endurstaðfestingu en stöðug söguleg atriði. Wikimedia birtir 10 köll á mínútu fyrir óauðkenndan bakenda og 200 með User-Agent sem stenst skilyrði. Við 429 ber að virða `Retry-After`. [Mörk Wikimedia](https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits)

Hnitaleit innan 2 km fann 7 enskar greinar með Wikidata-auðkenni við Cuenca og 8 við Ptuj. Eitt safnkall í Wikidata um íslenska greinatengla skilaði `maxlag` og `Retry-After: 5`. Þekja íslenskra greina fyrir þessar 15 færslur var því óstaðfest. Varnarleið má halda síðasta gilda svari meðan heimild jafnar sig.

AMI en→is var raunprófað með LoRA-viðbót Árnastofnunar og Qwen-orðgreini á venjulegum CPU-búnaði GitHub Actions. Eldra AMI-prófið notaði grunnlíkanið til textasmíði. Hleðsla að meðtöldu niðurhali tók 215,27 sek. og 47,35–47,89 sek. tók að mynda hvert svar. Öll þrjú svör náðu 112 tákna hámarki og blönduðu enskum leiðbeiningum við úttakið. Í íslenska hluta G03 varð gjald vegna síðbúinnar afbókunar að endurgreiðslu og M02 breytti jarðhnetum í hörfræ. T02 varðveitti tíma og leiðarnúmer en skilaði stirðu orðalagi. Ekkert svar var birtingarhæft. Prófið náði til viðbótarinnar með einni einfaldri fyrirmælagjöf. Heildarkerfi Árnastofnunar með sjálfvirkri orðabókarleit, svipuðum dæmum og endurkeyrslum var utan prófs. Óbreytt úttak er í `tests/nearby/icelandic-research/ami-results.jsonl`. [Raunkeyrsla](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/47216842744) · [WMT-lýsing Árnastofnunar](https://aclanthology.org/2026.wmt-main.79/)

Bergamot/WASM prófið stöðvaðist við niðurhal. GitHub LFS-aðgangur var ótiltækur úr vinnuvélinni, skráarslóð fasta GitHub-revisionsins gaf 404 á GitHub Actions og sía fyrir en→is í útgáfuskrá Mozilla Remote Settings skilaði engu samstæðu skráasetti. Ekkert ferðasýni var þýtt í því prófi. [Keyrslusönnun](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/47216780623) · [Mozilla og Bergamot](https://firefox-source-docs.mozilla.org/toolkit/components/translations/resources/03_bergamot.html)

Engin leið í þessari lotu var staðfest sem vönduð sjálfvirk íslenska fyrir nýja áfangastaði með 0 kr. rekstrarkostnaði. HPLT, OPUS-MT, M2M100 og NLLB voru ekki endurkeyrð. Miðeindar-stigataflan og WMT-mat geta hjálpað við forval. Birtingarhæfi þarf sérstaka athugun á sérnöfnum, tölum, takmörkunum og skilmálum í ferðatexta. Eina ráðlagða næsta skrefið er afmörkuð staðfesting eTranslation REST v2 með fyrirliggjandi aðgangi gjaldgengs aðila, ef hann er tiltækur, áður en ákvörðun er tekin um frekari þróun. Hún þarf að ná til notkunarheimildar, virkra álagsmarka, kostnaðar við móttöku svars og erfiðra ferðasýna.

### HUG-03/04 — þekjuúttekt og enskur frumtexti — 4. desember 2026

Úttektin miðast við `01aff6f`. Keyrð voru 60 pör áfangastaðar og flokks í Chromium. Edinborg, Montevideo og Ptuj áttu enga samsvarandi færslu í fyrirfram yfirförnum grunni. Íslensk og ensk Wikipedia og Wikidata skiluðu samtals 216 HTTP 200 svörum í sértækum köllum. Sex köll á aðrar tungumálaútgáfur Wikipedia náðu ekki í gegn úr vinnuvélinni. Sömu auðkenningar-, lands-, hnita- og textareglur og í appinu völdu efnið. Valfrjálsa þýðingarleiðin var gerð ótiltæk í prófinu. Úttektin í vefmyndavélum og hagnýtu efni náði til fyrirliggjandi íslenskrar efnisleiðar og samsvörunar fyrirliggjandi skráðra færslna. Lifandi myndstreymi, staðbundið framboð og dagskrá voru utan textaúttektarinnar. [Texti, heimildir og mat fyrir hvern reit](tests/nearby/icelandic-content-audit.tsv)

| Áfangastaður | Áhugaverðir staðir | Viðburðir | Matur og drykkur | Útivist | Vefmyndavélar | Hagnýtt |
| --- | --- | --- | --- | --- | --- | --- |
| Róm | S · saga, Colosseum og Forum | — | — | — | — | — |
| Napólí | S · aldur borgar; G · kennileiti | — | Y · sjö réttir og drykkir | — | — | — |
| Vín | S · listasafn, háskóli og skjaldarmerki | S · skautasvell og íþróttir | Y · schnitzel; X · Vínarfundurinn | — | Y · Rathauspark | Y · einn drykkjarbrunnur |
| Kaupmannahöfn | S · Rósenborg og ráðhús | S · knattspyrnufélög | Y · fjórir réttir og drykkir | — | — | — |
| Valensía | G · safnaheiti og tegundir | Y · Fallas | — | — | — | — |
| Bern | S · miðborg og skjaldarmerki | S · Gurtenfestival og Young Boys | — | Y · Aare-hjólaleiðin | — | — |
| Tókýó | S · Edó; G · kennileiti | S · knattspyrnufélög | — | — | — | — |
| Edinborg | S · borgarsaga og kastalinn | — | — | S · landslag og jarðfræði | — | — |
| Montevideo | G · tvö torg | — | — | — | — | — |
| Ptuj | — | — | — | — | — | — |

**S** er viðeigandi sjálfvirkur íslenskur fróðleikur (12 af 60 reitum). **G** er sjálfvirkt heiti, tegund eða grunnstaðreynd. **Y** er fyrirfram yfirfarinn íslenskur texti (sjö reitir). **X** er sjálfvirkur texti sem stenst ekki efnismat. **—** merkir að fróðleikur birtist ekki í prófuðu íslensku efnisleiðinni. Viðburðatextar eru almennt sögulegir eða lýsandi. Reitir um mat með yfirlestur innihalda stuttan inngang fyrir hvert atriði í gagnatöflunni.

Valið missti af viðeigandi íslenskum yfirlitstexta um Montevídeó, fróðleik um Vesúvíus við Napólí og sérgrein um Ólympíuleikana í Tókýó. Almennar greinar um paellu og haggis draga úr matargötum, með þrengri fullyrðingum um staðbundna hefð. Opnar landsgreinar ná ekki að fylla staðbundin göt í Ptuj. Opinber ræðisráðgjöf er gagnleg með tengli í hagnýtum flokki. Endurbirtingarleyfi fyrir þá ráðgjöf var óstaðfest. [Montevídeó](https://is.wikipedia.org/w/index.php?oldid=1932406) · [Vesúvíus](https://is.wikipedia.org/w/index.php?oldid=1889571) · [Ólympíuleikarnir](https://is.wikipedia.org/w/index.php?oldid=1831226) · [Ráðgjöf Stjórnarráðsins](https://www.stjornarradid.is/default.aspx?PageID=976cf726-107a-11e7-940e-005056bc4d74)

Breyttir keyrsluhlutar eru `nearby-culture.js` og útgáfutilvísunin í `index.html`. Enski úrdrátturinn birtist í fróðleiksköflum og kennileitisspjöldum sem hafa viðeigandi enskan texta á staðfestum greinarauðkennum og CC BY-SA. Hann ber „Á ensku“, heimildarútgáfu, leyfi og hnapp sem afritar bara úrdráttinn. Hnappurinn velur textann ef klemmuspjald er óaðgengilegt. Sami myndakóði fær myndaramma og uppsprettur. Drykkjaleit greinir nú „Vínarfundurinn“ frá víni og íþróttaleit greinir `Transport` frá `Sport`. `Food` er viðurkennd fyrirsögn matarkafla. Gildandi ákvörðun og verkefnaskrár geyma breytta kröfu.

Endurtekin raunpróf með breyttum kóða á Vín, Valensíu og Montevideo staðfestu að viðeigandi enskur texti kæmi úr lifandi Wikipedia. Vín fékk enskan texta um vínrækt með yfirfarna íslenska schnitzel-textanum. Valensía fékk sögulegan íþróttatexta og matarkafla á ensku með yfirfarna íslenska Fallas-textanum. Montevideo fékk meðal annars enskan texta um Plaza Independencia og kjötréttinn asado. [Vínardrykkir](https://en.wikipedia.org/w/index.php?oldid=1388769951#Drinks) · [Valensía](https://en.wikipedia.org/w/index.php?oldid=1388922678#Food) · [Plaza Independencia](https://en.wikipedia.org/w/index.php?oldid=1359339397)

`node --check nearby-culture.js` og `git diff --check` stóðust. Chromium/Playwright keyrði `tests/nearby/{culture,photo-credit,reviewed,coverage}.html` í 320, 393 og 1280 px. Í hverri breidd stóðust 26, 9, 35 og 114 athuganir í sömu röð. Klemmuspjald var hermt bæði með heimild og synjun. Raunprófin notuðu einangraðar áfangastaðafærslur og fengu raunveruleg heimildasvör. Prófun á raunverulegum iPhone og staðfesting notanda liggja ekki fyrir. Útfært á `codex/icelandic-content-coverage` án nýrrar þjónustu, gjaldskyldra kalla, nýrrar hýsingar eða breytingar á framleiðslu. Krafan um vandaða sjálfvirka íslensku fyrir nýja áfangastaði með 0 kr. rekstrarkostnaði er áfram óleyst.

1. Prófa að sækja stutt íslenskt yfirlit eftir staðfestu borgarauðkenni og sérgreinar eftir Wikidata-auðkenni fyrir garða, viðburði og rétti. Forgangsraða opnum íslenskum frumtexta sem úttektin sýndi fram á.
2. Skerpa efnissamsvörun og staðfesta prófunarfylki með bæði réttum og röngum köflum. Krefjast sérstakrar, dagsettrar heimildar fyrir dagskrá, tíma, verð og framboð.
3. Nota leyfð opin gögn um réttar vefmyndavélar og hagnýtar færslur með stuttum íslenskum sniðmátum fyrir staðfestar staðreyndir. Geyma heimild, uppfærslutíma og gildistíma til að endurnýta svör og halda köllum undir gjaldfrjálsum mörkum.

### HUG-03/04 — íslenskir inngangar og sérgreinar — 4. desember 2026

Á `codex/icelandic-source-coverage` byggir breytingin á `60226a1`. Sérstök tæknileg afhending Vinnsluspjalls 6 og upprunalegu Sources-skjölin fundust ekki. Grunnstaðan var staðfest úr kóða, síðustu úttekt og fyrirliggjandi vinnureglum.

- `nearby-culture.js` notar inngang staðfestrar íslenskrar borgargreinar í „Yfirlit og saga“ þegar sértækan kafla og yfirfarna samantekt vantar. Hnit eða ber lýsigögn duga ekki sem inngangur. Leit að sérgrein notar greinartengla af staðfestri borgargrein. Náttúrufyrirbæri þarf samþykkta Wikidata-tegund, hnit innan 20 km og sama land. Íþróttasagan notar lokna, staðfesta útgáfu Ólympíuleikanna með viðkomandi borg sem mótsstað. Dæmið er merkt sögulegt og getur fylgt fyrirliggjandi íslenskum íþróttatexta. Íslenska greinin þarf að skila sama Wikidata-auðkenni og viðurkenndu CC BY-SA leyfi.
- Fyrirliggjandi eigin flokkaefni og yfirfarinn texti halda forgangi. Fyrirliggjandi myndaleið, enskur frumtexti og „Afrita texta“ halda gildi. `index.html` vísar í `nearby-culture.js?v=169`. Nýju köllin nota sömu Wikimedia-endapunkta, biðmörk, skyndiminni og villumeðferð. Engin ný hýsing, þjónusta eða birting.
- Við upphaflega prófun skilaði Wikidata Action API `maxlag` í hópkalli og hnitalína lenti í fyrsta textabúti Vesúvíusar. Endanlegur kóði notar fyrirliggjandi EntityData-leið og velur samfelldan inngang. Raungögn um Tókýó sýndu sérstaka, forgangsraðaða Wikidata-tegund fyrir hverja útgáfu Ólympíuleikanna. Hún er nú notuð til sannprófunar.

Sömu tíu áfangastaðir og sex flokkar voru keyrðir í Playwright/Chromium gegn raunverulegum Wikipedia- og Wikidata-svörum. Fyrir-mæling notaði útgáfu `60226a1`. Sjálfvirkur íslenskur fróðleikur fór úr 12 í 16 af 60 reitum. Áhugaverðir staðir fóru úr 7 í 9, viðburðir úr 4 í 5 og útivist úr 1 í 2. Yfirfarið efni birtist áfram í sjö reitum. Í Róm bættist við íslenskur sögulegur texti um Ólympíuleikana 1960. Í Kaupmannahöfn bættist við borgaryfirlit í reit sem þegar taldist þakinn og í Tókýó bættist íþróttasaga við fyrirliggjandi íslenskan íþróttatexta. Matur og drykkur, vefmyndavélar og hagnýtt efni fengu enga viðbótarþekju. Sex köll í aðrar tungumálaútgáfur Wikipedia komust ekki í gegn í hvorri mælingu. Þýðingarendapunkturinn var óvirkur í prófinu. [Samanburður og rauntexti í öllum 60 reitunum](tests/nearby/icelandic-source-comparison.tsv)

- **Montevideo, áhugaverðir staðir.** Fyrra yfirlit var á ensku. Íslenski inngangurinn segir „Montevídeó (framburður: [monteβi'deo]) er höfuðborg Úrúgvæ. Hún er jafnframt stærsta borg landsins og aðalhafnarborg þess.“ [Íslensk Wikipedia](https://is.wikipedia.org/w/index.php?oldid=1932406)
- **Napólí, útivist.** Fyrri texti var á ensku og fjallaði um almenningsgarða. Sérgreinin segir „Vesúvíus (ítalska Monte Vesuvio, latína Mons Vesuvius) er eldfjall við Napólíflóa á Ítalíu.“ [Íslensk Wikipedia](https://is.wikipedia.org/w/index.php?oldid=1889571) · [Wikidata Q524](https://www.wikidata.org/wiki/Q524)
- **Tókýó, viðburðir.** Fyrirliggjandi íslensk lýsing á knattspyrnufélögum helst. Við bætist sögulegur úrdráttur um leikana sem átti að halda árið 2020. „Vegna COVID-19-faraldursins var ákveðið að flytja leikana til 2021.“ [Íslensk Wikipedia](https://is.wikipedia.org/w/index.php?oldid=1831226) · [Wikidata Q181278](https://www.wikidata.org/wiki/Q181278)

`node --check nearby-culture.js` og `git diff --check` stóðust. Með `python3 -m http.server 8767 --bind 127.0.0.1` og Playwright/Chromium voru `culture.html`, `photo-credit.html`, `reviewed.html` og `coverage.html` keyrð við 320, 393 og 1280 px. Niðurstöðurnar voru 36, 9, 35 og 114 staðnar athuganir í hverri breidd. Þar á meðal voru höfnun rangrar greinar, lands, tegundar og mótsstaðar, forgangur yfirfarins efnis, myndheimildir og afritun. Raunverulegt iPhone-próf og birtingarstaðfesting bíða. Sérgreinaleitin nær til tengdra fjalla, eldfjalla, þjóðgarða og staðfestra Ólympíuleika. Raunprófuðu sérgreinarnar voru Vesúvíus, Rómarleikarnir 1960 og Tókýóleikarnir 2020. Víðari sérgreinaþekja og vönduð sjálfvirk íslenska með 0 kr. rekstrarkostnaði eru áfram óleyst.

**Afhending.** Útfærslan er í commit `5e2e79f` á `codex/icelandic-source-coverage`. Lokamælingin og samanburðarskráin fylgja greininni. Ólokið er að prófa á raunverulegum iPhone og meta sérgreinaþekju fyrir fleiri viðburði og staðbundna rétti. Enn vantar sjálfvirkan íslenskan fróðleik í mat og drykk, vefmyndavélar og hagnýtt efni í þessu úrtaki.

### HUG-03/04 — íslenskur matar- og drykkjarfróðleikur — 4. desember 2026

Fjargreinin `codex/icelandic-source-coverage` var staðfest á `e305045`. Nýja vinnugreinin er `codex/icelandic-food-coverage`. Lesin voru `AGENTS.md`, `CODEX-VERKEFNI.md`, `CODEX-AFHENDING.md`, gildandi matar- og varaleiðarákvarðanir og fyrri stöðuskrá. Sérstök afhending Vinnsluspjalls 6 var áfram ótiltæk.

- `nearby-culture.js` leitar í tenglum úr matarköflum staðfestra borgar- og landsgreina. Sérgrein þarf rétt Wikidata-auðkenni, samsvarandi íslenska grein með CC BY-SA, matar- eða drykkjartegund, staðfest upprunatengsl og texta um framreiðslu eða neyslu. Beint stjórnsýsluhérað þarf að falla undir sama land. Borgarhefð, héraðshefð og landshefð eru merktar við úrdráttinn. Uppruni er tengdur við Wikidata. Umsamdar íslenskar leiðir halda forgangi og enskur frumtexti með „Afrita texta“ er tiltækur þar sem íslenskar leiðir þrýtur. Rússland er utan nýju efnisleiðarinnar og fyrirliggjandi almenna heimsleitin heldur gildi.
- `nearby-food-data.js` bætir við átta yfirförnum færslum, einum rétti og einum drykk fyrir hverja borg. Róm fær carbonara og Frascati, Vín Sachertorte og Wiener Melange, Valensía paella valenciana og orxata de xufa, og Edinborg haggis og skoskt viskí. Hver færsla lýsir eðli, sögu eða uppruna og venjulegri framreiðslu eða neyslu með heimildum. Frascati og Valensíudæmin bera héraðssamhengi, og skosku dæmin eru merkt landshefð. Nýju færslurnar geyma engin verð, opnunargögn eða sölustaðafullyrðingar. Fyrri Wiener Schnitzel-textinn helst. Matseðilsstaðfestingar Napólí og Kaupmannahafnar fylgja fyrri reglum.
- Innfelldar myndir og fyrirliggjandi matarprófílar Napólí og Kaupmannahafnar voru bornir saman við `e305045` og reyndust óbreyttir. Nýju yfirförnu færslurnar endurnýta sömu texta- og upplýsingaspjöld og fyrirliggjandi sjálfvirku áfangastaðamyndina. `index.html` vísar í útgáfu 170 af báðum breyttum skrám. Fyrirliggjandi staðaleit er áfram sjálfvirk og aðskilin frá fróðleiknum. Engin ný þjónusta eða rekstrargjöld fylgja.

| Áfangastaðir með efni í matarflokki | Fyrir | Eftir |
| --- | ---: | ---: |
| Sjálfvirkur íslenskur fróðleikur | 0/10 | 1/10 |
| Fyrirfram yfirfarinn íslenskur fróðleikur | 3/10 | 6/10 |
| Íslenskur fróðleikur með hvorri leið sem er | 3/10 | 7/10 |
| Enskur frumtexti í minnst einum kafla | 5/10 | 2/10 |

Fyrir/eftir-mælingin keyrði matarflokkinn fyrir sömu tíu áfangastaði í Chromium. [Rauntexti og heimildir, aðgreint eftir uppruna](tests/nearby/icelandic-food-comparison.tsv). Tókýó fékk sjálfvirkan fróðleik um sake merktan „Landshefð · Japan“. Íslenska greinin um sushi var tekin úr sjálfvirku vali vegna þess að hún skilgreinir sushi almennt sem fiskrétt. Rösti birtist ekki fyrir Bern, þar sem íslenska greinin er tengd öðrum Wikidata-lið (Q152981) en sérgreinin um rösti (Q627331). Montevideo og Ptuj fengu engan íslenskan fróðleik í þessari lotu. Köll á ítölsku, þýsku, spænsku og japönsku Wikipedia náðu ekki í gegn úr vinnuvélinni í hvorri mælingu. Íslenska og enska Wikipedia og Wikidata svöruðu með 60 HTTP 200 svörum fyrir og 118 eftir í þessu afmarkaða úrtaki, þar sem endurtekin eins köll voru endurnýtt. Þýðingarendapunktur var óvirkur í prófun og engin þýðingarveita kölluð. [Sake](https://is.wikipedia.org/w/index.php?oldid=1927347) · [Rösti](https://www.wikidata.org/wiki/Q627331) · [Kartöflusáta](https://www.wikidata.org/wiki/Q152981)

`node --check nearby-culture.js`, `node --check nearby-food-data.js` og `git diff --check` stóðust. Keyrt var með `python3 -m http.server 8767 --bind 127.0.0.1` og Playwright/Chromium í 320, 393 og 1280 px. `tests/nearby/{culture,photo-credit,reviewed,coverage}.html` prófa matartegund, borgar-, héraðs- og landsmerkingu, rangt land og greinarauðkenni, varaleið og afritun, myndheimildir og staðaleit. Í hverri breidd stóðust 45, 9, 35 og 114 athuganir í sömu röð. Sérstakt stýrt útlitspróf athugaði sex matarprófíla í hverri breidd. Það opnaði sögu- og framboðskafla, staðfesti 8 innfellda myndaramma í Napólí og 3 í Kaupmannahöfn og fann engar framboðsfullyrðingar í nýju prófílunum.

Raun-iPhone/Safari var óframkvæmanlegt í Cloud-vinnuvélinni. Ólokið er að auka þekju rétta og drykkja umfram þetta úrtak og prófa raunverulegt snertitæki. Sjálfvirkur íslenskur fróðleikur með staðfestum sérgreinum er enn takmarkaður. Vinnugreinin er til yfirferðar án sameiningar við `main` eða birtingar.

### HUG-03/04 — sjálfvirkir náttúrustaðir við áfangastað — 4. desember 2026

Byggt á `dcb1537` á vinnugreininni `codex/nearby-nature-content`. Fyrra úrtak fann sjálfvirkan íslenskan útivistarfróðleik á 2 af 10 áfangastöðum. Sú mæling og samþykkt matarvinna standa. Forskoðunarlotunni lauk án breytinga á prófunarumgjörð. Ný vinna beindist að gagnlegum útivistarfróðleik sem getur birst án fyrirfram ákveðins borgarlista.

- **Náttúrustaðir við áfangastað** er nýr fellikafli undir afþreyingu og útivist. Við opnun leitar `nearby-culture.js` í tenglum borgargreinar og notar hnitamiðaða Wikipedia-leit til viðbótar. Leitin notar opinber hnit borgarinnar úr Wikidata. Hún athugar allt að níu einstök viðfangsefni og sýnir allt að þrjú. Það þarf rétta Wikidata-tegund, sama land, hnit innan 15 km frá miðju áfangastaðar og staðfestan fróðleik. Þegar Wikipedia gefur sjálf hnit mega þau víkja í mesta lagi 1 km frá Wikidata-hnitum sama svæðis. Íslenskur frumtexti hefur forgang og yfirfarinn íslenskur texti kemur næst. Enski úrdrátturinn ber tungumálamerkingu, heimild, leyfi og afritunarhnapp. Sama Wikimedia-myndaleið bætir við mynd og höfundarmerkingu þegar hún sannreynir mynd fyrir staðinn.
- Yfirfarið efni í `nearby-knowledge.json` fjallar um gömlu árfarveginn í Jardín del Turia, eldgosasögu Holyrood Park og opnun Græna Prater fyrir almenningi. Nýja leiðin sleppir Rússlandi. Eldri yfirlits-, hjóla-, leiðsögu-, matar- og staðaleitarleiðir halda umfangi sínu. `index.html` hleður menningareiningu 171. Engin ný áskrift, hýsing, þýðingarþjónusta eða rekstrargjöld fylgja. [Visit València](https://blog.visitvalencia.com/curiosidades-barrios-de-valencia-para-contar-ninos) · [Historic Environment Scotland](https://www.historicenvironment.scot/visit/all/holyrood-park/history-and-stories/) · [Vínarborg](https://www.wien.gv.at/freizeit/prater)

| Raunúrtak í nýja kaflanum | Yfirfarin íslenska | Enskur frumtexti með heimild |
| --- | --- | --- |
| Vín | Prater | Volksgarten, Burggarten |
| Valensía | Jardín del Turia | Grasagarður Háskólans í Valensíu |
| Edinborg | Holyrood Park | Calton Hill, Princes Street Gardens |
| Ljubljana | — | Tivoli City Park, Šmarna gora, Grasagarður Ljubljana |

Raunúrtakið keyrði breytta kaflann í Chromium við 393 px með lifandi Wikipedia-, Wikidata- og Wikimedia-svörum. Ljubljana skilaði fróðleik án yfirfarinnar borgarfærslu. Ensku Calton Hill- og Princes Street Gardens-spjöldin hlóðu líka Wikimedia-myndum með sýnilegum höfunda- og leyfisupplýsingum. Sjálfvirkur íslenskur texti á nýju náttúruspjöldunum var sannreyndur með stýrðum gögnum. Mælingin nær til fjögurra evrópskra áfangastaða og viðbótarkaflans.

`node --check nearby-culture.js`, `python -m json.tool nearby-knowledge.json` og `git diff --check` stóðust. Fyrirliggjandi `tests/nearby/{culture,photo-credit,reviewed,coverage}.html` voru keyrð með Playwright/Chromium og staðbundnum HTTP-þjóni á porti 8768 við 320, 393 og 1280 px. Í hverri breidd stóðust 51, 9, 35 og 114 athuganir í sömu röð. Viðbótarathuganir í menningarprófinu staðfesta að nýja leitin bíður opnunar, tekur við staðfestum Wikidata-hnitum, hafnar of fjarlægum stað og styður merkt ensk svör með afritun. Raun-iPhone/Safari var óframkvæmanlegt í vinnuumhverfinu. Ólokið er að auka íslenska þekju útivistar og tengja staðfestar leiðarupplýsingar og tímabundið aðgengi við viðeigandi heimildir.

## Stöðumat sjálfvirkni í Uppgötva nágrennið — 4. desember 2026

**Niðurstaða.** Grunnurinn er raunhæfur sem persónulegur leiðsögumaður fyrir tvo, með góðri almennri staðaleit og misjafnri þekju eftir viðfangsefni. Markmiðið um ferskan og ítarlegan fróðleik, viðeigandi myndir, dagskrá og leiðir fyrir alla nýja áfangastaði er áfram óstaðfest. Í birta appinu er staðaleit tengd fyrir áhugaverða staði, mat og hagnýta þjónustu. Vinnugreinin bætir við raunprófuðum heimildaleiðum, en hluti þeirra þarf aðskilið keyrsluumhverfi.

**Grundvöllur matsins.** Vinnugreinin er `codex/nearby-nature-content` á kóðacommit `3aedcde`. GitHub Pages API staðfesti heppnaða birtingu `main` á `2c4bc05`. Kóði þeirrar útgáfu virkjar þrjá staðaleitarflokka og hleður ekki `nearby-reviewed.js`. HTTPS-lestur á sjálfri Pages-síðunni fékk CONNECT 403 í Cloud. Supabase-tengill staðfesti að `nearby-places` v5 væri virk og að stofnunin væri á Free. Lestur á virkum kóða aðgerðarinnar staðfesti Geoapify Places og OSM-upprunagögn fyrir þrjá flokka. Kóðinn hefur enga virka Overpass- eða OpenTripMap-varaleið þar. Kóði vinnugreinarinnar hefur tóman `nearby-live-endpoint` og reynir sama uppruna. Sérstaka Python-þjónustan `nearby-live` keyrði áður í einangruðu umhverfi með raunveitum. Hýst tenging við birta appið liggur ekki fyrir. Engin ný innskráð leit var keyrð.

**Sönnunarstig.** **App** merkir staðfest flæði með lifandi gögnum í tilgreindri appútgáfu eða raun-Safari þar sem það er tekið fram. **Raungögn** merkir staðfest svar veitunnar í einangruðum vafra, lesþjónustu eða veitukeyrslu. **Hermt** merkir stýrð svör. **Kóði** merkir útfærslu sem hefur ekki fengið staðfestingu á tilgreindri afhendingarleið. **Vantar** merkir að tenging eða geta fannst ekki.

| Flokkur og mat | Sjálfvirkni og fast efni | Fróðleikur, myndir og kort | Staðfest veita og stærsta hindrun |
| --- | --- | --- | --- |
| **Áhugaverðir staðir · nothæfur sem staðaleit** | Birt útgáfa leitar eftir hnitum og radíus án borgarfærslu. Vinnugrein bætir við kennileitum og inngöngum úr staðfestum Wiki-greinum. Yfirfarnar sögur, t.d. um Róm eða Prado, eiga aðeins við viðkomandi færslur. | Staðalisti fær kortapunkt og Google Maps-leiðsögn. Fróðleikur og leyfismerkt mynd ráðast af samsvörun; nýr enskur úrdráttur með afritun er á vinnugrein. | **App:** staðaleit, spjöld og myndir í Róm í fyrra Safari-prófi. **Raungögn:** Geoapify, Wikimedia og OpenTripMap-varasvar í lesþjónustu. **Kóði:** varaleiðin er óstaðfest í birtingu. **Hindrun:** auðkenni, myndir og gagnlegur texti fást aðeins fyrir suma staði. |
| **Viðburðir og markaðir · að hluta nothæfur á vinnugrein** | Birta appið hefur enga tengda leit hér. Lesþjónustan finnur markaðsstaði sjálfvirkt og dagsetta viðburði þar sem opin dagatöl ná til. Fastar skrár geyma afmarkaða viðburði og markaði í París/Helsinki og nýlega myndaðar markaðsskrár í nokkrum löndum. | Upprunatengill, kort og leiðsögn fylgja stöðum í leitarflæði. Dagsetningasía, opnunardagar og miðatenglar voru prófuð með stýrðum gögnum. Menningarfróðleikur á íslensku eða ensku er aðskilinn. Myndir ráðast af staðarauðkenni. | **Raungögn:** Geoapify-markaðir, Brussel-markaðsskrá og dagsett svör frá París og Helsinki. **Hermt/Kóði:** samruni, afbókanir og valkvæð OpenAgenda-tenging. **Vantar:** almenna dagskrá, leiki og staðfest miðaframboð. **Hindrun:** staðbundin dagatöl, ferskleiki og hýst tenging. |
| **Matur og drykkur · nothæfur sem staðaleit** | Birt útgáfa finnur veitingastaði, kaffihús og bari án borgarfærslu. Yfirfarin Napólí-spjöld og matseðilstengingar gilda um tiltekin atriði. Vinnugrein hefur fleiri borgarprófíla; sjálfvirk íslensk sérgrein fékkst um sake á 1 af 10 stöðum. | Kort og leiðsögn vísa í sjálfa veitingastaðina. Matarmyndir í yfirförnum prófílum sýna rétti. Sjálfvirkar veitingastaðamyndir eru gloppóttar og ensk afritanleg varaleið er á vinnugrein. | **App:** 19 Geoapify-matarniðurstöður við Napólí í 5 km leit í Safari á iPhone. **Raungögn:** Sake og Wikimedia í einangruðu vafraflæði. **Vantar:** sjálfvirk viðeigandi matseðilsstaðfesting. **Hindrun:** almennt staðalisti segir ekkert um rétt á seðli. |
| **Afþreying og útivist · að hluta nothæfur á vinnugrein** | Birta appið opnar fróðleikskafla, en staðaleit flokksins er ótengd þar. Vinnugreinin finnur staðfesta náttúrustaði beint úr Wikimedia. Lesþjónustan finnur leigur, náttúrusvæði og sértækar opinberar leiðir. Föst efni eru valdar leiðir, myndaðar stöðuskrár og þrír nýir yfirfarnir náttúrustaðir. | Ný náttúruspjöld nota íslensku eða ensku með afritun og mynd þar sem hún er staðfest. Þau vísa í Wikidata. Leitarlisti getur sýnt kortapunkt; tilvísunarpunktur skráðrar leiðar er ekki leiðsagnaráfangastaður. | **Raungögn:** Wikimedia, Geoapify, svissnesk leiðagögn og Brest; 11 náttúruspjöld í fjórum borgum. Geoapify Routing stóðst sérpróf en er ekki almennt vírað við kortið hér. **Hermt:** kortaviðbrögð og auðkenning leiðapunkts. **Hindrun:** skráð leiðarþekja, tímabundið aðgengi og virk hýsing. |
| **Vefmyndavélar · ekki nothæfur enn í birta appinu** | Engin tengd birting þar. Lesþjónustan getur fundið Windy-skráningar eftir hnitum, einnig tómt svar. Yfirfarinn íslenskur texti er bundinn við eina vél við Rathauspark. | Fyrirliggjandi spjald hefur staðsetningu, tengil á Windy og merkingu þegar veitan skráir spilara. Mynda-/textaflæði annarra flokka veitir enga straumsstaðfestingu. | **Raungögn:** Windy v3 skilaði skráningum í nokkrum löndum og 0 í Kaupmannahöfn í einu raunúrtaki. **Hermt/Kóði:** spjald, kort og veitumerking. **Vantar:** hýsta tengingu og staðfesta spilun. **Hindrun:** ein veita og óstaðfestur straumur. |
| **Hagnýtt nálægt mér · nothæfur sem grunnstaðaskrá** | Birt útgáfa styður níu þjónustutegundir, m.a. apótek, salerni, hraðbanka og drykkjarvatn. Leit notar valinn stað eða GPS með heimild. Vinnugrein getur sótt WFS-brunna í Vín um lesþjónustuna. Íslensk samantekt gildir um einn skráðan brunn. | Hagnýt tegundarheiti, vegalengd, kort og Google Maps. Almennur íslenskur eða enskur fróðleikur með mynd er gloppóttur; Wikimedia þarf rétt auðkenni. | **Kóði:** virk Geoapify-aðgerð styður flokkinn. **Raungögn:** Geoapify á óþekktum stöðum og 15 síuð WFS-svör í Vín. **Hermt:** undirflokkar og kort. **Vantar:** farangursgeymslu, hjólaviðgerðir og áreiðanlega rauntímastöðu. **Hindrun:** þekja og ferskleiki staðbundinna gagna. |

Grunnur niðurstaðna er [matarúrtakið](tests/nearby/icelandic-food-comparison.tsv), [Wikimedia-þekjumælingin](tests/nearby/icelandic-source-comparison.tsv), staðfestar [Parísar- og Brussel-keyrslur](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46722269585), [Helsinki og Brest](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46739409868) og [WFS-próf Vínar](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46746142692). Á vinnugrein eru sex yfirfarnar leitarfærslur fyrir París og Helsinki og 196 áður sóttar markaðs- og útivistarfærslur frá afmörkuðum svæðum með `validUntil` 6. desember 2026. Kyrrstæð birting endurnýjar þær ekki. Gildistími skráningar er aðgreindur frá núverandi framboði.

**0 kr. og mörk.** Geoapify birtir Free með 3.000 inneignum á dag án greiðslukorts og notandi hefur áður sýnt þann flokk. Núverandi lykilsnotkun og eftirstöðvar voru ekki lesnar. Supabase Free var staðfest; virk notkun og greiðslumáti voru utan lesathugunar. Wikimedia og opin staðbundin gögn nýtast almennt án reiknings þar sem endurnýtingarskilmálar leyfa. Kvótar og þekja geta takmarkað svör. Windy býður Free fyrir takmarkaða notkun; virk Free-stilling lykils og greiðslukortskrafa hans voru óstaðfest. Fyrir þessa lausn er varfærin afmörkun myndavélaskrá og ytri tengill. Staðbundna `nearby-live` kvótavörnin er per ferli. Hún sýnir mögulega leið innan gjaldfrjálsra marka en staðfestir ekki hýsingu eða sameiginlegt kvótaþak. Gæðapróf fyrri þýðinga staðfestu enga sjálfvirka, birtingarhæfa íslensku fyrir nýja áfangastaði á 0 kr. Enski frumtextinn er raunhæf efnisvaraleið en leysir ekki tómt dagatal eða vantað staðarauðkenni. [Geoapify Free](https://www.geoapify.com/pricing/) · [Supabase Free](https://supabase.com/docs/guides/functions/pricing) · [Windy Free](https://api.windy.com/webcams/pricing) · [Windy-skilmálar](https://api.windy.com/webcams/terms) · [Wikimedia-kvótar](https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits)

Áhugaverðir staðir, matur og hagnýt þjónusta eiga raunhæfan 0 kr. grunn. Viðburðir, útivist og vefmyndavélar geta nýst sem staðbundin dagskrá og markaðsleit, náttúru- og leiðatilvísanir, eða myndavélaskrá með ytri tenglum. Hýsing viðbótarleiðanna og þekja á hverjum nýjum stað þurfa staðfestingu. Almenn heimsleit má haldast þar sem veitur skila gögnum og Evrópa vera forgangssvæði fyrir opnar sérveitur.

**Þrjár framkvæmdir með mest notagildi þegar þróun hefst aftur.**

1. Gera einn samanburð á raunverulegum iPhone með nýja kóðanum og óþekktum áfangastað. Staðfesta grunnleit, kort, myndir og afritun. Staðfesta síðan eina ódýra, lesvarða keyrsluleið fyrir viðbótarflokkana á fyrirliggjandi gjaldfrjálsum grunni, með skýrum lokunarmörkum við kvótaþrot áður en hún fer í notkun.
2. Sanna dagsetta viðburðaleit í tveimur evrópskum borgum þar sem þegar hafa fengist raunveruleg svör. Staðfesta dagabil, afbókun, miðatengla og tómt svar. Sýna markaðsstaði sérstaklega á öðrum svæðum.
3. Bæta samsvörun milli leitarniðurstaðna og Wikimedia þannig að rétt mynd, efni og kortaaðgerð fylgi sama viðfangsefni. Forgangsraða áhugaverðum stöðum og útivist og nota fáar, staðfestar staðreyndir í mat og hagnýtu. Halda vefmyndavélum í einfaldri tenglaskrá og leggja almenna innfellda spilun, sjálfvirkt matseðilsframboð og alhliða leiðarlínur til hliðar.

Aðeins stöðuskráin breyttist. Núverandi kóði, framleiðsla og ferðagögn voru ósnert. Engin ný prófunarumgjörð var smíðuð.

## Tengingarátak fyrir útivist, markaði og dagskrá — 4. desember 2026

**Niðurstaða.** Hýsta tengingin var stöðvuð þar sem tiltækur aðgangur staðfesti enga keyrsluleið fyrir núverandi `nearby-live` sem tryggir 0 kr. án greiðslukorts eða sjálfvirkrar gjaldfærslu. Grunnur vinnugreinarinnar var staðfestur á `7169130`. Engin þjónusta, stilling eða birting var virkjuð og einungis þessi stöðuskrá breyttist.

- **GitHub Pages og Codex Cloud.** Pages er kyrrstæð hýsing og keyrir ekki Python-lesþjónustuna. Codex Cloud hefur aðeins SSH-gátt, svo staðbundna þjónustan fær enga hýsta HTTPS-slóð fyrir venjulega appflæðið. `nearby-live-endpoint` er áfram tómur. [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
- **Render.** Free Web Service getur keyrt Python, en niðurstöður úr tenglinum staðfestu enga fyrirliggjandi þjónustu og krafan um val á vinnusvæði var óleyst. Greiðslustaða vinnusvæðis er óstaðfest. Render getur gjaldfært umframnotkun þegar greiðslumáti er skráður. Free-ferli fer líka í svefn og endurræsing tekur samkvæmt skjölun um eina mínútu, en vafrinn bíður 8 sekúndur. Kvótateljarar og skyndiminni núverandi þjónustu lifa í einu ferli. Sjálfgefin uppsetning á Render Free þyrfti því bæði staðfesta greiðslulausa stillingu og meðferð á köldu upphafi og endurræsingu. [Render Free](https://render.com/docs/free)
- **Supabase og Cloudflare.** Supabase-tengillinn sýndi aðeins lifandi verkefnið. Edge Functions keyra Deno/TypeScript og geta ekki hýst núverandi Python-ferli beint. Cloudflare Python Workers styðja hvorki virka `threading` né `fcntl` sem lesþjónustan og gagnasöfnun hennar nota. Cloudflare Containers krefst Workers Paid. Ný read-only áskriftarathugun á Cloudflare svaraði HTTP 403 með kóða 10000; greiðslulaus reikningsstaða var þar með óstaðfest. [Supabase Edge Functions](https://supabase.com/docs/guides/functions/quickstart) · [Cloudflare Python Workers](https://developers.cloudflare.com/workers/languages/python/stdlib/) · [Cloudflare Containers](https://developers.cloudflare.com/containers/)

**Raunpróf í fyrirliggjandi app-einingu.** Keyrð voru `live-discovery.py --port 8770` og `device-server.py --port 8771`. Fyrirliggjandi tækjasýn í Chromium við 393 px notaði Brest, Brussel og Toulouse utan staðbundinna leitarfærslna. Aðeins `nearby-live` beiðnin var látin fara í raunverulegu staðbundnu lesþjónustuna. Kostnaðarbær lykilleit var höfð óvirk. HTTP-svarið var 200 frá lesþjónustunni, en opinberu Brest-, Brussel- og Toulouse-lénin fengu CONNECT 403 í Cloud-netgáttinni. Frumveiturnar fengu því enga beiðni í þessari keyrslu. Appið sýndi ótæk gögn og endurtilraun í öllum tilvikum. Í viðburðaflokki merkti það einnig að dagsett dagskrá væri ótiltæk. Engin ný lifandi staðarniðurstaða fékkst í þessu appprófi. Valkvæð Wikileiðaleit í öðru staðbundnu ferli fékk HTTP 429 við Milngavie og Fort William; næstu köll fyrir Ljubljana og Reykjavík fóru í `cooldown`. Engin leið var valin þar. Eldri raunveitusvör frá Brest, Brussel og öðrum stöðum halda fyrra gildissviði.

**Varðveisla.** `test_live_discovery.py` skilaði 10/10 og `test_routes_and_device.py` 7/7. Fyrirliggjandi `browser-matrix.mjs` skilaði 40 stýrðum athugunum í hverri breidd, 320, 393, 768 og 1280 px. Þar stóðust meðal annars val á kortapunkti, fyrning, tóm svör, kvóti og þjónustuvilla. Dæmið staðfestir skýr kortaviðbrögð með stýrðum staðsetningum; raunveruleg leiðsögn frá nýrri lifandi niðurstöðu bíður. Kóði staðaleitarflokkanna þriggja og fyrri efnis-, mynda- og tungumálaleiðir fylgja grunninum.

**Bíður.** Að staðfesta aðskilda HTTPS-hýsingu með greiðslulausum mörkum og aðgangi að opnum veitum. Við þá staðfestingu þarf að prófa venjulegt appflæði með nýjum raunfærslum fyrir útivist, markaði og dagsetta viðburði á studdum svæðum. Þessi lota tengdi enga nýja veitu við birta appið.

## Supabase Edge-aðgerð fyrir útivist, markaði og dagskrá — 4. desember 2026

**Til yfirferðar á `codex/nearby-supabase-edge`, frá `ed01f45`.** Lesaðgangur Supabase staðfesti eitt aðgengilegt verkefni, Free-stofnun og virka `nearby-places` v5. Kóði hennar staðfestir innskráningu, lesheimild á ferð og Geoapify Places fyrir áhugaverða staði, mat og hagnýta þjónustu. Sama auðkenningarleið er notuð í nýrri, aðskildri Deno-aðgerð, `nearby-supplement`. Framleiðsluverkefnið var aðeins lesið. Birtingarheimild, núverandi notkun og eftirstöðvar sameiginlegs kvóta voru utan staðfestingar. Aðeins tiltæka verkefnið er í framleiðslu og hýst próf þar bíður samþykkis.

- **Tenging.** Appið kallar á `nearby-supplement` fyrir útivist og viðburði/markaði við valinn áfangastað. Brest og svissnesk útivistargögn gefa nafngreindar leiðatilvísanir. Brussel gefur markaði og birtir venjulega vikudaga þegar heimildin tilgreinir þá. París, Helsinki og Toulouse gefa dagsetta viðburði á studdum svæðum, fyrir umbeðið dagabil innan næstu 30 daga. Aðgerðin tekur aðeins við einnar dags færslum sem standast síun. Nýja aðgerðin getur einnig leitað í Geoapify að mörkuðum, friðlýstum náttúrusvæðum, hjóla- og bátaleigu þar sem skráning finnst. Færslurnar fara í fyrirliggjandi heimildar-, radíus-, dags-, korta-, mynda- og textaflæði. Staðir með rétt hnit fá kort og leiðsögn. Hnit úr leiðarferli eru merkt sem tilvísun án leiðsagnar að óstaðfestu upphafi.
- **Mörk og kostnaður.** Supabase Free birtir 500.000 Edge-köll á mánuði fyrir stofnunina og enga verðlagða umframnotkun á Free. Supabase tilgreinir tilkynningu og aðlögunarfrest ef farið er fram úr kvóta. Mörk eru 256 MB minni, 2 sekúndur af CPU-tíma á keyrslueintak og 150 sekúndna líftími. Free nær líka til 500 MB gagnagrunns og 5 GB venjulegs útstreymis. Gögnin sem nýja aðgerðin geymir eru opinberar færslur og grófir leitarlyklar, án notanda- eða ferðakenna. Notandi þarf sýnilega ferð samkvæmt RLS áður en Edge-aðgerðin notar einkaskyndiminnið. Geoapify Free birtir 3.000 inneignir á dag, allt að 5 köll á sekúndu og enga greiðslukortskröfu. Staða núverandi lykils í Geoapify var óstaðfest. Kóðinn sleppir lykilleit sjálfgefið og virkjar hana aðeins ef `NEARBY_GEOAPIFY_FREE_CONFIRMED=1` og lykill er þegar til. Geoapify-kall biður um mest 20 færslur og notar þá eina inneign samkvæmt gjaldskrá. Opinberu gagnaveiturnar þurfa engan lykil í þessari útfærslu. [Supabase Free](https://supabase.com/pricing) · [Köll og kvóti](https://supabase.com/docs/guides/platform/manage-your-usage/edge-function-invocations) · [Keyrslumörk](https://supabase.com/docs/guides/functions/limits) · [Geoapify Free](https://www.geoapify.com/pricing/) · [Inneignir á hvert kall](https://www.geoapify.com/pricing-details/)
- **Kvótavörn.** SQL-breytingin takmarkar ytri köll milli allra eintaka við 12 á mínútu og 120 á UTC-degi. Af þeim mega mest þrjú Geoapify-köll fara út innan einnar sekúndu í nýju aðgerðinni. Grunnleitin getur einnig notað sama Geoapify-kvóta. Ein vinnsla fær hvern skyndiminnislykil í senn og aðgerðin sendir ekkert veitukall ef kvótafrátekt mistekst. Við 429 eða 503 bíður aðgerðin samkvæmt afmörkuðu `Retry-After` og nýtir eldri gild svör með merkingu ef þau eru til. Vafrinn endurnýtir gilt svar í eina mínútu innan sama ferðarsamhengis. Fastar skrár nýtast áfram meðan gildistími leyfir. Supabase telur Edge-beiðnir sem berast gáttinni óháð því hvort ytra veitukall þarf.
- **Próf.** `deno check supabase/functions/nearby-supplement/index.ts` stóðst á Deno 2.9.6. Staðbundið próf á beiðnaflæði með PGlite og stýrðum HTTP-svörum staðfesti ferðalesheimild, viðurkennda færsluflokkun, endurnýtingu, samnýttan kvóta, bið og merkt eldri svör við 429. Aðgangspróf á SQL-breytingu staðfesti að vafrahlutverk fá ekki að kalla á skyndiminnisföllin. Í Chromium stóðust `reviewed.html` 40 og `coverage.html` 114 athuganir við 320, 393 og 1280 px. Við 393 px stóðust `photo-credit.html` 9 athuganir og `culture.html` 51 athugun, þar á meðal merking og afritun ensks frumtexta. Staðbundin Deno-keyrsla staðfesti CORS með 204 fyrir réttan uppruna og 403 fyrir óheimilan. Nýja Brussel-sýnið notar stýrða markaðsfærslu og staðfestir hnit, leiðsagnartengil, endurnýtingu og kvótaskilaboð. Fyrirliggjandi `browser-matrix.mjs` stóðst 40 athuganir við hverja af fjórum breiddum. Afmarkaða Python-safnið fyrir lesþjónustu, leiðir og veitur stóðst 23/23. Heildarsafnið stóðst 55/56. Sama villa um ósamþykkta varanlega heimild í `test_catalogue_is_valid_and_merging_same_content_is_idempotent` kom upp á óbreyttum grunni.
- **Raunveitur.** Bein endurprófun á nýju slóðunum fyrir Brest, svissneskar gönguleiðir, Brussel, París, Helsinki og Toulouse fékk `CONNECT 403` í Cloud-netgátt. Beiðnirnar náðu ekki til veitnanna. Útleið hýstrar Supabase-aðgerðar var utan prófs. Fyrri raunkeyrslur sýndu markaði í Brussel, dagsetta viðburði í París og leiðir í Brest. Toulouse sýndi dagsettar færslur á sögulegu tímabili og tómt svar á nýrra tímabili. Helsinki svaraði og engin færsla í því úrtaki stóðst fyrri síun. [Brussel, París og Toulouse](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46722269585) · [Helsinki og Brest](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/46739409868)

**Bíður.** Eftir yfirferð þarf heimild til að setja inn `20261204000100_nearby_supplement.sql` og birta sérstöku Edge-aðgerðina með JWT og nákvæmum appuppruna. Fyrsta hýsta raunpróf ætti að nota opnar veitur fyrir Brest, Brussel og París, með einangraðri prófferð utan yfirfarins grunns. Safari á raun-iPhone var utan prófs. Geoapify-viðbót bíður staðfestingar á Free-stöðu lykilsins. OpenAgenda, Wiki-leiðaleit, Windy og staðfest matarframboð voru utan flutningsins. Menningareining, myndaeining, yfirfarið Napólí- og Rómarefni og virka `nearby-places` aðgerðin fylgja fyrri útgáfu.

## Uppsetning nearby-supplement í Supabase Free — 4. desember 2026

**Uppsett.** Notandi heimilaði afmarkaða uppsetningu í núverandi Free-verkefni. Supabase skráði `nearby_supplement` sem migration `20261204200935`, úr skrá `supabase/migrations/20261204000100_nearby_supplement.sql`. Uppsetningin bætti við þremur RLS-vörðum töflum í `nearby_supplement_private` og tveimur RPC-föllum með tæman `search_path`. Lesathugun á raunverulegum réttindum staðfesti að `service_role` ein af þjónustu- og vafrahlutverkunum getur kallað á föllin. Ráðgjafi Supabase gaf upplýsingamerkingu fyrir RLS án stefna í einkatöflunum. Það er fyrirhugað þar sem þær eiga aðeins að vera aðgengilegar í gegnum föllin. Engum ferðagögnum, fyrirliggjandi forritstöflum eða greiðsluáætlun var breytt.

**Edge.** `nearby-supplement` v1 er `ACTIVE` með `verify_jwt=true`. `nearby-places` er áfram v5 með sama skráða pakkahakki og fyrir uppsetningu. Aðgangskóði nýju aðgerðarinnar krefst notandalotu og lesheimildar á ferð. Geoapify-viðbót er óvirk í birta inngangskóðanum og getur því ekki virkjast óvart með fyrirliggjandi umhverfisbreytu. `deno check` stóðst. Engin ný framendaútgáfa var birt og ekkert var sameinað við `main`.

**Staðfest með prófum.** Hýst PostgreSQL-próf undir `service_role` staðfesti `fetch` við frátekt og `empty` eftir vistun tóms svars. Notuð var færsla í nýja skyndiminninu innan færslublokkar með `ROLLBACK` og staðfest var að próffærslan sat ekki eftir. Staðbundin Chromium-próf við 393 px stóðust 40 athuganir í `reviewed.html` og 114 í `coverage.html`. Stýrða Brussel-færslan staðfestir hnit á korti og áfangastað í Google Maps-leiðsögn. Hún kom úr hermdu svari.

**Raunpróf bíður.** Bein HTTPS-beiðni á verkefnislénið fékk `CONNECT 403` í Cloud-netgátt. Sjálfvirkt öryggismat hafnaði beiðni um að breyta netheimildum vinnuumhverfisins. Í seinni, afmarkaðri beiðninni var staðfest að aðeins nákvæmt Supabase-lén verkefnisins bættist við núverandi lista. Staðfesting þeirrar beiðni lauk ekki og netstillingar breyttust ekki. Þar með fengust engin hýst Edge-svör fyrir Brest, Brussel eða París og ekkert innskráð apppróf var framkvæmt með einangraðri prófferð. HTTP-höfnunin varð fyrir tengingu við Supabase. Raunútleið aðgerðarinnar til gagnaveitnanna er óstaðfest.

**Afturköllun.** Fjarlægja fyrst aðeins `nearby-supplement` undir Edge Functions í stjórnborði Supabase. Beita síðan [afmörkuðu afturköllunar-SQL](supabase/nearby-supplement-rollback.sql) sem nýrri, skráðri gagnagrunnsbreytingu. Skráin fjarlægir tvö ný RPC-föll, þrjár nýjar töflur og nýja einkaskemað án `CASCADE`. Varðveita upphaflegu migration-færsluna sem sögu. Staðbundið próf í PGlite fjarlægði alla nýju hlutina og varðveitti prófferð í sérstöku prófumhverfi. Afturköllun var ekki framkvæmd á lifandi verkefni.

## Útgáfa tilbúin til lokaákvörðunar — 4. desember 2026

**Grunnur.** Vinnugreinin er `codex/nearby-supabase-edge`, með samþykktu efni og tengingum frá `04b8235`. GitHub staðfesti að bæði `main` og nýjasta vel heppnaða GitHub Pages-birtingin séu á `2c4bc0598723768720e1e865ae0b0d319a6cde99`. Sú útgáfa er afturköllunargrunnur. Þessi yfirferð breytir hvorki `main`, Pages né Supabase.

- **Nýtt í appinu.** Staðfestir íslenskir inngangar og tengdar sérgreinar nýtast í fróðleik. Yfirfarnar matarfærslur bætast við fyrir Róm, Vín, Valensíu og Edinborg. Samþykkt Napólí- og Kaupmannahafnarefni fylgir. Viðeigandi enskur frumtexti er merktur „Á ensku“, með heimild og „Afrita texta“. Wikimedia-myndir eru auðkenndar og merktar með leyfi eftir því sem staðfest gögn fást. Viðburða-, markaðs- og útivistarleit kallar á uppsetta `nearby-supplement` aðgerð fyrir studd svæði. Kort og leiðsögn nota staðfest staðarhnit. Hnit úr leiðarferli eru kortatilvísun.
- **Varðveisla og skyndiminni.** Samanburður við `main` sýnir að breytingar í `index.html` afmarkast við hleðslu og tengingar Uppgötva. Aðalleitin í `nearby-places` og tenging kortapinna haldast. Kóðaskrár fyrir offline-veski, bókanir, kostnað og almenna leiðsögn eru óbreyttar. Útgáfumerki í `index.html` eru stílar `163`, myndir `166`, matargrunnur `170`, fróðleikur `172`, yfirfarnar niðurstöður `11` og Uppgötva `159.11`. `nearby-knowledge.json` fær `?v=1`. `nearby-reviewed.json?v=1` og `nearby-generated.json` eru endurstaðfest við lestur með `cache:'no-cache'`. `sw.js` og allar skrár í offline-skel eru eins og á `main`. Útgáfa offline-skeljar `ferd-offline-shell-v21-20261107-arrival-labels` heldur því gildi sínu. Efnisprófið samþykkir nú sömu þrjár nákvæmu heimildaslóðir fyrir Turia, Holyrood Park og Prater og appið samþykkti þegar. Fróðleiksskráin er röðuð samkvæmt viðhaldsforritinu. Færslur, heimildir og innbyrðis röð fyrir hvert viðfangsefni eru óbreytt.
- **Mörk.** Opin ný leit er bundin studdum svæðum og gildum dagsetningum. Viðburðaleit notar næstu 30 daga og staðfestar eins dags færslur. Fyrri kyrrstæðar færslur bera eigin gildistíma. Geoapify-viðbót, lifandi vefmyndavélaspilun, sjálfvirk staðfesting matseðla og áreiðanleg sjálfvirk íslensk þýðing eru utan þessarar útgáfu. OpenAgenda og sjálfstæða Python-lesþjónustan eru ekki tengd við Pages-birtinguna. Opinbera endapunktaleitin fyrir Brest, Brussel og París var óstaðfest í innskráðu appi fyrir birtingu.
- **Próf sem bíða birtingar.** Á venjulegri Pages-slóð í Safari á iPhone, með einangraða prófferð, staðfesta innskráningu og ný útgáfumerki. Í Brest prófa nafngreinda útivistarleið og kortatilvísun. Í Brussel prófa markað, heimild og leiðsögn að markaðsstað. Í París velja ferðadag innan leitargluggans, staðfesta dagskrárstöðu, dagsetningu og hnit ef færsla fæst. Bera niðurstöður saman við raunverulegt Edge-svar svo kyrrstæð færsla teljist ekki staðfesting. Athuga einnig eldri staðaleit, samþykkt matarspjöld, myndir og afritun ensks texta. Ferskt Edge-svar, staðfestur uppruni og rétt kort eru skilyrði fyrir því að telja viðbótarleit raunstaðfesta.

**Endurkeyrt í þessari yfirferð.** Python-safnið stóðst 56/56 með `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/nearby -p 'test_*.py'`. `deno check supabase/functions/nearby-supplement/index.ts` og samanburður á útgáfumerkjum og offline-skrám stóðust. Stýrð Chromium-próf `reviewed.html` og `coverage.html` stóðust 40 og 114 athuganir við 320, 393 og 1280 px. `photo-credit.html` og `culture.html` stóðust 9 og 51 athugun við 393 px. `browser-matrix.mjs` stóðst 40 athuganir hver við 320, 393, 768 og 1280 px.

**Framendaafturköllun.** Þegar birting hefur verið heimiluð skal setja útgáfuna inn sem eina squash-sameiningu og skrá heilan SHA sameinaða útgáfucommitsins. Ef bakfæra þarf útgáfuna skal búa til afturköllunargrein frá þáverandi `origin/main`, bakfæra aðeins skráða útgáfucommitið og senda afturköllunar-PR á `main`. Staðbundin æfing með einu hermdu útgáfucommiti og `git revert` skilaði nákvæmlega sama Git-skráatré og afturköllunargrunnurinn (`30597f104f5bba7ffbcfe678241023d33331f0e2`). Við afturköllun helst Git-sagan. Ef `main` hefur fengið aðrar breytingar skal varðveita þær og yfirfara árekstra áður en PR er sameinað.

```sh
: "${release_commit:?Settu breytuna á skráðan SHA útgáfucommitsins}"
git fetch origin refs/heads/main:refs/remotes/origin/main
git switch -c rollback/nearby-release origin/main
git revert --no-edit "$release_commit"
git diff --exit-code 2c4bc0598723768720e1e865ae0b0d319a6cde99 HEAD
git push -u origin rollback/nearby-release
```

Síðasta samanburðarskipunin á að gefa tóman mismun þegar engar síðari breytingar eru á `main`. Við síðari breytingar er samanburðurinn yfirferðarpunktur. Eftir sameiningu afturköllunar-PR þarf að staðfesta `built` fyrir nýjan SHA í GitHub Pages og að vafrinn hlaði eldri framendaskrár. Engin hreinsun á einkagögnum eða offline-veski er hluti afturköllunarinnar. Afmörkuð Supabase-uppsetning var þegar til við upphaf þessarar útgáfu. Framendaafturköllunin fjarlægir köll nýja framendans og varðveitir þá uppsetningu. Ef sérstök heimild fæst síðar til að afturkalla bakendann skal fyrst fjarlægja `nearby-supplement` og beita síðan [afturköllunar-SQL](supabase/nearby-supplement-rollback.sql). Virka `nearby-places` aðgerðin er utan þeirrar aðgerðar.

## GitHub Pages-birting — 4. desember 2026

**Birt útgáfa.** Notandi samþykkti `d0b66d0ec61879d6a70769c4928c8d3f917f5969`. Fjarstaða `main` fyrir birtingu var `2c4bc0598723768720e1e865ae0b0d319a6cde99`. Útgáfan fór inn sem eitt commit, `b964ee1b7d368b2bb018bf258cee016b6dc49cb5`, með fyrri `main` sem eina foreldri. Skráatré útgáfucommitsins er eins og á samþykktu vinnugreininni. Ekkert var skrifað í ferðagögn, greiðslustillingar eða Supabase-aðgerðir.

**Birtingarsönnun.** GitHub Pages skráði `built` fyrir `b964ee1` og keyrsla `47422128032` lauk með `success`. Birtingarstaðan tilgreindi venjulega appslóð. Ellefu framenda- og gagnaskrár, þar á meðal `index.html`, sex útgáfumerktar Uppgötva-skrár, þrjár JSON-skrár og `sw.js`, voru bæti fyrir bæti eins í birtingarpakka GitHub og útgáfucommitinu. Bein HTTPS-athugun á appslóðinni úr Cloud fékk `CONNECT 403` í netgáttinni. [Appið](https://2dwfcgfh48-droid.github.io/-ferdakerfid-mitt/) · [Keyrsla GitHub Pages](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/47422128032)

**Lifandi leit bíður.** Opna venjulega appslóð í Safari á iPhone og endurhlaða. Ef appið er á heimaskjá skal loka því og opna aftur. Prófið í einangraðri ferð nær til útivistar í Brest með kortatilvísun, markaðar í Brussel með heimild og leiðsögn og dagskrár í París á völdum degi innan næstu 30 daga. Raunverulegt Edge-svar hefur ekki borist fyrir þessi tilvik í þessari lotu.

**Afturköllun.** Á afturköllunargrein af `origin/main` skal keyra `git revert --no-edit b964ee1b7d368b2bb018bf258cee016b6dc49cb5` og senda PR á `main`. Staðbundin athugun á raunverulegu útgáfucommitinu skilaði sama skráatré og `2c4bc0598723768720e1e865ae0b0d319a6cde99`. Athuga nýjar breytingar á `main` áður en PR er sameinað og sannreyna nýja `built` stöðu í Pages eftir sameiningu. Supabase-uppsetning og ferðagögn haldast. Birtingarskráningin er varðveitt á vinnugreininni svo `main` hafi aðeins eitt nýtt útgáfucommit.

## Brussel eftir birtingu — raunpróf og afmörkuð lagfæring, 4. desember 2026

**Staðfest í birtri útgáfu `b964ee1`.** Í iPhone-prófi notanda birtust 25 markaðsfærslur í Brussel með heimildum og vikudögum og Google Maps-leiðsögn opnaðist. Supabase-annáll skráði `POST /functions/v1/nearby-supplement` með HTTP 200 kl. 21:05:29 UTC. Sama keyrsla vistaði 25 færslur frá `brussels_markets` með stöðunni `ok` og vikudögum á öllum færslum. Engin belgísk færsla var í föstu varagögnunum. Í þessu Brussel-prófi er lifandi Edge-markaðsleit því staðfest. Enska varaleiðin birtist ekki í iPhone-prófinu.

**Lagfæring til yfirferðar.** Framendinn meðhöndlar `free_key_unconfirmed` sem meðvitað óvirka viðbót en heldur viðvörunum fyrir sóknarvillur og kvóta. Menningarhlutinn á viðburðaflipanum heldur nákvæmu sveitarfélagsgreininni í forgangi og fyllir aðeins tóma kafla með skýrt merktum svæðisfróðleik. Fyrsta yfirfarna tengingin er Brussel `Q239` við Brussel-höfuðborgarsvæðið `Q240`. Kóðinn krefst þess að Wikidata staðfesti að sveitarfélagið sé höfuðborg svæðisins, að svæðið sé í sama landi og að hnit þess séu innan 15 km frá áfangastað. Enska Wikipedia-greinin þarf einnig að bera nákvæmlega svæðisauðkennið. Undir `Shopping` eru aðeins valdar setningar sem nefna tiltekna tegund efnislegs markaðar, markaðsbása eða markaðssala. Svæðisfróðleikur fær heimild, tungumálamerkingu og afritun með sömu leið og annar enskur frumtexti. [Wikidata-tengsl](https://www.wikidata.org/wiki/Q240#P36) · [Markaðstexti í Brussels](https://en.wikipedia.org/wiki/Brussels#Shopping)

**Afhending.** Vinnugreinin `codex/nearby-brussels-followup` byggir á birtu `main`. Skyndiminnisútgáfur eru `nearby-culture.js?v=173` og `nearby-reviewed.js?v=12`. Edge-aðgerð, korta- og leiðsagnarkóði, myndaeining, greiðslustillingar og ferðagögn voru utan breytingarinnar.

**Próf á lagfæringu.** Python-safnið stóðst 56/56. Í stýrðu Chromium við 393 px stóðust `reviewed.html` 43, `culture.html` 58, `coverage.html` 114 og `photo-credit.html` 9 athuganir. Prófin ná til óvirkrar veitu, raunverulegrar villustöðu og 429, korts, leiðsagnartengils, afritunar og höfnunar á óskyldri grein, röngu landi og fjarlægu svæði. Fyrri bein sókn á ensku svæðisgreinina gaf HTTP 429. Staðbundin Chromium-athugun með vistaðri raunútgáfu MediaWiki `1389182151` birti síðan alla þrjá Brussel-kaflana með merkingunni „Svæðisfróðleikur“ og réttri heimild. Markaðskaflinn sýndi m.a. fróðleik um Old Market á Place du Jeu de Balle. Birting þessarar lagfæringar á raun-iPhone bíður. [Enska greinin sem var notuð](https://en.wikipedia.org/w/index.php?oldid=1389182151)

## Birting PR #1 — 4. desember 2026

[PR #1](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/pull/1) hafði eitt samþykkt commit, `031b99af9445aefbc2ac89cfa01786375d869964`, og `main` var enn á `b964ee1b7d368b2bb018bf258cee016b6dc49cb5`. SHA samþykkta commitsins var læst við sameiningu. Birtingarcommitið `330f96f1a52caf421e1c64638051d6451bcc9859` er eina nýja commitið á `main` í þessari birtingu og skráatré þess er eins og á samþykkta PR-commitinu. Verkefnalisti, verkefnaskrá, ferðagögn, gagnagrunnur og Supabase-aðgerðir voru óbreytt.

**Birting staðfest.** GitHub Pages skráði `built` fyrir `330f96f` og birting á venjulegri appslóð tókst kl. 21:46:44 UTC. Sex skrár úr birtingarpakkanum pössuðu bæti fyrir bæti við birtingarcommitið. `index.html` vísar í `nearby-culture.js?v=173` og `nearby-reviewed.js?v=12`. [Appið](https://2dwfcgfh48-droid.github.io/-ferdakerfid-mitt/) · [GitHub Pages-keyrslan](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/47431771928)

**Afturköllun.** Búa til afturköllunargrein frá þáverandi `origin/main` og keyra `git revert --no-edit 330f96f1a52caf421e1c64638051d6451bcc9859`. Senda afturköllunar-PR á `main` og staðfesta nýja `built` stöðu eftir samþykkt og sameiningu. Staðbundin æfing á raunverulegu birtingarcommitinu skilaði nákvæmlega skráatréi fyrri útgáfu `b964ee1`. Ef frekari breytingar hafa bæst við þegar afturköllun fer fram skal varðveita þær. Framendaafturköllun snertir ekki Supabase eða ferðagögn.

**Raunpróf.** iPhone-prófið og Edge-svarið með 25 mörkuðum eru frá fyrri birtingu `b964ee1`. Stöðuskilaboðin og svæðisfróðleikurinn í nýju útgáfunni bíða staðfestingar á raun-iPhone.

## Sjálfvirkar myndir í Uppgötva — 4. desember 2026

**Staðfest vöntun notanda.** Eftir birtingu `330f96f` vantaði myndir í markaðsfærslur og menningarfróðleik í Brussel. Krafan um myndir fyrir nýja áfangastaði í öllum sex flokkum er áfram opin í `VERKEFNALISTI.txt`.

**Sameiginleg breyting.** Niðurstöðuspjöld án Wikidata-auðkennis féllu áður út áður en myndaleit hófst. Nú getur myndaeiningin leitað að nákvæmri Wikipedia-grein eða Wikidata-færslu, staðfest einstakt viðfangsefni með heiti og hnitum innan 250 m og síðan krafist þess að Commons skrái myndina sem mynd af því viðfangsefni. Þegar auðkenni er ályktað fyrir markað, viðburð eða vefmyndavél þarf Wikidata-tegund einnig að passa. Sókn er afmörkuð við sýnilegar færslur og sex auðkenningarleitir í hverri leit. Kvótabið er bundin við veitu eða slóð svo tímabundin töf í Wikidata-leitarvísinum stöðvi ekki aðrar heimildir. Engin borgar-, staða- eða myndapör voru sett í kóðann.

**Fróðleikur og merkingar.** Fyrirliggjandi Wikimedia-myndaleit er notuð á staðaspjöldum allra sex flokka, við sannreynda tengda rétti og drykki og sérgreinar. Áfangastaðarmynd má sýna staðfest kennileiti innan áfangastaðar í yfirliti og ber þá sýnilega merkinguna „Yfirlitsmynd“. Sú heimild er bundin við myndval yfirlitsins. Færslumyndir halda eigin efnisprófi. Myndir á viðburða- og vefmyndavélaspjöldum eru merktar heimildarmyndir með skýringum á því hvaða staða er óstaðfest. Sami kóði sýnir höfund, skrá, leyfi og viðbótarnöfn eftir því sem þau eru tiltæk. Færsla helst sýnileg ef myndin vantar eða fellur á prófi.

**Raunheimildir og staðbundið vafrapróf.** Yfirlitsmynd frá Mont des Arts birtist með höfundi Ank Kumar og CC BY-SA 4.0. Commons skráir kennileitið á myndinni og Wikidata staðfestir tengsl þess við Brussel. Almenn auðkenningarleið var einnig prófuð með Queen Victoria Market í Melbourne og Pike Place Market í Seattle. Hvorugt er skráð í yfirfarna mynd-, fróðleiks- eða leitargrunninn. Í staðbundnu Chromium voru vistuð raunveruleg Wikipedia-, Wikidata- og Commons-svör endurspiluð eftir að bein símtöl fengu 429. Smámyndir beggja markaða sóttust síðan frá Wikimedia. Engin þekja er staðfest fyrir allar markaðsfærslur í Brussel. Færslur þurfa áfram ótvírætt auðkenni, viðeigandi mynd og studd leyfisgögn frá veitunum. [Brussel](https://commons.wikimedia.org/wiki/File:Brussels_view_from_Mont_des_Arts,_Brussels,_Belgium_(cropped).jpg) · [Melbourne](https://commons.wikimedia.org/wiki/File:Melbourne_(AU),_Queen_Victoria_Market_--_2019_--_1542.jpg) · [Seattle](https://commons.wikimedia.org/wiki/File:Pike-place-market.jpg)

**Afhending.** Vinnugreinin `codex/nearby-verified-photos` byggir á `330f96f`. Útgáfumerki eru `nearby-photos.js?v=167`, `nearby-culture.js?v=174` og `nearby-discovery.js?v=159.12`. Gagnagrunnur, Supabase-aðgerðir, ferðagögn, bókanir og skráðar Napólí-myndir voru utan breytingarinnar. Birting og próf á raun-iPhone bíða.

**Endurprófun.** Python-prófin stóðust 56/56. Stýrð Chromium-próf við 393 px stóðust 17 athuganir á myndaheimildum og tengingu, 43 á staðaleit, 114 á þekju og 59 á fróðleik. Prófin höfnuðu mynd af röngu viðfangsefni, röngu hnitavali og almennri borgarmynd á markaðsspjaldinu og varðveittu færslur án mynda. Napólí-spjaldið birti átta áður samþykktar myndir með sama myndainnihaldi og tilvísunum í áframhaldandi prófi. Markaðsfærslur í Brussel sem skortir ótvíræða tengingu við myndviðfangsefni bíða betri veitugagna. Myndalaus færsla er gild niðurstaða.

## KOST-AAETLUN-01 — 5. desember 2026 — til yfirferðar

Grunnur `5bacdb17`. Kröfurnar eru í PR #4 við `9a7012ae`. Við upphaf sýndu fjarvísar og opnar breytingabeiðnir aðeins skráningargrein kostnaðarkrafna. Viðgerð `9869f72` breytir `index.html`, `cost-sharing.js` og bætir við `tests/cost/browser.py`.

- Grunnpróf í Chromium sýndi 100 EUR bókað á 140 í remainingBooked (14.000 kr.) og 20 EUR óbókað í estimated (2.800 kr.). Gjalddagi liðinn, greitt 0. Óákveðin skipting skilaði reikniafriti með ófullgerðri heild og núllframlagi.
- `CostSharing.project` varðveitir óþekkt gildi í reikniafriti. `restoreLodgingCostForm` velur „Við greiðum allt sjálf“ í nýrri gistingu. Vistun gamla formsins skráði people, ours og groups óháð því hvort notandi tók afstöðu. Tveir eins vistaðir undecided-hlutir geta því haft ólíka sögu. Fyrirliggjandi val stendur þar til notandi tilgreinir sinn hlut. Útlagning fyrir hóp og endurgreiðsla eru sérstök gögn.
- `tripCostMetrics`, `costProgressHtml`, `renderCostSummary` og `renderCostModal` nota sömu samtölur. Ógreitt er heild mínus greitt. Við ófullgerð gögn sjást óreiknaðar fjárhæðir og engin fullgreidd stika.
- `saveExpenseForItem`, `paymentDateFx` og `paymentDateText`: ný greiðsla í erlendri mynt getur fengið sjálfstæðan greiðsludag. Núverandi Frankfurter-tenging styður dagsetta uppflettingu. Stýrð svör prófuðu gengi samdægurs og síðasta birtingardag fyrir greiðslu með leit aftur í tímann. Viðbót við notes geymir dagsetningu, gengisdag, gengi og fjárhæð greiðslu. Vantar bæði kortaupphæð og sögulegt gengi er færslan ekki uppfærð. Eldri föst viðmið halda gildi sínu. Dagsetning liðinnar eldri greiðslu er áfram óþekkt ef hún var aldrei skráð.
- `python tests/cost/browser.py` stóðst í Chromium við 393 px. Aðalyfirlit og kostnaðarsundurliðun, óákveðin skipting, sjálfgreidd gisting og óákveðinn hópur, varabókun, afbókun/endurgreiðsla, týnt gengi og reiknivél með þjórfé voru prófuð. 40 EUR × 130 = 5.200 kr. eftir greiðslu sunnudag 8. júní 2025 á föstudagsgengi 6. júní. Eftir breytingu í 150 urðu bókaðar eftirstöðvar 60 × 150 = 9.000 kr. og óbókað 20 × 150 = 3.000 kr. Samtals 17.200 kr. Skráð kortaupphæð 5.100 kr. tók síðan forgang.
- Prófið ber saman tilbúnar grunnfærslur við lestur, endurvistun og afmarkaðar uppfærslur. Eldri föst viðmið 3.799 kr., kortaupphæð 4.100 kr., vistað bókunarverð 13.567 kr., gengisdagur, færsludagur, gjalddagi og frjáls texti héldust við nafnabreytingu. Allar vafrabeiðnir voru grípnar og gagnaskrif hermd í minni. `git diff --check` stóðst. Raun-iPhone, lifandi gengissvar, innskráning og gagnagrunnsvistun voru utan prófunar. Eldri notandastaðfestingar halda sínu fyrra umfangi. Næst tekur við kóðayfirferð.

Kristján staðfesti í framleiðslu á iPhone 5. desember að gistiform með skráðu EUR-verði, bókaðri og ógreiddri stöðu, gjalddaga, óhökuðu „Við greiddum fyrir alla“ og óákveðinni skiptingu sýndi okkar hlut og eftirstöðvar óákveðnar. Sú staðfesting á við eldri útgáfu. Nýtt einangrað formpróf notaði tilbúið verð 73 EUR og tilbúinn gjalddaga. Formið varðveitti val, verð og dagsetningu, sýndi óákveðna skiptingu og báðar tilbúnu færslurnar voru óbreyttar eftir lestur.

### Framhaldsviðgerð á PR #5 eftir yfirferð á 51f57fb

Í gistiformi og flýtikostnaði var fyrri staðfest kortaupphæð forfyllt. Við viðbótargreiðslu gat hún haldið forgangi yfir rétt reiknað heildarviðmið. Í báðum vistunarleiðum er nú tekið tillit til þess hvort notandinn sló inn samanlagða kortaupphæð. Eldra kortaviðmið og samsvarandi upphæð í erlendu myntinni fylgja greiðslusögunni þegar næsta greiðsla bætist við. Sundurliðunin sýnir fyrri staðfesta kortahlutann og viðbót á greiðslugengi eða nýja staðfesta kortaheild.

Í `index.html` undirbýr `prepareExpenseForItem` kostnaðarfærsluna, þar með talið uppflettingu á greiðslugengi. `saveItem` og `saveQuickCost` ljúka þessari yfirferð fyrir fyrstu skrif á bókun. Við gild gögn nota þau tilbúna niðurstöðu og auðkenni vistuðu bókunarinnar við kostnaðarskrif. Vistun bókunar og kostnaðar eru áfram aðskildar gagnagrunnsaðgerðir.

`python tests/cost/browser.py` og `git diff --check` stóðust. Í einangruðum Chromium-vafra við 393 px opnaði prófið bæði raunverulegu formin og ýtti á viðkomandi vistunarhnapp. Við nafnabreytingu héldust 4.100 kr. kortagreiðsla og 3.799 kr. eldra viðmið óbreytt. Þegar greidd upphæð fór úr 30 í 50 EUR varð lesin ISK-heild 4.100 + 20 × 140 = 6.900 kr. Fyrri 4.100 kr. varðveittust í greiðslusögunni. Við næstu greiðslu fékk sérstaklega skráð samanlögð 8.200 kr. kortagreiðsla forgang. Prófið staðfesti einnig að hægt væri að staðfesta sömu 8.200 kr. sérstaklega aftur.

Framtíðardagur og ótiltækt greiðslugengi stöðvuðu hvort um sig vistun í þremur tilvikum: breytingu gistingar, breytingu flýtikostnaðar og stofnun gistingar. Allar sex tilraunir skiluðu núll skrifum í hermdar trip_items og expenses töflur. Færslur fyrir og eftir voru eins. Gild ný 20 EUR greiðsla myndaði eina bókun og eina tengda kostnaðarfærslu með 2.800 kr. viðmiði. Prófið notaði tilbúin gögn, staðbundna gagnagrunnshermingu og stýrð gengissvör. Raun-iPhone, lifandi gengisveita og framleiðslugagnagrunnur voru utan prófunar.

### Afbókun hlutgreiddrar gistingar við vistun — 5. desember 2026

Formpróf á e1bfdcd staðfesti að ein vistun gat bæði uppfært trip_items og eytt expenses þegar virk gisting var afbókuð og verðið hreinsað. Í index.html sendir saveItem nú fyrirhugaða bókun til prepareExpenseForItem. Vörn gegn eyðingu og athugun á móttekinni endurgreiðslu lesa báðar afbókunarstöðuna sem á að vista.

Prófið í tests/cost/browser.py notaði tilbúna 100 EUR gistingu með 40 EUR greiddum og 5.500 kr. skráðri kortagreiðslu. Eftir lagfæringu stöðvaði vistunarhnappurinn afbókun með tómu verði fyrir öll skrif og eyðingar. Bókun og kostnaðarfærsla voru óbreyttar. Gild afbókun með verðinu skráðu uppfærði báðar færslur, varðveitti auðkenni, heildarverð, greiðslu, kortaupphæð, ISK-viðmið, dagsetningar og kostnaðarlýsingu. Allt safnið stóðst með python tests/cost/browser.py og git diff --check stóðst. Stýrð Chromium-prófun við 393 px með hermdum gagnagrunni. Raun-iPhone og framleiðslukerfi voru utan prófunar.

### Bókunarviðmið, núvirði og ISK-forskoðun — framhald PR #5

Grunnur main 5bacdb17 og fyrri útgáfa PR #5 a9e2e38. Samþykki PR #4 og nýrri árétting Kristjáns eru í VERKEFNALISTI.txt. Uppáhald bíður áfram. Í index.html sýna costValuationText og remainingValuationText vistað bókunarviðmið, eftirstöðvar á bókunargengi og núverandi mat í flokkslista og sundurliðun. expenseIsk leggur fast greitt við ógreitt á síðast sóttu gengi í virkri ferð, með bókunargengi til vara. Í farinni ferð gilda vistuð viðmið. Litastikurnar tvær lesa tripCostMetrics. Óúthlutað heildarverð er sýnt sérstaklega. „Allur kostnaður er okkar“ velur hlutdeild og „Við lögðum út fyrir öðrum“ skráir útlagningu.

Greiðsluform bókana og flýtikostnaðar nota showPaymentPreview. Forskoðun og vistun nota sömu meðferð á kortaheild og sama greiðslugengisútreikning (paymentCardTotal og addedPaymentQuote). Dagsett svör eru samnýtt í minni. Gjaldmiðlapar og gengisdagur eru sannreynd og nýtt val ógildir eldri forskoðun. Vistunarhnappur markar skráningu. Liðinn gjalddagi breytir engu.

Prófskipanir: python tests/cost/browser.py og git diff --check. Einangraður Chromium-vafri við 393 px, tilbúnar færslur og stýrð net- og gagnagrunnssvör. Í flug-, lestar- og gistiflokki hélst bókunarviðmið 100 EUR á 130 í 13.000 kr. meðan núvirðið breyttist úr 14.000 í 15.000 kr. Sama samanburð mátti lesa í sundurliðun. Í sérstakri 100 EUR gistingu var bókunargengi 140, greiðslugengi 130 og nýjasta gengi 150. Eftir 40 EUR greiðslu voru 60 EUR eftir: 8.400 kr. á bókunargengi og 9.000 kr. á núgengi. Greitt 5.200 kr. gaf heild 14.200 kr. Staðfest kortaheild 5.100 kr. gaf 14.100 kr. Forskoðun, enduropnun, skipting og báðar stikur voru bornar saman. Hópur: af 100 EUR reikningi með 50% okkar hlut greiddum við 13.000 kr., okkar kostnaður var 6.500 kr. og 50 EUR útlagðar. Röngu gjaldmiðlapari var hafnað og seint svar gat ekki yfirskrifað nýjan greiðsludag. Forskoðun skrifaði ekkert. Flýtikostnaður, endurteknar hlutagreiðslur, ófullgerð gildi, varabókanir, afbókun, reiknivél og þjórfé eru einnig í prófinu. Raun-iPhone, lifandi gengisveita og framleiðslugagnagrunnur voru utan prófunar.

Afturköllun: Fyrir birtingu nægir að halda main óbreyttu. Eftir hugsanlega samþykkta birtingu skal nota sérstakt afturköllunar-PR til yfirferðar. Til að draga þessa afmörkuðu viðbót til baka má fjarlægja forskoðun og nýjar birtingar en halda lestri og varðveislu sniðanna lodging_split, payment_history, last_payment, amount_paid_isk og paid_isk_reference í öllum vistunarleiðum. Ef stærri afturköllun er fyrirhuguð þarf fyrst að sannreyna með tilbúnum færslum að eldri viðmót varðveiti þessi gildi, greiðsludaga, gengisdaga og frekari notes við endurvistun; halda nauðsynlegum samhæfniskóða þar til það stenst. Engin bakfærsla á greiðslum eða gagnagrunnsskrif fylgja kóðaafturköllun.

Eftir yfirferð 0d6bb62: remainingValuationText fær nú nýjasta gengi sér svo forskoðun og sundurliðun geti merkt bókunargengi til vara. Eitt viðbótarpróf á sömu tilbúnu 60 EUR eftirstöðvum staðfesti 8.400 kr. á bókunargengi til vara (140) og „Gengi vantar“ þegar bæði gengi vantaði. python tests/cost/browser.py og git diff --check stóðust. Gisting, flug, lestir og flýtikostnaður voru prófuð í Chromium. Samkvæmt CATEGORIES, populateCategories og openNewItem nota bátar/ferjur, rútur, akstur/bílþjónusta, bílaleiga, hjólaferðir, gönguferðir, áhugaverðir staðir, dagsferðir, veitingastaðir, kaffihús, barir/vínstaðir, rooftop bar, vistaðir staðir og annað sama bókunarform. Þessir flokkar voru staðfestir með kóðalestri.

Farnar ferðir með eldri kostnaðarfærslur: archivedRemainingRate notar vistað bókunargengi fyrst, annars gilt hlutfall vistaðs bókunarverðs í ISK og upprunalegs verðs fyrir ógreiddar eftirstöðvar. Reiknuð heild, sundurliðun og vöntunarathugun nota sama viðmið. Greiddur hluti heldur sinni fyrri reiknireglu. Í tilbúnu Chromium-prófi sýndi 100 EUR bókun án skráðs gengis 14.000 kr. ógreiddar. Með 40 EUR greiddum og 5.100 kr. kortagreiðslu voru 8.400 kr. ógreiddar og heildin 13.500 kr. Sérstök próftilvik staðfestu fasta 5.200 kr. greiðslu, óþekktan greiddan hluta og vöntun á krónuviðmiði. Báðar stikur og sundurliðun voru skoðaðar, raðir bornar saman fyrir og eftir lestur og skrifatalning var núll. python tests/cost/browser.py og git diff --check stóðust. Engin raun-iPhone-prófun.

Orðalag valfrjálsa kortareitsins uppfært í bókunarformi og flýtikostnaði. Reiturinn segir nú „Samtals greitt hingað til í ISK (valfrjálst)“. Ný sýnileikaathugun á fyrirsögn og leiðbeiningu stóðst í báðum formum í Chromium við 393 px, ásamt safninu python tests/cost/browser.py og git diff --check. Kristján staðfesti afmarkað raun-iPhone-próf með lifandi gengi á fd427732; nýi textinn hefur ekki verið endurprófaður á iPhone.

### Tillaga að greiðsludegi við „Greitt að fullu“

Grunnur: main 6c6966fa9eb5065849ed953f84a37296548d11cf. Í index.html tengist suggestFullPaymentDate breytingu á greiðsluvali í bókunarformi og flýtikostnaði. Við nýja erlenda greiðslu leggur formið til staðardag tækisins í auðum reit. Dagsetningarvörn greiðslunnar notar sama staðardag og tillagan. Handvalinn dagur og vísvitandi eyðing haldast. Fari notandi úr fullri greiðslu fellur sjálfvirka tillagan brott. Formopnun stofnar enga tillögu.

Prófanir: python tests/cost/browser.py og git diff --check stóðust. Formpróf við 393 px í Chromium prófuðu gistingu og flýtikostnað. Klukkan var 15:30 UTC þann 8. júní 2025, þegar kominn var 9. júní í Tókýó. Bæði formin lögðu til 9. júní. Eftir handval á 6. júní sýndi forskoðunin þann gengisdag og vistunarhnappurinn skráði greiðslu þann dag. Fyrir vistun voru gagnaskrif núll; gjalddagi og eldri gögn héldust. Enduropnun fullgreiddrar færslu skildi dagsetningarreit nýrrar greiðslu auðan. Eingöngu tilbúnar færslur og stýrð gengissvör. Nýja breytingin er óprófuð á raun-iPhone og með lifandi gengissvari.

Valmynd kostnaðarskiptingar gistingar í PR #6: „Allur kostnaður er okkar“ er efst og forvalið í nýrri gistingu. „Skipting ekki ákveðin“ er neðst með gildið undecided. Einangrað vafrapróf við 393 px staðfesti röðina, forvalið og enduropnun eldri tilbúinnar undecided-færslu með sama vali. Hvorug opnun olli skrifum. python tests/cost/browser.py og git diff --check stóðust. Röðin var ekki prófuð á raun-iPhone.

## Uppgötva · afstemming sex flokka og Windy · 12. desember 2026

Sérgrein codex/uppgotva-sjalfvirkni frá a168660. Fyrsti verkpunktur 146ac9b. Niðurstöður og opin atriði eru í UPPGOTVA-AFSTEMMING.md. Breytingar ná til nearby-supplement, nearby-reviewed.js, nearby-discovery.js, nearby-favorites.js og útgáfutilvísana í index.html. Engin uppsetning eða breyting á gagnagrunni.

Prófað með tilbúnum gögnum:

- node tests/nearby/municipal-fixtures.mjs — 7 veitu-/lagadæmi stóðust.
- python tests/nearby/windy-browser.py — kallar einnig á windy-fixture.mjs; Edge, flís, röðun, heimild, miðlategundir og safn stóðust við 393 px.
- python tests/nearby/favorites-browser.py — sex flokkar, tveir hermdir notendur, vistað safn og tengdar skjábreiddir stóðust.
- python -m unittest discover -s tests/nearby -p SKRA — keyrt sér fyrir test_provider_probe.py (14), test_local_open_data.py (2), test_live_discovery.py (10), test_routes_and_device.py (7) og test_swiss_trails.py (1). Alls 34 stóðust.
- git diff --check — engin frávik.

## Framhald PR #20 · Windy v3 og V37

Verkpunktur 11a3cda. Frumskjöl og opinn R189-samanburður í UPPGOTVA-AFSTEMMING.md. providers.mjs þekkir V37-varasnið, nearby-reviewed.js og nearby-discovery.js birta örugga varasíðu fyrir spilara með fyrirspurnarhluta. Stöðug vistun helst. python tests/nearby/windy-browser.py stóðst (Edge og Chromium 393 px, skráður LIVE-spilari, nafngreind 24 klst. aðgerð, vistun og fjarlæging). Bein keyrsla á queryWindy úr V37 API með hermdu fetch staðfesti samanburðardæmið. node tests/nearby/municipal-fixtures.mjs og git diff --check stóðust. Birting bíður staðfests ókeypis aðgangs, lifandi samþættingarprófs og yfirferðar.

## 13. desember · bæjarmarkaðir og dagsettir viðburðir

Framhald draga #20 frá 161ba71. python tests/nearby/municipal-browser.py stóðst fjögur einangruð flísarpróf við 393 px. node tests/nearby/municipal-fixtures.mjs og git diff --check stóðust. Sama vafrapróf með --live reyndi opinberar rauntengingar; allar fjórar skiluðu network_error, engin raunveitufærsla staðfest í lotunni. Nákvæm greining, fyrri staðfesting Brussel og ný iPhone-staðfesting Kristjáns á Windy-tímarunu eru í UPPGOTVA-AFSTEMMING.md. Aðeins próf og skjöl breytt.

## París · dagadreifing í PR #20

Grunnur 510223cb. Breytt Parísarleit í nearby-supplement/handler.mjs og tests/nearby/municipal-edge.mjs og municipal-browser.py. Í samanburðarprófi 24/0 fyrir fyrri og síðari dag áður, 17/8 eftir. python tests/nearby/municipal-browser.py stóðst öll fimm flísarprófin. git diff --check stóðst. Lifandi próf og skipun fyrir endurkeyrslu í UPPGOTVA-AFSTEMMING.md. Engin birting.

## Útivist og íslenskur fróðleikur · PR #20 frá c9173ce

Brest-ganga og svissnesk hjólaleið, báðar tilbúnar: python tests/nearby/municipal-browser.py --outdoors stóðst í fullum index-inngangi með hermdu korti. --live-outdoors fékk 403 á útleið. python -m unittest discover -s tests/nearby -p test_swiss_trails.py stóðst. Í nearby-culture.js var forgangur yfirfarins íslensks texta leiðréttur og heimildabundnum enskum inngangi bætt í yfirlit þegar við á. Skriptuútgáfa uppfærð í index.html. python tests/nearby/culture-browser.py: PASS 64, einangraður Chromium við 393 px. git diff --check stóðst. Sjá UPPGOTVA-AFSTEMMING.md fyrir takmörk, endurkeyrslu og afturköllun.

## Geymt til seinna · tilvísunarpunktur · PR #20 frá 4801fee

Breytt orðalag í nearby-favorites.js fyrir referenceOnly og útgáfutilvísun v5 í index.html. python tests/nearby/saved-trail-browser.py stóðst fyrir tvö endurspiluð Edge-dæmi Dot á 393 px, auk venjulegs vistaðs staðar. git diff --check stóðst. Umfang og takmörk í UPPGOTVA-AFSTEMMING.md. Afturköllun þessa commits færir hnappatextann og skyndiminnistilvísunina til baka án gagnaaðgerðar.

## 15-12-2026 · Myndavélaveitur
Birtur grunnur 01e5d16, Edge v7. Ný drög snerta nearby-reviewed, nearby-discovery, myndavélaskrá og Edge-heimildavinnslu. Sjá MYNDAVELAVEITUR.md fyrir rekjanleika og afturköllun. node tests/nearby/camera-sources.mjs og python tests/nearby/windy-browser.py stóðust með einangruðum gögnum (393 px Chromium, opnun/lokun innfellds ramma, Skyline og stjarna). Börnin í iframe voru ekki sótt. Raunveitupróf Fintraffic, ný iPhone-prófun og samþykki bíða.

PR #22 · Windy-ramminn notar fulla tiltæka breidd og 16:9. Stærðir og opnun/lokun staðfestar með tests/nearby/windy-layout.py á /windy/ í einangruðum tækjaprófsþjóni. Raunpróf Dot og eina eftirstandandi Safari-prófið eru skráð í MYNDAVELAVEITUR.md. Önnur veituverk bíða áfram.

## 19-12-2026 — endurnýtt V13-gluggaflæði
Frumheimild lesin beint: HUG-03-04-V13-INNBYGGD-MYNDAVELAPROFUN-2026-11-15.html (útgáfa 2), ásamt V13-PRUFUN (útgáfa 4). Kristján staðfesti 15. nóvember spilun Windy-tímarunu í innbyggðum glugga á iPhone og „X virkar“. Þetta er eldri staðfesting frumgerðar, varðveitt með sínu umfangi; hún er ekki nýtt tækipróf þessa commits.

Núverandi PR hafði inline-ramma, en ekki V13-gluggann. Spilunarhnappur opnar nú native dialog með myndavélarheiti, X, 16:9 ramma, Windy-heimild og ytri varaleið í sama flipa. Ramminn notar V13 sandbox-heimildir: allow-scripts allow-same-origin allow-forms allow-presentation; hvorki allow-popups né allow-top-navigation eru heimiluð. Spilaraslóð kemur áfram úr samþykktu veitusvari; gömul föst Bardolino-slóð er ekki sett í almenna leit. X, Escape, lokun spjalds og endurstilling leitar fjarlægja iframe og stöðva spilara. Lokun skilar fókus á spilunarhnapp. Önnur myndavél, bókunarform, ferðagögn og Edge-kóði eru utan þessarar viðbótar.

Ný próf með einangruðum gögnum og Chromium 158:
- CHROMIUM_EXECUTABLE=/tmp/chromium python tests/nearby/windy-browser.py: PASS; opnun/lokun, veituslóð, stjörnur og Skyline-varðveisla.
- CHROMIUM_EXECUTABLE=/tmp/chromium python tests/nearby/windy-layout.py http://127.0.0.1:8781/windy/: PASS við 320/393/1024 px. Rammar mældust 270×151,9 / 343×192,9 / 934×525,4 px. Prófið staðfesti modal-opnun, sandbox, X/Escape, fókus og hreinsun við endurstillingu.
- node tests/nearby/camera-sources.mjs: PASS fyrir finnska staðsetningarsíu, tvítekningar og tómt/ógilt svar.
- node --check nearby-discovery.js: PASS.
Chromium var sótt sem tímabundið prófunartól með @sparticuz/chromium; engin ný keyrsluháð í appinu. Prófin stöðvuðu ytri umferð; þau staðfesta ekki nýja rauntímarunu í iframe eða nýja iPhone-spilun. Fyrri raunveitupróf Dot á Fintraffic og Windy halda afmörkuðu gildi sínu og voru ekki endurtekin. Skjáskot Kristjáns 16. desember sýndi ytri Windy-síðu og er ekki skráð sem staðfesting þessa glugga.

Nýja gluggabreytingin er til yfirferðar í PR #22. Ekki sameinað eða birt. Afturköllun hennar: afturkalla þetta breytingasett í sérstöku PR; Edge v7, gagnagrunnur og vistaðar heimildir þurfa enga breytingu. Fyrri fjölveitumörk, óstaðfestar veitur og hreinsun prófferðar/prófnotanda halda stöðu sinni.

Windy-gluggi eftir 218856f. Kristján staðfesti spilun á raun-iPhone. Prófað með python tests/nearby/windy-layout.py gegn staðbundinni /windy/ prófsíðu og python tests/nearby/windy-browser.py. Sama iframe hélst í skjalinu við 393×852 → 852×393 → 568×320 → 320×568. Mæld stærð hélt 16:9 og rúmaðist í tiltæku svæði, X var smellanlegt með valkosti opna og lokaða. X, Escape og endurstilling fjarlægðu spilarann. Ytri tenglar, merking og stjarna stóðust hermipróf. Nýr snúningur á raun-iPhone er óstaðfestur.
Stækka og Minnka breyta stærð sama opna myndavélaglugga. Spilarinn heldur 16:9, X og Windy-heimild sjást áfram. Minnka færir fyrirsögn og aukavalkosti aftur í fyrri stöðu.

Einangrað Chromium-próf með tests/nearby/windy-layout.py stóðst fyrir stækkun, minnkun, snúning með opinn ramma, X, Escape og endurheimt fókuss. Við 852 × 393 px fór ramminn úr 432 × 243 í 574 × 323 px. Engin Windy-beiðni var send og einn vafraflipi var opinn. Fyrri iPhone-staðfesting á spilun stendur. Stækka á raun-iPhone er óstaðfest.

Á grunni 40be66d: afmörkuð myndavéladrög. Sjá MYNDAVELAVEITUR.md fyrir veitur, skilmála, prófniðurstöður og afturköllun. Fyrri iPhone-staðfesting á Stækka í báðum skjásniðum varðveitt. Engin ný lífveitupróf eða uppsetning.

### Myndavélar · lítið ⓘ og ein skyldumerking í virkri sýn
Grunnur f3101de (PR #26). nearby-discovery.css og .js nota sama 22 px tákn og Myndheimildir með sjálfstæðum 44 × 44 px hnappi. Heimildagluggi geymir bakgrunnsskýringu; veitu- og leyfistenglar sjást í virkri sýn. Undirliggjandi merking hverfur meðan safn eða spilari er opinn og kemur aftur við lokun. Fintraffic-leyfistengill var einnig tvítekinn í Fleiri valkostir. index.html vísar í nýjar útgáfur beggja skráa.
Próf: python tests/nearby/windy-browser.py og python tests/nearby/windy-layout.py http://127.0.0.1:8788/windy/ (device-server.py --port 8788) stóðust í Chromium með einangruðum gögnum. Mældur snertiflötur og tákn, virk merking í leit/safni/spilara, Fintraffic, Skyline, fókus, stækkun, minnkun, snúningur og X við 320–852 px. Engin ný iPhone- eða raunveitukeyrsla. Eldri spilunarstaðfesting stendur. Afturköllun: afturkalla framendabreytinguna og samsvarandi eignatilvísanir saman.

### Ein heimildarmerking í virkri sýn · eftir PR #27
Grunnur f44d1e6. UI-HEIMILDIR-I-01 skýrð í gildandi ákvörðunum og vinnureglum fyrir allar veitur. Windy og Fintraffic halda sýnilegum skyldumerkingum. feratel-síðan var bæði aðgerð og heimild undir ⓘ; aðgerðin varðveitt. Skyline og LiveCamCroatia hafa sérstaka skilmálasíðu undir ⓘ. Opinberir svæðistenglar og OSM-leit eru aðgerðir. Commons-heimild tengist einu sinni fyrir hverja mynd, með heiti, höfundi, leyfi og skurðmerkingu. Staðbundin merking helst þar sem áskilið er. Matar-/drykkjarmyndir nota kaflaheimildir og forsíðumynd notar upplýsingahnapp yfirlits.
Prófanir í Chromium með einangruðum gögnum: python tests/nearby/windy-browser.py, python tests/nearby/windy-layout.py http://127.0.0.1:8788/windy/ (device-server.py --port 8788), python tests/nearby/culture-browser.py (64 athuganir), python tests/nearby/favorites-browser.py (sex flokkar, safn og myndmerkingar við 320/393/1024 px). Allt stóðst, ásamt git diff --check. Eldri staðfesting Kristjáns á Windy í Safari stendur; engin ný tækja- eða raunveitukeyrsla. Afturköllun: afturkalla framendabreytingar og útgáfutilvísanir þeirra saman; samþykkt almenna reglan er sjálfstæð.

### Myndavélaveitur · frá birtu PR #28
Grunnur 03e9b05. Kristján staðfesti að birt breyting virtist virka hjá sér. Nýr áfangi í drögum: providers.mjs og nearby-reviewed.js fyrir sjálfvirka TfL-leit; nearby-discovery.js/.css, nearby-favorites.js og index.html fyrir glugga, heimildir og safn. Sjá stöðu allra veitna, skilyrði fyrir birtingu og afturköllun í MYNDAVELAVEITUR.md.

Keyrt: node tests/nearby/tfl-camera.mjs (Edge-handler með tilbúnu aðgangslagi og völdum opinberum TfL-reitum), node tests/nearby/camera-sources.mjs, python tests/nearby/windy-browser.py, python tests/nearby/windy-layout.py http://127.0.0.1:8789/windy/ með staðbundnum device-server.py, python tests/nearby/favorites-browser.py og git diff --check. Allt stóðst. Prófaðir inngangar: myndavélaflís, kyrrmynd úr leit og safni, USGS-kyrrmynd og tímaruna, skilyrt YouTube-innfelling og höfnun, Stækka/Minnka, snúningur, X og fókus. Útlit prófað í Chromium, sex flokka safn og myndheimildir við 320/393/1024 px. Engin ný prófun á raun-iPhone eða raungagnagrunni. Bein sókn úr skel á nýjar veitur stöðvaðist við HTTP 403 í netmillilið; innfelld raungögn og ytri spilun nýrra veitna bíða staðfestingar. Fyrri staðfestingar varðveittar.

### Lokayfirferð PR #29 eftir raunpróf Dot
Upprunaleg sönnun og nákvæm mörk eru í lokakafla MYNDAVELAVEITUR.md. Nýtt afmarkað próf: python tests/nearby/tfl-browser.py. Stýrð gögn í Chromium stóðust frá Vefmyndavélaflís og safni: Charing Cross, 393×852 og 852×393, snúningur með opinn glugga, Stækka/Minnka, X og fókus, skyldumerking einu sinni, sýnileg ytri varaleið við 503 í stækkaðri sýn. Kīlauea birti ytri tengla án innfellds glugga eða beiðni í miðla USGS eða YouTube. Prófið með --live-image var keyrt einu sinni og stöðvaðist við ERR_TUNNEL_CONNECTION_FAILED í raun-JPEG beiðninni. Engin ný London API-sókn, Windy-/Fintraffic-keyrsla eða iPhone-prófun. node --check nearby-discovery.js og git diff --check stóðust. Endanlegt umfang og afturköllun í MYNDAVELAVEITUR.md.

### Vefmyndavélar eftir #33 — til yfirferðar
Grunnur b67f243. Útfærslan byggir á 807d2f8 með viðbót fyrir Pfälzerhütte. Í index.html, nearby-discovery.js/.css og nearby-favorites.js deila leit og safn spjaldi og aðgerðaröð. Þrjár tengdar Skyline-kyrrmyndir og opinber myndaskoðari skálans opnast við val. Stakur OSM-útdráttur staðfesti svæðistengil. Enginn nýr bakendi, reikningur eða lykill.

Keyrt: python tests/nearby/skyline-preview.py, node --check nearby-discovery.js, node --check nearby-favorites.js og git diff --check. Stýrð gögn á 393×852 og 852×393: sömu sýnilegu hnappamál í leit og safni, a.m.k. 44 px hæð, vistun og fjarlæging, upprunatengill, X, fókus, stækkun/minnkun, snúningur og varaleið. Fyrir skálann voru svæðismerking, nafngreind leiðsögn og heimild yfirfarin í báðum sýnum. Raunmyndapróf á GitHub eru skráð í lokakafla MYNDAVELAVEITUR.md. Nýju miðlarnir hafa ekki verið prófaðir á raun-iPhone. Fyrri notandastaðfestingar haldast. Næst: yfirferð PR og ákvörðun um framendann. Afturköllun: endurútgefa framenda b67f243, halda safngögnum.

Viðbótarpróf á 97d0f46: python tests/nearby/favorites-browser.py stóðst fyrir alla sex flokka, báða teljara, tvo tilbúna notendur, enduropnun og fjarlægingu. Leit, sjálfstæðar stýringar og heimildarmerkingar stóðust við 320, 393 og 1024 px.


### Skyline eftir #34 · grunnur d5ad847

Kristján staðfesti á iPhone að Skyline-forskoðun, Stækka/Minnka og X virka. Snerting á spilunarpílunni opnar síðu veitunnar. Nákvæm prófdagsetning, útgáfunúmer og vél voru ekki tilgreind. Staðfestingin á við fyrri birtingu, fyrir textabreytinguna. Ekki endurtaka þessi próf.

nearby-discovery.js (cba61b9) sýnir ytri tengil í leit og safni. tests/nearby/skyline-preview.py (ef0dfb0) uppfært, index.html (02d3628) endurnýjar skyndiminnislykil. Skráning í MYNDAVELAVEITUR.md, VERKEFNALISTI.txt og CODEX-STADA.md.

node --check nearby-discovery.js stóðst. python check.py (staðbundið afmarkað Playwright-próf á gluggaföllum með hermimynd í Chromium) staðfesti texta, samsvörun slóða og breidd fyrir þrjár vélar við 393×852 og 852×393, 6 af 6. Hvorki heildarpróf né ný tæki- eða streymispróf keyrð. Sérstök afhending Vinnsluspjalls 6 var ekki tiltæk. Ytri spilun helst samkvæmt FAQ. Næst er yfirferð greinar fyrir sameiningu.


### Lokalota vefmyndavéla · PR #35 · óbirt

Grunnur d5ad847, framhald af 4e46298. Kóðabreytingar 2031c2c, aba2510, dd85c7f, próf c7c11cf og skyndiminnislyklar cda5f58. Samræmdar aðgerðir í leit, safni og stækkuðum glugga. Eldri óþekkt svæðisfærsla fær engan ágiskaðan punkt eða leiðsögn. Virk Windy-leit má leggja til spilarann í safni án vistunar slóðarinnar. Bardolino-tenging ZenitMap fylgir aðeins réttri feratel-síðu. Skyline afgreitt innan heimilda.

Birting eftir samþykki nær aðeins til index.html (útgáfuvísar), nearby-discovery.js, nearby-discovery.css og nearby-favorites.js. Engin bakenda-, gagnasniðs-, lykla- eða gagnagrunnsbreyting. Afturköllun með sama framenda frá d5ad847. Skjöl í CODEX-STADA.md, VERKEFNALISTI.txt og MYNDAVELAVEITUR.md og próf í tests/nearby/skyline-preview.py og tests/nearby/camera-final.py fylgja yfirferð.

Ný próf stóðust — node --check nearby-discovery.js, node --check nearby-favorites.js og python tests/nearby/camera-final.py. Chromium með hermigögnum og einangruðu safni við 393×852, 852×393 og 568×320. Stjörnur, samsvörun aðgerða, snertifletir, virkur Windy-rammi með hermisvari, skyldumerking við flettingu, valkostir, X og fókus, kort, ytri varaleið eftir leit, eldri svæðisfærsla, USGS-villa og ytri YouTube-tenglar. Fyrri Skyline-próf og staðfest tækipróf óendurtekin. Engin ný raunveitu- eða iPhone-staðfesting á breytingum. Sérstök afhending Vinnsluspjalls 6 var ekki aðgengileg. Næst er yfirferð án sjálfvirkrar sameiningar eða birtingar.


### Napólí · Smakkaðu áfangastaðinn · til yfirferðar

Grunnur 5f5da98. Samkvæmt beiðni Kristjáns og 4:3 viðmiði 157 í GILDANDI-AKVARDANIR.txt. Sameiginleg regla .nearby-star-card í nearby-discovery.css gaf myndinni 100% hæð alls spjaldsins. nearby-culture.js (82d0518) auðkennir eingöngu atriði Q2634 í renderFoodItem. nearby-discovery.css (d40e2fb) heldur mynd í fyrstu grindarröð og lætur báða kafla nota alla breidd. index.html (ab53962) endurnýjar tvo útgáfuvísa. Efni, gagnaskrá, safn og önnur spjöld óbreytt.

Próf stóðust — node --check nearby-culture.js og python tests/nearby/naples-food.py (159bca2). Chromium með einangruðu safni, sjö spjöld, 393×852, 852×393 og 320×568. Mæld stærð, hlutföll og staðsetning við opnun og lokun, bæði opin, langur próftexti og snúningur. Tenglar, heimildir, vistun matar og drykkjar og fjarlæging. Skjáskot Margherita skoðuð. Eldri hæðarkrafa leiðrétt í tests/nearby/favorites-browser.py (4519424), python -m py_compile tests/nearby/favorites-browser.py stóðst. Heildarpróf sex flokka ókeyrt. Engin ný raun-iPhone-staðfesting. Sérstök afhending Vinnsluspjalls 6 ekki tiltæk. VERKEFNALISTI.txt skráir samræmingu eftir staðfestingu. Engin sameining eða birting.

### Napólí · opnunarflæði eftir PR #36

Grunnur 19288ad. nearby-culture.js af4e3cc samræmir lágmarkshæð sýnilegra Napólí-spjalda eftir stærð upphafstexta og stýringa. nearby-discovery.css cba9806 notar heila mynd í 4:3 ramma, blá heiti til hægri og opið efni í fullri breidd. Seinna heitið færist undir opna sögu. index.html 827afe0 breytir tveimur útgáfuvísum. Efni, vistun og heimildir óbreytt. Samræming annarra flokka í VERKEFNALISTI.txt bíður enn staðfestingar.

node --check nearby-culture.js og python tests/nearby/naples-food.py (5824060) stóðust. Staðbundið Chromium, sjö spjöld, fjórar stöður í báðum opnunarröðum, 320×568, 393×852 og 852×393 við 100% og 150% letur. Jöfn upphafshæð, óbreytt staðsetning innan spjalds, myndhlutföll, breidd texta, langur próftexti, tenglar, myndheimildir og einangruð vistun. Lagfært yfirflæði örvar við 320 px og stærra letur. Sjónskoðun fjögurra staða Margherita. Engin ný raunprófun á iPhone. Sérstök afhending Vinnsluspjalls 6 ekki tiltæk. Bíður yfirferðar án birtingar.

### Napólí · myndflötur eftir PR #37

Grunnur c49f77d. Seinni iPhone-fyrirmynd Kristjáns og ný fyrirmæli ráða. nearby-culture.js edc4396 reiknar hæð eftir lokuðum upphafshluta og lætur opið efni byrja neðan við hann. nearby-discovery.css c378aa4 og fdfa156 nota 37% myndflöt að 200 px hámarksbreidd. Öll myndin sést miðjuð án skurðar, svo jaðrar sjást þegar hlutföllin eru ólík. Blá kaflaheiti með óbreyttu letri, lágmarkshæð 28 px í stað 44 px. index.html 66f2332 endurnýjar tvo vísa. Eingöngu Napólí. Fyrirmynd annarra flokka bíður staðfestingar.

node --check nearby-culture.js, python tests/nearby/naples-food.py (c4b30bb) og python -m py_compile tests/nearby/favorites-browser.py (8cd1fe3) stóðust. Chromium með einangruðu safni, sjö spjöld, fjórar opnunarstöður, langur texti, tenglar, heimildir, vistun og fjarlæging við hermdar stærðir. Mælingar við 320×568, 393×852 og 852×393, 100% og 150% letur. Skjáskot við 393 px með Midnight-litum í prófsíðu. Margherita 142 px lokuð, myndflötur óbreyttur við opnun. Engin ný raun-iPhone-prófun eða heildarpróf sex flokka. Sérstök afhending Vinnsluspjalls 6 ekki tiltæk. Óbirt til yfirferðar.

## Viðburðir og markaðir · 27. desember 2026 · til yfirferðar

Grunnur 1da0ab9 (PR #38), útfærsla 0e9411f. Lesin AGENTS.md, CODEX-VERKEFNI.md, CODEX-AFHENDING.md, viðeigandi ákvarðanir og verkefni, UPPGOTVA-AFSTEMMING.md, eldri próf og breytingar PR #39. Sérstök nýrri afhending Vinnsluspjalls 6 fannst ekki í safninu.

**Útfært.** nearby-reviewed.js sker valið tímabil við árstíð og vikudaga og ber saman dagsetningar án staðbundinnar klukkufærslu. Dagsetningar sömu heimildar, heitis og hnita sameinast. Færsla með þekktri dagskrá fær forgang yfir ódagsetta tvítekningu. Gildistími gagna miðast við uppflettingu. Hann er ekki opnunardagur. nearby-discovery.js, nearby-favorites.js og nearby-discovery.css samræma kafla í leit og safni samkvæmt UI-SPJALD-FYRIRMYND-01. Nýjar vistanir halda venjulegum markaðsdögum. Eldri vistunum er ekki breytt.

nearby-photos.js og nearby-culture.js nota tengda Wikidata-færslu, stað, heiti og tegund fyrir atriði í leit, með leyfisprófi Commons. Wikimedia-leit án auðkennis er takmörkuð við sex auðkennisleitir í hverri lotu myndaeiningar. Fyrir staðfest efni má opna íslenskan inngang eða merktan enskan frumtexta með afritun, útgáfu og leyfi. Myndaleysi útilokar ekki færslu. Almenn yfirlitsmynd áfangastaðar er áfram sér. index.html endurnýjar sex skyndiminnisvísa. Engin gögn, Edge-aðgerð, gagnagrunnur eða birting breytt.

**Fyrri sönnun.** Kristján staðfesti 25 lifandi Brussel-markaði með vikudögum, heimildum og Google Maps á iPhone 4.12.2026 í b964ee1. Annáll sýndi HTTP 200 og brussels_markets með 25 færslum. Myndir vantaði í síðara prófi á 330f96f. Parísarpróf 48a742a staðfesti raunsvör í þremur dagabilum í einangruðum handler. Sjá UPPGOTVA-AFSTEMMING.md. Samþykki Kristjáns á Napólí á iPhone á við PR #38.

**Mörk.** Fyrirliggjandi nearby-supplement sækir staðbundna eins dags viðburði í París, Helsinki og Toulouse frá UTC-degi þjóns til og með 30 dögum fram í tímann. Svæðis-, daga- og fjöldamörk gilda. Brussel veitir vikudaga, ekki staðfestingu á einstökum opnunardögum. Geoapify-markaðsstaðir krefjast NEARBY_GEOAPIFY_FREE_CONFIRMED=1 og GEOAPIFY_API_KEY á þjóninum. Virkni lykils var ekki könnuð. Ticketmaster er ekki tengt í þessari keyrsluleið. Fótboltaleikir með gildum gögnum fara sömu leið og aðrir dagsettir viðburðir. Ekki er sérstök staðfest leikjadagskrá eða verðveita. Ný raunveituköll voru óþörf þar sem veitubeiðnum var ekki breytt. Engin staðfesting á nýju útliti á raun-iPhone eða iPad.

**Prófað með einangruðum gögnum.** Eftir að sandkassi hindraði Chromium og staðbundinn HTTP-prófþjón voru þau próf keyrð utan hans. Eldri prófklukka bæjarprófs fylgdi kerfisdegi og myndapróf fór út fyrir skjá. Prófin miða nú við dag prófgagna og fletta að mynd.

- `node --check` á breyttum JS-skrám og `git diff --check` stóðust. `node tests/nearby/events.mjs` stóðst með TZ=Europe/Paris og TZ=Pacific/Honolulu, m.a. árstíð, vikudag, fyrningu, stað, endurteknar dagsetningar og varðveislu miðatengils í gervidæmi. `node tests/nearby/municipal-fixtures.mjs` stóðst fyrir fjórar viðburða- og markaðsveitur og eldri leiðadæmi.
- `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests/nearby -p 'test_*.py'` stóðst 56/56.
- `python tests/nearby/municipal-browser.py` stóðst fimm flæðipróf í Chromium með hermdum svörum, þ.m.t. þétt dagskrá, tómt svar og bilun. `python tests/nearby/favorites-browser.py` stóðst með tveimur prófnotendum, stjörnum, vistun, enduropnun, korti og leiðsagnartengli. Nýjar mælingar á viðburðaspjaldi í leit og safni við 320×568, 393×852 og 852×393, 100% og 150% letur og fjórar stöður kafla. `python tests/nearby/naples-food.py` stóðst við sömu stærðir eftir að fyrri samhliða keyrsla rann út á síðuhleðslu.
- Stýrðar prófsíður í Chromium við 393 px með Playwright og staðbundnum skrám undir fixture.invalid. tests/nearby/reviewed.html 46, photo-credit.html 18, culture.html 64 og coverage.html 114 athuganir stóðust. Prófað m.a. rangt myndefni, myndabrest, enskt varaefni eftir 429, skyndiminni og kvótavillu.

### Yfirferð PR #40 · 0ea0a1e frá 6d3c942

- Staðfest í nýju prófi í tests/nearby/events.mjs að mánudagsfærsla sama markaðar féll út á eftir sunnudagsfærslu. nearby-reviewed.js sameinar vikudaga sem berast í aðskildum færslum með sömu heimild, sama gildistímabili og sömu ferskleikastöðu. Aðskildar árstíðir halda eigin vikudögum. Prófið féll fyrir breytingu og stóðst eftir hana með `TZ=Europe/Paris node tests/nearby/events.mjs` og `TZ=Pacific/Honolulu node tests/nearby/events.mjs`.
- UI-SPJALD-FYRIRMYND-01 úr #39 og birt #38. nearby-photos.js mældi aðeins efri fyrirsögnina. Nú miðast sameiginleg myndhæð sambærilegra spjalda við báða lokaða kaflatitla í hverjum lista. nearby-discovery.css losar um hliðarbil í opnum texta og heldur næsta titli undir honum. index.html endurnýjar þrjá útgáfuvísa.
- Afmörkuð Chromium-próf í Playwright með einangruðum gögnum. reviewed.html stóðst 46 athuganir. Keyrður viðburðahluti tests/nearby/favorites-browser.py með tímabundnum keyrsluskriftum `python /tmp/scope.py` og `python /tmp/market.py` (seinna tilvikið með vikulegum markaði og lóðréttri mynd). Leit og enduropnun úr safni stóðust við 320×568, 393×852 og 852×393, 100% og 150% letur, fjórar opnunarstöður, langan texta, mælda breidd, óbreytta myndhæð og báða vikudaga. `node --check` á báðum breyttum JS-skrám og `git diff --check` stóðust.
- Tilbúið til birtingar að lokinni samþykkt. Engin ný raunveitu- eða raun-iPhone-prófun. Fyrri Brussel-staðfesting og veitutakmarkanir standa. Ósameinað og óbirt.

## Heimildir viðburða og markaða · til yfirferðar

Grunnur 60f223f (birt PR #40), kóði dd174ec á codex/events-sources. UI-HEIMILDIR-I-01. nearby-discovery.js og nearby-favorites.js deila einu ⓘ fyrir gögn, leyfi og sameiginlegar myndheimildir í hvorri sýn. Atriðatenglar fá heiti færslu og sameiginlegar heimildir birtast einu sinni. Opinberir miðar, kort og leiðsögn haldast á spjöldum. nearby-discovery.css afmarkar birtinguna og index.html endurnýjar þrjá vísa. Engar breytingar á Edge, auðkennum, vistuðum gögnum eða leitarsíum.

**Brussel.** Notandi tilkynnti villu í Safari. [Gögn borgarinnar](https://opendata.brussels.be/api/explore/v2.1/catalog/datasets/marches-alimentaires-region-bruxelloise/records?limit=100) skiluðu 64 röðum, m.a. gömlu slóðinni fyrir Marché Gourmet. Square Marguerite og Quai des Péniches höfðu jafnvel sömu frönsku slóð. Beinar beiðnir frá Cloud á marches.bruxelles.be og markten.brussel.be stöðvuðust í netgátt með CONNECT 403. Það sannar ekki DNS-bilun. Í báðum sýnum, einnig við enduropnun eldri vistana, er í staðinn [leit í markaðsskrá Brussel eftir nafni](https://opendata.brussels.be/explore/assets/marches-alimentaires-region-bruxelloise/view/?refine=name_fr%3AMarch%C3%A9+Gourmet). HTTP 200 og [sama sía í API](https://opendata.brussels.be/api/explore/v2.1/catalog/datasets/marches-alimentaires-region-bruxelloise/records?refine=name_fr%3AMarch%C3%A9+Gourmet) skilaði einni færslu, Marché Gourmet við Place du Grand Sablon. Engin fullyrðing um einkasíðu, einstaka samsvörun allra nafna eða orsök Safari-villunnar.

**Stoð fyrir birtingu.** [CC BY 4.0 §3(a)(2)](https://creativecommons.org/licenses/by/4.0/legalcode.en#s3a2) heimilar sanngjarna framsetningu eftir miðli, m.a. tengla. [Brussel](https://opendata.brussels.be/api/explore/v2.1/catalog/datasets/marches-alimentaires-region-bruxelloise) og [Helsinki](https://avoindata.suomi.fi/data/en_GB/dataset/linked-events-tapahtumarajapinta) tilgreina CC BY fyrir gögn. Myndaleyfi eru aðskilin. [Licence Ouverte 2.0](https://www.data.gouv.fr/pages/legal/licences/etalab-2-0) leyfir tilvísun með tengli til frumheimildar með auðkenndum útgefanda. [Toulouse](https://data.toulouse-metropole.fr/api/explore/v2.1/catalog/datasets/agenda-des-manifestations-culturelles-so-toulouse) tilgreinir Toulouse Team. [Paris Data](https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/que-faire-a-paris-) heldur sýnilegri merkingu með tenglum í gagnasafn og [ODbL §4.3](https://opendatacommons.org/licenses/odbl/1-0/). Geoapify og OpenStreetMap haldast sýnileg við slík gögn, einnig í safni.

**Próf.** node --check nearby-discovery.js, node --check nearby-favorites.js og git diff --check stóðust. python tests/nearby/municipal-browser.py stóðst fimm einangruð Chromium-flæði við 393 px með tests/nearby/municipal-edge.mjs. Prófað með gömlu Brussel-slóðinni, 25 Parísarfærslum, blönduðu safni, síuskiptum, tómri leit og villu. Staðsetning ⓘ, 44 px snertiflötur, Escape og fókus, stjarna, enduropnun, kortaval og sýnilegur Google Maps-tengill staðfest. tests/nearby/reviewed.html stóðst 46 athuganir í staðbundnu Playwright-prófi (python /tmp/review.py). Afmarkaður viðburðahluti favorites-browser.py (python /tmp/scope.py) stóðst í fyrri keyrslu fyrir lokasamræmingu leyfa. Engin ný raun-iPhone-prófun. Fyrri notandastaðfestingar og eftirstöðvar PR #40 standa.

## Einstakir markaðstenglar · til yfirferðar eftir PR #41

Grunnur b1ee6bd, kóði 4c8f50e. Í nearby-discovery.js og nearby-favorites.js birtast tenglar fyrir hverja færslu undir „Staður og tenglar“ í leit og safni. „Leit í markaðsskrá Brussel ↗“ notar nafnsíu sömu borgarskrár og í #41, einnig fyrir eldri vistanir. Hverri myndheimild sem áður fór í sameiginlega listann fylgir nú viðkomandi spjald í þessum flokki (nearby-photos.js). Sameiginleg gögn og leyfi eru áfram undir ⓘ, sýnilegar skyldumerkingar standa. index.html uppfærir þrjá vísa. Engin gögn endurskrifuð.

**Athugun á lýsingum.** Í áður sóttu svari Brussel voru 64 línur án lýsingarreits. Heiti, staðsetning og dagar eru meðal þeirra gagna sem market() í supabase/functions/nearby-supplement/providers.mjs skilar. Hvorki 55 viðburða- og markaðsfærslur í nearby-generated.json né fjórar í nearby-reviewed.json höfðu lýsingarreit. Samanburður 60f223f við b1ee6bd sýndi enga brottfellingu lýsinga í PR #41. description í safni getur geymt heimilisfang, dagsetningar eða markaðsdaga. Aðskilinn fróðleikur getur birst úr staðfestri grein. Ekki staðfest hvaða fróðleikur birtist áður á einstöku tæki. Enginn lýsingartexti búinn til.

**Einangruð Chromium-próf.** python tests/nearby/municipal-browser.py stóðst fimm tilfelli, m.a. 25 Parísarspjöld, rétta nafnsíu, tvo ólíka Brussel-tengla í safni, markaðsdaga, stjörnu, enduropnun, síuskipti, kortaval og leiðsagnartengil. Viðburðahluti tests/nearby/favorites-browser.py (python /tmp/scope.py) stóðst í leit og safni með myndheimildum, 320×568, 393×852 og 852×393 við 100% og 150% letur. tests/nearby/reviewed.html (python /tmp/review.py) stóðst 46 athuganir, þ.m.t. fróðleik með heimild. node --check fyrir þrjár breyttar JS-skrár og git diff --check stóðust. Engin ný raunveitu- eða raun-iPhone-prófun. Fyrri notandastaðfestingar og eftirstöðvar standa.

## Nákvæm færsla Brussel á spjaldinu · til yfirferðar

Grunnur d4fa23f (PR #42), útfærsla 89e52cd. Notandi staðfesti að vefsýnin opnaði almennan lista. Fyrri HTTP 200 og próf á nafnsíu API staðfestu ekki innihald vefsýnarinnar. Tveir markaðir í nýju svari heita Marché du vendredi.

nearby-discovery.js birtir nú færslu beint þegar „Staður og tenglar“ opnast í leit eða safni. Almenna vefsýnin er aðeins undir ⓘ. Sama opinbera JSON-skrá og í nearby-supplement er sótt við þörf, án ferðagagna, tilvísunar eða innskráningar. Deilt tímabundið minni í 10 mínútur, ein mínúta eftir villu. Krafist er heillar skrár (hámark 100 línur), tegundarinnar Marché alimentaire og nákvæmlega einnar samsvörunar heitis og beggja hnita. Ef skráin stækkar umfram mörkin eða hnit breytast birtist ekki órökstudd samsvörun. Óskýrum tímum sleppt. index.html endurnýjar JS-vísi. Engar breytingar á vistuðum gögnum, Edge, öðrum veitum eða kortum.

**Niðurstaða.** curl --compressed -fsS 'https://opendata.brussels.be/api/explore/v2.1/catalog/datasets/marches-alimentaires-region-bruxelloise/records?limit=100' -o /tmp/verify-be skilaði 64 línum. Staðbundin Node-athugun á valfalli og götu fyrir allar 64 raðir fann rétta röð og hafnaði breyttri lengdargráðu í öllum tilvikum. Þetta er próf á samsvörun innan skrárinnar.

- python tests/nearby/brussels-records.py /tmp/verify-be --live stóðst. Chromium við 393 px með einangruðum leitarniðurstöðum og safni sótti lifandi gögn frá borginni með einni beiðni. Lesinn var sýnilegur texti á þremur spjöldum í báðum sýnum. Marché Gourmet, Place du Grand Sablon 9, 15–21. Marché du vendredi, Parvis Sainte-Agathe, 1082 Berchem-Sainte-Agathe, 14–18. Samnefndur markaður við Parvis du cimetière de Bruxelles, 1140 Evere, 14–19. Þetta eru venjulegir tímar úr skránni.
- Sama skipun án --live stóðst með afriti, tvíræðri samsvörun og HTTP 429. python tests/nearby/municipal-browser.py stóðst fimm tilfelli með hermdum gögnum, m.a. rangri götu við sama nafn, eldri vistun án samsvörunar, stjörnu, korti, leiðsögn og heimildum. tests/nearby/reviewed.html stóðst 46 athuganir (python /tmp/review.py). node --check nearby-discovery.js og git diff --check stóðust.
- Nýtt raunpróf á iPhone og birting bíða. Fyrri staðfesting lifandi Brussel-leitar og aðrar eftirstöðvar haldast.

## Tenerife · 2d8eeaa á ca3464d · T1
Lesið minni úr e01d663 (#51). Sérstök afhending Vinnsluspjalls 6 fannst ekki, notuð CODEX-AFHENDING.md og síðasta tæknistaða hér. index.html, nearby-discovery.js, nearby-favorites.js, nearby-tenerife.json, tools/tenerife.py og tests/nearby/{favorites-browser,tenerife}.py. Sjá VEITUR.md og T1a–e. Engin birting.

Raunlestur úr CKAN og python tools/tenerife.py /tmp með sóttum skrám. Engin ný handskráning. TENERIFE=1 python -Bu tests/nearby/favorites-browser.py stóðst í Chromium. Fimm sértilvik, 0 → 9 mældir reitir í leit og sömu 9 eftir stjörnu, endurhleðslu og enduropnun í einangruðu safni. Hnit veitingastaðar hermd, önnur úr skrám. Rangt húsnúmer eða færð hnit felldu viðbót út. HTTP 429 varðveitti kortaaðgerð. Heimildir og breidd spjalda við 393×852, 852×393 og 320×568. python tests/nearby/municipal-browser.py stóðst fyrir breytingu og python tests/nearby/favorites-browser.py eftir breytingu. node --check á báðum breyttum JS-skrám og git diff --check stóðust. Lifandi leit með innskráningu og raun-iPhone óstaðfest.

## PR #52 · birtingarmat eftir beina leit · 1c6bb7c

Tilbúið til birtingar eftir samþykki fyrir beina leit úr opinberu hnitaskránum. Fyrri hindrun um að Cabildo-staður þurfi að finnast hjá annarri veitu hefur verið leyst fyrir hnitsettar færslur. Hnitlaus veitingaskrá auðgar áfram aðeins staði sem finnast annars staðar. Sjá VEITUR.md fyrir mælingu 185 staða og 199 gilda í einangruðu leitarflæði. Engin staðfesting um nettóaukningu í lifandi leit eða raun-iPhone. Engin ný Geoapify-greining, tímasetning eða breyting á raunferðum.

Breytt index.html, nearby-discovery.js, tools/tenerife.py, tests/nearby/favorites-browser.py og tests/nearby/tenerife_search.py. Python-innflutningur með python tools/tenerife.py /tmp gaf óbreytt nearby-tenerife.json úr áður sóttum skrám. node --check nearby-discovery.js og git diff --check stóðust.

- TENERIFE=search python -Bu tests/nearby/favorites-browser.py stóðst. Heildarskrár í Chromium við 393 px, tómar ytri leitarsíður, samanburður án skrár og með, radíus 1 og 5 km, síur, síðuskipting, kortamerki með MapLibre-hermi, val og hnit, stjarna, endurhleðsla og enduropnun með einangraðri geymslu. Heimildartengill helst við HTTP 429. Sérstakt hermipróf fyrir örugga tvítekningu á annarri síðu hélt einum punkti og báðum heimildum. Ekki talið með þekju.
- Varðveislupróf stóðust á vinnugrein fyrir síðustu viðbót um heimildartengil við brottfall. TENERIFE=1 python -Bu tests/nearby/favorites-browser.py, python -Bu tests/nearby/municipal-browser.py og python -Bu tests/nearby/favorites-browser.py. Eldri fimm valin spjöld eru eingöngu vinnslupróf. Fyrri staðfestingar og ólokin verk standa.

Uppsetning eftir sérstöku samþykki · Birta samstætt index.html, nearby-discovery.js, nearby-favorites.js og nearby-tenerife.json á Pages. Staðfesta að JSON-skrá og útgáfumerktar JS-slóðir skili réttum skrám. Engin Edge-, lykla- eða gagnagrunnsvinna. Afturköllun með endurbirtingu fyrri staðfestu Pages-útgáfu með fyrri skriftum og án nýju JSON-skrárinnar. Vistunum ekki eytt. Engin sameining eða birting framkvæmd.

## PR #53 · endanlegt birtingarmat framenda · 75a68a3

Tilbúið til birtingarsamþykkis fyrir Pages. Engin önnur staðfest hindrun í þeim hluta. Ekkert sameinað eða birt. Þessi skráning uppfærir fyrri uppsetningarlista. P4/H1 í Edge bíða sérstakrar raunstaðfestingar og samþykkis. Ekki dreifa Edge með Pages.

- tools/market_groups.py merkir reiknuð svæði með area. Endurbygging úr fyrirliggjandi skrám með python -B tools/tenerife.py /tmp breytti aðeins merkingu þriggja raða af 6.521 í nearby-tenerife.json. nearby-discovery.js og nearby-favorites.js nota sameiginlega reglu. Nýjar vistanir fá referenceOnly. Eldri svæði þekkjast af skráðri tegund eða varðveittum svæðistexta, jafnvel með referenceOnly=false og án nets. Engar eldri vistanir endurskrifaðar. index.html sýnir Svæði á merki og tilgreinir í aðgengilegu heiti að miðpunktur sé ekki staðfestur inngangur.
- TENERIFE=areas python -Bu tests/nearby/favorites-browser.py stóðst. Öll þrjú svæðin, engir leiðsagnartenglar, kortamerki, stjörnur, endurhleðsla, enduropnun, heimildir og eldri vistanir við HTTP 429. TENERIFE=point sama skipun staðfesti rétt Google Maps áfangahnit Los Realejos í báðum sýnum. Prófin eru í tests/nearby/paris_search.py og nota Chromium, einangrað safn og kortahermi. Engin ytri leiðsögn ræst. python -Bu tests/nearby/municipal-browser.py --outdoors staðfesti óbreytta tilvísunarpunkta í Brest og Luzern. node --check á báðum breyttum JS-skrám og git diff --check stóðust.
- Endurnýtt úr yfirferð fd3195e · 79 Parísarmarkaðir, 182 vikudaga- og tímapör staðfest eftir auðkenni. 69 spjöld héldu réttum tímum við hermt brottfall viðburðakalls. Söluflokkar Tenerife frá 2018 og 2023 áfram merktir með aldri og óvissu. Núverandi vörur, lýsingar og opnunartímar áfram óstaðfest. Engin ný veiturannsókn, Geoapify-greining eða raun-iPhone-prófun.

Uppsetning eftir samþykki · Birta index.html, nearby-discovery.js, nearby-favorites.js, nearby-reviewed.js, nearby-tenerife.json?v=3 og nearby-paris.json?v=1 saman á Pages. Staðfesta útgáfumerktar slóðir og bera skrárnar saman við samþykkt Git-innihald. Engin breyting á Edge, SQL, lyklum eða raunferðum. Afturköllun · Endurheimta fyrri Pages-virkni b314d98. Halda ODbL-útdrætti aðgengilegum og varðveita vistanir. Fyrir afturköllun með vistunum úr #53 þarf að tryggja svæðisvörn og heimildamerkingar í safni þar sem b314d98 þekkir ekki öll eldri svæðismerki eða Parísarveituna. Ekki endurbirta óvarða fd3195e.

## Notandastaðfesting 29.12.2026 · raun-iPhone · Pages cbb7f4e (PR #53, a4e18f8)

Notandi staðfesti leit í Helsinki og París, stjörnuvistun og „Sýna á korti“. Framendi PR #53 var óbreyttur í 75e4474 (#54). Samkvæmt PR #55 hefur nearby-supplement v17 verið sett upp. Ekki staðfest sérstaklega hvaða svari síminn tók við. Staðfestingin nær til þessara aðgerða í birtri útgáfu. Prófið var ekki endurtekið. Hún staðfestir hvorki nýja tvítekningalagfæringu né lifandi P4/H1-viðburðatengingar.

## París · tvö staðfest pör · 0fa4d99 · óbirt

Grunnur 75e4474 (#54), sami framendi og cbb7f4e (#53). Fjórar skjámyndir notanda bárust eftir fyrstu yfirferð. Heiti beggja para stemma við frumgögn. Auðkenni sjást ekki á myndunum og voru sannreynd sérstaklega í skrám.

- Blómamarkaður · [OSM way 152843972](https://www.openstreetmap.org/way/152843972), Q3289836 í eldri nearby-generated.json, og [Paris Data 73](https://opendata.paris.fr/explore/dataset/marches-decouverts/table/?refine.id_marche=73) í nearby-paris.json. Sama sérheiti, um 5,6 m milli punkta. Staðfesting bundin við bæði heimildarauðkenni, heitin og hvorn punkt. Árstíðabundin tímabil útilokuð. Haldið í myndauðkenni og lýsingarleið, vikutíma og heimildir beggja.
- [Franska færslan 127485](https://www.paris.fr/evenements/venez-visiter-le-village-de-noel-sur-le-parvis-de-l-hotel-de-ville-127485) tengir beint á [ensku færsluna 128772](https://www.paris.fr/evenements/come-visit-the-christmas-village-on-the-plaza-in-front-of-city-hall-128772) með „Read in english“. Paris Data que-faire-a-paris- gaf tvö ólík event_id, 95118 og 96374. Lýsing, Parvis de l’Hôtel de Ville, hnit 48.8566869911185, 2.35157188126248 og öll 31 tímabil 04.12.2026–03.01.2027 staðfesta parið. Klukkustundir voru bornar saman í frumgögnum. Appið fær dagsetningar en ekki hráa tímabilið. Sameining bundin við viðurkenndu slóðirnar, hnit og sömu dagasöfn þessarar útgáfu. Engin almenn tungumála- eða nálægðarsameining.
- Breytt index.html og nearby-{reviewed,discovery,favorites}.js. Eldri vistanir eru sameinaðar í birtingu án sjálfvirkra skrifa. Þegar notandi tekur stjörnu af sameinuðu pari eru báðir eldri lyklar fjarlægðir með aðskildum köllum. Ef seinna kall bregst er ófjarlægða vistunin sýnd áfram með villuboðum.
- PARIS=pairs python -Bu tests/nearby/favorites-browser.py stóðst með tests/nearby/paris_pairs.py. Einangrað Chromium-próf, endurspiluð auðkenni og hnit, hermdar dagsetningar, myndaviðmót og geymsla. Eitt spjald og einn punktur á par, báðar heimildir, tímar, lýsing, Q3289836 til myndalesara, stjarna, enduropnun, fjórar eldri vistanir í tveimur spjöldum, fjarlæging og aðskilnaður við aðra daga, hnit eða auðkenni. Engin staðfesting á lifandi myndasókn. PARIS=search sama skipun stóðst fyrir fyrri Parísarflæðið. node --check fyrir þrjár breyttar JS-skrár og git diff --check stóðust. Engin Edge-breyting, breyting á raunferðagögnum, sameining eða birting.

### PR #56 · samanburður við fjórar skjámyndir af raun-iPhone fyrir lagfæringu

- Blómamarkaður í 240 og 245 m fjarlægð frá leitarmiðju. OpenStreetMap og Parísarborg gefa bæði 08:00–19:30 alla daga. Mynd með merkingunni zoetnet, CC BY 2.0, og enskur Wikipedia-útdráttur sjást á fyrra spjaldi. Á því síðara sjást vikudagar og Place Louis Lépine et Quai de la Corse.
- Bæði heiti jólaþorpsins sjást við 417 m. Enska spjaldið sýnir 31.12.2026. Franska spjaldið er lokað. Samsvörun tímabila byggist á frumgögnunum.
- PARIS=pairs python -Bu tests/nearby/favorites-browser.py stóðst með auknu prófi í tests/nearby/paris_pairs.py. Sömu tímar úr báðum heimildum og 31.12.2026 prófuð í leit og eftir stjörnu og enduropnun. Eitt spjald á par með báðum heimildum. Einangrað Chromium-próf sannreynir myndauðkenni og hermda lýsingu. Engin ný staðfesting lifandi myndar eða Wikipedia-texta eftir breytingu. Skjámyndirnar sýna upphaflegu tvítekninguna.
