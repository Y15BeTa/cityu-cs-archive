"""Offline integrity and claim audit for the D report; no product execution."""
import ast
import base64
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from pytest_socket import disable_socket
import yaml


def main():
    repo, records, output = map(Path, sys.argv[1:4])
    disable_socket()
    head = "8f0866675157b3e8fdce264ba3cd6e65e8e3892f"
    checks = []
    files = {}

    def check(name, condition):
        assert condition, name
        checks.append(name)

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo)

    def load(name):
        path = records / "历史会话" / name
        raw = path.read_bytes()
        files[name] = {"sha256": sha256(raw).hexdigest(), "bytes": len(raw)}
        return json.loads(raw)

    check("target-head", git("rev-parse", "HEAD").decode().strip() == head)
    check("target-clean-before", not git("status", "--porcelain=v1", "--untracked-files=all"))
    identities = {}
    for name in (
        "src/papertrace/answer/generation.py", "src/papertrace/answer/b_gateway_adapter.py",
        "src/papertrace/answer/release.py", "src/papertrace/answer/c_adapter.py",
        "src/papertrace/contracts.py", "src/papertrace/retrieval/gateway.py",
        "test/offline/test_answer_generation.py", "test/offline/test_answer_release.py",
        "test/offline/test_d_malformed_generation_accounting.py",
        "test/evaluation/cases.json", "scripts/semantic_evidence.py",
        "prompts/prompt_v1.0.yaml",
    ):
        raw = (repo / name).read_bytes()
        check("committed-bytes:" + name, raw == git("show", f"{head}:{name}"))
        identities[name] = {"sha256": sha256(raw).hexdigest(), "git_blob": git("rev-parse", f"{head}:{name}").decode().strip()}

    cases_raw = (repo / "test/evaluation/cases.json").read_bytes()
    dataset_hash = sha256(cases_raw).hexdigest()
    check("frozen-dataset", dataset_hash == "31726e394116c7c12c059253a7a2389c09ff6694ca26f61ba22b44bd767ada0e")
    cases = json.loads(cases_raw)["cases"]
    case = next(c for c in cases if c["id"] == "QUAL-02")
    capture = load("20261124_BD_Actual_Message_Offline_Result.json")
    check("capture-reference-head", capture["head"] == head and capture["dataset_sha256"] == dataset_hash)
    check("capture-frozen-question", case["input"]["question"] in capture["request"][1]["content"])
    check("capture-frozen-evidence-order", capture["sent_ids"] == [e["id"] for e in case["input"]["approved_evidence"]])
    system = yaml.safe_load((repo / "prompts/prompt_v1.0.yaml").read_bytes())["system"]
    check("capture-system-equals-yaml", capture["request"][0]["content"] == system)
    check("candidate-system-hash", sha256(system.encode()).hexdigest() == "4b27db3ce01ee417795f3312e024d1305de70955b5bf3e26d3192c4814154fbe" and len(system.encode()) == 572)
    check("candidate-prompt-not-committed-at-D50", not (repo / "prompts/answer-system-v1.0.txt").exists())
    check("stored-template-rejection", capture["validator_result"] == "request-invalid-structured-material")
    check("stored-capture-model-double-only", capture["model_double_attempts"] == 1 and capture["product_model_calls"] == 0)

    accounting = load("20261124_D50_E35_Rejected_Accounting_Result.json")
    remote = json.loads((records / "历史会话/20261124_D_Resume_Evidence.json").read_text())
    def e_bytes(path):
        item = remote["E_source_blobs"][path]
        check("E-fetch-succeeded:" + path, item["exit_code"] == 0 and item["argv"][-1].endswith("ref=91338a42a3ec239fbf48c33b6dcd32de996af9f9"))
        raw = base64.b64decode(item["response"]["content"])
        blob = subprocess.check_output(["git", "hash-object", "--stdin"], input=raw, cwd=repo).decode().strip()
        check("E-api-git-blob:" + path, blob == item["response"]["sha"])
        return raw
    check("accounting-heads", accounting["D_head"] == head and accounting["E_head"] == "91338a42a3ec239fbf48c33b6dcd32de996af9f9")
    for label, count in (("observed", 1), ("zero", 0), ("unknown", None)):
        value = accounting["cases"][label]
        check("stored-accounting:" + label, value == {"attempts_saved_and_exported": count, "generation_reason": "RESULT_SHAPE_INVALID", "draft_status": "failed", "release_reason": "DRAFT_NOT_RELEASABLE"})
    probe = records / "历史会话/20261124_D50_E35_Rejected_Accounting_Probe.py"
    check("accounting-probe-hash", sha256(probe.read_bytes()).hexdigest() == accounting["probe_sha256"])
    for name, expected in accounting["E_report_blob_sha256"].items():
        check("E-committed-report-blob:" + name, sha256(e_bytes(f"src/papertrace/reports/{name}")).hexdigest() == expected)
    check("contracts-identical-D50-E35", git("show", f"{head}:src/papertrace/contracts.py") == e_bytes("src/papertrace/contracts.py"))

    stale = load("20261124_D_Stale_Handoff_Probe_Result.json")
    check("stored-generation-revocation", stale["review_reset_during_generation"]["generation_reason"] == "STALE_REVIEW_DURING_GENERATION")
    check("stored-snapshot-rejection", stale["corpus_reimport_during_generation"]["release_reasons"] == ["SNAPSHOT_SCOPE_MISMATCH"])
    check("older-replay-labelled-older-head", stale["pinned_components"]["D"] == "c36ad0bffb5b7e7d0465e0b7309e14d2098c400d")
    preflight = load("20261124_BD_Semantic_Request_Preflight_Result.json")

    prompt = (records / "历史会话/20261124_OpenCode_D_Duplicate_Sent_Fix_Prompt_EN.txt").read_text()
    session_path = records / "历史会话/20261124_OpenCode_D_Duplicate_Sent_Fix_Session.jsonl"
    events = [json.loads(line) for line in session_path.read_text().splitlines() if line.strip()]
    check("historical-OpenCode-session-id", {e["sessionID"] for e in events} == {"ses_df432d66affeKQLMHJb0TYkNc6"})
    check("historical-prompt-file-nonempty", bool(prompt.strip()))
    session_identity = {"session_id": events[0]["sessionID"], "sha256": sha256(session_path.read_bytes()).hexdigest(), "events": len(events), "prompt_sha256": sha256(prompt.encode()).hexdigest(), "scope": "Historical implementation session, not a new OpenCode dispatch"}

    required_nodes = {
        "test/offline/test_answer_generation.py": ["test_gn_d01_no_approved_evidence_abstains_before_generation", "test_gn_d10_bridge_boundary_mixed_known_and_unknown_citations_fail_unknown_citations"],
        "test/offline/test_answer_release.py": ["test_review_revision_is_checked_before_digest", "test_snapshot_scope_mismatch_blocks_before_projection_assessment"],
        "test/offline/test_d_malformed_generation_accounting.py": ["test_rejected_gateway_result_retains_valid_accounting", "test_rejected_gateway_result_does_not_invent_accounting"],
    }
    for path, names in required_nodes.items():
        functions = {node.name for node in ast.walk(ast.parse((repo / path).read_text())) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        check("trace-nodes:" + path, set(names) <= functions)

    link_count = 0
    for name in ("60_D_Report_and_Demo_EN.md", "61_BD_Semantic_Evaluation_Handoff_EN.md"):
        for dest in re.findall(r"\]\(([^)]+)\)", (records / name).read_text()):
            if "://" in dest or dest.startswith("#"):
                continue
            target = (records / dest.split("#")[0]).resolve()
            check("local-link:" + name + ":" + dest, target.is_file())
            link_count += 1
    check("target-clean-after", not git("status", "--porcelain=v1", "--untracked-files=all"))
    result = {
        "checked_at": datetime.now(ZoneInfo("Asia/Hong_Kong")).isoformat(),
        "scope": "Offline evidence integrity, source identity and report claim audit. Existing behavioural results were read, not rerun. This is not a product test or semantic evaluation.",
        "head": head, "passed_checks": len(checks), "checks": checks,
        "source_identities": identities, "evidence_files": files,
        "historical_OpenCode": session_identity, "local_report_links_checked": link_count,
        "candidate_system_bytes": len(system.encode()), "candidate_system_sha256": sha256(system.encode()).hexdigest(),
        "target_clean_before_and_after": True, "sockets_disabled": True,
        "product_model_calls_this_audit": 0, "product_tests_rerun": False,
        "limitations": ["No accessible B serializer candidate was found in the separately captured GitHub queries.", "The raw captured user message remains a prose template rejected by Gate 4.", "Empty-review versus accepted-review uses changed inputs, so it is not the course baseline comparison.", "Earlier multi-component replays retain their recorded component SHAs; no new combined acceptance is claimed."]
    }
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"passed_checks": len(checks), "local_links": link_count, "product_model_calls": 0, "product_tests_rerun": False}))


if __name__ == "__main__":
    main()
