"""Product integration tests require RUN_INTEGRATION_TESTS=1 and DATABASE_URL."""

import os

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_INTEGRATION_TESTS") != "1",
    reason="Set RUN_INTEGRATION_TESTS=1 to run",
)


def test_placeholder() -> None:
    assert True
