---
name: harness-update
description: 하네스(AGENTS.md, 스킬, ADR, ktlint, ArchUnit, git hook, AI 훅·권한, CI)를 추가하거나 고칠 때 사용한다. 관련 문서와 검사를 함께 맞추고 ./gradlew harness로 확인한다.
---

# Harness Update

구조 설명은 `docs/architecture/harness.md`에 있다. 먼저 읽는다.

## 무엇을 바꿀 때 어디를 함께 고치나

| 변경 | 고칠 곳 | 함께 맞출 곳 |
|---|---|---|
| 에이전트 지침 | `AGENTS.md` | `CLAUDE.md`에는 Claude 전용 내용만 |
| 스킬 추가·수정 | `.agents/skills/<name>/SKILL.md` | `.claude/skills/<name>` 심링크, description 1~2문장 |
| 아키텍처 규칙 | `src/test/kotlin/**/architecture/*.kt` | `docs/architecture/MAP.md` |
| 코딩 컨벤션 | `docs/conventions/CONVENTIONS.md` | AGENTS.md 요약, 필요하면 `.editorconfig` |
| 설계 결정 | `docs/decisions/{번호}-{주제}.md` (마지막 번호 + 1) | 관련 규칙 문서 |
| git hook | `.githooks/*` | `docs/architecture/harness.md` |
| AI 훅·권한 | `.agents/hooks/*`, `.claude/settings.json`, `.codex/` | `docs/architecture/harness.md` |
| CI | `.github/workflows/*.yml` | `docs/architecture/harness.md` |
| 문서 추가·이동 | `docs/**` | `docs/index.md` |

스킬 심링크는 `ln -s ../../.agents/skills/<name> .claude/skills/<name>`으로 만든다. 스킬 description은 1~2문장으로 쓴다. Codex는 모든 스킬 description을 컨텍스트에 올리므로 길면 잘린다.

## 원칙

- 규칙은 가능하면 문서보다 검사(ArchUnit, ktlint, docs 검사, 훅)로 강제한다.
- AGENTS.md는 100줄 이하로 유지한다. ArchUnit·ktlint가 강제하는 규칙은 적지 않고, 세부 내용은 docs로 옮기고 링크한다.
- 지침과 지도에는 이력을 쓰지 않는다. 이력은 git과 PR에 남긴다.

## 검증

```bash
./gradlew harness   # ktlint + ArchUnit + 테스트 + docs 검사
```

통과하면 바꾼 내용을 사용자에게 짧게 보고한다.
