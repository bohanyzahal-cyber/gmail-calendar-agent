# PRD — Gmail & Calendar Scheduling Agent

**Course:** יישומי בינה מלאכותית (BIU) · **Assignment:** L08 Bonus · **Owner:** _<group>_

## 1. Problem & Goal
Meeting requests arrive as ordinary, free-form emails ("can we meet Tuesday at
2?"). The goal is an **AI agent** that reads recent Gmail, understands these
natural-language requests, and either books the meeting in Google Calendar or
drafts a reply — with a human reviewing before anything is sent.

## 2. Users
A single mailbox owner who wants their inbox triaged for meeting requests and
their calendar kept current with minimal effort.

## 3. Scope
**In:** Gmail (read + draft) and Calendar (read + create) via OAuth; free-text
meeting detection (HE + EN); detail extraction; availability check; event
creation; draft replies; an offline mock mode for evaluation.
**Out:** non-Google mail; *sending* mail; deleting mail/events; recurring
meetings; multi-user/server deployment.

## 4. Functional Requirements
- **FR1 Scan** recent inbox messages only.
- **FR2 Classify** meeting vs non-meeting — ≥2 email types, including traps that
  carry a date/time but are not meetings (shipping notice, webinar, promo).
- **FR3 Extract** title, date, time, duration, location, participants from free
  text (HE + EN), resolving relative dates.
- **FR4 Availability** — check the primary calendar for the proposed slot.
- **FR5 Created** — slot free → create a Calendar event.
- **FR6 Declined** — slot busy → draft an alternative.
- **FR7 Needs-info (bonus)** — no concrete date/time → draft a question instead
  of guessing.
- **FR8 Report** — summarise actions taken and items skipped.

## 5. Non-Functional Requirements
- **Security:** OAuth token-based; `credentials.json` / `token.json` never
  committed; scopes limited to `gmail.modify` (no send) + `calendar`.
- **Intelligence (≥40% LLM):** all classification/extraction is LLM-driven, not
  rigid rules — and this is **measured** (see §7), not assumed.
- **Determinism:** an offline MOCK MODE makes tests and experiments reproducible.
- **Quality:** 38 automated tests, 100% coverage of backend logic.
- **Safety:** drafts only (never sends), never deletes.

## 6. Architecture
Brain = the Skill (LLM); Hands = the deterministic CLI + agent loop. Two modes,
mock and live, behind one interface. See [ARCHITECTURE.md](ARCHITECTURE.md).

## 7. Success Criteria (measured)
From `output/report.html` over the 18-email labeled dataset:
- Detection accuracy — rules **78%**, LLM/hybrid **100%**.
- Boundary handling — rules **45%**, LLM/hybrid **100%**.
- Action distribution — created 4 / declined 1 / needs_info 6 / ignored 7.
- Runs end-to-end from a clean clone (mock with no setup; live after OAuth).

## 8. Risks & Mitigations
| Risk | Mitigation |
|---|---|
| Non-meeting read as meeting | Negative-cue model; conservative "ask, don't guess" policy |
| Wrong timezone / relative date | Deterministic REFERENCE_DATE; ISO with offset |
| Leaking secrets | `.gitignore` + `.env.example`; `gmail.modify` (no send) |
| "Unverified app" consent block | App in Testing + self as Test user (documented) |
