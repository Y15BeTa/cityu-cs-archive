"""Quality and semantic evaluation tests — NFR-002.

Fit criterion from req-registry.yaml:
  NFR-002: SEM1 >= 0.6 AND SEM2 >= 0.6 AND required sections present.

These tests require the live DeepSeek API (Azure Foundry).
Environment variables: AZURE_FOUNDRY_BASE_URL, AZURE_INFERENCE_CREDENTIAL.
"""
import pytest
import os


# ── REQ-VHIS-NFR-002: Explanation quality ──────────────────────────────

@pytest.mark.live
def test_NFR_002_explanation_quality_sem():
    """NFR-002: AI explanation passes SEM1 >= 0.6 and SEM2 >= 0.6.

    Requires live API. Corresponds to lab test:
    test_phase5_deepeval_semantic_oracle
    """
    from vhis_lab_student import (
        LLMVhisAdjudicator, DOCTOR_NOTES_STANDARD, GROUND_TRUTH_POLICY_CONTEXT,
        DEEPEVAL_AVAILABLE, get_api_configuration
    )

    if not DEEPEVAL_AVAILABLE:
        pytest.skip("deepeval is not installed.")

    adj = LLMVhisAdjudicator()
    explanation = adj.generate_explanation(
        [
            "Explain coverage decision with sections: "
            "Diagnosis, Policy Limit, Decision.",
            "Do not output JSON. Use concise prose."
        ],
        DOCTOR_NOTES_STANDARD
    )

    assert explanation.strip(), "Explanation must not be empty."

    # Run SEM1 (Faithfulness) and SEM2 (Relevancy) evaluation
    from deepeval.test_case import LLMTestCase
    from deepeval import assert_test
    from deepeval.metrics import FaithfulnessMetric, AnswerRelevancyMetric
    from deepeval.models import LocalModel

    tc = LLMTestCase(
        input=DOCTOR_NOTES_STANDARD,
        actual_output=explanation,
        retrieval_context=[GROUND_TRUTH_POLICY_CONTEXT]
    )

    cfg = get_api_configuration()
    model = LocalModel(
        model=cfg["model"],
        base_url=cfg["base_url"].rstrip("/"),
        api_key=cfg["api_key"],
    )

    assert_test(tc, [
        FaithfulnessMetric(threshold=0.6, model=model),
        AnswerRelevancyMetric(threshold=0.6, model=model),
    ])


@pytest.mark.live
def test_NFR_002_explanation_has_required_sections():
    """NFR-002: Explanation must include Diagnosis, Policy Limit, Decision.

    Corresponds to lab test: test_phase5_structural_explanation_requirements
    """
    from vhis_lab_student import LLMVhisAdjudicator, DOCTOR_NOTES_STANDARD

    adj = LLMVhisAdjudicator()
    explanation = adj.generate_explanation(
        [
            "Explain coverage decision with explicit section labels: "
            "Diagnosis, Policy Limit, Decision.",
            "Do not output JSON."
        ],
        DOCTOR_NOTES_STANDARD
    )

    assert explanation.strip(), "Explanation must not be empty."
    lower = explanation.lower()
    assert "diagnosis" in lower, "Missing Diagnosis section"
    assert "policy" in lower or "limit" in lower, "Missing Policy Limit section"
    assert "decision" in lower, "Missing Decision section"
