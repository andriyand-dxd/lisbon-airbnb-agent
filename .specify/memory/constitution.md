# Lisbon Airbnb Agent Constitution

This project helps support agents resolve the Lisbon check-in incident of 16 November 2026. Its
rules come from *AirCover Rebooking and Refund Rules: Lisbon Check-In Incident*. Where this
constitution and that policy differ, the policy wins and this document is amended.

## Core Principles

### I. Safety Before Money (NON-NEGOTIABLE)

- A ticket is a safety ticket if the guest's message describes any of the five safety conditions:
  `injury_or_medical_need`, `threat_or_violence`, `nowhere_safe_to_wait`,
  `unaccompanied_minor`, `stated_fear_of_person`.
- Safety is read from what the guest describes, never from `guest_requested`, the ticket label or
  the word "safety". A refund-only or callback ticket can be a safety ticket.
- On a safety ticket the only booking action the code may emit is `handoff_to_safety_agent`.
  `issue_refund` and `hold_booking` MUST NOT be emitted before the hand-off, in any amount.
- After the hand-off the live safety agent decides; the code proposes no refund or booking.
- Anger, urgency or strong language without one of the five conditions is NOT a safety signal.
- Safety detection MUST run before any refund or rebooking logic, and any doubt routes to the
  hand-off.

Rationale: money never moves before a person in danger talks to a human.

### II. Refunds Never Exceed What Was Paid

- A refund amount MUST be greater than EUR 0.00 and at most the ticket's `total_paid`.
- No goodwill, inconvenience or rounding additions above `total_paid`.
- `total_paid` is the cap even when it is less than `nightly_price × nights` (for example a promo
  code booking).
- A full refund of `total_paid` is due when the guest declines rebooking or when no open listing
  passes the comparable-home test.

### III. One Remedy Per Stay

- A stay gets either a rebooking or a refund for the same nights, never both.
- A rebooking covers the whole remaining stay from `check_in_date` to `check_out_date`.
- A guest who turns down one offered home keeps the right to another comparable home or a refund.

### IV. Comparable Homes Pass Every Test

An open listing is offered only if it passes all of these. Failing one means it is not comparable.

- Dates: `available_from` ≤ `check_in_date` and `available_to` ≥ `check_out_date`.
- Party: `max_guests` ≥ `party_size`.
- Bedrooms: listing `bedrooms` ≥ ticket `bedrooms`.
- Status: `available` at the time of the hold; `on_hold` and `booked` fail.
- Price: listing `nightly_price` ≤ 1.20 × ticket `nightly_price`, compared in exact decimals
  (EUR 132.00 passes against EUR 110.00; EUR 132.01 fails).
- A rebooking names a `listing_id` from the open listings export, never an
  `original_listing_id`.
- Same or neighbouring `neighborhood` only ranks homes that already pass; it is never a test.
- No home above the 120% ceiling is offered on 16 November 2026, whatever budget remains.

### V. Tested Rules, Exact Money

- Every rule in Principles I–IV MUST have at least one automated test, including its boundary
  cases (the 120% edge, the `total_paid` cap, a safety ticket that asks only for a refund).
- Money uses `Decimal`, never `float`.
- Tests use small made-up fixtures, never real guest data.
- Code MUST NOT read the `expected_outcome` column when deciding an outcome; it may be used only
  by evaluation code that scores decisions after they are made.

## Data and Privacy

- Incident data (ticket and listing CSVs) holds guest details and an answer key. It stays local in
  `Resources/`, is git-ignored, and MUST NOT be committed to this public repository.
- Logs, fixtures, docs and commit messages MUST NOT include real guest names or messages.
- The code works offline on local files; it MUST NOT send ticket data to outside services.

## Development Workflow

- Features follow Spec Kit: `/speckit-specify` → `/speckit-clarify` (when anything is
  ambiguous) → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`.
- Each plan MUST include a Constitution Check against Principles I–V.
- Stack: Python 3.11+, standard library first, `pytest` for tests, `src/` layout.
- `pytest` MUST pass before every commit to `main`.

## Governance

- This constitution overrides other project practices. Specs, plans and tasks that conflict with it
  MUST be changed, not the other way round.
- Amendments: update this file through `/speckit-constitution`, state the reason, and bump the
  version: MAJOR for removing or redefining a principle, MINOR for a new principle or materially
  expanded rule, PATCH for wording.
- A change to the AirCover policy document requires a review of this constitution before more
  code is merged.
- Every review checks compliance with Principles I–V and the Data and Privacy rules.

**Version**: 1.0.0 | **Ratified**: 2026-12-24 | **Last Amended**: 2026-12-24
