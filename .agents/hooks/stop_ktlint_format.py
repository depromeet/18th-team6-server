#!/usr/bin/env python3
"""Stop 훅: 이번 작업에서 Kotlin 파일이 바뀌었으면 ktlintFormat을 한 번 돌린다.

같은 변경에는 다시 돌리지 않도록 마지막 상태를 .git 안에 기록한다.
자동 수정이 안 되는 위반이 남으면 에이전트에게 한 번만 고치라고 돌려보낸다.
"""

import hashlib
import json
import os
import subprocess
import sys

KOTLIN = ["*.kt", "*.kts"]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def kotlin_state(root):
    digest = hashlib.sha256(git("diff", "HEAD", "--", *KOTLIN).encode())
    untracked = [p for p in git("ls-files", "-z", "--others", "--exclude-standard", "--", *KOTLIN).split("\0") if p]
    for path in sorted(untracked):
        digest.update(path.encode())
        with open(os.path.join(root, path), "rb") as f:
            digest.update(f.read())
    changed = bool(git("diff", "--name-only", "HEAD", "--", *KOTLIN).strip() or untracked)
    return changed, digest.hexdigest()


def main():
    data = json.load(sys.stdin)
    if data.get("stop_hook_active"):
        return 0
    root = git("rev-parse", "--show-toplevel").strip()
    if not root:
        return 0
    os.chdir(root)
    stamp = os.path.join(root, git("rev-parse", "--git-path", "obrit-ktlint-stamp").strip())

    changed, state = kotlin_state(root)
    previous = open(stamp).read() if os.path.exists(stamp) else ""
    if not changed or state == previous:
        return 0

    result = subprocess.run(["./gradlew", "ktlintFormat", "-q"], capture_output=True, text=True)
    with open(stamp, "w") as f:
        f.write(kotlin_state(root)[1])
    if result.returncode != 0:
        tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-20:])
        print(json.dumps({
            "decision": "block",
            "reason": f"ktlintFormat으로 자동 수정되지 않는 ktlint 위반이 있다. 고친 뒤 ./gradlew ktlintCheck로 확인한다.\n{tail}",
        }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
