# Local integration changes on 22 November 2026

Base: m2-review fdc00dcdc6b864891cf6e18ebd5f10f981389dd8, containing m5-eval 6ca8231dead7bf3d996ee35e4063f37a7f57a60f. This local candidate has not been pushed or merged.

- Added actual versus configured generation model checks and future-run index provenance to src/evaluate.py.
- Added eight offline regression tests and updated one existing fixture; 97 tests pass.
- Corrected Python example, presentation timing and package setup documentation.
- Declared M1 download/HTML-cleaning dependencies (requests and beautifulsoup4).
- Normalized Windows separators in frozen manifest paths for M1 chunking on POSIX.
- Added third-party source attribution.
- Preserved the frozen 29 questions, chunks and historical result CSVs byte for byte.
- No paid LLM requests or fresh semantic index build were made for this package.

The group should review these local changes before adopting them as its final source version. Missing provenance in historical runs cannot be repaired by adding metadata to later code.
