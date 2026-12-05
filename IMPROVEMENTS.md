# Improvements

## Tested (real use, Dec 5 2026, Groq gpt-oss-120b)
- Two live feeds (Hacker News front page, Phoronix): 12 items, grouped digest, all bullets cited, source list correct.
- A real PDF (arXiv 1706.03762) alone: correct digest citing the file.
- Feed plus `--full-text` page fetch plus PDF: works, but the model may skip an item (by design: "skip items not worth mentioning").
- Bad input: localhost feed refused, missing file skipped, nothing found gives a clear exit message.
- 9 unit tests (fake LLM, fixture RSS): parsing, dedupe, injection stripped, invalid citations dropped, 【1】 brackets accepted.

## Bugs found while testing and fixed
- Empty-heading cleanup missed a trailing heading.
- A non-feed HTML page parsed as an empty feed without error.
- markitdown needs `[pdf,docx]` extras or PDFs fail.
- CLI showed a traceback when the model returned no valid bullets.

## Known limits
- Citation check does not verify that a sentence is supported.
- Injection filter is a heuristic.
- `--full-text` takes the first page only; paywalled and JS-only pages give short or empty text.
- Dedupe is by exact normalised title or URL, so reworded duplicates remain.
- No date filter or caching of fetched articles yet.
