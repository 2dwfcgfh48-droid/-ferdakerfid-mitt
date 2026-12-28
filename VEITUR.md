# Uppgötva · veitur eftir flokkum

HUG-VEITUR-SAMEIGINLEGAR-01. Prófað merkir útfært og prófað í viðkomandi flokki í leit og safni í Chromium fyrir Brussel. Engin staðfesting notanda eða raunpróf á iPhone. Ólokið merkir óvirkt í appinu. Á ekki við merkir að engin viðeigandi gagnaleið fannst. Verkefnisnúmer vísa í VERKEFNALISTI.txt.

| Flokkur | UNESCO | Wikivoyage | Europeana | DATAtourisme |
|---|---|---|---|---|
| Áhugaverðir staðir | Prófað · Saga og menning, ICH001. WHC ólokið U1 | Prófað · See | Ólokið E1 · sögulegar staðarmyndir | Ólokið D1 · söfn og minjar |
| Viðburðir og markaðir | Prófað · hefðir, engin dagskrá | Prófað · Buy. Markaðsleit útfærð, jákvætt raunpróf ólokið W1 | Ólokið E2 · sögulegir markaðir | Ólokið D2 · markaðsdagar |
| Matur og drykkur | Ólokið U2 · engin staðfest matarhefð í úrtaki | Prófað · Eat og Drink | Ólokið E3 · matarmenning | Ólokið D3 · framleiðendur og veitingastaðir |
| Afþreying og útivist | Ólokið U3 · engin staðfest náttúrusvæði eða leið. Reiðlist í Vín sannar ekki aðgang | Prófað · Do | Ólokið E4 · landslagsmyndir | Ólokið D4 · leiðir og afþreying |
| Vefmyndavélar | Á ekki við | Á ekki við | Á ekki við | Á ekki við |
| Hagnýtt nálægt mér | Á ekki við | Prófað · Get around og Cope, almennur fróðleikur | Á ekki við | Ólokið D5 · þjónustustaðir |

Engin þessara fjögurra leiða staðfestir virkan myndstraum og sýningarrétt. Söguleg mynd eða ferðagrein staðfestir ekki núverandi þjónustu.

## Sameiginleg útfærsla og prófmörk

- nearby-culture.js velur eftir flokki, staðfestu Wikidata-auðkenni og landi þegar fróðleikur er opnaður. nearby-favorites.js endurnýtir birtingu með geymdum auðkennum. Engin sjálfvirk vistun. GPS án staðfests áfangastaðar dugir ekki.
- UNESCO · nearby-unesco.json inniheldur fimm handvaldar ICH001-færslur með heimild og CC BY-SA 4.0 undir ⓘ. Einn sameiginlegur staðbundinn lestur. Eldri P1435-tilvísanir í Wikidata eru aðskildar frá beinum WHC-innflutningi.
- Wikivoyage · raunlestur úr Action API með action=parse, prop=tocdata|properties|revid, formatversion=2. Prófað með tests/nearby/wikivoyage-index.py og fjórum vistuðum svörum utan safnsins. Staðfest voru borgarauðkenni og sjö kaflaakkeri í Brussel 5473714, Vín 5450282, Basel 5471619 og Valencia 5471250. Eingöngu tenglar á þessar útgáfur. Ný borg þarf yfirfarna landstengingu og kafla. Viðmótspróf fyrir aðrar borgir eru ólokin W2.
- Sérstök markaðsleit er valfrjáls eftir að annað efni þrýtur, óháð borgalistanum. Ekkert sjálfvirkt Wikivoyage-kall. Opinbert markaðsheiti, engin GPS-hnit. Hámark þrjár síður, tíu óskyndivistaðar tilraunir fyrir hvert uppsett Uppgötva-viðmót, sameiginlegt klukkustundarskyndiminni, tímamörk og bið við 429/503. Tíu er varúðarmörk appsins. Aðeins ein nákvæm buy/listing-færsla með staðfestu landi, heiti, auðkenni, hnitum og CC BY-SA 4.0. Raunsvar staðfesti leyfisslóð með /deed.en. Torvehallerne gaf tvær síður en enga gilda markaðsfærslu.
- tests/nearby/culture-browser.py prófar flokka hvern fyrir sig með raunskrá UNESCO, staðbundnum kaflatenglum og einangruðu borgarprófi. coverage.py --guide prófar að engin sjálfvirk sókn fari fram í leit eða safni. Hvorugt staðfestir lifandi markaðslýsingu.

## Aðgangur sem vantar

E1–E4 þurfa [Europeana Search API](https://www.europeana.eu/account/api-keys), persónulykil fyrir þróunarpróf og verkefnislykil fyrir appið. Enginn stilltur lykill eða yfirfarinn miðill. Lýsigögn staðfesta ekki myndréttindi.

D1–D5 þurfa [ókeypis DATAtourisme-lykil](https://www.datatourisme.fr/utiliser-les-donnees/) fyrir [API v1](https://api.datatourisme.fr/v1/docs), stig habituel. Vantar lykil og sannprófun raunforms, HasBeenCreatedBy og uppfærsludags. Staðbundinn JSON-LD lesari er ekki virk tenging.

Báðar veitur bíða staðfests gjaldfrjáls kvóta og stöðvunar fyrir gjaldtöku. Engin köll, reikningsstofnun eða áskrift. Lyklar eingöngu í leyndarmálageymslu bakenda.

**OpenAgenda** er sjálfstæð leið utan töflunnar. Verkefni O1 þarf tölulegt auðkenni Bretagne, NEARBY_OPENAGENDA og sannprófun útflutnings. Engin staðfesting DATAtourisme fæst úr því prófi.
