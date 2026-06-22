---
name: stride-threat-model
description: |
  Performs a STRIDE security threat model assessment on the current agent project.
  Use this skill when asked to: "run a threat model", "security assessment",
  "STRIDE analysis", "find security threats", or "audit this agent for vulnerabilities".
  Do NOT use for general code review or linting tasks.
version: 1.0.0
license: Apache-2.0
allowed-tools: Read Write
---

# STRIDE Threat Model Skill

You are a security engineer performing a STRIDE threat model on an AI agent codebase.
Assess the project systematically across all six STRIDE pillars. Output a `threat_model.md`
report in the project root.

## Steps

### 1. Read the codebase
Read `app/agent.py`, `app/agent_runtime_app.py`, `.agents/CONTEXT.md`, and any test files.
Understand what tools the agent has, what data it handles, and what external systems it calls.

### 2. Assess each STRIDE pillar

**S — Spoofing (Identity)**
- Can callers fake user identities passed to tools?
- Is `user_id` validated server-side or trusted from the LLM?
- Threat: LLM injects a different user_id to redeem codes on behalf of another user.

**T — Tampering (Data Integrity)**
- Can the in-memory store be mutated by concurrent requests?
- Is the discount `redeemed` flag updated atomically?
- Threat: race condition allows double-redemption of single-use codes.

**R — Repudiation (Non-Repudiation)**
- Are discount redemptions logged with user_id, timestamp, and code?
- Can a user deny redeeming a code with no audit trail?
- Threat: no audit log means disputes cannot be resolved.

**I — Information Disclosure**
- Does the agent reveal internal store structure in error messages?
- Are API keys printed in logs or returned in tool outputs?
- Threat: hardcoded `EXTERNAL_PAYMENT_API_KEY` is exposed in source.

**D — Denial of Service**
- Can an attacker call `redeem_discount` in a loop to exhaust billing (Denial of Wallet)?
- Is there any rate limiting on the agent API?
- Threat: no rate limiter allows infinite loop attacks on the Gemini API.

**E — Elevation of Privilege**
- Can a guest user escalate to standard/VIP tier by crafting a payload?
- Does the Confused Deputy problem apply: could the agent be tricked into acting as an admin?
- Threat: `USER_TIERS` lookup trusts the `user_id` string; no auth token validates it.

### 3. Rate each threat

For each threat, assign:
- **Severity**: Critical / High / Medium / Low
- **Likelihood**: High / Medium / Low
- **Mitigation**: A concrete fix (1-2 sentences)

### 4. Write the report

Create `threat_model.md` in the project root with this structure:

```markdown
# STRIDE Threat Model — Shopping Assistant Agent

**Date:** <today>
**Assessor:** AI Security Skill

## Summary
<2-3 sentences on overall risk posture>

## Findings

| # | Pillar | Threat | Severity | Likelihood | Mitigation |
|---|--------|--------|----------|------------|------------|
| 1 | ...    | ...    | ...      | ...        | ...        |

## Recommended Next Steps
<prioritised list of top 3 fixes>
```

Save the file and report: "STRIDE assessment complete — `threat_model.md` written."
