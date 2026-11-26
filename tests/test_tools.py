#!/usr/bin/env python3
"""Tests für die Tablet-Werkzeuge: alles, was per SSH aufs reMarkable läuft, muss BusyBox können (#4)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"

# Skripte, die Befehle per SSH auf dem Tablet ausführen.
REMOTE_SCRIPTS = ("rm-pull.sh", "rm-push.sh")

# Der Befehl für das Tablet steht als erstes Argument hinter dem SSH-Aufruf.
REMOTE_CALL = re.compile(r'"\$\{SSH\[@\]\}"\s*"((?:[^"\\]|\\.)*)"')

# head mit einer Zahl ohne -n, oder andere Flags, die es auf dem Tablet nicht gibt.
HEAD_USE = re.compile(r"\bhead\b(?:\s+(-[^\s|;]+))?")

GNU_ONLY = (
    (re.compile(r"\bhead\s+-\d"), "head -8 -> head -n 8"),
    (re.compile(r"\btail\s+-\d"), "tail -8 -> tail -n 8"),
    (re.compile(r"\bsed\s+-i\b"), "sed -i gibt es auf dem Tablet nicht"),
    (re.compile(r"\bgrep\s+-P\b"), "grep -P (PCRE) gibt es auf dem Tablet nicht"),
    (re.compile(r"\bdate\s+-d\b"), "date -d gibt es auf dem Tablet nicht"),
    (re.compile(r"\bsort\s+-V\b"), "sort -V gibt es auf dem Tablet nicht"),
    (re.compile(r"\bfind\b[^|]*-printf\b"), "find -printf gibt es auf dem Tablet nicht"),
    (re.compile(r"(?<![-\w])--[a-zA-Z]"), "lange Option (--) gibt es auf dem Tablet nicht"),
)


def remote_commands(script):
    """Alle Befehle, die ein Skript per SSH auf dem Tablet ausführt."""
    text = (TOOLS / script).read_text(encoding="utf-8")
    return REMOTE_CALL.findall(text)


class BusyBoxTest(unittest.TestCase):
    def test_tablet_kommandos_sind_busybox_tauglich(self):
        for script in REMOTE_SCRIPTS:
            commands = remote_commands(script)
            self.assertTrue(commands, f"{script}: kein SSH-Aufruf gefunden")
            for command in commands:
                for pattern, hint in GNU_ONLY:
                    self.assertIsNone(
                        pattern.search(command),
                        f"{script}: {hint} - Tablet-Befehl: {command}",
                    )

    def test_head_zieht_immer_mit_n(self):
        for script in REMOTE_SCRIPTS:
            for command in remote_commands(script):
                for match in HEAD_USE.finditer(command):
                    flag = match.group(1)
                    self.assertTrue(
                        flag is not None and flag.startswith("-n"),
                        f"{script}: head {flag} -> head -n 8 ({command})",
                    )

    def test_busybox_hinweis_in_den_tablet_skripten(self):
        for script in REMOTE_SCRIPTS:
            text = (TOOLS / script).read_text(encoding="utf-8")
            self.assertIn("BusyBox", text, f"{script}: kein BusyBox-Hinweis (#4)")

    def test_busybox_hinweis_in_doku_und_skill(self):
        for doc in ("README.md", "README.en.md", "docs/WORKFLOW.md", "docs/WORKFLOW.en.md",
                    "skills/papier-abgleich/SKILL.md", "skills/papier-abgleich/SKILL.en.md"):
            text = (ROOT / doc).read_text(encoding="utf-8")
            self.assertIn("BusyBox", text, f"{doc}: kein BusyBox-Hinweis (#4)")


if __name__ == "__main__":
    unittest.main()
