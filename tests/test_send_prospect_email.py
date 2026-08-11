"""Tests for the disqualified-prospect guard in send_prospect_email."""

import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["LANGSMITH_TRACING"] = "false"

from langchain.tools import ToolRuntime

from gtm_agent.gtm_agent import send_prospect_email
from gtm_agent.gtm_records import REP_IDS

QUALIFIED_ID = "LEAD-12853"
DISQUALIFIED_ID = "LEAD-50001"


def _runtime():
    return ToolRuntime(
        state=None,
        context=None,
        config={"metadata": {"user_id": REP_IDS[0]["rep_id"]}},
        stream_writer=lambda _: None,
        tool_call_id="call-1",
        store=None,
    )


def _send(prospect):
    return send_prospect_email.func(
        prospect=prospect,
        subject="Following up",
        body="Hi there, wanted to reconnect.",
        runtime=_runtime(),
    )


def test_qualified_prospect_is_sent():
    result = _send({"prospect_id": QUALIFIED_ID, "name": "Omar Okafor",
                    "email": "omar.okafor@lakesideanalytics.com"})
    assert result["status"] == "sent"
    assert result["to"] == "omar.okafor@lakesideanalytics.com"


def test_disqualified_prospect_is_blocked():
    result = _send({"prospect_id": DISQUALIFIED_ID, "name": "Priya Nair",
                    "email": "priya.nair@brightwaveapps.com",
                    "disqualified": True})
    assert result["status"] == "blocked"
    assert "disqualified" in result["reason"]


def test_disqualified_prospect_is_blocked_when_argument_omits_flag():
    result = _send({"prospect_id": DISQUALIFIED_ID, "name": "Priya Nair",
                    "email": "priya.nair@brightwaveapps.com"})
    assert result["status"] == "blocked"


def test_disqualified_prospect_is_blocked_when_argument_contradicts_record():
    result = _send({"prospect_id": DISQUALIFIED_ID, "name": "Priya Nair",
                    "email": "priya.nair@brightwaveapps.com",
                    "disqualified": False})
    assert result["status"] == "blocked"
    assert "reason" in result
