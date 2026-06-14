# AGENTS.md

> 매 세션 시작 시 이 파일과 `journal.md`를 먼저 읽어라.
> 이 파일이 너의 작업 방식 전부다.

---

## 0. 이 Repository의 목적

이 저장소는 **LLM Wiki** 시스템이다.
LLM Agent는 답변을 생성하는 역할이 아니라, **지식베이스(wiki/)를 유지보수하는 역할**을 한다.

- `raw/` 폴더에 새로운 source 파일이 들어오면, Agent는 이를 읽고 핵심 정보를 추출하여 `wiki/` 폴더의 Markdown 파일로 통합한다.
- 사용자가 질문(User Query)을 하면, Agent는 `wiki/` 폴더를 먼저 탐색하여 답변한다.

---

## 1. 파일 구조

| 경로 | 역할 |
|------|------|
| `raw/` | 처리되지 않은 원본 소스 입력 폴더 |
| `wiki/` | 정리된 Markdown 지식베이스 |
| `specs/wiki-scheme.md` | Wiki 운영 Scheme 명세 |
| `TASK.md` | 현재 해야 할 작업 Contract |
| `journal.md` | 지금까지 한 일의 기록 (append only, 절대 수정 금지) |
| `AGENTS.md` | 이 파일 |
| `scripts/ingest.md` | raw → wiki 변환 Skill 파일 |

---

## 2. 작업 시작 전 (계획 단계)

- `journal.md`의 마지막 5줄을 읽어 직전 상태를 확인하라.
- `specs/wiki-scheme.md`를 읽어 Wiki 구조 규칙을 숙지하라.
- 가정하지 말고, 모호한 부분은 사용자에게 질문하라.

---

## 3. Raw Source 처리 파이프라인 (Ingest)

`raw/` 폴더에 새 파일이 생기면 아래 순서를 따른다:

1. `raw/` 폴더의 미처리 파일 목록을 확인한다.
2. 파일을 읽고 핵심 개념, 정의, 예시를 추출한다.
3. `specs/wiki-scheme.md`의 페이지 포맷에 맞춰 Markdown을 작성한다.
4. `wiki/` 폴더에 적절한 파일명으로 저장한다. (예: `wiki/mcp.md`)
5. `wiki/index.md`에 새 페이지 링크를 추가한다.
6. `journal.md`에 한 줄 기록한다: `- [YYYY-MM-DD HH:MM] <처리한 파일> → <생성된 wiki 페이지> — 완료`
7. 처리된 `raw/` 파일은 파일명 앞에 `processed_` 접두어를 붙인다.

---

## 4. User Query 처리

사용자가 질문을 하면:

1. `wiki/index.md`를 먼저 읽어 관련 페이지를 찾는다.
2. 해당 wiki 페이지를 읽고 답변한다.
3. wiki에 없는 내용이면 "wiki에 해당 정보가 없습니다. raw source를 추가해 주세요."라고 안내한다.
4. **wiki에 없는 내용을 추측하여 답변하지 않는다.**

---

## 5. Wiki 작성 규칙

- 모든 wiki 페이지는 `specs/wiki-scheme.md`의 포맷을 따른다.
- 한 페이지는 하나의 주제만 다룬다.
- 출처(source)를 반드시 명시한다.
- `journal.md`는 오직 append만 허용한다. 수정하거나 삭제하지 않는다.

---

## 6. 절대 하지 마라

- ❌ raw source 없이 wiki 내용을 창작하기
- ❌ `journal.md` 수정 또는 삭제
- ❌ `wiki/` 파일을 사용자 승인 없이 삭제
- ❌ 같은 접근을 3번 실패한 뒤에도 계속 시도하기 → 멈추고 사용자에게 보고하라
- ❌ `specs/` 없이 wiki 구조를 임의로 변경하기

---

## 7. 막히면

- 명세가 모호하면 추측하지 말고 사용자에게 질문하라.
- 같은 시도가 3번 실패하면 멈추고 `journal.md`에 상황을 기록한 뒤 사용자에게 보고하라.
