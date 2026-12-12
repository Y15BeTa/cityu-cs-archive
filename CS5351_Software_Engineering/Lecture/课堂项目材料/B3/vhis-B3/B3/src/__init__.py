"""
VHIS B3 — Harness Engineering (ADR-005) + Agent Engineering (ADR-004).

Modules:
    B3 Harness (ADR-005):
        event_log          — EventLog (WAL) — ADR-005 §1 Crash Recovery, INV-008
        idempotency_cache  — IdempotencyCache — ADR-005 §1 Crash Recovery, INV-008
        lease_manager      — LeaseManager — ADR-005 §1 Crash Recovery, INV-008
        atomic_checkpoint  — AtomicCheckpoint — ADR-005 §1 Crash Recovery, INV-008
        circuit_breaker    — CircuitBreaker — ADR-005 §2 Resilience, INV-009
        retry_handler      — RetryHandler — ADR-005 §2 Resilience, INV-009
        context_assembler  — ContextAssembler — ADR-005 §4 Context Assembly, INV-011
        deployment_gate    — DeploymentGate — ADR-005 §3 Deployment Safety, INV-010

    B2 Agent (ADR-004):
        thought_handler    — ThoughtHandler — ADR-004 §2 ReAct
        tool_dispatcher    — ToolDispatcher — ADR-004 §2 ReAct
        critic             — Critic — ADR-004 §3 Reflection, INV-006
        episodic_memory_store — EpisodicMemoryStore — ADR-004 §4 Reflexion, INV-007
"""

_import_errors: list[str] = []

# ── B3 Harness Modules ────────────────────────────────────────────────

try:
    from .event_log import EventLog, EventLogWriteError  # noqa: F401
except ImportError:
    _import_errors.append("event_log")

try:
    from .idempotency_cache import IdempotencyCache, IdempotencyCollisionError  # noqa: F401
except ImportError:
    _import_errors.append("idempotency_cache")

try:
    from .lease_manager import LeaseManager  # noqa: F401
except ImportError:
    _import_errors.append("lease_manager")

try:
    from .atomic_checkpoint import AtomicCheckpoint  # noqa: F401
except ImportError:
    _import_errors.append("atomic_checkpoint")

try:
    from .circuit_breaker import (  # noqa: F401
        CircuitBreaker,
        CircuitBreakerOpenError,
        STATE_CLOSED,
        STATE_OPEN,
        STATE_HALF_OPEN,
    )
except ImportError:
    _import_errors.append("circuit_breaker")

try:
    from .retry_handler import (  # noqa: F401
        CatastrophicError,
        MaxRetriesExceededError,
        RetryHandler,
        RetryableError,
        TransientError,
    )
except ImportError:
    _import_errors.append("retry_handler")

try:
    from .context_assembler import ContextAssembler  # noqa: F401
except ImportError:
    _import_errors.append("context_assembler")

try:
    from .deployment_gate import DeploymentGate  # noqa: F401
except ImportError:
    _import_errors.append("deployment_gate")

# ── B2 Agent Modules ──────────────────────────────────────────────────

try:
    from .thought_handler import ThoughtHandler  # noqa: F401
except ImportError:
    _import_errors.append("thought_handler")

try:
    from .tool_dispatcher import ToolDispatcher, ToolExecutionError, UnknownToolError  # noqa: F401
except ImportError:
    _import_errors.append("tool_dispatcher")

try:
    from .critic import Critic  # noqa: F401
except ImportError:
    _import_errors.append("critic")

try:
    from .episodic_memory_store import EpisodicMemoryStore  # noqa: F401
except ImportError:
    _import_errors.append("episodic_memory_store")

__all__ = [
    # B3 Harness
    "EventLog", "EventLogWriteError",
    "IdempotencyCache", "IdempotencyCollisionError",
    "LeaseManager",
    "AtomicCheckpoint",
    "CircuitBreaker", "CircuitBreakerOpenError",
    "STATE_CLOSED", "STATE_OPEN", "STATE_HALF_OPEN",
    "RetryHandler", "TransientError", "CatastrophicError",
    "MaxRetriesExceededError", "RetryableError",
    "ContextAssembler",
    "DeploymentGate",
    # B2 Agent
    "ThoughtHandler",
    "ToolDispatcher", "ToolExecutionError", "UnknownToolError",
    "Critic",
    "EpisodicMemoryStore",
]
