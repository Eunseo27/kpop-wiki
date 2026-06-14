# TASK.md

## Status: done

## Goal
`raw/` 폴더에 입력된 Agentic Coding Basics source를 읽고, LLM Wiki 형식의 Markdown 페이지로 변환하여 `wiki/` 폴더에 통합한다.

## Done when
- [x] `raw/` 폴더의 source 파일이 모두 처리된다
- [x] 각 source에 대응하는 `wiki/*.md` 페이지가 생성된다
- [x] `wiki/index.md`에 모든 페이지 링크가 등록된다
- [x] 처리된 raw 파일에 `processed_` 접두어가 붙는다
- [x] `journal.md`에 처리 기록이 남는다

## Constraints (부정 가드)
- wiki 내용을 raw source 없이 창작하지 않는다
- 한 반복(iteration)에서 하나의 raw 파일만 처리한다
- `journal.md`는 수정하지 않고 append만 한다

## Log
- [2026-05-29 15:00] 초기 Repository 구조 생성 완료 — 성공
- [2026-05-30 00:00] PDF 9개 (1~9) 일괄 처리 — 신규 6페이지 생성, 기존 3페이지 업데이트 — 성공
