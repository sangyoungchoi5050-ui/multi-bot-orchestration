# ⑤ Secure input data — three sample requests

Three fictional work requests in the message-envelope format the template uses. Each is
safe to publish: no real client, person, amount, patent number or file path.

| File | Request | Route | External action |
|---|---|---|---|
| `01-weekly-ops-report.json` | Weekly operations one-pager | assistant → finance → lead → verifier | none |
| `02-public-patent-explainer.json` | Plain-language explainer of a published document | ip → publishing → verifier → lead | publish (approval) |
| `03-article-to-six-channels.json` | One article → five channels + schedule | marketing → verifier → lead | publish + schedule (approval) |

## Why these three

They cover the three shapes of delegated work:

1. **Internal synthesis** — several specialists contribute, nobody outside sees it.
2. **Knowledge work with a legal edge** — the verifier must stop a sentence that reads as
   legal advice, and the deliverable has a publication gate.
3. **Volume work with a rights edge** — many channel variants, one approval, and a
   verifier that catches an unsourced number, a banned superlative and a length overflow.

## Masking convention

| Item | Convention | Example |
|---|---|---|
| Client | letter + `사` | `A사`, `B사` |
| Person | family name + `**` | `김**`, `박**` |
| Phone | `010-****-****` | — |
| Amount | band | `1,200만~1,400만` |
| Patent / publication | no number at all | `공개문헌 A (가상)` |
| File path | workspace-relative | `shared/…`, `public/…` |

## Using them

- Load one into your orchestrator as the incoming assignment and let the lead produce the
  envelopes; compare its routing with `expected_route`.
- In the interactive demo (`01-pgm/index.html`), the same three scenarios are animated —
  the JSON is the machine-readable twin of what you see on screen.
- Never replace the fictional values with real customer data in a public copy. Keep a
  private variant outside the repository.
