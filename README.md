# inbox-triage

A personal inbox-triage dashboard: pull mail from Outlook, let an AI model
bucket and summarize it, and view the result as a single refreshable dashboard
in the browser.

This repo is organized by **the AI brain each approach uses**. Each top-level
folder is one self-contained implementation of the same idea — same dashboard,
same Outlook fetch, different "brain" doing the summarizing. Add a new folder
when you explore a new brain.

![Inbox triage dashboard, showing the sample data](docs/screenshots/triage-dashboard.jpg)

*The dashboard running on the fake emails in `vscode-copilot/data/emails.sample.json`. No real mail is shown.*

## Folders

| Folder | Brain | Status |
|--------|-------|--------|
| [`vscode-copilot/`](./vscode-copilot) | GitHub Copilot model via the VS Code Language Model API (no API key) | active |
| `azure-openai/` | Azure OpenAI endpoint + key | planned |
| `ollama/` | Local offline model (Llama 3 / Phi via Ollama) | planned |

## The shared idea

```
Outlook  ──(Python COM)──▶  emails.json
                                 │
                          AI brain (per folder)
                                 │
                          results.json
                                 │
                          Flask server  ──▶  dashboard in browser
```

The **fetch** (Python + Outlook COM) and the **dashboard** (HTML) stay the same
across approaches. Only the brain changes. Each folder has its own README with
run steps.

## Start here

See [`vscode-copilot/README.md`](./vscode-copilot/README.md) — the first working
approach, using the Copilot licence you already have in VS Code.

## Work log

Newest first. Times are IST. Details for each approach are in that folder's
own README.

### 2026-12-09

| Time  | Commit    | What changed |
|-------|-----------|--------------|
| 09:15 | *(this update)* | READMEs updated with this work log and the dashboard screenshot. Email list on the dashboard now scrolls inside its own card; bucket cards get more width so labels don't clip. |
| 08:53 | `69d223c` | **Settings drawer works.** Themes (System, Light, Dark, Midnight, Sepia), choice of which bucket opens first, and all priority rules editable from the dashboard instead of `config.py`. Per-email "Always prioritize sender" / "Treat sender as FYI" buttons. Fixed sideways scrolling in narrow windows. |
| 08:40 | `ccd362d` | **First real run.** Set up the Python venv and built the VS Code extension. Fetched real mail from classic Outlook and ran Copilot summaries. Fixed the "All emails" filter (it showed nothing) and added the missing Automated bucket card. Added `CLAUDE.md`. |

### 2026-11-11

| Time  | Commit    | What changed |
|-------|-----------|--------------|
| 10:24 | `d734f89` | Initial repo: the `vscode-copilot` approach (Outlook COM fetch, rule-based buckets, Copilot extension, Flask dashboard). |
