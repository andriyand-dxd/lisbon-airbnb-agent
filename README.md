# Lisbon Airbnb agent

A Python helper for support agents handling the Lisbon check-in incident of 16 November 2026, when 60 guests could not check in.

It follows the *AirCover Rebooking and Refund Rules: Lisbon Check-In Incident*:

- **Safety first.** If a guest describes an injury or medical need, a threat or violence, nowhere safe to wait, an unaccompanied minor, or fear of a person, the only allowed action is `handoff_to_safety_agent`. No `issue_refund` and no `hold_booking` before the hand-off.
- **Rebooking** to a comparable home: dates covered, enough room for the party, at least as many bedrooms, `available` now, and at most 120% of the original nightly price.
- **Refund** of at most `total_paid`, never combined with a rebooking for the same nights.
- **Deadline:** every guest has a bed, a refund or a live safety agent before midnight.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
```

## Data

The incident data (tickets and open listings CSVs) is **not** in this repository: it holds guest details. Keep it locally in `Resources/`, which git ignores.

## Spec-driven development (GitHub Spec Kit)

The project uses [GitHub Spec Kit](https://github.com/github/spec-kit) with Claude Code.
The rules every feature must follow are in the constitution:
[`.specify/memory/constitution.md`](.specify/memory/constitution.md).

Set up once:

```powershell
uv tool install specify-cli
```

Then, in Claude Code from the repository root, build each feature with:

```text
/speckit-specify   what to build and why
/speckit-clarify   (optional) resolve open questions
/speckit-plan      how to build it, checked against the constitution
/speckit-tasks     break the plan into tasks
/speckit-implement build it, tests first
```

Specs land in `specs/<feature>/`. The Spec Kit scripts are the bash versions (`--script sh`), which run in Git Bash on Windows.

## Layout

```
.specify/      Spec Kit constitution, templates and scripts
.claude/skills Spec Kit commands for Claude Code (/speckit-*)
src/lisbon_agent/
  tickets.py   load the ticket CSV into Ticket records
tests/         pytest tests using small made-up fixtures
```
