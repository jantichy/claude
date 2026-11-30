# /end – ať po mně zůstane čisto a jasno

Když je práce u konce a chystáte se sezení opustit nebo nechat zkompaktovat, tíží vás pokaždé totéž: neztratí se něco? Tenhle skill to vyřeší. Přečte si **celý záznam konverzace** – tedy včetně části, kterou už kompaktace z paměti vyhodila –, vytáhne z něj všechno, co se domluvilo, a zapíše to tam, kam to patří. Pak si otočí pohled a hledá druhou věc: co v konverzaci zůstalo viset bez vypořádání.

**Hlavní rozdíl proti ručnímu úklidu je v tom, že si vede evidenci.** Ze záznamu si vytáhne seznam všech míst, kde jste něco napsali, a u každého odškrtne, co se s tím stalo: zapsáno tam a tam, později přebito jiným rozhodnutím, nebo čeká na vaše rozhodnutí. Na konci vám řekne poměr – odškrtnuto 23 z 23. Není to tedy tvrzení „přečetl jsem to celé“, ale číslo, které jde ověřit.

## Co umí

1. **Vytěží konverzaci celou** – i tu část, kterou už kompaktace vyhodila z paměti. Nejdřív si ji očistí od technického balastu: v záznamu je ho devět desetin, takže čtení pak stojí zlomek.
2. **Vede evidenci s odškrtáváním.** Každé místo, kde jste něco napsali, dostane řádek a stav. Nevyplněný řádek znamená nehotový úklid – a to se pozná, protože poměr je v závěru vidět.
3. **Vytáhne ze záznamu osm věcí** – dohody a rozhodnutí (vždy i s důvodem a zavrženými variantami), nová pravidla a konvence, odvedenou práci, vědomě odložené úkoly, postřehy mimo hlavní téma, korekce (platí poslední verze, ne první), nevypořádaná témata a to, co zůstalo rozbité nebo nedodělané.
4. **Dohledá, co propadlo.** Nejčastější ztráta v dlouhé konverzaci není zapomenutý zápis, ale nevypořádané téma: přišla dlouhá odpověď s několika body, vy jste se chytili poloviny a zbytek zůstal bez vypořádání. Nikdo to nezavrhl ani neschválil – jen se to nikdy nedořešilo.
5. **Ověří, že se soubory udržovaly průběžně.** Prochází to z obou stran naráz: od nalezené položky k souboru, kam patří, i od souboru k otázce, co do něj mělo přibýt, i když se o tom nikdo nezmínil. Co chybí, doplní zpětně ve stejné kvalitě, jako by to bylo zapsané v okamžiku, kdy to padlo.
6. **Ptá se i na produktové podklady**, vede-li je projekt – jestli přibyl doklad poptávky, jestli se změnilo, co víme o konkurenci, jestli přibylo riziko, jestli se posunul některý scénář nebo pojem. Jsou to soubory, na které se při běžné práci nesahá, takže tiše zastarávají jako první.
7. **Ptá se na jednu frontu, ne na čtyři.** Všechno, co potřebuje vaše rozhodnutí, projde jedním seznamem seřazeným podle váhy – ať je to nevypořádané téma, nejasné zařazení zápisu, nebo starší dluh, na který u toho narazil.
8. **Uklidí Git** a ověří výsledek, ne že ho předpokládá. Vede-li z odvedené práce zjevné pokračování, vypíše na konci hotový prompt, kterým ho v nové session rovnou spustíte.
9. **Pozná, že končíte uprostřed rozdělané práce.** Zbyla-li fronta nálezů nebo úkolů, změna v půli nebo rozprava s otevřenými otázkami, zapíše do seznamu úkolů všechno, co nová session potřebuje, aby pokračovala, jako by ji nikdo nepřerušil: kde práce leží, co jí musí předcházet, co se už udělalo, každou zbývající položku i s kontextem, variantami a doporučením, co se vyvrátilo a co se rozhodlo. Zápis přečte zpátky, ověří a commitne ještě dřív, než se začne ptát, a v nové session na něj [`/next`](../next/README.md) rovnou naváže. Na konci vám k tomu vypíše hotový prompt – zkopírujete ho, vyčistíte konverzaci a vložíte, a nová session pokračuje bez dalšího vybírání. Ptá se jen tehdy, když na rozdělanou práci ukazuje jen konverzace a nic v souborech – mylně zapsané přerušení by nová session začala rovnou provádět.
10. **Nedojde-li seznam do konce, nabídne přerušení.** Roste-li konverzace do velikosti, ve které už se pracuje pomalu a nepřesně, řekne to a zbývající položky i s tím, co je u nich potřeba rozhodnout, uloží do seznamu úkolů – další session pak pokračuje přesně tam, kde jste skončili, a s čistou hlavou.

## Proč zrovna tenhle

- **Nejdřív se zeptá, pak pracuje.** Na všechno, co musíte rozhodnout vy, se zeptá v jednom zátahu, jednu otázku za druhou, a teprve pak všechno zapracuje sám – mezitím od toho můžete odejít. Na co přijde až při práci, nechá na další kolo otázek.
- **Úplnost se měří, ne tvrdí.** Poměr odškrtnutých míst je číslo, které jde ověřit – a nevyplněný řádek nejde vydat za hotovo.
- **Čte záznam, ne paměť.** Právě v té části, kterou kompaktace vyhodila, bývají uzavřené dohody, o které jde.
- **Nenechá si utéct zprávy poslané uprostřed běhu.** Ty se ukládají jinak než ostatní a kdo je nezná, tiše o ně přijde – a přitom to bývají důležité dovětky.
- **Nevypořádaná témata se probírají hned, ne v závěru.** Kdyby se ptal až nakonec, jste už duchem pryč a odpovíte „to je jedno“. A u každého kandidáta si napřed ověří, jestli se to mezitím nevyřešilo jinudy, protože falešný nález nutí rozhodovat znovu něco, co už rozhodnuté je.
- **Ptá se věcně.** U nevypořádané otázky nabídne skutečné odpovědi, které tehdy byly ve hře, ne obecné „zapsat / odložit“.
- **Nic nezůstane jen ve výpisu.** Co by jinak skončilo jako „mimo rozsah úklidu“, se vyřídí – vypsat to a nechat být je nepřijatelné, protože sezení vzápětí zavřete a položky zmizí s ním.
- **Práci nabídne udělat hned, ne jen zapsat.** Narazí-li na něco, co je potřeba dodělat, třeba v jiném projektu, je první volbou udělat to rovnou v tomhle sezení, dokud je kontext po ruce; zápis do úkolů stojí až vedle.
- **Co je zjevné, opraví rovnou a bez ptaní.** Hotový úkol visící mezi nedodělanými nebo přejmenování, které minulo dvě místa, prostě opraví a vypíše jednou řádkou. Rozhodovat nechává vás jen tam, kde je z čeho vybírat.
- **Zapisuje i důvody.** Samotný závěr bez zdůvodnění je pro příští práci málo – nebude vědět, proč to tak je, a hraniční případy vyhodnotí špatně.
- **Přizná, co nepřečetl.** Do trvalého záznamu o úklidu jde i to, co zůstalo mimo – takže příští sezení nedostane řádek, který se čte jako „uklizeno“, ačkoliv část záznamu nikdo neviděl.
- **Hlásí i čistý výsledek.** Že se nic nedoplňovalo, se řekne nahlas – a bez komentáře k tomu.
- **Verdikt je jednoznačný.** Buď je zapsané všechno a můžete pokračovat, zkompaktovat i odejít, nebo se jmenuje, co tomu brání. Hned potom řekne, co dál: pokračovat v práci, nebo – stojíte-li na hotové větvi – [`/merge`](../merge/README.md).

## Jak se to používá

```
/end        # režim `session`: vytěží sezení, ve kterém stojíte; rozdělanou práci pozná sám
/end break  # totéž a rozdělanou práci zapíše bez rozpoznávání
```

`/end break` nepíšete ručně skoro nikdy: pouští ho skill s dlouhou frontou, když na prahu kontextu přerušení přijmete.

## Ukázka výstupu

```
## Úklid dokončen

Zapsáno: rozhodnutí o řezu skillu do decisions.md, tři odložené body do todo.md.

Ze session je všechno zapsané a ověřené – prompty 23/23, můžeš zavřít session.
```

Přehled ukazuje jen to, co od vás něco chce nebo dopadlo jinak, než mělo – selhanou kontrolu, nepushnutý commit, nepřečtenou část záznamu. Úplný záznam běhu, i s tím, jak se naložilo s každou položkou, zůstává v `done.md`.

## Co nedělá

- **Neposuzuje kvalitu dokumentace.** Ptá se, jestli je v souborech všechno z konverzace – ne jestli se v projektu někdo vyzná. Na to je [`/consistency`](../consistency/README.md).
- **Nedělá revizi projektu.** Testy, linter ani build nepouští proto, aby prověřil cizí práci. To, co sám zapsal, si naopak ověřit musí – pustí na to tu kontrolu projektu, která na zapsané soubory doopravdy sahá, a její výsledek vypíše.
- **Nezakládá potichu chybějící soubory.** Vypíše, které chybí, a nabídne `/project`.
- **Nemerguje.** Je to obráceně: [`/merge`](../merge/README.md) ho pouští sám, takže když končíte hotovou větví, napíšete rovnou jeho.
- **V přerušené práci nepokračuje.** Navazuje [`/next`](../next/README.md) v nové session.

## Jak si ho nainstalovat

Je to snadné, zadejte do svého Claude Code tenhle prompt:

> Jdi na https://github.com/jantichy/claude/tree/main/skills/end a nainstaluj mi ten skill k sobě do `~/.claude/skills/` – celý adresář i s podadresáři. Stáhni k němu z téhož repozitáře na odpovídající místo pod `~/.claude/` i sdílené soubory ze `skills/` a `standards/`, na které jeho soubory odkazují, a definice typů subagentů, které pouští, z `agents/` do `~/.claude/agents/`. Co už u sebe mám, nepřepisuj a ukaž mi rozdíl. Odkazuje-li na jiný skill, zeptej se mě, jestli ho chci taky. Odkazy na soubory, které v repozitáři nejsou, mi vypiš a u každého se zeptej, jestli ho napojit na můj vlastní soubor, nebo odkaz smazat. Nainstaluj mi k tomu i skill `/merge` – nabídku merge na konci vyřizuje on. Zeptej se mě, jak mám uspořádanou dokumentaci projektu – kam zapisuju rozhodnutí a odložené věci –, a odkazy ve skillu tomu přizpůsob. Nakonec mi řekni, co musím doplnit sám.

Skill předpokládá, že má projekt ustálenou dokumentační strukturu – ví, co patří do instrukcí, co mezi rozhodnutí, co mezi odložené věci. Sada, kterou používám já, je popsaná v `standards/structure.md`.

---

### Požadavky a omezení

**Python 3** na očištění záznamu a na kontrolu odkazů – bez něj skill nemá čím měřit pokrytí ani hledat mrtvé odkazy, takže z něj zbude jen ruční vytěžení.

**Git** – bez něj to proběhne, ale odpadne závěrečný úklid repozitáře i porovnání, co se během sezení skutečně změnilo. Sezení se zapíše, ověřitelná stopa po něm nezůstane.

**Z vnitřního přemýšlení a ze snímků obrazovky nepřečte nic.** U přemýšlení to není volba: v záznamu je uložené prázdné, takže tam ten obsah není. Kde na něm něco viselo, přizná to jako mez místo dopočítání. Výpisy ze čtení souborů taky nečte – jejich obsah je v souborech samotných, kde je navíc aktuální.
