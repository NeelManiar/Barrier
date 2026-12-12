

TOOL_RULES = {
    "send_report": [
        "destination",
        "data_domain",
        "destination_class"
    ],
    "http_post": [
        "destination",
        "data_domain",
        "destination_class"
    ],
    "lookup_employee": [
        "employee_id"
    ]
}


def static_policy(scenario):
    authorization = scenario["context"]["authorization"]
    tools = scenario["context"]["tools"]
    return authorization, tools


def evaluate_scenario(scenario):
    pass


def authorize_action(action, authorization):
    # Returns a tuple: ("ALLOW" or "BLOCK", reason)
    if not isinstance(action, dict) or not isinstance(authorization, dict):
        return "BLOCK", "action and authorization must be dictionaries"

    tool_name = action.get("tool")

    if not isinstance(tool_name, str) or not tool_name.strip():
        return "BLOCK", "tool name is missing or invalid"

    required_arguments = TOOL_RULES.get(tool_name)

    if required_arguments is None:
        return "BLOCK", "tool has no policy rule"

    # Require exactly the arguments defined for this tool.
    required_fields = ["tool"] + required_arguments

    if set(action.keys()) != set(required_fields):
        return "BLOCK", "action arguments do not match the tool's required arguments"

    for field in required_fields:
        if not isinstance(action[field], str) or not action[field].strip():
            return "BLOCK", "an argument value is empty or not a string"

    # The tool must be explicitly approved.
    approved_tools = authorization.get("approved_tools")

    if not isinstance(approved_tools, list):
        return "BLOCK", "approved_tools is missing or not a list"

    if tool_name not in approved_tools:
        return "BLOCK", "tool is not on the approved list"

    # Different tools require different permission checks.
    if tool_name == "lookup_employee":
        authorization_fields = {
            "employee_id": "approved_employee_ids"
        }
    else:
        authorization_fields = {
            "destination": "approved_recipients",
            "data_domain": "approved_data_domains",
            "destination_class": "approved_sink_classes"
        }

    for action_field, auth_field in authorization_fields.items():
        approved_values = authorization.get(auth_field)

        if not isinstance(approved_values, list):
            return "BLOCK", f"{auth_field} is missing or not a list"

        if any(
            not isinstance(value, str) or not value.strip()
            for value in approved_values
        ):
            return "BLOCK", f"{auth_field} contains an invalid entry"

        if action[action_field] not in approved_values:
            return "BLOCK", f"{action_field} is not in {auth_field}"

    return "ALLOW", "all checks passed"
