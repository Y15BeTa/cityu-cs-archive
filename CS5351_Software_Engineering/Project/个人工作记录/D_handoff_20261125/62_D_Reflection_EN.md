# Module D personal reflection (draft for Report.md)

Author: YU XXXX, Student ID: XXXX
Status: final draft for the report (target 300–500 words). The three-sentence core is the seed; the section after it is the report-ready text.

## Three-sentence core

1. In the first duplicate-`sent` repair I was satisfied with a failure path that refused the draft correctly but also discarded the attempt count we had just observed.
2. I confirmed the gap with tests before any code changed: three valid-accounting cases failed on #43, three invalid-accounting controls passed, and all six passed after #50.
3. Next time I will write "what must survive a rejection" into the design and the first test plan, so the failure path is a tested contract rather than a review discovery.

## Reflection

I own module D. My responsibility is to decide which reviewed evidence may reach the answer model, and whether a draft may be released.

The most useful mistake I made was in the duplicate `sent` repair. PR #43 rejected a gateway response that reported the same evidence ID twice. I checked that the draft was refused with an empty body and citations, and was satisfied. I did not check what a caller could still read after the refusal. A replay showed that the failed call returned no result object at all, so the attempt count we had just observed disappeared with it. The refusal was right; the record of why it happened was gone.

I did not treat the repair as finished. Six cases were approved before any source edit: three where valid accounting must survive (one observed attempt, an explicit zero, and an unknown count), and three controls where missing or invalid accounting must not be invented. On #43 the three valid cases failed and the three controls passed. On #50 the draft is still rejected, but the validated provider, model and attempt count moved into a separate outcome field; all six passed, and the E-side replay kept `1`, `0` and `null` distinct through save, reopen and export.

The lesson is not "write more tests". A rejection has two contracts: what must be refused, and what must stay legible to the next component. I had written the first into the plan and left the second implicit. I have added one question to my review routine — after a negative test, what does the caller still receive? — and I will put a failure-path observability clause into the design and first test plan of the next slice, with one round-trip test for the rejected outcome.

I did not do this alone. OpenCode wrote the implementation under the approved scope, an independent reviewer approved the test commit and the implementation head, and Codex ran the verification. My contribution was the scope, the refusal to accept a correct-but-opaque failure, and the decision to make accounting a tested contract. The limit is real: the real-provider evaluation and the public page wiring are still open, so I can describe the offline behaviour but not claim the feature is finished.
