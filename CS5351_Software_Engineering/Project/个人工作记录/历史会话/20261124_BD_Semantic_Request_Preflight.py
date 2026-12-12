"""Exercise the adopted request validator offline with candidate message fixtures."""
from copy import deepcopy
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
import sys

from pytest_socket import disable_socket
import yaml


PINNED_HEAD = "8f0866675157b3e8fdce264ba3cd6e65e8e3892f"
DATASET_HASH = "31726e394116c7c12c059253a7a2389c09ff6694ca26f61ba22b44bd767ada0e"


def main() -> None:
    repo = Path(sys.argv[1]).resolve()
    head = check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    if head != PINNED_HEAD:
        raise ValueError(f"Expected reviewed #50 head {PINNED_HEAD}")
    paths = (
        "test/evaluation/cases.json",
        "test/evaluation/report-schema.json",
        "prompts/prompt_v1.0.yaml",
        "scripts/semantic_evidence.py",
        "scripts/gate_evidence.py",
        "scripts/semantic_changes.py",
    )
    for path in paths:
        committed = check_output(["git", "show", f"HEAD:{path}"], cwd=repo)
        if committed != (repo / path).read_bytes():
            raise ValueError(f"Working copy differs from reviewed head: {path}")

    disable_socket()
    cases_path = repo / paths[0]
    frozen = cases_path.read_bytes()
    assert sha256(frozen).hexdigest() == DATASET_HASH
    cases = json.loads(frozen)["cases"]
    quality = [case for case in cases if case["kind"] == "real-model-quality"]
    deterministic = [case["id"] for case in cases if case["kind"] == "deterministic"]
    assert [case["id"] for case in quality] == [f"QUAL-{i:02}" for i in range(1, 7)]
    assert deterministic == [f"DET-{i:02}" for i in range(1, 5)]
    system = yaml.safe_load((repo / paths[2]).read_bytes())["system"]
    assert isinstance(system, str) and system.strip()

    spec = spec_from_file_location("papertrace_preflight_validator", repo / paths[3])
    assert spec is not None and spec.loader is not None
    validator = module_from_spec(spec)
    spec.loader.exec_module(validator)

    offered = []
    for case in quality:
        inputs = case["input"]
        evidence = inputs["approved_evidence"]
        material = {"question": inputs["question"], "approved_evidence": evidence}
        request = [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(material, ensure_ascii=False)},
        ]
        item = {"request": request, "sent_ids": [entry["id"] for entry in evidence]}
        validator._check_request(item, case, system)
        for excluded in inputs.get("excluded_evidence", []):
            assert excluded["text"] not in str(request)
        offered.append({"case_id": case["id"], "sent_ids": item["sent_ids"],
                        "possible_repeats": [1, 2, 3]})
        if case["id"] == "QUAL-03":
            negative_source, negative_case = item, case

    rejected = {}
    for name, expected in (
        ("extra_role", "request-message-envelope-mismatch"),
        ("changed_system", "request-system-prompt-mismatch"),
        ("changed_evidence", "request-question-evidence-or-sent-ids-mismatch"),
        ("excluded_evidence", "request-question-evidence-or-sent-ids-mismatch"),
    ):
        candidate = deepcopy(negative_source)
        messages = candidate["request"]
        if name == "extra_role":
            messages.append({"role": "assistant", "content": "extra"})
        elif name == "changed_system":
            messages[0]["content"] += " "
        else:
            material = json.loads(messages[1]["content"])
            if name == "changed_evidence":
                material["approved_evidence"][0]["text"] += "altered"
            else:
                material["approved_evidence"].extend(negative_case["input"]["excluded_evidence"])
            messages[1]["content"] = json.dumps(material, ensure_ascii=False)
        try:
            validator._check_request(candidate, negative_case, system)
        except validator.control._EvidenceInvalid as error:
            assert str(error) == expected
            rejected[name] = expected
        else:
            raise AssertionError(f"Invalid request was accepted: {name}")

    print(json.dumps({
        "status": "OFFLINE_REQUEST_VALIDATION_ONLY",
        "head": head,
        "dataset_sha256": DATASET_HASH,
        "report_schema_sha256": sha256((repo / paths[1]).read_bytes()).hexdigest(),
        "candidate_system_text_sha256": sha256(system.encode()).hexdigest(),
        "accepted_candidate_requests": offered,
        "rejected_negative_controls": rejected,
        "deterministic_cases_in_dataset": deterministic,
        "planned_quality_runs": len(quality) * 3,
        "product_model_calls": 0,
        "provider_request_capture": "NOT_RUN",
        "semantic_evaluation": "NOT_RUN",
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
