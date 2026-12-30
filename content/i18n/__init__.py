"""Languages of the site. Every page exists in each one, at /<code>/<same file name>."""
import json, re
from html import unescape
from pathlib import Path
from .engine import swap

LANGS = {"es": ("Español", "es"), "fr": ("Français", "fr"), "ja": ("日本語", "ja"), "zh": ("简体中文", "zh-Hans")}
MEMO = {k: {unescape(a): b for a, b in json.loads((Path(__file__).parent / f"{k}.json").read_text("utf8")).items()} for k in LANGS}
MISSING = {}
PLAIN = re.compile(r"<[^>]+>|SUKE Acrylic|sales@suke-acrylic\.com|LinkedIn|WhatsApp|\d[\d.,–]*\s*(?:mm|kg|nm)\b|&#?\w+;")

def translator(lang):
    memo = MEMO[lang]
    def look(s):
        s = unescape(s)
        if s in memo: return memo[s]
        for pat, make in [(r"(.+) \| SUKE Acrylic", lambda t, m: t + " | SUKE Acrylic"), (r"(.+), view (\d)", lambda t, m: f"{t} ({m[2]})"),
                          (r"(.+) at the SUKE factory", lambda t, m: t + " · SUKE"), (r"View (.+)", lambda t, m: f'{memo["View sheet"]}: {t}')]:
            m = re.fullmatch(pat, s)
            if m and m[1] in memo: return make(memo[m[1]], m)
        m = re.fullmatch(r"(<a1>)Products(</a> / )(.+)", s)
        if m and m[3] in memo: return m[1] + memo["Products"] + m[2] + memo[m[3]]
    def tr(s, ld=False):
        out = look(s)
        if out is None:
            if re.search("[A-Za-z]{2}", PLAIN.sub("", s)): MISSING.setdefault(s, set()).add(lang)
            return s
        return out
    return tr

def translate(html, lang): return swap(html, translator(lang))
