# Obrit 문서 지도

에이전트와 사람이 문서를 찾는 시작점이다. 문서를 추가·이동하면 여기에 한 줄 추가한다. 빠진 문서가 있으면 `./gradlew checkDocs`가 실패한다.

이력은 여기에 쓰지 않는다. 이력은 git과 PR에 남긴다.

## 아키텍처

- [아키텍처 맵](architecture/MAP.md): 패키지 구조, 요청 흐름, 레이어 책임, 의존성 방향
- [하네스 구조](architecture/harness.md): 지침·스킬·검사·훅·권한·CI가 어떻게 맞물리는지

## 컨벤션

- [코딩 컨벤션](conventions/CONVENTIONS.md): 레이어별 작성 규칙, 네이밍, 테스트, 브랜치·커밋
- [기능 구현 순서](conventions/EXECUTION_PLAN.md): Entity → Controller → 테스트 순서와 설계 문서 위치

## 설계 결정 (ADR)

- [001 DDD 기반 레이어드 아키텍처](decisions/001-layered-architecture.md)
- [002 ArchUnit으로 아키텍처 규칙 강제](decisions/002-archunit-enforcement.md)

## 기능 문서

기능별 설계는 `features/{이슈번호}-{주제}/`에 둔다. `00-design.md`가 개요이고 `01-*.md`부터 세부 작업이다.

- #179 사용자 저니 지표 수집: [spec](features/179-user-journey/spec.md)
- #196 라즈베리파이 이전: [설계](features/196-raspberry-pi-migration/00-design.md), [01 Compose·MySQL](features/196-raspberry-pi-migration/01-compose-mysql.md), [02 CI/CD·모니터링](features/196-raspberry-pi-migration/02-ci-cd.md)
- #198 PRD v2.1 정합화: [설계](features/198-prd-v2.1-alignment/00-design.md), [01 소모품 등록·편집](features/198-prd-v2.1-alignment/01-item-registration.md), [02 카테고리](features/198-prd-v2.1-alignment/02-category-group.md), [03 알림 설정](features/198-prd-v2.1-alignment/03-notification-settings.md), [04 알림 일정](features/198-prd-v2.1-alignment/04-notification-schedule.md), [05 사용자별 발송 시각](features/198-prd-v2.1-alignment/05-user-dispatch-time.md)

## API 변경 메모

- [알림함 API 변경](notification-inbox-api.md): 클라이언트에 공유한 알림함 API 변경 사항
