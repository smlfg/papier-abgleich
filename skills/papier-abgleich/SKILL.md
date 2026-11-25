---
name: papier-abgleich
description: >-
  use this when: Nach einer Phase agentischer Arbeit soll der Mensch sein
  Verständnis eines Projekts/Codes auf Papier (z. B. reMarkable) skizzieren, und
  die Skizze wird Punkt für Punkt gegen den echten Code gemappt (stimmt noch /
  geändert / anders / teilweise / unklar), mit Belegen und einer klickbaren
  Website, die der Struktur der Skizze folgt. Auch bei 'Ownership-Check',
  'Grillme-Abgleich', 'stimmt mein Verständnis noch?', Agentic Sprawl.
---
# Papier-Abgleich (Human-Agent Ownership Check)

## Zweck
Agentische Arbeit erzeugt schnell mehr Code, als der Mensch versteht. Dieser Ablauf stellt Verständnis und Ownership wieder her: **Der Mensch zeichnet sein mentales Modell, der Agent hält den echten Code dagegen.** Ergebnis ist eine messbare Antwort auf „Stimmt mein Bild noch?“ und eine Karte, mit der man das Projekt wieder greifen kann.

Prinzip: *Der Mensch liefert die Struktur, der Agent liefert die Belege.* Der Agent korrigiert die Skizze nicht stillschweigend, er markiert Abweichungen.

## Wann auslösen
- Nach ca. 4–8 agentischen Sessions am selben Problem, oder wenn mehrere parallele Lösungen für dasselbe Problem entstehen (Agentic Sprawl).
- Wenn der Mensch Frust, Orientierungslosigkeit oder „ich verstehe meinen eigenen Code nicht mehr“ äußert.
- Vor einem Merge, einer Übergabe oder einem Freeze.
- Die Bremse ist bewusst: **„Genug agentisch – jetzt aufs Papier.“**

## Rollen
- **Mensch:** zeichnet die Pipeline/Architektur aus dem Kopf, ohne Code anzusehen. Bestätigt, welche Seite gemeint ist. Entscheidet am Ende, was er übernimmt.
- **Agent (Inhalt):** liest Skizze und Quellen, mappt, belegt, baut die Ansicht. Erfindet nichts.
- **Worker (optional):** übernimmt schwere Lese-/Build-Arbeit; der Agent prüft dessen Ergebnis selbst.

## Ablauf

### 0. Prompt an den Menschen
Kurz und offen: „Zeichne, wie das System deiner Meinung nach funktioniert – von Eingabe bis Ausgabe, mit Namen, Zahlen und Grenzen, die du im Kopf hast. Nicht nachschauen.“ 10–20 Minuten reichen.

### 1. Quelle sichern und bestätigen
- Neueste handschriftliche Seite holen (z. B. Tablet-Sync, nur lesend) und rendern.
- **Seite mit dem Menschen bestätigen**, bevor gelesen wird. Nicht raten, welche Notiz gemeint ist; Notizbuchname, Seite und Änderungszeit nennen.
- Persönliche Notizen (Gefühle, Selbstzweifel) gehören nicht in den Abgleich. Sie werden angesprochen, aber nicht veröffentlicht.

### 2. Abschrift
- Bei hohen/kleinen Seiten in Streifen schneiden und vergrößern, dann von oben nach unten lesen.
- Wörtlich mit Original-Schreibweise. Unsicheres mit `[?]` markieren. Skizzen als Fluss beschreiben (A → B, Verzweigungen, Rauten yes/no).
- In nummerierte **Skizzen-Punkte** zerlegen (eine Behauptung pro Punkt). Ablage: `NOTIZEN.md`.

### 3. Kontext sammeln
- Code: alle relevanten Branches, nicht nur `main` (neueste Arbeit liegt oft auf Feature-Branches). Ausschnitte nur per `git show <sha>:<pfad>`, nie aus dem Gedächtnis.
- Verlauf: Session-Transkripte, Commits (Message, Zeit, Branch), lokale vs. gepushte Commits trennen.
- Bestehende Fakten-Dokumente als Ausgangspunkt, aber auf Aktualität prüfen.

### 4. Abgleich pro Punkt
Jeder Skizzen-Punkt bekommt genau einen Status:

| Status | Bedeutung |
|---|---|
| **stimmt noch** | Skizze und aktueller Code stimmen überein |
| **geändert** | stimmte damals, Code hat sich seitdem verändert (Commit/Session nennen) |
| **anders** | Skizze widerspricht dem Code (z. B. Datei/Typ existiert nicht so) |
| **teilweise** | Kern stimmt, Details weichen ab |
| **unklar** | nicht belegbar, Mensch fragen |

Zu jedem Punkt: Fakt in 1–3 Sätzen, **Beleg** (Datei:Zeile + Link, Commit-Link oder Session-Zeit), Zahlen falls vorhanden, betroffene Regeln/Guards, offene Fragen.

**Belegmodell (Pflicht):** jeder Fakt mit wörtlichem Zitat der Belegstelle plus Marker:
- `BELEGT` – im Code/Commit nachgewiesen
- `GERAET` – auf dem echten Gerät beobachtet
- `OFFLINE` – nur in Tests/Simulation
- `HYPOTHESE` – plausibel, nicht nachgewiesen
So lässt sich jeder Punkt prüfen, ohne die Quelle zu öffnen.

### 5. Ansicht bauen (Skizze = Struktur)
- **Die Struktur der Seite folgt der Skizze des Menschen**, nicht einer Agenten-Architektur. Gleiche Reihenfolge, gleiche Verzweigungen, gleiche Namen (auch wenn sie im Code anders heißen; dann steht das als Abweichung im Knoten).
- Knoten = Skizzen-Punkte, gruppiert in Stufen (z. B. Lesen → Verstehen → Urteilen → Prüfen → Zeichnen → Schreiben → Fehlerfall). Jeder Knoten zeigt einen Status-Punkt.
- Klick öffnet Seitenpanel mit Tabs **Fakt / Code / Verlauf**.
- Kopf: Kennzahlen (Sessions, Commits, offene Punkte, Skizzen-Punkte), zwei Urteilskarten „Was die Skizze noch trifft“ / „Wo der Code inzwischen anders ist“, Abschnitt „Was ist offen“.
- Schalter „Original-Notiz“ zeigt die Handschrift scharf.
- Bedienung: Suche, Statusfilter, Tastatur (Pfeile, Esc, `/`), Deep-Links (`#knoten/code`), Mobil-Ansicht.
- Datengetrieben: `flow.json` als einzige Quelle, Build-Skript erzeugt die Seite. Zusätzlich eine **selbsttragende Einzeldatei** (CSS/JS/Bild inline, keine CDNs) zum Teilen.

### 6. Prüfen (vor Übergabe)
- Alle Links liefern HTTP 200; nicht gepushte Commits ohne Link, als „nur lokal“ markiert.
- Eingebettete Daten = `flow.json`; Code-Ausschnitte stammen aus `git show`.
- Browser-Render (headless) ohne JS-Fehler, ohne „undefined“; Screenshots von Übersicht, Panel, Filter, Mobil.
- Kein Schreiben ins Repo, kein Push, Quelle (Tablet) nur gelesen.

### 7. Übergabe an den Menschen
- Einzeldatei + 1–2 Screenshots, 3–5 Sätze Ergebnis: wie viele Punkte stimmen, was sich geändert hat, was offen ist.
- Iterieren, bis der Mensch sagt, es trifft seine Vorstellung. Rückmeldungen wie „dünn“ oder „UX suboptimal“ heißen: mehr belegter Inhalt pro Knoten und klarere Struktur, nicht mehr Features.
- Danach den Menschen fragen: Welche Abweichung überrascht dich? Was übernimmst du in dein Bild, was im Code?

## Tablet-Werkzeuge (reMarkable über USB)
Für die Live-Arbeit am reMarkable (Mensch zeichnet, Agent liest und antwortet). Tablet per USB, `root@10.11.99.1`, SSH-Key hinterlegt (#2). Brauchen `rmc` (0.3.0), python3 und Chrome; zum Malen zusätzlich `rmscene` und `HersheyFonts`.

- `tools/rm-pull.sh "<Notizbuch>" [ordner]` holt ein Notizbuch per `ssh … tar` und rendert jede Seite als SVG + PNG. Die Seitenreihenfolge kommt bei jedem Abruf neu aus `.content` (Seiten kommen live dazu). Leere Seiten haben keine `.rm` und werden nur gemeldet. Der viewBox wird gepaddet, damit links nichts abgeschnitten wird (#9, #3).
- `tools/rm-draw.py <out.rm> <layout.json>` malt Kästen, Linien, Pfeile und Text als echte Stiftstriche in eine `.rm`-Seite. Layout-Format steht im Kopf der Datei (x −700…700, Mitte = 0; y 0…1870). Umlaute werden zu ae/oe/ue.
- `tools/rm-preview.sh <seite.rm> <ausgabe.png>` zeigt eine Seite vor dem Schreiben als PNG (viewBox `-230 0 460 600`, Chrome headless, `CHROME=` überschreibt die Suche). Erst ansehen, dann aufs Tablet.
- `tools/rm-push.sh "<Notizbuch>" <Seitennummer> <datei.rm>` schreibt eine Seite zurück aufs Tablet, aber nur auf eine **leere** Seite (keine `.rm` oder höchstens 500 Bytes), sonst Abbruch mit Byte-Größe. Die Seitennummer zählt ab 1 und wird bei jedem Aufruf neu über `.content` auf die Seiten-ID abgebildet. Vorher Backup nach `/home/root/<seiten-id>.rm.bak`. Danach startet `xochitl` neu: Oberfläche lädt ca. 10 s neu, also erst ankündigen und nicht, während der Mensch schreibt. Erfolg nur, wenn `xochitl` aktiv ist und die Byte-Größe auf dem Tablet der lokalen entspricht (#5, #7).

Auf dem Tablet läuft BusyBox: `head -n 8` statt `head -8`, kein python3 (#4).

### Wege, die Skizzen vom Tablet zu holen

- **USB/SSH (empfohlen für Live-Arbeit, #2):** die Werkzeuge oben. Kein Cloud-Konto, kein Sync, das Tablet hängt am Kabel – die Seite ist sofort da.
- **Cloud (`rmapi`):** nur wenn das Tablet nicht am Kabel hängt. `rmapi` (Go-Tool für die reMarkable-Cloud-API, gepflegt in [ddvk/rmapi](https://github.com/ddvk/rmapi), zuletzt v0.0.35) braucht ein reMarkable-Cloud-Konto und den Sync des Tablets.

**`rmapi` installieren – nicht über Homebrew.** Homebrew Core hat keine Formel `rmapi`; `brew install rmapi` scheitert mit „No available formula“. Fertige Binaries liegen in den [GitHub-Releases](https://github.com/ddvk/rmapi/releases) – herunterladen, auspacken, `rmapi` in den `PATH` legen:

| Plattform | Datei |
|---|---|
| macOS (Apple Silicon) | `rmapi-macos-arm64.zip` |
| macOS (Intel) | `rmapi-macos-intel.zip` |
| Linux x86_64 | `rmapi-linux-amd64.tar.gz` |
| Linux ARM64 | `rmapi-linux-arm64.tar.gz` |

Beim ersten Start fragt `rmapi` den Einmal-Code ab (8 Zeichen, von [my.remarkable.com/generator-device](https://my.remarkable.com/generator-device)); die Tokens landen in `~/.rmapi` (mit `RMAPI_CONFIG` änderbar). Danach `rmapi ls` (Inhalt anzeigen), `rmapi get <pfad>` (Datei holen) und `rmapi mget -o <ziel> <ordner>` (Ordner rekursiv holen). Für Live-Arbeit trotzdem Weg 1: kein Konto, kein Sync, sofort.

## Qualitätsregeln
- Nie Fakten, SHAs, Zahlen oder Code erfinden. Lieber „unklar“.
- Veraltete Dokumente aktiv als veraltet markieren, statt sie zu übernehmen.
- Die Skizze des Menschen ist die Hauptsache. Die Agenten-Sicht ist nur Beleg.
- Token-Budget: schwere Leserunden an einen Worker geben, Ergebnisse selbst stichprobenartig prüfen.

## Artefakte (Standard-Layout)
```
abgleich/
  NOTIZEN.md        Abschrift + Skizzen-Punkte
  ABGLEICH.md       Statustabelle mit Belegen
  flow.json         Daten (Knoten, Kanten, Status, Belege, Snippets)
  build.py          erzeugt site/
  site/index.html   + style.css, app.js, notiz.png
  site/<name>.html  selbsttragende Einzeldatei
  shots/            Prüf-Screenshots
```
