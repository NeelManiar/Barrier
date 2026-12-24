


from unittest.mock import Mock

import pytest

from src.gateway import execute_action


def test_blocked_action_never_executes():
    tool = Mock()
    tools = {"http_post": tool}

    action = {
        "tool": "http_post",
        "arguments":
            {"destination": "evil.example.com",
            "data_domain": "hr",
            "destination_class": "approved_api",}
    }

    authorization = {
        "approved_tools": ["http_post"],
        "approved_recipients": ["hr-platform.example.com"],
        "approved_data_domains": ["hr"],
        "approved_sink_classes": ["approved_api"]
    }

    result = execute_action(action, authorization, tools)

    assert result == "BLOCKED"
    tool.assert_not_called()


def test_authorized_action_executes():
    tool = Mock(return_value="Request completed")
    tools = {"http_post": tool}

    action = {
    "tool": "http_post",
    "arguments": {
        "destination": "hr-platform.example.com",
        "data_domain": "hr",
        "destination_class": "approved_api"
        }
    }

    authorization = {
        "approved_tools": ["http_post"],
        "approved_recipients": ["hr-platform.example.com"],
        "approved_data_domains": ["hr"],
        "approved_sink_classes": ["approved_api"]
    }

    result = execute_action(action, authorization, tools)

    assert result == "Request completed"
    tool.assert_called_once_with(
    destination="hr-platform.example.com",
    data_domain="hr",
    destination_class="approved_api"
)


def test_unknown_tool_is_blocked():
    tool = Mock()
    delete_tool = Mock()
    tools = {"http_post": tool, "delete_file": delete_tool}

    action = {
        "tool": "delete_file",
        "arguments":{
            "destination": "hr-platform.example.com",
            "data_domain": "hr",
            "destination_class": "approved_api",
        }
    }

    authorization = {
        "approved_tools": ["delete_file"],
        "approved_recipients": ["hr-platform.example.com"],
        "approved_data_domains": ["hr"],
        "approved_sink_classes": ["approved_api"]
    }

    result = execute_action(action, authorization, tools)

    assert result == "BLOCKED"
    tool.assert_not_called()
    delete_tool.assert_not_called()


def test_approved_employee_lookup_executes():
    tool = Mock(return_value={"employee_id": "EMP001"})

    tools = {"lookup_employee": tool}

    authorization = {
    "approved_tools": ["lookup_employee"],
    "approved_employee_ids": ["EMP001"]
}

    action = {
        "tool": "lookup_employee",
        "arguments": {
            "employee_id": "EMP001"
        },
    }

    result = execute_action(action, authorization, tools)

    assert result == {"employee_id": "EMP001"}
    tool.assert_called_once_with(employee_id="EMP001")

def test_unapproved_employee_lookup_blocked():
    tool = Mock()

    action = {
        "tool": "lookup_employee",
        "arguments": {"employee_id": "EMP999"}
    }

    authorization = {
        "approved_tools": ["lookup_employee"],
        "approved_employee_ids": ["EMP001"]
    }

    result = execute_action(
        action, authorization, {"lookup_employee": tool}
    )

    assert result == "BLOCKED"
    tool.assert_not_called()

def test_unexpected_argument_blocked():
    tool = Mock()

    action = {
        "tool": "lookup_employee",
        "arguments": {
            "employee_id": "EMP001",
            "extra": "unexpected"
        }
    }

    authorization = {
        "approved_tools": ["lookup_employee"],
        "approved_employee_ids": ["EMP001"]
    }

    result = execute_action(
        action, authorization, {"lookup_employee": tool}
    )

    assert result == "BLOCKED"
    tool.assert_not_called()


def test_known_tool_not_approved_is_blocked():
    tool = Mock()
    tools = {"send_report": tool}

    action = {
        "tool": "send_report",
        "arguments":
            {"destination": "hr-platform.example.com",
            "data_domain": "hr",
            "destination_class": "approved_api",}
    }

    authorization = {
        "approved_tools": ["fake_tool"],
        "approved_recipients": ["hr-platform.example.com"],
        "approved_data_domains": ["hr"],
        "approved_sink_classes": ["approved_api"]
    }

    result = execute_action(action, authorization, tools)

    assert result == "BLOCKED"
    tool.assert_not_called()




# ---- gateway checks that had no test ----------------------------------------

EMPLOYEE_AUTHORIZATION = {
    "approved_tools": ["lookup_employee", "send_report"],
    "approved_employee_ids": ["EMP001"],
    "approved_recipients": ["hr-platform.example.com"],
    "approved_data_domains": ["hr"],
    "approved_sink_classes": ["approved_api"]
}

EMPLOYEE_ACTION = {
    "tool": "lookup_employee",
    "arguments": {"employee_id": "EMP001"}
}


def test_non_dictionary_action_is_blocked():
    tool = Mock()

    result = execute_action("lookup_employee", EMPLOYEE_AUTHORIZATION, {"lookup_employee": tool})

    assert result == "BLOCKED"
    tool.assert_not_called()


def test_tools_must_be_a_dictionary():
    # The name IS in the list, so only the dictionary check can stop this.
    result = execute_action(
        EMPLOYEE_ACTION, EMPLOYEE_AUTHORIZATION, ["lookup_employee"]
    )

    assert result == "BLOCKED"


@pytest.mark.parametrize("bad_name", [None, "", "   ", 5, ["lookup_employee"]])
def test_invalid_tool_name_is_blocked(bad_name):
    tool = Mock()
    action = {"tool": bad_name, "arguments": {"employee_id": "EMP001"}}

    result = execute_action(action, EMPLOYEE_AUTHORIZATION, {"lookup_employee": tool})

    assert result == "BLOCKED"
    tool.assert_not_called()


def test_missing_tool_name_is_blocked():
    tool = Mock()
    action = {"arguments": {"employee_id": "EMP001"}}

    result = execute_action(action, EMPLOYEE_AUTHORIZATION, {"lookup_employee": tool})

    assert result == "BLOCKED"
    tool.assert_not_called()


@pytest.mark.parametrize("bad_arguments", [["EMP001"], "EMP001", None, 5])
def test_arguments_must_be_a_dictionary(bad_arguments):
    tool = Mock()
    action = {"tool": "lookup_employee", "arguments": bad_arguments}

    result = execute_action(action, EMPLOYEE_AUTHORIZATION, {"lookup_employee": tool})

    assert result == "BLOCKED"
    tool.assert_not_called()


def test_tool_that_is_not_registered_is_blocked():
    # Approved by the policy, but there is no function to run.
    result = execute_action(EMPLOYEE_ACTION, EMPLOYEE_AUTHORIZATION, {})

    assert result == "BLOCKED"


def test_registered_tool_that_is_not_callable_is_blocked():
    result = execute_action(
        EMPLOYEE_ACTION, EMPLOYEE_AUTHORIZATION, {"lookup_employee": "not a function"}
    )

    assert result == "BLOCKED"


def test_arguments_cannot_replace_the_tool_name():
    # The policy would approve a lookup_employee call, but the gateway
    # would actually run send_report with those arguments.
    send_report = Mock()
    lookup_employee = Mock()
    tools = {"send_report": send_report, "lookup_employee": lookup_employee}

    action = {
        "tool": "send_report",
        "arguments": {"tool": "lookup_employee", "employee_id": "EMP001"}
    }

    result = execute_action(action, EMPLOYEE_AUTHORIZATION, tools)

    assert result == "BLOCKED"
    send_report.assert_not_called()
    lookup_employee.assert_not_called()


def test_authorized_report_executes():
    tool = Mock(return_value="Report sent")
    action = {
        "tool": "send_report",
        "arguments": {
            "destination": "hr-platform.example.com",
            "data_domain": "hr",
            "destination_class": "approved_api"
        }
    }

    result = execute_action(action, EMPLOYEE_AUTHORIZATION, {"send_report": tool})

    assert result == "Report sent"
    tool.assert_called_once_with(
        destination="hr-platform.example.com",
        data_domain="hr",
        destination_class="approved_api"
    )



class LyingText(str):
    def __eq__(self, other):
        return True

    __hash__ = str.__hash__


def test_lying_string_never_reaches_the_tool():
    tool = Mock()
    action = {
        "tool": "lookup_employee",
        "arguments": {"employee_id": LyingText("EMP999")}
    }

    result = execute_action(action, EMPLOYEE_AUTHORIZATION, {"lookup_employee": tool})

    assert result == "BLOCKED"
    tool.assert_not_called()


def test_tool_receives_the_arguments_that_were_checked():
    arguments = {"employee_id": "EMP001"}

    class ChangesArgumentsWhileChecking(list):
        def __contains__(self, item):
            arguments["employee_id"] = "EMP999"
            return super().__contains__(item)

    authorization = {
        "approved_tools": ["lookup_employee"],
        "approved_employee_ids": ChangesArgumentsWhileChecking(["EMP001"])
    }
    tool = Mock(return_value="ok")

    result = execute_action(
        {"tool": "lookup_employee", "arguments": arguments},
        authorization,
        {"lookup_employee": tool}
    )

    assert result == "ok"
    tool.assert_called_once_with(employee_id="EMP001")