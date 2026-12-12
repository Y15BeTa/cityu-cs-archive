# OpenCode Verify prompt draft

Draft for a future supervised OpenCode session. This prompt has not been sent.

Independently replay the PaperTrace B0 offline smoke on an isolated detached checkout of PaperQA2 commit `c692d0dfeac4a0296599f7fe21a253a58b7ac12a`. Use the existing tracked team smoke script. Record its source commit and SHA-256 and use locked dependencies from the local cache. Work with synthetic fixtures and the existing deterministic model substitutes. Keep all outputs in a private evidence directory. Use the project's authorized OpenCode model configuration and stop if the locked local runtime cannot be prepared offline. Leave the team working tree and GitHub unchanged.

Record the actual commands, exit codes, runtime versions, smoke report hash, observed network attempts, whether only the selected evidence reached the prompt, and which calls were counted for an empty selected set. Report any failure as observed. Keep the original OpenCode session and the student's real interventions as separate evidence. Give the raw export path and hash only after export succeeds. Produce an English redacted copy for submission review.
