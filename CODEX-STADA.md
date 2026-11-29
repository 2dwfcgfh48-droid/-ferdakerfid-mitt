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
