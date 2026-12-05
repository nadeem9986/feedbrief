import argparse, sys
from .sources import read_feed, read_file, dedupe
from .digest import make_digest

def main(argv=None):
    ap = argparse.ArgumentParser(prog="feedbrief", description="Cited digest from RSS/Atom feeds and local files.")
    ap.add_argument("--feed", action="append", default=[], help="feed URL (repeatable)")
    ap.add_argument("--file", action="append", default=[], help="local pdf/docx/html/md/txt file (repeatable)")
    ap.add_argument("--per-feed", type=int, default=8)
    ap.add_argument("--full-text", action="store_true", help="fetch each article page instead of using the feed summary")
    a = ap.parse_args(argv)
    items = []
    for f in a.feed:
        try: items += read_feed(f, a.per_feed, a.full_text)
        except Exception as e: print(f"skipped feed {f}: {e}", file=sys.stderr)
    for p in a.file:
        try: items.append(read_file(p))
        except Exception as e: print(f"skipped file {p}: {e}", file=sys.stderr)
    items = dedupe(items)
    if not items: sys.exit("No items found. Check the feed URLs or file paths.")
    try: out, dropped = make_digest(items)
    except Exception as e: sys.exit(f"digest failed: {e}")
    print(out)
    if dropped: print(f"({len(dropped)} bullet(s) dropped: missing or invalid citation)", file=sys.stderr)

if __name__ == "__main__": main()
