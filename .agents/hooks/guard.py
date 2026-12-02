#!/usr/bin/env python3
"""PreToolUse 훅: 비밀 파일 접근과 force push를 막는다. Claude Code와 Codex가 같이 쓴다.

샌드박스가 아니라 실수 방지용이다. 명령에 경로가 드러나는 경우만 잡는다.
"""

import json
import re
import shlex
import sys

SECRET_PATTERNS = [
    re.compile(r"(^|/)\.env(\.[^/]*)?$"),
    re.compile(r"(^|/)[^/]*\.env$"),
    re.compile(r"(^|/)infra/monitoring/secrets(/|$)"),
    re.compile(r"(^|/)secrets/obrit(/|$)"),
    re.compile(r"(^|/)gha-creds-[^/]*\.json$"),
    re.compile(r"(^|/)firebase-credentials[^/]*\.json$"),
]
GIT_GLOBAL_OPTS = r"(?:\s+(?:-[Cc]\s+\S+|--?[\w-]+(?:=\S+)?))*"
FORCE_PUSH = re.compile(
    r"\bgit" + GIT_GLOBAL_OPTS + r"\s+push\b[^;&|]*(\s--force(-with-lease)?\b|\s-[a-zA-Z]*f\b|\s\+\S)"
)
PATCH_FILE = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", re.MULTILINE)


def is_secret(path):
    path = path.strip().strip("'\"")
    if path.endswith(".example"):
        return False
    return any(p.search(path) for p in SECRET_PATTERNS)


def command_paths(command):
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:
        tokens = command.split()
    for token in tokens:
        yield from (t for t in re.split(r"[=<>]", token) if t)


def deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }, ensure_ascii=False))
    return 0


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input") or {}
    if isinstance(tool_input, str):
        tool_input = {"command": tool_input}
    command = tool_input.get("command", "") if isinstance(tool_input, dict) else ""

    if tool == "Bash":
        if FORCE_PUSH.search(command):
            return deny("force push는 금지되어 있다. 일반 push 후 PR로 머지한다.")
        paths = list(command_paths(command))
    elif tool == "apply_patch":
        paths = PATCH_FILE.findall(command)
    else:
        paths = [tool_input.get(k, "") for k in ("file_path", "path", "notebook_path")]

    for path in paths:
        if path and is_secret(path):
            return deny(f"비밀 파일({path})은 읽거나 수정하지 않는다. 값이 필요하면 사용자에게 요청한다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
