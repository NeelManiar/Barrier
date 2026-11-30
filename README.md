# Barrier
### Context-Aware Authorization for AI Agents

Barrier is a research prototype exploring how to control what an AI agent is allowed to do, even when its model proposes an unsafe action.

Instead of trusting an LLM to authorize its own actions, Barrier places a deterministic authorization gateway between the agent and its tools. Every proposed action is checked against an explicit policy before execution.

To actually test it IRL, go to https://barrierlabs.streamlit.app/ (still building and improving)

---

## How It Works

```text
User Request
     |
     v
LLM proposes a tool call
     |
     v
Barrier Gateway
     |
     v
Authorization Policy
     |
     +---- ALLOW ----> Execute tool
     |
     +---- BLOCK ----> Reject action
```

**Core principle:** An AI model can propose an action, but the authorization layer decides whether it is allowed.

---

## Development Progress

| Version | Milestone | Status |
|---|---|---|
| v0.1 | Dataset preparation and normalization | ☑ Complete |
| v0.2 | Static authorization policy, gateway and tests | ☑ Complete |
| v0.3 | LLM-connected agent and authorization enforcement | ☑ Complete |

### v0.1 — Dataset Foundation
- Prepared scenarios from CrossMCP-Bench.
- Built a dataset preparation pipeline.
- Normalized scenarios for further experimentation.

### v0.2 — Static Authorization Gateway
- Implemented deterministic authorization checks.
- Validated required action and authorization fields.
- Built a gateway to check actions before execution.
- Added automated authorization tests.
- Tested that unauthorized actions do not execute.

### v0.3 — LLM-Connected Agent
- Integrated Gemini to propose structured tool calls.
- Routed model-proposed actions through the Barrier gateway.
- Implemented a simulated report-sending tool.
- Verified successful execution for an approved destination.
- Verified blocking of an unapproved destination.
- Passed the project test suite.

| v0.4 | Tool-Specific Authorization | 🛠 In Development |

---

## Example

The current prototype demonstrates authorization through simulated report-sending and employee-lookup workflows.
**Approved destination:** `hr-platform.example.com`

The destination matches the configured allowlist, so the action passes authorization and the simulated tool executes.

**Unapproved destination:** `evil@example.com`

The LLM proposes the action, but Barrier rejects it because the destination is not approved. The tool does not execute.

No real HR report is sent and no external destination is contacted.

---

## Getting Started

### Requirements
- Python
- `pytest`
- Google Gen AI SDK
- A Gemini API key for live model calls

### 1. Install dependencies

```bash
python -m pip install pytest google-genai
```

### 2. Configure the API key

Set your API key as the `GEMINI_API_KEY` environment variable. Keep it private and never commit it to GitHub.

### 3. Run the deterministic demo

```bash
python -m src.agent_demo
```

### 4. Run the LLM-connected agent

```bash
python -m src.llm_agent
```

This requires valid API credentials, an available Gemini model, and working API access.

### 5. Run the project tests

```bash
python -m pytest -v tests/
```

---

## Design Principles

- **Separation of proposal and authorization:** An LLM proposing an action does not automatically authorize it.
- **Argument-level checks:** The gateway checks the tool and relevant arguments that will actually be passed for execution.
- **Fail-closed validation:** Malformed actions, missing required fields, and values outside configured allowlists are rejected.
- **Testable decisions:** Authorization logic can be tested independently of the language model.

---

### Current Focus

Barrier is currently developing v0.4, focusing on tool-specific authorization.

The gateway now validates different tools according to their required arguments and configured permissions. The current implementation supports report-sending actions and employee lookups.

Implemented so far:
- Tool-specific argument validation.
- Employee-ID authorization.
- Rejection of unknown tools and unexpected arguments.
- Gateway enforcement that prevents blocked actions from executing.

These capabilities are implemented and covered by automated tests. Further validation is ongoing.


## Roadmap

- [ ] Expand realistic toy-agent workflows.
- [ ] Evaluate authorization decisions across a broader set of benchmark scenarios.
- [ ] Explore context-sensitive policies based on action risk and data sensitivity.
- [ ] Investigate integration with real agent frameworks and tool interfaces.


## Limitations

Barrier is an early-stage research prototype, not a production-ready security product.

- The current workflow uses a simulated tool rather than a real enterprise integration.
- Authorization relies on explicitly configured policy fields and allowlists.
- Comprehensive protection against prompt injection, compromised tools, and all forms of malicious actions has not been established.
- The prototype has not yet been comprehensively evaluated across the full CrossMCP-Bench dataset.
---

## Project Status

Barrier is an evolving engineering and research project focused on making AI-agent authorization explicit, testable, and independent of the model's own decisions.

Each version builds on the previous one: from preparing benchmark data, to implementing deterministic authorization, to connecting a language model to the gateway.

The goal is to build and evaluate the security layer incrementally—not to claim a complete solution prematurely.
