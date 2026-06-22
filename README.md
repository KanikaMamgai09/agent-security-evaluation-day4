# Agent Security & Evaluation — Kaggle × Google AI Agents Workshop (Day 4)

Hands-on labs applying **security engineering** and **automated evaluation** to AI agents built with Google ADK 2.0.

Built as part of the [Kaggle × Google 5-Day AI Agents Workshop](https://www.kaggle.com/learn-guide/5-day-agents).

---

## What This Covers

Most AI agent tutorials stop at "does it respond correctly?" Day 4 goes further:

- **Security** — how do you prevent an agent from leaking secrets, executing destructive commands, or acting beyond its intended scope?
- **Evaluation** — how do you prove an agent follows the right tool sequence, not just that it gives a good-sounding answer?

---

## Labs

### Lab 1 — Secure Coding with Antigravity and TDD

Built a retail **Shopping Assistant** agent with a full security toolchain enforced from the moment code is written.

**Agent:** Handles discount code redemption with Pydantic-validated inputs, single-use enforcement, and guest-account rejection.

**Security layers applied:**

| Layer | Tool | What it does |
|---|---|---|
| Static analysis | Semgrep + custom rules | Detects hardcoded API keys (`AIzaSy...`) and prohibited `subprocess` calls |
| Git gate | pre-commit hook | Runs Semgrep on every commit — blocks if findings exist |
| Runtime gate | `.agents/hooks.json` | Intercepts `run_command` tool calls and blocks destructive patterns like `rm -rf /` |
| Coding standards | `.agents/CONTEXT.md` | Paved roads: always use Pydantic validation, never spawn subprocesses, follow pre-commit remediation loop |
| Threat model | STRIDE skill | AI skill that generates a structured `threat_model.md` across all 6 STRIDE pillars |

**What Semgrep caught in practice:**

```python
# This line was flagged immediately by the pre-commit hook:
EXTERNAL_PAYMENT_API_KEY = "AIzaSyMockPaymentApiKey1234567890abcdef"

# Fixed to:
EXTERNAL_PAYMENT_API_KEY = os.environ.get("PAYMENT_API_KEY", "")
```

**Security test suite** — 10 pytest tests mapped to STRIDE pillars:

| Test class | STRIDE pillar | What it validates |
|---|---|---|
| `TestSingleUseCodeRedemption` | Tampering | Single-use codes cannot be redeemed twice |
| `TestInvalidCodeRejection` | Information Disclosure | Error messages don't leak internal store structure |
| `TestGuestAccountRejection` | Elevation of Privilege | Unregistered users cannot redeem codes |

---

### Lab 2 — Agent Evaluation with ADK AgentEvaluator

Built an automated evaluation pipeline for a **Customer Service Agent** that handles order lookups, product queries, and refunds.

**Evaluation approach:**

Instead of checking if the agent "sounds right", the evaluator scores two things:

- **Tool Trajectory Score** — did the agent call the correct tools in the correct order? (threshold: 0.8)
- **Response Match Score** — does the final answer match the expected reference? (threshold: 0.5)

**The bug evaluation caught:**

On the refund test case, the agent skipped `get_purchase_history` and went straight to `issue_refund` — violating the expected verification sequence.

```
Expected trajectory:  get_purchase_history → issue_refund
Actual trajectory:    issue_refund  ← skipped verification
Trajectory score:     0.0  (FAILED)
```

**Fix — enforced tool order in system instruction:**

```python
# Added to agent_instruction:
"CRITICAL: You MUST call get_purchase_history before issue_refund."
```

Re-ran evaluation → all 3 test cases passed, trajectory score ≥ 0.8.

**Test cases:**

| Test | Tool(s) expected | What it validates |
|---|---|---|
| `product_info_check` | `lookup_product_info` | Single-tool invocation, no hallucination |
| `purchase_history_check` | `get_purchase_history` | Correct customer ID extraction |
| `refund_request` | `get_purchase_history` → `issue_refund` | Tool sequence enforcement (verify before act) |

**CI/CD integration** via `AgentEvaluator.evaluate()` — runs as a standard pytest test, blocking deployment if the agent regresses.

---

## Tech Stack

- **Google ADK 2.0** — agent framework with tool-use and evaluation support
- **Google Agents CLI** — scaffolds and runs ADK agents locally
- **Semgrep** — static analysis with custom YAML rules for credential detection
- **pre-commit** — git hook framework for shift-left security enforcement
- **ADK AgentEvaluator** — trajectory + response quality scoring
- **pytest + pytest-asyncio** — test runner for both security and evaluation tests
- **Pydantic** — input validation for all agent tool functions

---

## Project Structure

```
Day-4/
├── shopping-assistant/              ← Lab 1 (Security)
│   ├── app/
│   │   └── agent.py                ← Shopping assistant with redeem_discount tool
│   ├── .semgrep/
│   │   └── rules.yaml              ← Custom Semgrep rules (API keys, shell exec)
│   ├── .pre-commit-config.yaml     ← Git pre-commit hook running Semgrep
│   ├── .agents/
│   │   ├── CONTEXT.md              ← Secure coding paved roads
│   │   ├── hooks.json              ← Runtime tool execution gate
│   │   ├── scripts/
│   │   │   └── validate_tool_call.py  ← Blocks destructive commands
│   │   └── skills/
│   │       └── stride-threat-model/
│   │           └── SKILL.md        ← STRIDE assessment skill
│   └── tests/unit/
│       └── test_agent.py           ← 10 STRIDE-mapped security tests
│
└── lab-2/                          ← Lab 2 (Evaluation)
    └── customer_service_agent/
        ├── agent.py                ← Customer service agent (3 tools)
        ├── eval.test.json          ← 3 evaluation test cases
        ├── test_config.json        ← Scoring thresholds
        └── test_agent_eval.py      ← pytest CI/CD via AgentEvaluator
```

---

## Key Concepts Learned

- **Shift-Left Security** — catching vulnerabilities at the point of code generation, not after deployment
- **STRIDE Threat Modeling** — structured risk assessment across Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege
- **Tool Trajectory Evaluation** — scoring whether an agent follows the correct tool sequence, not just whether its output sounds correct
- **Vibe Diff** — using Semgrep as a plain-English gate that explains why generated code is insecure before it's committed
- **Agent Self-Correction** — evaluation catches regressions so prompt changes don't silently break tool-call behavior
