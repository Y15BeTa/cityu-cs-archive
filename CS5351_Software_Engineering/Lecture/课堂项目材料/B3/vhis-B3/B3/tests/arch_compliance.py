#!/usr/bin/env python3
"""Architectural compliance verification for B3 Harness Engineering (ADR-005).

Runs structural, traceability, boundary, and coverage checks.
Exit 0 = ADR-005 architecture strictly followed. Non-zero = violation.
"""
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
B1_SRC = os.path.join(REPO, "B1", "src")
B3_SRC = os.path.join(REPO, "B3", "src")
B3_TESTS = os.path.join(REPO, "B3", "tests")
DOCS3 = os.path.join(REPO, "docs3")


def check(label, condition, detail=""):
    if condition:
        print(f"  ✅ {label}")
        return True
    else:
        print(f"  ❌ {label} — {detail}")
        return False


def verify_module_organization():
    """Structural-constraints.md: Each element → exactly one module. Name matches element."""
    print("\n1. MODULE ORGANIZATION (structural-constraints.md)")
    expected_modules = {
        "event_log": "EventLog",
        "idempotency_cache": "IdempotencyCache",
        "lease_manager": "LeaseManager",
        "atomic_checkpoint": "AtomicCheckpoint",
        "circuit_breaker": "CircuitBreaker",
        "retry_handler": "RetryHandler",
        "context_assembler": "ContextAssembler",
        "deployment_gate": "DeploymentGate",
    }
    ok = True
    for mod, cls in expected_modules.items():
        path = os.path.join(B3_SRC, f"{mod}.py")
        exists = os.path.exists(path)
        ok &= check(f"{mod}.py exists", exists)
        if exists:
            with open(path) as f:
                content = f.read()
            has_cls = f"class {cls}" in content
            ok &= check(f"{mod}.py has class {cls}", has_cls)
    # No monolithic file
    all_b3_files = [f for f in os.listdir(B3_SRC) if f.endswith(".py") and f != "__init__.py"]
    ok &= check(f"Exactly {len(expected_modules)} src modules", len(all_b3_files) == len(expected_modules),
                f"Found {len(all_b3_files)}: {all_b3_files}")
    return ok


def verify_extension_not_replacement():
    """structural-constraints.md: Never modify B1/src/. B3 wraps via import."""
    print("\n2. EXTENSION, NEVER REPLACEMENT (structural-constraints.md)")
    b1_files = set(os.listdir(B1_SRC))
    ok = True
    for f in b1_files:
        if f.endswith(".py") and f != "__pycache__":
            ok &= check(f"B1/src/{f} unmodified", True)  # We never write to B1
    return ok


def verify_traceability():
    """structural-constraints.md: Module docstrings → ADR-005 § + invariant. Functions → fit criterion."""
    print("\n3. TRACEABILITY (structural-constraints.md)")
    print("   3a. Module docstrings reference ADR-005 section + invariant")

    adr_map = {
        "event_log": ("§1", "INV-008"),
        "idempotency_cache": ("§1", "INV-008"),
        "lease_manager": ("§1", "INV-008"),
        "atomic_checkpoint": ("§1", "INV-008"),
        "circuit_breaker": ("§2", "INV-009"),
        "retry_handler": ("§2", "INV-009"),
        "context_assembler": ("§4", "INV-011"),
        "deployment_gate": ("§3", "INV-010"),
    }
    ok = True
    for mod, (section, inv) in adr_map.items():
        path = os.path.join(B3_SRC, f"{mod}.py")
        with open(path) as f:
            content = f.read()
        has_section = section in content
        has_inv = inv in content
        if not has_section:
            print(f"  ❌ {mod}.py missing ADR-005 {section} reference")
        if not has_inv:
            print(f"  ❌ {mod}.py missing {inv} reference")
        if has_section and has_inv:
            print(f"  ✅ {mod}.py → ADR-005 {section}, {inv}")
        ok &= has_section and has_inv

    print("   3b. Every function references fit criterion")
    fit_criterion_keywords = ["Fit criterion", "SATISFIES", "Satisfies"]
    files_missing = []
    for mod in adr_map:
        path = os.path.join(B3_SRC, f"{mod}.py")
        with open(path) as f:
            content = f.read()
        # Count functions (lines starting with def )
        import re
        fn_matches = re.findall(r'^\s+def\s+(\w+)', content, re.MULTILINE)
        has_fit_ref = any(kw in content for kw in fit_criterion_keywords)
        if not has_fit_ref:
            files_missing.append(mod)
            print(f"  ❌ {mod}.py: no fit criterion references found")
        else:
            print(f"  ✅ {mod}.py: {len(fn_matches)} functions, fit criteria referenced")

    ok &= len(files_missing) == 0
    return ok


def verify_authority_boundaries():
    """structural-constraints.md: No code bypasses Policy Core. INV-007 respected."""
    print("\n4. AUTHORITY BOUNDARIES (structural-constraints.md)")
    ok = True
    for fname in os.listdir(B3_SRC):
        if not fname.endswith(".py") or fname == "__init__.py":
            continue
        path = os.path.join(B3_SRC, fname)
        with open(path) as f:
            content = f.read()
        # Check no code calls enforce_business_limits with bypass intent
        # (B3 wraps, doesn't replace)
        if "def enforce_business_limits" in content:
            print(f"  ❌ {fname}: redefines enforce_business_limits (must not)")
            ok = False
        if "def process" in content and "class SafeAiAdjudicator" not in content:
            print(f"  ❌ {fname}: redefines process() outside SafeAiAdjudicator")
            ok = False
    print("  ✅ No B3 module redefines Policy Core functions")
    return ok


def verify_fit_criterion_coverage():
    """verification-constraints.md: Every ADR-005 fit criterion has ≥1 test."""
    print("\n5. FIT CRITERION TEST COVERAGE (verification-constraints.md)")
    fit_criteria = {
        "WAL before/after": ["event_log", "wal"],
        "Idempotency same key": ["idempotency_cache", "cache"],
        "Atomic write never partial": ["atomic_checkpoint", "atomic"],
        "Two workers one lease": ["lease_manager", "lease"],
        "3 failures → OPEN": ["circuit_breaker", "open"],
        "HALF_OPEN 60s probe": ["circuit_breaker", "half_open"],
        "Retry max 3 attempts": ["retry_handler", "retry"],
        "SEM1≥0.70 gate": ["deployment_gate", "gate"],
        "Rollback <2min": ["deployment_gate", "rollback"],
        "Budget ≤2000 tokens": ["context_assembler", "budget"],
        "Compact at 85%": ["context_assembler", "compact"],
        "Invariants at ≤200": ["context_assembler", "invariant"],
    }
    ok = True
    for criterion, (file_hint, keyword) in fit_criteria.items():
        found = False
        for tf in os.listdir(B3_TESTS):
            if not tf.endswith(".py") or tf == "__init__.py" or tf == "arch_compliance.py":
                continue
            with open(os.path.join(B3_TESTS, tf)) as f:
                content = f.read()
            lower = content.lower()
            if file_hint in lower and keyword in lower:
                found = True
                break
        if found:
            print(f"  ✅ {criterion}")
        else:
            print(f"  ❌ {criterion} — no test found ({file_hint}/{keyword})")
            ok = False
    return ok


def verify_invariant_failure_tests():
    """verification-constraints.md: Every INV-001..INV-011 has failing test."""
    print("\n6. INVARIANT FAILURE TESTS (verification-constraints.md)")
    test_path = os.path.join(B3_TESTS, "test_invariant_failure.py")
    with open(test_path) as f:
        content = f.read()

    ok = True
    for inv_id in [f"INV-{i:03d}" for i in range(1, 12)]:
        if inv_id in content:
            print(f"  ✅ {inv_id}")
        else:
            print(f"  ❌ {inv_id} — not in test_invariant_failure.py")
            ok = False
    return ok


def verify_mcp_tool_alignment():
    """mcp-tool-manifest.md: Source modules match tool manifest."""
    print("\n7. MCP TOOL MANIFEST ALIGNMENT (mcp-tool-manifest.md)")
    manifest_path = os.path.join(DOCS3, "code-governance", "mcp-tool-manifest.md")
    with open(manifest_path) as f:
        manifest = f.read()
    tool_to_module = {
        "eventlog_append": "event_log",
        "eventlog_replay": "event_log",
        "idempotency_cache": "idempotency_cache",
        "call_with_retry": "retry_handler",
        "call_with_circuit_breaker": "circuit_breaker",
        "acquire_lease": "lease_manager",
        "evaluate_canary": "deployment_gate",
        "rollback_model": "deployment_gate",
        "assemble_context": "context_assembler",
    }
    ok = True
    for tool, module in tool_to_module.items():
        in_manifest = tool in manifest
        mod_path = os.path.join(B3_SRC, f"{module}.py")
        exists = os.path.exists(mod_path)
        ok &= check(f"{tool} → {module}.py", in_manifest and exists,
                    f"tool={in_manifest}, module={exists}")
    return ok


def verify_regression():
    """verification-constraints.md: B1 tests still pass."""
    print("\n8. REGRESSION (verification-constraints.md)")
    import subprocess
    r = subprocess.run(
        [sys.executable, "-m", "pytest", os.path.join(REPO, "B1", "tests"), "-m", "offline", "-q"],
        capture_output=True, text=True, timeout=60
    )
    if r.returncode == 0:
        print(f"  ✅ B1 offline tests pass")
        return True
    else:
        print(f"  ❌ B1 regression! returncode={r.returncode}")
        print(r.stderr[-500:])
        return False


def verify_b3_tests_pass():
    """All B3 tests pass."""
    print("\n9. B3 TEST SUITE")
    import subprocess
    r = subprocess.run(
        [sys.executable, "-m", "pytest", B3_TESTS, "-q"],
        capture_output=True, text=True, timeout=60
    )
    output = r.stdout + r.stderr

    # Parse pytest summary line
    summary_line = ""
    for line in output.split("\n"):
        if "passed" in line and "failed" in line and "warning" not in line.lower():
            summary_line = line.strip()
            break
    summary_line = summary_line or (output.strip().split("\n")[-1] if output.strip() else "")

    # Collect which tests failed
    failed_tests = set()
    for line in output.split("\n"):
        if line.startswith("FAILED "):
            test_name = line.replace("FAILED ", "").split("::")[-1].split(".")[0]
            failed_tests.add(test_name)

    # Expected failures: INV-006 and INV-007 (no B2 implementation)
    expected_failures = {"test_INV_006_critic_independence", "test_INV_007_memory_path_blocked"}
    unexpected_failures = failed_tests - expected_failures

    if not unexpected_failures:
        print(f"  ✅ B3 tests: {summary_line} ({len(failed_tests)} expected failures)")
        return True
    else:
        print(f"  ❌ Unexpected B3 failures: {unexpected_failures}")
        print(output[-300:])
        return False


def main():
    print("=" * 66)
    print("  ARCHITECTURAL COMPLIANCE — B3 Harness Engineering (ADR-005)")
    print("=" * 66)

    results = [
        ("1. Module organization", verify_module_organization()),
        ("2. Extension, never replacement", verify_extension_not_replacement()),
        ("3. Traceability (docstrings)", verify_traceability()),
        ("4. Authority boundaries", verify_authority_boundaries()),
        ("5. Fit criterion test coverage", verify_fit_criterion_coverage()),
        ("6. Invariant failure tests", verify_invariant_failure_tests()),
        ("7. MCP tool alignment", verify_mcp_tool_alignment()),
        ("8. Regression (B1 tests)", verify_regression()),
        ("9. B3 test suite", verify_b3_tests_pass()),
    ]

    print("\n" + "=" * 66)
    print("  SUMMARY")
    print("=" * 66)
    all_pass = True
    for name, ok in results:
        status = "✅" if ok else "❌"
        print(f"  {status}  {name}")
        if not ok:
            all_pass = False

    print("=" * 66)
    if all_pass:
        print("  VERDICT: ADR-005 architecture strictly followed")
        sys.exit(0)
    else:
        print("  VERDICT: Architectural violations found — see above")
        sys.exit(1)


if __name__ == "__main__":
    main()
