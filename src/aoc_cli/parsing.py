"""Turn an Advent of Code puzzle page into markdown text and a sample input."""

from html.parser import HTMLParser

PUZZLE_ARTICLE_CLASS = "day-desc"


def collapse_whitespace(text: str) -> str:
    words = text.split()
    return " ".join(words)


class PuzzleArticleParser(HTMLParser):
    """Collects markdown blocks and raw <pre> texts from every day-desc article.

    Entities are unescaped by HTMLParser itself (convert_charrefs=True).
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.markdown_blocks: list[str] = []
        # (article number starting at 1, text of the <pre> block with tags stripped)
        self.preformatted_blocks: list[tuple[int, str]] = []
        self.article_count = 0
        self.inside_article = False
        self.inside_preformatted = False
        self.inside_inline_code = False
        self.pending_text_parts: list[str] = []
        self.pending_list_items: list[str] = []

    def take_pending_text(self) -> str:
        joined_text = "".join(self.pending_text_parts)
        self.pending_text_parts = []
        return joined_text

    def emit_block(self, prefix: str = "") -> None:
        pending_text = self.take_pending_text()
        block_text = collapse_whitespace(pending_text)
        if block_text:
            self.markdown_blocks.append(prefix + block_text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "article":
            attribute_map = dict(attrs)
            class_value = attribute_map.get("class") or ""
            class_names = class_value.split()
            if PUZZLE_ARTICLE_CLASS in class_names:
                self.inside_article = True
                self.article_count += 1
            return
        if not self.inside_article:
            return

        if tag == "pre":
            self.emit_block()
            self.inside_preformatted = True
        elif self.inside_preformatted:
            # Formatting inside a code block is dropped; only its text is kept.
            return
        elif tag in ("h2", "p", "li"):
            self.emit_block()
        elif tag == "code":
            self.inside_inline_code = True
            self.pending_text_parts.append("`")
        elif tag == "em" and not self.inside_inline_code:
            self.pending_text_parts.append("**")

    def handle_endtag(self, tag: str) -> None:
        if not self.inside_article:
            return

        if tag == "article":
            self.emit_block()
            self.inside_article = False
        elif tag == "pre":
            preformatted_text = self.take_pending_text()
            self.preformatted_blocks.append((self.article_count, preformatted_text))
            fence_body = preformatted_text.rstrip("\n")
            self.markdown_blocks.append(f"```\n{fence_body}\n```")
            self.inside_preformatted = False
        elif self.inside_preformatted:
            return
        elif tag == "h2":
            self.emit_block(prefix="## ")
        elif tag == "p":
            self.emit_block()
        elif tag == "li":
            pending_text = self.take_pending_text()
            item_text = collapse_whitespace(pending_text)
            if item_text:
                self.pending_list_items.append(f"- {item_text}")
        elif tag in ("ul", "ol"):
            self.emit_block()
            if self.pending_list_items:
                list_block = "\n".join(self.pending_list_items)
                self.markdown_blocks.append(list_block)
            self.pending_list_items = []
        elif tag == "code":
            self.pending_text_parts.append("`")
            self.inside_inline_code = False
        elif tag == "em" and not self.inside_inline_code:
            self.pending_text_parts.append("**")

    def handle_data(self, data: str) -> None:
        if self.inside_article:
            self.pending_text_parts.append(data)


def parse_puzzle_page(page_html: str) -> PuzzleArticleParser:
    parser = PuzzleArticleParser()
    parser.feed(page_html)
    parser.close()
    return parser


def extract_question_markdown(page_html: str) -> str:
    """Markdown for every day-desc article (part 2 appears once part 1 is solved)."""
    parser = parse_puzzle_page(page_html)
    markdown_text = "\n\n".join(parser.markdown_blocks)
    return markdown_text + "\n"


def extract_sample_input(page_html: str) -> str | None:
    """The first <pre><code> block of the first article, or None if there is none."""
    parser = parse_puzzle_page(page_html)
    for article_number, preformatted_text in parser.preformatted_blocks:
        if article_number == 1:
            return preformatted_text
    return None
