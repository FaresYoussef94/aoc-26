from aoc_cli.parsing import extract_question_markdown, extract_sample_input

PUZZLE_PAGE_HTML = """<!DOCTYPE html>
<html lang="en-us">
<head><title>Day 1 - Advent of Code 2026</title></head>
<body>
<header><h1 class="title-global"><a href="/">Advent of Code</a></h1></header>
<main>
<article class="day-desc"><h2>--- Day 1: Secret Entrance ---</h2><p>The Elves have a <em>dial</em> with numbers &amp; arrows.</p>
<p>For example:</p>
<pre><code>L68
R&lt;30
<em>R48</em>
</code></pre>
<p>Rules:</p>
<ul>
<li>Turn <code>L</code> means left.</li>
<li>Count the <code><em>zeros</em></code>.</li>
</ul>
<p>What is the password?</p>
</article>
<p>Your puzzle answer was <code>1234</code>.</p>
<article class="day-desc"><h2 id="part2">--- Part Two ---</h2><p>Now count <em>every</em> click.</p>
<pre><code>part two sample</code></pre>
</article>
</main>
</body>
</html>
"""


def test_extract_sample_input_takes_first_code_block_unescaped_without_tags() -> None:
    sample_text = extract_sample_input(PUZZLE_PAGE_HTML)
    assert sample_text == "L68\nR<30\nR48\n"


def test_extract_sample_input_returns_none_without_code_block() -> None:
    page_html = '<article class="day-desc"><h2>--- Day 2 ---</h2><p>No sample.</p></article>'
    sample_text = extract_sample_input(page_html)
    assert sample_text is None


def test_extract_question_markdown_converts_both_articles() -> None:
    question_markdown = extract_question_markdown(PUZZLE_PAGE_HTML)
    expected_markdown = """## --- Day 1: Secret Entrance ---

The Elves have a **dial** with numbers & arrows.

For example:

```
L68
R<30
R48
```

Rules:

- Turn `L` means left.
- Count the `zeros`.

What is the password?

## --- Part Two ---

Now count **every** click.

```
part two sample
```
"""
    assert question_markdown == expected_markdown


def test_extract_question_markdown_ignores_text_outside_articles() -> None:
    question_markdown = extract_question_markdown(PUZZLE_PAGE_HTML)
    assert "Your puzzle answer" not in question_markdown
    assert "Advent of Code" not in question_markdown
