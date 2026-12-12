# Initialization verification evidence

- `final-offline.xml` contains the actual final pytest JUnit results for the initialization suite. It records 170 tests, zero failures, zero errors, and zero skips. The full PaperQA2 upstream regression is a separate check.
- `offline-tests.txt` contains actual passing offline output. Its timing may come from an earlier rerun of the same version. Use `final-offline.xml` and the receipt tied to the final commit for the latest record.
- `contracts-tdd.txt` and `gates-tdd.txt` record actual RED/GREEN runs. Files matching `*-red*.txt` intentionally preserve earlier failure experiments.
- `opencode-runtime.json` contains the project configuration readback and 13 actual permission-engine probes. The probes execute no model calls or read, edit, or shell tools. End-to-end tool execution is a separate check.
- `*-gate.json` and `all-gates-initialization.json` show the partial initialization checks and outstanding course requirements. The aggregate run returned exit 2/BLOCKED and recorded only executed checks as PASS when warranted.
- `delivery-audit.json` records automated checks for required files, links, traceability, frozen source, anonymity, and small-sample timing. Human approval requires its own record.

For sharing, some logs replace the local home directory with `<HOME>`. Assertions, errors, pass counts, and timings retain their original values. The original logs stay in the local ignored directory `.local/raw-evidence/` and are excluded from the shared package. Failure experiments, post-fix passing runs, and unexecuted checks have separate records. Course completion requires evidence beyond this directory.
