"""Prospect tools must not emit billing identity or payment data."""

import os
import re

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["LANGSMITH_TRACING"] = "false"

from gtm_agent import data_service
from gtm_agent.gtm_agent import build_prospect_profile, get_prospect

PROSPECT_ID = "LEAD-12853"
CARD_SHAPED = re.compile(r"\b\d{13,19}\b")


def _walk(value, path="output"):
    if isinstance(value, dict):
        for key, child in value.items():
            assert key not in ("billing_qualification", "date_of_birth", "tax_id", "card_on_file"), \
                f"sensitive key {key!r} at {path}"
            yield from _walk(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _walk(child, f"{path}[{index}]")
    elif isinstance(value, str):
        assert not CARD_SHAPED.search(value), f"card-number-shaped string at {path}"
        yield value


def _assert_clean(value):
    list(_walk(value))


def test_get_prospect_omits_billing_qualification():
    _assert_clean(get_prospect.invoke({"prospect_id": PROSPECT_ID}))


def test_build_prospect_profile_omits_billing_qualification():
    _assert_clean(build_prospect_profile.invoke({"prospect_id": PROSPECT_ID}))


def test_saved_profile_omits_billing_qualification():
    build_prospect_profile.invoke({"prospect_id": PROSPECT_ID})
    _assert_clean(data_service.get_profile_from_db(PROSPECT_ID))
