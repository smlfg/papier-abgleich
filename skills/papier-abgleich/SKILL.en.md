---
name: papier-abgleich
description: >-
  use this when: after a phase of agentic work the human should sketch their
  understanding of a project/code on paper (e.g. reMarkable), and the sketch
  is mapped point by point against the real code (still true / changed /
  different / partial / unclear), with evidence and a clickable website that
  follows the structure of the sketch. Also for 'ownership check',
  'Grillme check', 'does my understanding still hold?', agentic sprawl.
---
# Papier-Abgleich (Human-Agent Ownership Check)

*English version of `skills/papier-abgleich/SKILL.md`. Status IDs and marker IDs stay German, because they are the values used in `flow.json`.*

## Purpose
Agentic work quickly produces more code than the human understands. This workflow restores understanding and ownership: **The human draws their mental model, the agent holds the real code against it.** The result is a measurable answer to "Does my picture still hold?" and a map that helps you take the project back.

Principle: *The human provides the structure, the agent provides the evidence.* The agent does not silently correct the sketch; it marks deviations.

## When to trigger
- After roughly 4–8 agentic sessions on the same problem, or when several parallel solutions to the same problem emerge (agentic sprawl).
- When the human expresses frustration, disorientation, or "I no longer understand my own code".
- Before a merge, a handover, or a freeze.
- The brake is deliberate: **"Enough agentic work, now onto paper."**

## Roles
- **Human:** draws the pipeline/architecture from memory, without looking at the code. Confirms which page is meant. Decides in the end what they take over.
- **Agent (content):** reads the sketch and the sources, maps, provides evidence, builds the view. Invents nothing.
- **Worker (optional):** takes on the heavy reading/build work; the agent checks its result itself.

## Workflow

### 0. Prompt for the human
Short and open: "Draw how you think the system works – from input to output, with the names, numbers, and boundaries you have in your head. Don't look anything up." 10–20 minutes are enough.

### 1. Secure and confirm the source
- Fetch the most recent handwritten page (e.g. tablet sync, read-only) and render it.
- **Confirm the page with the human** before reading it. Do not guess which note is meant; name the notebook, the page, and the modification time.
- Personal notes (feelings, self-doubt) do not belong in the comparison. They are addressed, but not published.

### 2. Transcription
- For tall/small pages, cut into strips and enlarge, then read from top to bottom.
- Verbatim, with the original spelling. Mark uncertain readings with `[?]`. Describe sketches as a flow (A → B, branches, yes/no diamonds).
- Break down into numbered **sketch points** (one claim per point). Stored in: `NOTIZEN.md`.

### 3. Gather context
- Code: all relevant branches, not just `main` (the newest work often sits on feature branches). Snippets only via `git show <sha>:<path>`, never from memory.
- History: session transcripts, commits (message, time, branch), separate local from pushed commits.
- Use existing fact documents as a starting point, but check them for currency.

### 4. Comparison per point
Each sketch point gets exactly one status:

| Status (ID) | Meaning |
|---|---|
| **still true** (`stimmt-noch`) | sketch and current code agree |
| **changed** (`geaendert`) | it was true back then, the code has changed since (name commit/session) |
| **different** (`anders`) | the sketch contradicts the code (e.g. the file/type does not exist that way) |
| **partial** (`teilweise`) | the core is right, the details differ |
| **unclear** (`unklar`) | not provable, ask the human |

For every point: fact in 1–3 sentences, **evidence** (file:line + link, commit link, or session time), numbers where available, affected rules/guards, open questions.

**Evidence model (mandatory):** every fact with a verbatim quote of the source plus a marker:
- `BELEGT` (verified in code): proven in the code or commit
- `GERAET` (seen on device): observed on the real device
- `OFFLINE` (offline only): only in tests or simulation
- `HYPOTHESE` (hypothesis): plausible, not proven

Quotes stay in the language of the source. A translated page may add a gloss, but it never replaces the quote.
This way every point can be checked without opening the source.

### 5. Build the view (sketch = structure)
- **The structure of the page follows the human's sketch**, not some agent architecture. Same order, same branches, same names (even if they are called something else in the code; then that is noted as a deviation in the node).
- Nodes = sketch points, grouped into stages (e.g. Read → Understand → Judge → Check → Draw → Write → Failure case). Every node shows a status dot.
- A click opens a side panel with the tabs **Fact / Code / History**.
- Header: key figures (sessions, commits, open points, sketch points), two verdict cards, “Where the sketch still holds” and “Where the code has moved on”, and a section “What is still open”.
- The "Original note" switch shows the handwriting sharply.
- Handling: search, status filter, keyboard (arrows, Esc, `/`), deep links (`#node/code`), mobile view.
- Data-driven: `flow.json` as the single source, the build script generates the page. Additionally a **self-contained single file** (CSS/JS/image inline, no CDNs) for sharing.
- Optional second language: `build.py --lang en` with `flow.en.json` / `project.en.json` next to the originals. Translate labels, but keep the verbatim sketch wording in `label_orig`, and keep evidence quotes in their original language. Use `lang_switch` to link the two pages.

### 6. Check (before handover)
- All links return HTTP 200; unpushed commits get no link and are marked as "local only".
- Embedded data = `flow.json`; code snippets come from `git show`.
- Browser render (headless) without JS errors, without "undefined"; screenshots of overview, panel, filter, mobile.
- No writing into the repo, no push, source (tablet) read only.

### 7. Handover to the human
- Single file + 1–2 screenshots, 3–5 sentences of result: how many points hold, what has changed, what is open.
- Iterate until the human says it matches their picture. Feedback like "thin" or "UX suboptimal" means: more evidenced content per node and clearer structure, not more features.
- Then ask the human: Which deviation surprised you? What do you take over into your picture, what into the code?

## Tablet tools (reMarkable over USB)
For live work on the reMarkable (the human draws, the agent reads and answers). Tablet on USB, `root@10.11.99.1`, SSH key installed (#2). Needs `rmc` (0.3.0), python3 and Chrome; drawing additionally needs `rmscene` and `HersheyFonts`.

- `tools/rm-pull.sh "<notebook>" [dir]` fetches one notebook via `ssh … tar` and renders every page as SVG + PNG. Page order is re-read from `.content` on every pull (pages get added live). Empty pages have no `.rm` and are only reported. The viewBox is padded so nothing is clipped on the left (#9, #3).
- `tools/rm-draw.py <out.rm> <layout.json>` draws boxes, lines, arrows and text as real pen strokes into an `.rm` page. The layout format is in the file header (x −700…700, centre = 0; y 0…1870). Umlauts become ae/oe/ue.
- `tools/rm-preview.sh <page.rm> <out.png>` shows a page as PNG before writing it (viewBox `-230 0 460 600`, headless Chrome, `CHROME=` overrides the lookup). Look first, then write to the tablet.
- `tools/rm-push.sh "<notebook>" <page number> <file.rm>` writes a page back to the tablet, but only onto an **empty** page (no `.rm` or at most 500 bytes); otherwise it aborts and prints the size. The page number counts from 1 and is mapped to the page id via `.content` on every call. A backup goes to `/home/root/<page-id>.rm.bak` first. Afterwards `xochitl` restarts: the UI reloads for about 10 s, so announce it and never do it while the human is writing. Success only when `xochitl` is active and the byte size on the tablet equals the local one (#5, #7).

The tablet runs BusyBox: `head -n 8` instead of `head -8`, no python3 (#4).

### Routes for getting sketches off the tablet

- **USB/SSH (recommended for live work, #2):** the tools above. No cloud account, no sync, the tablet is on the cable – the page is there immediately.
- **Cloud (`rmapi`):** only when the tablet isn't on the cable. `rmapi` (a Go tool for the reMarkable cloud API, maintained in [ddvk/rmapi](https://github.com/ddvk/rmapi), latest v0.0.35) needs a reMarkable cloud account and the tablet's sync.

**Installing `rmapi` – not via Homebrew.** Homebrew core has no `rmapi` formula; `brew install rmapi` fails with "No available formula". Prebuilt binaries live in the [GitHub releases](https://github.com/ddvk/rmapi/releases) – download, unpack and put `rmapi` on your `PATH`:

| Platform | File |
|---|---|
| macOS (Apple Silicon) | `rmapi-macos-arm64.zip` |
| macOS (Intel) | `rmapi-macos-intel.zip` |
| Linux x86_64 | `rmapi-linux-amd64.tar.gz` |
| Linux ARM64 | `rmapi-linux-arm64.tar.gz` |

On first start `rmapi` asks for the one-time code (8 characters, from [my.remarkable.com/generator-device](https://my.remarkable.com/generator-device)); the tokens are stored in `~/.rmapi` (override with `RMAPI_CONFIG`). Then `rmapi ls` (list), `rmapi get <path>` (download a file) and `rmapi mget -o <target> <dir>` (download a folder recursively). For live work, still take route 1: no account, no sync, immediate.

## Quality rules
- Never invent facts, SHAs, numbers, or code. Prefer "unclear".
- Actively mark outdated documents as outdated instead of adopting them.
- The human's sketch is the main thing. The agent's view is only evidence.
- Token budget: hand heavy reading rounds to a worker, check the results yourself by sampling.

## Artefacts (standard layout)
```
abgleich/
  NOTIZEN.md        Transcription + sketch points
  ABGLEICH.md       Status table with evidence
  flow.json         Data (nodes, edges, statuses, evidence, snippets)
  build.py          generates site/
  site/index.html   + style.css, app.js, notiz.png
  site/<name>.html  self-contained single file
  shots/            Verification screenshots
```
