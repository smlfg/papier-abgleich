#!/usr/bin/env python3
"""Tests für tools/rm-pull.sh: Seiten-IDs statt Seitennummern (Issue #8).

Tablet, rmc und Chrome werden durch Attrappen im PATH ersetzt, so lässt sich
der ganze Pull offline prüfen. Die Seitenreihenfolge kommt bei jedem Abruf neu
aus .content: während der Arbeit können Seiten dazukommen oder wegfallen, also
verschieben sich die Seitennummern. Die Seiten-ID bleibt gleich, deshalb muss
der Pull sie liefern und der Beleg muss sie nennen.
"""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RM_PULL = ROOT / "tools" / "rm-pull.sh"

FAKE_SSH = """#!/usr/bin/env bash
# Attrappe: führt das Kommando lokal im gefälschten Tablet-Verzeichnis aus.
cmd="${!#}"
cmd=$(printf '%s' "$cmd" | sed "s|/home/root/.local/share/remarkable/xochitl|$FAKE_TABLET_DIR|g")
cd "$FAKE_TABLET_DIR" || exit 1
case "$cmd" in
  *"tar cf -"*)
    eval "$cmd"
    # Optional: Seite danach auf dem "Tablet" dazufügen, die Liste ändert sich mitten im Pull.
    [ -n "$FAKE_ADD_PAGE_AFTER_PULL" ] && python3 -c '
import json, os
p = os.path.join(os.environ["FAKE_TABLET_DIR"], "fake.content")
c = json.load(open(p))
c["cPages"]["pages"].append({"id": os.environ["FAKE_ADD_PAGE_AFTER_PULL"]})
json.dump(c, open(p, "w"))
'
    exit 0 ;;
esac
eval "$cmd"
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


class RmPullPageIdTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.bin = self.work / "bin"
        self.bin.mkdir()
        write_exec(self.bin / "ssh", FAKE_SSH)
        write_exec(self.bin / "rmc", FAKE_RMC)
        write_exec(self.bin / "google-chrome", FAKE_CHROME)

        self.tablet = self.work / "tablet"
        self.tablet.mkdir()
        self.env = dict(os.environ)
        self.env["PATH"] = f"{self.bin}{os.pathsep}{self.env.get('PATH', '')}"
        self.env["FAKE_TABLET_DIR"] = str(self.tablet)
        self.write_notebook(["seite-a", "seite-b", "seite-c"],
                            strokes={"seite-a", "seite-c"}, deleted={"seite-b"})

    def write_notebook(self, page_ids, strokes=(), deleted=()):
        """Schreibt .metadata, .content und die .rm-Dateien des Attrappen-Tablets."""
        pages = []
        for pid in page_ids:
            entry = {"id": pid}
            if pid in deleted:
                entry["deleted"] = True
            pages.append(entry)
        (self.tablet / "fake.metadata").write_text(
            json.dumps({"visibleName": "Testbuch"}), encoding="utf-8")
        (self.tablet / "fake.content").write_text(
            json.dumps({"cPages": {"pages": pages}}), encoding="utf-8")
        pages_dir = self.tablet / "fake"
        pages_dir.mkdir(exist_ok=True)
        for pid in strokes:
            (pages_dir / f"{pid}.rm").write_bytes(b"strokes-" + pid.encode())

    def pull(self, out):
        return subprocess.run(["bash", str(RM_PULL), "Testbuch", str(out)],
                              capture_output=True, text=True, env=self.env)

    def manifest(self, out):
        """Liest pages.tsv: Liste (Nummer, Seiten-ID, Status, Datei)."""
        rows = []
        text = (Path(out) / "pages.tsv").read_text(encoding="utf-8")
        for line in text.splitlines():
            if not line or line.startswith("#"):
                continue
            rows.append(line.split("\t"))
        return rows

    def numbers_by_id(self, out):
        return {row[1]: row[0] for row in self.manifest(out)}

    def test_manifest_nennt_seiten_ids_und_ueberspringt_geloeschte(self):
        out = self.work / "out"
        proc = self.pull(out)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = self.manifest(out)
        self.assertEqual([row[1] for row in rows], ["seite-a", "seite-c"])
        self.assertEqual([row[0] for row in rows], ["1", "2"])
        self.assertEqual([row[2] for row in rows], ["png", "png"])
        self.assertIn("[id=seite-a]", proc.stdout)
        self.assertIn("pages.tsv", proc.stdout)

    def test_leere_seite_steht_im_manifest_ohne_png(self):
        (self.tablet / "fake" / "seite-c.rm").unlink()
        out = self.work / "out"
        proc = self.pull(out)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = {row[1]: row for row in self.manifest(out)}
        self.assertEqual(rows["seite-c"][2], "empty")
        self.assertEqual(rows["seite-c"][3], "-")
        self.assertIn("page 02: empty (no strokes) [id=seite-c]", proc.stdout)

    def test_neue_seite_verschiebt_nummern_aber_nicht_ids(self):
        out = self.work / "out"
        self.assertEqual(self.pull(out).returncode, 0)
        before = self.numbers_by_id(out)
        # Auf dem Gerät kommt eine Seite dazu, wie im Testlauf vom 2026-11-05 (#8).
        self.write_notebook(["seite-a", "seite-b", "seite-x", "seite-c"],
                            strokes={"seite-a", "seite-x", "seite-c"}, deleted={"seite-b"})
        proc = self.pull(out)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        after = self.numbers_by_id(out)
        self.assertEqual(before, {"seite-a": "1", "seite-c": "2"})
        self.assertEqual(after, {"seite-a": "1", "seite-x": "2", "seite-c": "3"})
        # Die ID bleibt, nur die Nummer verschiebt sich: Belege mit ID bleiben gültig.
        self.assertIn("seite-c", after)
        self.assertIn("[id=seite-c]", proc.stdout)

    def test_warnt_wenn_sich_die_seitenliste_während_des_pulls_aendert(self):
        env = dict(self.env)
        env["FAKE_ADD_PAGE_AFTER_PULL"] = "seite-neu"
        out = self.work / "out"
        proc = subprocess.run(["bash", str(RM_PULL), "Testbuch", str(out)],
                              capture_output=True, text=True, env=env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("the page list changed during the pull", proc.stderr)

    def test_manifest_ist_kein_cache_aus_fruherem_pull(self):
        out = self.work / "out"
        self.assertEqual(self.pull(out).returncode, 0)
        self.assertEqual(len(self.manifest(out)), 2)
        # Seite c verschwindet vom Gerät.
        self.write_notebook(["seite-a", "seite-b", "seite-c"],
                            strokes={"seite-a"}, deleted={"seite-b", "seite-c"})
        self.assertEqual(self.pull(out).returncode, 0)
        self.assertEqual([row[1] for row in self.manifest(out)], ["seite-a"])


if __name__ == "__main__":
    unittest.main()
