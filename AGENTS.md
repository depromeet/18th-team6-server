# 저장소 작업 안내

> 이 파일에는 모든 작업에 공통인 흐름과 검사가 잡지 못하는 규칙만 둔다. 아키텍처·컨벤션·반복 작업은 `docs/`와 스킬에서 관리하고, 여기서는 위치만 알려준다. 꼭 지켜야 하는 규칙은 지침보다 검사로 강제한다.

## AI 도구와 공유 스킬

이 파일은 Codex와 Claude Code의 공통 작업 지침이다. 루트 `CLAUDE.md`는 `@AGENTS.md`로 이 내용을 가져오며 작업 규칙을 따로 복사하지 않는다.

스킬 원본은 `.agents/skills/<name>/SKILL.md`이고 `.claude/skills/<name>`은 그 심링크다. 훅·권한·검사가 어떻게 맞물리는지는 [하네스 구조](docs/architecture/harness.md)에 있다.

## 프로젝트

Obrit은 소모품 교체 주기를 관리하고 알림을 보내는 앱이고, 이 저장소는 그 백엔드다. Spring Boot·Kotlin 기반이며 도메인별 패키지 안에 controller/service/dto/entity/repository 레이어를 둔다.

## 문서 위치

- [docs/index.md](docs/index.md): 문서 지도. 알고 싶은 내용별로 먼저 읽을 문서가 표로 정리되어 있다
- `docs/architecture/`: 현재 구조와 책임 경계. 레이어 규칙은 [아키텍처 맵](docs/architecture/MAP.md)에 있다
- `docs/conventions/`: 코드 작성 규칙과 기능 구현 순서
- `docs/features/{이슈번호}-{주제}/`: 기능별 설계와 작업 문서. 설계에 적혔다고 구현됐다고 단정하지 않는다
- `docs/decisions/`: 근거가 확인된 설계 결정(ADR)

## 작업 절차

### 구현 전

1. `docs/index.md`의 표에서 작업 주제에 맞는 문서를 찾아 읽는다. 이슈 기반 작업이면 `docs/features/`의 해당 설계도 읽는다.
2. 설계 문서와 실제 코드를 대조한다. 문서에 적혔다고 구현됐다고 판단하지 않는다.
3. 단순하지 않은 변경은 현재 구조, 바꿀 점, 영향 범위, 유지할 기존 동작을 먼저 정리한다.

### 구현 중

4. 기존 구조를 우선 쓰고 요구사항을 만족하는 최소 변경부터 한다. 패턴과 추상화는 실제 문제가 보일 때만 도입한다.
5. 버그 수정은 실패하는 테스트를 먼저 추가한다.
6. 기존 설계와 충돌하는 구조를 임의로 만들지 않는다. 정해지지 않은 설계가 필요하면 추측해서 구현하지 말고 먼저 묻는다.

### 구현 후

7. `./gradlew harness`를 통과시킨다.
8. 동작이나 구조가 바뀌면 관련 문서를 같이 고친다. 상세 문서만 고쳤다고 문서 작업이 끝난 것은 아니다. 새 세션은 `docs/index.md`에서 출발하므로, 새 문서는 제목뿐 아니라 무엇을 확인하는 문서인지와 함께 index에 등록하고 기존 설명이 지금 코드와 맞는지 확인한다.
9. 바꾼 코드, 실행한 검증, 바꾼 문서, 남은 문제·미확정 사항을 보고한다.

## 문서 연결과 이름

- `docs/architecture/`는 현재 구현, `docs/features/`는 기능 설계와 작업 계획, `docs/decisions/`는 결정 근거를 기록한다. 구현 여부는 코드로 확인한다.
- 기능 문서는 `docs/features/{이슈번호}-{주제}/`에 두고 개요는 `00-design.md`, 세부 작업은 `01-*.md`부터 쓴다. 이슈 번호를 모르면 임의로 만들지 않는다.
- ADR은 `docs/decisions/{번호}-{주제}.md`로 쓴다.

## 검사가 잡지 못하는 규칙

레이어 의존성·네이밍은 ArchUnit, 스타일은 ktlint, 문서 링크·지도는 checkDocs가 잡는다. 아래는 검사가 없으므로 직접 지킨다.

- Controller 문서(KDoc, `@Operation`·`@Parameter`·`@Schema`)와 DTO 필드 설명은 **한국어**로 쓴다.
- 스키마 변경은 Flyway 마이그레이션(`src/main/resources/db/migration/`)으로 한다.
- `src/main/resources/data.sql`은 로컬 H2 시드다. 엔티티의 테이블·컬럼과 **반드시 일치**해야 하므로 스키마를 바꾸는 PR에서 같이 고친다. DML만 두고 FK 순서(`users` → `icons` → `category_groups` → `categories`)를 따른다.
- 로컬 Swagger 호출은 `X-User-Id: 1`(시드 사용자), 프리셋 카테고리 ID `100`, `200`, `300`을 쓴다.

## 운영 안전

- 운영 서버와 DB는 읽기 조회만 한다. 운영 설정·데이터를 바꾸지 않는다.
- 실제 사용자에게 알림이 가는 코드를 운영 자격증명으로 실행하지 않는다.
- 비밀값(`.env`, `infra/monitoring/secrets/`, 서비스 계정 키)은 읽거나 커밋하지 않는다. 예시는 `*.example` 파일에 둔다.

## 빌드와 테스트

```bash
./gradlew installGitHooks  # 로컬 git hook 설치 (클론 후 1회)
./gradlew test             # 테스트
./gradlew ktlintFormat     # 스타일 자동 수정
./gradlew harness          # 전체 검증: ktlint + ArchUnit + 테스트 + docs 검사
```

pre-push hook과 CI도 `harness`와 같은 검사를 돌린다.

## Git

- 브랜치: `{작업자이름}/{목적}/{이슈번호}-{작업내용}`, 커밋: `{목적}({범위}): {내용}`. 목적과 예시는 [코딩 컨벤션](docs/conventions/CONVENTIONS.md#브랜치-컨벤션)에 있다.
- force push와 main 직접 푸시는 하지 않는다. PR로 머지하고 Approve는 사람이 한다.
