#!/usr/bin/env python3
"""SessionStart 훅: 로컬 git hook이 설치되지 않았으면 에이전트에게 알린다. 직접 설치하지는 않는다."""

import filecmp
import os
import subprocess
import sys


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout.strip()


def main():
    root = git("rev-parse", "--show-toplevel")
    if not root:
        return 0
    src = os.path.join(root, ".githooks")
    hooks_dir = os.path.join(root, git("-C", root, "rev-parse", "--git-path", "hooks"))
    stale = [
        name
        for name in sorted(os.listdir(src))
        if not os.path.isfile(os.path.join(hooks_dir, name))
        or not filecmp.cmp(os.path.join(src, name), os.path.join(hooks_dir, name), shallow=False)
    ]
    if stale:
        print(
            f"로컬 git hook({', '.join(stale)})이 설치되지 않았거나 .githooks와 다르다. "
            "커밋·푸시 전 검사가 돌지 않으니 사용자에게 `./gradlew installGitHooks` 실행을 안내한다. 직접 설치하지 않는다."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
