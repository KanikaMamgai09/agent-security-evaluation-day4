# Shopping Assistant — Secure Coding Standards

These are the paved roads for this project. Follow them on every code generation.

---

## Paved Road 1: Tool Input Validation via Pydantic

All agent tool functions must validate their inputs using a Pydantic `BaseModel` before
any business logic runs. Never trust raw string inputs from the LLM.

```python
class MyToolRequest(BaseModel):
    field: str

    @field_validator("field")
    @classmethod
    def field_must_be_nonempty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("field must not be empty")
        return v
```

## Paved Road 2: No Shell Execution

Agent tools must never use `subprocess`, `os.system`, `eval()`, or `exec()`.
All I/O must go through the ADK tool interface — never spawn sub-processes.

Prohibited patterns:
- `subprocess.run(...)` / `subprocess.Popen(...)`
- `os.system(...)`
- `eval(...)` / `exec(...)`
- `__import__("os").system(...)`

## Paved Road 3: Pre-Commit Remediation Loop

When a pre-commit hook fails:
1. Read the Semgrep output to identify the exact violation (file, line, rule ID).
2. Fix only the flagged code — do not refactor surrounding logic.
3. Re-stage the changed file: `git add <file>`.
4. Re-run the commit: `uv run git commit -m "<original message>"`.
5. Repeat until all hooks pass. Do not use `--no-verify` to bypass hooks.

## Planning Gate: Security Boundaries Required

Every implementation plan for a new feature or tool must include a dedicated
**"Security Boundaries & Assertions"** section that covers:
- What inputs are validated and how
- What actions are explicitly prohibited for this tool
- What data is never logged or exposed to the LLM
