"""B3 test configuration — adds B1/src and B3/src to Python path."""
import os
import sys

# Add B1/src to path for PolicyCore, ReviewCheckpointStore imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "B1", "src"))
# Add B3/src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "offline: deterministic tests that do not call live API")
