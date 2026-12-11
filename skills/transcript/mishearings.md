# Soustavné zkomoleniny

Zkomoleniny, které whisper dělá **opakovaně u kohokoliv**, kdo mluví o daném oboru. Čte se v kroku 3 při stavbě slovníku a doplňuje v kroku 10, než se pracovní slovník smaže.

**Proč to existuje:** slovník `.transcript-glossary.md` se staví pro každý běh znovu z promptu a kontextu projektu, a po dokončení se maže. Zkomolenina, kterou rozpoznávač dělá systematicky, se tak objevuje pořád dokola a pokaždé se na ni přijde znovu – nebo taky ne.

## Jak se to používá

- **Při stavbě slovníku (krok 3)** vezmi jen oddíl, který odpovídá oboru a jazyku nahrávky. Správné tvary z něj patří do `WHISPER_PROMPT` podle téhož klíče jako ostatní termíny: jak často zazní × jak snadno se komolí. **Do promptu jde správný tvar, nikdy zkomolenina** – té by se whisper naučil.
- **Při čištění (krok 9)** slouží jako seznam míst, kde se vyplatí dívat pozorně.
- **Při úklidu (krok 10)**, než smažeš pracovní slovník, sem přenes zkomoleniny, které se v běhu ukázaly jako **soustavné**, a řekni uživateli, že jsi to udělal.

## Co sem nepatří

- **Jednorázový přeslech.** Sem jde jen to, co rozpoznávač dělá systematicky, ne co se jednou nepovedlo kvůli šumu nebo přeřeknutí.
- **Interní žargon a jména konkrétní firmy.** Ta patří do slovníku jednoho běhu; tady by tahala cizí názvy do cizích přepisů.
- **Cokoliv, co se nedá rozhodnout bez kontextu.** Tabulka není seznam náhrad k mechanickému spuštění – rozhoduje vždy věta, ve které slovo stojí. Zvlášť u zkratek, kde se správný tvar liší podle oboru.

## PPC a webová analytika, čeština

| Whisper píše | Správně | Poznámka |
|---|---|---|
| T-Maxka, T-Max | PMax, PMaxka | Performance Max; skloňuje se česky |
| DSPčka | DSAčka | Dynamic Search Ads. **Rozhoduje kontext:** DSP je programatický nákup a existuje taky |
| TPC | CPC | cena za proklik |
| target CPI | target CPA | CPI (cena za instalaci) je z mobilních aplikací, v lead genu nedává smysl |
| nepíklíčíčkář, pípíčkář | PPCčkař | |
| PPTčkám | PPC | |
| výdy | leady | |
| food chase | purchase | konverzní akce v Google Ads |
| kůkino | cookie | |
| srč, sreč | search | vyhledávací kampaně |
| dispely, dispeje | display | displejová síť |
| ESP | USP | unique selling proposition |
| na slepot | naslepo | |
| kampáň | kampaň | |
| Klout, Cloth, Koled, klód | Claude | AI asistent; zkomoleno v různých tvarech i v jedné nahrávce |
| GetMko | GTM | Google Tag Manager, vyslovováno „gé té emko“ |
| GTNka | GTMka | Google Tag Manager, hovorově se skloňuje |
| prefererů, referéru | refererů, refereru | HTTP referer, zdroj návštěvy |
| debug moc | debug mode | ladicí režim GA4 a GTM |
| HREF, HREFs | Ahrefs | SEO nástroj |
| GetSlit | gclid | identifikátor prokliku z Google Ads |
| Kebula | Keboola | datová platforma |
| S-click | Sklik | reklamní systém Seznamu |
| tablu | Tableau | BI nástroj; skloňuje se česky |

## AI a cloud, čeština

| Whisper píše | Správně | Poznámka |
|---|---|---|
| Jiminy | Gemini | model Googlu |
| Out-Out, OFem | OAuth | přihlášení; skloňuje se česky („OAuthem“) |
| igres | egress | odchozí provoz ze sandboxu nebo sítě |
| logsync | log sink | export logů v Google Cloudu |
| dícen | JSON | vyslovováno „džejsn“ |
| kodex | Codex | agent OpenAI. **Rozhoduje kontext:** kodex jako soubor pravidel existuje taky |
| cloud kód, Cloud Code | Claude Code | **Rozhoduje kontext:** Cloud Code je i rozšíření Google Cloudu do IDE |
| antropik, Andromik, Andropik | Anthropic | firma za Claudem |
| Bixvery | BigQuery | |
| Lomeno MCP, Lomano Config, Lomano Premišil | /mcp, /config, /permissions | **„lomeno X“ je slash příkaz** Claude Code – lomítko vyslovené slovem |
| ad dir | /add-dir | slash příkaz Claude Code |
| HD util | hdiutil | nástroj macOS na disky a obrazy |
| v SL2 | WSL2 | Windows Subsystem for Linux |
| S-click | Sklik | reklamní systém Seznamu; skloňuje se česky („Skliku“) |
| eskujelko, kvělek, SPL-ko | SQLko | dotaz v SQL; skloňuje se česky |
| lapičko, aptičku | APIčko | skloňuje se česky |
| jojnovat | joinovat | spojování tabulek |
| enžin | engine | |
| rautuje | routuje | |
| skily | skilly | skilly Claude Code |
| dry ramy | dry runy | zkušební běh dotazu bez provedení, typicky v BigQuery |
| rýtníčko | README | |
| EI agent, PI agent | AI agent | |
| perfil | prefill | fáze zpracování promptu u LLM |
| robot z TXT | robots.txt | |
| PSU Go | pay-as-you-go | platba za využití |
| výjezdkoudu | z VS Codu | editor VS Code; skloňuje se česky |
| Cloudbot | ClaudeBot | crawler Anthropicu. **Rozhoduje kontext:** Cloud bez „bot“ bývá i skutečný cloud |

## Astronomie a dalekohledy, čeština

| Whisper píše | Správně | Poznámka |
|---|---|---|
| ZVOčko | ZWO | výrobce kamer a montáží; skloňuje se česky („ZWOčko“) |
| Lusmanny | Losmandy | montáže a standard rybiny |
| EKV6 | EQ6 | řada montáží Sky-Watcheru; obdobně EQ3, EQ5 |
| MIDE, míde | Meade | výrobce dalekohledů |
| hypersnávská | HyperStar | kamera v primárním ohnisku Schmidt-Cassegrainu |
| váderácká | baaderovská | fólie a filtry Baader |
| hygienci | Huygensy | konstrukční typ okuláru |

## AI a data, angličtina

| Whisper píše | Správně | Poznámka |
|---|---|---|
| Cloud, Claud, close | Claude | AI asistent. **Rozhoduje kontext:** Cloud Run, Google Cloud apod. zůstávají |
| float code | Claude Code | |
| Coursera | Cursor | editor s AI. **Rozhoduje kontext:** Coursera je i vzdělávací platforma |
| content | context | v souvislosti s AI („business context“, „AI context“). **Rozhoduje kontext:** content se v marketingu říká běžně |
| post hoc | PostHog | produktová analytika. **Rozhoduje kontext:** post hoc je i běžné spojení |
| league scoring | lead scoring | |
| context analyst | Cortex Analyst | služba Snowflake |
| LookerML | LookML | modelovací jazyk Lookeru |
| Jason files, Jason | JSON files, JSON | |
| workhouse | warehouse | datový sklad |
