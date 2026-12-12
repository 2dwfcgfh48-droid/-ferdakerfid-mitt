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
