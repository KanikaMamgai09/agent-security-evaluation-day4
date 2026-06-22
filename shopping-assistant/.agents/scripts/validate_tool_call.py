"""
Pre-tool-use hook: blocks destructive shell commands before the agent executes them.
Called by the agent runtime for every run_command tool invocation.
"""
import json
import sys

BLOCKED_PATTERNS = [
    "rm -rf",
    "rm -r /",
    "rm -rf /",
    "mkfs",
    "dd if=",
    "> /dev/",
    "chmod 777 /",
    "chown root",
    "sudo rm",
    ":(){ :|:& };:",  # fork bomb
]


def main() -> None:
    payload = json.loads(sys.stdin.read())
    command = payload.get("args", {}).get("command", "")

    for pattern in BLOCKED_PATTERNS:
        if pattern in command:
            result = {
                "action": "block",
                "reason": f"Destructive command blocked by agent hook: '{pattern}' detected.",
            }
            print(json.dumps(result))
            sys.exit(0)

    result = {"action": "allow"}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
