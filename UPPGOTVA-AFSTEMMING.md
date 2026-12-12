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
