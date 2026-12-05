# feedbrief

A cited news digest from RSS/Atom feeds and local files (PDF, DOCX, HTML, Markdown, text). Every bullet must end with the numbers of the items it came from, and bullets that cite nothing or cite a number that does not exist are dropped.

Built by merging three open-source libraries with the LLM client and prompt-injection filter from [deepcite](https://github.com/nadeem9986/deepcite):

| Part | Used for | License |
| --- | --- | --- |
| [feedparser](https://github.com/kurtmckee/feedparser) | read RSS/Atom | BSD-2-Clause |
| [trafilatura](https://github.com/adbar/trafilatura) | clean article text from HTML | Apache-2.0 |
| [markitdown](https://github.com/microsoft/markitdown) | turn PDF/DOCX/etc. into text | MIT |
| deepcite (own code) | `llm.py`, injection filter | MIT |

Licenses read from each package's installed metadata. They are installed as dependencies, not copied, so this repo's MIT license covers only its own code.

## Run
```
pip install -r requirements.txt
export LLM_PROVIDER=groq GROQ_API_KEY=...      # free tier; see feedbrief/llm.py for other providers
python -m feedbrief --feed https://hnrss.org/frontpage --feed https://www.phoronix.com/rss.php
python -m feedbrief --file paper.pdf --feed https://example.com/feed.xml --full-text
python -m pytest
```

## Safety
- Feed and page URLs must be public hosts (no localhost, private IPs, file://).
- Item text is treated as data: sentences that try to give the model orders are stripped, and the prompt says to ignore instructions in items. This is a heuristic, not a guarantee.
- The citation check proves an item exists, not that the sentence is supported by it.

See [IMPROVEMENTS.md](IMPROVEMENTS.md).
