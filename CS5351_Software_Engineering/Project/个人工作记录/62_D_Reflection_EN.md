# Module D personal reflection

Author: YU XXXX, Student ID: XXXX
Status: final text, about 499 words, aligned with the D to A handoff dated 25 November 2026.
Time: 2026-11-25 18:20 HKT.

I own module D. My responsibility is to decide which reviewed evidence may reach the answer model, and whether a draft may be released.

The most useful mistake I made was in the duplicate `sent` repair. PR #43 rejected a gateway response that reported the same evidence ID twice. The draft was refused correctly, and the observed attempt count disappeared with it. I only noticed because I asked what the next component would still receive.

I did not treat the repair as finished. Six cases were approved before any source edit: three where valid accounting must survive (one observed attempt, an explicit zero, an unknown count), and three controls where missing or invalid accounting must not be invented. On #43 the three valid cases failed and the three controls passed; on #50 all six passed, and the E-side replay kept `1`, `0` and `null` distinct through save, reopen and export.

Today repeated the pattern at a larger scale. I built the standalone answer panel with OpenCode and verified it with Streamlit's AppTest rather than only offline tests. That found a real defect the offline suite could not see: the panel's state class was re-created on every rerun, so `isinstance` was always false and a generated draft silently disappeared. I sent it back with the reproduction instead of editing the code myself.

The evaluator intake went through three review redirects. First my test double still let a known evidence ID carry amended text. Then the reported send set was taken from the draft instead of the captured outbound sequence. Then a valid draft with no accounting still produced a report row. Each time the reviewer asked for a negative test before the fix, and each time the test stayed red until the implementation changed. A fourth round added duplicate-key and non-finite-number rejection so the parser matches the gate that will judge it.

One failure was mine alone: I committed with a shared account's email, so a teammate who approved my pull request was also recorded as a commit author, and the gate rejected the approval as self-approval. The fix was not to argue with the gate but to correct the attribution and re-verify.

The lesson is not "write more tests". A rejection has two contracts: what must be refused, and what must stay legible to whoever comes next. I have added one question to my review routine — after a negative test, what does the caller still receive? — and I apply it to fixtures as well as to product code.

OpenCode wrote the implementations under the approved scope, independent reviewers approved the test commits and the implementation heads, and Codex ran verification. My contribution was the scope, the refusal to accept a correct-but-opaque failure, and the decision to make accounting and strict payload parsing tested contracts. The limits are real: the 9,000-token compression ceiling is only now being enforced, the real-provider evaluation is pending, and the panel is a standalone entry point rather than wired into the shared application.
