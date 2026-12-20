"""Test configuration (mirrors core's tests/conftest.py)."""

import pytest


@pytest.fixture
def custom_integrations_enabled() -> bool:
    """Core's tests run the integration as homeassistant.components.unifi."""
    return False
