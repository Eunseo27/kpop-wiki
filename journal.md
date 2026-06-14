# journal.md

## [과제 1] LLM Wiki Repository

> ⚠️ 이 파일은 append only입니다. 기존 내용을 수정하거나 삭제하지 마세요.

---

- [2026-05-29 15:00] Repository 초기 구조 생성 (AGENTS.md, TASK.md, specs/, wiki/, raw/, scripts/) — 성공
- [2026-05-29 15:01] specs/wiki-scheme.md 작성 완료 — 성공
- [2026-05-29 15:02] wiki/index.md 초기 페이지 생성 완료 — 성공
- [2026-05-29 15:03] scripts/ingest.md Skill 파일 작성 완료 — 성공
- [2026-05-29 15:10] raw/week10-harness.md → wiki/harness-engineering.md — 완료
- [2026-05-29 15:11] raw/week11-mcp.md → wiki/mcp.md — 완료
- [2026-05-29 15:12] raw/week12-automation.md → wiki/automation-loop-hook.md, wiki/llm-wiki-pattern.md — 완료
- [2026-05-30 00:00] raw/1. Vibe coding and Agent coding.pdf → wiki/vibe-coding-agentic-coding.md — 완료
- [2026-05-30 00:01] raw/2. SDLC pipeline in Vibe coding.pdf → wiki/sdlc-pipeline.md — 완료
- [2026-05-30 00:02] raw/3. Agents subprocess calling.pdf → wiki/subprocess-cli.md — 완료
- [2026-05-30 00:03] raw/4. Plan_mode Sequential and Parallel agents.pdf → wiki/plan-mode-pipeline.md — 완료
- [2026-05-30 00:04] raw/5. Agent Specifications.pdf → wiki/agent-specification.md — 완료
- [2026-05-30 00:05] raw/6. Agent pool and Orchestrator.pdf → wiki/agent-pool-orchestrator.md — 완료
- [2026-05-30 00:06] raw/7. Harness and Skills.pdf → wiki/harness-engineering.md (업데이트: Ralph Loop, Skill, OpenAI Goal 추가) — 완료
- [2026-05-30 00:07] raw/8. Model Context Protocol.pdf → wiki/mcp.md (업데이트: AgentMEMO 실습, MCP 설계 원칙 추가) — 완료
- [2026-05-30 00:08] raw/9. Loop and Hooks.pdf → wiki/automation-loop-hook.md (업데이트: Hook 이벤트 확장, 설정 방법 추가) — 완료

## [과제 2] K-POP Wiki MCP Server

K-POP Wiki MCP 프로젝트를 진행하며 에이전트와 주고받은 주요 의사결정 기록이다.
도메인 선정 → 시각화 방식 결정 → Tool 설계 → wiki 페이지 구성 → 구현 완료 순서로 정리한다.

---

### Round 1. 도메인 선정

**논의 내용**
- MCP 서버 실습용으로 다룰 지식 도메인을 정해야 했다. 후보로 영화/도서/요리 레시피/K-POP 등이
  거론되었다.
- K-POP은 (1) 정보가 지속적으로 갱신되는 도메인이고, (2) 그룹·멤버·디스코그래피처럼 표 형태의
  정형 정보와 설명형 비정형 정보가 함께 필요하며, (3) 팬덤 용어 같은 도메인 특화 사전이
  필요하다는 점에서 위키형 지식 베이스를 시연하기에 적합하다고 판단했다.

**결정 사항**
- 지식 도메인을 **K-POP**으로 확정한다.
- 위키는 "아티스트 정보"와 "용어 사전" 두 축으로 시작하고, 추후 카테고리(앨범, 이벤트 등)를
  자유롭게 추가할 수 있는 구조로 둔다.

---

### Round 2. 시각화 방식 결정

**논의 내용**
- 위키 내용을 사람이 직접 확인/검색/추가할 수 있는 화면이 필요했다. CLI 출력, Streamlit,
  Gradio 등을 비교했다.
- Gradio의 `Blocks` 레이아웃은 좌측에 목록/검색, 우측에 본문 뷰어를 두는 2단 구성을 적은
  코드로 구현할 수 있고, 마크다운 렌더링(`gr.Markdown`)을 그대로 활용할 수 있다는 점에서
  채택했다.
- MCP 서버(`server.py`)와 별도 프로세스로 띄우되, 데모 단계에서는 별도의 MCP 클라이언트를
  구성하지 않고 `app.py`가 `server.py`의 도구 함수를 **직접 import**해서 호출하는 방식으로
  단순화했다. (동일한 `wiki/` 디렉터리를 바라보므로 결과는 MCP 경유 호출과 동일하다.)

**결정 사항**
- 시각화 도구는 **Gradio**로 결정한다.
- 화면 구성: 좌측 컬럼(페이지 목록 + 카테고리 필터 + 검색), 우측 컬럼(마크다운 뷰어 +
  "새 페이지 추가" 아코디언 폼).
- `app.py`는 `server.py`의 함수를 직접 import하여 사용하며, 포트는 `7860`을 사용한다.

---

### Round 3. Tool 설계

**논의 내용**
- 에이전트가 위키를 다루기 위해 필요한 최소 동작을 "조회 / 검색 / 생성 / 수정 / 목록"
  다섯 가지로 정리했다.
- 수정(update) 동작은 기존 문서를 통째로 덮어쓰는 대신, 안전성을 위해 **새 섹션을 끝에
  추가(append)하는 방식**으로 제한하기로 했다. 이렇게 하면 에이전트의 실수로 기존 정보가
  삭제되는 위험을 줄일 수 있다.
- 생성(create) 동작에서는 제목으로부터 자동으로 slug(파일명)를 만들고, 동일 slug 파일이
  이미 있으면 덮어쓰지 않고 거부하도록 했다 — 역시 기존 데이터 보호 목적.
- 검색(search)은 별도의 인덱싱 없이 `wiki/` 폴더를 매번 재귀 탐색(`rglob("*.md")`)하며
  파일명과 본문을 단순 문자열 매칭하는 방식으로 충분하다고 판단했다. (위키 규모가 작아
  성능 문제가 없음)

**결정 사항**
- 5개 Tool을 다음과 같이 확정한다.
  1. `wiki_search(query)` — 키워드 검색 (파일명 + 본문)
  2. `wiki_get(page_id)` — 단일 페이지 조회
  3. `wiki_create(title, content, category="general")` — 신규 페이지 생성 (중복 시 거부)
  4. `wiki_update(page_id, section, content)` — 기존 페이지에 `## section` 추가
  5. `wiki_list(category="")` — 페이지 목록 조회 (카테고리 필터 가능)
- 삭제(delete) 기능은 제공하지 않는다 — 에이전트가 위키 데이터를 영구적으로 잃을 수 있는
  동작은 의도적으로 제외.

---

### Round 4. wiki 페이지 구성

**논의 내용**
- 빈 위키로 시작하면 Tool 동작을 시연하기 어려워, 초기 시드 데이터로 카테고리별 예시 문서를
  최소 1~2개씩 준비하기로 했다.
- 아티스트 카테고리(`artists/`)에는 최근 화제가 된 사례를 다루기로 하고, 2026년 5월에
  데뷔한 신인 그룹 **FLARE U**와, 데뷔 시점이 오래되어 디스코그래피·소속 그룹 변천사 같은
  "누적형 정보"가 풍부한 **NCT 해찬**을 선정했다 — 신규 생성형 문서와 누적형 문서의 두 가지
  성격을 모두 보여줄 수 있기 때문이다.
- 용어 사전(`glossary/`)은 컴백/직캠/팬덤/뮤직뱅크 등 자주 쓰이는 핵심 용어와, 입덕·탈덕·
  최애·총공 같은 팬 커뮤니티 표현을 표로 정리해 한 문서(`kpop-terms.md`)에 모았다.
- `index.md`는 전체 위키의 진입점 역할로, 카테고리별 페이지 목록 표와 `wiki_create`/
  `wiki_update` 사용법 안내를 포함시켰다.

**결정 사항**
- 초기 wiki 구조를 다음 4개 파일로 확정한다.
  - `wiki/index.md`
  - `wiki/artists/flare-u.md`
  - `wiki/artists/nct-haechan.md`
  - `wiki/glossary/kpop-terms.md`
- 각 아티스트 문서는 "기본 정보 / 멤버(또는 소속 그룹) / 디스코그래피(또는 주요 활동) /
  팬덤·관련 정보" 순서의 공통 구조를 따른다.

---

### Round 5. 구현 완료

**논의 내용**
- `server.py`에 FastMCP 기반 서버를 구성하고, 5개 Tool을 `@mcp.tool()` 데코레이터로
  등록했다. transport는 `streamable-http`, host `127.0.0.1`, port `8000`으로 설정했다.
- `app.py`는 Gradio `Blocks`로 UI를 구성하고, `server.py`에서 `wiki_list`, `wiki_get`,
  `wiki_search`, `wiki_create` 4개 함수를 import하여 화면 동작(목록 갱신, 페이지 선택,
  검색, 새 페이지 생성)에 연결했다.
- `requirements.txt`에 `fastmcp`, `gradio` 의존성을 명시했다.
- 시드 위키 문서 4개(`index.md`, `artists/flare-u.md`, `artists/nct-haechan.md`,
  `glossary/kpop-terms.md`)를 작성하여 `wiki/` 폴더에 배치했다.

**결정 사항 / 완료 상태**
- MCP 서버(`server.py`)와 Gradio UI(`app.py`)가 각각 독립적으로 실행 가능하며, 동일한
  `wiki/` 디렉터리를 공유 데이터 소스로 사용한다.
- 실행 순서: `pip install -r requirements.txt` → `python server.py` →
  `python app.py` 로 확정한다.
- 추가 페이지/카테고리는 `wiki_create`(에이전트) 또는 Gradio "새 페이지 추가" 폼(사람)을
  통해 계속 누적할 수 있는 구조로 마무리한다.
