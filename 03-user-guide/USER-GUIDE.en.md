# ③ User guide — the multi-bot team in ten minutes

Open `01-pgm/index.html`. Everything runs offline in one page; no account, no network.

![Architecture](images/architecture.png)

---

## 1. What you are looking at

A three-tier operating model for AI assistants:

| Tier | Who | Job |
|---|---|---|
| 1 | Lead / Orchestrator | receives the request, picks one specialist, orders multi-step work, reports |
| 2 | Nine specialists | do the actual work: assistant, IP, cost, engineering, news, publishing, support, finance, marketing |
| 3 | Verifier | re-checks any result and can block delivery |
| outside | The Owner (you) | sets the goal, approves external actions, signs off |

The claim on the page is deliberately small and testable: **11 roles, 3 tiers, 2 human
gates, 0 external actions without approval.**

---

## 2. Read a role

Click any box in the diagram. The panel on the right shows:

- **role** — what it owns, in one paragraph;
- **gets / gives** — its inputs and outputs;
- **hands to** — where its work goes next;
- **guardrails** — what it must never do.

Start with the **Verifier**. It is the role most teams skip and the one that makes the
system safe: it checks the original source, not the draft's own citation, and a failed
item blocks delivery.

---

## 3. Run a request

![Simulator](images/simulator.png)

1. Pick one of the three requests at the top of the simulator.
2. Press **Run** to play it through, or **Step** to advance one message at a time.
3. Watch the timeline: every message shows sender → recipient and its type
   (intake, handoff, work, verify, revision, deliver, approval).
4. On the two publishing scenarios the run stops at a **Human approval required** card.
   Press **Approve** to see the external action complete, or **Hold** to see that nothing
   was published.

What each scenario demonstrates:

| Scenario | What to notice |
|---|---|
| Weekly operations report | three specialists contribute; the lead reconciles; the verifier re-adds totals and confirms the flagged items are visible |
| Public patent explainer | the verifier **fails** the draft for a legal conclusion and an unsourced figure; the specialist revises only those lines; second pass is clean |
| One article → six channels | the verifier fails three items (unsourced growth claim, banned superlative, caption over the platform limit); revision fixes exactly those; approval covers exactly those drafts |

Switch **EN / 한국어** in the header at any time; the whole page, including the timeline,
is bilingual.

---

## 4. Read the rules

Section 3 lists the six rules the model depends on:

1. Explicit ownership — one primary bot per request.
2. Verify before delivery — a FAIL blocks delivery.
3. External actions need a human.
4. Sources or silence — `[확인 필요]`, not a plausible guess.
5. One workspace per role — credentials never enter a prompt or a report.
6. Wait, do not start — background initiative is cost and risk.

Section 4 adds the routing table: the same request always lands with the same specialist,
and multi-step work always ends at the verifier.

---

## 5. Stand up your own team

The page is the design; the prompts are in `02-standard-prompts/`.

1. Create one bot per role. In a platform where the bot description acts as its system
   prompt (Grok Bots works this way), paste the matching prompt.
2. Fill in the two placeholders in a private copy: **the Owner** and **the Organization**.
   Do not add real client names to a public copy.
3. Create the lead first, then the nine specialists, then the verifier.
4. Give the lead the routing table and the two envelope formats; without them it will
   improvise and skip the verifier.
5. Add a routine only after the manual flow works: one morning briefing, one weekly cost
   review. Routines cost money and fail silently.
6. Keep every external action behind an approval. If your platform cannot pause for
   approval, do not give that bot a sending or publishing tool.

Test with the three files in `05-secure-data/requests/`: send one to the lead and compare
its routing with `expected_route`.

---

## 6. What this template does not do

- It does not call any model or service. The simulator is animation, not execution.
- It does not include credentials, real bots, or a scheduler.
- It does not decide your risk tolerance: whether a bot may e-mail a customer is your
  policy, not the template's.
- It does not make a bad prompt good. The value is the division of labour and the gate.

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| Nothing appears when pressing Run | Use Step once; if it still does nothing, reload — the page needs JavaScript only |
| Approval card does not appear | Only the two publishing scenarios have a gate; the weekly report ends without one |
| Timeline text is in the other language | Press EN / 한국어; the switch re-renders the whole run |
| Text too small on a phone | The layout collapses to one column; the diagram stays tappable |
