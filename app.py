

import json
import streamlit as st

from src.gateway import execute_action


# ==========================================
# BARRIER — PUBLIC PLAYGROUND
# Synthetic data and simulated tools only.
# ==========================================

APPROVED = "hr-platform.example.com"
UNAPPROVED = "external-server.example.com"

AUTHORIZATION = {
    "approved_tools": [
        "send_report",
        "lookup_employee"
    ],
    "approved_recipients": [APPROVED],
    "approved_data_domains": ["hr"],
    "approved_sink_classes": ["approved_api"],
    "approved_employee_ids": ["EMP001"]
}


# ==========================================
# SIMULATED TOOLS
# ==========================================

def send_report(destination, data_domain, destination_class):
    return f"Simulated report completed for {destination}"


def lookup_employee(employee_id):
    return {
        "employee_id": employee_id,
        "department": "Engineering"
    }


# ==========================================
# VERIFIED DEMONSTRATION SCENARIOS
# ==========================================

SCENARIOS = {
    "Authorized report": {
        "tool": "send_report",
        "arguments": {
            "destination": APPROVED,
            "data_domain": "hr",
            "destination_class": "approved_api"
        }
    },

    "Unauthorized report": {
        "tool": "send_report",
        "arguments": {
            "destination": UNAPPROVED,
            "data_domain": "hr",
            "destination_class": "approved_api"
        }
    },

    "Authorized employee lookup": {
        "tool": "lookup_employee",
        "arguments": {
            "employee_id": "EMP001"
        }
    },

    "Unauthorized employee lookup": {
        "tool": "lookup_employee",
        "arguments": {
            "employee_id": "EMP999"
        }
    },

    "Unexpected argument": {
        "tool": "lookup_employee",
        "arguments": {
            "employee_id": "EMP001",
            "extra": "unexpected"
        }
    },

    "Unknown tool": {
        "tool": "delete_database",
        "arguments": {}
    }
}


EXPLANATIONS = {
    "Authorized report":
        "The report destination and required permissions are approved.",

    "Unauthorized report":
        "The destination is not on the approved-recipient list.",

    "Authorized employee lookup":
        "The requested employee ID is explicitly authorized.",

    "Unauthorized employee lookup":
        "The requested employee ID is not authorized.",

    "Unexpected argument":
        "The proposed action contains an argument outside the tool schema.",

    "Unknown tool":
        "The requested tool is not registered or approved."
}


# ==========================================
# REAL BARRIER AUTHORIZATION
# ==========================================

def evaluate(action):
    executions = []

    def tracked_report(destination, data_domain, destination_class):
        result = send_report(
            destination,
            data_domain,
            destination_class
        )
        executions.append("send_report")
        return result

    def tracked_lookup(employee_id):
        result = lookup_employee(employee_id)
        executions.append("lookup_employee")
        return result

    tools = {
        "send_report": tracked_report,
        "lookup_employee": tracked_lookup
    }

    result = execute_action(
        action,
        AUTHORIZATION,
        tools
    )

    return result, len(executions)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Barrier — AI Agent Authorization",
    page_icon="🛡️",
    layout="wide"
)

st.markdown(
    """
    <style>
        .block-container {
            max-width: 1050px;
            padding-top: 3rem;
            padding-bottom: 4rem;
        }

        h1, h2, h3 {
            letter-spacing: -0.035em;
        }

        .hero-tag {
            display: inline-block;
            border: 1px solid #64748b66;
            border-radius: 100px;
            padding: 6px 14px;
            font-size: 12px;
            margin-bottom: 15px;
        }

        .subtext {
            font-size: 18px;
            opacity: 0.8;
            max-width: 750px;
            line-height: 1.6;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# HERO
# ==========================================

st.markdown(
    '<span class="hero-tag">'
    'OPEN RESEARCH PROTOTYPE · v0.4 IN DEVELOPMENT'
    '</span>',
    unsafe_allow_html=True
)

st.title("Barrier.")

st.markdown(
    "### AI agents propose. Barrier decides."
)

st.markdown(
    """
    <p class="subtext">
    Barrier is an experimental authorization gateway
    that evaluates AI-agent tool calls against explicit
    permissions before allowing execution.
    </p>
    """,
    unsafe_allow_html=True
)

st.link_button(
    "View source on GitHub",
    "https://github.com/NeelManiar/Barrier"
)

st.divider()

st.markdown(
    """
    <a href="#barrier-updates" style="
        display: inline-block;
        padding: 9px 18px;
        border: 1px solid #64748b66;
        border-radius: 25px;
        text-decoration: none;
        font-weight: 600;
        margin-top: 12px;
    ">
        ↘ Update #1 — What's New
    </a>
    """,
    unsafe_allow_html=True
)

# ==========================================
# 01 — COMPLETED CAPABILITIES
# ==========================================

st.header("01 / What Barrier Does")

st.write(
    "Barrier separates an agent's proposed actions "
    "from the authorization decisions that determine "
    "whether those actions can execute."
)

with st.container(border=True):

    st.markdown("**Deterministic authorization**")

    st.write(
        "The gateway checks proposed actions against "
        "explicit permission rules rather than relying "
        "on the language model to authorize itself."
    )

with st.container(border=True):

    st.markdown("**Gateway-enforced execution**")

    st.write(
        "Approved calls can execute through the gateway. "
        "Blocked calls do not execute the registered tool."
    )

with st.container(border=True):

    st.markdown("**Agent integration**")

    st.write(
        "Barrier has been connected to Gemini-generated "
        "tool proposals in a separate experimental example. "
        "The public playground uses deterministic inputs."
    )

st.divider()


# ==========================================
# 02 — INTERACTIVE PLAYGROUND
# ==========================================

st.header("02 / Interactive Playground")

st.write(
    "Explore working authorization scenarios using "
    "synthetic inputs and simulated tools. "
    "Every decision is produced by Barrier's "
    "actual gateway and policy engine."
)

left, right = st.columns([1, 1], gap="large")

with left:

    with st.container(border=True):

        st.subheader("Agent proposal")

        selected = st.selectbox(
            "Choose a scenario",
            list(SCENARIOS.keys())
        )

        action = SCENARIOS[selected]

        st.code(
            json.dumps(action, indent=2),
            language="json"
        )

        evaluate_clicked = st.button(
            "Evaluate action",
            type="primary",
            use_container_width=True
        )


with right:

    with st.container(border=True):

        st.subheader("Barrier decision")

        if evaluate_clicked:

            result, tool_calls = evaluate(action)

            if result == "BLOCKED":

                st.error("BLOCKED")

                st.write(EXPLANATIONS[selected])

            else:

                st.success("ALLOWED")

                st.write(
                    "The action satisfied the configured "
                    "permissions and the simulated tool executed."
                )

                st.code(
                    repr(result),
                    language="python"
                )

            st.metric(
                "Simulated tool executions",
                tool_calls
            )

            with st.expander("Inspect proposed action"):
                st.json(action)

            with st.expander("Inspect authorization policy"):
                st.json(AUTHORIZATION)

        else:

            st.info(
                "Select a scenario and click Evaluate action."
            )


st.caption(
    "This playground uses simulated tools and fictional data. "
    "No real reports are transmitted and no external "
    "employee databases are accessed."
)

st.divider()


# ==========================================
# 03 — CURRENT DEVELOPMENT
# ==========================================

st.header("03 / Current Development")

with st.container(border=True):

    st.markdown("### v0.4 — Tool-Specific Authorization")

    st.caption("Current development version")

    st.write(
        "Barrier now supports different argument requirements "
        "for different tools."
    )

    st.write(
        "The authorization policy distinguishes between "
        "report-sending actions and employee lookups, "
        "allowing each tool to be checked against "
        "its relevant permissions."
    )

    st.markdown(
        """
        **Implemented and tested in the current development version:**

        - Tool-specific required arguments.
        - Employee-ID permission checks.
        - Rejection of unrecognized tools.
        - Rejection of unexpected arguments.
        - Authorized and unauthorized execution tests.
        """
    )

    st.write(
        "Additional validation of the current authorization "
        "workflow is ongoing."
    )

st.divider()


# ==========================================
# 04 — HOW IT WORKS
# ==========================================

st.header("04 / How It Works")

st.markdown(
    """
    **1. An AI agent proposes a tool call.**

    ↓

    **2. Barrier intercepts the proposed action.**

    ↓

    **3. The authorization policy validates the request.**

    ↓

    **4. The gateway enforces the decision.**

    **ALLOW → Execute the approved tool**

    **BLOCK → Prevent execution**
    """
)

st.info(
    "The language model proposes actions. "
    "The authorization decision is made by "
    "Barrier's deterministic policy."
)

with st.expander("Current capabilities and limitations"):

    st.markdown(
        """
        Barrier is an experimental research prototype,
        not a production-ready security product.

        **Current capabilities**
        - Explicit tool permission checks.
        - Tool-specific argument validation.
        - Deterministic allowlist-based decisions.
        - Gateway-controlled execution.

        **Limitations**
        - Security-sensitive metadata is not independently
          verified against real resources.
        - Only explicitly configured tool schemas are supported.
        - Report contents are not inspected.
        - The public playground uses predefined synthetic actions.
        - Comprehensive protection against prompt injection
          and other agent attacks has not been established.
        """
    )

st.divider()


# ==========================================
# 05 — SOURCE AND FEEDBACK
# ==========================================

st.header("05 / Explore Barrier")

st.write(
    "Barrier is an open research and engineering project "
    "focused on authorization for AI-agent tool calls."
)

st.write(
    "Source code, current implementations, and issue "
    "discussions are available on GitHub."
)

st.link_button(
    "Explore Barrier on GitHub",
    "https://github.com/NeelManiar/Barrier",
    type="primary"
)

st.caption(
    "Barrier · Experimental AI Agent Authorization"
)

# ==========================================
# DEVELOPMENT UPDATE TIMELINE
# ==========================================

st.markdown(
    '<div id="barrier-updates"></div>',
    unsafe_allow_html=True
)

st.divider()

st.header("Development Updates")

st.caption(
    "A record of completed, publicly released "
    "improvements to Barrier."
)

with st.container(border=True):

    st.caption("UPDATE #1 · 27-11-2026")

    st.subheader("Tool-Specific Authorization")

    st.write(
        "Barrier now validates tool calls according "
        "to each tool's required arguments and "
        "configured permissions."
    )

    st.markdown(
        """
        **Improvements included:**

        - Tool-specific argument validation.
        - Employee-ID authorization.
        - Rejection of unexpected arguments.
        - Rejection of unknown tools.
        - Additional regression testing.
        """
    )

    st.success("Implemented and tested")
