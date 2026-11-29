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
