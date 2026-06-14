# K-POP Wiki — 도메인 정의서 (domain.md)

## 1. K-POP을 지식 도메인으로 선정한 이유

1. **지속적으로 갱신되는 정보 구조**
   K-POP은 신인 그룹의 데뷔, 컴백, 멤버 활동 등 정보가 끊임없이 새로 생성·누적되는 도메인이다.
   "검색 → 조회 → 생성 → 갱신"을 반복하는 위키형 지식 베이스의 운영 사이클을 검증하기에 적합하다.

2. **정형 데이터와 비정형 데이터의 혼재**
   그룹명, 소속사, 데뷔일, 멤버 구성, 디스코그래피 등 표(table) 형태의 정형 정보와,
   특징·주요 활동 같은 비정형 서술형 텍스트가 함께 존재하여 마크다운 기반 위키 문서 구조를
   그대로 활용하기 좋다.

3. **도메인 특화 용어 체계**
   컴백, 직캠, 총공, 입덕/탈덕, 팬덤명 등 K-POP 고유 용어는 일반적인 사전으로는 맥락을 파악하기
   어렵다. 이를 위한 "용어 사전(glossary)" 카테고리를 독립적으로 두는 것이 자연스럽다.

4. **에이전트 활용 시나리오와의 적합성**
   AI 에이전트가 최신 아티스트 정보를 조사하여 위키 문서를 작성·보강하는 "지식 관리 에이전트"
   시나리오를 시연하기 좋은 소재이다. 실제로 2026년 5월에 데뷔한 신인 그룹(FLARE U)의 정보를
   다루어, 최신성·확장성이 요구되는 도메인임을 보여준다.

## 2. 커버하는 지식 범주

| 카테고리 | 디렉토리 | 설명 |
|---|---|---|
| 아티스트 정보 | `wiki/artists/` | 그룹/멤버의 기본 정보, 소속사, 데뷔일, 멤버 구성, 디스코그래피, 주요 활동, 팬덤명 |
| 용어 사전 | `wiki/glossary/` | 컴백, 직캠, 팬덤, 뮤직뱅크 등 K-POP 활동에서 자주 쓰이는 용어 정리 |
| 인덱스 | `wiki/index.md` | 전체 위키 페이지 내비게이션 및 페이지 추가/수정 방법 안내 |

## 3. 초기 wiki 페이지 목록 (실제 생성된 파일 기준)

| page_id | 파일 경로 | 내용 |
|---|---|---|
| `index` | `wiki/index.md` | 위키 인덱스 — 아티스트/용어 사전 목록 및 페이지 추가 방법 안내 |
| `artists/flare-u` | `wiki/artists/flare-u.md` | FLARE U(플레어 유) — FNC엔터테인먼트, 2026년 5월 13일 데뷔, 멤버(최립우·강우진), 1st 미니앨범 *YOUTH ERROR* |
| `artists/nct-haechan` | `wiki/artists/nct-haechan.md` | NCT 해찬(Haechan) — SM엔터테인먼트, 본명 이동혁, NCT/NCT 127/SuperM 소속, 팬덤 NCTzen |
| `glossary/kpop-terms` | `wiki/glossary/kpop-terms.md` | K-POP 용어 사전 — 컴백, 직캠, 팬덤, 뮤직뱅크, 입덕/탈덕/최애/총공/컨셉/팬싸 등 |

## 4. MCP Tool이 제공하는 기능 5가지

`server.py`에서 `@mcp.tool()`로 등록된 5개 도구는 다음과 같다.

1. **wiki_search(query)** — `wiki/` 전체를 대상으로 파일명 또는 본문 내용에 키워드가 포함된
   마크다운 문서를 검색하여 `page_id`, `title`, `snippet`을 반환한다.
2. **wiki_get(page_id)** — 지정한 `page_id`(예: `artists/flare-u`)에 해당하는 마크다운 문서의
   전체 내용을 반환한다.
3. **wiki_create(title, content, category)** — 제목(title)으로부터 slug를 생성해
   `wiki/{category}/{slug}.md` 파일을 새로 생성한다. 동일한 페이지가 이미 존재하면 생성을
   거부한다.
4. **wiki_update(page_id, section, content)** — 기존 문서의 끝에 새로운
   `## {section}` 섹션을 추가(append)한다. 기존 내용은 보존된다.
5. **wiki_list(category)** — 지정한 category(미지정 시 전체)의 모든 마크다운 문서를
   `page_id`, `title`, `category` 형태의 목록으로 반환한다.
