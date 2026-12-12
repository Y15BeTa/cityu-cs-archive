# A library synthetic fixtures

All text is handwritten synthetic material: no real papers or personal data.
The PDF reproduces the supplied ASCII payload including LF endings, trailing
spaces in xref entries and the terminal LF. Expected length: 634 bytes;
SHA256: `970046dfe2ba98dcfde18be259a7d72fc2554c9b92fd8cb1b62d15c75b966ed6`.
It contains one page, a Helvetica resource, content stream and xref/trailer.
Fixture integrity checks do not prove real PDF parsing.

`broken-delta.txt` is valid nonempty synthetic text. FakeIngest injects
`PARSE_FAILED` by basename; it is not a naturally corrupted parser input.
The fake records actual request bytes, identity, SHA and calls, and substitutes
only the proposed external ingest port, never A storage, hashing or service.
No PaperQA/model/network/OCR/metadata calls are made. A/B receipt semantics
remain PROPOSED_INTEGRATION, not a frozen B API.

Alternate versions, missing/empty/unsupported/oversize files, symlinks,
unselected sources and corrupted managed bytes are built only under tmp_path.
The supervisor ran the validation and supplied the results in chat. After the
explicit policy_ref correction, the test SHA256 was
`e056958793f7661f52075f8b0baffe2628ed36a50b3d47fe407e7c04cf0e3037`.
Final validation used a credential-free scratch path with ASCII characters.
A pytest selected all 33 collected tests (2 passed / 31 failed, exit 1).
The offline suite selected all 365 collected tests (334 passed / 31 failed,
exit 1). Both runs had zero collection or configuration errors, skips, xfails,
and xpasses. All 31 failures stopped before assertions with
IMPLEMENTATION_MISSING: papertrace.library; ASSERTIONS_NOT_REACHED.
The existing 332 tests and two new foundational self-checks passed.
The full offline suite and the full upstream regression require separate passes.

Ruff, mypy (existing src only), schema, and default static preflight exited 0.
Preflight recorded model_started=false. The supervisor did not run
--verify-runtime. See section 6 of the test plan for the original commands
and the supervisor's external records for the credential-free runner plugin
arguments and actual argv.

The supervisor also rendered the PDF to PNG with system sips (exit 0).
The original PDF retained its 634-byte length and SHA256 shown above and
matched the patch payload byte for byte. This confirms that the system
could open the PDF. PaperQA parsing and A import require separate evidence.

The earlier validation-01 full suite recorded 332 passed / 33 failed.
Two existing loopback sandbox tests failed with EPERM from mkdir under a
non-ASCII temporary path. Switching HOME/TMP and the report directory to
ASCII paths yielded 334 passed / 31 failed in validation-02-ascii and again
in validation-final. Shared tests and permissions were preserved. Earlier
failure logs were retained. The full evidence resides in the supervisor's
external records and final audit ZIP. The assistant did not read it.

Source implementation remains prohibited pending a GitHub Approve from an
independent student on the exact test commit.
Fixture/contract PASS alone is not A import PASS.
