import gradio as gr
from server import wiki_list, wiki_get, wiki_search, wiki_create


def load_page_list(category: str = ""):
    pages = wiki_list(category.strip())
    choices = [(p["title"], p["page_id"]) for p in pages]
    return gr.Radio(choices=choices, value=None)


def on_page_select(page_id: str):
    return wiki_get(page_id) if page_id else ""


def on_search(query: str):
    if not query.strip():
        return gr.Radio(choices=[])
    results = wiki_search(query.strip())
    choices = [(r["title"], r["page_id"]) for r in results]
    return gr.Radio(choices=choices, value=None)


def on_create(title: str, content: str, category: str):
    if not title.strip():
        return "제목을 입력해주세요."
    msg = wiki_create(title.strip(), content.strip(), category.strip() or "general")
    return msg


with gr.Blocks(title="K-POP Wiki", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# K-POP Wiki")

    with gr.Row():
        # ── 왼쪽 패널 ──────────────────────────────────────────
        with gr.Column(scale=1, min_width=260):
            gr.Markdown("### 페이지 목록")
            category_filter = gr.Textbox(
                label="카테고리 필터",
                placeholder="artists / glossary / ... (비우면 전체)",
            )
            page_radio = gr.Radio(label="페이지", choices=[], interactive=True)
            refresh_btn = gr.Button("새로고침", variant="secondary")

            gr.Markdown("### 검색")
            search_input = gr.Textbox(label="검색어", placeholder="키워드 입력...")
            search_btn = gr.Button("검색", variant="primary")
            search_radio = gr.Radio(label="검색 결과", choices=[], interactive=True)

        # ── 오른쪽 패널 ─────────────────────────────────────────
        with gr.Column(scale=2):
            page_content = gr.Markdown(value="← 왼쪽에서 페이지를 선택하세요.")

            with gr.Accordion("새 페이지 추가", open=False):
                new_title = gr.Textbox(label="제목")
                new_category = gr.Textbox(
                    label="카테고리", placeholder="artists / glossary / ..."
                )
                new_content = gr.Textbox(label="내용 (마크다운)", lines=8)
                create_btn = gr.Button("생성", variant="primary")
                create_status = gr.Textbox(label="결과", interactive=False)

    # ── 이벤트 연결 ─────────────────────────────────────────────
    refresh_btn.click(load_page_list, inputs=[category_filter], outputs=[page_radio])
    page_radio.change(on_page_select, inputs=[page_radio], outputs=[page_content])

    search_btn.click(on_search, inputs=[search_input], outputs=[search_radio])
    search_input.submit(on_search, inputs=[search_input], outputs=[search_radio])
    search_radio.change(on_page_select, inputs=[search_radio], outputs=[page_content])

    create_btn.click(
        on_create,
        inputs=[new_title, new_content, new_category],
        outputs=[create_status],
    )

    # 앱 시작 시 전체 목록 로드
    demo.load(lambda: load_page_list(""), outputs=[page_radio])

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860)
