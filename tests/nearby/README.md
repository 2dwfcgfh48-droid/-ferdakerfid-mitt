# Uppgötva nágrennið — hýsing og tækjapróf

## Tenging við vefinn

Ferðakerfið hefur GitHub Pages-birtingu samkvæmt verkefnasögunni. GitHub Pages keyrir kyrrstæðar skrár. Python-lesþjónustan þarf keyrandi ferli. Sjálfstæð HTTPS-þjónusta á fyrirliggjandi hýsli getur tengst Pages án breytinga á Supabase. Við sömu hýsingu dugar að beina beiðni um `nearby-live` í lesþjónustuna. Staðfestið núverandi birtingarstillingu í GitHub áður en breyting á hýsingu er tekin í notkun. [GitHub Pages og takmarkanir](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)

Ódýrasta fyrirkomulagið er eitt lesferli á þegar tiltækum HTTPS-hýsli. GitHub Pages heldur áfram að afhenda appskrárnar. Engin hýsing eða áskrift var stofnuð fyrir þessa vinnugrein.

1. Keyrið lesferlið á lokaðri lykkjutengingu. Tengið tiltæk veituleynigildi aðeins við ferlið á hýsli. Geoapify, OpenTripMap og Windy nota `GEOAPIFY_API_KEY`, `OPENTRIPMAP_API_KEY` og `WINDY_API_KEY`.
2. Fyrir sjálfstætt lén er aðeins nákvæmur HTTPS-uppruni appsins samþykktur. Ef skráður appuppruni er `https://2dwfcgfh48-droid.github.io` er prófunarskipunin hér að neðan.
3. Takið eingöngu við HTTPS GET á afmörkuðu `/nearby-live` beiðnislóðinni og beinið því á staðbundna lesferlið. Takmarkið umferð einnig í framhliðinni. Sleppið skráningu á fyrirspurnarstrengnum. Notið eitt ferli á hvert veitulyklasvið á prófunarstigi svo köllunarteljarar og fyrning gildi fyrir alla umferð þess.
4. Fyrir samþykkta prufubirtingu má setja HTTPS-slóð viðkomandi `/nearby-live` endapunkts í `nearby-live-endpoint` meta-reitinn í viðkomandi prufuafriti. Eina gildið sem fer í HTML er opinber beiðnislóð. Tómur reitur notar sama uppruna. Útgáfa sem fær 404 notar fyrirliggjandi gagnaleiðir.
5. Við lok prufu má tæma meta-reitinn aftur. Viðbótarflæðið sendir námunduð hnit og leitarstillingar. Upprunatakmörkun í vafra er CORS-vörn og API-kvótavörn þarf áfram á þjóni.

```sh
PYTHONDONTWRITEBYTECODE=1 python tests/nearby/live-discovery.py --port 8766 \
  --app-origin https://2dwfcgfh48-droid.github.io
```

Prófið fyrst með tilbúnum áfangastöðum. Á vélinni sem keyrir þjónustuna má kanna hvort réttur uppruni fái svar og annar uppruni fái 403. Skiptið út upprunanum ef staðfest Pages-lén er annað.

```sh
curl -i -H 'Origin: https://2dwfcgfh48-droid.github.io' \
  'http://127.0.0.1:8766/nearby-live?category=events&lat=45.90&lon=6.13&radius=5&country=FR'
```

## Safari-prufa á iPhone og iPad

Stöðvið eldri prófunarþjón með Ctrl+C. Sækið og afþjappið [nýjustu ZIP-skrá vinnugreinarinnar](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/archive/refs/heads/codex/hug-03-04-coverage.zip). Notið tölvu með Python 3.9.6 eða nýrri útgáfu á sama trausta Wi-Fi-neti og tækið. Opnið Terminal í nýju afþjöppuðu möppunni og keyrið:

```sh
python3 tests/nearby/device-server.py --lan
```

Opnið slóðina sem birtist við **Opna í Safari** á iPhone eða iPad. Ef Wi-Fi-vistfang tölvunnar er `10.0.1.65` er slóðin [http://10.0.1.65:8765/uppgotva-tengiprof.html](http://10.0.1.65:8765/uppgotva-tengiprof.html). Síðan birtir fyrirsögnina **Uppgötva nágrennið — tækjapróf**. Ef tölvan er á VPN eða með fleiri nettengi má skipta IP-tölunni út fyrir Wi-Fi-vistfang tölvunnar.

Tækjasýnin notar raunverulega Uppgötva-einingu og samþykkta stíla hennar ásamt tilbúnum áfangastöðum og þjónustusvörum. Kortaaðgerðir sýna stýrt úttak undir spjaldinu. Einangrunin gildir bæði á localhost og þegar LAN-hamur er valinn. Sjálfgefna sýnin vinnur eingöngu með staðbundin prufugögn og afhendir aðeins leyfðar prófunarskrár.

- Opnið alla sex flokkana og prófið dagaval, radíus, opnun færslu, kortahnapp, afturleið og lokun. Prófið bæði lóðrétta og lárétta stöðu.
- Prófunarferðin inniheldur Napólí, Róm, Costa Adeje á Tenerife, Garda og Kaupmannahöfn. Í sjálfgefna herminum fá Napólí og Kaupmannahöfn stýrð auðkenningarsvör fyrir yfirfarna matarkafla. París er aukastopp fyrir dagsettan prufuviðburð.
- Í útivistarflokknum má opna skráða prufugönguleið eða prufuhjólaleið. Sérstaki fellikaflinn undir spjaldinu sýnir hvernig hermd reiknuð leið frá A til B er merkt.
- Veljið eldri gögn, tómt svar, kvóta og þjónustuvillu í fellivalinu. Prófið að loka spjaldinu meðan seint svar er í vinnslu og opna aftur.
- Ytri hnappar sýna heiti aðgerðar í prófunarúttakinu. Þetta leyfir að skoða viðmótið án þess að yfirgefa prófunarsýnina.
- Stöðvið ferlið með Ctrl+C þegar prófun lýkur. Í skýjaumhverfinu var aðeins SSH-port tiltækt. LAN-hamur hér er fyrir tölvu sem prófunartækið getur náð til.

### Raunheimildir í Safari

Veljið **Raunheimildir fyrir fróðleik** í fellivalinu eða opnið `/sources/` á sama prófunarþjóni. Ef MacBook er enn á `10.0.1.65` er slóðin [http://10.0.1.65:8765/sources/](http://10.0.1.65:8765/sources/).

Opnið **Uppgötva nágrennið**, veljið **Róm**, opnið **Áhugaverðir staðir** og ýtið á **Kynntu þér áfangastaðinn**. Þar eiga að birtast heimildatenglar og fróðleikur. Endurtakið eftir þörfum á Trieste, Búdapest, Madríd, Costa Adeje, Tókýó eða Montevideo. Prófunin notar tilbúna áfangastaði og sækir raunheimildir úr Wikipedia, Wikidata og Commons. Staðaleit, kortaaðgerðir og dagsett viðburðasvör eru hermd í þessum ham.

Keyrið `culture.html` af staðbundnum kyrrstæðum HTTP-miðlara til að prófa varaleiðir og höfnun á röngu landi, hnitum og tvíræðni án veitukalla.

## Valfrjáls þýðing á íslensku

Án þýðingarþjóns birtir sýnin tiltækt íslenskt efni og tengil í frumheimild þegar íslensk þýðing vantar. Íslenska Wikipedia hefur forgang. Þýddir úrdrættir fá merkingu og halda tengli í útgáfu frumheimildar og leyfi hennar. Vinsælir staðir bera sjálfstæð staðarspjöld sem byggja á Wikipediatenglum og Wikidata. Þau eru sótt þegar listinn er opnaður.

Valfrjálsi þýðingarlesarinn styður staðbundin Marian-líkön á CPU og Azure Translator sem óháða varaleið með fyrirliggjandi F0-aðgangi. Hann vinnur með stutta opinbera heimildaúrdrætti í takmörkuðum skömmtum. Óbreyttur texti, breyttir tölustafir og brottfall verndaðra sérnafna valda höfnun. Þýðingar með samþykktum formathugunum nýtast úr skyndiminni og, með `--translation-cache`, úr staðbundnu SQLite-skyndiminni eftir endurræsingu. Aðeins niðurstöður og hakkgildi textans vistast. Heimildartenglar eru varðveittir í vafranum. [OPUS-MT en→is, Apache 2.0](https://huggingface.co/Helsinki-NLP/opus-mt-en-is) · [CTranslate2 og MarianMT](https://opennmt.net/CTranslate2/guides/transformers.html#marianmt)

Á tölvu með leyfðum niðurhalsaðgangi má útbúa líkanamöppu með CTranslate2 og núverandi samhæfðum PyTorch og Transformers í einangruðu Python-umhverfi. Keyrið eftirfarandi þar. Geymið líkanið utan Git.

```sh
ct2-transformers-converter --model Helsinki-NLP/opus-mt-en-is \
  --output_dir /slod/ad/opus-en-is-ct2 --quantization int8 --copy_files source.spm target.spm
python3 tests/nearby/device-server.py --lan --translation-model /slod/ad/opus-en-is-ct2
```

Keyrslan þarf `ctranslate2` og `sentencepiece`. Fleiri staðbundnar leiðir má skrá með `--translation-pair it=/slod/ad/it-is` og `--translation-pair es=/slod/ad/es-is` ef bein og yfirfarin Marian-líkön fyrir þessi pör eru tiltæk. Valfrjálst `--translation-review` notar staðbundið `reynir-correct` og hafnar niðurstöðu með sterkri ábendingu um rangt fall. Verkfærið breytir textanum aldrei sjálft. Nýjustu prófuðu Python-pakkarnir fyrir þessa valfrjálsu yfirferð nota Python 3.10 eða nýrra. [GreynirCorrect](https://github.com/mideind/GreynirCorrect)

Hýst vélþýðing er óvirk samkvæmt 0 kr. skilyrðinu. Lesþjónustan hafnar eldri `--translation-azure-f0` stillingu áður en lykill er sóttur eða beiðni send. Staðbundnar rannsóknarkeyrslur eru valfrjálsar.

Opnið `/sources/` í Safari. Lesþjónustan `live-discovery.py` tekur við sömu þýðingarstillingum og afhendir `POST /nearby-translate` á sama þjónustusvæði og `/nearby-live`. Látið reverse proxy vísa báðum slóðum í lesþjónustuna við samþykkta einangraða prófun. Berið nöfn, staðhæfingar, dagsetningar og merkingar saman við frumheimildir áður en þýðingaraðgangur er settur í samfellda notkun. OPUS-MT var keyrt í afmörkuðum GitHub Actions-samanburði. Azure-próf bíður fyrirliggjandi F0-lykils.

## Sjálfvirk próf

`browser-matrix.mjs` keyrir sex leitarflokka á sex tilbúnum áfangastöðum við 320, 393, 768 og 1280 px í Chromium. Hún tekur einnig fyrir tómt svar, bilun, eldri gögn og kvótaþrot. Ræsið `python3 tests/nearby/device-server.py` samhliða og keyrið með Playwright í Node-umhverfinu.

```sh
node tests/nearby/browser-matrix.mjs http://127.0.0.1:8765/
```

Þýðingarsamanburðurinn `translation-benchmark.py` notar sömu opinberu dæmin fyrir `opus`, `m2m100`, `hplt`, `nllb` og `qwen`. GitHub Actions framkvæmir hann á venjulegum Linux-keyrslum fyrir opinberu vinnugreinina. Úttakið skráir líkan, útgáfu, tíma, frumheimild, formathuganir og GreynirCorrect-ábendingar. Samþykkt á formathugun er milliniðurstaða. Merking og læsileiki þarfnast samanburðar við frumheimild áður en líkan er valið.

Þegar bæði Geoapify og OpenTripMap skila engum ferskum áhugaverðum stöðum getur lesþjónustan sótt afmarkaða Wikipedia-varaleit fyrir áfangastað með landakóða. Skilyrðin eru skráð Wikidata-tegund, sami ISO-landakóði, samsvarandi hnit og niðurstaða innan leitarsvæðis. Wiki-leitir á staði og gönguleiðir nota sameiginlegt köllunarþak.

`open-data-probe.py` prófar opinbera útgefendur með lesköllum án lykla. Svissnesku leiðalögin sækja að hámarki 6 km, sannreyna feril og nota punkt á ferlinum sem kortatilvísun. Brussel bætir staðfestri vikudagskrá við markaðsspjöld. Toulouse les eingöngu nákvæma eins dags viðburði úr 30 daga glugga. Sögulega úrtakið í prófunarforritinu fer aðeins í prófunarúttak. GitHub Actions keyrir sýnatökuna á opinberu vinnugreininni.

## Viðbótarveitur

Geoapify leiðarprófið reiknar leið milli tveggja valinna opinberra punkta. Prófið athugar samhengi línunnar, fjarlægð, endapunkta og skýrt val á göngu eða hjóli. Prófið losar engin raunveruleg ferðagögn til veitunnar.

```sh
PYTHONDONTWRITEBYTECODE=1 python tests/nearby/route-probe.py \
  --mode hike --start 46.556675,11.765165 --end 46.549250,11.793963
PYTHONDONTWRITEBYTECODE=1 python tests/nearby/route-probe.py \
  --mode bicycle --start 47.774732,9.027492 --end 47.789538,9.0549636
```

Wikimedia-leitarprófið fyrir skráðar leiðir má prófa með `NEARBY_ENABLE_WIKI_TRAILS=1` á lesþjónustunni þegar kvótaskilyrði leyfa. Það krefst ótvíræðrar tegundar og samsvarandi hnita á Wikipedia og Wikidata. Kortamerkið er tilvísunarpunktur og heimildin fylgir. Gagnaleið er sjálfgefið óvirk meðan samfelld raunprófun hennar bíður.

OpenAgenda-lesarinn tekur við JSON-lista í `NEARBY_OPENAGENDA` á þjóninum. Skrá þarf opinbert dagskrárauðkenni `uid`, `country`, `lat`, `lon`, `radius_m`, útgefanda í `publisher` og staðfest `license` með gildinu `Licence Ouverte 2.0`. Bæta má við yfirfarinni dagskrá án breytinga á appkóðanum. Geymið engan lykil í stillingunni. Raunprófun í skýjaumhverfinu fékk CONNECT 403. [OpenAgenda JSON-útflutningur](https://developers.openagenda.com/en/evenements/export-json/)

### Semja fróðleik úr staðfestum staðreyndum

`grounded-writing.json` geymir fjögur afmörkuð efnisverkefni úr fyrri þýðingarsýnum, frumheimildir og yfirfarna íslenska texta. `grounded-writing.py ami` og `grounded-writing.py qwen3` bera saman samningu sömu sýna á CPU með `torch`, `transformers` og `reynir-correct`. GitHub Actions keyrir bæði líkön án þjónustulykils. Mat á tölum og efnisorðum gefur vísbendingar. Læsileiki og merking eru yfirfarin við frumheimildir áður en nokkuð er vistað sem yfirfarið.


### Sameiginlegur fróðleiksgrunnur

`nearby-knowledge.json` geymir yfirfarinn íslenskan fróðleik, staðfest Wikidata-auðkenni, flokk, land, dagsetningu yfirferðar og frumheimildir. `section` er tómt fyrir staðarspjald. Fyrir áfangastað skal nota samþykkta kaflafyrirsögn. Íslensk Wikipedia hefur forgang í fróðleiksköflunum og sami grunnur nýtist bæði staðaspjöldum og kennileitum. Sést engin örugg samsvörun heldur venjuleg uppgötvun áfram.

```sh
python3 tests/nearby/knowledge-base.py prepare --area fr,43.6767,4.6278
python3 tests/nearby/knowledge-base.py prepare --search-result /tmp/opid-leitarsvar.json
python3 tests/nearby/knowledge-base.py merge /tmp/yfirfarid.json
```

Hnitaleitin notar opin Wikimedia-gögn og takmarkast við fjóra umsækjendur eftir nálægð og merkimiðum. `--search-result` tekur opinbert lesþjónustusvar með `items` úr hvaða undirflokki sem er og tekur eingöngu út nafn, flokk, heimild og gilt auðkenni. Codex sannreynir auðkenni og frumheimildir og semur íslenskan texta áður en útbúin er yfirfarin JSON-færsla. `merge` sannreynir lögun, dagsetningu og samþykktar upprunaslóðir og uppfærir útgáfuskrána atómt. Sami texti er endurnýttur á milli notenda og keyrslna með einni afmörkuðu lesbeiðni á vafrasetu. Nýjar færslur eru yfirfarnar á vinnugrein. Kóðinn hefur enga sjálfvirka hýsingu, veituáskrift eða greiðsluleið.

### Opinber gögn í biðröð og samanburður á Free-líkönum

Til að safna opinberum færslum sem þegar birtast úr staðaleit má ræsa einangruðu lesþjónustuna með staðbundinni SQLite-skrá. Gagnasöfnun fylgir staðaleit að völdum áfangastað. Skráin geymir upprunatengil, nafn, flokk og valfrjálst Wikidata-auðkenni. Samþykkt efni fer áfram gegnum yfirferð og `merge`.

```sh
python3 tests/nearby/live-discovery.py --knowledge-evidence /tmp/nearby-evidence.sqlite3
python3 tests/nearby/knowledge-base.py prepare --queue /tmp/nearby-evidence.sqlite3
```

`hosted-writing-benchmark.py` metur föstu opinberu sýnin með GreynirCorrect, talnaathugun, efnisathugunum og óháðri yfirferð. Venjuleg keyrsla sendir engin köll. Fyrir raunpróf þarf sérstakan Free-aðgang án greiðslutengingar. Virk notkunarmörk þarf að staðfesta í stjórnborði veitunnar áður en keyrt er. Færið lykla í Codex Cloud Secrets og stillið afmarkaðan HTTPS-netaðgang fyrir samsvarandi lén.

- Gemini notar `GEMINI_API_KEY` úr óreikningsbundnu Free-verkefni í Google AI Studio og `generativelanguage.googleapis.com`. [Nýir lyklar](https://aistudio.google.com/apikey) · [Gjaldtaka](https://ai.google.dev/gemini-api/docs/billing)
- Groq notar `GROQ_API_KEY` úr Free-verkefni í Groq Console og `api.groq.com`. [Nýir lyklar](https://console.groq.com/keys) · [Mörk](https://console.groq.com/docs/rate-limits)
- Cloudflare notar `CLOUDFLARE_API_TOKEN` og `CLOUDFLARE_ACCOUNT_ID` af Workers Free-reikningi og `api.cloudflare.com`. Notið Workers AI REST API-sniðmátið á afmörkuðum reikningi. Sé sérsniðinn lykill búinn til birtir Cloudflare kröfur um bæði Workers AI Read og Edit. [Uppsetning REST API](https://developers.cloudflare.com/workers-ai/get-started/rest-api/)

```sh
python3 tests/nearby/hosted-writing-benchmark.py --verified-free gemini --budget-file /tmp/nearby-ai-budget.sqlite3
```

Bætið `--verified-free groq` eða `--verified-free cloudflare` við fyrir staðfesta Free-reikninga. Notið sömu SQLite-skrá í öllum keyrslum til að verja þakið sem er fjórar fyrirfram fráteknar beiðnir fyrir hverja veitu á UTC-sólarhring. Kóðinn stöðvar við fyrsta ófullnægjandi HTTP-svar og notar engar gjaldskyldar varaleiðir. Stillingin staðfestir að stjórnandi hafi kannað óreikningsbundinn Free-reikning. Lyklar sjálfir segja ekkert um greiðslustöðu. Prófunarforritið er aðskilið frá appinu.

Vistið raunprófsúttak í staðbundna JSONL-skrá. Að lokinni yfirferð á frumheimild og texta má nota `--select-results` með `--approved-digests` sem vísar í JSON-fylki af samþykktum svarauðkennum. Valið notar næsta svar sem hefur nákvæmlega samþykkt auðkenni og stenst talna- og efnisathuganir. Engin netköll fylgja valinu.

#### Cloudflare-þýðingarpróf

Nota má `--task translate` til að prófa Gemma 4 26B A4B IT með fjórum áður notuðum frumtextasýnum á ensku, frönsku, spænsku og japönsku. Prófið notar sömu staðreynda- og talnavarnir og fyrri þýðingarsamanburður og skráir málfarsathugasemdir, svartíma og tiltæka táknanotkun. Veljið `--verified-free cloudflare` aðeins eftir að Workers Free hefur verið staðfest á viðkomandi reikningi. Þýðing og samning deila fjögurra kalla daglegu þaki í sömu gagnaskrá.

```sh
python3 tests/nearby/hosted-writing-benchmark.py --task translate --verified-free cloudflare --budget-file /tmp/nearby-ai-budget.sqlite3
```

Supabase Edge Function Secrets eru aðgengileg inni í Supabase Edge Runtime. Þau birtast sjálfkrafa hvorki í Codex Cloud né í lesþjónustunni. Prófun úr Codex þarf eigin serverstillingu fyrir sömu leyndarmál og afmarkaðan HTTPS-aðgang að `api.cloudflare.com`. Setjið leyndarmál í umhverfisstillingar, fjarri vafra og Git. [Supabase Edge Function Secrets](https://supabase.com/docs/guides/functions/secrets) · [Cloudflare Workers Free](https://developers.cloudflare.com/workers-ai/platform/pricing/)
