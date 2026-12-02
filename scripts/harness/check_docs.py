#!/usr/bin/env python3
"""하네스 문서 검사. ./gradlew checkDocs(check에 포함)로 실행된다.

1. git이 추적하는 Markdown의 로컬 링크와 #앵커가 실제로 있는가
2. AGENTS.md가 docs/index.md를 링크하고, docs/ 아래 모든 Markdown이 docs/index.md에서 링크로 도달 가능한가
3. .agents/skills/<name>마다 .claude/skills/<name> 심링크가 같은 곳을 가리키는가
4. AGENTS.md가 MAX_AGENTS_LINES 줄 이하인가
"""

import os
import re
import subprocess
import sys
from collections import deque
from urllib.parse import unquote

ROOT = subprocess.run(
    ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True
).stdout.strip()
MAX_AGENTS_LINES = 100

LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"`[^`]*`")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def tracked_files():
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    return {p for p in out.decode().split("\0") if p}


def strip_code(text, keep_inline=False):
    """코드 블록을 비운다. 닫는 펜스는 여는 펜스와 같은 문자이고 길이가 같거나 길어야 한다(GFM)."""
    lines, fence = [], None
    for line in text.splitlines():
        m = FENCE.match(line)
        if fence is None and m:
            fence = m.group(1)
            lines.append("")
            continue
        if fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not m.group(2).strip():
                fence = None
            lines.append("")
            continue
        lines.append(line if keep_inline else INLINE_CODE.sub("", line))
    return lines


def slugify(heading):
    text = re.sub(r"<[^>]+>", "", heading)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return text.replace(" ", "-")


def anchors(path, cache={}):
    if path not in cache:
        seen, result = {}, set()
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            for line in strip_code(f.read(), keep_inline=True):
                m = HEADING.match(line)
                if not m:
                    continue
                slug = slugify(m.group(2))
                n = seen.get(slug, 0)
                seen[slug] = n + 1
                result.add(slug if n == 0 else f"{slug}-{n}")
        cache[path] = result
    return cache[path]


def resolve(source, target, tracked, tracked_dirs):
    """링크 대상의 저장소 기준 경로를 돌려준다. 없으면 None."""
    base = ROOT if target.startswith("/") else os.path.dirname(os.path.join(ROOT, source))
    full = os.path.normpath(os.path.join(base, target.lstrip("/")))
    rel = os.path.relpath(full, ROOT)
    if rel in tracked or rel in tracked_dirs:
        return rel
    real = os.path.relpath(os.path.realpath(full), ROOT)
    if real in tracked or real in tracked_dirs:
        return real
    return None


def check_links(md_files, tracked, tracked_dirs):
    errors, graph = [], {}
    for src in sorted(md_files):
        graph[src] = set()
        with open(os.path.join(ROOT, src), encoding="utf-8") as f:
            lines = strip_code(f.read())
        for lineno, line in enumerate(lines, 1):
            for raw in LINK.findall(line):
                if SCHEME.match(raw):
                    continue
                path, _, anchor = unquote(raw).partition("#")
                dest = src if not path else resolve(src, path, tracked, tracked_dirs)
                if dest is None:
                    errors.append(f"{src}:{lineno}: 없는 파일 링크 '{raw}'")
                    continue
                if dest.endswith(".md"):
                    graph[src].add(dest)
                    if anchor and anchor.lower() not in anchors(dest):
                        errors.append(f"{src}:{lineno}: 없는 앵커 '{raw}'")
    return errors, graph


def check_reachability(md_files, graph):
    if "docs/index.md" not in graph.get("AGENTS.md", ()):
        return ["AGENTS.md: docs/index.md 링크 없음"]
    reached, queue = {"docs/index.md"}, deque(["docs/index.md"])
    while queue:
        for nxt in graph.get(queue.popleft(), ()):
            if nxt not in reached:
                reached.add(nxt)
                queue.append(nxt)
    return [
        f"{p}: docs/index.md에서 링크로 도달할 수 없음 (docs/index.md에 추가)"
        for p in sorted(md_files)
        if p.startswith("docs/") and p not in reached
    ]


def check_skill_links():
    errors = []
    src_dir = os.path.join(ROOT, ".agents/skills")
    link_dir = os.path.join(ROOT, ".claude/skills")
    names = sorted(n for n in os.listdir(src_dir) if os.path.isdir(os.path.join(src_dir, n)))
    for name in names:
        link = os.path.join(link_dir, name)
        if not os.path.islink(link):
            errors.append(f".claude/skills/{name}: 심링크 없음 (ln -s ../../.agents/skills/{name} .claude/skills/{name})")
        elif os.path.realpath(link) != os.path.realpath(os.path.join(src_dir, name)):
            errors.append(f".claude/skills/{name}: .agents/skills/{name}를 가리키지 않음")
        if not os.path.isfile(os.path.join(src_dir, name, "SKILL.md")):
            errors.append(f".agents/skills/{name}: SKILL.md 없음")
    if os.path.isdir(link_dir):
        for name in sorted(os.listdir(link_dir)):
            if os.path.islink(os.path.join(link_dir, name)) and name not in names:
                errors.append(f".claude/skills/{name}: 원본 없는 심링크")
    return errors


def check_agents_length():
    with open(os.path.join(ROOT, "AGENTS.md"), encoding="utf-8") as f:
        count = sum(1 for _ in f)
    if count > MAX_AGENTS_LINES:
        return [f"AGENTS.md: {count}줄 (최대 {MAX_AGENTS_LINES}줄). 세부 내용은 docs로 옮기고 링크한다"]
    return []


def main():
    tracked = tracked_files()
    tracked_dirs = {os.path.dirname(p) for p in tracked}
    for d in list(tracked_dirs):
        while d:
            d = os.path.dirname(d)
            tracked_dirs.add(d)
    md_files = {p for p in tracked if p.endswith(".md") and os.path.isfile(os.path.join(ROOT, p))}

    link_errors, graph = check_links(md_files, tracked, tracked_dirs)
    errors = link_errors + check_reachability(md_files, graph) + check_skill_links() + check_agents_length()

    if errors:
        print("docs 검사 실패:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        print("docs-sync-audit 스킬을 참고해 고친 뒤 다시 실행하세요.", file=sys.stderr)
        return 1
    print(f"docs 검사 통과 (Markdown {len(md_files)}개)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
