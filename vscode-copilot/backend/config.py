"""
Your personal triage rules. Edit these — they decide how mail gets bucketed
before the AI ever sees it. Keeping this as plain Python (not a settings UI yet)
so it is easy to read and change.
"""

# Senders whose mail is always treated as high priority (match is case-insensitive
# substring against the sender's name OR email address).
HIGH_PRIORITY_SENDERS = [
    "line.manager@hsbc.com",
    "risk-committee@hsbc.com",
    "model.governance@hsbc.com",
]

# Senders to push down to low priority / FYI.
LOW_PRIORITY_SENDERS = [
    "newsletter",
    "no-reply",
    "noreply",
    "do-not-reply",
]

# Project / keyword hints that bump priority when found in subject or body.
HIGH_PRIORITY_KEYWORDS = [
    "pd data asset",
    "brd sign-off",
    "validation evidence",
    "recalibration",
]

# Anything matching these goes to the "Automated" bucket (tickets, system mail).
# These are regular-expression patterns, matched against subject + sender.
AUTOMATED_PATTERNS = [
    r"\bW-\d+\b",          # W-44821 style ticket ids
    r"servicenow",
    r"\bINC\d+\b",         # incident numbers
    r"\bRITM\d+\b",        # ServiceNow request items
    r"automated",
    r"notification",
]

# Phrases that signal a deadline / urgency in the body.
DEADLINE_PHRASES = [
    "eod", "end of day", "by today", "by tomorrow", "asap",
    "overdue", "due date", "deadline", "by friday", "by monday",
    "by end of", "need it", "blocked until",
]

# How many of the top-priority emails to actually send to the AI for
# summarizing (keeps model calls small). Buckets are computed for ALL mail;
# only this many get an AI summary.
MAX_AI_SUMMARIES = 25

# How far back to pull mail, in days. None = all unread in inbox.
LOOKBACK_DAYS = 14


# ---------------------------------------------------------------------------
# Overrides from the dashboard's Settings panel.
#
# The values above are the defaults. Anything saved from the dashboard goes to
# data/settings.local.json (gitignored) and replaces the matching default here
# at import time, so fetch_outlook.py and rules.py pick it up automatically.
# ---------------------------------------------------------------------------
import copy
import json
import os
import re
import sys

SETTINGS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "settings.local.json")

LIST_SETTINGS = [
    "HIGH_PRIORITY_SENDERS",
    "LOW_PRIORITY_SENDERS",
    "HIGH_PRIORITY_KEYWORDS",
    "AUTOMATED_PATTERNS",
    "DEADLINE_PHRASES",
]
INT_SETTINGS = {  # name -> (min, max)
    "MAX_AI_SUMMARIES": (0, 200),
    "LOOKBACK_DAYS": (1, 365),
}
EDITABLE = LIST_SETTINGS + list(INT_SETTINGS)

DEFAULTS = {name: copy.deepcopy(globals()[name]) for name in EDITABLE}


def current():
    """The settings in effect right now (defaults + saved overrides)."""
    return {name: copy.deepcopy(globals()[name]) for name in EDITABLE}


def validate(values):
    """Clean and check a settings dict from the dashboard. Raises ValueError."""
    cleaned = {}
    for name in LIST_SETTINGS:
        if name not in values:
            continue
        items = values[name]
        if not isinstance(items, list):
            raise ValueError(f"{name} must be a list")
        items = [str(i).strip() for i in items if str(i).strip()]
        if name == "AUTOMATED_PATTERNS":
            for pattern in items:
                try:
                    re.compile(pattern)
                except re.error as exc:
                    raise ValueError(f"Bad automated pattern {pattern!r}: {exc}")
        cleaned[name] = list(dict.fromkeys(items))  # drop duplicates, keep order
    for name, (lo, hi) in INT_SETTINGS.items():
        if name not in values:
            continue
        try:
            number = int(values[name])
        except (TypeError, ValueError):
            raise ValueError(f"{name} must be a whole number")
        if not lo <= number <= hi:
            raise ValueError(f"{name} must be between {lo} and {hi}")
        cleaned[name] = number
    return cleaned


def apply_overrides():
    """Reset to defaults, then apply data/settings.local.json if present."""
    module = globals()
    for name, value in DEFAULTS.items():
        module[name] = copy.deepcopy(value)
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            saved = validate(json.load(f))
    except FileNotFoundError:
        return
    except (ValueError, OSError) as exc:
        print(f"Ignoring {SETTINGS_PATH}: {exc}", file=sys.stderr)
        return
    module.update(saved)


def save_overrides(values):
    """Validate, write to settings.local.json, and apply. Returns current()."""
    cleaned = validate(values)
    os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
    tmp = SETTINGS_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, indent=2, ensure_ascii=False)
    os.replace(tmp, SETTINGS_PATH)
    apply_overrides()
    return current()


def reset_overrides():
    """Delete saved overrides and go back to the defaults above."""
    if os.path.exists(SETTINGS_PATH):
        os.remove(SETTINGS_PATH)
    apply_overrides()
    return current()


apply_overrides()
