# Katalog specialistů

Kdo se v panelu `/review` zapíná a kdy. Vytažené ze `SKILL.md`, protože je to referenční katalog k nahlédnutí při sestavování panelu, ne text, který se čte v každém běhu. Texty zadání pro agenty drží [`briefs.md`](briefs.md) – s jedinou výjimkou, zadáním pro *Agentní infrastrukturu*, které stojí tady; proč, je napsané u něj.

- [Pracovní specialisté](#pracovní-specialisté)
- [Doménoví specialisté](#doménoví-specialisté)
- [Zadání pro Agentní infrastrukturu](#zadání-pro-agentní-infrastrukturu)

Specialisté se vybírají **podle toho, čeho se soubory v rozsahu týkají**, ne podle typu projektu. Obsahový projekt tedy nedostane specialisty na kód, web dostane obojí. Neposílej agenta na hledisko, ke kterému v rozsahu není co prověřovat.

## Pracovní specialisté

Ptají se, jestli je to správně:

| Specialista | Ptá se | Zapíná se, když v rozsahu je | Typ |
|---|---|---|---|
| **Korektnost** | dělá to, co má, scénář po scénáři? | jakýkoliv kód; v rozsahu bez kódu návrh v `docs/` – požadavky, scénáře, architektura | – (vestavěné `/code-review`); v rozsahu bez kódu vlastní agent `general-purpose` (`SKILL.md`, Fáze 2) |
| **Bezpečnost** | dá se to zneužít? | kód, který zpracovává vstup, autorizuje, pracuje s daty uživatelů nebo sahá ven, **a vždy změna manifestu nebo lockfile závislostí**; v rozsahu bez kódu návrh, který se dotýká oprávnění, guardů nebo citlivé oblasti | – (vestavěné `/security-review`); vlastní agent navíc `general-purpose`, v rozsahu bez kódu jen on (`SKILL.md`, Fáze 2) |
| **Data a stavy** | migrace, konzistence, souběh, idempotence | datový model, migrace, stavový automat, fronta, plánované úlohy | `general-purpose` |
| **Provoz a chyby** | co se stane, když to spadne? | volání cizích systémů, I/O, dlouhé operace, cokoliv s timeoutem | `general-purpose` |
| **Testy** | co není pokryté a které testy jsou falešně zelené? | jakýkoliv kód, u kterého projekt má `test` v kontraktu příkazů | `general-purpose` |
| **Agentní infrastruktura** | co běží mimo permission systém a co si to pouští? | `.claude/settings*.json`, hooky, `.mcp.json`, `allowed-tools` ve skillech, `.semgrep/`, cokoliv v `.claude/` | `general-purpose` |

## Doménoví specialisté

Ptají se, jestli to drží předpis. Každý je jedna sada z `~/Context/`:

**Většina jich nic nespouští** – měří text proti textu, takže jedou na `reader` a odrážka o `evidence` pro ně neplatí (viz [`briefs.md`](briefs.md)). Tři výjimky mají `general-purpose`, protože jejich předmět leží mimo čtení souborů: `Coding/quality.md` ověřuje kontrakt příkazů a CI, `Analytics/` a `Advertising/` sahají na běžící měření a na cizí reklamní účty.

| Sada | Kdy se aplikuje | Typ |
|---|---|---|
| `Coding/coding.md` | jakýkoliv kód, migrace, konfigurace, CI | `reader` |
| `Coding/modeling.md` | datový model, stavy a přechody, guardy a autorizace, tvar API, napojení na vnější systém, konfigurace a dědění (**navíc** k `Coding/coding.md`) | `reader` |
| `Coding/architecture.md` | vrstvy a jejich hranice, cesta k datům, transakce kolem cizích volání, souběh, běhy na pozadí – a u projektu, který je v `CLAUDE.md` vedený jako **aplikace**, i kontrolní seznam *Minimum hotové aplikace* (**navíc** k `Coding/coding.md`) | `reader` |
| `Coding/quality.md` | kontroly kvality, kontrakt příkazů, CI, testovací infrastruktura, závislosti (**navíc** k `Coding/coding.md`) | `general-purpose` |
| `Web/web.md` | webové rozhraní – šablony, komponenty, styly, stránky; jsou-li v rozsahu strukturovaná data nebo `og:image`, i `Web/metadata.md`; je-li v rozsahu konfigurace serveru nebo buildu, přesměrování, `robots.txt`, sitemapa, chybové stránky, technika cookie lišty, i `Web/server.md` | `reader` |
| `Web/admin.md` | administrace, backoffice, interní nástroj (**navíc** k `Web/web.md`, ne místo něj) | `reader` |
| `Analytics/` | implementace měření – GTM kontejnery a jejich export, dataLayer pushe, měřicí kódy v šablonách, CMP a consent (**navíc** k `Web/web.md`) | `general-purpose` |
| `Advertising/` | vedení placených kampaní – struktura účtu, biddovací strategie, konverzní akce jako vstup pro bidding, kreativy a cesta po prokliku (měřicí stranu téhož drží `Analytics/`) | `general-purpose` |
| `Text/text.md` | souvislé české texty – dokumentace, obsah stránek, články, newslettery (o textech v rozhraní rozhoduje `Text/copy.md`). **Tři pravidla jeho sekce *Stylistika* mají užší rozsah** – vyhýbání se pomlčkám, závorkám a středníkům, neopakování slova blízko sebe a vyhýbání se opisnému pasivu neplatí na interní pracovní text, na autorský hlas ani na mikrocopy, takže se v `docs/` projektu nehlásí; rozsah čti v té sekci, ne z tohohle řádku. Katalog konkrétních obratů k němu je `Text/phrases.md` | `reader` |
| `Text/copy.md` | texty v rozhraní – popisky tlačítek a polí, stavy, chybové hlášky, potvrzování, prázdné stavy, texty u částek a dokladů (**navíc** k `Web/web.md`, který řeší stránku jako celek) | `reader` |
| `Text/typography.md` | česká sazba čehokoliv psaného česky – interpunkce, mezery, čísla, data, výčty (**navíc** k `Text/text.md`, ale platí i tam, kde souvislý text nevzniká) | `reader` |
| `Text/english/` | texty psané anglicky – `text.md`, `czenglish.md` a `typography.md` jako rozdíly proti české bázi, takže se čtou **spolu s** `Text/text.md` a `Text/typography.md`; co z báze neplatí, říká začátek každého z nich | `reader` |
| `Design/design.md` | vizuální výstupy – grafika, barevné systémy, práce s písmem, cokoliv, u čeho se rozhoduje o čitelnosti a kontrastu (sazbu znaků drží `Text/typography.md`) | `reader` |
| `Design/slides.md` | promítané prezentace (**navíc** k `Design/design.md`) | `reader` |
| `Training/training.md` | obsah školení a kurzů – osnovy, lekce, cvičení, materiály (**navíc** k `Text/text.md`: text řeší, jak je to napsané, training to, jak je to postavené) | `reader` |
| `Legal/legal.md` a téma z jeho bloku *Kdy si co načíst* | dokumentace nebo kód, které se opírají o právní úpravu – cookie lišta a souhlas, zpracování osobních údajů, obchodní sdělení, lhůta, náležitost dokladu, povinnost vůči spotřebiteli, retenční doba. Měří **soulad s požadavky v tématu a doložení**: má tvrzení doslovnou citaci, číslo paragrafu nebo článku, odkud to je (primární zdroj proti reprodukci) a míru jistoty? Nezávazná metodika jako opora právního stavu je nález | `reader` |

`~/.claude/standards/worktree.md` mezi sadami schválně není – popisuje layout repozitáře, ne pravidla pro zdrojové soubory. Ze stejného důvodu tu není `Organizations/` ani `Brand/`: **je to korpus, ne metodika.** Korpus říká, jak to je (kdo Honza je, s kým pracuje), ne jak se to má dělat – nedá se proti němu auditovat, protože nemá prověřitelná pravidla. Soulad textu s brandem je posouzení, ne kontrola; na to je `/oponent`.

## Zadání pro Agentní infrastrukturu

Tenhle specialista má **vlastní zadání**, protože proti němu nestojí žádná doménová znalost v `~/Context/`, a tedy ani nic, proti čemu by měřil doménový specialista:

```
Prověř konfiguraci agentní vrstvy projektu. Ptáš se na jedinou věc: co z tohohle
běží mimo permission systém a co si to pouští?

Hooky se totiž na povolení neptají – spustí se samy, s právy uživatele, a jejich
obsah nikdo neschvaluje. Zatímco na příkazy projektu existuje souhlasový
mechanismus (`~/.claude/hooks/verify.sh --allow`), na tenhle adresář žádný není.

U KAŽDÉ POLOŽKY ODPOVĚZ:
- Hook: kdy se spouští, co spouští, odkud bere binárku (PATH? node_modules
  z tohohle repa? absolutní cesta?), s jakým cwd, a co se stane, když selže –
  maskuje si návratový kód (`; true`, `|| true`)?
- MCP server: kam posílá data, čím se autentizuje, kde má tajemství.
- `allowed-tools` skillu: potřebuje opravdu všechny, které jmenuje? Má Bash
  nebo zápis tam, kde stačí čtení?
- Nastavení oprávnění: co je povolené plošně a co by povolené být nemělo.
- Cokoliv, co se spouští automaticky nad obsahem, který přišel zvenčí.

Nález musí mít konkrétní zneužití: kdo co udělá → co se stane. „Hook by mohl být
nebezpečný“ není nález; „soubor .claude/settings.local.json spouští po každé
editaci npx z node_modules tohohle repa, takže kdokoliv s právem zápisu do
package.json spustí libovolný kód“ nález je.

Položku, kterou projekt nemá, uveď s „v rozsahu se nevyskytuje“ a položku bez
zneužití s „bez nálezu“ – obojí je stejně platná odpověď jako nález.
```
