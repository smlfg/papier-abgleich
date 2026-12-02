#!/usr/bin/env python3
"""Tests für tools/rm-pull.sh: CLI und kompletter Pull-Ablauf offline.

Tablet, rmc und Chrome werden durch Attrappen im PATH ersetzt, so lässt sich
der ganze Ablauf ohne Hardware prüfen: Notizbuch finden, Seitenreihenfolge aus
.content lesen, gelöschte Seiten überspringen, leere Seiten melden, PNG rendern.
"""
import json
import os
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RM_PULL = ROOT / "tools" / "rm-pull.sh"

FAKE_SSH = """#!/usr/bin/env bash
# Attrappe: liefert den Metadata-Namen oder das tar-Archiv des Notizbuchs.
case "$*" in
  *"tar cf -"*) cat "$FAKE_TABLET_TAR" ;;
  *) printf '%s\n' "$FAKE_METADATA" ;;
esac
"""

FAKE_RMC = """#!/usr/bin/env bash
# Attrappe: schreibt ein minimales SVG, wie rmc -t svg.
out=""
prev=""
for a in "$@"; do
  case "$prev" in -o|--output) out="$a" ;; esac
  prev="$a"
done
[ -n "$out" ] || exit 2
printf '%s' '<svg height="600" width="460" viewBox="0 0 460 600" xmlns="http://www.w3.org/2000/svg"><path d="M 10 10 L 100 100"/></svg>' > "$out"
"""

FAKE_CHROME = """#!/usr/bin/env bash
# Attrappe: schreibt ein kleines PNG an die --screenshot=Stelle.
out=""
for a in "$@"; do
  case "$a" in --screenshot=*) out="${a#--screenshot=}" ;; esac
done
[ -n "$out" ] || exit 2
printf '\211PNG\r\n\032\n' > "$out"
"""


def write_exec(path, text):
    path.write_text(text, encoding="utf-8")
    path.chmod(0o755)


class RmPullTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.bin = self.work / "bin"
        self.bin.mkdir()
        write_exec(self.bin / "ssh", FAKE_SSH)
        write_exec(self.bin / "rmc", FAKE_RMC)
        write_exec(self.bin / "google-chrome", FAKE_CHROME)

        # Tablet-Inhalt: Notizbuch "Testbuch" mit vier Seiten
        tablet = self.work / "tablet"
        (tablet / "fake").mkdir(parents=True)
        (tablet / "fake.metadata").write_text(
            json.dumps({"visibleName": "Testbuch"}), encoding="utf-8")
        pages = [{"id": "seite-a"}, {"id": "seite-b", "deleted": True},
                 {"id": "seite-c"}, {"id": "seite-d"}]
        (tablet / "fake.content").write_text(
            json.dumps({"cPages": {"pages": pages}}), encoding="utf-8")
        (tablet / "fake" / "seite-a.rm").write_bytes(b"strokes-a")
        (tablet / "fake" / "seite-d.rm").write_bytes(b"strokes-d")

        tar_path = self.work / "tablet.tar"
        with tarfile.open(tar_path, "w") as tar:
            tar.add(tablet / "fake.content", arcname="fake.content")
            tar.add(tablet / "fake.metadata", arcname="fake.metadata")
            tar.add(tablet / "fake", arcname="fake")

        self.env = dict(os.environ)
        self.env["PATH"] = f"{self.bin}{os.pathsep}{self.env.get('PATH', '')}"
        self.env["FAKE_TABLET_TAR"] = str(tar_path)
        self.env["FAKE_METADATA"] = "fake.metadata"

    def pull(self, *args, env=None):
        return subprocess.run(["bash", str(RM_PULL), *args], capture_output=True,
                              text=True, env=env or self.env)

    def test_help_zeigt_usage(self):
        proc = self.pull("--help")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("rm-pull.sh", proc.stdout)
        self.assertIn("notebook name", proc.stdout)

    def test_ohne_notizbuchname_bricht_ab(self):
        proc = self.pull()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("usage", (proc.stdout + proc.stderr).lower())

    def test_pull_rendert_seiten_und_meldet_leere(self):
        out = self.work / "out"
        proc = self.pull("Testbuch", str(out))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        # geloeschte Seite fehlt, leere Seite (keine .rm) wird nur gemeldet
        self.assertIn("page 02: empty (no strokes)", proc.stdout)
        self.assertTrue((out / "page-01.svg").is_file())
        self.assertTrue((out / "page-01.png").is_file())
        self.assertFalse((out / "page-02.png").exists())
        self.assertTrue((out / "page-03.png").is_file())
        # die Seitenreihenfolge kommt aus .content, "deleted" wird übersprungen
        order = (out / "raw" / "order.txt").read_text(encoding="utf-8").split()
        self.assertEqual(order, ["seite-a", "seite-c", "seite-d"])

    def test_unbekanntes_notizbuch_meldet_fehler(self):
        env = dict(self.env)
        env["FAKE_METADATA"] = ""
        proc = self.pull("Unbekannt", str(self.work / "out2"), env=env)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("not found", proc.stderr)


if __name__ == "__main__":
    unittest.main()
