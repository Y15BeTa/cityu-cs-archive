# PR 22 portable packaging fault tests

Date: 2026-11-23 HKT. Shared diagnostics test preparation.

The student authorized two additional negative cases for private Windows-drive and UNC
path text at the parent packaging boundary. The existing POSIX directory trap remains
in the test suite. The synthetic paths are text only. The one-shot filesystem fault targets
an exact, nonempty fixture events file. Expected output is a sanitized manifest and
sanitized retained events, or explicitly documented event omission. The legacy failure
verdict, report presence and identity fields are required.

OpenCode authored the two-file revision in the existing `papertrace-build-D` session
`ses_dfa7df443ffet9oRQj6OwnFnxj`. OpenCode reported model configuration
`deepseek/deepseek-flash`, variant `max`. This identifies the configured model label.
The first local API request returned HTTP 400 because its JSON used the wrong shape.
A session read showed the prompt was absent. The corrected request delivered prompt 47
as `msg_206a79570001iOB76HgUKlUc0d`, and its text was verified byte for byte on readback.
Raw API receipt and transcript are archived privately. The supervisor then scoped the
monkeypatch and tightened the checks for retained or omitted event artifacts.

Final supervisor verification used the existing interpreter with sockets disabled.
The diagnostics file collected and ran 76 cases with 39 passes and 37 availability
failures. The full offline run had 389 passes, 41 failures and 2 skips. All 356 paired
baseline outcomes matched their full-run counterparts (350 passed, 4 failed, 2 skipped).
Configured Ruff and whitespace checks passed. The new cases verify that failing-child
output contains the injected markers before stopping at the missing collector guard.
Runtime packaging fault and redaction verification is pending the real collector.

Changes are local test and design drafts. The GitHub proposal still points to its earlier
head. No actual Windows run, full upstream regression, Actions execution, or product-model
evaluation was performed for this revision. Review and publication remain human checkpoints.
