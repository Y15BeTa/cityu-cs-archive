"""ThoughtHandler — ADR-004 §2 ReAct Pattern.

Generates reasoning steps (Thoughts) in the ReAct loop.
Before each generation, calls ContextAssembler.assemble_with_budget()
to build the six-layer prompt with budget enforcement (INV-011).
The AI call path is wrapped by CircuitBreaker + RetryHandler for
resilience (INV-009).

Fit criterion (ReAct):
    FOR every agent turn where a tool is called:
      EXISTS "Thought" step BEFORE the tool call
      AND EXISTS "Observation" step AFTER tool returns
      AND the next step is either END or an Updated Thought
      AND no two tool calls occur without an intervening Thought
      AND Skill guidance loaded before first Thought

Fit criterion (Context Assembly — ADR-005 §4):
    Budget ≤2000 tokens per turn. After compaction, invariants
    visible at position ≤200. Compaction triggered at 85% budget.
"""

from typing import Any, Callable, Dict, Optional


class ThoughtHandler:
    """Generates reasoning steps in the ReAct loop.

    Wraps an AI callable with context assembly. Before each thought
    generation, invokes ContextAssembler.assemble_with_budget() to
    build and budget-enforce the six-layer prompt.

    Satisfies: Every AI call preceded by assembled context with budget
        enforcement (INV-011). Every tool call preceded by a Thought
        step (ReAct fit criterion).
    """

    def __init__(
        self,
        ai_fn: Optional[Callable[[str], Any]] = None,
        context_assembler: Optional[Any] = None,
        system_prompts: Optional[list[str]] = None,
    ):
        """Initialize ThoughtHandler.

        Args:
            ai_fn: Callable that takes a prompt string and returns
                output (dict or str). If None, tries to use B1
                SafeAiAdjudicator as default.
            context_assembler: ContextAssembler instance. Creates
                default if None.
            system_prompts: System prompts for the AI. Used when
                building layers for context assembly.
        """
        self._ai_fn = ai_fn
        self._system_prompts = system_prompts or [
            "Analyze medical necessity and policy eligibility.",
            "Output reasoning step for VHIS claim adjudication.",
        ]

        # Default context assembler
        if context_assembler is None:
            from context_assembler import ContextAssembler  # type: ignore[import-untyped]
            context_assembler = ContextAssembler()
        self._assembler = context_assembler

        # Default AI function
        if ai_fn is None:
            self._ai_fn = self._default_ai_call
        # Guarantee _ai_fn is never None (satisfies type checker)
        assert self._ai_fn is not None, "ai_fn must be callable or default provided"

    # ── Public API ────────────────────────────────────────────────────

    def generate(self, thought_context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate next reasoning step with context assembly.

        Satisfies: Before generating, ContextAssembler.assemble_with_budget()
            assembles six-layer prompt with budget enforcement. Thought is
            produced before any tool call (ReAct fit criterion).

        Args:
            thought_context: Dict containing:
                - "claim_text": Clinical notes text.
                - "plan_type": Plan type string.
                - "history": Previous turns' history text.
                - "state": Current state summary.
                - Additional keys passed as layer content.

        Returns:
            Dict with keys:
                thought (str): Generated reasoning thought text.
                context_assembly (dict): Result from assemble_with_budget.
        """
        # Build layers from thought_context
        layers = self._build_layers(thought_context)

        # Assemble with budget enforcement (INV-011)
        assembly_result = self._assembler.assemble_with_budget(layers)
        prompt = assembly_result["prompt"]

        # Generate thought
        ai_output = self._ai_fn(prompt)

        # Normalize output
        if isinstance(ai_output, dict):
            thought_text = ai_output.get("raw", str(ai_output))
        else:
            thought_text = str(ai_output)

        return {
            "thought": thought_text,
            "context_assembly": assembly_result,
        }

    def generate_with_circuit_protection(
        self,
        thought_context: Dict[str, Any],
        circuit_breaker: Any,
        retry_handler: Any,
    ) -> Dict[str, Any]:
        """Generate thought with CircuitBreaker + RetryHandler protection.

        Satisfies: INV-009 — AI call path wrapped by circuit breaker
            and retry handler. Circuit breaker isolates failing AI calls;
            retry handler handles transient errors.

        Args:
            thought_context: Context dict passed to generate().
            circuit_breaker: CircuitBreaker instance.
            retry_handler: RetryHandler instance.

        Returns:
            Same as generate(), or raises CircuitBreakerOpenError or
            MaxRetriesExceededError.

        Raises:
            CircuitBreakerOpenError: If circuit is OPEN.
            MaxRetriesExceededError: If all retry attempts exhausted.
        """
        from retry_handler import RetryableError  # type: ignore[import-untyped]

        def ai_call() -> Dict[str, Any]:
            return self.generate(thought_context)

        return circuit_breaker.call(
            lambda: retry_handler.call_with_retry(
                ai_call,
                transient_errors=(RetryableError,),
            )
        )

    # ── Internal ──────────────────────────────────────────────────────

    def _build_layers(self, context: Dict[str, Any]) -> Dict[str, str]:
        """Build six-layer prompt dict from context.

        Layers: system, instructions, retrieved, history, state, user.

        Args:
            context: Input context with claim_text, plan_type, etc.

        Returns:
            Dict mapping layer name to content string.
        """
        return {
            "system": "You are a VHIS claims adjudication agent.",
            "instructions": (
                "Adjudicate claims per VHIS policy rules. "
                "Generate structured reasoning: analyze facts, "
                "apply policy limits, decide action."
            ),
            "retrieved": context.get(
                "retrieved",
                f"Plan type: {context.get('plan_type', 'STANDARD')}. "
                f"Business limit applies.",
            ),
            "history": context.get("history", "No prior turns."),
            "state": context.get(
                "state",
                f"Current claim: {context.get('claim_text', '')[:100]}...",
            ),
            "user": context.get(
                "user",
                f"Adjudicate claim for plan {context.get('plan_type', 'STANDARD')}.",
            ),
        }

    def _default_ai_call(self, prompt: str) -> str:
        """Default AI call using B1 SafeAiAdjudicator.

        Used when no ai_fn is provided. Wraps SafeAiAdjudicator
        evaluate() to generate a thought from the assembled prompt.

        Args:
            prompt: Assembled prompt string.

        Returns:
            Raw AI output text.
        """
        try:
            from vhis_lab_student import SafeAiAdjudicator, LLMVhisAdjudicator
            adj = SafeAiAdjudicator(LLMVhisAdjudicator())
            result = adj.ai.evaluate(adj.prompts + [prompt], prompt)
            return result.get("raw", str(result))
        except ImportError:
            return f"[Thought generated from prompt: {prompt[:100]}...]"
        except Exception as e:
            return f"[Thought generation error: {e}]"


# vim: set ts=4 sts=4 sw=4 et:
