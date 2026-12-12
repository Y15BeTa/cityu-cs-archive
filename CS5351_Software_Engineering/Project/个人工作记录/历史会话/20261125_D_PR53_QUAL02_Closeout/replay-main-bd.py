"""Re-run the existing QUAL-02 probe with main's B source and the D #50 overlay."""
import argparse
import io
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

MAIN = "b9f79a92b082c8a9cd93eff7b650b5d130ecfbcb"
B = "f9c835181dd464121fba2e8df3ca607efd3cb7f6"
D = "8f0866675157b3e8fdce264ba3cd6e65e8e3892f"
EVALUATOR = "8070044c8f8290ee0dda6a91a0fb47baa12cf02a"
PRIOR = Path(__file__).resolve().parent.parent / "20261125_D_PR68_QUAL02_Replay"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--python", required=True, help="Python with locked replay dependencies")
    parser.add_argument("--version-file", type=Path, required=True, help="Generated paperqa/version.py")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    def git(*command):
        return subprocess.check_output(["git", "-C", str(args.repo), *command])

    def extract(ref, root, *paths):
        with tarfile.open(fileobj=io.BytesIO(git("archive", ref, *paths))) as archive:
            archive.extractall(root, filter="data")

    prior = json.loads((PRIOR / "replay-capture.json").read_bytes())
    old_b = prior["b_implementation_sha"]
    b_paths = ("src/papertrace/retrieval", "prompts/answer-system-v1.0.txt")
    for b_ref in (B, old_b):
        if git("diff", "--name-only", b_ref, MAIN, "--", *b_paths):
            raise ValueError("The merged B source differs from the validated B source")
    if git("diff", "--name-only", D, MAIN, "--", "src/papertrace/contracts.py", "uv.lock"):
        raise ValueError("D contracts or runtime lock differ from main")
    if git("diff", "--name-only", EVALUATOR, MAIN, "--", "test/evaluation/cases.json"):
        raise ValueError("The evaluator dataset differs from main")

    reference = {
        "remote_b_implementation_sha": old_b,
        "remote_b_implementation_tree": prior["b_tree"],
        "fixed_to_runtime": prior["evidence_id_mapping"],
        "runs": [
            {"mode": run["case"], "request": run["request"],
             "model_entries": run["model_entries"], "status": run["status"], "reason": run["reason"],
             "sent_ids": run["sent_aliases"],
             "d_accounting": {"answer_model_attempts": run["d_answer_model_attempts"]}}
            for run in prior["runs"]
        ],
    }
    with tempfile.TemporaryDirectory(prefix="papertrace-main-bd-") as directory:
        root = Path(directory)
        extract(MAIN, root)
        extract(D, root, "src/papertrace/answer", "test/offline/test_answer_generation.py")
        shutil.copyfile(args.version_file, root / "src/paperqa/version.py")
        planner = root / "offline_planner_reference.py"
        planner.write_bytes(git("show", f"{EVALUATOR}:test/evaluation/evaluator.py"))
        receipt = root / "archived_capture_reference.json"
        receipt.write_text(json.dumps({"headRefOid": old_b, "body": "```json\n" + json.dumps(reference) + "\n```"}))
        output = root / "replay-output.json"
        env = os.environ.copy()
        env.update({"PYTHONPATH": os.pathsep.join(str(root / path) for path in (
            "src", "scripts", "test/offline", "packages/paper-qa-pypdf/src",
        )), "PQA_HOME": str(root / "pqa-home"), "LITELLM_LOCAL_MODEL_COST_MAP": "True"})
        subprocess.run([args.python, str(PRIOR / "replay.py"), str(receipt), str(output), str(planner)],
                       cwd=root, env=env, check=True)
        result = json.loads(output.read_bytes())

    result["reference_capture_b_sha"] = result.pop("b_implementation_sha")
    result["reference_capture_b_tree"] = result.pop("b_tree")
    result.update({"main_sha": MAIN, "merged_b_pr_head": B, "evaluator_planner_sha": EVALUATOR,
                   "scope": "offline replay against main B with D #50 overlaid"})
    for run in result["runs"]:
        run["request_matches_archived_capture"] = run.pop("request_matches_pr_byte_for_byte")
    with args.output.open("x") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
