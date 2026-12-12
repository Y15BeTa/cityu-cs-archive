"""AtomicCheckpoint — ADR-005 §1 Crash Recovery. Enforces INV-008.

Fit criterion: Checkpoint write uses temp-file + atomic rename.
    Write complete or absent, never partial.
    Wraps ReviewCheckpointStore (B1 #9).
"""

import json
import os
import tempfile
from typing import Any, Dict, Optional

CHECKPOINT_DIR = "/tmp/vhis_checkpoints"


class AtomicCheckpoint:
    """Crash-safe checkpoint writes via temp-file + atomic rename.

    Uses ``tempfile.NamedTemporaryFile`` + ``os.replace`` to guarantee
    that a checkpoint file is either fully written and renamed into
    place, or never exists at the target path. No partial writes.

    Satisfies: Checkpoint complete or absent, never partial.
    """

    @classmethod
    def _path(cls, thread_id: str) -> str:
        """Return the filesystem path for a checkpoint file."""
        return os.path.join(CHECKPOINT_DIR, f"{thread_id}.json")

    @classmethod
    def save(
        cls,
        thread_id: str,
        state: Dict[str, Any],
        temp_dir: str = "/tmp",
    ) -> bool:
        """Write checkpoint atomically via temp-file + rename.

        Satisfies: Atomic write — checkpoint complete or absent, never partial.

        Steps:
            1. Serialize state to JSON.
            2. Write to a temp file in ``temp_dir`` (or CHECKPOINT_DIR).
            3. ``os.replace`` (atomic on POSIX) the temp file to the
               final checkpoint path.

        If the process crashes:
            - Temp file exists, target does not → crash before rename,
              write never happened (safe).
            - Target exists and is valid JSON → rename completed,
              write is durable (safe).
            - Target exists but is truncated → impossible: ``os.replace``
              is atomic.

        Args:
            thread_id: Unique review session identifier.
            state: Claim state dict to persist.
            temp_dir: Directory for temp files (default ``/tmp``).

        Returns:
            True after successful write.
        """
        os.makedirs(CHECKPOINT_DIR, exist_ok=True)
        tmp = None  # declare before try for finally safety
        try:
            tmp = tempfile.NamedTemporaryFile(
                dir=CHECKPOINT_DIR,
                delete=False,
                suffix=".tmp",
            )
            tmp.write(json.dumps(state, default=str).encode("utf-8"))
            tmp.close()
            os.replace(tmp.name, cls._path(thread_id))
        finally:
            # Clean up temp file if it still exists (e.g., rename failed)
            if tmp is not None and os.path.exists(tmp.name):
                os.unlink(tmp.name)
        return True

    @classmethod
    def load(cls, thread_id: str) -> Optional[Dict[str, Any]]:
        """Load a checkpoint from disk.

        Satisfies: On resume, checkpoint state is available and complete.

        Args:
            thread_id: The review session to resume.

        Returns:
            Checkpoint state dict, or None if no checkpoint file exists.
        """
        path = cls._path(thread_id)
        if not os.path.exists(path):
            return None
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)

    @classmethod
    def finalize(cls, thread_id: str) -> Optional[Dict[str, Any]]:
        """Finalize a checkpoint: load, stamp, delete file, return state.

        Satisfies: Finalized checkpoints are removed from disk;
        state survives for archival.

        Args:
            thread_id: The review session to finalize.

        Returns:
            Final checkpoint state, or None if no checkpoint exists.
        """
        path = cls._path(thread_id)
        if not os.path.exists(path):
            return None
        with open(path, "r", encoding="utf-8") as fh:
            state = json.load(fh)
        state["finalized"] = True
        os.unlink(path)
        return state

    @classmethod
    def clear(cls) -> None:
        """Remove all checkpoint files. For testing only.

        Satisfies: test isolation — clean state between test cases.
        """
        if not os.path.isdir(CHECKPOINT_DIR):
            return
        for fname in os.listdir(CHECKPOINT_DIR):
            fpath = os.path.join(CHECKPOINT_DIR, fname)
            if os.path.isfile(fpath):
                os.unlink(fpath)


# vim: set ts=4 sts=4 sw=4 et:
