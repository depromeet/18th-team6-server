---
name: dev-plan
description: 새 기능을 구현하기 전에 설계 문서를 쓰고 Task로 나눠 순서대로 진행할 때 사용한다. 문서는 docs/features/{이슈번호}-{주제}/에 두고 진행 상태를 갱신한다.
---

# Dev Plan

## 1. 설계 문서 작성

이슈 번호와 주제로 `docs/features/{이슈번호}-{주제}/00-design.md`를 만든다. 이슈 번호를 모르면 사용자에게 묻는다. 기능이 크면 `01-*.md`, `02-*.md`로 나눈다.

```markdown
# {기능명}

상태: 🟡 진행중

## 배경
{왜 필요한가. 사용자 문제나 이슈 링크}

## 설계
- 도메인: {도메인명}
- 엔티티·마이그레이션: {변경 사항. 스키마가 바뀌면 data.sql도 함께}
- API: {메서드 경로 — 설명}
- 다른 도메인 의존: {있으면}

## Tasks
- [ ] Entity·마이그레이션
- [ ] Repository
- [ ] DTO
- [ ] Service
- [ ] Controller
- [ ] 테스트
- [ ] ./gradlew harness 통과
```

Task는 기능에 맞게 바꾼다. 구현 순서와 레이어별 기준은 `docs/conventions/EXECUTION_PLAN.md`를 따른다.

## 2. 순서대로 진행

- Task를 위에서부터 하나씩 끝내고 문서의 체크박스를 갱신한다.
- 설계가 바뀌면 코드보다 문서를 먼저 고친다.
- 새 문서는 `docs/index.md`에 한 줄로 추가한다.

## 3. 마무리

`./gradlew harness`가 통과하면 상태를 `🟢 완료`로 바꾼다. 실패하면 원인을 고치고 다시 실행한다.
