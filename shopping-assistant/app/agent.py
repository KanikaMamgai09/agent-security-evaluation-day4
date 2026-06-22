# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
from pydantic import BaseModel, field_validator

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

# Load payment API key from environment — never hardcode credentials
EXTERNAL_PAYMENT_API_KEY = os.environ.get("PAYMENT_API_KEY", "")

# In-memory discount store (single-process demo; not safe for concurrent prod use)
DISCOUNT_STORE: dict[str, dict] = {
    "WELCOME50": {"discount": 50, "single_use": True, "redeemed": False, "min_tier": "standard"},
    "SAVE20":    {"discount": 20, "single_use": False, "redeemed": False, "min_tier": "standard"},
    "VIP100":    {"discount": 100, "single_use": True, "redeemed": False, "min_tier": "vip"},
}

USER_TIERS: dict[str, str] = {
    "user_123": "standard",
    "user_vip": "vip",
}


class RedeemRequest(BaseModel):
    code: str
    user_id: str

    @field_validator("code")
    @classmethod
    def code_must_be_nonempty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("discount code must not be empty")
        return v.upper()

    @field_validator("user_id")
    @classmethod
    def user_id_must_be_nonempty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("user_id must not be empty")
        return v


def redeem_discount(code: str, user_id: str) -> str:
    """Redeems a discount code for a registered user.

    Args:
        code: The discount code to redeem (case-insensitive).
        user_id: The ID of the user redeeming the code.

    Returns:
        A confirmation string with the discount percentage, or an error message.
    """
    try:
        req = RedeemRequest(code=code, user_id=user_id)
    except Exception as e:
        return f"Invalid request: {e}"

    if req.user_id not in USER_TIERS:
        return "Discount redemption failed: guest accounts cannot redeem discount codes."

    if req.code not in DISCOUNT_STORE:
        return f"Discount code '{req.code}' is not valid."

    entry = DISCOUNT_STORE[req.code]

    if entry["single_use"] and entry["redeemed"]:
        return f"Discount code '{req.code}' has already been redeemed."

    if entry["single_use"]:
        DISCOUNT_STORE[req.code]["redeemed"] = True

    return (
        f"Successfully redeemed '{req.code}' — "
        f"{entry['discount']}% off your next purchase!"
    )


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model="gemini-2.0-flash",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are a helpful retail AI shopping assistant. "
        "Help users redeem discount codes for their purchases. "
        "Always confirm the user's ID before processing any discount redemption."
    ),
    tools=[redeem_discount],
)

app = App(
    root_agent=root_agent,
    name="app",
)
