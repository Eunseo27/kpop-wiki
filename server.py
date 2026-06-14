import re
from pathlib import Path
from fastmcp import FastMCP

WIKI_DIR = Path(__file__).parent / "wiki"

mcp = FastMCP(
    "K-POP Wiki",
    instructions="K-POP 아티스트, 앨범, 용어 정보를 담은 위키 서버입니다.",
)


def _page_id_to_path(page_id: str) -> Path:
    return WIKI_DIR / f"{page_id}.md"


def _extract_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped.lstrip("# ").strip()
    return fallback


@mcp.tool()
def wiki_search(query: str) -> list[dict]:
    """wiki/ 폴더 전체에서 키워드로 마크다운 파일을 검색합니다."""
    results = []
    q = query.lower()
    for path in sorted(WIKI_DIR.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if q in text.lower() or q in path.stem.lower():
            page_id = path.relative_to(WIKI_DIR).with_suffix("").as_posix()
            title = _extract_title(text, page_id)
            snippet = text[:300].replace("\n", " ")
            results.append({"page_id": page_id, "title": title, "snippet": snippet})
    return results


@mcp.tool()
def wiki_get(page_id: str) -> str:
    """page_id에 해당하는 마크다운 파일 내용을 반환합니다. (예: 'artists/flare-u')"""
    path = _page_id_to_path(page_id)
    if not path.exists():
        return f"페이지를 찾을 수 없습니다: {page_id}"
    return path.read_text(encoding="utf-8")


@mcp.tool()
def wiki_create(title: str, content: str, category: str = "general") -> str:
    """wiki/ 폴더에 새 마크다운 파일을 생성합니다."""
    slug = re.sub(r"\s+", "-", title.lower())
    slug = re.sub(r"[^\w가-힣-]", "", slug).strip("-") or "page"
    target_dir = WIKI_DIR / category
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / f"{slug}.md"
    if path.exists():
        return f"이미 존재하는 페이지입니다: {category}/{slug}"
    path.write_text(f"# {title}\n\n{content}\n", encoding="utf-8")
    return f"페이지 생성 완료: {category}/{slug}"


@mcp.tool()
def wiki_update(page_id: str, section: str, content: str) -> str:
    """기존 마크다운 파일 끝에 새 섹션(## section)을 추가합니다."""
    path = _page_id_to_path(page_id)
    if not path.exists():
        return f"페이지를 찾을 수 없습니다: {page_id}"
    existing = path.read_text(encoding="utf-8")
    path.write_text(existing.rstrip() + f"\n\n## {section}\n\n{content}\n", encoding="utf-8")
    return f"섹션 추가 완료: [{page_id}] ## {section}"


@mcp.tool()
def wiki_list(category: str = "") -> list[dict]:
    """wiki/ 폴더의 파일 목록을 반환합니다. category 미지정 시 전체 반환."""
    base = WIKI_DIR / category if category else WIKI_DIR
    if not base.exists():
        return []
    results = []
    for path in sorted(base.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        page_id = path.relative_to(WIKI_DIR).with_suffix("").as_posix()
        title = _extract_title(text, page_id)
        parts = path.relative_to(WIKI_DIR).parts
        cat = parts[0] if len(parts) > 1 else "root"
        results.append({"page_id": page_id, "title": title, "category": cat})
    return results


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)
