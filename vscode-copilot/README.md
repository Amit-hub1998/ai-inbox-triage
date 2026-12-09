# vscode-copilot

Inbox triage using the **GitHub Copilot model you already have in VS Code** as
the AI brain — no separate API key, no external service. The Copilot model is
reached through the VS Code Language Model API (`vscode.lm`), which is only
callable from inside a VS Code extension, so the "brain" lives as a small
extension here.

## Pieces

```
backend/     Python — Outlook COM fetch + Flask server for the dashboard
extension/   VS Code extension — the AI brain (calls the Copilot model)
dashboard/   The single-page dashboard (opens in any browser)
data/        emails.json (fetched mail), results.json (AI output),
             settings.local.json (your rules from the dashboard) — all gitignored
             emails.sample.json — fake mail for trying things out
```

## The flow

```
1. backend/fetch_outlook.py      Outlook ──COM──▶ data/emails.json
2. extension (run in VS Code)    emails.json ──Copilot──▶ data/results.json
3. backend/server.py             serves dashboard/ + results.json at :5000
4. browser                       open http://localhost:5000, click Refresh
```

The three pieces are decoupled — they talk through the two JSON files in
`data/`. That means you can test the fetch without the brain, the brain without
the dashboard, etc.

## One-time setup

**Python side** (a virtual environment in `backend/.venv`, gitignored)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
(`pywin32` only installs on Windows — that's expected; the COM fetch is
Windows + desktop Outlook only.)

**Outlook side**: the fetch talks to **classic** Outlook (`OUTLOOK.EXE`). The
**new** Outlook app (`olk.exe`) has no COM interface, so the mailbox you want
must be added to classic Outlook. Open classic Outlook once and check that the
right mailbox opens. If the fetch fails with
`AttributeError: Outlook.Application.GetNamespace`, classic Outlook has no
mail profile yet.

**Extension side**
```bash
cd extension
npm install
npm run compile
```

## Running it

1. **Fetch mail** (Windows, classic Outlook with your mailbox):
   ```powershell
   cd backend; .\.venv\Scripts\python.exe fetch_outlook.py
   ```
   → writes `data/emails.json`. Nothing is marked as read.

2. **Run the brain**: open VS Code with the extension loaded (same as opening
   `extension/` and pressing **F5**):
   ```powershell
   code --extensionDevelopmentPath="<repo>\vscode-copilot\extension"
   ```
   then `Ctrl+Shift+P` → **"Inbox Triage: Enrich emails"**. Approve the Copilot
   consent prompt the first time. → writes `data/results.json`. Until this
   runs, the dashboard says "AI not run yet" and shows rule-based summaries.

3. **Serve the dashboard**:
   ```powershell
   cd backend; .\.venv\Scripts\python.exe server.py
   ```
   → open http://localhost:5000. **Refresh** re-runs step 1.

**Try it without Outlook**: copy `data/emails.sample.json` to
`data/emails.json` and start the server.

## The dashboard

- **Bucket cards** (Need reply, Urgent, Overdue, FYI, Automated) filter the
  list; the dropdown also has **All emails**. The list scrolls inside its card.
- **Email details** show the summary, suggested reply and next steps, plus
  **★ Always prioritize sender** and **Treat sender as FYI** buttons that
  update your rules in one click.
- **⚙ Settings** opens a side drawer:
  - *Appearance*: themes (System, Light, Dark, Midnight, Sepia) and which
    bucket opens first. Saved in your browser only.
  - *Priority rules*: priority and low-priority senders, priority keywords,
    deadline phrases, automated patterns (regex), AI summaries per run, days
    of mail to fetch. Saving re-sorts the mail you already fetched straight
    away.

## Rules vs AI — how work is split

- **Bucketing** (Need reply / Urgent / Overdue / FYI / Automated) is done by
  **Python rules** in `backend/rules.py` — fast, offline, explainable, and it
  keeps mail content local. Edit your senders, projects and ticket patterns in
  the dashboard's **Settings**. `backend/config.py` holds the defaults; your
  changes are saved to `data/settings.local.json` and override them.
- **Summaries, action points, suggested replies** are done by the **Copilot
  model** in the extension — but only for the emails that land in real buckets,
  not all of them.

## Compliance note

This uses your Copilot coding entitlement to process mailbox text. It works
technically, but confirm with HSBC IT/compliance that it's within
acceptable-use before running it on real mail day to day. Nothing leaves your
machine except the per-email text sent to the Copilot model via VS Code.

## Work log

Newest first. Times are IST.

### 2026-12-09

**09:15 — Docs and list scrolling** *(this update)*
- This README and the root README updated; work log started; dashboard
  screenshot (sample data) added at `docs/screenshots/triage-dashboard.jpg`.
- `dashboard/index.html`: the email list scrolls inside its own card with a
  thin, theme-coloured scrollbar. Bucket cards take 60% of the top row so the
  labels don't clip.

**08:53 — Settings drawer** (`69d223c`)
- `dashboard/index.html`: ⚙ Settings opens a side drawer instead of a hidden
  note. Five themes and a default-bucket choice, stored in `localStorage`.
  Rule editors for every priority list and the two number settings.
  Sender buttons in the details pane. Toast messages after saving.
- `backend/config.py`: values became defaults; added validation (regex
  patterns must compile, numbers in range) and load/save/reset of
  `data/settings.local.json`.
- `backend/server.py`: new `GET`/`POST /api/settings`; saving re-buckets
  `emails.json` in place without contacting Outlook.
- Fixed sideways scrolling in narrow windows and bucket colours in the
  All emails view.

**08:40 — First real run** (`ccd362d`)
- Set up `backend/.venv` and compiled the extension.
- First fetch failed (`GetNamespace` error): the mailbox lived in new Outlook,
  which has no COM interface. Opened classic Outlook on the right mailbox and
  the fetch then pulled 15 emails. Copilot enrichment run from VS Code.
- `dashboard/index.html`: "All emails" filter showed nothing (it looked for a
  bucket literally named `all`); fixed. Added the missing Automated card.
- Added `CLAUDE.md` (guidance for Claude Code) and `.claude/launch.json`
  (starts the dashboard server from Claude Code; paths are for this machine).

### 2026-11-11

**10:24 — Initial version** (`d734f89`)
- Outlook COM fetch, rule-based bucketing, Copilot VS Code extension, Flask
  server and dashboard.
