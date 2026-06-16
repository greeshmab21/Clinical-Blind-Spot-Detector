import os
import sys

import pytest

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Provide a dummy API key for unit tests that mock the analyzer
os.environ.setdefault("ANTHROPIC_API_KEY", "sk-ant-test-key")
