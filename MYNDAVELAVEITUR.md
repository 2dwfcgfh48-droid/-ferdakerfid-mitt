## Innfellingar eftir PR #29 · til yfirferðar

TfL: „Skoða kyrrmynd“ opnar JPEG fyrir sama stöðvarauðkenni og heimildin, líka úr Geymt til seinna. „Kyrrmynd hjá TfL ↗“ og skyldumerking haldast aðgengileg. USGS: „24 klst. tímaruna · V2cam“ opnar GIF úr yfirfarinni Kīlauea-svæðisfærslu við val. Upplýsingar um Hawaiian Volcano Observatory og Public Domain eru undir ⓘ. [TfL-skilmálar](https://tfl.gov.uk/corporate/terms-and-conditions/transport-data-service) · [USGS-heimild tímarununnar](https://www.usgs.gov/media/images/last-24-hours-v2cam).

| Veita | Staðfest og næsti ólokni verkpunktur |
|---|---|
| TfL / USGS | Chromium á GitHub-hýstum Linux opnaði Charing Cross 00001.07550 (352 × 288) og V2cam.gif (1920 × 1080) í appglugga með gerviferð. HTTP 200, Stækka/Minnka, snúningur, myndhlutföll, X og fókus staðfest. Þessir tveir hlutar stóðust þótt heildarkeyrslan merkti aðra miðla óstaðfesta. [Keyrsla](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/50691531999). Nýju myndirnar bíða raun-iPhone. |
| USGS-kyrrmynd / YouTube | V2cam M.jpg náði ekki að hlaðast á 40 sekúndum. YouTube V1cam skilaði 200 fyrir oEmbed og ramma, en prófið gat ekki ræst spilun. Áfram ytri opnun hjá veitu. Hvorki framvinda né LIVE staðfest. [Eftirpróf](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/50691671755). |
| SkylineWebcams | Share → Embed fyrir Los Cristianos gaf opinberan kóða fyrir tengda forskoðunarmynd (embed.skylinewebcams.com/img/340.jpg). Næst þarf að staðfesta myndina með áskildum tengli í appglugga. Kóðinn býður hvorki myndbandsspilara né almenna leit. [Skráð deilingarsvar](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/50691671734). |
| feratel / ZenitMap | feratel býður [gjaldfrjálsa samstarfsleið](https://www.feratel.com/feratel-online-partner); aðild og úthlutaðan kóða vantar. Fyrir ZenitMap vantar heimild frumveitu og leyfilegt leitarviðmót. Bardolino-tenglar haldast. |
| LiveCamCroatia / EarthCam | Heimild til endurbirtingar Bol-myndar eða innfellingar EarthCam Network liggur ekki fyrir. Fyrri ytri tenglar haldast. |
| OSM / OpenWebcamDB | OSM hefur áfram handvirka ytri leit. Fyrir sjálfvirka leit vantar heimilaðan endapunkt eða yfirfarinn útdrátt. Fyrir OpenWebcamDB vantar lykil, staðfest 0 kr. kostnaðarþak og heimild fyrir varanlegu safni. |

Afturköllun eftir hugsanlega samþykkta birtingu: afturkalla framendabreytinguna í sérstöku PR. Framendi frá 184c29f er síðasta birta viðmið þessarar lotu. Edge v9, geymdar færslur og gagnagrunnur þurfa enga breytingu.

## Endanlegt birtingarmat PR #29

**Tilbúið til birtingar að fengnu sérstöku samþykki.** TfL-leitin sýnir nálægar stöðvar á London-svæðinu. „Kyrrmynd hjá TfL ↗“ opnar myndina utan apps úr niðurstöðu eða úr Geymt til seinna. TfL-merkingin er áfram sýnileg einu sinni í virkri sýn. USGS og YouTube hafa eingöngu ytri tengla.

Dot staðfesti áður 329 stöðvar í raunleit, 25 niðurstöður eftir vinnslu og HTTP 200 fyrir 352 × 288 JPEG frá Charing Cross. [Raunsönnun Dot](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/pull/29#issuecomment-7891333994). Nýja Chromium-prófið virkjar ytri tengilinn úr leit og safni með stýrðri staðbundinni svörun í nýjum flipa. Það sannreynir rétta slóð, skyldumerkingu, fjarveru innfellds spilara og að engin mynd sé sótt sjálfkrafa. Engin ný sókn til veitna.

Ólokin sérverk: staðfesta raun-JPEG í appglugga áður en TfL-innfelling verður tekin upp; staðfesta heimila og virka afhendingu USGS-kyrrmyndar/GIF og raunspilun YouTube áður en slíkir hnappar eru virkjaðir. LIVE er óstaðfest. Eldri biðskilyrði um innfellda spilara eiga ekki við þennan ytri tenglapakka. Aðrar veitur halda fyrri stöðu.

Við samþykkta birtingu: Edge fyrst með núverandi JWT og kvótatakmörkum, síðan Pages. Afturköllun: endurútgefa framenda frá 03e9b05 og síðan fyrri útgáfu nearby-supplement. Engin gagnagrunnaðgerð.

# Myndavélar í Uppgötva

## Birtur áfangi

PR #20 var sameinað við 874ae5c. Skráartré samrunans 01e5d1614ed4ee134661d07fc29f4a0ef56cebf9 er eins og yfirfarna tréð. Pages byggði sama commit. Edge v7 er þegar uppsett. Dot staðfesti 12 nýsóttar vélar í einni innskráðri Rómarleit. Prófferð og prófnotandi bíða hreinsunar. PR #19 er sjálfstætt.

Afturköllun eftir samþykki: gera afturköllunar-PR með git revert -m 1 á samrunann 01e5d161. Staðfesta Pages-byggingu og endursetja síðan nearby-supplement úr a168660 með JWT-vörn ef afturkalla þarf Edge líka. Engri ferð, greiðslu, töflu eða leynistillingu þarf að eyða.

## Óbirt fjölveitudrög

| Veita | Umfang og staða |
|---|---|
| Windy Free | Staðsetningarleit áfram, allt að 50 vélar. Kyrrmynd, dagstímaruna og skráður LIVE-spilari aðgreind. Dagstímarunu má opna inni í spjaldi þegar API skilar viðurkenndri innfellingarslóð án tímabundinna breyta. Ytri tengill helst við. Spilari hleðst við val. Raunspilun nýju innfellingarinnar bíður. |
| SkylineWebcams | Ytri myndavélasíður Los Cristianos og Fañabé valdar eftir fjarlægð. Eldri iPhone-staðfesting á við Los Cristianos. Engin ný LIVE-staðfesting eða almenn leit hjá Skyline. |
| ZenitMap / feratel | Bardolino–Porto vísar á sérsíðu feratel og sérstaka fjögurra véla síðu ZenitMap. Eldri notandastaðfesting nær til ytri opnunar. Engin heimild fundin til almennrar sjálfvirkrar leitar eða innfellingar. |
| Staðbundnar vélar | Bol · Luka á LiveCamCroatia. Zlatni Rat hafði áður gefið miðlavillu. Trieste-sérslóðin fannst; staðsetning myndavélarinnar bíður staðfestingar. |
| Fintraffic / Digitraffic | Ný almenn staðsetningarleit í Finnlandi. Edge les opinbera skrá, síar eftir hnitum, fjarlægð og virku myndhorni og skilar allt að 25 stöðvum. Stöðvarauðkenni og heimild haldast við vistun. Kyrrmynd opnast hjá Fintraffic. Prófað með hermdum stöðvum samkvæmt DTO veitunnar; vinnunet svaraði 403 við raunbeiðni. |
| EarthCam | Búdapest-sérsíða fannst í frumafhendingu en þar eru nákvæm hnit sögð óstaðfest. Innfelling EarthCam Network þarfnast leyfis. Engin staðfest gjaldfrjáls almenn staðaleit í þessu flæði. |
| OSM / Overpass | Opinberu sameiginlegu Overpass-þjónarnir ráðleggja gegn notkun sem bakenda apps. Yfirfarinn útdráttur eða heimilaður endapunktur bíður. Skráð vél á korti sannar ekki útsendingu. |
| YouTube | Opinber innfelling er til fyrir viðurkennd myndskeið. Engin staðfest samsvörun rásar, hnitastaðar og réttinda fyrir nýju færslurnar. |
| OpenWebcamDB | Möguleg viðbót með ókeypis aðgangi og tilvísunarskyldu. Aðgangur, heimild til varanlegrar vistunar og hörð kostnaðarmörk bíða staðfestingar. |

Yfirfarnar slóðir og hnit koma úr HUG-03/04 V13 innbyggðri myndavélaprófun og V13 Bein opnun (14.–15. nóvember). Skráin nearby-cameras.json tekur einnig til Fañabé og Bol. Tvær vélar með svipað útsýni haldast aðskildar nema sameiginleg heimild auðkenni sömu vél. Sömu heimild er sleppt við sameiningu. Windy og Fintraffic deila fyrirliggjandi heildarkvóta Edge. Tómt svar, bilun og kvótatakmörkun berast í núverandi stöðuflæði. Almenn leit yfir heiminn treystir áfram á Windy.

- [Windy API og opinber embed-svið](https://api.windy.com/webcams/version-transfer)
- [Fintraffic Road Traffic](https://www.digitraffic.fi/en/road-traffic/) og [frumkóði API](https://github.com/tmfg/digitraffic-road)
- [EarthCam FAQ](https://www.earthcam.com/faq.php) og [Búdapest](https://www.earthcam.com/cams/hungary/budapest/)
- [Overpass notkun](https://dev.overpass-api.de/overpass-doc/en/preface/commons.html)
- [Trieste · Piazza Unità](https://www.skylinewebcams.com/en/webcam/italia/friuli-venezia-giulia/trieste/piazza-unita-italia.html)
- [OpenWebcamDB aðgangur og skilmálar](https://openwebcamdb.com/api)

Óbirt afturköllun: loka drögum. Ef þessi áfangi verður síðar birtur má afturkalla framendabreytingar og endursetja Edge úr 874ae5c með JWT. Vistaðar heimildir haldast í safninu.

## Lokayfirferð spilarans og afmarkað iPhone-próf

Dot staðfesti við e1f39e4 framvindu 00:59 → 03:31 og myndbreytingu í innfelldri Rómarvél í Chromium. Fintraffic skilaði fjórum stöðvum innan 5 km í Helsinki og bæði stöðvarheimild og 1280×720 kyrrmynd opnuðust. Þessar tvær prófanir standa. Nýtt einangrað útlitspróf mældi 276,8 × 155,7 við 320 px, 349,8 × 196,8 við 393 px og 980,8 × 551,7 við 1024 px. Opnun, lokun, lyklaborðsfókus, ytri heimild og höfundarmerking stóðust. Raunspilun á iPhone bíður.

Á Mac með þessa PR-grein og Python 3, á sama trausta Wi-Fi og iPhone: keyra úr verkefnismöppunni `python3 tests/nearby/device-server.py --lan --port 8779`. Nota IP-tölu sem þjónninn prentar og opna `http://<IP>:8779/windy/` í Safari. Þjónninn afgreiðir prófskrár; engin innskráning. Stöðva með Ctrl-C.

1. Velja Uppgötva nágrennið → Vefmyndavélar → Róm · Windy-próf → Spila 24 klst. tímarunu.
2. Fylgjast með tímamerki og myndbreytingu. Snerta spilunarstýringu einu sinni. Athuga hvort Safari haldist á staðarnetsslóðinni; ef nýr flipi opnast, skrá hvaða stýring var snert.
3. Velja Loka spilara. Staðfesta að sama spjald sé opið og Opna hjá Windy sé áfram í boði.

Endurtakanlegt stærðarpróf með þjóninn á localhost: `python tests/nearby/windy-layout.py http://127.0.0.1:8779/windy/`. Prófið lokar á ytri myndstraum.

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

## Næsta veitulota — heimildir undir i (19-12-2026)
UI-HEIMILDIR-I-01 — ÓLOKIÐ: ÚTFÆRA MEÐ NÆSTU VEITULOTU
Samþykkt almenna reglan er í GILDANDI-AKVARDANIR.txt og vísað til hennar í AGENTS.md / CODEX-VERKEFNI.md.
Í sömu lotu og næstu veitur eru teknar inn skal laga heimilda-/leyfisbirtingu Windy í niðurstöðulista og myndavélaglugga, bæði venjulegri og stækkaðri sýn. Nýjar veitur skulu fylgja reglunni frá upphafi. Ekki biðja Kristján um sérstaka framsetningarbeiðni fyrir hverja veitu.
Yfirfara sambærilegar birtingar, færa leyfilegar bakgrunnsupplýsingar í sameiginlegan i-glugga og varðveita allar skyldumerkingar samkvæmt sannreyndum skilmálum. Skrá nákvæma ástæðu ef merking þarf að haldast sýnileg. Fyrst kanna skilmála; engin ákvörðun tekin hér um að Windy-textinn megi hverfa allur.
Varðveita „24 klst. tímaruna“, Fleiri valkostir, Stækka/Minnka, X, myndhlutföll, stjörnur og kort. Prófa aðeins breytt upplýsinga-/gluggaflæði og tengda varðveislu; ekki endurtaka óbreytt Windy-tengipróf eða krefjast endurtekningar eldri notandaprófa.
Staða nú: reglan skráð; enginn keyrslukóði breyttur og ekkert nýtt apppróf keyrt. Útfærsla og birting bíða næstu veitulotu og viðeigandi birtingarsamþykkis.
## Myndavélar og UI-HEIMILDIR-I-01

Grunnur 40be66d, Pages #341. Kristján staðfesti Stækka á raun-iPhone bæði lóðrétt og lárétt á útgáfu PR #24. Þessi lota innleiðir myndavélahluta heimildareglunnar úr PR #25. Fintraffic-kyrrmynd fær sama X-glugga og Windy, með Stækka/Minnka, bæði í Uppgötva og safni. Myndin opnast við val, óskorin með upprunalegum hlutföllum. Heimild, leyfi og ytri opnun eru aðgengileg. ⓘ opnar lokanlegar upplýsingar með fókus og a.m.k. 44 px snertisvæði.

| Veita | Staða í drögum |
|---|---|
| Windy | Sjálfvirk leit og fyrri spilun. ⓘ fyrir skýringu og skilmála í lista, safni og glugga. Veituheiti og báðir tenglar sjást áfram samkvæmt Courtesy-kaflanum í https://api.windy.com/webcams/terms. |
| Fintraffic | Sjálfvirk finnsk stöðvaleit. Kyrrmynd birtist inni í glugganum; Fintraffic og tengill í CC BY 4.0 fylgja myndinni. Fyrra Helsinki-próf Dot stendur. https://www.digitraffic.fi/en/terms-of-service/ |
| SkylineWebcams | Yfirfarnir ytri tenglar á Los Cristianos og Fañabé; nú líka svæðistengill á Piazza Unità við Trieste. Engin ályktun um nákvæman myndavélapunkt. Lifandi innfelling aðeins fyrir eiganda; kyrrmynd krefst óbreytts Share → Embed kóða. Slíkur kóði fyrir þessar vélar liggur ekki fyrir. https://www.skylinewebcams.com/en/support/faq.html |
| ZenitMap og feratel | Yfirfarinn Bardolino-svæðislisti og Porto-sérsíða. Ytri tenglar, fyrri iPhone-staðfesting varðveitt. Opin leit og heimild til ókeypis innfellingar óstaðfest. |
| LiveCamCroatia | Yfirfarin Bol-hafnarsíða. Skriflegt leyfi til notkunar myndar/straums í ferðaforritinu liggur ekki fyrir. https://www.livecamcroatia.com/en/page/terms-of-use-the-legal-stuff |
| EarthCam | Yfirfarin Búdapest-síða opnast við leit á svæðinu. Enginn ágiskaður kortapunktur. Innfelling krefst sérstaks leyfis. https://www.earthcam.com/faq.php |
| Opinberar heimildir / YouTube | Við Kīlauea-leit birtist opinbert USGS-yfirlit og varanlegur V2cam-tengill USGS á YouTube. Tilvísun er miðuð við fjallið. Aðgengi núverandi útsendingar og innfellingarauðkenni óstaðfest. https://www.usgs.gov/volcanoes/kilauea/summit-webcams |
| OSM | Notandi getur opnað Overpass Turbo með staðbundinni fyrirspurn fyrir að hámarki 50 myndavélahnúta með contact:webcam. Ytri leit, handvirk keyrsla. Engin sjálfvirk álagsaukning á opinbera bakendann eða fullyrðing um spilun. https://wiki.openstreetmap.org/wiki/Key:contact:webcam |
| OpenWebcamDB | Rannsóknarveita. Lykil þarf, ókeypis aðgangur krefst sýnilegrar merkingar og heimilar mest klukkustundar skyndiminni. Heimild fyrir varanlegu sameiginlegu safni og öruggt kostnaðarþak bíða. https://openwebcamdb.com/api |

Endurprófanlegar skipanir: python tests/nearby/windy-browser.py; python tests/nearby/device-server.py --port 8787 og í annarri skel python tests/nearby/windy-layout.py http://127.0.0.1:8787/windy/. Einangruð Chromium-próf stóðust: upplýsingar, lokun/fókus, Fintraffic-mynd í leit og eftir vistun í safni, stækkun og snúningur, þrír svæðistenglar án vélarpinna, og fyrri Windy-gluggi. Nýju viðmótin bíða raun-iPhone. Aðrar upplýsingabirtingar í sex flokkunum og óstaðfestar veitur eru áfram skráð verk. Enginn lykill, nýr reikningur, framleiðslugrunnur eða birting kom við sögu. Afturköllun fyrir birtingu: loka drögum. Eftir samþykkta birtingu má afturkalla framendabreytinguna án gagnaflutnings.

## Framhaldsdrög eftir PR #28 · 20. desember 2026

Kristján sagði að birt PR #28 virtist virka hjá sér. Tæki, skoðaðar veitur og einstakar aðgerðir voru ekki tilgreind í þeirri staðfestingu. Fyrri staðfestingar á Windy, Fintraffic, Los Cristianos og Bardolino halda upphaflegu umfangi sínu.

| Veita | Aðgangur í þessum áfanga | Eftirstöðvar og heimild |
|---|---|---|
| TfL JamCam | Sjálfvirk hnitaleit um Edge á London-svæðinu. Tekur við tiltækum stöðvum úr Place-svari, síar fjarlægð og tvítekningar, notar stöðvarauðkenni og fasta kyrrmynd. Kort, safn, ytri síða og mynd í sameiginlegum glugga. Skyldumerking einu sinni í virkri sýn. | Opinbert dæmi við Trafalgar Square var lesið og viðeigandi reitir endurspilaðir með gerviferð. Bein ný beiðni úr skel fór ekki út um vinnunetið. Raunsvar við rúnnaðri Edge-miðju/radíus og myndafhending í appi bíða. [Opin gögn](https://tfl.gov.uk/info-for/open-data-users/our-open-data) · [skilmálar](https://tfl.gov.uk/corporate/terms-and-conditions/transport-data-service). |
| USGS, opinber staðbundin veita | Yfirfarin svæðistenging við Kīlauea: kyrrmynd V2cam og 24 klst. GIF í sameiginlegum glugga. Engin ágiskuð staðsetning myndavélar. Ef myndin fæst ekki helst ytri opnun. | Heimildasíðurnar tilgreina Public Domain og vísa beint á báðar skrár. Myndabæti voru hermd. Skráð [HVO-leitarviðmót](https://volcanoes.usgs.gov/vsc/api/hvoWebcamsApi/) var óaðgengilegt úr vinnuneti; almennt kort HVO-véla bíður staðfests svars og staðsetninga. [Kyrrmynd](https://www.usgs.gov/media/webcams/v2cam-kilauea-volcano-hawaii-east-halemaumau-crater) · [tímaruna](https://www.usgs.gov/media/images/last-24-hours-v2cam). |
| YouTube | Yfirfarinn V1cam-videotengill frá [USGS](https://www.usgs.gov/volcanoes/kilauea/summit-webcams). Við notandaval þarf gilt YouTube-oEmbed svar áður en opinberi innfelldi spilarinn hleðst. Ytri opnun er alltaf tiltæk. V2cam-varanlegi tengillinn opnast áfram utan apps. | Staðfest LIVE-staða, almenn staðsetningarleit og raunspilun V1cam bíða; vísað er til vélar en engri virkri útsendingu lofað. Eldri myndskeið geta horfið eða innfelling verið bönnuð. Hermipróf tók til leyfðs svars og höfnunar. [Spilaraviðmót](https://developers.google.com/youtube/player_parameters). |
| SkylineWebcams | Yfirfarnir ytri tenglar á Los Cristianos, Fañabé og Trieste. | [FAQ](https://www.skylinewebcams.com/en/support/faq.html) heimilar kyrrmynd með þeirra Share → Embed-kóða og ytri lifandi spilara fyrir eiganda. Enginn útgefinn kóðabútur fyrir þessar vélar fékkst í aðgengilegri síðu eða eldri afhendingu. |
| ZenitMap | [Bardolino-listi](https://zenitmap.com/en/webcams/it/bardolino/) sem ytri opnun. | Safnar m.a. feratel og Windy. Engin staðfest sjálfstæð heimild til að dreifa myndunum eða gjaldfrjálst opinbert hnitaviðmót til endurnotkunar. |
| feratel | [Bardolino–Porto](https://www.feratel.com/en/webcams/italy/veneto/bardolino-porto) utan apps. | Gjaldfrjáls MediaPlayer krefst aðildar sem online partner og innfellingarkóða. Hvorugt liggur fyrir. [Skilyrði feratel](https://www.feratel.com/en/faq). |
| LiveCamCroatia | Yfirfarin Bol–Luka hafnarsíða. | Heimild til að endurbirta í appinu liggur ekki fyrir. Engin staðfest opin sjálfvirk leit fyrir þriðja aðila. [Skilmálar](https://www.livecamcroatia.com/en/page/terms-of-use-the-legal-stuff). |
| EarthCam | Ytri Búdapest-síða við leit á svæðinu. | Veitan vísar appinnfellingu í leyfissamning. [FAQ](https://www.earthcam.com/faq.php). |
| OpenWebcamDB | Rannsókn. Hnitakassi í API staðfestur; engin virk veitusókn. | Free krefst lykils og sýnilegs tengils, mest 5 beiðnir á mínútu og 25 á dag, skyndiminni í allt að klukkustund. Varanleg vistun veitumetadata og fjölveitunotkun þurfa skýringu m.t.t. skilmála um endurdreifingu og samkeppnissöfn. Enginn reikningur stofnaður. [API og reglur](https://openwebcamdb.com/api/docs) · [mörk](https://openwebcamdb.com/api). |
| OSM/Overpass | Ytri staðbundin fyrirspurn sem notandi keyrir í Overpass Turbo. | Opinberir þjónar eru sameiginleg auðlind og rekstraraðili tilgreinir almennan appbakenda sem óæskilega notkun. Skráður tengill veitir heldur ekki myndréttindi. Sjálfvirk þjónusta bíður viðeigandi 0 kr. gagnaleiðar. [Notkunarleiðbeiningar](https://dev.overpass-api.de/overpass-doc/en/preface/commons.html). |

Fyrir birtingarákvörðun: í netumhverfi sem nær til veitu, prófa nákvæma opinbera beiðni án lykils: `curl --fail --max-time 12 'https://api.tfl.gov.uk/Place?type=JamCam&lat=51.51&lon=-0.13&radius=6000'`. Staðfesta gilt places-svar, tiltæka stöð og JPEG frá sömu stöð. Prófa USGS-mynd og GIF og YouTube-oEmbed í óbirtri einangraðri sýn; engar raunferðir þarf. Engin upptaka, myndbandsgeymsla eða ný áskrift. Ný Edge-útgáfa þarf sérstakt birtingarsamþykki og núverandi JWT, skyndiminni og beiðnamörk. Afturköllun: endurheimta framendapakka #28 og fyrra Edge-fall; halda skráðum ferðagögnum og vistuðum heimildartenglum.

### Lokapakki PR #29 — kemur í stað fyrra birtingarmats við fd65ae5
Virk ný samþætting er TfL JamCam: hnitaleit á London-svæðinu, kyrrmynd, kort og safn. USGS V2cam og YouTube V1cam/V2cam hafa eingöngu merkta ytri tengla. Sjálfvirkar miðlabeiðnir, oEmbed og innfelldir spilarahnappar fyrir þessar veitur hafa verið fjarlægðir. Aðrar óloknar veitur halda stöðu í töflunni að ofan.

[Raunpróf Dot](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/pull/29#issuecomment-7891333994) á fyrri útgáfu sama TfL-bakenda: HTTP 200, 329 stöðvar, 25 niðurstöður. Charing Cross Rd/Cranbourne St (00001.07550) skilaði afkóðanlegri JPEG, 352 × 288, HTTP 200. Þessi leit var ekki endurtekin. Dot fékk 403 fyrir báða USGS-miðla. YouTube-oEmbed svaraði 200 en spilun og LIVE-staða voru óstaðfest.

Í einangruðum Chromium-vafra var ein raunmyndabeiðni leyfð eftir val á TfL-spjaldi þessarar stöðvar; hún stöðvaðist með net::ERR_TUNNEL_CONNECTION_FAILED. Engin ný veitusókn var reynd. Birting raun-JPEG í sjálfum appglugganum bíður enn. Nákvæmt afmarkað próf fyrir aðgengilegt net er `python tests/nearby/tfl-browser.py --live-image`; það notar tilbúna ferð og hleður enga London-stöðvaskrá. Án rofans notar sama próf aðeins stýrð svör.

Birtingarmat: lokapakkinn tilbúinn í yfirferð. Bíða með birtingu þar til eina raunmyndin afkóðast í appglugganum á aðgengilegu neti. USGS/YouTube-spilun er ekki birtingarskilyrði þessa ytri tenglaflæðis. Ef sérstakt samþykki fæst þarf fyrst að uppfæra nearby-supplement með núverandi JWT og kvótatakmörkum, síðan Pages. Afturköllun eftir hugsanlega birtingu: endurútgefa framenda #28, síðan fyrri Edge-pakka frá sama grunni 03e9b05. Engin gagnagrunnsbreyting eða hreinsun vistaðra færslna.

### Eftir PR #33 — sameiginleg spjöld og prófaðar forskoðanir

Kristján staðfesti að nýju spjöldin virkuðu á iPhone eftir #33 og sá enn stærðarmun á hnöppum. Eldri iPhone-staðfestingar fyrir Windy, TfL og USGS og fyrri Fintraffic-staðfesting standa. Nýja útlitið hefur verið mælt í Chromium.

| Veita | Staða í þessum pakka og næsta skilyrði |
|---|---|
| SkylineWebcams | Þrjár yfirfarnar, tengdar kyrrmyndir úr opinberu Share/Embed fyrir Los Cristianos, Fañabé og Trieste. Vefsíða veitunnar opnast frá myndinni. Raun-JPEG 450 × 264 afkóðaðist fyrir allar þrjár í glugga. Engin sjálfvirk Skyline-leit eða innfellt myndband. [Raunpróf](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/50876460735). |
| YouTube | Opinber V1cam-tenging áfram ytri. Í prófi á opinbera IFrame-spilaranum kom villa 150 eftir spilunartilraun og spilunartími hélst 0. V2-styttislóð fékk 403 í annarri athugun. Til innfellingar þarf stöðugt, opinbert myndbandsauðkenni með heimilli innfellingu og staðfesta spilun. [Spilarapróf](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/50846543451). |
| OSM / Overpass | Einn afmarkaður Geofabrik-útdráttur gaf HTTPS-tengil fyrir Pfälzerhütte. Appið sýnir yfirfarið skálasvæði við leit í radíus og landi, með nafngreindri leiðsögn og OSM-heimild. Ytri Overpass-leit helst tiltæk. Til að gera þetta almennt þarf gagnaleið sem heimilar appálagið og yfirferð miðlaréttinda fyrir hverja heimild. Afmörkuð svissnesk fyrirspurn fékk 406. [Útdráttur og V2-athugun](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/50876648595). |
| ZenitMap | Staðfest ytri opnun Bardolino–Porto stendur. Fyrir almenna leit og innfellingu vantar leyfða gagnaleið og rétt frá viðkomandi myndavélaeiganda. |
| feratel | Ytri tengill stendur. Eigandi þarf að sækja um gjaldfrjálst Online-Partner samþykki fyrir lénið og fá tilskilinn kóðabút. [Umsókn](https://www.feratel.com/feratel-online-partner). |
| LiveCamCroatia | Bol–Luka stendur sem ytri tengill. Fyrir innfellingu þarf skriflega heimild og viðurkennda innfellingarslóð. [Skilmálar](https://www.livecamcroatia.com/en/page/terms-of-use-the-legal-stuff). |
| EarthCam | Búdapest stendur sem ytri tengill. Vantar staðfest app-/lénaleyfi, 0 kr. kjör og samþykktan kóða eða gagnaleit. [FAQ](https://www.earthcam.com/faq.php). |
| OpenWebcamDB | Fyrir reikningsstofnun þarf skýrt leyfi fyrir fjölveituappi og varanlegri vistun auðkennis/heimildarsíðu í sameiginlegu safni. Free krefst lykils, sýnilegrar heimildar, mest 25 beiðna á dag og 5 á mínútu og allt að klukkustundar skyndiminnis. Myndréttindi þarf einnig að staðfesta. [API-reglur](https://openwebcamdb.com/api/docs). |

Afturköllun eftir hugsanlega birtingu: endurútgefa framendann frá b67f243. Engin Edge-, geymslusniðs- eða gagnagrunnsbreyting fylgir. Vistaðar færslur halda upprunaslóð og heiti.

**Foto-Webcam.eu, Pfälzerhütte.** Innfelldur myndaskoðari frá veitunni opnast að beiðni með eigin myndmerkingum og stýringum. Úr leit og safni má velja ytri opnun. Raunvafri á GitHub afkóðaði mynd úr slóð skálans, að minnsta kosti 320 mynddíla breiða, í sandkassaramma. Stýringar appsins og stærðarregla voru síðan prófaðar með stýrðu svari á báðum skjásniðum. Engin fullyrðing um beina útsendingu. [Heimilaður rammi og stærðarregla](https://www.foto-webcam.eu/webcam/iframe/?wc=pfaelzerhuette) · [raunpróf](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/52026187408).


## Skyline eftir #34

Kristján staðfesti á iPhone að Skyline-forskoðun, Stækka/Minnka og X virka. Snerting á spilunarpílunni opnar síðu veitunnar. Nákvæm prófdagsetning, útgáfunúmer og vél voru ekki tilgreind. Staðfestingin á við fyrri birtingu, fyrir textabreytinguna. Ekki endurtaka þessi próf.

**Takmörkun.** Samkvæmt [SkylineWebcams, Can I put a webcam on my website?](https://www.skylinewebcams.com/en/support/faq.html) má nota tengda mynd úr Share → Embed sem uppfærist á tveggja mínútna fresti. Aðeins eigandi vélar má birta lifandi myndband á annarri vefsíðu. Engin slík heimild liggur fyrir hér. Spilun fer því fram hjá Skyline. Myndin heldur skyldutengli sínum og textatengillinn „Forskoðun — opna lifandi mynd hjá Skyline ↗“ opnar sömu vél.


## Lokalota vefmyndavéla · PR #35

Þessi niðurstaða tekur við af eldri verkáætlunum hér að ofan. Eldri staðfestingar, prófslóðir og dagsetningar halda gildi sínu innan skráðs umfangs. Engar nýjar beiðnir til veitna. Enginn viðbótarrekstrarkostnaður.

| Veita | Birting og mörk |
|---|---|
| SkylineWebcams | **Lokið innan heimilla marka.** Los Cristianos, Fañabé og Trieste sýna tengda forskoðun. „Forskoðun — opna lifandi mynd hjá Skyline ↗“ og myndin opna sömu síðu. Lifandi innfelling er bundin við eiganda vélar. |
| Windy | Innfelld 24 klst. tímaruna þegar virk leit gefur viðurkennda innfellingarslóð án tímabundinna breyta. Í safni þarf samsvörun við sömu heimild úr virkri leit. Annars opnast Windy utan apps. LIVE er ytri valkostur þegar skráður. Engar spilaraslóðir vistaðar. Skyldumerking og báðir tenglar haldast sýnileg. |
| Fintraffic / Digitraffic | Innfelld kyrrmynd fyrir gilt myndhorn, ytri heimild og CC BY 4.0. |
| TfL JamCam | Innfelld kyrrmynd ef stöðvarauðkenni og slóð passa. Ytri opnun og skyldumerking TfL. |
| USGS / HVO | Innfelld 24 klst. V2cam-tímaruna við Kīlauea. Stök mynd opnast á síðu USGS vegna tímamarka M.jpg. Almenn HVO-leit bíður nothæfs svars og staðfestra hnita. |
| YouTube | Aðeins ytri V1cam- og V2cam-tenglar í Fleiri valkostir. Skráð villa 150 og 403. Engin staðfest spilun eða loforð um beina útsendingu. |
| Foto-Webcam.eu | Innfelldur myndaskoðari Pfälzerhütte með eigin merkingum og ytri opnun. |
| OSM / Overpass | Ytri leit að skráðum vélum. Staðarskráning og höfundamerking fylgja Pfälzerhütte. Almenn innbyggð leit bíður gagnaleiðar með viðeigandi afkastagetu og réttindum. |
| ZenitMap | Bardolino opnast utan apps. Almenna leit og innfellingu vantar gagnaleyfi og rétt frá eiganda. |
| feratel | Bardolino–Porto opnast utan apps. Innfelling bíður samþykkis fyrir lénið. |
| LiveCamCroatia | Bol–Luka opnast utan apps. Innfelling bíður skriflegs leyfis. Zlatni Rat er áfram óstaðfest. |
| EarthCam | Búdapest opnast utan apps. Innfelling bíður leyfis fyrir app og lén. |
| OpenWebcamDB | Óvirkt. Skilmálar fyrir fjölveituapp, vistun í sameiginlegu safni og myndréttindi þurfa að liggja fyrir áður en lykill kemur til greina. |

### Það sem eigandi appsins getur útvegað fyrir fleiri tengingar

Ekkert þarf fyrir þennan pakka. Fyrir viðbætur gilda 0 kr. kjör án sjálfvirkrar gjaldtöku.

- **feratel** — Online-Partner samþykki fyrir lénið og útgefinn kóði.
- **LiveCamCroatia og EarthCam** — skrifleg heimild fyrir app og lén og samþykkt slóð eða kóði frá hvorri veitu.
- **ZenitMap og víðari OSM-leit** — heimiluð gagnaleið fyrir álag appsins og réttindi fyrir valdar myndir.
- **OpenWebcamDB** — skrifleg staðfesting á ofangreindum réttindum, síðan Free-lykill í öruggri lykilgeymslu. Ekki setja lykil í GitHub.
- **YouTube** — opinbert, stöðugt myndbandsauðkenni sem heimilar innfellingu. Staðfesta þarf spilun áður en opnað er fyrir hana.

Engin reikningsstofnun, áskrift eða samskipti við veitur fylgja. USGS-svör og raunspilun eru tæknileg staðfestingaratriði.
