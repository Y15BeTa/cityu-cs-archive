"""Check the model messages produced by the reviewed B–D path, with an offline model double."""

import json
from hashlib import sha256
from pathlib import Path
from subprocess import check_output

from pytest_socket import disable_socket


def main() -> None:
    disable_socket(allow_unix_socket=True)
    import semantic_evidence as validator
    import test_answer_generation as fixtures
    import yaml

    from paperqa import LLMResult, Settings
    from paperqa.settings import ParsingSettings, PromptSettings

    root = Path.cwd()
    head = check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    assert head == "8f0866675157b3e8fdce264ba3cd6e65e8e3892f"
    frozen = (root / "test/evaluation/cases.json").read_bytes()
    dataset_hash = sha256(frozen).hexdigest()
    assert dataset_hash == "31726e394116c7c12c059253a7a2389c09ff6694ca26f61ba22b44bd767ada0e"
    case = next(case for case in json.loads(frozen)["cases"] if case["id"] == "QUAL-02")
    question = case["input"]["question"]
    entries = case["input"]["approved_evidence"]
    system = yaml.safe_load((root / "prompts/prompt_v1.0.yaml").read_bytes())["system"]
    captured = []

    def unexpected(*args, **kwargs):
        raise AssertionError("An unused route was reached in the offline probe")

    class RecordingModel:
        provider = fixtures.PROVIDER
        model = fixtures.MODEL
        max_tokens = 0

        def count_tokens(self, text):
            return 500

        async def call_single(self, *, messages, name, **kwargs):
            captured.append((
                name,
                [m.model_dump(include={"role", "content"}) for m in messages],
            ))
            return LLMResult(
                model=self.model, text="The synthetic pilots disagree (b1) and (b2)."
            )

    documents = tuple(
        fixtures.DocumentVersion(
            schema_version=1,
            document_id=f"doc-{entry['id']}",
            version_sha256=sha256(entry["text"].encode()).hexdigest(),
            title=f"Synthetic corpus {entry['id']}",
            source_name=f"{entry['id']}.txt",
            status="ready",
        )
        for entry in entries
    )
    snapshot = fixtures.CorpusSnapshot(
        schema_version=1, documents=documents, created_at=fixtures.REQUESTED_AT
    )
    records = tuple(
        fixtures.EvidenceRecord(
            schema_version=1,
            snapshot_id=snapshot.snapshot_id,
            document_id=doc.document_id,
            version_sha256=doc.version_sha256,
            locator=fixtures.SourceLocator(
                schema_version=1,
                line_start=1,
                line_end=1,
                chunk_id=f"chunk-{entry['id']}",
                parser_name="papertrace-synthetic",
                parser_version="1",
            ),
            excerpt=entry["text"],
            retrieved_at=fixtures.REQUESTED_AT,
        )
        for entry, doc in zip(entries, documents, strict=True)
    )
    ids = tuple(record.evidence_id for record in records)
    mapping = {
        record.evidence_id: entry["id"] for record, entry in zip(records, entries, strict=True)
    }
    settings = Settings(
        parsing=ParsingSettings(parse_pdf=unexpected), prompts=PromptSettings(system=system)
    )
    b = fixtures.retrieval_module()
    bridge = b.PaperQA2Adapter(
        source_reader=unexpected,
        settings=settings,
        answer_llm_model=RecordingModel(),
        summary_llm_model=object(),
        embedding_model=object(),
    )
    gateway = b.Gateway(
        adapter=bridge,
        source_reader=unexpected,
        model_factory=bridge,
        clock=lambda: fixtures.REQUESTED_AT,
    )
    port = fixtures.adapter_symbol("BGatewayGenerationAdapter")(gateway=gateway)
    service = fixtures.generation_symbol("AnswerGenerationService")(
        projections=fixtures.StaticReader(fixtures.build_projection(snapshot, accepted=ids)),
        generation=port,
    )
    outcome = service.run(
        fixtures.build_generation_request(
            snapshot=snapshot, evidence=records, selected=ids, question_text=question
        )
    )
    assert [name for name, _ in captured] == ["answer"]
    name, messages = captured[0]
    assert outcome.draft.status == "draft", outcome.reason
    assert outcome.accounting.answer_model_attempts == 1
    sent_ids = [mapping[evidence_id] for evidence_id in outcome.draft.sent_evidence_ids]
    assert sent_ids == [entry["id"] for entry in entries]
    user = messages[1]["content"]
    assert question in user
    assert user.index(entries[0]["text"]) < user.index(entries[1]["text"])
    try:
        validator._check_request({"request": messages, "sent_ids": sent_ids}, case, system)
    except validator.control._EvidenceInvalid as error:
        rejection = str(error)
    else:
        raise AssertionError("The current PaperQA message unexpectedly matched the gate")
    assert rejection == "request-invalid-structured-material", rejection
    expected_entries = {entry["id"]: entry for entry in entries}
    canonical_user = json.dumps(
        {
            "question": question,
            "approved_evidence": [expected_entries[identifier] for identifier in sent_ids],
        },
        ensure_ascii=False,
    )
    canonical_control = [messages[0], {"role": "user", "content": canonical_user}]
    validator._check_request({"request": canonical_control, "sent_ids": sent_ids}, case, system)
    try:
        validator._check_request(
            {"request": canonical_control, "sent_ids": list(reversed(sent_ids))}, case, system
        )
    except validator.control._EvidenceInvalid as error:
        order_control_rejection = str(error)
    else:
        raise AssertionError("The validator accepted the reversed sent report")
    assert order_control_rejection == "request-question-evidence-or-sent-ids-mismatch"
    print(
        json.dumps(
            {
                "head": head,
                "case": case["id"],
                "dataset_sha256": dataset_hash,
                "boundary": name,
                "request": messages,
                "sent_ids": sent_ids,
                "draft_status": outcome.draft.status,
                "model_double_attempts": outcome.accounting.answer_model_attempts,
                "product_model_calls": 0,
                "validator_result": rejection,
                "canonical_user_control": "ACCEPTED",
                "reversed_order_control": order_control_rejection,
                "purpose": "Offline call_single message capture. Provider and scoring not run.",
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
