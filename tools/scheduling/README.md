# Viðburðir í tæknimiðstöð · undirbúningur á 911ade5

Óvirk tillaga. Engin uppsetning, netprófun, tímastýring, sjálfvirk útgáfa eða skrif í app. Enginn GitHub Actions-ferill. Tvö .example snið utan vinnuflæðamöppu og viðbótarskilyrði um staðbundna samþykkisskrá. Þjónustan er fyrir einn Linux-notanda á einni fyrirliggjandi vél.

## Tíðni og þak

Tillaga er ein keyrsla daglega kl. 06:17 UTC. Þá er svigrúm til yfirferðar fyrir næsta dag. Gildistími er til og með næsta UTC-degi hjá Hub, Bretagne og Helsinki og þar næsta hjá París. Dagleg könnun Parísar nær einnig fyrr til aflýsinga. Engin uppsöfnun slepptra keyrslna. Gildistími getur runnið út fyrir næstu vel heppnuðu yfirferð. Ferlið sjálft uppfærir aldrei það sem ferðalangur sér.

| Veita | Úrtak lesara PR #71 | Köll í lotu með leyfislestri | Hámark með endurtilraun |
|---|---|---:|---:|
| Open Data Hub | Bolzano og svæði, allt að fimm svæðissíður | 2–6 | 7 |
| OpenAgenda Bretagne | ein nálægðarsíða, vænt stærð 20 eða færri með staðfestri heild | 2 | 3 |
| Helsinki Linked Events | fyrsta síða, allt að 30 valdar úr 100 | 2 | 3 |
| Paris Data | fyrsta síða, allt að 25 fyrir síun | 2 | 3 |

Hámark 16 HTTP-beiðnir á UTC-dag, 496 á 31 degi á þessari einu uppsetningu. Þetta eru innri mörk. Fastur útgefinn kvóti allra fjögurra er óstaðfestur. Nota aðeins opin gjaldfrjáls endapunktasnið núverandi lesara, enga lykla, engar tilvísanir á annan endapunkt, greidda varaþjónustu eða hýsta keyrslu. 0 kr. viðbótarkostnaður krefst fyrirliggjandi vélar, geymslu og nettengingar án viðbótargjalda. Ef það eða heimilir kvótar fást ekki staðfest haldist vinnslan óvirk.

Ein endurtilraun alls á veitu eftir 3 sekúndur við nettengivillu, tímamörk eða 502/503/504. HTTP 429 eða Retry-After með HTTP-villu stöðvar veitu strax í minnst 24 klst. Lengri gildur biðtími ræður, líka milli daga. 20 sekúndna aðgerðamörk á nettengingu, 60 MB stærðarvörn og átta mínútna heildarmörk í þjónustusniði. Engin sjálfvirk endurræsing. Staðbundinn flock-lás og ein dagmappa hindra tvíkeyrslu. Aldrei nota fleiri vélar, fleiri stöðumöppur eða handvirka svæðissókn samhliða. Eldri handvirk tól deila ekki lásnum.

## Yfirferð og rekstur

Eftir samþykki er keyrsluformið `python3 -B tools/event_cycle.py PRIVATE_STATE_DIRECTORY`. Nota sömu einkamöppu utan kóðatrés í hvert sinn. Stöðuskráin state.json geymir dag síðustu gildu tillögu hverrar veitu og biðtíma í Unix-sekúndum. Fyrsta viðmið er útgáfa í kóðatré. Fyrri tillaga er samanburðargrunnur, ekki sjálfkrafa samþykkt útgáfa.

- Athuga dagmöppu, complete.json og status.json. Vanti lokaskrá telst lota ófrágengin. Engin sjálfvirk endurkeyrsla sama dag, jafnvel eftir rof. Útgöngugildi 0 þýðir að allar fjórar tillögur stóðust. Annars yfirfara sérstaklega. Hver veita hefur sjálfstæða stöðu og eigin previous-afrit þegar sókn hefst.
- review og empty eru gildar tillögur. Skoða delta og removed eftir auðkennum. Brottfall getur stafað af úrtaki eða dagsetningu og sannar ekki eitt og sér aflýsingu. Staðfest núll eða allar færslur staðfestar aflýstar samkvæmt lesara skila complete=true, count=0 og tómum lista. Sú útgáfa tekur við sem viðmið, líka ef næsta sókn mistekst.
- invalid táknar ófullnægjandi gögn eða ósamræmi. unavailable táknar bilun eða bið. Hvorugt býr til nýja dagskrá. Fyrri skrá og gildistími haldast. validUntil í skýrslu miðast við síðasta viðmið. Athuga alltaf aftur á yfirferðardegi. Útrunnin skrá er aðeins til samanburðar. Vörn nearby-reviewed.js athugar daginn aftur við lestur úr minni.
- Dagleg yfirferð þarf að fylgjast með mistökum, vöntun dagskrár og lausu diskplássi. Engin sjálfvirk eyðing. Varðveita state.json, allar dagmöppur sem last vísar í, yfirstandandi dag og samþykkt rekjanleikagögn. Ákveða handvirka varðveislu áður en virkjað er.

## Samþykki og afturköllun

1. Tæknimiðstöð staðfesti kóðaútgáfu, heimildir, mörk og 0 kr. skilyrði, eina vél, aðskilinn notanda, réttar klukkur, Python 3.11+ með tímabeltum, skrifvarinn kóða í ~/event-review-src og einkageymslu í ~/.local/state/event-review. Tilnefna ábyrgðaraðila fyrir daglega yfirferð, viðvaranir og varðveislu.
2. Samþykkja sérstaklega eina raunsókn með þessum mörkum og yfirfara svör, leyfi, síðustærðir, HTTP-ferskleika og mismun. Ekki nota hermipróf sem staðfestingu á lifandi veitum.
3. Aðeins eftir sérstakt samþykki á tíma, rekstri og uppsetningu má setja dæmin upp sem notandaþjónustu og tímastilli án .example, útbúa ~/.config/event-review/approved og virkja tímastillinn. Enginn þessara liða hefur verið framkvæmdur. Samþykki á rekstri heimilar hvorki sameiningu né birtingu. Þær þurfa sérstaka ákvörðun um nákvæma útgáfu og nýja athugun á gildistíma.
4. Afturköllun nú er að sleppa vinnugreininni. Eftir hugsanlega virkjun skal stöðva og gera event-review.timer óvirkan, stöðva event-review.service og taka samþykkisskrána úr notkun. Varðveita biðtíma, dagmöppur og síðasta gilda viðmið. Hafna gölluðum tillögum, ekki endurvekja aflýsta eða útrunna dagskrá. Kóðagrunnur fyrir þessa breytingu er 911ade5. Engin afturköllun á lifandi kerfi er nauðsynleg.
