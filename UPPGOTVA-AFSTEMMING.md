# Uppgötva — afstemming 12. desember 2026

Grunnur a168660 eftir PR #18. PR #19 er sjálfstætt útlitsverk. Viðmið eru AGENTS.md, GILDANDI-AKVARDANIR.txt, VERKEFNALISTI.txt, CODEX-VERKEFNI.md, CODEX-AFHENDING.md, CODEX-STADA.md og [Issue #13](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/issues/13).

| Flokkur | Handskráð ferðafærsla | Fast yfirfarið efni | Rekjanleg sjálfvirk leið á main | Fyrri próf / birting | Opið |
|---|---|---|---|---|---|
| Áhugaverðir staðir | Getur verið til; ekki prófgagn | nearby-knowledge.json | Staðaleit, Wikidata og Commons með hnita- og heimildaprófi | Birt; iPhone sýndi myndir í Adeje | #11 saga í Adeje/Costa Adeje; #3 myndval |
| Viðburðir og markaðir | Sama aðgreining | nearby-reviewed.json og föst afrit | nearby-supplement sækir reglubundna Brussel-markaði; París, Helsinki og Toulouse hafa sértækar dagsettar veitur | Birt; Kristján staðfesti 25 sjálfvirka markaði í Brussel. Dagsett viðburðaþekja er sjálfstæð | Aðrir staðir, tímasvið, kvótar |
| Matur og drykkur | Sama aðgreining | Napólí-réttir, saga, matseðlar og átta myndir í nearby-food-data.js | Staðaleit og aðgreindur fróðleikur úr tengdum greinum | Birt; Napólí á iPhone sannar birtingu fasta efnisins | Almenn sjálfvirk matarþekja utan yfirfarinna prófíla |
| Afþreying og útivist | Sama aðgreining | Yfirfarin náttúruatriði og leiðir með heimild | Brest Métropole, SchweizMobil og náttúrufróðleikur með staðar- og landskoðun | Kóði á main; heimild um sjálfstæða gönguleið er ekki bókun | Skilja tilvísunarhnit frá leiðarlínu |
| Vefmyndavélar | Sama aðgreining | Eldri ytri opnun Bardolino/ZenitMap og Los Cristianos/Skyline | Windy var í próflesara, ekki virk Edge-leið á main | V34 iPhone: hnitaleit og 24 klst. tímaruna í fyrri útgáfu samkvæmt Kristjáni | Windy-áfangi í þessum drögum; aðrar veitur opnar |
| Hagnýtt nálægt mér | Sama aðgreining | Yfirfarin gögn þar sem merkt | Staðaleit og afmörkuð opin vatnsgögn í prófkerfi | Birt grunnviðmót, ekki staðfest þekja einstakra þjónustutegunda | #12 hjólaviðgerðir, farangur, sjálfsafgreiðsluþvottahús, stoppistöðvar |

Engar raunferðir notaðar. Leitarniðurstaða þarf auðkennda veitu og svar til að teljast sjálfvirk. Yfirfarin íslenska hefur forgang og enskt frumefni heldur merkingu. Þýðingar og HPLT eru utan útfærslunnar.

Coverage c39dc7f og Nature ed01f45 voru sóttar úr Git. Coverage hafði próflesara, Nature bætti m.a. við staðfestum náttúrutengingum. Main hefur nýrri nearby-culture.js, nearby-reviewed.js og Edge-handler/providers sem vantaði í Coverage. Leitar-, miðlunar- og fróðleikshlutverk eru því borin saman óháð skráarheitum. R189, CODEX-HANDOFF, frumskjöl Sources/Hug og V34/V37 þarf að bera saman við þessar greinar úr upphaflegu afhendingunni. Library-lesari gat ekki sótt nein af níu tilgreindum skjölum; öll þrjú tilgreind Project-spjöll svöruðu að samtal væri óaðgengilegt. Skrá-fyrir-skrá niðurstaða um R189 er óstaðfest.

Verkpunktur fyrir áframhald á þessari grein: staðfesta sýnilega Windy-heimild í safninu, skrá lokaniðurstöður og skila þessum sömu drögum. Windy-leitin og geymsla stöðugrar heimildarsíðu hafa staðist einangrað Chromium-próf við 393 px. Sapporo er nýtt tilbúið dæmi og 50 almennar Tókýó-vélar héldust inni í svörum prófveitunnar.

### Niðurstaða draga

Verkpunkturinn í 146ac9b er varðveittur. Upprunamerking sést bæði ofan við niðurstöður og í opnu safni þegar Windy-færsla er sýnd. Flísin sendir ávalin hnit valins áfangastaðar með fyrri aðgangs-, kvóta- og skyndiminnisvörnum. Leit er aðeins möguleg með skýrt staðfestum ókeypis lykli á þjónshlið. Kyrrmynd opnast á heimildarsíðu. Tímaruna og LIVE-spilari eru aðskildir tenglar úr svarinu þegar þeir liggja fyrir. Hvorki virkur spilaratengill né skráning hjá PocketWorld/OpenEye staðfestir að bein útsending sé í gangi. Engin sjálfvirk leit var staðfest hjá ZenitMap eða Skyline.

| Sönnun í þessari lotu | Niðurstaða |
|---|---|
| Sömu JS-föll fyrir veituval og úrvinnslu og á main | Tilbúinn Brussel-markaður hélt tveimur vikudögum. París og Helsinki héldu réttum staðardegi yfir miðnætti og Toulouse sínum skráða degi. Brest-ganga og bæði svissnesku lögin héldu heimild og tilvísunarhnitum úr línu. |
| Raunveitubeiðnir | Sjö opinberir endapunktar fyrir þessi dæmi skiluðu HTTP 403 úr vinnuumhverfinu. Engin ný talning, lifandi viðburðadagsetning eða leið staðfest. |
| Windy Edge, hermdur notandi, gagnalag og veita | Engin Windy-beiðni þegar ókeypis aðgangur er óstaðfestur. Allar 50 almennar vélar teknar með. Sex íslensk merki prófuð. Óvirkri vél sleppt. Sama auðkenni þrátt fyrir breytt heiti. |
| Uppgötva → Vefmyndavélar í Chromium, 393 px | Sapporo-dæmið setti útsýni fyrst, hélt götuvél, sýndi aðeins tiltækar aðgerðir og geymdi stöðugt auðkenni með Windy-heimild. Prófið opnaði safnið og fjarlægði vél. Allar ytri nettengingar voru lokaðar. |
| Notandastaðfestingar | Brussel 25 markaðir og V34 hnitaleit/tímaruna eru fyrri staðfestingar. Nýja Windy-tengingin hefur hvorki sótt lifandi svar með ókeypis lykli né verið prófuð á raun-iPhone. |

Windy Free heimilar tengla eða innfelldan spilara, takmarkar myndstærð og hámarks-offset við 1000. Verðsíðan tilgreinir 15 mínútna gildistíma myndslóða. Þessi útfærsla geymir hvorki mynd né myndslóð. Eigin takmörk forritsins eru sjálfstæð gagnvart kvóta Windy. [Verðskrá](https://api.windy.com/webcams/pricing) · [Skilmálar og nafngreining](https://account.windy.com/agreements/windy-api-webcams-terms-of-use).

Ólesnar frumheimildir í Library voru HUG-03/04 heildaryfirlit, heildarafhending, gildandi ákvarðanir (Library-eintak), útivistarsamþykkt, CODEX-HANDOFF.md, R189 ZIP, V34 notandastaðfesting og V37 API/UI. Bæði tilgreindu Hug-spjöllin og Vinnsluspjall 6 voru óaðgengileg. Ákvörðunarskráin í Git og frásögn Kristjáns voru tiltækar. Næsti verkpunktur er að bera manifest og plástur R189 og V37 saman við drögin þegar frumskrárnar berast, síðan prófa afmarkaða lifandi Windy-beiðni með staðfestum ókeypis aðgangi í einangrun. Framleiðsla er óbreytt.

Afturköllun: loka óbirtum drögum. Ef þessar breytingar verða síðar samþykktar má slökkva á Windy-leit með óvirkri NEARBY_WINDY_FREE_CONFIRMED stillingu og afturkalla kóðann í sérstöku PR. Geymdar færslur nota fyrra snið og stöðuga heimildarsíðu. Engin gagnaeyðing fylgir.

### Næsta lota á sömu grein

Nýtt aðgengi: textalesari Library skilaði nú beint V37 API og UI, V34 skýrslu, HUG-heildaryfirliti, heildarafhendingu, ákvörðunarskrá, útivistarsamþykkt og CODEX-HANDOFF.md. V37 API staðfestir id-varaleið, staðsetningu, day-spilara og varasíðu með auðkenni. V37 UI mýkti röðun og leyfði alla niðurstöðuna. Handoff staðfestir átta slóðir miðað við eldri grunn. Næsti verkpunktur er að bera sjálfan plásturinn og v3-dæmið við núverandi kóða og prófa gegnum flísina. Enginn staðfestur ókeypis lykill er tiltækur í vinnuumhverfinu.

### Samanburður við frumheimildir og birtingarmat

- HUG-03/04 heildaryfirlit og heildarafhending staðfesta sex flokka, aðgreiningu fróðleiks og veituleitar, Ticketmaster og borgardagatöl sem viðburðaheimildir til skoðunar og að ZenitMap/Skyline voru prófaðar ytri opnanir. Útivistarsamþykktin nær til bæði sjálfstæðra leiða og leiðsagðra ferða. Brest/Sviss í þessum drögum svara fyrri hlutanum. Eldri V34 skýrsla staðfestir sjálfvirka Windy-hnitaleit og tímarunu í þeirri útgáfu.
- V37 API og UI voru lesin beint. API studdi einnig tölustafi í streng, aukasviðin id/name/lat/lng, varasíðu eftir auðkenni, daylight/thumbnail og day-spilara. V37 vann úr tímabundnum myndum í vafra fyrir röðun. Núverandi drög raða eftir merkingum og heiti og halda öllum gildum niðurstöðum; sjónræn stigagjöf V37 er ekki innleidd. V37 API var keyrt með hermdu fetch og sama Sapporo-svari og í flísarprófinu. Það skilaði 510051, timelapse og sömu stöðugu síðu.
- [Windy v3-snið](https://api.windy.com/webcams/version-transfer) tilgreinir webcamId sem tölu, active/inactive, staðsetningu og valfrjálsa spilarastrengi. Prófað var bæði skjalfest snið og V37-varasnið. Óvirkum og óþekktum stöðum er hafnað; vanti status má sýna vél en enginn LIVE-tengill fylgir. Hnit verða að vera gild. Auðkennið gefur sömu stöðugu Windy-síðu þótt urls.detail vanti eða hafi viðbætur. Dagsspilari með fyrirspurnarhluta leiðir á síðuna með skýrri merkingu. Bein spilaraslóð er aðeins notuð fyrir samþykkt Windy-spilaralén. LIVE er lýsing á spilara úr svarinu, virk spilun hefur ekki verið staðfest.
- [Tæknilýsing](https://api.windy.com/webcams/docs) segir 10 mínútur um myndslóð á Free en verðskráin 15. Engin tiltekin ending spilaraslóða staðfestist. Engin myndslóð fer í skyndiminni eða safn. Geymt til seinna vistar stöðuga heimildarsíðu og auðkenni.
- CODEX-HANDOFF.md var lesið beint. Samanburður þar miðast við 8ba1672, eldri grunn en a168660. Fjórar breyttar keyrsluskrár voru index.html, nearby-culture.js, nearby-discovery.js og nearby-discovery.css; tvö breytt skjöl voru GILDANDI-AKVARDANIR og VERKEFNALISTI; nýjar skrár voru nearby-item-guide.js og nearby-auto-guide.js. Eigin yfirferð á evidence/github-comparison.json og R189-from-GitHub.patch bíður: Library fann ZIP (14.471.464 bæti), en niðurhal skilaði HTTP 403. Öll þrjú tilgreind Project-spjöll skiluðu NOT_FOUND. Næsta skref er að fá lesanlegt ZIP eða þessar tvær skrár og bera átta slóðir við main, Coverage og Nature án þess að leggja plásturinn inn.
- Birting bíði. Engin staðfesting er á fríum lykli í þessu umhverfi. Næsta veitupróf er ein afmörkuð leit í einangruðu appi með þegar staðfestum Free-aðgangi og skoðun á raunverulegri day-aðgerð. Engin ný raun-iPhone-staðfesting.

### 13. desember 2026 — ný notandastaðfesting

Kristján staðfesti Windy Free. Einangraður Vercel-prófunarvefur keyrði handler og normalíseringu úr PR #20 á móti raunverulegu Windy-svari með hermdu aðgangs- og gagnalagi. Róm skilaði 12 vélum, vafrinn sýndi 24 klst. tengil og Kristján staðfesti með skjámynd úr sínum iPhone að tímarunan spilaðist hjá Windy. Þetta nær til tímarununnar í þessu prófumhverfi. Bein útsending, útgefið app og aðrar veitur hafa sjálfstæða staðfestingarstöðu. Vefmyndavélaprófin voru ekki endurkeyrð í viðburðalotunni.

### Viðburðir og bæjarmarkaðir, 13.–20. desember 2026

Raunbeiðnir fóru frá Uppgötva → Viðburðir og markaðir í Chromium við 393 px um óbreyttan nearby-supplement-handler með gerviferð, hermdum aðgangi/skyndiminni og tómum föstum efnisskrám. Tilraunir fyrir París, Helsinki og Toulouse skiluðu network_error. Sama gerðist fyrir sveitarfélagsveituna í Brussel. Aðskilin curl-prófun sýndi að útleiðarproxy hafnaði CONNECT með 403 áður en efni barst frá sveitarfélaginu. Veflesari sá JSON-gerð Brussel-endapunktsins en afhenti engar færslur. Engin ný raunveituröð fór því í gegnum normalíseringuna. Fyrri staðfesting á 25 mörkuðum í útgefnu appi stendur.

Í sömu flís með stýrðum JSON-svörum sýndi París eingöngu Concert témoin 13.12.2026 með réttri heimild. Sérstökum færslum utan radíuss og eftir lokadag var sleppt. Brussel sýndi Marché témoin á þriðjudögum og fimmtudögum með sveitarfélagsheimild og án tilbúinnar viðburðadagsetningar. Tómt gilt svar gaf tóman lista; HTTP 503 bætti við sýnilegri tilkynningu um óaðgengileg gögn. Hvorki bókanir né handskráðar niðurstöður voru lesnar. Engin breyting á appkóða.

Næsti verkpunktur er að keyra python tests/nearby/municipal-browser.py --live á einangraðri vél með lesaðgang að sveitarfélagsveitunum. Skrá skal eina birta dagsetta færslu með heimild og dagabili og eina markaðsfærslu með vikudögum. Sé svar tómt skal velja annað gilt dagabil eða aðra samþykkta borg. Viðburðasvör á raun-iPhone, þekja annarra borga og sjálfstæður samanburður við R189-manifest/plástur standa enn opin. #3, #11 og #19 eru aðskilin verkefni.

### Viðbótarpróf 13. desember — raunveruleg sveitarfélagagögn

Viðbótarprófin keyrðu óbreyttan handler úr `d56c5b2` á annarri prófunarvél, með gerviferð og hermdu aðgangs- og gagnalagi. Þau bæta við niðurstöður fyrir fyrra Chromium-prófið með stýrðum svörum en staðfesta hvorki nýja raunveitubirtingu í vafra né framleiðslu.

- **París:** Bein beiðni með `municipal-edge.mjs live` skilaði `ok`, 18 færslum innan fimm km á bilinu 13.–20. desember, öllum með heimild á paris.fr. Úttakið náði aðeins til 13. desember í þeirri leit; styttra bil 18.–20. desember skilaði 15 færslum 18. desember, meðal annars [Home Sweet Môme](https://www.paris.fr/evenements/home-sweet-mome-un-spectacle-jeune-public-au-theatre-douze-128699). Þetta sýnir raunleit og viðbrögð við breyttu dagabili, ekki jafna þekju allra daga. Veitan er sótt í dagsetningarröð með takmörkuðum niðurstöðufjölda; rannsaka þarf hvort það feli síðari daga á löngum bilum.
- **Brussel:** Bein beiðni úr Node fékk `network_error`. Sérstök HTTPS-beiðni á nákvæmlega sömu opinberu slóð með `limit=100` fékk HTTP 200. Óbreyttur handler vann síðan það nýsótta JSON með hermdu flutningslagi og skilaði 25 vikulegum mörkuðum; [Marché Objectif 0 Déchet](https://marches.bruxelles.be/marches/marche-objectif-0-dechet) var merktur laugardegi. Sjálfvirk beiðni frá handler til Brussel er ekki staðfest í þessari keyrslu. Eldri iPhone-prófið stendur.
- **Toulouse** skilaði `empty` fyrir 13.–20. desember við prófskilyrðin. **Helsinki** skilaði `network_error`; það jafngildir ekki engum viðburðum.

Engin handskráð ferðagögn, framleiðslugögn eða virkniskrár breyttust. PR er enn drög. Næsta raunpróf á að sannreyna birtingu úr nýsóttum gögnum og útiloka að dagsetningarröð eða hámark feli síðari viðburði; ekki endurprófa samþykkta Windy-tímarunu.

### París · þéttur fyrsti dagur · 13. desember

Staðfest í kóða og einangruðu samanburðarprófi við 510223c: ODS fær date_start í hækkandi röð og limit=25 fyrir allt bilið. Radius, gild heimild og stakur staðardagur eru síuð eftir að þessar 25 raðir berast. Síðasta nálægðarröðun getur aðeins valið úr því sem eftir stendur. Í tilbúnu svari voru 32 raðir 13. desember og átta 18. desember. Gamli handler fékk nákvæmlega einn hráan dag, sleppti einni fjarlægri færslu og birti 24 frá 13. desember. Fyrra lifandi prófið skráði aðeins dagsetningar eftir síun; dreifing óunnu raðanna í þeirri keyrslu er óþekkt.

Breyting eingöngu fyrir Paris Data: skipt í mest þrjá samfellda hluta án skörunar, hver með sérstöku kvóta-/skyndiminniskalli og 3,8 sek. tímamörkum fyrir veitusókn. Köll fara samhliða. Hámark 75 hráar raðir og 25 Parísarniðurstöður samanlagt. Færslur eru sóttar til skiptis úr nálægðarröðuðum hlutum þar til 25 sætum er náð. Dagþekja er áfram takmörkuð innan hvers hluta, einkum ef einn dagur fyllir hluta eða hráar færslur eru utan radíuss.

Sama gerviferð í Chromium 393 px gaf 17 niðurstöður 13. des. og átta 18. des.; prófið opnaði seinna spjaldið og staðfesti paris.fr-heimild og dagsetningu. Önnur fjögur markaðs-/viðburðaflísarpróf stóðust. Ný rauntilraun gaf network_error í öllum þremur hlutum. Útleiðarproxy hafnaði einnig beinni HTTPS-beiðni. Engin ný lifandi dagadreifing staðfest.

Næsta skref á vél með aðgang að Paris Data: keyra eftirfarandi úr rót PR #20 með Node, Python Playwright og Chromium í /usr/bin/chromium. Prófið notar gerviferð og hermt aðgangs-/gagnalag. Það prentar fjölda hrára raða og ólíka staðardaga fyrir hvern hluta, síðan stöðu, fjölda spjalda, dagsetningar og dæmi um heimildir. Skoða skal hvort raunveruleg síðari dagsetning komi fram. Fast dagabil er ætlað samanburði við fyrri mælingu; söguleg gögn kunna síðar að falla út hjá veitunni.

    python tests/nearby/municipal-browser.py --live-paris 2026-12-13 2026-12-20

### Raunpróf eftir lagfæringu Parísarleitar

13. desember 2026 var `48a742a` keyrt með óbreyttum handler, gerviferð og hermdu aðgangs- og gagnalagi. Node-flutningur skilaði `network_error` í þessari keyrslu. Sama prófunartól með curl sem flutningslagi sótti nákvæmlega þær þrjár fyrirspurnir sem handlerinn smíðaði til opinberrar Parísarveitu. Allir þrír hlutar skiluðu `ok`. Frumsvar hvers hluta var 25 færslur á fyrsta degi þess hluta: 13., 15. og 18. desember. Eftir síun og dreifingu sýndi handlerinn alls 25 færslur: 9 þann 13., 8 þann 15. og 8 þann 18. desember. Fyrra beina raunprófið á öllu 13.–20. desember tímabilinu gaf 18 færslur, allar þann 13. desember. Staðfest dæmi af síðari degi: [Home Sweet Môme, 18. desember](https://www.paris.fr/evenements/home-sweet-mome-un-spectacle-jeune-public-au-theatre-douze-128699).

Þetta sannreynir að raungögn komast frá fleiri hlutum dagabilsins í svar handlersins; ekki að allir dagar séu tæmandi. Þéttur dagur getur enn fyllt einn hluta. Fimm sjálfvirk flísarpróf í Chromium notuðu stýrð svör; raunveitubirting á iPhone og framleiðslu hafa ekki verið prófaðar. Engin framleiðslubreyting var gerð.

### Afþreying og útivist · Brest og Luzern

Grunnur c9173ce með Parísarstaðfestingunni. Samþykkt útivistarskrá 18. nóvember aðgreinir sjálfstæðar göngu-/hjólaleiðir frá leiðsögðum og bókanlegum ferðum. Samanburður við Nature-grein sýndi að náttúruspjöld og atriðatengdur fróðleikur eru þegar í main. HUG-afhending og fyrri R189-handoff voru tiltæk; R189 ZIP/plásturinn og þrjú Project-spjöll voru áfram óstaðfest. Eldri kóði var ekki fluttur inn.

Raunbeiðnir frá gerviferð fyrir Brest Métropole og svissnesku wanderland/veloland-lögin fengu CONNECT 403 í útleiðarproxy áður en JSON barst. Þetta gaf network_error. Af sömu inngöngum fengu stýrð línusvör í Chromium við 393 px eftirfarandi afgreiðslu:

| Flís → spjald → Sýna á korti | Heimild og niðurstaða |
|---|---|
| Brest, Circuit témoin | Gönguleið. Brest-gagnaslóð með objectIds=31. Eitt appmerki við 48,39 / −4,49. |
| Luzern, Veloroute témoin | Hjólaleið. geo.admin.ch með ch.astra.veloland/21.1. Eitt appmerki við 47,05 / 8,31. |

Handlerinn sannreynir línurúmfræði veitunnar og velur nálægan hnút. Spjaldið segir að punkturinn sé tilvísun og gefur heimild. Prófið notaði raunverulegan inngang og kortakóða index.html, með MapLibre-prófstaðgengli sem tók við merkinu og færslu miðju. Engin leiðarlína fór til kortsins og hvorki var staðfest leiðsögn né bókunarhæfni. Útivistarbirtingin þurfti enga kóðabreytingu. Raunflísar grunnkorts, bókanlegar ferðir og raunsvör fyrir þessa tvo staði voru ekki staðfest.

### Fróðleikur inni í appinu

Við samanburð kom í ljós að kafli með réttri íslenskri Wikipedia-fyrirsögn gat skyggt á yfirfarinn íslenskan texta. Sama gilti um náttúruspjald. Nú hefur viðeigandi yfirfarin færsla fyrir stað/flokk/kafla forgang og heimildir fylgja. Sóttur íslenskur úrdráttur fær annars pláss. Ef staðfest ensk grein hefur aðeins inngang getur hann nú birst undir Yfirliti og sögu, merktur „Á ensku“, með greinargerð um heimild/leyfi og tengli á nákvæma útgáfu. Óyfirfarin vélþýðing er ekki notuð til að fylla matar- eða drykkjarkafla. Handfærðar ferðafærslur voru aldrei prófgögn.

64 fullyrðingar stóðust í Chromium við 393 px í Uppgötva → viðeigandi flís → fróðleikskafli með stýrðum svörum. Prófað var að yfirfarinn texti sigri þegar íslensk grein er einnig til, að bæði íslenskur úrdráttur og merktur enskur frumtexti birtist inni í spjaldinu og að Costa Adeje fái enga grein fyrir Adeje við órétta nafnasamsvörun. Þetta er afmarkað auðkenningarpróf; #11 er áfram opið. Föst yfirfarin próffærsla, lesin Wikipedia/Wikidata-prófsvör og raunveitusókn eru þrjár aðskildar heimildir. Nýtt lifandi Wikipedia-próf og raun-iPhone eru óstaðfest.

Næst á vél með lesaðgangi að opinberu veitunum: keyra skipanir hér að neðan úr rót PR #20 með Python Playwright, /usr/bin/chromium, Node og curl. Síðasta skipunin opnar báðar gerviferðir, sækir nákvæmar opinberar fyrirspurnir og prófar spjaldið og kortahnappinn þegar samsvarandi leið finnst. Staðfesting krefst leiðar með heimild, hnitum og „one reference point“ fyrir hvorn stað. Network_error og núll niðurstöður fullnægja því ekki.

    python tests/nearby/municipal-browser.py --outdoors
    python tests/nearby/culture-browser.py
    python tests/nearby/municipal-browser.py --live-outdoors

Afturköllun: afturkalla þessa einu lotu á vinnugreininni til að fá fyrri textaforgang og skriptutilvísun. Engar breytingar á gagnasniði eða vistuðum ferðum fylgja.

### Raunveituathuganir á útivist og heimildum, 13. desember

Óbreyttur handler úr `83e7912` var keyrður með tveimur gerviferðum og hermdu aðgangs-/gagnalagi. Opinberu veiturnar svöruðu í þessari keyrslu með `ok` gegnum `municipal-edge.mjs live`. Brest skilaði einni gönguleið: [Au fil de la Penfeld](https://geo.brest-metropole.fr/arcgis/rest/services/public/GPB_PTL/MapServer/2011006/query?objectIds=467&returnGeometry=false&f=pjson), tilvísunarpunktur (48.41157, −4.52785). Luzern skilaði níu gönguleiðum og átta hjólaleiðum, m.a. [Nord-Süd-Route, Luzern–Flüelen](https://api3.geo.admin.ch/rest/services/api/MapServer/ch.astra.veloland/3.03?lang=de), tilvísunarpunktur (47.04979, 8.30936). Úttakið innihélt hvorki leiðarlínu né miðasölu. Þetta staðfestir raunveitusvör í handler en ekki birtingu þeirra á raun-iPhone eða í framleiðslu. Fyrri flísar- og kortapróf notuðu stýrð svör og hermt MapLibre.

Beinar beiðnir á opinbert API Wikipedia staðfestu að hvorugt heitið á samsvarandi grein á íslensku undir þessum titlum, að enska Costa Adeje-greinin tengist Q2998365 og Adeje-greinin Q353618, og að [enskur inngangur Costa Adeje](https://en.wikipedia.org/w/index.php?oldid=1256581602) sé tiltækur. Það sannreynir tiltæk gögn og mun á auðkennum en ekki sjálfvirka birtingu eða alhliða íslenska þýðingu. Ekkert handskráð ferðagagn var notað og framleiðsla var óbreytt.

### 14. desember · vistaður tilvísunarpunktur

Í Geymt til seinna stendur nú „Sýna tilvísunarpunkt á korti“ og „Punkturinn er hvorki staðfestur upphafsstaður né leiðarlína.“ Þetta á við um referenceOnly. Sjálfstæðar göngu- og hjólaleiðir úr Edge-svari Dot 13. desember fóru gegnum raunveruleg Uppgötva- og safnspjöld í Chromium við 393 px. Brest var heilt svar; Luzern var ein óbreytt hjólafærsla af 17 leiðum. HTML-ritun &amp; úr afhendingarskilaboðum var lesin sem & í Brest-heimildinni. Klukkan var fest 13. desember.

python tests/nearby/saved-trail-browser.py: PASS Au fil de la Penfeld og PASS Nord-Süd-Route (Luzern - Flüelen). Stjarna vistaði leiðina í hermdu ferðasafni. Eftir endurhleðslu sýndi safnið sömu heimild og hnit, skýringuna og einn tilvísunarpunkt þegar ýtt var á hnappinn. Leiðsögn var falin. Venjulegur vistaður prófstaður hélt „Sýna á korti“ og leiðsögn. Kortamerki og miðja voru staðfest með MapLibre-staðgengli. Engin ný veitusókn eða nýtt raun-iPhone-próf. Leiðsagðar/bókanlegar ferðir og öll þrjú síuvalin hafa ekki verið sannreynd saman. Þessi lagfæring er tilbúin til sérstakrar birtingarákvörðunar ásamt fyrri Pages/Edge-forsendum.
