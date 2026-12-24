from src.policy import authorize_action


def execute_action(action, authorization, tools):
    if not isinstance(action, dict):
        return "BLOCKED"

    if not isinstance(tools, dict):
        return "BLOCKED"

    tool_name = action.get("tool")
    arguments = action.get("arguments", {})

    if not isinstance(tool_name, str) or not tool_name.strip():
        return "BLOCKED"

    if not isinstance(arguments, dict):
        return "BLOCKED"

    if tool_name not in tools or not callable(tools[tool_name]):
        return "BLOCKED"

    # Never allow arguments to replace the requested tool name.
    if "tool" in arguments:
        return "BLOCKED"

    # Copy once. This exact copy is what gets checked AND what the tool
    # receives, so nothing can change between the check and the call.
    safe_arguments = dict(arguments)

    checked_action = {
        "tool": tool_name,
        **safe_arguments
    }

    decision, reason = authorize_action(checked_action, authorization)

    if decision != "ALLOW":
        return "BLOCKED"

    # Execute only after authorization succeeds.
    tool = tools[tool_name]
    return tool(**safe_arguments)