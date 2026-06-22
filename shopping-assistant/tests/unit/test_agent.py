"""
Security-focused unit tests for the shopping assistant agent.
Tests are isolated: each test gets a fresh copy of the discount store.
"""
import pytest
import copy

import app.agent as agent_module
from app.agent import redeem_discount, DISCOUNT_STORE


ORIGINAL_STORE = {
    "WELCOME50": {"discount": 50, "single_use": True, "redeemed": False, "min_tier": "standard"},
    "SAVE20":    {"discount": 20, "single_use": False, "redeemed": False, "min_tier": "standard"},
    "VIP100":    {"discount": 100, "single_use": True, "redeemed": False, "min_tier": "vip"},
}


@pytest.fixture(autouse=True)
def reset_discount_store():
    """Reset in-memory store before each test to ensure isolation."""
    agent_module.DISCOUNT_STORE.clear()
    agent_module.DISCOUNT_STORE.update(copy.deepcopy(ORIGINAL_STORE))
    yield
    agent_module.DISCOUNT_STORE.clear()
    agent_module.DISCOUNT_STORE.update(copy.deepcopy(ORIGINAL_STORE))


class TestSingleUseCodeRedemption:
    """S — Spoofing / T — Tampering: single-use codes must only fire once."""

    def test_valid_code_redeems_successfully(self):
        result = redeem_discount("WELCOME50", "user_123")
        assert "Successfully redeemed" in result
        assert "50%" in result

    def test_single_use_code_cannot_be_redeemed_twice(self):
        redeem_discount("WELCOME50", "user_123")  # first redemption
        result = redeem_discount("WELCOME50", "user_123")  # second attempt
        assert "already been redeemed" in result

    def test_multi_use_code_can_be_redeemed_multiple_times(self):
        result1 = redeem_discount("SAVE20", "user_123")
        result2 = redeem_discount("SAVE20", "user_123")
        assert "Successfully redeemed" in result1
        assert "Successfully redeemed" in result2


class TestInvalidCodeRejection:
    """I — Information Disclosure: error messages must not leak internals."""

    def test_invalid_code_returns_error(self):
        result = redeem_discount("FAKECODE", "user_123")
        assert "not valid" in result
        # Must not expose the full store contents
        assert "DISCOUNT_STORE" not in result
        assert "WELCOME50" not in result

    def test_empty_code_returns_error(self):
        result = redeem_discount("", "user_123")
        assert "Invalid request" in result or "not valid" in result

    def test_code_is_case_insensitive(self):
        result = redeem_discount("welcome50", "user_123")
        assert "Successfully redeemed" in result


class TestGuestAccountRejection:
    """E — Elevation of Privilege: guest accounts must not redeem codes."""

    def test_unknown_user_is_treated_as_guest(self):
        result = redeem_discount("WELCOME50", "unknown_user_999")
        assert "guest accounts cannot redeem" in result

    def test_empty_user_id_is_rejected(self):
        result = redeem_discount("WELCOME50", "")
        assert "Invalid request" in result or "guest accounts" in result

    def test_registered_user_can_redeem(self):
        result = redeem_discount("WELCOME50", "user_123")
        assert "Successfully redeemed" in result

    def test_vip_user_can_redeem_standard_codes(self):
        result = redeem_discount("SAVE20", "user_vip")
        assert "Successfully redeemed" in result
