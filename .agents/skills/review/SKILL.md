---
name: review
description: 브랜치나 워크스페이스 변경을 머지 전에 리뷰할 때 사용한다. Obrit 레이어 규칙, API 계약, 트랜잭션, 테스트, data.sql 동기화를 보고 필수·권장·후속으로 나눠 보고한다. Approve는 사람이 한다.
---

# Review

정확성과 머지 위험을 스타일보다 먼저 본다. diff에 보이는 문제를 해결하지 않는 추상화는 요구하지 않는다.

## 1. 범위 파악

```bash
git diff --stat main...HEAD    # 브랜치 리뷰
git diff --stat HEAD           # 커밋 전 워크스페이스 리뷰 (staged + unstaged)
git status --short             # untracked 파일 확인
```

PR 의도를 한 줄로 정리한 뒤 파일별 diff를 읽는다. 규칙 원문은 `docs/architecture/MAP.md`, `docs/conventions/CONVENTIONS.md`에 있다.

## 2. 체크리스트

**아키텍처 (ArchUnit이 못 잡는 것 위주)**
- Controller가 Entity를 반환하거나 Repository를 직접 쓰지 않는가
- DTO ↔ Entity 변환이 Service에 있는가. DTO가 Entity를 참조하지 않는가
- 도메인 enum·value class와 상태 판단 위치는 `organize-domain-model` 스킬 기준을 따르는가

**API 계약**
- HTTP 메서드, 상태 코드, nullable 필드가 의도적인가
- 기존 응답 필드가 바뀌면 클라이언트(Android/iOS) 영향이 PR에 적혀 있는가
- Swagger `@Operation`·`@Schema` 설명이 한국어인가

**데이터와 트랜잭션**
- 여러 단계 쓰기가 한 트랜잭션 안에 있는가. 외부 API(Gemini, FCM 등) 호출이 트랜잭션 안에 묶이지 않았는가
- N+1, 큰 목록 조회의 페이징 누락이 없는가
- 엔티티 스키마가 바뀌면 Flyway 마이그레이션과 `src/main/resources/data.sql`이 같이 바뀌었는가

**예외와 보안**
- 예상 실패(없음, 검증 실패, 충돌)가 커스텀 예외와 맞는 상태 코드로 나가는가
- 인증·인가 누락, 비밀값·개인정보 로그 노출이 없는가

**테스트**
- 버그 수정에 재현 테스트가 있는가
- 새 Service 분기와 Controller 계약이 테스트되는가

## 3. 보고 형식

```
요약: 의도 / 위험도 / 머지 판단

필수 (머지 전 수정): 데이터 손실, 보안, 런타임 오류, API 깨짐, 트랜잭션 누락
- 파일:라인 — 문제 — 영향 — 수정 제안

권장: N+1, 중요한 테스트 누락, 예외 매핑 불명확, 중복 로직
후속: 네이밍, 가독성 등 다음 PR로 미뤄도 되는 것
빠진 테스트: 케이스 — 왜 필요한지
```

문제가 없으면 없다고 짧게 쓴다. 확인하지 못한 부분은 확인하지 못했다고 쓴다.
