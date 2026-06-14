# Skill: Ingest Raw Source into Wiki

이 Skill은 `raw/` 폴더의 source 파일을 읽고 `wiki/` 폴더의 Markdown 페이지로 변환하는 절차를 정의한다.

---

## 사용 시점

- `raw/` 폴더에 새로운 파일이 추가되었을 때
- 사용자가 "이 파일을 wiki에 추가해줘"라고 요청했을 때

---

## 절차

### Step 1. Raw Source 확인

```
raw/ 폴더에서 파일명에 `processed_` 접두어가 없는 파일을 찾는다.
```

### Step 2. Source 읽기 및 분석

파일을 읽고 아래 항목을 파악한다:

- **주제 (Topic)**: 이 파일이 무엇에 관한 것인가?
- **핵심 개념**: 정의해야 할 용어나 개념은 무엇인가?
- **구조/흐름**: 단계, 절차, 구조가 있는가?
- **예시**: 코드, 명령어, 사용 사례가 있는가?
- **관련 주제**: 이미 wiki에 있는 다른 페이지와 연결할 수 있는가?

### Step 3. Wiki 페이지 작성

`specs/wiki-scheme.md`의 템플릿에 따라 Markdown 파일을 작성한다.

파일명 규칙:
- 소문자 + 하이픈
- 예: `harness-engineering.md`, `mcp.md`

저장 위치: `wiki/<topic>.md`

### Step 4. index.md 업데이트

`wiki/index.md`를 열고 적절한 카테고리 섹션에 새 페이지 링크를 추가한다:

```markdown
- [페이지 제목](./파일명.md) — 한 줄 설명
```

또한 **Raw Source 현황** 테이블도 업데이트한다.

### Step 5. 완료 처리

처리된 raw 파일의 이름을 변경한다:
```
raw/원본파일명.md → raw/processed_원본파일명.md
```

### Step 6. Journal 기록

`journal.md`에 한 줄 append한다:
```
- [YYYY-MM-DD HH:MM] raw/<파일명> → wiki/<생성된페이지>.md — 완료
```

### Step 7. TASK.md 업데이트

해당 항목을 체크 표시한다:
```markdown
- [x] raw/<파일명> 처리 완료
```

---

## 주의사항

- raw source에 없는 내용을 창작하여 추가하지 않는다
- 하나의 반복에서 하나의 raw 파일만 처리한다
- 처리 중 오류가 발생하면 journal.md에 기록하고 사용자에게 보고한다

---

## 검증 체크리스트

처리 완료 후 아래를 확인한다:

- [ ] `wiki/<topic>.md` 파일이 생성되었는가?
- [ ] `wiki/index.md`에 링크가 추가되었는가?
- [ ] raw 파일에 `processed_` 접두어가 붙었는가?
- [ ] `journal.md`에 기록이 추가되었는가?
- [ ] `TASK.md` 항목이 체크되었는가?
