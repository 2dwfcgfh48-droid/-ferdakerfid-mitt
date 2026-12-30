# Fimm inngangar á þremur óundirbúnum áfangastöðum

Grunnur c4fa994. Útfærsla 2c36fc6. Engin borganna fékk handskráðan texta, mynd eða tenglatöflu. [Veituskrá](VEITUR.md) greinir beinar leiðir, útdrætti og óvirkar veitur.

## Hvað birtist í Chromium

Fyrir sýnir greinartexta sem fannst í endurspilun Wikipedia á fyrri kóða. „Ekkert“ merkir engan slíkan texta í þessu prófi. Tengdar greinar, þýðingar og allar nálægðarniðurstöður voru ekki mældar. Eftir sýnir viðbót í appinu. W merkir enskan Wikivoyage-frumtexta, H heimsminjar og Ó óáþreifanlegan arf úr UNESCO. Allt í eftir-dálki var valið sjálfvirkt. Fyrri íslenskum texta er haldið.

| Borg og inngangur | Fyrir | Eftir | Mörk |
|---|---|---|---|
| Graz · Upplifðu | Ekkert | W Schlossberg og KIZ RoyalKino, H gamli bærinn og Eggenberg | Engin gönguleið staðfest |
| Graz · Smakkaðu | Ekkert | W Mittagsmenü, Landhaus Keller og kaffihús | Hádegisvenja, ekki staðfest saga séréttar |
| Graz · Menning | Knattspyrnufélög á íslensku | W Augartenfest og Armory Zeughaus, H og Ó frá Austurríki | Júlí er ekki staðfest ferðadagsetning. Reiðhefð Vínar er merkt á landsvísu |
| Graz · Kynning | Borgin, byggingar og skjaldarmerki | W háskólalíf og vopnasafn, H söguleg miðja frá skráningu 1999 | Ekki fullyrt að öll borgin sé á skrá |
| Graz · Hagnýtt | Ekkert | W göngutími frá lestarstöð að gamla bænum og fjarskipti | Ferðatími leiðbeinandi |
| Porto · Upplifðu | Ekkert | W sigling á Douro, H Luiz I brúin og miðborgin | Verð og brottfarir óstaðfest |
| Porto · Smakkaðu | Ensk grein um hefðbundna rétti | W Tripas à moda do Porto, Taxca og drykkjamenning, Ó Miðjarðarhafsmataræði | Taxca ekki staðfestur sölustaður réttarins |
| Porto · Menning | Íþróttaaðstaða | W Teatro Nacional São João og Soares dos Reis, Ó bátasmíði í Aveiro | Aveiro er ekki Porto. Engin staðfest sýning |
| Porto · Kynning | Íslensk kynning og menningarborg | W Palácio da Bolsa, H skráning frá 1996 | Engir staðfestir opnunartímar |
| Porto · Hagnýtt | Ekkert | W akstur, öryggi og fjarskipti | Ráð úr handbók, ekki lifandi umferð |
| Tallinn · Upplifðu | Ekkert | W flögg á baðströndum og Kadriorg, H gamli bærinn | Engin mæling á sjólagi |
| Tallinn · Smakkaðu | Ensk grein um norðureistneskan mat | W Kohvik Narva og Beer House, Ó Mulgi puder frá Mulgimaa | Landshefð án matseðilstengingar við Tallinn |
| Tallinn · Menning | Sönghátíð Eistlands | W Black Nights Film Festival og Jõuluturg, H og Ó | Ekki staðfest næsta hátíð |
| Tallinn · Kynning | Íslensk nafnsaga og söfn | W Toompea-kastali, H skráning 1997 | Aðgangur óstaðfestur |
| Tallinn · Hagnýtt | Ekkert | W göngur, strætó, sporvagnar og East-Tallinn Central Hospital | Ekki lifandi þjónustustaða |

## Sönnun og endurtekning

Raunsókn á Wikimedia og UNESCO. Chromium með hermdum stað, P17/P625, reikningi, leitarþjónustu og safni í minni. Wikipedia IS/EN og Wikivoyage útgáfur voru Graz 1781340/1393979644/5474810, Porto 1796682/1393646389/5474206 og Tallinn 1934373/1393790765/5474544. Ný sókn getur breytt valinu. Prófið krefst ekki raunferðar.

```sh
export PAGES=/tmp/real
python tests/nearby/automatic_sources.py
git show c4fa994:nearby-culture.js > /tmp/original.js
BEFORE=/tmp/original.js python tests/nearby/automatic.py
python tests/nearby/automatic.py
python tests/nearby/automatic_photos.py
python tests/nearby/regional.py
```

- 15 af 15 í 393 × 852. Lesanlegur texti, ekkert lárétt yfirflæði á nýja spjaldinu, útgáfutengill í sameiginlegu ⓘ, stjarna, lokun, enduropnun og sami enskur texti og heimild í safni. Vistun geymir auðkenni, ekki afrit greinar. Efnið getur breyst við nýja sókn.
- 320 × 568 með rangri borg, óheimilu leyfi, HTTP 429 og tómu svari. Óstaðfestur texti birtist ekki. Aðrir gagnabankar héldust tiltækir.
- Commons-lýsigögn. Graz CC BY 3.0 og Porto CC BY-SA 3.0 stóðust höfundar- og leyfispróf. Public domain í Tallinn féll utan gildandi síu. Rangt skráarheiti, takmörkun og vantaður höfundur höfnuð. Engin þessara mynda flutt inn. Prófið staðfestir ekki myndefni.
- 11 Open Data Hub og 20 OpenAgenda viðburðir, afmörkun dags og brottfall eftir gildistíma. Prófaðar flokkanir 25 staða og afkóðun fjögurra Tenerife-leiða. Sérpróf á fróðleik og safni fyrir Bolzano (viðburðir og mat), Lamballe-Armor (viðburðir) og Los Realejos (útivist) með hermdum staðarauðkennum.
- Engin prófun á raun-iPhone, framleiðslu, virkri Supabase-vistun, öllum síum eða öllum löndum. Fyrri notandastaðfestingar gilda innan eldra umfangs.

## Endurnýjun og birtingarmat

Wikivoyage endurnýjast við notkun eftir klukkustund, í mesta lagi 40 borgir í minni. Fyrri markaðsleit og borgargreinar deila tíu tilrauna hámarki í uppsettu viðmóti. Við tímabundna villu má sýna merkt eldra svar í allt að sólarhring eftir að skyndiminni rann út. Staðfest leyfisbreyting hreinsar greinar. Engin GPS-hnit send í greinabeiðnum.

```sh
python -B tools/heritage.py
python -B tools/regional.py /tmp/ny-svaedi
python -B tools/refresh_open.py /tmp/nyjar-skrar
```

Fyrsta skipun sannreynir tvö leyfi og umfang áður en hún skiptir út nearby-heritage.json í vinnugrein. Um 1,4 MB óþjappað í fyrsta lestri, endurnýtt innan viðmóts. Aldursviðvörun eftir 90 daga. Hinar tvær skrifa í nýjar möppur fyrir samanburð við útgáfuskrár. MiC þarf rdflib 7.1.4. Má velja veitur eftir möppuheiti. Sérprófun skilaði 45/48/181/50/6521/25 fyrir Madrid, ODH, Róm, Napólí, Tenerife og ítalskar leiðir. París var endurkeyrð sér með gzip-lestri, 79. Eldri gögn ekki yfirskrifuð. Yfirfara fækkun, auðkenni, leyfi og dagsetningar áður en skrám er skipt út og útgáfunúmer staðbundinna beiðna hækkuð.

**Til yfirferðar.** Endurbyggja þarf svæðisskrár fyrir birtingu. Dagskrár frá 30.12.2026 falla úr leit eftir 31.12.2026 þótt skráðir viðburðir séu síðar. Fróðleikur sýnir sérstaklega merkta næstu 30 daga en viðburðaleit fylgir völdum dögum. Engin tímasett keyrsla, nýr lykill eða gjaldskyld þjónusta. Gamlar handþýðingar, matseðlar og myndval krefjast enn yfirferðar. Almennt framboð tiltekins réttar og saga allra drykkja eru óleyst.

**Afturköllun.** Fyrir sameiningu má loka PR. Eftir samþykkta útgáfu skal afturkalla breytingar pakkans saman, þar á meðal skráatilvísanir í index.html. Engin gagnagrunnsbreyting. Ekki eyða stjörnum. Eldri útgáfa kann ekki að endurhlaða nýja guide-lykla.
