# License and redistribution review

On 2026-11-13, this engineering review checked the available licenses, metadata, and explicit restrictions. Legal advice and full supply-chain certification were outside its scope.

| Component | Evidence and license | Decision |
|---|---|---|
| Original paper-qa core | Root LICENSE at the pinned commit is Apache-2.0. | Preserve the full original text, copyright and attribution, and Git history. Attribute new code to the team. |
| paper-qa-pypdf | The subpackage LICENSE and pyproject specify Apache-2.0. Its PyPDF dependency has its own license. | Prefer it for future text PDF parsing and pin the parser explicitly. This round did not install or run that parsing chain. |
| paper-qa-pymupdf / PyMuPDF | The subpackage declares AGPLv3. PyMuPDF has its own AGPL and commercial terms. | Exclude it from initialization. Review before distribution or network service. The root Apache license does not independently authorize unrestricted closed-source redistribution. |
| Docling / Nemotron | Review the subpackage LICENSE and pyproject and separately assess underlying models, services, and dependencies. | Skip optional extras, weight downloads, and services. Review model, data, and service terms separately. |
| Initialization venv | `initialization-environment-licenses.json` records installed metadata. | Pydantic, pytest, Ruff, and mypy are primarily MIT. pathspec is MPL-2.0, packaging offers Apache-2.0 or BSD-2-Clause, and typing_extensions is PSF-2.0. |
| Streamlit | Selected in the architecture and absent from the initialization environment. | Before UI integration, pin the exact version and check the official LICENSE, attribution, and transitive dependencies. |
| Models and APIs | No provider or model approval, credential access, or calls. | Check provider terms, weight licenses, authorization to transmit literature, prices, and budget before use. Open-source code licensing alone grants no model-use permission. |
| Paper PDFs, figures, Office files, and recordings in upstream tests | Present in the original baseline's local Git history. The root LICENSE does not establish redistribution rights for each item. | Exclude these from this round's shared materials. Review rights before uploading full history to a public or private GitHub repository. Copyright obligations also apply to private uploads. |
| Original course PDFs and audit handover | Local originals are retained with hashes. The audit report contains private absolute paths and environment information. | Keep `.local/materials/` ignored and out of Git and shareable packages. Record only necessary sources, pages, and summaries in team documents. |
| Team synthetic fixtures | Created for initialization with no real papers or member data. | Label them synthetic and use them to test logic. Real model and research evaluation require separate evidence. |

This round retains the dependency lock and excludes the virtual environment, wheels, and models from distribution. Before redistributing dependencies, collect and preserve licenses and NOTICE files for the exact versions. A scanner's license string covers only part of the obligations. The full upstream Git history includes older materials that require review before public upload. If maintaining the history conflicts with removing restricted data, the student must decide how to isolate restricted sources and reference them traceably while preserving the original baseline evidence.

This review checked pinned versions, metadata, and known restrictions. A vulnerability assessment against a full vulnerability database remains separate. The original pyproject keeps upstream LiteLLM version exclusions in place. Initialization does not upgrade or replace it.
