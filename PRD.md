# PRD — K-POP Wiki MCP 서버

## 1. Why (왜 만들었나)

- AI 에이전트(예: Claude)가 K-POP 관련 정보를 **검색·조회**하고, 필요할 때 위키 문서를
  직접 **생성·갱신**할 수 있는 MCP(Model Context Protocol) 서버가 필요했다.
- 위키 데이터는 마크다운 파일(`wiki/*.md`)로 관리되어, 사람이 직접 읽고 수정하기도 쉽고
  에이전트가 구조화된 Tool을 통해 다루기도 쉽다.
- 동시에 사람이 결과를 직접 눈으로 확인하고 페이지를 추가할 수 있는 웹 UI(`app.py`,
  Gradio)를 함께 제공하여, 에이전트의 작업 결과를 즉시 검증할 수 있도록 한다.

## 2. What (기능 스펙)

`server.py`는 FastMCP 인스턴스(`mcp = FastMCP("K-POP Wiki", ...)`)에 다음 5개 Tool을
등록한다. 모든 경로는 `WIKI_DIR = <프로젝트 루트>/wiki` 기준이다.

### 2.1 wiki_search(query: str) -> list[dict]

- **설명**: `wiki/` 폴더 전체에서 키워드로 마크다운 파일을 검색한다.
- **입력**
  - `query` (str): 검색 키워드
- **동작**
  - `wiki/` 하위의 모든 `*.md` 파일(정렬됨)을 순회한다.
  - `query.lower()`가 파일 본문(소문자) 또는 파일명(`path.stem`, 소문자)에 포함되면
    결과에 추가한다.
- **출력**: `list[dict]`, 각 항목은
  - `page_id` (str): `wiki/` 기준 상대경로(확장자 제외, `/` 구분자)
  - `title` (str): 본문 첫 번째 비어있지 않은 줄에서 `#`과 공백을 제거한 값
    (없으면 `page_id`)
  - `snippet` (str): 본문 앞 300자, 줄바꿈을 공백으로 치환한 미리보기

### 2.2 wiki_get(page_id: str) -> str

- **설명**: `page_id`에 해당하는 마크다운 파일 내용을 반환한다. (예: `'artists/flare-u'`)
- **입력**
  - `page_id` (str): 확장자를 제외한 상대 경로
- **동작**: `WIKI_DIR / f"{page_id}.md"` 파일을 읽는다.
- **출력**
  - 파일이 존재하면 전체 텍스트(str)
  - 존재하지 않으면 `"페이지를 찾을 수 없습니다: {page_id}"`

### 2.3 wiki_create(title: str, content: str, category: str = "general") -> str

- **설명**: `wiki/` 폴더에 새 마크다운 파일을 생성한다.
- **입력**
  - `title` (str): 문서 제목
  - `content` (str): 문서 본문
  - `category` (str, 기본값 `"general"`): 저장할 하위 디렉토리명
- **동작**
  1. `title`을 소문자화하고 공백을 `-`로 치환
  2. `[^\w가-힣-]` 패턴에 해당하지 않는 문자(영문/숫자/밑줄/한글/하이픈만 허용)만 남기고
     양끝 `-`를 제거하여 slug 생성 (결과가 비면 `"page"`)
  3. `WIKI_DIR / category` 디렉토리를 생성(이미 있으면 무시)
  4. `WIKI_DIR / category / f"{slug}.md"` 파일이 이미 존재하면 생성하지 않음
  5. 존재하지 않으면 `f"# {title}\n\n{content}\n"` 형식으로 파일 작성
- **출력**
  - 이미 존재: `"이미 존재하는 페이지입니다: {category}/{slug}"`
  - 생성 성공: `"페이지 생성 완료: {category}/{slug}"`

### 2.4 wiki_update(page_id: str, section: str, content: str) -> str

- **설명**: 기존 마크다운 파일 끝에 새 섹션(`## section`)을 추가한다.
- **입력**
  - `page_id` (str): 수정할 페이지의 page_id
  - `section` (str): 추가할 섹션 제목 (`## ` 뒤에 붙는 텍스트)
  - `content` (str): 섹션 본문
- **동작**
  1. `WIKI_DIR / f"{page_id}.md"` 존재 여부 확인
  2. 존재하면 기존 내용 끝의 공백을 제거(`rstrip()`)하고
     `f"\n\n## {section}\n\n{content}\n"`을 덧붙여 다시 씀
- **출력**
  - 파일 없음: `"페이지를 찾을 수 없습니다: {page_id}"`
  - 성공: `"섹션 추가 완료: [{page_id}] ## {section}"`

### 2.5 wiki_list(category: str = "") -> list[dict]

- **설명**: `wiki/` 폴더의 파일 목록을 반환한다. `category` 미지정 시 전체 반환.
- **입력**
  - `category` (str, 기본값 `""`): 조회할 하위 디렉토리명 (빈 문자열이면 `wiki/` 전체)
- **동작**
  - `base = WIKI_DIR / category` (또는 `category`가 빈 문자열이면 `WIKI_DIR`)
  - `base`가 존재하지 않으면 빈 리스트 반환
  - `base.rglob("*.md")`를 정렬하여 순회
- **출력**: `list[dict]`, 각 항목은
  - `page_id` (str): `wiki/` 기준 상대경로(확장자 제외)
  - `title` (str): `_extract_title`로 추출한 제목
  - `category` (str): `wiki/` 바로 아래 디렉토리명 (최상위 파일은 `"root"`)

## 3. How (기술 스택, 디렉토리 구조, 동작 흐름)

### 3.1 기술 스택

- **언어**: Python
- **MCP 서버 프레임워크**: [`fastmcp`](https://github.com/jlowin/fastmcp) — `FastMCP`
  인스턴스에 `@mcp.tool()`로 함수를 등록
- **웹 UI**: `gradio` — `Blocks` 레이아웃 기반
- **데이터 저장소**: `wiki/` 폴더 내 마크다운(`.md`) 파일 (별도 DB 없음)
- **표준 라이브러리**: `re`(slug 생성), `pathlib`(파일 탐색/입출력)

### 3.2 디렉토리 구조

```
kpop-wiki-mcp/
├── server.py              # MCP 서버 — 5개 wiki_* Tool 정의
├── app.py                 # Gradio 웹 UI (server.py의 함수를 직접 import)
├── requirements.txt       # fastmcp, gradio
└── wiki/
    ├── index.md           # 위키 인덱스 (전체 페이지 내비게이션)
    ├── artists/
    │   ├── flare-u.md     # FLARE U 아티스트 정보
    │   └── nct-haechan.md # NCT 해찬 아티스트 정보
    └── glossary/
        └── kpop-terms.md  # K-POP 용어 사전
```

### 3.3 동작 흐름

1. **MCP 서버 실행** (`python server.py`)
   - `mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)`로 기동
   - MCP 클라이언트(Claude 등 에이전트)가 `wiki_search` / `wiki_get` / `wiki_create` /
     `wiki_update` / `wiki_list` 5개 Tool을 호출하여 `wiki/` 폴더의 마크다운 파일을
     조회·생성·수정한다.
2. **웹 UI 실행** (`python app.py`)
   - `from server import wiki_list, wiki_get, wiki_search, wiki_create`로 함수를 직접
     import (별도 MCP 클라이언트 불필요)
   - Gradio `Blocks` UI(`127.0.0.1:7860`)에서:
     - 좌측: 카테고리 필터 + 페이지 목록(`wiki_list`), 검색창 + 검색 결과(`wiki_search`)
     - 우측: 선택한 페이지 본문 렌더링(`wiki_get`), "새 페이지 추가" 폼(`wiki_create`)
3. **데이터 공유**
   - 서버와 UI 모두 동일한 `WIKI_DIR`(`wiki/`)를 바라보므로, 한쪽에서 생성/수정한 페이지는
     다른 쪽에서도 즉시 동일하게 반영된다.

## 4. Acceptance Criteria

- [ ] `python server.py` 실행 시 FastMCP 서버가 `127.0.0.1:8000`에서 `streamable-http`
      transport로 정상 기동되고, 5개 Tool(`wiki_search`, `wiki_get`, `wiki_create`,
      `wiki_update`, `wiki_list`)이 MCP 클라이언트에 노출된다.
- [ ] `wiki_search("해찬")` 호출 시 결과 목록에 `page_id="artists/nct-haechan"`이
      포함된다.
- [ ] `wiki_get("artists/flare-u")` 호출 시 `wiki/artists/flare-u.md` 파일의 전체
      내용이 그대로 반환된다.
- [ ] `wiki_get("not-exist")` 호출 시 `"페이지를 찾을 수 없습니다: not-exist"`가
      반환된다.
- [ ] `wiki_create("새 그룹", "내용", "artists")`를 동일한 제목으로 두 번 호출하면,
      두 번째 호출은 `"이미 존재하는 페이지입니다: ..."`를 반환하며 기존 파일을
      덮어쓰지 않는다.
- [ ] `wiki_update("glossary/kpop-terms", "예판", "...")` 호출 시 기존 본문이
      그대로 보존되고, 파일 끝에 `## 예판` 섹션이 추가된다.
- [ ] `wiki_list()` 호출 시 `wiki/` 하위 모든 `.md` 파일이 `page_id`, `title`,
      `category`를 포함한 목록으로 반환되며, `wiki_list("artists")` 호출 시
      `artists/` 하위 파일만 반환된다.
- [ ] `python app.py` 실행 시 `127.0.0.1:7860`에서 Gradio UI가 기동되며, 페이지
      목록 조회 → 페이지 선택 → 본문 표시 → 검색 → 새 페이지 생성 흐름이 모두
      정상 동작한다.

## 5. 에이전트 권한 정의

| 동작 | 허용 Tool | 권한 범위 |
|---|---|---|
| 읽기 (Read) | `wiki_search`, `wiki_get`, `wiki_list` | `wiki/` 내 모든 마크다운 문서를 제한 없이 검색·조회·목록화 가능 |
| 생성 (Create) | `wiki_create` | 새 문서만 생성 가능. 동일 slug(`category/slug.md`)가 이미 존재하면 거부되어 **기존 문서를 덮어쓸 수 없음** |
| 수정 (Update) | `wiki_update` | 기존 문서의 **끝에 새 `## 섹션`을 추가(append)** 하는 것만 허용. 기존 본문의 삭제·치환은 불가 |
| 삭제 (Delete) | 제공되지 않음 | 어떤 Tool로도 문서를 삭제할 수 없음 — 위키 데이터 영구 손실 방지 |
| 파일 접근 범위 | 전체 Tool 공통 | 모든 경로는 `WIKI_DIR`(`<프로젝트 루트>/wiki`) 기준 상대 경로로만 계산되어, 위키 폴더 바깥의 파일 시스템에는 접근하지 않음 |

> 정리: 에이전트는 위키 내용을 **자유롭게 읽고, 새 문서를 추가하고, 기존 문서에
> 섹션을 덧붙일 수 있지만, 기존 문서를 덮어쓰거나 삭제할 수는 없다.** 이는
> 에이전트의 실수나 오작동으로 인한 데이터 손실을 방지하기 위한 설계 결정이다.
