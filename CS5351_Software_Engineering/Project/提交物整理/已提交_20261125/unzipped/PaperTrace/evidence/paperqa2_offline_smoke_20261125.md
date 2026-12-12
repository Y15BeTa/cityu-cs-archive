# PaperQA2 offline baseline evidence

We reran the repository's existing `scripts/paperqa_smoke.py` in an isolated checkout with the pinned PaperQA2 upstream baseline `c692d0dfeac4a0296599f7fe21a253a58b7ac12a` and synthetic offline model substitutes. The smoke result was PASS with zero network connection attempts. With one selected synthetic source, the captured prompt contained the approved fact and omitted the pending and excluded markers, and the answer substitute was entered once. With an empty context in a fresh generation session, lazy retrieval and answer-model calls were both zero.

The separate demonstration capture shows a direct upstream query receiving a supplied synthetic passage and reaching its substitute once. PaperTrace's empty-approval control stops in D before reaching the B gateway, with zero answer-model entries and null accounting. These are separate boundary controls. A quality comparison would require matched inputs, genuine responses and independent scoring at the final evaluated SHA.

Reproduce the smoke from the checkout root with the locked runtime: `LITELLM_LOCAL_MODEL_COST_MAP=True PYTHONPATH=src:packages/paper-qa-pypdf/src python scripts/paperqa_smoke.py`. Record the output as a separate synthetic baseline artifact. The checked-in script uses an offline network fence.
