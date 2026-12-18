# Jak se čte transcript aktuální session

Mechanika hledání a čtení nahrané konverzace. Stojí mimo jednotlivé skilly, protože ji potřebuje víc než jeden – `/end` z ní vytěžuje dohody, `/skill` to, co se při ladění skillu vyladilo, `/learn` z přepisů všech sessions projektu cestu, která vedla k jeho závěrům. Co se z transcriptu **vytěžuje**, drží každý z nich sám; tady je jen to, jak se k němu vůbec dostat.

**Nepracuj jen s tím, co máš právě v kontextu.** Prošla-li session kompaktací, je první polovina konverzace pryč – a přesně v ní bývá to, co hledáš.

## 1. Najdi soubor

Leží v `~/.claude/projects/<working-directory-slug>/<session-id>.jsonl`, kde slug vznikne z absolutní cesty nahrazením `/` a `.` pomlčkami (`/Users/honza/Projects/Score` → `-Users-honza-Projects-Score`).

**`<session-id>` si vezmi z cesty ke scratchpadu**, kterou máš v systémovém promptu – je v ní jako **předposlední** komponenta – cesta končí na `/scratchpad`, takže id je adresář nad ním (`…/-Users-honza-Projects/<session-id>/scratchpad`). **Novější tvar cesty id nenese** – předposlední komponenta je jen číslo (`/private/tmp/claude-501/s/398408224874/scratchpad`); pak id drží proměnná prostředí `CLAUDE_CODE_SESSION_ID`. Bez ověření zůstává, jestli ji `/clear` přepíše na nové id, proto id z ní vždycky ověř tím, že transcript s tím jménem existuje a obsahuje tvoji konverzaci.

**Platí jedině cesta ke scratchpadu, ne libovolná cesta pod `/private/tmp` s podobným tvarem.** Vedle scratchpadu tam leží i adresář s výstupy subagentů (`…/<session-id>/tasks/…`) a ten nese **id session, se kterou proces startoval** – po `/clear` tedy id některé předchozí session téhož projektu, protože `/clear` mění id session, ale ne adresář úloh. Kdo id vezme odtamtud, sáhne po cizím transcriptu a nic mu to neřekne – oba soubory existují a oba se parsují.

**Nesahej po naposledy modifikovaném `.jsonl` v tom adresáři.** Nad jedním projektem běžívají dvě session naráz a ta druhá do svého souboru zapisuje taky – heuristika pak ukáže na cizí konverzaci, kterou vytěžíš místo své vlastní. Zbude-li ti opravdu jen tahle cesta, **ověř obsah** proti tomu, co si z konverzace pamatuješ, dřív než z něj cokoliv vytěžíš.

**Hledáš-li všechny sessions projektu, ne tu svoji**, ber každý `.jsonl` přímo ve slugu projektu i ve slugu každého jeho podadresáře – session spuštěná v podadresáři má vlastní slug (`…-Klient-Projekt` vedle `…-Klient-Projekt-Podprojekt`) –, kromě vlastní session. Přepisy subagentů leží zvlášť v `<session-id>/subagents/`; jejich zprávy rodičovské session jsou v rodičovském přepisu, takže se nečtou podruhé.

## 2. Přečti ho od úplného začátku

Zajímají tě uživatelovy prompty i tvoje odpovědi – a k nim **výstupy volání nástrojů**, ve kterých u měřicí nebo datové session leží celá podstata; které a proč, drží bod 3.

U dlouhé session (řádově stovky kB a víc) na to pošli subagenta, ať ti kontext nesnědla surová data – předej mu cestu k souboru a to, co hledáš, a nech si vrátit strukturovaný výtah. Pošli ho na **výchozím modelu session s `medium`** (`~/.claude/standards/delegation.md`, *Model a effort podle úkolu*), **ne na nejlevnějším**. Vypadá to jako výtah podle seznamu, ale není: agent musí poznat, která dohoda později přestala platit, odlišit rozhodnutí od nápadu a korekci od zaváhání. Levný model tohle splete a **jeho chybu nepoznáš, aniž bys přečetl celý transcript sám** – tedy přesně tu práci, kvůli které jsi ho poslal.

**Rozděl práci tak, aby se chyba agenta poznala levně: agent dělá úplnost, ty děláš ověření.** Nech si od něj vrátit **každou** položku, kterou najde, a k ní doslovnou citaci s číslem řádku – prázdný výtah, protože hledané v session nezaznělo, je stejně platný výsledek – a filtrování, zařazení i ověření proti dokumentaci si nech v hlavní session. Agent totiž spolehlivě pozná, že se o něčem mluvilo; nepozná ale, jestli je to skutečně ta věc, kterou hledáš, a jestli to pořád platí. S doložením se obojí ověří grepem; bez něj jen tím, že si ten transcript přečteš.

**Jsi-li sám ten subagent, nedeleguj dál a ověření si nech.** Dělení „agent dělá úplnost, ty děláš ověření“ platí pro hlavní session, která transcript nemá v ruce. Poběží-li celý úklid nebo celá revize v subagentovi, je ten agent zároveň čtenář i ověřovatel: vnuk by načítal totéž co on a jeho nález by šel nahoru přes prostředníka (`~/.claude/standards/delegation.md`, *Velké průzkumné úkoly deleguj*). **Citace s číslem řádku u každé položky zůstává povinná i tehdy** – rodičovská session podle nich ověřuje grepem, aniž transcript sama čte.

**Do zadání patří pokyn hlásit, co se v session rozhodlo dvakrát.** Dlouhá session totéž často rozhodne podruhé jinak a agent vytáhne to první. Nech si u položky vracet **poslední platný stav** v rámci té session a k tomu značku, že k obratu došlo, i s tím, co platilo dřív – a nejde-li to rozhodnout, ať to napíše, místo aby jednu verzi vybral.

## 3. Pasti ve formátu

**První řádek nemusí mít `timestamp`.** Na začátku souboru stojí meta záznamy (`last-prompt`, `mode`, `permission-mode`, `atis-latch`), které to pole nenesou, takže `head -1 | .timestamp` vrátí `None` – a kdo z toho času počítá základ session, počítá z ničeho. **Ber proto první řádek, který ho vyplněný má:**

```sh
jq -r 'select(.timestamp) | .timestamp' <transcript> | head -1
```

**Session po `/clear` začíná záznamem `/clear`, ne první zprávou.** `/clear` nepokračuje ve starém souboru: založí novou session s vlastním id a vlastním `.jsonl`, takže konverzace před ním v transcriptu **není**. Nový soubor ale otevírá sám záznam `<command-name>/clear</command-name>` a za ním upozornění k lokálnímu příkazu a přílohy s kontextem – všechno o pár sekund dřív než první uživatelův prompt. **První `timestamp` proto nejde brát jako začátek konverzace a porovnávat s tím, kdy začala tvoje práce:** vyjde o chvilku dřív a svádí k závěru, že transcript sahá před `/clear` a v kontextu ti část chybí jako po kompaktaci. Nechybí. Kompaktaci pozná jen záznam s `"isCompactSummary": true`; nemá-li ho soubor, máš v kontextu celou session.

**Podstata může ležet ve výstupech nástrojů, ne v textu odpovědi.** Uživatelovy prompty a textové bloky odpovědí jsou jen část konverzace: naměřená čísla, odpovědi cizích systémů a výsledky dotazů se vracejí jako **výsledky volání nástrojů**, uložené v záznamech `type: "user"` jako blok `tool_result`, kde jméno nástroje nese odpovídající `tool_use` v předchozí odpovědi. Session, která dělala datovou analýzu, má tedy podstatu tam.

**Čti je selektivně podle jména nástroje.** Dělítko je, jestli výstup nese obsah, který nikde jinde není: `Bash`, MCP dotazy, **zprávy subagentů (`Agent`, `Task`; u agenta na pozadí jinudy, viz níž) a stažené stránky (`WebFetch`, `WebSearch`)** ano – u session s panelem specialistů leží podstata právě ve zprávách agentů. `Read`, `Grep` a `Glob` ne: jejich výstupem je obsah souborů, který si přečteš přímo ze zdroje, a číst ho z transcriptu by u velkého souboru nafouklo vstup mnohonásobně.

```sh
jq -rs '(map(select(.type=="assistant") | .message.content[]? | select(.type=="tool_use") | select(.name|test("^(Bash|Agent|Task|WebFetch|WebSearch|mcp__)")) | .id) | unique) as $ids
  | map(select(.type=="user") | .message.content[]? | select(.type=="tool_result") | select(.tool_use_id as $i | $ids | index($i)) | .content)
  | .[] | if type=="string" then . else (.[]? | .text? // empty) end' <transcript>
```

**Zpráva agenta puštěného na pozadí ve výsledku jeho volání není.** Volání `Agent` vrátí jen „Async agent launched“ a oznámení o dokončení (`<task-notification>`) jen odkaz na předání. Zpráva sama přijde jako samostatná zpráva `<agent-message from="…">` s `[Subagent hand-back]`, uložená jako `type: "user"` nebo `queue-operation` – a celá leží i v `<session-id>/subagents/agent-<id>.jsonl` jako volání `SubagentHandback`. Kdo čte jen výsledky `Agent`, přijde právě o audity, na kterých stojí závěry.

**Velký výstup nástroje je v transcriptu uříznutý stejně jako v kontextu.** Nese jen náhled a vsuvku `Full output saved to: <cesta>`; plná verze leží v `tool-results/<id>.txt` vedle transcriptu. **Transcript tedy není nadmnožina kontextu ve všem** – navíc má jen to, co vyhodila kompaktace, kdežto tuhle díru mají oba stejnou. U session, která měřila nebo se ptala cizího systému, tam bývá celá podstata. `skills/end/scripts/extract.py inventory` ty cesty vypisuje.

**Bloky myšlení (`thinking`) a obrázky se nečtou vůbec** – u myšlení to není volba, ale vlastnost formátu: v transcriptu je zapsané **prázdné**, takže ten obsah tam není. Snímek obrazovky se z transcriptu vytěžit nedá. Kde na nich něco viselo, je to **mez vytěžení a musí se přiznat**, ne dopočítat.

**Zprávy poslané uprostřed rozepsané odpovědi nejsou uložené jako `type: "user"`**, ale jako `type: "queue-operation"` s `operation: "enqueue"` a textem v poli `content`. Kdo filtruje jen `type=="user"`, tiše o ně přijde – a přitom to bývají důležité dovětky („ještě ať to udělá i…“). Vytáhni je vždy taky:

```
jq -r 'select(.type=="queue-operation" and .operation=="enqueue") | .content' <transcript>
```

**Do téhož typu se ukládají i předané zprávy subagentů (`<agent-message`) a oznámení `<task-notification>`** – uživatelovy dovětky to nejsou, takže je z výstupu odfiltruj, nebo je čti jako zprávy agentů.

**Táž past hrozí u `type: "attachment"`, a je horší, protože vypadá jako příloha.** Zpráva, kterou uživatel poslal jako zařazený příkaz, se ukládá jako `attachment` s `type: "queued_command"` a **textem v poli `.prompt`**, ne v `.content`.

```
jq -r 'select(.type=="attachment") | .attachment | select(.type=="queued_command") | .prompt' <transcript>
```

Nejsi-li si jistý, že máš všechno, projdi si rozložení `.type` v souboru a ověř, že jsi nic nevynechal:

```
grep -o '"type":"[a-z_-]*"' <transcript> | sort | uniq -c
```
