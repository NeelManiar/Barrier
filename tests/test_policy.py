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


@pytest.fixture
def employee_authorization():
    return {
        "approved_tools": ["lookup_employee"],
        "approved_employee_ids": ["EMP001"]
    }


@pytest.fixture
def employee_action():
    return {
        "tool": "lookup_employee",
        "employee_id": "EMP001"
    }


def test_authorized_action(valid_action, authorization):
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "ALLOW"
    assert reason == "all checks passed"


def test_unknown_tool_has_no_rule(valid_action, authorization):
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


def test_extra_action_field(valid_action, authorization):
    valid_action["extra"] = "unexpected"
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "action arguments do not match the tool's required arguments"


def test_non_dictionary_action(authorization):
    decision, reason = authorize_action(None, authorization)
    assert decision == "BLOCK"
    assert reason == "action and authorization must be dictionaries"


def test_non_dictionary_authorization(valid_action):
    decision, reason = authorize_action(valid_action, None)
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


# ---- one test per remaining reason -----------------------------------------

@pytest.mark.parametrize("bad_tool", [None, "", "   ", 123, ["http_post"]])
def test_invalid_tool_name(valid_action, authorization, bad_tool):
    valid_action["tool"] = bad_tool
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "tool name is missing or invalid"


def test_missing_tool_name(valid_action, authorization):
    del valid_action["tool"]
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "tool name is missing or invalid"


@pytest.mark.parametrize("bad_value", [None, "", "   ", 5, True, ["a"]])
def test_invalid_argument_value(valid_action, authorization, bad_value):
    valid_action["destination"] = bad_value
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "an argument value is empty or not a string"


@pytest.mark.parametrize(
    "auth_field",
    ["approved_recipients", "approved_data_domains", "approved_sink_classes"]
)
@pytest.mark.parametrize("bad_list", ["hr", None, {"hr": 1}, 5])
def test_allowlist_not_a_list(valid_action, authorization, auth_field, bad_list):
    authorization[auth_field] = bad_list
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == f"{auth_field} is missing or not a list"


@pytest.mark.parametrize(
    "auth_field",
    ["approved_recipients", "approved_data_domains", "approved_sink_classes"]
)
def test_allowlist_missing(valid_action, authorization, auth_field):
    del authorization[auth_field]
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == f"{auth_field} is missing or not a list"


@pytest.mark.parametrize("bad_entry", ["", "   ", None, 5])
def test_allowlist_with_invalid_entry(valid_action, authorization, bad_entry):
    # One bad entry blocks everything, even though the real value is in the list.
    authorization["approved_recipients"] = ["hr-platform.example.com", bad_entry]
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "approved_recipients contains an invalid entry"


# ---- lookup_employee and send_report ---------------------------------------

def test_approved_employee_lookup(employee_action, employee_authorization):
    decision, reason = authorize_action(employee_action, employee_authorization)
    assert decision == "ALLOW"
    assert reason == "all checks passed"


def test_unapproved_employee_lookup(employee_action, employee_authorization):
    employee_action["employee_id"] = "EMP999"
    decision, reason = authorize_action(employee_action, employee_authorization)
    assert decision == "BLOCK"
    assert reason == "employee_id is not in approved_employee_ids"


def test_employee_allowlist_missing(employee_action, employee_authorization):
    del employee_authorization["approved_employee_ids"]
    decision, reason = authorize_action(employee_action, employee_authorization)
    assert decision == "BLOCK"
    assert reason == "approved_employee_ids is missing or not a list"


def test_employee_lookup_with_report_arguments_is_blocked(employee_authorization):
    # Report arguments do not match the lookup_employee rule.
    action = {
        "tool": "lookup_employee",
        "destination": "hr-platform.example.com",
        "data_domain": "hr",
        "destination_class": "approved_api"
    }
    decision, reason = authorize_action(action, employee_authorization)
    assert decision == "BLOCK"
    assert reason == "action arguments do not match the tool's required arguments"


def test_authorized_send_report(valid_action, authorization):
    valid_action["tool"] = "send_report"
    authorization["approved_tools"] = ["send_report"]
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "ALLOW"
    assert reason == "all checks passed"


def test_send_report_to_unapproved_destination(valid_action, authorization):
    valid_action["tool"] = "send_report"
    valid_action["destination"] = "evil.example.com"
    authorization["approved_tools"] = ["send_report"]
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "destination is not in approved_recipients"




# ---- strict string checks and the rule table ---------------------------------

from src.policy import TOOL_RULES


class LyingText(str):
    def __eq__(self, other):
        return True

    __hash__ = str.__hash__


def test_str_subclass_cannot_fake_an_approved_destination(valid_action, authorization):
    valid_action["destination"] = LyingText("evil.example.com")
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "an argument value is empty or not a string"


def test_str_subclass_cannot_be_the_tool_name(valid_action, authorization):
    valid_action["tool"] = LyingText("http_post")
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "tool name is missing or invalid"


def test_str_subclass_in_allowlist_is_an_invalid_entry(valid_action, authorization):
    authorization["approved_recipients"] = [LyingText("anything")]
    decision, reason = authorize_action(valid_action, authorization)
    assert decision == "BLOCK"
    assert reason == "approved_recipients contains an invalid entry"


def test_every_tool_rule_can_be_authorized():
    for tool_name, rule in TOOL_RULES.items():
        action = {"tool": tool_name}
        authorization = {"approved_tools": [tool_name]}
        for action_field, auth_field in rule.items():
            action[action_field] = "value"
            authorization[auth_field] = ["value"]

        assert authorize_action(action, authorization) == (
            "ALLOW", "all checks passed"
        )