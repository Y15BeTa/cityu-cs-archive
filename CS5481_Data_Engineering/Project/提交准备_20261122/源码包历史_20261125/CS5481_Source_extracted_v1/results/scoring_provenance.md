# Scoring provenance and rules

`human_correct` is a single-rater score. The initial pass was produced with Claude's assistance and accepted after group review; no independent second-rater agreement was computed.

Scoring rule: 1 when all key facts are complete and correct, 0 otherwise; a refusal on an answerable question scores 0.

`human_correct` is left empty for unanswerable questions. `refusal_judgment` is written only as a `notes` prefix; `refusal_correct` keeps the evaluator's original value.
