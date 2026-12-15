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
