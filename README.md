# Multi-Bot Orchestration — a three-tier operating model for AI assistants

**Eleven role-specific bots, one lead that routes work, and a verifier that can block
delivery.** This repository is the architecture, the prompts, and an interactive simulator
you can run in one file.

```bash
open 01-pgm/index.html
```

No build, no server, no network, no account.

---

## The idea

One general assistant hits a ceiling quickly: it drafts, researches, calculates, publishes
and checks its own work, and the owner has no way to see where it went wrong. Splitting the
work into roles only helps if four things are explicit:

1. **who owns the request** — exactly one primary role;
2. **what a handoff contains** — a fixed envelope, not a chat message;
3. **who can say no** — a verifier that checks the original source and blocks delivery;
4. **where the human stands** — every irreversible action waits for an approval that names
   the exact draft.

That is the whole model. The page makes it visible; the prompts make it reproducible.

---

## What is in the box

| # | Part | Where |
|---|---|---|
| ① | **Working program** — interactive architecture & simulator | `01-pgm/index.html` |
| ② | **Standard prompts** — 11 role prompts + shared protocol (EN/KO/JSON) | `02-standard-prompts/` |
| ③ | **User manual** — ten-minute tour, how to stand up your own team | `README.md` · `README.ko.md` · `03-user-guide/` |
| ④ | **Tech spec** — data model, state machine, i18n, extension, limits, tests | `04-tech-spec/` |
| ⑤ | **Secure input data** — three fictional requests with masking | `05-secure-data/requests/` |

---

## The eleven roles

| Tier | Role | One-line duty |
|---|---|---|
| 1 | Lead / Orchestrator | routes, sequences, tracks, reports; never executes |
| 2 | Executive Assistant | minutes, briefings, drafts; no mail or calendar |
| 2 | IP & Compliance | search, deadlines, fees, licensing; no filings or payments |
| 2 | Efficiency & Cost | usage, credits, consolidation; never changes a plan |
| 2 | Engineering Runner | drives a local coding agent, tests it, never leaks secrets |
| 2 | News & Signal | keyword watch with a link on every claim |
| 2 | Publishing | plan, chapters, editing, finished file |
| 2 | Customer Support (RAG) | answers only from supplied documents; escalates unknowns |
| 2 | Finance & Receipts | receipts to a sheet; never guesses an amount |
| 2 | Marketing OSMU | one source to many channels; publishing waits |
| 3 | Verifier | re-checks sources, numbers, rights; PASS or FAIL |

---

## The simulator

Pick one of three requests, press **Run**, and watch the handoffs:

- **Weekly operations report** — three specialists contribute, the lead reconciles, the
  verifier re-adds the totals.
- **Public patent explainer** — the verifier fails a draft for a legal conclusion and an
  unsourced figure; the specialist fixes only those lines.
- **One article → six channels** — three failures (unsourced claim, banned superlative,
  over-length caption), one revision, one approval that covers exactly those drafts.

Both publishing scenarios stop at a **human approval** card. Approve to see the action
complete; Hold to see that nothing was published.

The page is bilingual: **EN / 한국어** in the header.

---

## Stand up your own team

1. Create one bot per role and paste the matching prompt from `02-standard-prompts/`.
2. Replace the two placeholders — *the Owner*, *the Organization* — in a **private** copy.
3. Give the lead the routing table and the two envelope formats.
4. Add routines only after the manual flow works (one morning briefing, one weekly cost
   review).
5. Keep every external action behind an approval. If the platform cannot pause for
   approval, do not give that bot a sending or publishing tool.

Test with `05-secure-data/requests/`: send one to the lead and compare its routing with
`expected_route`.

---

## Design principles

1. **Explicit ownership** — one primary bot per request.
2. **Verify before delivery** — a FAIL blocks delivery; silence is not a pass.
3. **External actions need a human** — send, publish, pay, file, delete.
4. **Sources or silence** — `[확인 필요]`, never a plausible guess.
5. **One workspace per role** — credentials never enter a prompt or a report.
6. **Wait, do not start** — background initiative is cost and risk.

---

## Privacy and publication safety

- Every name, company and figure in the simulator is fictional.
- Personal data is masked: `김**`, `A사`, `010-****-****`; amounts use bands.
- No patent number, patent claim analysis, client contract value, credential or server path appears
  in this repository. See `05-secure-data/README.md` for the convention.
- The page makes no network request.

If you adapt this template, keep your real configuration outside the public copy. The
template is useful because it is generic.

---

## Repository layout

```text
.
├─ README.md / README.ko.md
├─ 01-pgm/index.html
├─ 02-standard-prompts/
│  ├─ bot-prompts.en.md
│  ├─ bot-prompts.ko.md
│  └─ bot-prompts.json
├─ 03-user-guide/USER-GUIDE.en.md, .ko.md, images/
├─ 04-tech-spec/TECH-SPEC.en.md, .ko.md
└─ 05-secure-data/
   ├─ requests/01-weekly-ops-report.json
   ├─ requests/02-public-patent-explainer.json
   ├─ requests/03-article-to-six-channels.json
   └─ README.md
```

---

## Status

Version 1.0 (2026-12-06). Built by the author of the AI Marketing article series — 36 years
in semiconductor design and B2B sales, now AI consulting for small firms. The pattern comes from running an
eleven-bot team on Grok Bots for real work: a lead that routes, specialists that execute,
and a verifier that has stopped more than one bad number from reaching a customer.
