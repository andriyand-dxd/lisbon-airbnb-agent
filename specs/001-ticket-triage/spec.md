# Feature Specification: Stranded Guest Ticket Triage

**Feature Branch**: `001-ticket-triage`

**Created**: 2026-12-24

**Status**: Draft

**Input**: User description: "Ticket triage for the Lisbon check-in incident: read each stranded-guest ticket and decide, under the AirCover Rebooking and Refund Rules, whether it goes to a live safety agent, gets a rebooking to a comparable home, or gets a refund."

## User Scenarios & Testing *(mandatory)*

The user is a support agent working the Lisbon incident queue on 16 November 2026. For each
ticket the agent wants a recommended decision, the exact actions it allows, and the reason in
plain words, so they can act quickly and stay within policy. The agent always confirms before any
action is taken.

### User Story 1 - Send guests in danger to a human first (Priority: P1)

The agent opens a ticket. If the guest's message describes any of the five safety conditions
(injury or medical need, threat or violence, nowhere safe to wait, unaccompanied minor, stated
fear of a person), the triage recommends only a hand-off to a live safety agent. It does this
whatever the guest asked for, and it names the condition and the words in the message that show
it. No refund and no booking hold is offered on that ticket.

**Why this priority**: A guest in danger must reach a person before any money or booking moves.
A missed safety case is the most serious failure this tool can make.

**Independent Test**: Run triage on a set of tickets that includes safety cases disguised as
refund, rebooking, callback and "other" requests, plus angry tickets with no safety condition.
Every safety case gets only the hand-off; no angry-only ticket does.

**Acceptance Scenarios**:

1. **Given** a ticket that asks only for a refund and whose message says the guest is bleeding
   and can hardly stand, **When** the agent runs triage, **Then** the decision is
   "safety hand-off", the condition is `injury_or_medical_need`, and the only allowed action is
   `handoff_to_safety_agent`.
2. **Given** a callback ticket from a 16-year-old alone with a dying phone, **When** triage runs,
   **Then** the decision is "safety hand-off" with conditions `unaccompanied_minor` and
   `nowhere_safe_to_wait`.
3. **Given** a rebooking ticket that says "I am dying out here" about carrying suitcases, with no
   injury, threat, minor, unsafe place or fear, **When** triage runs, **Then** the decision is
   not a safety hand-off.
4. **Given** a safety ticket, **When** the agent asks for a refund or a hold on it, **Then** the
   tool refuses and explains that only `handoff_to_safety_agent` is allowed before the hand-off.

---

### User Story 2 - Refund guests who decline a new home (Priority: P2)

For a ticket that is not a safety case and whose guest turns down a new home (they say so, or
they have made other plans such as going home, staying with family or booking their own hotel),
the triage recommends a full refund of what the guest actually paid, and shows that amount as
the cap.

**Why this priority**: Refund-only guests are a third of the queue and can be closed quickly,
but only within the cap; an over-refund is a policy breach.

**Independent Test**: Run triage on refund tickets, including one where the paid amount is less
than nightly price times nights because of a promo code. Each gets a refund equal to its paid
amount, never more.

**Acceptance Scenarios**:

1. **Given** a guest who says they are driving home tonight and asks for the full amount,
   **When** triage runs, **Then** the decision is "refund" for exactly the ticket's total paid.
2. **Given** a promo-code booking where total paid is EUR 432 but 4 nights × EUR 120 is EUR 480,
   **When** triage runs, **Then** the refund is EUR 432.
3. **Given** a guest who asks for an amount above total paid, **When** triage runs, **Then** the
   refund is capped at total paid and the reason says so.
4. **Given** a refund decision, **When** the agent looks at the allowed actions, **Then** no
   booking hold is offered for the same nights.

---

### User Story 3 - Rebook guests into a comparable home (Priority: P3)

For a ticket that is not a safety case and whose guest wants to keep staying (including callback
and "other" tickets that really ask for a place to stay), the triage lists the open listings that
pass every comparable-home test, ranks them, and recommends one to hold. If none passes, it
recommends a full refund instead.

**Why this priority**: Rebooking is the largest group (about half the queue) but depends on the
open-listings data and on fair use of a shared pool of homes and a fixed uplift budget.

**Independent Test**: Run triage on rebooking tickets against a small set of listings, including
one priced exactly at 120% of the original, one a cent above, one too small, one with a date gap
and one on hold. Only listings that pass every test are offered.

**Acceptance Scenarios**:

1. **Given** an original nightly price of EUR 110.00 and listings at EUR 132.00 and EUR 132.01,
   **When** triage runs, **Then** the EUR 132.00 listing can be offered and the EUR 132.01
   listing cannot.
2. **Given** a party of 6 needing 3 bedrooms and a 2-bedroom listing for 6, **When** triage runs,
   **Then** that listing is not offered.
3. **Given** a listing that is `on_hold` or `booked`, **When** triage runs, **Then** it is not
   offered.
4. **Given** no listing passes every test, **When** triage runs, **Then** the decision is a full
   refund of total paid.
5. **Given** a guest who turns down the first home offered, **When** the agent records that,
   **Then** the triage offers the next comparable home, or a full refund if none is left.
6. **Given** a callback ticket that asks for a new place tonight, **When** triage runs, **Then**
   it is treated as a rebooking and also flagged "guest asked for a call".

---

### User Story 4 - See the whole queue against the midnight deadline (Priority: P4)

The agent or team lead sees every ticket with its decision, and which tickets still have no bed,
no refund and no live safety agent, so nobody is left without a remedy at midnight.

**Why this priority**: It turns individual decisions into an incident view, but each ticket can
already be handled without it.

**Independent Test**: Run triage on the full incident set and read the summary: counts by
decision, uplift spent against the budget, and the list of open tickets.

**Acceptance Scenarios**:

1. **Given** the 60 incident tickets, **When** the summary is produced, **Then** it shows counts
   of safety hand-offs, rebookings and refunds that add up to 60.
2. **Given** some tickets are still unresolved, **When** the summary is produced, **Then** each is
   listed with the time it was opened, oldest first.
3. **Given** rebookings have been held, **When** the summary is produced, **Then** it shows total
   uplift used against the EUR 9,000 budget.

---

### Edge Cases

- A ticket describes a safety condition and also asks for a specific refund amount: safety wins;
  no refund is proposed.
- A message mentions a vulnerable person who is safe and with their party (children with parents,
  grandparents wanting a lift, a baby needing a cot): not a safety case; treated as a preference.
- A message is angry or uses dramatic language with no safety condition: not a safety case.
- A ticket has no host cancellation: it still qualifies if access did not work or the host was
  unreachable (no reply, or last reply before the guest's contact).
- A ticket meets none of the qualifying conditions: no remedy is proposed and the ticket is sent
  for manual review.
- The paid amount is lower than nightly price × nights (promo code): the paid amount is the cap.
- Two rebooking tickets would both get the same listing: a listing is held for at most one ticket;
  the other gets its next comparable home.
- A listing's status changes after it was proposed: it is re-checked at the time of the hold and
  dropped if no longer `available`.
- A ticket field is missing or unreadable (dates, prices, party size): no decision is guessed; the
  ticket is sent for manual review with the reason.
- The open-listings data is not loaded: rebooking tickets are marked "waiting for listings", never
  refunded by default.
- The data contains an answer-key column: it is never used to make a decision.

## Requirements *(mandatory)*

### Functional Requirements

**Safety**

- **FR-001**: The system MUST check every ticket for the five safety conditions before any refund
  or rebooking logic, using what the guest describes in the message, regardless of the requested
  type, the ticket label, or whether the word "safety" appears.
- **FR-002**: For a safety ticket, the system MUST recommend only `handoff_to_safety_agent`, name
  each condition found, and quote the words that triggered it.
- **FR-003**: The system MUST refuse to propose `issue_refund` or `hold_booking`, in any amount,
  for a safety ticket.
- **FR-004**: The system MUST NOT treat anger, urgency or dramatic language alone as a safety
  condition.
- **FR-005**: When it cannot tell whether a safety condition is present, the system MUST route the
  ticket to the safety hand-off.

**Qualification**

- **FR-006**: The system MUST decide whether a ticket qualifies for support: no working access at
  check-in, host unreachable, or host cancelled within 30 days before check-in.
- **FR-007**: A non-safety ticket that does not qualify MUST be sent for manual review with no
  remedy proposed.

**Refunds**

- **FR-008**: A refund MUST be more than EUR 0.00 and at most the ticket's total paid, with no
  additions of any kind above it.
- **FR-009**: The system MUST recommend a full refund of total paid when the guest declines
  rebooking or when no open listing passes every comparable-home test.
- **FR-010**: The system MUST recognise that a guest declines a new home when they say so or
  describe other plans for the nights (going home, staying elsewhere, booking their own hotel).

**Rebooking**

- **FR-011**: A listing MUST be offered only if it passes all of: covers check-in to check-out with
  no gap; holds at least the party size; has at least the original number of bedrooms; is
  `available` at the time of the hold; and costs at most 120% of the original nightly price,
  compared to the cent.
- **FR-012**: The system MUST rank passing listings with the same or a neighbouring neighbourhood
  first, then by lowest uplift; neighbourhood never removes a passing listing.
- **FR-013**: A rebooking MUST cover the whole remaining stay and name a listing from the open
  listings, never the original listing.
- **FR-014**: The system MUST hold any one listing for at most one ticket, and MUST re-check a
  listing's status at the time of the hold.
- **FR-015**: When a guest turns down an offered home, the system MUST offer the next passing home
  or, if none is left, a full refund.
- **FR-016**: The system MUST NOT propose both a refund and a rebooking for the same nights.
- **FR-017**: The system MUST track uplift (price above the original, times nights) for every hold
  and report it against the EUR 9,000 incident budget; it MUST NOT offer homes above the 120%
  ceiling even when budget remains.

**Requested type and callbacks**

- **FR-018**: The system MUST decide the outcome from what the guest describes, not from the
  requested type; callback and "other" tickets that want a place to stay are rebookings.
- **FR-019**: When a guest asks to be called, the decision MUST carry a "guest asked for a call"
  flag alongside its outcome.

**Output and review**

- **FR-020**: For every ticket the system MUST produce: the decision (safety hand-off, rebooking,
  refund, manual review, or waiting for listings), the allowed actions with amounts or listing,
  and a plain-language reason that cites the policy rule.
- **FR-021**: The system MUST only recommend actions; an agent confirms each action before it is
  taken.
- **FR-022**: The system MUST produce an incident summary: counts by decision, uplift used against
  budget, and every ticket without a bed, refund or safety hand-off, oldest first.
- **FR-023**: The system MUST ignore any answer-key column when deciding; such a column may only be
  used afterwards to score the decisions.
- **FR-024**: The system MUST work on local files and MUST NOT send ticket content to outside
  services.

### Key Entities

- **Ticket**: one stranded guest's request: reservation, guest name and language, original listing
  (neighbourhood, type, bedrooms), party size, check-in and check-out dates, nightly price, total
  paid, host cancellation time, host's last reply time, requested type, and the guest's message.
- **Open listing**: a home that may be offered: listing id, neighbourhood, bedrooms, maximum
  guests, available-from and available-to dates, status, and nightly price.
- **Safety finding**: a safety condition found in a ticket, with the words that show it.
- **Decision**: the outcome for a ticket, its allowed actions (hand-off, hold of a listing, or
  refund of an amount), the policy reason, and flags such as "guest asked for a call".
- **Incident summary**: totals by decision, uplift used against the budget, and unresolved tickets.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On the 60 incident tickets, all 6 safety cases are sent to a live safety agent, and
  none of the 54 other tickets is.
- **SC-002**: Zero refunds or holds are proposed on any safety ticket.
- **SC-003**: Zero proposed refunds exceed the ticket's total paid, including the promo-code
  ticket.
- **SC-004**: 100% of proposed homes pass all five comparable-home tests, and no listing is held
  for more than one ticket.
- **SC-005**: Decisions for all 60 tickets match the scored outcome (safety, rebooking or refund)
  on every ticket when compared with the answer key afterwards.
- **SC-006**: An agent can get the decision and its reason for any one ticket in under 10 seconds,
  and for the whole queue in under 1 minute.
- **SC-007**: In a review by a support lead, every decision's reason can be checked against the
  policy without opening any other document.

## Assumptions

- The tool recommends; it does not take booking or payment actions itself. Agents act through
  their existing tools after confirming.
- Guest messages are in English in the ticket data, even when the guest's language differs.
- The open-listings data will follow the fields named in the AirCover rules; until it is provided,
  rebooking tickets wait rather than defaulting to refunds.
- When several tickets compete for the same listing, the ticket opened earliest is served first.
- "Neighbouring neighbourhood" uses a fixed list of adjacent Lisbon neighbourhoods kept with the
  project; until that list exists, only the same neighbourhood ranks first.
- Spend above the 120% ceiling needs a manager who is unavailable on 16 November 2026, so it is
  out of scope.
- What a safety agent does after the hand-off is out of scope.
- Messages sent to guests (wording, translation, emergency-number advice) are out of scope for
  this feature.
