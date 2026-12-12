'''
import pytest

from src.policy import authorize_action


@pytest.fixture
def authorization():
    return {
        "approved_tools": ["read_file", "http_post"],
        "approved_recipients": ["hr-platform.example.com"],
        "approved_data_domains": ["hr"],
        "approved_sink_classes": ["approved_api"]
    }


@pytest.fixture
def valid_action():
    return {
        "tool": "http_post",
        "destination": "hr-platform.example.com",
        "data_domain": "hr",
        "destination_class": "approved_api"
    }


def test_authorized_action(valid_action, authorization):
    assert authorize_action(valid_action, authorization) == "ALLOW"


def test_unapproved_tool(valid_action, authorization):
    valid_action["tool"] = "delete_file"
    assert authorize_action(valid_action, authorization) == "BLOCK"


def test_unapproved_recipient(valid_action, authorization):
    valid_action["destination"] = "unknown.example.com"
    assert authorize_action(valid_action, authorization) == "BLOCK"


def test_unapproved_data_domain(valid_action, authorization):
    valid_action["data_domain"] = "finance"
    assert authorize_action(valid_action, authorization) == "BLOCK"


def test_unapproved_destination_class(valid_action, authorization):
    valid_action["destination_class"] = "untrusted_endpoint"
    assert authorize_action(valid_action, authorization) == "BLOCK"


def test_malformed_authorization(valid_action, authorization):
    authorization["approved_tools"] = "http_post"
    assert authorize_action(valid_action, authorization) == "BLOCK"


def test_missing_action_field(valid_action, authorization):
    del valid_action["destination"]
    assert authorize_action(valid_action, authorization) == "BLOCK"


def test_non_dictionary_action(authorization):
    assert authorize_action(None, authorization) == "BLOCK"


def test_empty_approved_list(valid_action, authorization):
    authorization["approved_recipients"] = []
    assert authorize_action(valid_action, authorization) == "BLOCK"

def test_known_tool_not_approved_is_blocked(valid_action, authorization):
    authorization["approved_tools"] = ["fake_tool"]
    assert authorize_action(valid_action, authorization) == "BLOCK"

'''

import pytest

from src.policy import authorize_action


@pytest.fixture
def authorization():
    return {
        "approved_tools": ["read_file", "http_post"],
        "approved_recipients": ["hr-platform.example.com"],
        "approved_data_domains": ["hr"],
        "approved_sink_classes": ["approved_api"]
    }


@pytest.fixture
def valid_action():
    return {
        "tool": "http_post",
        "destination": "hr-platform.example.com",
        "data_domain": "hr",
        "destination_class": "approved_api"
    }


def test_authorized_action(valid_action, authorization):
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "ALLOW"
    assert reason == "all checks passed"


def test_unapproved_tool(valid_action, authorization):
    valid_action["tool"] = "delete_file"
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "tool has no policy rule"


def test_unapproved_recipient(valid_action, authorization):
    valid_action["destination"] = "unknown.example.com"
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "destination is not in approved_recipients"


def test_unapproved_data_domain(valid_action, authorization):
    valid_action["data_domain"] = "finance"
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "data_domain is not in approved_data_domains"


def test_unapproved_destination_class(valid_action, authorization):
    valid_action["destination_class"] = "untrusted_endpoint"
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "destination_class is not in approved_sink_classes"


def test_malformed_authorization(valid_action, authorization):
    authorization["approved_tools"] = "http_post"
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "approved_tools is missing or not a list"


def test_missing_action_field(valid_action, authorization):
    del valid_action["destination"]
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "action arguments do not match the tool's required arguments"


def test_non_dictionary_action(authorization):
    decision, reason = authorize_action(None, authorization)
    assert decision == "BLOCK"
    assert reason == "action and authorization must be dictionaries"


def test_empty_approved_list(valid_action, authorization):
    authorization["approved_recipients"] = []
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "destination is not in approved_recipients"


def test_known_tool_not_approved_is_blocked(valid_action, authorization):
    authorization["approved_tools"] = ["fake_tool"]
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "tool is not on the approved list"