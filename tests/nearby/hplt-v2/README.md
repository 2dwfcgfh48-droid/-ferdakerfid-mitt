# HPLT v2.0 · Enskir ferðatextar á íslensku

Prófað 3. desember 2026 fyrir Ferðakerfið mitt. Fyrra HPLT-prófið í verkefninu náði til þriggja enskra sýna á v1.0. Hér er prófuð ný útgáfa á 20 nýjum dæmum. Sýnin ná til samgangna (4), gistingar (3), matar (3), sögu (3), áhugaverðra staða (3) og afþreyingar (4). [Fyrri prófun](../../../CODEX-STADA.md#raunpróf-þýðinga-og-staðfest-varaleit--1-desember-2026)

## Líkan og mælingar

`HPLT/translate-en-is-v2.0-hplt_opus`, útgáfa `9195d5c2c83740ac82ebfadedb31b41e757e4f2b`, CC BY 4.0. HPLT gefur út MarianNMT-þyngdir og sameiginlegt SentencePiece-orðasafn fyrir inntak og úttak. Prófið notar MarianNMT gegnum PyMarian 1.12.42 með tveimur CPU-þráðum, leit með sex tilgátum og eitt sýni í einu. Báðar skrár voru staðfestar með SHA-256. [Líkanspjald HPLT](https://huggingface.co/HPLT/translate-en-is-v2.0-hplt_opus/tree/9195d5c2c83740ac82ebfadedb31b41e757e4f2b) · [Keyrsluleið HPLT](https://github.com/hplt-project/HPLT-MT-Models/tree/main/v1.0#using-the-models-inferencedecodingtranslation)

Cloud-vinnuvélin fékk `CONNECT 403` við beint niðurhal frá Hugging Face. Raunprófið fór fram á venjulegum Linux-keyrslubúnaði GitHub Actions fyrir opinberu geymsluna. [Raunkeyrsla og prófsönnun](https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt/actions/runs/47194824839)

| Mæling | Niðurstaða |
| --- | ---: |
| Keyrslubúnaður | Linux x86-64, AMD EPYC 7763, Python 3.12.16 |
| Marian-þyngdir og SentencePiece | 309.334.104 bæti (295,0 MiB) |
| Hleðsla og frumstilling líkans | 1,99 sek. |
| Upphitun með einni setningu eftir hleðslu | 0,26 sek. |
| Miðgildi þýðingartíma eftir upphitun | 1,49 sek. á sýni |
| Stysta og lengsta þýðing | 0,72–2,03 sek. |
| Þýðing á öllum 20 sýnunum | 27,91 sek. |
| Hámarksminni ferlisins (RSS) | 1.249 MiB (1,22 GiB) |

Hleðslutíminn mælir smíði Marian-þýðandans eftir innflutning PyMarian og eftir SHA-256-lestur skráa, sem getur hitað skráarskyndiminni. Niðurhal, uppsetning og innflutningur eru utan hleðslumælingar. Upphitun og þýðingar voru mældar í sama ferli. Hámarksminni nær yfir allt Python-ferlið. Þýðingartíminn inniheldur köll í Marian með texta og nær ekki til nets, biðraðar eða gæðamats. [Óbreytt prófúttak](results.jsonl)

## Sjálfvirkar athuganir

- 20 af 20 sýnum skiluðu þýðingu. Öll skilgreind nafnabrot fundust í 20 af 20 með samanburði óháðum stafstöðu. Til dæmis fór `Torre GLòries` í gegn þótt stafstaðan breyttist.
- 17 af 20 varðveittu sömu tölutákn. Það vantaði 6 í M03, 2004 í S02 og 10 í A01. M03 og A01 misstu jafnframt evruverð. Engin ný tölutákn komu fram. Tölutalning jafnar tugabrot með kommu og punkti og staðfestir hvorki merkingu talnanna né réttar tímatengingar.
- 17 af 20 stóðust allar sjálfvirku athuganirnar. Þær meta tölur, evrumerkingar og tilvist nafnabrota. Mánuðir, málfræði, heilar staðhæfingar, skilyrði og nýjar fullyrðingar voru borin saman við frumtexta í efnisyfirferð.

## Mat á íslensku og merkingu

Ég bar hvert svar saman við frumtextann og mat hvort meginatriði, tölur, tímar, nöfn, fyrirvarar og skilyrði héldust, hvort ný merking bættist við og hvort textinn væri tilbúinn til birtingar á íslensku. Ekkert sýni stóðst bæði efnis- og málfarsviðmið til sjálfvirkrar birtingar. Matið er ein yfirferð og hefur ekki fengið óháða málfarsstaðfestingu.

| Sýni | Niðurstaða efnis- og málfarsyfirferðar |
| --- | --- |
| T01 | Nöfn, dagur, tími, verð og sætisbókun héldust. „fer Verona Porta Nuova“ vantar forsetningu og „Sæti bókun er innifalinn“ er rangt mál. |
| T02 | „hættir“ kom í stað „stoppar“ og fyrirvarinn um mögulega niðurfellingu brottfarar vegna vegavinnu varð óskýr. |
| T03 | Verð, plássfyrirvari og aðskilinn hjólamiði héldust. Setning byrjar á enska orðinu „The“ og „reiðhjól miða“ er ranglega skipt. |
| T04 | „vettvang“ og „brottför borð“ skila hvorki skýrum járnbrautarpalli né upplýsingaskilti. Tölur og nöfn héldust. |
| G01 | Innritunar- og símatímar héldust. „Móttakan er ekki með yfir nótt“ skilar ekki því að móttakan sé ómönnuð. |
| G02 | Verð, skattur og dagabil héldust. Afmörkunin „aðeins“ féll brott og uppsetning dagsetningar og verðs þarf lagfæringu. |
| G03 | „By 12:00“ varð „klukkan 12:00“ og öll reglan um gjald fyrir fyrstu nótt við síðbúna afbókun féll brott. |
| M01 | Smakkseðillinn féll brott sem viðfang. Verð, réttafjöldi, aukagjald drykkja og breytingafyrirvari héldust. |
| M02 | „Dish“ varð „fat“, jarðhnetur urðu almennar hnetur og fyrirvarinn um snefilmagn varð almennur fyrirvari um hnetur. |
| M03 | Dagur, tími og meðan-birgðir-endast fyrirvari héldust. Verð og að það gildi um eitt brauð féllu brott. |
| S01 | Heimfærsla á stofnun borgarinnar varð óskýr og „historians“ varð „sérfræðingar“. Ósamkomulag um dagsetningu hélt sér. |
| S02 | Tvö ártöl héldust, en endurbygging og opnun 2004 féllu brott. „Gamla brúna … var lokið“ er rangt fall. |
| S03 | Afrit, ártal og óvissa um glatað frumrit héldust. Setningin um óstaðfesta staðsetningu frumritsins féll brott. |
| A01 | Skilyrðið um tímasettan miða komst til skila á stirðri íslensku. Verðið á aðgangi að görðunum féll brott. |
| A02 | Dagur, tími og 30 mínútur héldust, en „prepaid“ féll brott. Svarið byrjar á „The“ og vantar eðlilega setningagerð. |
| A03 | Lokun lyftu og aðgengi að efri sýningarsal koma fram. „Courtyard“ varð „garður“ og „step-free“ varð „skref-frjáls“. |
| U01 | Tími, lengd og vísun til endurgreiðslu héldust. „The kajak ferð“, „vindurinn velur upp“ og „handbók“ skemma merkingu um vind og leiðsögumann. |
| U02 | Verð og aldursskilyrði héldust. Gönguferðin varð almenn „leiðsögn“ og ráðlegging um gönguskó féll brott. |
| U03 | Vegalengd og hálkuviðvörun héldust, en „Hringrásarleiðin“ skilar ekki því að þetta sé hjólaleið. |
| U04 | Dagur og tími héldust. Fyrirvari um að sjá hvali varð fyrirvari um skoðunarferðir og endurgreiðsluskilyrðið féll brott. |

Röng umorðun gat sett fram fullyrðingu sem frumtextinn studdi ekki. Í U04 var fullyrðingu um tryggingu fyrir því að sjá hvali skipt út fyrir fullyrðingu um hvort skoðunarferðir væru tryggðar. G03 og U04 stóðust vélrænu athuganirnar en misstu bæði skilmála sem geta haft bein áhrif á ákvörðun ferðalangs.

## Ákvörðun

Notandi hefur ákveðið að varðveita prófið og niðurstöðurnar. Þessi HPLT-útfærsla stenst ekki kröfur um sjálfvirka birtingu íslenskra þýðinga. HPLT verður hvorki tengt við appið né sett í hýsingu. Krafan um vandaða sjálfvirka íslensku með 0 kr. rekstrarkostnaði er áfram í gildi og óleyst.

## Tæknilegt mat á keyrslu og hýsingu

- **Forþýðing opinbers efnis.** Marian getur setið í einu staðbundnu CPU-ferli sem þýðir nýjan eða uppfærðan enskan frumtexta í lotum. Geyma mætti yfirfarna íslensku ásamt heimild, leyfi, auðkenni heimildarútgáfu og föstu líkanauðkenni. Þannig gæti kyrrstæða GitHub Pages-síðan sótt yfirfarinn texta án þess að ræsa líkanið í hverri heimsókn. [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
- **Þýðing við beiðni.** Sama líkan þyrfti langt keyrandi HTTPS-þjón á CPU sem hleður Marian einu sinni. Það þyrfti að mæla biðröð og afköst við samhliða beiðnir og skilgreina tímamörk, skyndiminni eftir frumtexta og líkanútgáfu, kvóta og varaleið. Pages sér um kyrrstæðar skrár. Mæld minnisnotkun líkansins rúmast heldur ekki innan 128 MB minnismarka venjulegs Cloudflare Worker. [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) · [Cloudflare Workers-mörk](https://developers.cloudflare.com/workers/platform/limits/)
- **Kostnaður.** Hefðbundna GitHub Actions-keyrslan í þessari opinberu geymslu er gjaldfrjáls samkvæmt gjaldskrá GitHub. Úttakið var lesið úr keyrsluskrá og engin keyrsluviðhengi eða skyndiminni vistuð hjá Actions. CPU-prófið notar opinber líkanagögn án greiðslukorts, þjónustulykils eða ályktunar-API. Rekstrarkostnaður við samfellda hýsingu eða sjálfvirka endurnýjun er óstaðfestur. [Gjaldskrá GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions)

## Endurkeyrsla

Keyrið úr rót verkefnisins, með Python 3.12 á Linux x86-64. Niðurhal þarf beinan aðgang að opinberum skrám Hugging Face og geymslu þeirra. Þyngdirnar eru sóttar sérstaklega og staðfestar með SHA-256 áður en Marian opnar þær.

```sh
hplt_work="$(mktemp -d)"
python3.12 -m venv "$hplt_work/venv"
"$hplt_work/venv/bin/python" -m pip install --only-binary=:all: pymarian==1.12.42
base='https://huggingface.co/HPLT/translate-en-is-v2.0-hplt_opus/resolve/9195d5c2c83740ac82ebfadedb31b41e757e4f2b'
for file in model.en-is.spm model.npz.best-chrf.npz; do
  curl -fLsS --output "$hplt_work/$file" "$base/$file?download=true" || exit 1
done
"$hplt_work/venv/bin/python" tests/nearby/hplt-v2/benchmark.py \
  --model-dir "$hplt_work" > "$hplt_work/results.jsonl"
```

`samples.jsonl` hefur 20 handskrifuð ensk ferðadæmi, 482 orð og 2.726 stafi. Verð, ferðaáætlanir og þjónustuskilmálar í dæmunum eru tilbúið prófunarefni. Sögudæmin prófa varðveislu þess sem frumtextinn segir. Staðreyndir frumtextans sjálfs voru utan prófunar. Úrtakið er afmarkað, fer í einu lagi úr ensku á íslensku og mælir hvorki breytileika milli véla né svarhraða við samhliða álag.
