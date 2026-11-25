#!/usr/bin/env python3
"""Tests für die Doku: Installationsweg von rmapi (#6) und Parität von Skill und Workflow."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Alle Dateien, die über den Weg vom Tablet erzählen dürfen.
DOCS = [
    "README.md",
    "README.en.md",
    "docs/WORKFLOW.md",
    "docs/WORKFLOW.en.md",
    "skills/papier-abgleich/SKILL.md",
    "skills/papier-abgleich/SKILL.en.md",
]

# Woerter, die eine Zeile als "brew install rmapi scheitert" kennzeichnen.
NEGATIONEN = ("scheitert", "keine formel", "nicht über homebrew", "fails", "not on homebrew",
              "not via homebrew", "no `rmapi` formula")


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def skill_body(rel):
    """Inhalt des Skills ohne Frontmatter."""
    return read(rel).split("---", 2)[2].strip()


def workflow_body(rel):
    """Inhalt des Workflow-Dokuments ohne die Quellen-Zeile."""
    return "\n".join(read(rel).splitlines()[1:]).strip()


class RmapiInstallTest(unittest.TestCase):
    """Issue #6: Homebrew Core hat keine rmapi-Formel – der Weg geht über die Releases."""

    def test_kein_dokument_empfiehlt_brew_install_rmapi(self):
        for rel in DOCS:
            for nummer, zeile in enumerate(read(rel).splitlines(), start=1):
                if "brew install rmapi" not in zeile:
                    continue
                kleingeschrieben = zeile.lower()
                self.assertTrue(
                    any(markierung in kleingeschrieben for markierung in NEGATIONEN),
                    f"{rel}:{nummer} empfiehlt brew install rmapi: {zeile}",
                )

    def test_doku_nennt_die_release_binaries(self):
        for rel in DOCS:
            text = read(rel)
            if "rmapi" not in text:
                continue
            self.assertIn("rmapi-macos-arm64.zip", text, f"{rel}: Binary-Name fehlt")
            self.assertIn("https://github.com/ddvk/rmapi/releases", text, f"{rel}: Release-Link fehlt")

    def test_cloud_weg_verweist_auf_den_usb_weg(self):
        for rel in DOCS:
            text = read(rel)
            if "rmapi" not in text:
                continue
            self.assertIn("USB/SSH", text, f"{rel}: USB/SSH-Weg nicht empfohlen")


class WorkflowParityTest(unittest.TestCase):
    """Die Workflow-Dokumente sind Spiegel des Skills – Abweichungen sind Drift."""

    def test_deutsch_entspricht_dem_skill(self):
        self.assertEqual(skill_body("skills/papier-abgleich/SKILL.md"),
                         workflow_body("docs/WORKFLOW.md"))

    def test_englisch_entspricht_dem_skill(self):
        self.assertEqual(skill_body("skills/papier-abgleich/SKILL.en.md"),
                         workflow_body("docs/WORKFLOW.en.md"))


if __name__ == "__main__":
    unittest.main()
