---
name: debug-and-verify-locally
description: 버그, 에러 응답, 예상과 다른 동작을 디버깅할 때 사용한다. 추측으로 고치지 않고 서버를 직접 띄워 curl과 로그로 증거를 모은 뒤 수정하고 다시 띄워 확인한다.
---

# Debug and Verify Locally

핵심: **추측 금지 → 직접 실행해 증거 수집 → 가설 하나 검증 → 수정 → 다시 실행해 확인.**

## 순서

1. **증상을 좁힌다.** 응답 코드, 리다이렉트, 화면, 입력, 환경 중 무엇인지 확인한다. 모호하면 코드를 먼저 훑어 후보를 좁힌 뒤 한 줄로 묻는다.
2. **최근 변경을 본다.** 관련 파일(controller, security config, exception handler, `application-*.yml`)을 읽고 `git log --oneline -20 -- <path>`로 최근 커밋을 확인한다. 버그는 보통 마지막에 손댄 곳에 있다.
3. **서버를 띄운다.** `./gradlew bootRun`을 백그라운드로 실행하고 `Started ObritApplication`, `APPLICATION FAILED`, `BUILD FAILED` 중 하나가 나올 때까지 기다린다. 8080이 사용 중이면 사용자에게 끄도록 요청한다. 사용자가 띄운 서버를 임의로 종료하지 않는다.
4. **curl로 실제 응답을 본다.**
   ```bash
   curl -s -i http://localhost:8080/<path> -H 'X-User-Id: 1' | head -20
   curl -s -o /dev/null -w '%{http_code} %{num_redirects} %{url_effective}\n' -L --max-redirs 5 http://localhost:8080/<path>
   JAR=$(mktemp); curl -s -c "$JAR" -b "$JAR" ...   # 폼 로그인처럼 세션이 필요할 때
   ```
   HTML에서 CSRF 토큰을 뽑을 때는 `grep -oE`보다 python3 정규식이 안정적이다.
5. **가설을 한 줄로 쓰고 그것만 검증한다.** "X가 Y를 일으킨다, 왜냐하면 Z." 한 번에 한 곳만 고친다. 빗나가면 새 가설로 돌아간다.
6. **고친 뒤 다시 띄운다.** 같은 curl 시나리오로 응답을 확인하고 서버 로그에 새 stack trace가 없는지 본다. 빌드 통과는 동작 확인이 아니다. 버그 수정이면 실패하는 테스트를 먼저 추가한다.
7. **검증한 사실로 보고한다.** "고쳤습니다" 대신 "`/admin` → 302 → `/login` → 200 확인"처럼 쓴다. 디버깅 중 발견한 별개 문제는 별도 이슈로 분리한다.

## 이 저장소에서 먼저 볼 곳

- 로컬 기본 프로파일은 `dev`(H2 in-memory + `data.sql`)다. 시드 사용자는 `X-User-Id: 1`이다.
- 시큐리티 체인은 두 개다. `AdminSecurityConfig`의 `adminSecurityFilterChain`(`@Order(1)`, `/admin/**`, `/login`, `/logout`)과 `apiSecurityFilterChain`(`@Order(2)`). 인증 문제는 `securityMatcher`와 `@Order`부터 본다.
- 예외 응답은 `global/exception/GlobalExceptionHandler.kt`가 만든다. 마지막 catch-all(`handleGenericException`)이 원인을 가릴 수 있으니 로그의 원래 예외를 확인한다.
- 운영 문제는 로컬에서 재현해서 본다. 운영 DB는 읽기 조회만 하고 설정은 바꾸지 않는다.

## 자주 하는 실수

| 실수 | 대안 |
|---|---|
| 에러 로그가 없으니 해결됐다고 판단 | 응답 코드와 body를 직접 확인 |
| 가설 없이 옵션 A·B를 번갈아 적용 | 결정적 증거를 확보한 뒤 한 가지만 적용 |
| 사용자 환경에서만 재현 안 됨 | `./gradlew clean bootRun`으로 캐시된 빌드 배제 |
| 과거 설정을 그대로 믿음 | `git log -- <file>`로 도입 맥락 확인 |
