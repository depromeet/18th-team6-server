---
name: docs-sync-audit
description: 문서를 추가·이동했거나 docs 검사(checkDocs)가 실패했을 때 사용한다. 깨진 링크, 지도에서 빠진 문서, 스킬 심링크를 고치고 코드와 문서가 어긋난 곳을 찾는다.
---

# Docs Sync Audit

## 1. 기계 검사

```bash
python3 scripts/harness/check_docs.py   # 또는 ./gradlew checkDocs
```

검사 항목:
- git이 추적하는 Markdown의 로컬 링크와 `#앵커`가 실제로 있는가
- `docs/` 아래 모든 Markdown이 `AGENTS.md` → `docs/index.md` 링크로 도달 가능한가
- `.agents/skills/*`마다 `.claude/skills/<name>` 심링크가 있고 같은 곳을 가리키는가
- `AGENTS.md`가 100줄 이하인가

실패 메시지의 파일과 링크를 고치고 다시 실행한다. 새 문서는 `docs/index.md`의 알맞은 섹션에 한 줄로 추가한다.

## 2. 사람이 봐야 하는 불일치

기계 검사는 링크만 본다. 내용이 어긋났는지는 직접 확인한다.

- `docs/architecture/MAP.md`의 의존성 규칙 ↔ `src/test/kotlin/**/architecture/ArchitectureRules.kt`
- `AGENTS.md`의 명령어·경로 ↔ `build.gradle.kts`, `.githooks/`, `.github/workflows/`
- `docs/features/*`의 API·스키마 설명 ↔ 실제 Controller·Entity·마이그레이션
- 지운 클래스나 설정을 아직 언급하는 문서 (`git grep <이름> -- docs`)

발견한 불일치는 이번 작업 범위면 고치고, 아니면 목록으로 보고한다.
