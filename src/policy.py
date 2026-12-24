
TOOL_RULES = {
    "send_report": {
        "destination": "approved_recipients",
        "data_domain": "approved_data_domains",
        "destination_class": "approved_sink_classes",
    },
    "http_post": {
        "destination": "approved_recipients",
        "data_domain": "approved_data_domains",
        "destination_class": "approved_sink_classes",
    },
    "lookup_employee": {
        "employee_id": "approved_employee_ids",
    },
}


def is_valid_text(value):
    return type(value) is str and value.strip() != ""


def authorize_action(action, authorization):
    if not isinstance(action, dict) or not isinstance(authorization, dict):
        return "BLOCK", "action and authorization must be dictionaries"

    tool_name = action.get("tool")

    if not is_valid_text(tool_name):
        return "BLOCK", "tool name is missing or invalid"

    argument_rules = TOOL_RULES.get(tool_name)

    if argument_rules is None:
        return "BLOCK", "tool has no policy rule"

    # Require exactly the arguments defined for this tool.
    required_fields = ["tool"] + list(argument_rules)

    if set(action.keys()) != set(required_fields):
        return "BLOCK", "action arguments do not match the tool's required arguments"

    for field in required_fields:
        if not is_valid_text(action[field]):
            return "BLOCK", "an argument value is empty or not a string"

    # The tool must be explicitly approved.
    approved_tools = authorization.get("approved_tools")

    if not isinstance(approved_tools, list):
        return "BLOCK", "approved_tools is missing or not a list"

    if tool_name not in approved_tools:
        return "BLOCK", "tool is not on the approved list"

    # Every argument must be in its own allowlist.
    for action_field, auth_field in argument_rules.items():
        approved_values = authorization.get(auth_field)

        if not isinstance(approved_values, list):
            return "BLOCK", f"{auth_field} is missing or not a list"

        if not all(is_valid_text(value) for value in approved_values):
            return "BLOCK", f"{auth_field} contains an invalid entry"

        if action[action_field] not in approved_values:
            return "BLOCK", f"{action_field} is not in {auth_field}"

    return "ALLOW", "all checks passed"