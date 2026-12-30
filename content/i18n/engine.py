"""Finds the text in a finished English page and swaps in a translation.

Each language has content/i18n/<lang>.json: {"English text": "translation"}.
Text with no entry stays English, and build.py lists it.
"""
import json, re
from html import escape, unescape
from urllib.parse import quote, unquote

INLINE = r"(?:a|b|strong|em|i|br|span|small|sub|sup)"
SKIP = re.compile(r"<(script|style)\b.*?</\1>", re.S)
BLOCK = re.compile(rf"(<(p|li|td|th|h1|h2|h3|dd|dt|figcaption)\b[^>]*>)((?:[^<]|</?{INLINE}\b[^>]*>)*)(</\2>)")
ATTR = re.compile(r'(\s(?:alt|aria-label|placeholder)=")([^"]*[A-Za-z]{2}[^"]*)(")')
META = re.compile(r'(<meta (?:name="description"|property="og:(?:title|description)") content=")([^"]*)(")')
MAILTO = re.compile(r'(mailto:[^"?]+\?subject=)([^&"]*)(&amp;body=)([^"]*)')
WORD = re.compile(r"[A-Za-z]{2}")
KEYS = {"name", "description", "text", "headline"}

def swap(html, tr):
    """tr(english) returns the text to show."""
    keep = []
    def hide(s): keep.append(s); return f"\0{len(keep) - 1}\0"
    def node(m):
        s = m[1]; core = s.strip()
        return ">" + s.replace(core, tr(core)) + "<" if re.search("[A-Za-z]", core) else m[0]
    def block(m):
        inner = m[3]
        loose = re.sub(r"<(\w+)[^>]*>.*?</\1>|<[^>]+>", "", inner, flags=re.S)
        if "<" in inner and WORD.search(loose) and "mailto" not in m[1]:
            # Tags with attributes become <a1>, <span2> ... so translations hold no links
            tags = []
            def short(x): tags.append(x[0]); return f"<{x[1]}{len(tags)}>"
            out = tr(re.sub(r"<(\w+) [^>]*>", short, inner.strip()))
            return m[1] + hide(re.sub(r"<(?!h\d)[a-z]+(\d+)>", lambda x: tags[int(x[1]) - 1], out)) + m[4]
        return m[0]
    def ld(m):
        def walk(o, k=""):
            if isinstance(o, dict): return {a: walk(b, a) for a, b in o.items()}
            if isinstance(o, list): return [walk(x, k) for x in o]
            return unescape(tr(escape(o, quote=False), True)) if k in KEYS and isinstance(o, str) and WORD.search(o) else o
        return hide(m[1] + json.dumps(walk(json.loads(m[2])), ensure_ascii=False).replace("</", "<\\/") + m[3])
    def mail(m):
        part = lambda s: ": ".join(tr(x) if WORD.search(x) else x for x in s.split(": "))
        body = [tr(x[:-1]) + ":" if x.endswith(":") else x for x in unquote(m[4]).split("\n")]
        return m[1] + quote(part(unquote(m[2]))) + m[3] + quote("\n".join(body))
    html = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, html, flags=re.S)
    html = SKIP.sub(lambda m: hide(m[0]), html)
    html = re.sub(r'<div class="langs".*?</div>', lambda m: hide(m[0]), html, flags=re.S)
    html = MAILTO.sub(mail, html)
    html = META.sub(lambda m: m[1] + tr(m[2]) + m[3], html)
    html = ATTR.sub(lambda m: m[1] + tr(m[2]) + m[3], html)
    html = BLOCK.sub(block, html)
    html = re.sub(r">([^<>]+)<", node, html)
    while "\0" in html: html = re.sub("\0(\\d+)\0", lambda m: keep[int(m[1])], html)
    return html
