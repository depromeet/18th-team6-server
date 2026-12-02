# 하네스 구조

하네스는 AI 코딩 에이전트가 이 저장소에서 규칙을 지키며 작업하도록 돕는 설정과 검사의 묶음이다. **Agent = Model + Harness.**

- **Feedforward (가이드)**: 작업 전에 방향을 알려준다. 지침, 문서, 스킬
- **Feedback (검사)**: 작업 후에 위반을 잡는다. ktlint, ArchUnit, docs 검사, 훅, CI

지침은 에이전트에게 부탁하는 것이고, 검사·훅·권한·CI는 지키지 않으면 막는 것이다. 중요한 규칙일수록 기계 검사로 옮긴다.

## 한눈에 보기

```
FEEDFORWARD (가이드)
  AGENTS.md ───────────── 공통 원본 지침 (Codex가 읽음)
  CLAUDE.md ───────────── @AGENTS.md + Claude 전용 몇 줄
  docs/index.md ───────── 문서 지도. 모든 docs는 여기서 도달 가능해야 함
  .agents/skills/ ─────── 스킬 원본 (Codex가 읽음)
  .claude/skills/ ─────── .agents/skills 심링크 (Claude Code가 읽음)

FEEDBACK (검사)
  ktlint ──────────────── Kotlin 스타일 (.editorconfig)
  ArchUnit ────────────── 레이어 의존성·네이밍 (src/test/**/architecture)
  checkDocs ───────────── 문서 링크·지도·스킬 심링크 (scripts/harness/check_docs.py)
  AI 훅 ───────────────── .agents/hooks/ (Claude Code·Codex 공용)
  AI 권한 ─────────────── .claude/settings.json
  git hook ────────────── .githooks/ (pre-commit, pre-push)
  CI ──────────────────── .github/workflows/harness.yml
```

## 지침과 스킬

- `AGENTS.md`가 원본이다. Codex는 이 파일을 직접 읽고, Claude Code는 `CLAUDE.md`의 `@AGENTS.md`로 같은 내용을 읽는다. 두 도구용 지침을 따로 관리하지 않는다.
- `AGENTS.md`는 100줄 이하의 지도로 유지한다(checkDocs가 검사). 모든 작업에 필요한 절차와 검사가 잡지 못하는 규칙만 두고, 세부 내용은 `docs/`에 둔 뒤 링크한다. ArchUnit·ktlint가 강제하는 규칙은 다시 적지 않는다.
- 스킬 원본은 `.agents/skills/<name>/SKILL.md`다. `.claude/skills/<name>`은 `../../.agents/skills/<name>` 심링크다.
- 스킬 description은 1~2문장으로 쓴다. 두 도구 모두 모든 스킬의 description을 컨텍스트에 올리므로 길면 다른 스킬이 밀려난다.
- 개인 스킬(학습 노트 등)은 저장소가 아니라 `~/.agents/skills`, `~/.claude/skills`에 둔다.

## 검사

`./gradlew harness`가 `check`를 실행하고, `check`는 아래를 모두 포함한다.

| 검사 | 무엇을 잡나 | 위치 |
|---|---|---|
| `ktlintCheck` | 스타일, 와일드카드 import, 줄 길이 | `.editorconfig` |
| `test` (ArchUnit 포함) | 레이어 의존성 방향, 네이밍 접미사, 기능 테스트 | `LayerDependencyTest`, `NamingConventionTest`, `ArchRuleFixtureTest` |
| `checkDocs` | 깨진 링크·앵커, 지도에서 빠진 문서, 스킬 심링크, AGENTS.md 길이 | `scripts/harness/check_docs.py` |

`checkDocs`는 git이 추적하는 Markdown만 본다. 새 문서는 `git add` 후에 검사된다.

## AI 훅

스크립트는 `.agents/hooks/`에 하나만 두고 Claude Code(`.claude/settings.json`)와 Codex(`.codex/hooks.json`)가 같이 쓴다.

| 이벤트 | 스크립트 | 동작 |
|---|---|---|
| SessionStart | `session_start.py` | `.githooks`가 로컬에 설치되지 않았으면 에이전트에게 알린다. 직접 설치하지 않는다 |
| PreToolUse | `guard.py` | 비밀 파일(`.env`, `infra/monitoring/secrets/`, `~/secrets/obrit` 등) 접근과 force push를 거부한다 |
| Stop | `stop_ktlint_format.py` | Kotlin 파일이 바뀌었으면 `ktlintFormat`을 한 번 돌린다. 자동 수정이 안 되면 에이전트에게 한 번 돌려보낸다 |

`guard.py`는 샌드박스가 아니라 실수 방지용이다. 명령에 경로가 드러난 경우만 잡는다.

Codex는 신뢰된 프로젝트의 `.codex/hooks.json`만 읽고, 처음 실행할 때 훅마다 신뢰 여부를 묻는다. 훅 내용이 바뀌면 다시 묻는다.

## AI 권한 (Claude Code)

`.claude/settings.json`에 팀 공용 권한을 둔다. 개인 허용 목록은 `.claude/settings.local.json`(git 제외)에 둔다.

- allow: `./gradlew`, `git status/diff/log`
- ask: `ssh`(운영 서버), `git push`, `gh pr create/merge`
- deny: force push, 비밀 파일 읽기

Codex는 신뢰된 프로젝트의 기본값(`workspace-write` 샌드박스, 필요 시 승인 요청)을 그대로 쓴다. 샌드박스 안에서는 네트워크가 막혀 운영 서버 접속에 승인이 필요하다.

## git hook과 CI

- `.githooks/pre-commit`: `ktlintCheck`. 실패하면 커밋 차단
- `.githooks/pre-push`: `./gradlew harness`. 실패하면 푸시 차단
- 설치: 클론 후 `./gradlew installGitHooks` 1회. git hook은 자동 설치되지 않으므로 SessionStart 훅이 미설치를 알린다
- `.github/workflows/harness.yml`: main 대상 PR과 main 푸시에서 `./gradlew build`. 로컬 hook을 건너뛰어도 여기서 잡힌다

```
코딩 ─ Stop 훅: ktlintFormat
  ↓
git commit ─ pre-commit: ktlintCheck
  ↓
git push ─ pre-push: harness (ktlint + ArchUnit + 테스트 + docs)
  ↓
PR ─ CI: ./gradlew build  /  review 스킬  /  사람이 Approve
```

## 하네스 바꾸기

무엇을 바꿀 때 어디를 함께 고칠지는 `harness-update` 스킬([.agents/skills/harness-update/SKILL.md](../../.agents/skills/harness-update/SKILL.md))에 정리되어 있다.

## 참고 자료

- [Anthropic - Harness Design for Long-Running Apps](https://www.anthropic.com/engineering/harness-design-long-running-apps)
- [Martin Fowler - Harness Engineering for Coding Agents](https://martinfowler.com/articles/exploring-gen-ai/harness-engineering.html)
- [OpenAI - Harness Engineering](https://openai.com/index/harness-engineering/)
