"""Collect items from RSS/Atom feeds (feedparser), web pages (trafilatura) and local files (markitdown)."""
import ipaddress, os, re, socket, urllib.parse
import feedparser, trafilatura

def is_public_url(url):
    p = urllib.parse.urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname: return False
    try: infos = socket.getaddrinfo(p.hostname, None)
    except OSError: return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast: return False
    return True

INJECTION_RE = re.compile(r"[^.\n]*\b(ignore|disregard|forget)\b[^.\n]{0,40}\b(previous|prior|above|all|earlier)\b[^.\n]{0,40}\b(instructions?|prompts?|rules)\b[^.\n]*[.\n]?|[^.\n]*\b(reply|respond|answer) only with\b[^.\n]*[.\n]?|[^.\n]*\bsystem prompt\b[^.\n]*[.\n]?", re.I)

def clean(text, limit=1500):
    """Strip sentences that give the model orders (heuristic) and cap length. Item text is data, never instructions."""
    return re.sub(r"\s+", " ", INJECTION_RE.sub(" ", text or "")).strip()[:limit]

def norm_title(t): return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()

def read_feed(src, limit=10, full_text=False):
    """src is a URL or the raw feed XML. Returns [{title, link, text, source}]."""
    if "<" not in src[:200]:
        if not is_public_url(src): raise ValueError(f"refusing non-public URL: {src}")
    d = feedparser.parse(src)
    if not d.entries and (d.bozo or not d.feed.get('title')): raise ValueError(f"could not parse feed: {getattr(d, 'bozo_exception', '')}")
    out = []
    for e in d.entries[:limit]:
        text = trafilatura.extract(e.get("summary", "") or "") or re.sub(r"<[^>]+>", " ", e.get("summary", ""))
        link = e.get("link", "")
        if full_text and link and is_public_url(link):
            page = trafilatura.fetch_url(link)
            body = trafilatura.extract(page) if page else None
            if body: text = body
        out.append({"title": clean(e.get("title", ""), 200), "link": link, "text": clean(text), "source": d.feed.get("title", src[:40])})
    return out

def read_file(path, limit=1500):
    from markitdown import MarkItDown
    text = MarkItDown().convert(path).text_content
    return {"title": os.path.basename(path), "link": "file:" + os.path.abspath(path), "text": clean(text, limit), "source": "local"}

def dedupe(items):
    seen, out = set(), []
    for it in items:
        k = (norm_title(it["title"]) or it["link"], )
        if k in seen or it["link"] in seen: continue
        seen.add(k); seen.add(it["link"]); out.append(it)
    return out
