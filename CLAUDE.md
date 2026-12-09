# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repo layout philosophy

This repo is organized by **AI "brain"**: each top-level folder is a self-contained implementation of the same inbox-triage dashboard (Outlook fetch → AI summarize → browser dashboard). The fetch (Python + Outlook COM) and the dashboard HTML are meant to stay the same across folders; only the brain changes. `vscode-copilot/` is the only implemented approach; `azure-openai/` and `ollama/` are planned (listed in the root README). A new brain means a new top-level folder, not a branch inside an existing one.

## vscode-copilot: architecture

Three decoupled pieces that communicate **only through two JSON files in `vscode-copilot/data/`**:

1. `backend/fetch_outlook.py` — reads the Outlook inbox via COM (Windows + classic desktop Outlook only, read-only, never marks as read), runs `rules.enrich_with_buckets`, writes `data/emails.json`.
2. `extension/` (VS Code extension, TypeScript) — command `inboxTriage.enrich` reads `emails.json`, sends each email with `needs_ai: true` to the Copilot model via `vscode.lm.selectChatModels({vendor: "copilot"})`, writes `data/results.json` as `{generated_at, model, count, emails: [{id, enrichment}]}`. It resolves `data/` as `../../data` relative to the compiled `out/extension.js`, so the folder layout matters. `vscode.lm` only works inside VS Code, which is why the brain is an extension.
3. `backend/server.py` — Flask on `127.0.0.1:5000`. Serves `dashboard/index.html`; `GET /api/results` merges `emails.json` with `results.json` by email `id`, substituting a rule-based `_fallback_summary` (`ai: false`) for any email without AI enrichment. `POST /api/refresh` re-runs `fetch_outlook.py` as a subprocess (it never calls the model) and then returns the merged data.

Rules vs AI split:
- **Bucketing is deterministic Python** in `backend/rules.py`, driven by the lists in `backend/config.py` (senders, keywords, regex `AUTOMATED_PATTERNS`, deadline phrases). Buckets: `need | urgent | overdue | fyi | auto`. Precedence in `bucket_email`: automated → low-priority sender (fyi) → overdue → urgent → need → fyi.
- The values in `config.py` are only **defaults**: the dashboard's Settings drawer saves overrides to `data/settings.local.json` (gitignored) via `POST /api/settings`, and `config.apply_overrides()` applies them at import, so the fetch subprocess and `rules.py` see them. Saving also re-buckets the existing `emails.json` in place, without fetching from Outlook. A new editable setting needs adding to `LIST_SETTINGS`/`INT_SETTINGS` in `config.py` and to the dashboard form. Theme and default view are browser-only (`localStorage`).
- `enrich_with_buckets` sets `needs_ai` on at most `config.MAX_AI_SUMMARIES` emails: action buckets (overdue/urgent/need) first, FYI only with leftover budget, `auto` never.
- The **enrichment shape** (`priority, summary, action, reply, next_steps, ai`) is shared by three places that must stay in sync: the `Enrichment` interface and prompt in `extension/src/extension.ts`, `_fallback_summary` in `server.py`, and the dashboard rendering in `dashboard/index.html`. The same goes for the bucket keys (`rules.py`, `server.py` priority map, dashboard `LABELS`/`COLORS`).

`data/emails.json`, `data/results.json` and `*.local.json` are gitignored: real mail must never be committed. `data/emails.sample.json` is a committed, fake example of the `emails.json` shape. Copying it to `data/emails.json` lets you run the server and dashboard without Outlook. Its inline `enrichment` fields are ignored, because the server only takes AI enrichment from `results.json` and otherwise shows the fallback. Note that clicking Refresh would try to re-fetch from Outlook and overwrite it.

## Commands

Python backend (run from `vscode-copilot/backend/`; scripts import `config`/`rules` as sibling modules):
```
python -m pip install -r requirements.txt   # pywin32 only installs on Windows
python fetch_outlook.py                     # needs Outlook desktop running
python server.py                            # http://localhost:5000
```

Extension (run from `vscode-copilot/extension/`):
```
npm install
npm run compile      # tsc -> out/
npm run watch
```
To run it, open `extension/` in VS Code, press F5 (Extension Development Host), then run **"Inbox Triage: Enrich emails"** from the command palette. The first run asks for Copilot consent.

There are no tests, linter, or CI configured.

## Context

The target user is a data analyst at HSBC. `config.py` holds HSBC-specific senders and keywords (PD recalibration, BRD sign-off, ServiceNow `INC`/`RITM` and `W-` ticket ids). The README notes that sending mailbox text to Copilot needs compliance sign-off before running it on real mail. Keep processing local: only per-email text goes to the model, and the model is never called from the Python side.
