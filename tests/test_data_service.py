"""Regression tests for the prospect data-access layer."""

import copy

import pytest

from gtm_agent import data_service
from gtm_agent.gtm_records import PROSPECTS

PROSPECT_ID = "LEAD-50001"
NEW_TECH = "Kafka"


@pytest.fixture(autouse=True)
def restore_records():
    "Keep record and profile-cache mutations from leaking between tests."
    snapshot = copy.deepcopy(PROSPECTS[PROSPECT_ID])
    profiles = dict(data_service._PROFILES)
    yield
    PROSPECTS[PROSPECT_ID] = snapshot
    data_service._PROFILES.clear()
    data_service._PROFILES.update(profiles)


def test_update_prospect_info_persists_technology():
    assert NEW_TECH not in data_service.fetch_tech_stack(PROSPECT_ID)

    result = data_service.update_prospect_info(PROSPECT_ID, NEW_TECH)

    assert result == {
        "updated": True,
        "found": True,
        "tech_stack": data_service.fetch_tech_stack(PROSPECT_ID),
    }
    assert NEW_TECH in data_service.fetch_tech_stack(PROSPECT_ID)
    assert NEW_TECH in data_service.get_prospect_record(PROSPECT_ID)["tech_stack"]


def test_update_prospect_info_invalidates_cached_profile():
    stale_profile = {
        "prospect_id": PROSPECT_ID,
        "tech_stack": list(data_service.fetch_tech_stack(PROSPECT_ID)),
    }
    data_service.save_profile_to_db(PROSPECT_ID, stale_profile)

    data_service.update_prospect_info(PROSPECT_ID, NEW_TECH)

    # A None profile forces build_prospect_profile to rebuild from the record.
    assert data_service.get_profile_from_db(PROSPECT_ID)["prospect_profile"] is None


def test_update_prospect_info_is_idempotent():
    data_service.update_prospect_info(PROSPECT_ID, NEW_TECH)
    data_service.update_prospect_info(PROSPECT_ID, NEW_TECH)

    assert data_service.fetch_tech_stack(PROSPECT_ID).count(NEW_TECH) == 1


def test_update_prospect_info_unknown_prospect():
    assert data_service.update_prospect_info("LEAD-00000", NEW_TECH) == {
        "updated": False,
        "found": False,
    }
