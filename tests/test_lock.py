"""Testy zsh funkcí `unlock` a `lock` ze `tools/lock.zsh`.

Funkce připojují a odpojují obrazy disku, takže běží jen na macOS; jinde
(CI na Linuxu) se přeskočí. Obrazy jsou bez hesla – heslo řeší macOS
oknem a na chování funkcí nemá vliv.

Hlídá se hlavně to, co by tiše zklamalo: že `lock` neodpojí klienta, ve
kterém něco běží (pojistka proti zamčení pod rukama), že po zamčení
nezůstane prázdná složka, do které by se dalo psát nešifrovaně, a že
nešifrovaný klient se ohlásí, místo aby se tvářil jako nenalezený.

Spouští se: python3 -m unittest discover -s tests -q
"""

import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "lock.zsh"
ON_MAC = sys.platform == "darwin" and shutil.which("diskutil") and shutil.which("zsh")


def make_image(directory, name):
    subprocess.run(
        [
            "hdiutil",
            "create",
            "-quiet",
            "-size",
            "20m",
            "-fs",
            "APFS",
            "-type",
            "SPARSEBUNDLE",
            "-volname",
            name,
            str(directory / f"{name}.sparsebundle"),
        ],
        check=True,
        capture_output=True,
    )


def is_mounted(path):
    return (
        subprocess.run(["mount"], capture_output=True, text=True).stdout.count(
            f" on {path} ("
        )
        > 0
    )


class Syntax(unittest.TestCase):
    @unittest.skipUnless(shutil.which("zsh"), "chybí zsh")
    def test_parses(self):
        result = subprocess.run(
            ["zsh", "-n", str(SCRIPT)], capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stderr)


@unittest.skipUnless(ON_MAC, "jen na macOS s diskutil")
class LockUnlock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name).resolve()
        make_image(cls.dir, "Demo klient")
        make_image(cls.dir, "Alfa")
        make_image(cls.dir, "Alfa Beta")
        (cls.dir / "Plain klient").mkdir()

    @classmethod
    def tearDownClass(cls):
        for name in ("Demo klient", "Alfa", "Alfa Beta"):
            path = cls.dir / name
            if is_mounted(path):
                subprocess.run(["diskutil", "eject", str(path)], capture_output=True)
        cls.tmp.cleanup()

    def zsh(self, commands):
        script = f"source {SCRIPT}; {commands}"
        return subprocess.run(
            ["zsh", "-f", "-c", script],
            capture_output=True,
            text=True,
            env={
                "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
                "HOME": str(self.dir),
            },
            cwd=self.dir,
        )

    def test_unlock_by_prefix_enters_and_lock_inside_removes_folder(self):
        mp = self.dir / "Demo klient"
        result = self.zsh("unlock dem && pwd && lock && pwd")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        lines = result.stdout.splitlines()
        self.assertIn(str(mp), lines)
        self.assertEqual(lines[-1], str(self.dir))
        self.assertFalse(is_mounted(mp))
        self.assertFalse(mp.exists(), "po zamčení zůstala složka")

    def test_lock_refuses_while_something_runs_inside(self):
        mp = self.dir / "Demo klient"
        self.zsh("unlock 'Demo klient'")
        self.assertTrue(is_mounted(mp))
        holder = subprocess.Popen(["sleep", "20"], cwd=mp)
        try:
            time.sleep(0.5)
            result = self.zsh("lock demo")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("nejde zamknout", result.stdout)
            self.assertNotIn(
                "dissent", result.stdout, "lock vypisuje holý výstup diskutil"
            )
            self.assertTrue(is_mounted(mp), "lock odpojil klienta, ve kterém něco běží")
        finally:
            holder.kill()
            holder.wait()
            self.zsh("lock demo")
        self.assertFalse(is_mounted(mp))

    def test_exact_name_wins_over_prefix(self):
        result = self.zsh("unlock alfa && lock alfa")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("„Alfa“ je odemčený", result.stdout)

    def test_ambiguous_prefix_lists_candidates(self):
        result = self.zsh("unlock al")
        self.assertNotEqual(result.returncode, 0)
        # „al“ je začátek obou jmen a přesná shoda žádná
        self.assertIn("sedí na víc klientů", result.stdout)
        self.assertIn("Alfa Beta", result.stdout)

    def test_plain_folder_is_reported_as_unencrypted(self):
        result = self.zsh("unlock plain")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("není šifrovaný", result.stdout)
        result = self.zsh("lock plain")
        self.assertIn("není šifrovaný", result.stdout)

    def test_missing_client_is_reported(self):
        result = self.zsh("unlock neexistuje")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("nenašel", result.stdout)

    def test_lock_inside_subfolder_of_client(self):
        mp = self.dir / "Demo klient"
        result = self.zsh("unlock demo && mkdir -p a/b && cd a/b && lock && pwd")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], str(self.dir))
        self.assertFalse(mp.exists())

    def test_suffix_and_path_are_accepted(self):
        result = self.zsh(
            f"unlock '{self.dir}/Demo klient.sparsebundle' && lock 'Demo klient/'"
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
