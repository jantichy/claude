"""Regresní testy deterministických skriptů `/end`.

Skript `skills/links.py` existuje kvůli pravidlu nula
(`~/.claude/standards/delegation.md`, *Model a effort podle úkolu*): rozbitý odkaz a mrtvá kotva
jsou mechanické vady a hledat je čtením přes model je ta nejdražší možná cesta.
Skript je tedy **zrychlení** – část práce, kterou dřív dělal agent, se udělá
za zlomek vteřiny a agentovi zbude úsudek.

Testují se oba směry selhání, protože u vynucovací vrstvy je ten druhý horší:

- **propustí, co nemá** – rozbitý odkaz nebo mrtvá kotva projde a `/end`
  ohlásí čisto, které neplatí;
- **zastaví, co nemá** – falešný poplach nad správným textem. Ten se neprojeví
  jako díra, ale jako otrava při běžné práci, a otravnou kontrolu si člověk
  vypne. Nejbohatší zdroj falešných poplachů jsou **bloky kódu**: skilly v tomhle
  repozitáři nesou šablony výstupu, které začínají řádkem `## Úklid dokončen`,
  a ukázky odkazů se zástupnými symboly. Nadpis uvnitř bloku kódu nadpis
  dokumentu není a odkaz uvnitř něj není odkaz.

Nad hlavním průběhem stojí **mutační test**: vyřadí vynechávání bloků kódu
a ověří, že falešný poplach opravdu vznikne. Bez něj by hlavní test zůstal
zelený i tehdy, kdyby ticho nad blokem kódu vznikalo z docela jiného důvodu.

Druhý skript, `extract.py`, existuje z téhož důvodu a nese k tomu ještě jeden:
transcript je z devíti desetin technický balast, takže jeho očištění je úspora
řádu, ne procent. Jeho tiché selhání je ale dražší než u odkazů – **vynechá-li
kategorii, která obsah nese, nikdo to nepozná**, protože výsledek vypadá
úplně. Testuje se proto obojí: že se vynechává jen to, co se vynechávat má,
a že prompty v evidenci nesou jen to, co uživatel skutečně napsal.

Třetí, `prepare.py`, navíc hlásí **signály rozdělané práce**, podle kterých
`/end` bez otázky zapíše přerušený běh. Tady jsou oba směry stejně drahé:
signál, který mlčí, nechá frontu odejít s `/clear`, a signál, který hlásí
cizí nebo už zapsanou práci, vyrobí přerušení, na které `/next` v nové
session rovnou naváže.

Spouští se: python3 -m unittest discover -s tests -q

Jen stdlib.
"""

import datetime
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINKS = ROOT / "skills" / "links.py"
EXTRACT = ROOT / "skills" / "end" / "scripts" / "extract.py"
FINISH = ROOT / "skills" / "end" / "scripts" / "finish.py"
PREPARE = ROOT / "skills" / "end" / "scripts" / "prepare.py"


def load(path, name):
    """Naimportuje modul z cesty – používá se i pro zmutovanou kopii skriptu."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Fixture(unittest.TestCase):
    """Dočasný projekt se dvěma Markdowny; `a.md` se v každém testu přepisuje."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "b.md").write_text("# Béčko\n\n## Druhý nadpis\n", encoding="utf-8")
        self.addCleanup(self.tmp.cleanup)

    def write(self, body):
        path = self.dir / "a.md"
        path.write_text(textwrap.dedent(body), encoding="utf-8")
        return path

    def findings(self, body):
        """Nálezy nad `a.md` jako jeden řetězec, ať se dá hledat podřetězec."""
        module = load(LINKS, "links_under_test")
        return "\n".join(module.check([str(self.write(body))]))


class NajdeVady(Fixture):
    """Směr „propustí, co nemá“ – bez tohohle je zelený výsledek bezcenný."""

    def test_rozbity_odkaz_na_soubor(self):
        self.assertIn("neexistuje", self.findings("[x](chybi.md)\n"))

    def test_mrtva_kotva_v_cizim_souboru(self):
        self.assertIn("není nadpis", self.findings("[x](b.md#takovy-neni)\n"))

    def test_mrtva_kotva_ve_vlastnim_souboru(self):
        body = "# Nadpis\n\n[x](#takovy-neni)\n"
        self.assertIn("není nadpis", self.findings(body))

    def test_nadpis_v_bloku_kodu_neni_kotva(self):
        body = """\
            # Nadpis

            ```
            ## Šablona výstupu
            ```

            [x](#šablona-výstupu)
            """
        self.assertIn("není nadpis", self.findings(body))

    def test_hlasi_cislo_radku(self):
        body = "# Nadpis\n\nprvní\n\n[x](chybi.md)\n"
        self.assertIn(":5:", self.findings(body))


class NehlasiSpravne(Fixture):
    """Směr „zastaví, co nemá“ – falešný poplach je ta horší polovina."""

    def test_existujici_soubor(self):
        self.assertEqual("", self.findings("[x](b.md)\n"))

    def test_platna_kotva(self):
        self.assertEqual("", self.findings("[x](b.md#druhý-nadpis)\n"))

    def test_zastupny_symbol_v_cestě_neni_odkaz(self):
        """`skills/<name>/` je ukázka, ne odkaz – skutečná cesta závorky nenese.

        Doloženo 27. 9. 2026 při zapojení skriptu do `/consistency`: nad celým
        repozitářem to byl jediný falešný poplach ze tří nálezů, a falešný
        poplach je ta horší polovina, protože otravnou kontrolu si člověk vypne.
        """
        self.assertEqual("", self.findings("[`/<name>`](skills/<name>/)\n"))
        self.assertEqual("", self.findings("[x](docs/<project>/plan.md)\n"))

    def test_zastupny_symbol_neumlci_skutecny_nalez(self):
        """Opačný směr: bez závorek se nález hlásit musí, jinak to umlčí vše."""
        self.assertIn("neexistuje", self.findings("[x](skills/name/)\n"))

    def test_ukazka_syntaxe_odkazu_v_backticku_neni_odkaz(self):
        """`[text](cíl)` v backticku je věta o tom, jak se odkaz píše.

        Doloženo 30. 9. 2026 při `/end` v projektu eventoid: session psala
        dokumentaci o kontrole odkazů a skript nad ní ohlásil 4 nálezy, všechny
        falešné – byly to věty o syntaxi.
        """
        self.assertEqual("", self.findings("Píše se `[text](cíl.md)`.\n"))
        self.assertEqual("", self.findings("Platí i `[text](<cíl s mezerou>)`.\n"))

    def test_ukazka_v_delsim_ohraniceni_neni_odkaz(self):
        """Inline kód nesoucí backtick se zapisuje delším ohraničením.

        Vzor, který nepáruje stejný počet backticků, se na `` `x` `` zlomí
        a ukázku nechá nechráněnou. Doloženo 30. 9. 2026 tím, že tahle kontrola
        ohlásila nález nad zápisem vlastní opravy do `done.md`.
        """
        self.assertEqual("", self.findings("Píše se `` `[text](cíl.md)` ``.\n"))

    def test_ukazka_v_backticku_neumlci_odkaz_na_temze_radku(self):
        """Opačný směr: vyjímá se úsek v backticku, ne celý řádek.

        Zahození celého řádku by umlčelo i skutečný odkaz vedle ukázky, a to je
        tišší selhání než falešný poplach – nikde by po něm nezůstala stopa.
        """
        body = "Píše se `[text](cíl.md)`, viz [x](chybi.md).\n"
        self.assertIn("neexistuje", self.findings(body))

    def test_cesta_v_backticku_se_kontroluje_dal(self):
        """Backtick v textu odkazu vyjmutí nespustí – nenese `](`."""
        self.assertIn("neexistuje", self.findings("[`chybi.md`](chybi.md)\n"))
        self.assertEqual("", self.findings("[`b.md`](b.md)\n"))

    def test_kotva_do_sebe(self):
        self.assertEqual("", self.findings("# Živá sekce\n\n[x](#živá-sekce)\n"))

    def test_kotva_s_diakritikou_v_procentech(self):
        """Odkaz zkopírovaný z prohlížeče nese kotvu URL-enkódovanou."""
        self.assertEqual("", self.findings("[x](b.md#druh%C3%BD-nadpis)\n"))

    def test_kotva_z_nadpisu_se_znackami(self):
        """Nadpis se sází s kódem a tučným písmem; slug je ignoruje."""
        (self.dir / "b.md").write_text(
            "## `docs/plan.md` – **plán**\n", encoding="utf-8"
        )
        self.assertEqual("", self.findings("[x](b.md#docsplanmd--plán)\n"))

    def test_odkaz_v_bloku_kodu(self):
        body = """\
            ```
            [x](vubec-nic.md)
            ```
            """
        self.assertEqual("", self.findings(body))

    def test_odkaz_v_bloku_kodu_s_vlnovkami(self):
        body = "~~~\n[x](vubec-nic.md)\n~~~\n"
        self.assertEqual("", self.findings(body))

    def test_vnoreny_plot_neukonci_blok_predcasne(self):
        """Blok otevřený vlnovkami snese uvnitř ohraničení apostrofy."""
        body = "~~~\n```\n[x](vubec-nic.md)\n```\n~~~\n"
        self.assertEqual("", self.findings(body))

    def test_externi_a_absolutni_cile(self):
        body = (
            "[a](https://example.com/x.md) [b](mailto:kdo@example.com)\n"
            "[c](~/.claude/standards/rules.md) [d](/etc/hosts-neexistuje)\n"
        )
        self.assertEqual("", self.findings(body))

    def test_odkaz_na_adresar(self):
        (self.dir / "docs").mkdir()
        self.assertEqual("", self.findings("[x](docs)\n"))

    def test_kotva_do_neMarkdownu_se_neresi(self):
        """V HTML ani ve skriptu se nadpisy nehledají – jiná struktura."""
        (self.dir / "x.html").write_text("<h2>Cosi</h2>\n", encoding="utf-8")
        self.assertEqual("", self.findings("[x](x.html#cosi)\n"))


class Rozhrani(Fixture):
    """Návratové kódy – podle nich se skill rozhoduje, jestli pokračovat."""

    def run_script(self, *args):
        return subprocess.run(
            [sys.executable, str(LINKS), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cisto_vraci_nulu(self):
        done = self.run_script(str(self.write("[x](b.md)\n")))
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertIn("v pořádku", done.stdout)

    def test_nalez_vraci_jednicku(self):
        done = self.run_script(str(self.write("[x](chybi.md)\n")))
        self.assertEqual(1, done.returncode)
        self.assertIn("chybi.md", done.stdout)

    def test_bez_argumentu_vraci_dvojku(self):
        """Prázdné volání je chyba, ne „čisto“ – jinak by mlčky prošlo."""
        self.assertEqual(2, self.run_script().returncode)

    def test_neprecteny_soubor_je_nalez(self):
        done = self.run_script(str(self.dir / "takovy-neni.md"))
        self.assertEqual(1, done.returncode)
        self.assertIn("nelze přečíst", done.stdout)


class Mutace(Fixture):
    """Ověří, že ticho nad blokem kódu vzniká vynecháním bloků, ne náhodou."""

    def test_bez_vynechani_bloku_vznikne_falesny_poplach(self):
        source = LINKS.read_text(encoding="utf-8").replace(
            "        mark = FENCE.match(line)",
            "        mark = None",
            1,
        )
        mutant = self.dir / "links_mutant.py"
        mutant.write_text(source, encoding="utf-8")
        body = "```\n[x](vubec-nic.md)\n```\n"
        findings = load(mutant, "links_mutant").check([str(self.write(body))])
        self.assertTrue(
            findings,
            "vyřazení vynechávání bloků kódu nic nezměnilo – "
            "test nad blokem kódu tedy neměří to, co tvrdí",
        )

    def test_bez_vynechani_ukazky_v_backticku_vznikne_falesny_poplach(self):
        source = LINKS.read_text(encoding="utf-8").replace(
            "            for raw in LINK.findall(without_code_links(line)):",
            "            for raw in LINK.findall(line):",
            1,
        )
        mutant = self.dir / "links_mutant_kod.py"
        mutant.write_text(source, encoding="utf-8")
        body = "Píše se `[text](vubec-nic.md)`.\n"
        findings = load(mutant, "links_mutant_kod").check([str(self.write(body))])
        self.assertTrue(
            findings,
            "vyřazení vyjímání ukázek v backticku nic nezměnilo – "
            "test nad ukázkou syntaxe tedy neměří to, co tvrdí",
        )


class PredfiltrBase(unittest.TestCase):
    """Dočasný transcript a pomocníci; sama netestuje nic, aby se testy nedědily."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.extract = load(EXTRACT, "extract_module")

    def transcript(self, records):
        path = self.dir / "t.jsonl"
        path.write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in records),
            encoding="utf-8",
        )
        return path

    def user(self, text, **extra):
        return {
            "type": "user",
            "message": {"role": "user", "content": [{"type": "text", "text": text}]},
            **extra,
        }

    def tool(self, name, output):
        use = {
            "type": "assistant",
            "message": {
                "role": "assistant",
                "content": [{"type": "tool_use", "id": f"id-{name}", "name": name}],
            },
        }
        result = {
            "type": "user",
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": f"id-{name}",
                        "content": output,
                    }
                ],
            },
        }
        return [use, result]

    def dialog(self, answers, annotations=None):
        """Volání `AskUserQuestion` a odpověď v tvaru, jaký ukládá harness."""
        use, result = self.tool("AskUserQuestion", "Your questions have been answered")
        result["toolUseResult"] = {
            "questions": [],
            "answers": answers,
            "annotations": annotations or {},
        }
        return [use, result]

    def kept(self, records):
        rows = self.extract.load(str(self.transcript(records)))
        kept, _, _ = self.extract.walk(rows)
        return {label: text for _, label, text in kept}


class Predfiltr(PredfiltrBase):
    """Očištění transcriptu: co se vynechá, co zůstane a čím se to doloží."""

    def test_vystup_ctecich_nastroju_se_vynecha(self):
        """Obsah souborů se čte ze zdroje, kde je navíc aktuální."""
        kept = self.kept(
            self.tool("Read", "OBSAH SOUBORU") + self.tool("Grep", "SHODA")
        )
        self.assertNotIn("výstup Read", kept)
        self.assertNotIn("výstup Grep", kept)

    def test_vystup_nesouci_obsah_zustane(self):
        """Výstup shellu a zpráva subagenta nikde jinde nejsou – zmizí se session."""
        kept = self.kept(
            self.tool("Bash", "NAMĚŘENO 42") + self.tool("Agent", "NÁLEZ AGENTA")
        )
        self.assertEqual(kept.get("výstup Bash"), "NAMĚŘENO 42")
        self.assertEqual(kept.get("výstup Agent"), "NÁLEZ AGENTA")

    def test_mysleni_se_vynecha_ale_spocita(self):
        """Bloky myšlení jsou v transcriptu prázdné, takže se čtou naprázdno."""
        records = [
            {
                "type": "assistant",
                "message": {
                    "role": "assistant",
                    "content": [{"type": "thinking", "thinking": ""}],
                },
            }
        ]
        rows = self.extract.load(str(self.transcript(records)))
        kept, counts, _ = self.extract.walk(rows)
        self.assertEqual(kept, [])
        self.assertEqual(
            counts["myšlení"], 1, "myšlení musí být vidět v inventuře jako mez běhu"
        )

    def test_cislo_radku_odpovida_zdroji(self):
        """Bez pravého čísla řádku se citace nedá ověřit a padá doložitelnost."""
        records = [{"type": "meta"}, {"type": "meta"}, self.user("TŘETÍ ŘÁDEK")]
        rows = self.extract.load(str(self.transcript(records)))
        kept, _, _ = self.extract.walk(rows)
        self.assertEqual([(n, t) for n, _, t in kept], [(3, "TŘETÍ ŘÁDEK")])

    def test_zprava_z_fronty_se_neztrati(self):
        """Dovětek poslaný uprostřed odpovědi jde jinou cestou než prompt."""
        records = [
            {
                "type": "queue-operation",
                "operation": "enqueue",
                "content": "JEŠTĚ DODĚLEJ TOHLE",
            }
        ]
        self.assertEqual(self.kept(records).get("ve frontě"), "JEŠTĚ DODĚLEJ TOHLE")


class ZpravyUzivatele(PredfiltrBase):
    """Do evidence jde jen to, co uživatel napsal – ne všechno s jeho rolí."""

    def user_messages(self, records):
        rows = self.extract.load(str(self.transcript(records)))
        return [t for _, t in self.extract.prompts(rows)]

    def test_skutecny_prompt_je_zprava_uzivatele(self):
        self.assertEqual(
            self.user_messages([self.user("ZAPIŠ TO DO TODA")]), ["ZAPIŠ TO DO TODA"]
        )

    def test_vsuvka_harnessu_neni_zprava_uzivatele(self):
        """Výpis skillu a zpráva subagenta mají roli uživatele, ale nenapsal je on."""
        self.assertEqual(
            self.user_messages(
                [self.user("Base directory for this skill: …", isMeta=True)]
            ),
            [],
        )

    def test_notifikace_z_fronty_neni_zprava_uzivatele(self):
        """Do fronty padají i hlášky systému; odškrtávat se nemají."""
        records = [
            {
                "type": "queue-operation",
                "operation": "enqueue",
                "content": "<task-notification>hotovo</task-notification>",
            },
            {
                "type": "queue-operation",
                "operation": "enqueue",
                "content": "[SYSTEM NOTIFICATION] nic",
            },
        ]
        self.assertEqual(self.user_messages(records), [])

    def reply(self, text="Hotovo."):
        return {
            "type": "assistant",
            "message": {
                "role": "assistant",
                "content": [{"type": "text", "text": text}],
            },
        }

    def queued(self, text):
        """Zpráva z fronty v obou podobách: zařazení a doručení."""
        return [
            {"type": "queue-operation", "operation": "enqueue", "content": text},
            {
                "type": "attachment",
                "attachment": {"type": "queued_command", "prompt": text},
            },
        ]

    def test_slash_prikaz_je_zprava_uzivatele(self):
        """Slash příkaz napsal uživatel, i když ho harness zabalí do značek."""
        command = (
            "<command-message>review</command-message>\n"
            "<command-name>/review</command-name>\n"
            "<command-args>branch</command-args>"
        )
        self.assertEqual(self.user_messages([self.user(command)]), ["/review branch"])

    def test_slash_prikaz_bez_argumentu(self):
        command = "<command-name>/end</command-name>\n<command-args></command-args>"
        self.assertEqual(self.user_messages([self.user(command)]), ["/end"])

    def test_vlozeny_obsah_je_zprava_uzivatele(self):
        text = '<pasted_content id="1">dlouhý vložený text</pasted_content>\nshrň to'
        self.assertEqual(self.user_messages([self.user(text)]), [text])

    def test_zabalene_prompty_se_vsechny_spocitaji(self):
        """Tři zprávy – dva slash příkazy a vložený obsah – jsou tři prompty."""
        records = [
            self.user("<command-name>/next</command-name>"),
            self.reply(),
            self.user('<pasted_content id="1">podklad</pasted_content>'),
            self.reply(),
            self.user("<command-name>/end</command-name>"),
        ]
        self.assertEqual(len(self.user_messages(records)), 3)

    def test_vlozky_harnessu_nejsou_zprava_uzivatele(self):
        """Výstup lokálního příkazu, upomínka a hláška hooku nejsou prompt."""
        records = [
            self.user("<local-command-stdout>Set model to X</local-command-stdout>"),
            self.user("<local-command-caveat>Caveat: …</local-command-caveat>"),
            self.user("<system-reminder>pozor</system-reminder>"),
            self.user("<user-prompt-submit-hook>hláška</user-prompt-submit-hook>"),
            self.user("<bash-stdout>výstup</bash-stdout>"),
        ]
        self.assertEqual(self.user_messages(records), [])

    def test_zabaleny_prikaz_z_fronty_se_pocita(self):
        """Slash příkaz poslaný uprostřed odpovědi jde frontou a počítá se jednou."""
        self.assertEqual(
            self.user_messages(self.queued("<command-name>/end</command-name>")),
            ["/end"],
        )

    def test_dve_stejne_odpovedi_jsou_dva_prompty(self):
        """Dvě „ano“ na dvě různé otázky jsou dvě rozhodnutí, ne jedno."""
        records = [
            self.user("ano"),
            self.reply("A ještě tohle?"),
            self.user("ano"),
        ]
        self.assertEqual(self.user_messages(records), ["ano", "ano"])

    def test_dve_stejne_zpravy_z_fronty_jsou_dva_prompty(self):
        """Párování zařazení s doručením nesmí sloučit dvě samostatné zprávy."""
        records = self.queued("ano") + [self.reply()] + self.queued("ano")
        self.assertEqual(self.user_messages(records), ["ano", "ano"])

    def test_opakovane_vlozeny_text_se_nepocita_jednou(self):
        """Týž vložený blok s postupně upraveným textem je pokaždé nový prompt."""
        paste = '<pasted_content id="7">'
        texts = [
            paste + "návrh</pasted_content>",
            paste + "návrh</pasted_content> uprav",
            paste + "návrh</pasted_content> uprav úvod",
            paste + "návrh v2</pasted_content>",
            paste + "návrh v2</pasted_content>",
        ]
        records = []
        for text in texts:
            records += [self.user(text), self.reply()]
        self.assertEqual(len(self.user_messages(records)), len(texts))

    def test_zprava_z_fronty_se_nepocita_dvakrat(self):
        """Fronta ukládá zprávu dvakrát: při zařazení a při doručení."""
        records = [
            {
                "type": "queue-operation",
                "operation": "enqueue",
                "content": "ještě dodělej tohle",
            },
            {
                "type": "attachment",
                "attachment": {
                    "type": "queued_command",
                    "prompt": "ještě dodělej tohle",
                },
            },
        ]
        self.assertEqual(self.user_messages(records), ["ještě dodělej tohle"])

    def test_rozepsany_prompt_se_nepocita_zvlast(self):
        """Harness uloží i verzi před doplněním – a pod jiným promptId."""
        records = [
            self.user("Zhodnoť ten skill"),
            self.user("Zhodnoť ten skill a řekni, co s ním dál"),
        ]
        self.assertEqual(
            self.user_messages(records), ["Zhodnoť ten skill a řekni, co s ním dál"]
        )

    def test_prompt_s_odpovedi_neni_rozepsany(self):
        """Na rozepsanou verzi nikdo neodpovídá; prompt s odpovědí je samostatný."""
        records = [
            self.user("Uprav ten text"),
            self.reply(),
            self.user("Uprav ten text a zkrať úvod"),
        ]
        self.assertEqual(
            self.user_messages(records),
            ["Uprav ten text", "Uprav ten text a zkrať úvod"],
        )

    def test_preruseni_behu_neni_zprava_uzivatele(self):
        """Čte se to jako věta, ale je to záznam o akci, ne obsah k zapsání."""
        self.assertEqual(
            self.user_messages([self.user("[Request interrupted by user]")]), []
        )

    def test_volba_z_dialogu_je_zprava_uzivatele(self):
        """Rozhodnutí z nabídky mívá větší dopad než dovětek v promptu."""
        self.assertEqual(
            self.user_messages(self.dialog({"Jak opravit?": "Vlastní funkce"})),
            ["Jak opravit? → Vlastní funkce"],
        )

    def test_vlastni_text_z_dialogu_nese_i_poznamku(self):
        """Volba Other nese uživatelův text; poznámka k volbě je jeho text taky."""
        records = self.dialog(
            {"Jaká paleta?": "výchozí paleta = první šablona"},
            {"Jaká paleta?": {"notes": "i v náhledu"}},
        )
        self.assertEqual(
            self.user_messages(records),
            ["Jaká paleta? → výchozí paleta = první šablona (poznámka: i v náhledu)"],
        )

    def test_kazda_otazka_dialogu_je_zvlast(self):
        """Odškrtává se rozhodnutí, ne volání nástroje."""
        records = self.dialog({"První?": "Ano", "Druhá?": "Ne"})
        self.assertEqual(self.user_messages(records), ["Druhá? → Ne", "První? → Ano"])

    def test_snimek_pozadavku_neni_druha_kopie(self):
        """Harness ukládá i snímek požadavku na API, který zprávy opakuje."""
        dialog = self.dialog({"Jak?": "Takhle"})
        snapshot = {
            "type": "api-request-blob",
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "id-AskUserQuestion",
                        "content": 'Your questions have been answered: "Jak?"="Takhle"',
                    },
                    {"type": "text", "text": "ahoj"},
                    {"type": "text", "text": "Tool loaded."},
                ],
            },
        }
        records = [self.user("ahoj"), *dialog, snapshot]
        self.assertEqual(self.user_messages(records), ["ahoj", "Jak? → Takhle"])

    def test_dialog_bez_struktury_se_neztrati(self):
        """Změní-li harness tvar záznamu, dialog se počítá dál ze surového textu."""
        records = self.tool("AskUserQuestion", '"Jak?"="Takhle"')
        self.assertEqual(self.user_messages(records), ['"Jak?"="Takhle"'])

    def test_dialog_se_cte(self):
        kept = self.kept(self.dialog({"Jak?": "Takhle"}))
        self.assertEqual(kept.get("dialog"), "Jak? → Takhle")

    def test_vsuvka_se_ale_cte(self):
        """Nález subagenta je obsah, který zmizí se session – čte se, jen není zprávou uživatele."""
        kept = self.kept([self.user("NÁLEZ OD AGENTA", isMeta=True)])
        self.assertEqual(kept.get("vsuvka"), "NÁLEZ OD AGENTA")


class RozhraniPredfiltru(PredfiltrBase):
    """Návratové kódy – podle nich se skill rozhoduje."""

    def run_script(self, *args):
        return subprocess.run(
            [sys.executable, str(EXTRACT), *args], capture_output=True, text=True
        )

    def test_hotovo_vraci_nulu(self):
        path = self.transcript([self.user("ahoj")])
        for mode in ("filter", "inventory"):
            self.assertEqual(self.run_script(mode, str(path)).returncode, 0, mode)

    def test_neznamy_rezim_vraci_dvojku(self):
        path = self.transcript([self.user("ahoj")])
        self.assertEqual(self.run_script("neco", str(path)).returncode, 2)

    def test_chybejici_soubor_vraci_dvojku(self):
        self.assertEqual(
            self.run_script("filter", str(self.dir / "není.jsonl")).returncode, 2
        )

    def test_prazdny_transcript_vraci_dvojku(self):
        """Prázdný výsledek se nesmí tvářit jako čistý úklid."""
        path = self.dir / "prazdny.jsonl"
        path.write_text("", encoding="utf-8")
        self.assertEqual(self.run_script("filter", str(path)).returncode, 2)

    def test_inventura_vypise_necteny_zbytek(self):
        """Co se nečte, musí být vidět – jinak se mez běhu nepřizná."""
        records = self.tool("Read", "OBSAH")
        out = self.run_script("inventory", str(self.transcript(records))).stdout
        self.assertIn("NEČTE SE", out)
        self.assertIn("výstup Read", out.split("NEČTE SE")[1])


class MutacePredfiltru(PredfiltrBase):
    """Ověří, že vynechávání vsuvek ze zpráv uživatele drží `isMeta`, ne náhoda."""

    def test_bez_ismeta_se_vsuvka_stane_zpravou_uzivatele(self):
        source = EXTRACT.read_text(encoding="utf-8").replace(
            'if role != "user" or record.get("isMeta"):',
            'if role != "user":',
            1,
        )
        mutant = self.dir / "extract_mutant.py"
        mutant.write_text(source, encoding="utf-8")
        module = load(mutant, "extract_mutant")
        rows = module.load(str(self.transcript([self.user("VSUVKA", isMeta=True)])))
        self.assertTrue(
            module.prompts(rows),
            "vyřazení isMeta nic nezměnilo – test na vsuvky tedy neměří to, co tvrdí",
        )

    def test_bez_vetve_dialogu_se_odpoved_ztrati(self):
        """Bez téhle mutace by test dialogu prošel i nad promptem odjinud."""
        source = EXTRACT.read_text(encoding="utf-8").replace(
            'and names.get(block.get("tool_use_id")) == DIALOG_TOOL',
            "and False",
            1,
        )
        mutant = self.dir / "extract_mutant_dialog.py"
        mutant.write_text(source, encoding="utf-8")
        module = load(mutant, "extract_mutant_dialog")
        base = self.dialog({"Jak?": "Takhle"})
        rows = module.load(str(self.transcript(base)))
        self.assertEqual(
            module.prompts(rows),
            [],
            "vyřazení větve dialogu nic nezměnilo – test dialogu neměří to, co tvrdí",
        )


class KontextProtiTranscriptu(PredfiltrBase):
    """Co transcript navíc má a co v něm chybí stejně jako v kontextu.

    Podle obojího se skill rozhoduje, jestli má očištěný transcript vůbec číst,
    nebo jestli stačí projít podle promptů konverzaci, kterou má v kontextu
    zaplacenou. Chyba v tom je tichá v obou směrech: nepřečtená část po
    kompaktaci zmizí bez stopy, a zbytečně přečtený transcript se platí do
    konce session.
    """

    def test_kompaktace_se_pozna(self):
        """Po kompaktaci část konverzace v kontextu není – transcript ji má."""
        rows = self.extract.load(
            str(
                self.transcript(
                    [
                        self.user("před"),
                        {
                            "type": "user",
                            "isCompactSummary": True,
                            "message": {"role": "user", "content": []},
                        },
                    ]
                )
            )
        )
        self.assertEqual(self.extract.compactions(rows), 1)

    def test_bez_kompaktace_nula(self):
        """Falešná kompaktace by poslala skill čist transcript zbytečně."""
        rows = self.extract.load(str(self.transcript([self.user("ahoj")])))
        self.assertEqual(self.extract.compactions(rows), 0)

    def test_odlozeny_vystup_se_nahlasi_s_cestou(self):
        """Velký výstup je uříznutý v transcriptu i v kontextu; plný leží jinde."""
        full = self.dir / "ab12.txt"
        full.write_text("celý výstup", encoding="utf-8")
        records = self.tool(
            "Bash",
            f"Output too large (31.6KB). Full output saved to: {full}\n\nPreview",
        )
        rows = self.extract.load(str(self.transcript(records)))
        self.assertEqual([p for _, p in self.extract.persisted(rows)], [str(full)])

    def test_bezny_vystup_se_za_odlozeny_nepovazuje(self):
        rows = self.extract.load(str(self.transcript(self.tool("Bash", "NAMĚŘENO 42"))))
        self.assertEqual(self.extract.persisted(rows), [])

    def test_citovany_marker_neni_odlozeny_vystup(self):
        """Fantom je tišší než chybějící nález: skill si ho připíše do Mezí běhu.

        Vzor se chytí kdekoliv v obsahu, takže výpis souboru, který ten marker
        jen **popisuje**, vyrobí odložený výstup, jaký nikdy nevznikl. Nad
        konfigurační vrstvou to nastane skoro pokaždé – doloženo během
        28. 9. 2026, kde se jako cesta vzal zástupný symbol `<cesta>`
        z dokumentace. Proto se hlásí jen cesta, která na disku opravdu je;
        totéž ověření chytí i odložený výstup, který mezitím někdo smazal.
        """
        citace = "Nese jen náhled a věsuvku `Full output saved to: <cesta>`; plná verze leží jinde."
        rows = self.extract.load(str(self.transcript(self.tool("Bash", citace))))
        self.assertEqual(self.extract.persisted(rows), [])


class EvidencePromptu(unittest.TestCase):
    """`finish.py` je jediné, co pokrytí promptů měří – musí chytit díru i propustit úplnou evidenci."""

    def setUp(self):
        self.finish = load(FINISH, "finish_module")
        self.dir = Path(tempfile.mkdtemp())

    def check(self, text, total=6):
        path = self.dir / "end-states.txt"
        path.write_text(text, encoding="utf-8")
        covered, errors = self.finish.states(path, total)
        missing = [n for n in range(1, total + 1) if n not in covered]
        return missing, errors

    def test_uplna_evidence_projde(self):
        text = "1-4 bez zápisu\n5 zapsáno docs/decisions.md\n6 přebito\n"
        self.assertEqual(self.check(text), ([], []))

    def test_chybejici_prompt_se_pozna(self):
        missing, _ = self.check("1-4 bez zápisu\n6 přebito\n")
        self.assertEqual(missing, [5])

    def test_dva_stavy_jsou_chyba(self):
        _, errors = self.check("1-6 bez zápisu\n3 přebito\n")
        self.assertTrue(any("dva stavy" in e for e in errors))

    def test_zapsano_bez_mista_je_chyba(self):
        _, errors = self.check("1-5 bez zápisu\n6 zapsáno\n")
        self.assertTrue(any("neplatný" in e for e in errors))

    def test_nekonecny_stav_neprojde(self):
        """Stav *k rozhodnutí* smí žít jen během fronty, ne v závěru."""
        _, errors = self.check("1-5 bez zápisu\n6 k rozhodnutí\n")
        self.assertTrue(any("neplatný" in e for e in errors))

    def test_prompt_za_koncem_je_chyba(self):
        _, errors = self.check("1-7 bez zápisu\n")
        self.assertTrue(any("neexistuje" in e for e in errors))


class RozdelanaPrace(unittest.TestCase):
    """`prepare.py` hlásí rozdělanou práci jen tehdy, když je téhle session a nezapsaná."""

    DECIDED = "## Rozhodnuto k zapracování"

    def setUp(self):
        self.prepare = load(PREPARE, "prepare_module")
        self.cwd = os.getcwd()
        self.dir = Path(tempfile.mkdtemp())
        os.chdir(self.dir)
        self.start = datetime.datetime.now(datetime.timezone.utc)
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run(["git", "init", "-q"], check=True)
        Path("docs").mkdir()
        Path("docs/todo.md").write_text(
            f"# Todo\n\n{self.DECIDED}\n\n- stará odpověď\n\n## Úkoly\n",
            encoding="utf-8",
        )
        subprocess.run(git + ["add", "docs/todo.md"], check=True)
        subprocess.run(git + ["commit", "-q", "-m", "x"], check=True)
        self.root = self.prepare.git("rev-parse", "HEAD")
        Path(".claude/run").mkdir(parents=True)

    def tearDown(self):
        os.chdir(self.cwd)

    def signals(self):
        return self.prepare.unfinished(self.start, self.root)

    def test_bez_rozdelane_prace_nic(self):
        self.assertEqual(self.signals(), [])

    def test_behovy_soubor_session_se_hlasi(self):
        Path(".claude/run/review.json").write_text('{"queue": [1]}')
        self.assertEqual(self.signals(), ["běhový soubor .claude/run/review.json"])

    def test_zapsane_preruseni_se_nehlasi(self):
        Path(".claude/run/review.json").write_text('{"interrupted": "docs/todo.md"}')
        self.assertEqual(self.signals(), [])

    def test_starsi_behovy_soubor_se_nehlasi(self):
        path = Path(".claude/run/oponent.json")
        path.write_text('{"queue": [1]}')
        old = self.start.timestamp() - 3600
        os.utime(path, (old, old))
        self.assertEqual(self.signals(), [])

    def test_necitelny_behovy_soubor_se_hlasi(self):
        Path(".claude/run/attack.json").write_text("{nedopsaný")
        self.assertEqual(len(self.signals()), 1)

    def test_odpoved_zapsana_v_session_se_hlasi(self):
        Path("docs/todo.md").write_text(
            f"# Todo\n\n{self.DECIDED}\n\n- stará odpověď\n- nová odpověď\n\n"
            "## Úkoly\n",
            encoding="utf-8",
        )
        self.assertEqual(self.signals(), [f"docs/todo.md: {self.DECIDED}"])

    def test_odpovedi_ze_zakladu_se_nehlasi(self):
        """Sekce beze změny od základu session je zapsaná fronta jiné session."""
        self.assertEqual(self.prepare.decided(self.root), [])

    def test_otazky_zapsane_v_session_se_hlasi(self):
        asked = "## Otázky dalšího kola"
        Path("docs/todo.md").write_text(
            f"# Todo\n\n{self.DECIDED}\n\n- stará odpověď\n\n{asked}\n\n"
            "### /review – dávka\n\n- otázka\n\n## Úkoly\n",
            encoding="utf-8",
        )
        self.assertEqual(self.signals(), [f"docs/todo.md: {asked}"])

    def test_prazdne_otazky_se_nehlasi(self):
        Path("docs/todo.md").write_text(
            f"# Todo\n\n{self.DECIDED}\n\n- stará odpověď\n\n"
            "## Otázky dalšího kola\n\n## Úkoly\n",
            encoding="utf-8",
        )
        self.assertEqual(self.signals(), [])

    def test_bez_gitu_se_neprazdna_sekce_hlasi(self):
        self.assertEqual(self.prepare.decided(None), [f"docs/todo.md: {self.DECIDED}"])

    def test_sekce_konci_dalsim_nadpisem(self):
        text = f"{self.DECIDED}\n\n## Úkoly\n\n- [ ] úkol\n"
        self.assertEqual(self.prepare.section(text, self.DECIDED), "")


class IdSession(unittest.TestCase):
    """`prepare.py` najde id session ze scratchpadu starého i nového tvaru."""

    OLD = "11111111-1111-1111-1111-111111111111"
    NEW = "22222222-2222-2222-2222-222222222222"

    def setUp(self):
        self.prepare = load(PREPARE, "prepare_id_module")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        projects = Path(tmp.name)
        (projects / "-Users-x").mkdir()
        for sid in (self.OLD, self.NEW):
            (projects / "-Users-x" / f"{sid}.jsonl").write_text("{}\n")
        self.prepare.PROJECTS = projects

    def test_stary_tvar_bere_adresar_nad_scratchpadem(self):
        path = f"/tmp/-Users-x/{self.OLD}/scratchpad"
        self.assertEqual(self.prepare.session_id(path, {}), self.OLD)

    def test_stary_tvar_ma_prednost_pred_promennou(self):
        path = f"/tmp/-Users-x/{self.OLD}/scratchpad"
        env = {"CLAUDE_CODE_SESSION_ID": self.NEW}
        self.assertEqual(self.prepare.session_id(path, env), self.OLD)

    def test_novy_tvar_bere_promennou_prostredi(self):
        env = {"CLAUDE_CODE_SESSION_ID": self.NEW}
        self.assertEqual(self.prepare.session_id("/tmp/s/398408224874/scratchpad", env), self.NEW)

    def test_novy_tvar_bez_promenne_transcript_nenajde(self):
        sid = self.prepare.session_id("/tmp/s/398408224874/scratchpad", {})
        self.assertIsNone(self.prepare.transcript(sid))


if __name__ == "__main__":
    unittest.main()
