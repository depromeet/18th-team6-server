# Obrit Server - Agent Guide

이 파일은 Codex, Claude Code 등 모든 코딩 에이전트가 공통으로 읽는 원본 지침이다. 세부 문서는 [docs/index.md](docs/index.md)에서 찾는다.

## 프로젝트

- 소모품 교체 주기를 관리하고 알림을 보내는 Obrit 앱의 백엔드
- 스택: Spring Boot 4.0.5, Kotlin 2.2.21, Java 17, Gradle, MySQL(운영) / H2(로컬), Flyway
- 패키지: `depromeet.hotsix.obrit`

## 아키텍처 (DDD 패키지 구조)

도메인별로 패키지를 묶고, 각 도메인 안에 레이어를 둔다. 상세: [docs/architecture/MAP.md](docs/architecture/MAP.md)

```
depromeet.hotsix.obrit/
  {도메인}/      # 예: user, item
    controller/  # @RestController
    service/     # @Service, 비즈니스 로직
    dto/         # 요청/응답 DTO
    entity/      # JPA 엔티티 / 도메인 모델
    repository/  # 데이터 접근
  global/        # config, exception, common
```

### 의존성 규칙 (ArchUnit으로 강제)

- `controller` → 같은 도메인의 `controller`, `service`, `dto` + 다른 도메인의 `service` + `global`
- `service` → 같은 도메인의 `service`, `entity`, `repository`, `dto` + 다른 도메인의 `service`, 다른 도메인 entity의 enum/value object + `global`
- `entity` → 다른 도메인의 `entity`만 참조. 다른 레이어 의존 금지
- `dto` → JPA Entity와 식별자를 가진 도메인 객체를 참조하지 않는다. enum/value object는 가능. 변환은 `service`에서 한다
- `controller`는 다른 도메인의 `controller`를 호출하지 않는다

enum/value object는 Kotlin `enum class`와 `value class`만 뜻한다. 일반 `data class`는 포함하지 않는다.

## 코딩 컨벤션

상세: [docs/conventions/CONVENTIONS.md](docs/conventions/CONVENTIONS.md)

- `val` 우선, 불변 컬렉션 선호
- Controller는 DTO만 반환한다. Entity를 직접 노출하지 않는다
- 네이밍: `*Controller`, `*Service`, `*Repository`, `*Entity` 접미사
- Controller 문서(KDoc, `@Operation`·`@Parameter`·`@Schema`)와 DTO 필드 설명은 **한국어**로 쓴다
- 디자인 패턴과 추상화는 실제 문제가 보일 때만 도입한다
- 버그 수정은 실패하는 테스트를 먼저 추가한다

## 스키마와 시드 데이터

- 스키마 변경은 Flyway 마이그레이션(`src/main/resources/db/migration/V{n}__*.sql`)으로 한다
- `src/main/resources/data.sql`은 로컬 H2용 시드다. 엔티티의 테이블·컬럼과 **반드시 일치**해야 하므로 스키마를 바꾸는 PR에서 함께 고친다
- `data.sql`에는 DML(`INSERT`)만 둔다. 순서는 FK를 따른다: `users` → `icons` → `category_groups` → `categories`
- 로컬 Swagger 호출: `X-User-Id: 1`(시드 사용자), 프리셋 카테고리 ID `100`, `200`, `300`

## 빌드와 검증

```bash
./gradlew installGitHooks  # 로컬 git hook 설치 (클론 후 1회)
./gradlew test             # 테스트
./gradlew ktlintFormat     # 스타일 자동 수정
./gradlew harness          # 전체 검증: ktlint + ArchUnit + 테스트 + docs 검사
```

- 커밋 전에 `./gradlew harness`를 통과시킨다. pre-push hook과 CI도 같은 검사를 돌린다
- 문서를 추가·이동하면 [docs/index.md](docs/index.md)에 한 줄 추가한다. 빠지면 docs 검사가 실패한다

## Git

- 브랜치: `{작업자이름}/{목적}/{이슈번호}-{작업내용}` (예: `ziweek/feat/0001-add-schema`)
- 커밋: `{목적}({범위}): {내용}` 또는 `{목적}: {내용}` (예: `feat(user): 회원가입 API 추가`)
- 목적: `feat`, `fix`, `refactor`, `chore`, `docs`, `test`, `style`
- force push와 main 직접 푸시는 하지 않는다. PR로 머지한다

## 운영 안전

- 운영 서버와 DB는 읽기 조회만 한다. 운영 설정·데이터를 바꾸지 않는다
- 실제 사용자에게 알림을 보내는 코드를 로컬에서 운영 자격증명으로 실행하지 않는다
- 비밀값(`.env`, `infra/monitoring/secrets/`, 서비스 계정 키)은 읽거나 커밋하지 않는다. 예시는 `*.example` 파일에 둔다

## 스킬

원본은 `.agents/skills/<name>/SKILL.md`이고 `.claude/skills/<name>`은 심링크다.

| 스킬 | 언제 |
|---|---|
| `dev-plan` | 기능 설계 문서 작성 → Task 분해 → 순차 진행 |
| `review` | 머지 전 변경 리뷰 (Approve는 사람이 한다) |
| `debug-and-verify-locally` | 버그·에러를 서버를 띄워 증거로 디버깅 |
| `organize-domain-model` | enum/value class 위치, 상태 판단 책임, 읽기 모델 소유 |
| `fill-github-template` | PR·이슈 본문 작성 |
| `harness-update` | 하네스(지침, 스킬, ArchUnit, hook, CI) 수정 |
| `docs-sync-audit` | 문서 링크·지도 검사 실패 수정, 코드와 문서 불일치 점검 |

하네스 구조: [docs/architecture/harness.md](docs/architecture/harness.md)
