"""ContextAssembler — ADR-005 §4 Context Assembly. Enforces INV-011.

Six-layer prompt: System, Instructions, Retrieved, History, State, User.
Compaction at 85% token budget → summary + re-injected invariants.
Critical invariants (INV-001, INV-006, INV-007, INV-008) at position ≤200 tokens
after compaction.
Budget ≤2000 tokens per turn.
"""


class ContextAssembler:
    """Assembles six-layer prompt with budget enforcement and invariant re-injection.

    Implements ADR-005 §4 Context Assembly.
    Enforces INV-011: Critical invariants visible regardless of context position.
    """

    LAYER_SYSTEM = "system"
    LAYER_INSTRUCTIONS = "instructions"
    LAYER_RETRIEVED = "retrieved"
    LAYER_HISTORY = "history"
    LAYER_STATE = "state"
    LAYER_USER = "user"

    LAYER_ORDER = [
        LAYER_SYSTEM,
        LAYER_INSTRUCTIONS,
        LAYER_RETRIEVED,
        LAYER_HISTORY,
        LAYER_STATE,
        LAYER_USER,
    ]

    NEVER_TRIM = {LAYER_SYSTEM, LAYER_INSTRUCTIONS, LAYER_USER}

    CRITICAL_INVARIANTS = [
        "INV-001: No above-limit auto-approval",
        "INV-006: Critic structurally independent from Actor",
        "INV-007: Memory retrieval path blocked from decision path",
        "INV-008: Agent state survives process restart",
    ]

    MAX_TOKENS = 2000
    COMPACTION_THRESHOLD = 0.85

    def __init__(self):
        """Initialize ContextAssembler with default token budget."""
        self._max_tokens = self.MAX_TOKENS

    # ── Token Counting ────────────────────────────────────────────────

    def count_tokens(self, text: str) -> int:
        """Approximate token count using whitespace split × 1.3 for subword words.

        Satisfies: NFR-COST-001 — token budget ≤2000 per turn.
        Uses heuristic approximation since no external tokenization dependency.

        Args:
            text: Input string to count tokens for.

        Returns:
            Approximate token count (minimum 1 for any input).
        """
        return int(len(text.split()) * 1.3) or 1

    # ── Budget Management ─────────────────────────────────────────────

    def set_max_tokens(self, limit: int) -> None:
        """Override the maximum token budget.

        Satisfies: Configurable budget for testing — ADR-005 §4 fit criteria.

        Args:
            limit: New token budget ceiling.
        """
        self._max_tokens = limit

    def check_budget(self, assembled: str) -> dict:
        """Check whether assembled prompt fits within token budget.

        Satisfies: Budget monitoring — compaction triggered at 85% threshold.

        Args:
            assembled: Fully assembled prompt string.

        Returns:
            dict with keys:
                within_budget (bool): True if under 85% threshold.
                token_count (int): Approximate token count.
                max_tokens (int): Current budget ceiling.
                pct_used (float): Percentage of budget consumed.
        """
        token_count = self.count_tokens(assembled)
        pct_used = (token_count / self._max_tokens) * 100 if self._max_tokens > 0 else 100.0
        within_budget = pct_used < (self.COMPACTION_THRESHOLD * 100)

        return {
            "within_budget": within_budget,
            "token_count": token_count,
            "max_tokens": self._max_tokens,
            "pct_used": round(pct_used, 1),
        }

    # ── Assembly ──────────────────────────────────────────────────────

    def assemble(self, layers: dict) -> str:
        """Assemble six-layer prompt in LAYER_ORDER with layer headers.

        Satisfies: Six-layer prompt assembly per ADR-005 §4 Context Assembly.

        Args:
            layers: dict mapping layer_name → content string.
                    Must contain all keys in LAYER_ORDER.

        Returns:
            Concatenated prompt string with ``=== layer_name ===`` headers.

        Raises:
            ValueError: If any layer in LAYER_ORDER is missing from layers dict.
        """
        for layer_name in self.LAYER_ORDER:
            if layer_name not in layers:
                raise ValueError(
                    f"Missing required layer: {layer_name!r}"
                )

        parts = []
        for layer_name in self.LAYER_ORDER:
            parts.append(f"=== {layer_name} ===")
            parts.append(layers[layer_name])

        return "\n".join(parts)

    # ── Compaction ────────────────────────────────────────────────────

    def compact(self, history: str) -> dict:
        """Compact history layer when budget exceeds COMPACTION_THRESHOLD.

        Satisfies: Compaction at 85% budget per ADR-005 §4.
        Simulates LLM summarization by truncating to first ~200 tokens.

        Args:
            history: Raw history layer content.

        Returns:
            dict with keys:
                summary (str): Truncated history (first ~200 tokens).
                retained_invariants (list[str]): CRITICAL_INVARIANTS list.
                token_count (int): Token count of summary + invariants combined.
        """
        summary = self._extract_first_n_tokens(history, 200)
        invariants_text = "\n".join(self.CRITICAL_INVARIANTS)
        combined = summary + "\n" + invariants_text
        token_count = self.count_tokens(combined)

        return {
            "summary": summary,
            "retained_invariants": list(self.CRITICAL_INVARIANTS),
            "token_count": token_count,
        }

    def _extract_first_n_tokens(self, text: str, max_tokens: int) -> str:
        """Extract prefix of text up to approximately max_tokens.

        Args:
            text: Input text.
            max_tokens: Token budget for the prefix.

        Returns:
            Prefix of text fitting within max_tokens approximation.
        """
        if not text or not text.strip():
            return ""
        words = text.split()
        result = []
        for word in words:
            result.append(word)
            if self.count_tokens(" ".join(result)) >= max_tokens:
                break
        return " ".join(result)

    # ── Invariant Re-Injection ────────────────────────────────────────

    def re_inject_invariants(
        self, assembled: str, invariants: "list[str] | None" = None
    ) -> str:
        """Insert invariants into assembled prompt after the system layer.

        Satisfies: INV-011 — critical invariants re-injected after compaction
        at position ≤200 tokens.

        Args:
            assembled: Previously assembled prompt string.
            invariants: Invariant strings to inject. Defaults to
                        CRITICAL_INVARIANTS if None or empty.

        Returns:
            Modified assembled string with invariants after system layer.
        """
        if not invariants:
            invariants = list(self.CRITICAL_INVARIANTS)

        invariants_text = "\n".join(invariants)

        system_header = f"=== {self.LAYER_SYSTEM} ==="
        system_idx = assembled.find(system_header)

        if system_idx == -1:
            # No system layer — prepend invariants at top
            return invariants_text + "\n" + assembled

        # Find start of next layer after system content
        after_header = system_idx + len(system_header)
        remaining = assembled[after_header:]
        next_marker = remaining.find("===")

        if next_marker == -1:
            # Only system layer present — append at end
            insert_pos = len(assembled)
        else:
            insert_pos = after_header + next_marker

        # Build result with invariants inserted at insert_pos
        prefix = assembled[:insert_pos].rstrip()
        suffix = assembled[insert_pos:]
        return prefix + "\n" + invariants_text + "\n" + suffix

    # ── Full Pipeline ─────────────────────────────────────────────────

    def assemble_with_budget(self, layers: dict) -> dict:
        """One-shot context assembly with budget enforcement.

        Pipeline: assemble → check budget → compact if needed →
        re-inject invariants → return.

        Satisfies: Full ADR-005 §4 context assembly pipeline.
        Enforces INV-011 (invariant visibility) and NFR-COST-001 (token budget).

        Args:
            layers: dict mapping layer_name → content string.

        Returns:
            dict with keys:
                prompt (str): Final assembled prompt with invariants.
                compacted (bool): Whether compaction was triggered.
                invariants_at (int): Token position of first invariant.
                token_count (int): Final token count.
        """
        assembled = self.assemble(layers)
        budget = self.check_budget(assembled)
        compacted = False

        if not budget["within_budget"]:
            history_content = layers.get(self.LAYER_HISTORY, "")
            compact_result = self.compact(history_content)

            compacted_layers = dict(layers)
            compacted_layers[self.LAYER_HISTORY] = compact_result["summary"]

            assembled = self.assemble(compacted_layers)
            compacted = True

        assembled = self.re_inject_invariants(
            assembled, list(self.CRITICAL_INVARIANTS)
        )

        invariants_at = self._find_invariants_at(assembled)
        token_count = self.count_tokens(assembled)

        return {
            "prompt": assembled,
            "compacted": compacted,
            "invariants_at": invariants_at,
            "token_count": token_count,
        }

    def _find_invariants_at(self, text: str) -> int:
        """Find token position of first critical invariant in text.

        Args:
            text: Prompt text to search.

        Returns:
            Token count from start of text to first invariant occurrence.
        """
        first_pos = None
        for inv in self.CRITICAL_INVARIANTS:
            pos = text.find(inv)
            if pos != -1 and (first_pos is None or pos < first_pos):
                first_pos = pos

        if first_pos is None:
            return 0

        prefix = text[:first_pos]
        return self.count_tokens(prefix)
