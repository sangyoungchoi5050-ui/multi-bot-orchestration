# ④ Tech spec — Multi-Bot Orchestration (interactive demo)

| | |
|---|---|
| Product | A single-page, interactive specification of an 11-role, 3-tier AI team |
| File | `01-pgm/index.html` (~62 KB, one file, no dependencies, no network) |
| Runtime | Any current browser; JavaScript required; no build step |
| Data | 11 roles, 3 scenarios, 6 rules, 8 routing rows, all in-file |
| Version | 1.0, 2026-12-06 |

---

## 1. Purpose and shape

The hard part of a multi-bot system is not creating bots. It is **routing, sequencing,
verifying, and stopping at the right moment**. This page exists to make those four things
visible and debatable before anyone configures a real team:

- what each role owns and must never do,
- what a handoff contains,
- where verification sits and that it can block delivery,
- where a human must approve an irreversible action.

A simulator is the cheapest correct medium: it costs less than a real deployment and it
cannot accidentally send anything.

---

## 2. Data model

```js
BOTS = [{
  id, tier: 1|2|3, icon,
  en, ko,                     // role name
  tagEn, tagKo,               // one-line duty
  roleEn, roleKo,             // paragraph
  getsEn/getsKo: string[],    // inputs
  givesEn/givesKo: string[],  // outputs
  guardEn/guardKo: string[],  // hard limits
  handEn/handKo               // next hop
}]
```

| Collection | Count | Used by |
|---|---|---|
| `BOTS` | 11 | diagram, detail panel, timeline names |
| `TASKS` | 3 | simulator |
| `PRINCIPLES` | 6 | rules grid |
| `ROUTES` | 8 | routing table |

`TASKS[i].steps[]` is an ordered script:

```js
{ bot:'marketing', kind:'work'|'intake'|'handoff'|'verify-fail'|'verify-pass'|'revise'|'deliver'|'approval',
  en, ko, issues?: [{en, ko}] }
```

Scripting the steps instead of asking a model keeps the demo deterministic: the same run
always teaches the same lesson, offline, at zero cost, with no chance of an unintended
external call.

---

## 3. State machine (simulator)

```text
idle ──Run/Step──▶ running ──last step, no gate──▶ done
                     │
                     └──last step, gate──▶ awaiting approval
                                              ├─ Approve ─▶ approved
                                              └─ Hold ───▶ held
Reset ─▶ idle (any state)
```

- `idx` = number of steps rendered.
- `gateState` = `null | 'approved' | 'held'`; a non-null value disables further stepping.
- `Run` uses `setInterval(750 ms)`; `Step` clears the interval and advances once.
- Language switch re-renders from state, so a run in progress keeps its position.

The approval card is generated only when `idx === steps.length && task.gate && gateState === null`.
Approve/Hold append the owner's decision message after the re-render, so the decision is
part of the visible trail.

---

## 4. Rendering and internationalisation

- **No framework.** Template strings build the diagram, the detail panel, the timeline,
  the rules and the routing table.
- **Two copies of every string.** Static text carries `data-en` / `data-ko`; dynamic
  objects carry `en` / `ko`. `applyLang()` rewrites `[data-en]` nodes and re-renders the
  dynamic sections.
- **One source of truth for names.** `BY[id]` indexes bots; the timeline and routing table
  resolve display names through it, so renaming a role changes every surface.
- **Accessibility.** Native `<button>` for roles and tasks, `aria-pressed` on the selected
  role, `aria-live="polite"` on the timeline and status, visible focus rings, 4.5:1 text
  contrast on body copy, layout reflows to one column under 900 px.

---

## 5. Extending it

**Add a role**

1. Append to `BOTS` with `tier: 2` and a unique `id`.
2. Add one line to `ROUTES` if it has a request type.
3. Reference it in a `TASKS.steps` entry. The grid auto-flows to a 3-column layout; a
   tenth specialist simply wraps.

**Add a scenario**

1. Append to `TASKS` with `steps` and optional `gate`.
2. Keep at least one `verify-pass` before `deliver`; otherwise the demo teaches the wrong
   habit.
3. If the scenario has an external action, set `gate` with a precise description of what
   approval covers.

**Keep the invariant:** no scenario reaches `deliver` without a verifier verdict, and no
external action completes without an approval step.

---

## 6. Deployment

- Static file: open locally, or upload as `index.html` to GitHub Pages, Vercel, Netlify,
  S3. No server, no environment variables.
- Nothing loads from a CDN; no fonts, no analytics, no cookies.
- Print: the page prints as a readable document; the sticky header stays at the top of the
  first page only in some browsers (acceptable for a spec).

---

## 7. Limits

| Limit | Consequence |
|---|---|
| Scripted scenarios | Does not test a real model's routing behaviour |
| No backend | No persistence, no multi-user, no audit log |
| Generic roles | A real deployment needs domain-specific tools and data connections |
| Two languages only | Adding a language means adding a third key per string |
| Animation ≠ execution | The page cannot prove a bot will behave; only the prompts and gates constrain it |

---

## 8. Test record (2026-12-06)

| Test | Method | Result |
|---|---|---|
| Page builds | headless Chromium DOM dump | 11 role nodes, 3 task buttons, 6 rule cards, 8 routing rows |
| Diagram detail panel | default `lead` render | role, gets/gives, guardrails present |
| Simulator step-through | scripted 8 clicks + 1 approval on the OSMU scenario | 9 messages: 4 work, 1 verify-fail with 3 issues, 1 verify-pass, 2 deliver, 1 approval; status `step 8 / 9 · approved` |
| Gate | approval card rendered at last step | Approve completes; Hold path leaves nothing published |
| Bilingual | EN default, KO switch | all static and dynamic strings switch; run position preserved |
| Network | static inspection | zero external requests |

Interaction automation used a headless DOM driver, not the site's own controls; a manual
click-through is the remaining check before publishing.

---

## 9. Roadmap

1. Export a run as a Markdown transcript for review meetings.
2. A "policy editor" panel: toggle which actions require approval and see the diagram change.
3. Import a role set from `bot-prompts.json` so the page and the prompts cannot drift.
4. Optional live mode: connect to a real orchestrator and replay actual handoffs (with a
   hard dry-run default).
