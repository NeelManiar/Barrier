
from unittest.mock import Mock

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


def test_unapproved_argument_never_executes():
    tool = Mock()
    tools = {"http_post": tool}

    action = {
        "tool": "http_post",
        "arguments": {
            "destination": "evil.example.com",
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

    assert result == "BLOCKED"
    tool.assert_not_called()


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

def test_approved_employee_lookup_with_permissions():
    tool = Mock(return_value={"department": "Engineering"})

    action = {
        "tool": "lookup_employee",
        "arguments": {"employee_id": "EMP001"}
    }

    authorization = {
        "approved_tools": ["lookup_employee"],
        "approved_employee_ids": ["EMP001"]
    }

    result = execute_action(
        action, authorization, {"lookup_employee": tool}
    )

    assert result == {"department": "Engineering"}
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

