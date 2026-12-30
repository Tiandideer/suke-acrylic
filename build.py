#!/usr/bin/env python3
"""Builds the SUKE Acrylic website into docs/. Run: python3 build.py"""
import datetime, hashlib, json, re, sys
from html import escape as e
from pathlib import Path
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "content"))
from urllib.parse import quote
from products import PRODUCTS, FAQ, GLOSSARY
from i18n import LANGS, MISSING, translate

# Change this one line when the real domain is connected.
SITE = "https://tiandideer.github.io/suke-acrylic"
MAIL, TEL_CN, TEL_AU, WA = "sales@suke-acrylic.com", "+86 153 6508 7585", "+61 411 984 116", "61411984116"
MAP_URL = "https://www.google.com/maps/search/?api=1&amp;query=No.8+Jielin+Road+Lulang+Town+Jiangning+District+Nanjing"
YEAR = max(2027, datetime.date.today().year)  # site.js keeps it current between builds
ADDR = "No. 8 Jielin Road, Huatang Community, Lulang Town, Jiangning District, Nanjing, Jiangsu Province, China"
OUT = ROOT / "docs"
# Changes with the files, so phones never keep an old style
VER = hashlib.md5(b"".join((OUT / "assets" / f).read_bytes() for f in ("style.css", "site.js"))).hexdigest()[:8]
BY = {p["slug"]: p for p in PRODUCTS}
SERIES = list(dict.fromkeys(p["series"] for p in PRODUCTS))
PAGES = []

def articles(kind):
    out = []
    for f in sorted((ROOT / "content" / kind).glob("*.html")):
        head, body = f.read_text("utf8").split("\n---\n", 1)
        m = dict(l.split(": ", 1) for l in head.strip().splitlines())
        out.append(dict(m, kind=kind, slug=f.stem, body=body, products=[s.strip() for s in m["products"].split(",")]))
    order = ["pmma-vs-polycarbonate-vs-polystyrene", "how-to-choose-led-diffuser-sheet", "what-is-a-light-guide-plate"]
    return sorted(out, key=lambda a: (-int(a["date"].replace("-", "")), order.index(a["slug"]) if a["slug"] in order else 9))
ARTS, BLOG = articles("resources"), articles("blog")
MAILTO = f"mailto:{MAIL}?subject={quote('Enquiry from your website')}&amp;body={quote(chr(10).join(['Product:', 'Thickness and size:', 'Quantity:', 'Destination:', '', 'What we are making:', '']))}"

def img(name, alt, r="", sizes="(max-width:700px) 90vw, 45vw", lazy=True, cls=""):
    a = f"{r}assets/img/{name}"
    return f'<img src="{a}-s.webp" srcset="{a}-s.webp 700w, {a}.webp 1400w" sizes="{sizes}" alt="{e(alt)}"{" loading=lazy" if lazy else ""} decoding="async"{f" class={cls}" if cls else ""}>'

ICONS = {
 "cut": '<path d="M4 9h24v18H4zM16 5v4m0 4v3m0 4v3m0 4v4"/>',
 "pallet": '<path d="M5 6h22v5H5zM5 11h22v5H5zM5 16h22v5H5zM3 25h26M6 25v4m10-4v4m10-4v4"/>',
 "clock": '<circle cx="16" cy="16" r="12"/><path d="M16 9v7l5 4"/>',
 "film": '<path d="M4 13h24v6H4zM4 9h19c3 0 5-1 5-4M4 23h19c3 0 5 1 5 4"/>',
 "sheet": '<path d="M16 5l12 6-12 6L4 11zM4 11v4l12 6 12-6v-4"/>',
 "size": '<path d="M5 5h22v22H5zM10 22L22 10m-6 0h6v6"/>',
 "book": '<path d="M16 8c-3-2.5-7-3-12-3v20c5 0 9 .5 12 3 3-2.5 7-3 12-3V5c-5 0-9 .5-12 3zM16 8v20"/>',
 "works": '<path d="M4 27V12l8 5v-5l8 5V5h8v22zM10 22h2m4 0h2m4 0h2"/>',
 "resin": '<circle cx="11" cy="12" r="5"/><circle cx="22" cy="10" r="4"/><circle cx="21" cy="21" r="6"/><circle cx="9" cy="23" r="4"/>',
 "check": '<path d="M16 4l11 4v8c0 7-5 10-11 12C10 26 5 23 5 16V8zM11 16l4 4 7-8"/>',
 "globe": '<circle cx="16" cy="16" r="12"/><path d="M4 16h24M16 4c7 7 7 17 0 24M16 4c-7 7-7 17 0 24"/>'}
def ico(n): return f'<svg class="ico" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">{ICONS[n]}</svg>'
def mailto(subject, lines): return f"mailto:{MAIL}?subject={quote(subject)}&amp;body={quote(chr(10).join(lines))}"

def lang_menu(path, lang):
    """The language list always points at the same page in the other languages."""
    up = "../" * (path.count("/") + (lang != "en"))
    row = lambda k, name, tag: f'<a href="{up}{"" if k == "en" else k + "/"}{path.replace("404", "index")}" lang="{tag}" hreflang="{tag}"{" aria-current=true" if k == lang else ""}>{name}</a>'
    return '<div class="langs" id="langs">' + row("en", "English", "en") + "".join(row(k, *v) for k, v in LANGS.items()) + "</div>"

def localise(html, path, lang):
    """Turn a finished English page into its translated copy in docs/<lang>/."""
    name, tag = LANGS[lang]
    html = translate(html, lang).replace('<html lang="en-AU">', f'<html lang="{tag}">', 1)
    html = re.sub(r'<div class="langs".*?</div>', lambda m: lang_menu(path, lang), html, count=1, flags=re.S)
    html = re.sub(r'(</svg>)[^<]*(</button><div class="langs")', lambda m: m[1] + name + m[2], html, count=1)
    html = re.sub(r'(?<=[" ,])((?:\.\./)*)assets/', r"../\1assets/", html)
    org = f'"url": "{SITE}/", "logo"'
    html = html.replace(org, "ORG-URL")
    html = re.sub(r'(<link rel="canonical" href="|property="og:url" content="|"(?:url|item|mainEntityOfPage)": ")' + re.escape(SITE) + r'/((?:[\w/-]+\.html)?")', lambda m: f"{m[1]}{SITE}/{lang}/{m[2]}", html)
    return html.replace("ORG-URL", org)

def nav(path, r, here):
    item = lambda p: f'<a href="{r}{p["slug"]}.html"><img src="{r}assets/img/nav-{p["slug"]}.webp" width="56" height="56" alt="" loading="lazy"><span><b>{e(p["short"])}</b>{e(p["line"])}</span></a>'
    cols = "".join(f'<div><p>{s}</p>' + "".join(item(p) for p in PRODUCTS if p["series"] == s) + "</div>" for s in SERIES[:3])
    cols += '<div><p>PC and PS</p>' + "".join(item(p) for p in PRODUCTS if p["series"] in SERIES[3:]) + f'<a class="all" href="{r}products.html">View all products</a></div>'
    links = "".join(f'<a href="{r}{h}.html"{" aria-current=page" if here == h else ""}>{t}</a>' for h, t in [("resources", "Resources"), ("about", "About")])
    quick = "".join(f'<a href="{r}{h}.html"{" aria-current=page" if h == here or path == h + ".html" or (h == "products" and path[:-5] in BY) else ""}>{ico(i)}{t}</a>' for h, i, t in [("products", "sheet", "Products"), ("resources", "book", "Resources"), ("about", "works", "About")])
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="nav-in"><a class="brand" href="{r}index.html"><img src="{r}assets/img/logo.webp" width="42" height="32" alt=""><span>SUKE Acrylic</span></a>
<button class="burger" aria-expanded="false" aria-controls="menu" aria-label="Menu"><i></i><i></i></button>
<nav id="menu" aria-label="Main"><div class="dd"><a class="drop" href="{r}products.html"{" aria-current=page" if path == "products.html" else ""} aria-expanded="false" aria-controls="mega">Products</a><div class="mega" id="mega">{cols}</div></div>{links}<div class="dd lang"><button class="drop" aria-expanded="false" aria-controls="langs" aria-label="Language: English"><svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="9" cy="9" r="7.2"/><path d="M1.8 9h14.4M9 1.8c4.4 4.6 4.4 9.8 0 14.4M9 1.8c-4.4 4.6-4.4 9.8 0 14.4"/></svg>English</button>{lang_menu(path, "en")}</div></nav>
<a class="btn dark" href="{r}contact.html">Email us</a></div></header>
<nav class="quick" aria-label="Shortcuts">{quick}</nav>'''

def footer(r):
    def col(t, ls): return f"<div><h2>{t}</h2>" + "".join(f'<a href="{h if ":" in h else r + h}">{x}</a>' for h, x in ls) + "</div>"
    return f'''<footer class="foot"><div class="wrap"><div class="cols"><div class="fbrand"><img src="{r}assets/img/logo-white.webp" width="58" height="44" alt="" loading="lazy"><b>SUKE Acrylic</b><p>PMMA, PC and PS sheet, made in Nanjing, China.</p></div>
{col("Products", [(p["slug"] + ".html", p["short"]) for p in PRODUCTS[:9]])}
{col("Materials", [("clear-pmma-sheet.html", "PMMA"), ("polycarbonate-pc-sheet.html", "Polycarbonate (PC)"), ("polystyrene-ps-sheet.html", "Polystyrene (PS)"), ("technical-data.html", "Compare all")])}
{col("Applications", [("applications.html#" + i, t) for i, t, *_ in APPS])}
{col("Resources", [("blog.html", "Blog"), ("resources.html", "Guides"), ("weight-calculator.html", "Weight calculator"), ("technical-data.html", "Technical data"), ("glossary.html", "Glossary"), ("faq.html", "FAQ")])}
{col("Company", [("about.html", "About"), ("contact.html", "Contact"), ("contact.html#sample", "Request samples"), ("careers.html", "Careers"), (MAILTO, "Email sales")])}
</div><p class="big">The sheet that<br>shapes the light.</p>
<div class="legal"><p>Nanjing Suke Photoelectric Technology Co., Ltd.<br>{ADDR}</p><p>Australia <a href="tel:{TEL_AU.replace(" ", "")}">{TEL_AU}</a><br>China <a href="tel:{TEL_CN.replace(" ", "")}">{TEL_CN}</a></p><div><p>© <span class="yr">{YEAR}</span> SUKE Acrylic</p><p><a href="{r}privacy.html">Privacy</a> <a href="{r}terms.html">Terms of use</a></p></div></div></div></footer>'''

ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "SUKE Acrylic", "legalName": "Nanjing Suke Photoelectric Technology Co., Ltd.", "url": SITE + "/", "logo": SITE + "/assets/img/favicon.png", "foundingDate": "2013", "email": MAIL, "telephone": [TEL_CN, TEL_AU],
       "description": "Manufacturer of extruded PMMA (acrylic), polycarbonate and polystyrene sheet in Nanjing, China.",
       "address": {"@type": "PostalAddress", "streetAddress": "No. 8 Jielin Road, Huatang Community, Lulang Town, Jiangning District", "addressLocality": "Nanjing", "addressRegion": "Jiangsu", "addressCountry": "CN"}}

def page(path, title, desc, body, ld=(), here="", cls="", crumbs=(), mod=None):
    r = "../" * path.count("/")
    url = f"{SITE}/{'' if path == 'index.html' else path}"
    g = list(ld)
    if crumbs:
        g.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}/{h}"} for i, (n, h) in enumerate([("Home", ""), *crumbs])]})
    leaf = "" if path == "index.html" else path
    alt = "".join(f'<link rel="alternate" hreflang="{h}" href="{SITE}/{d}{leaf}">' for h, d in [("en", ""), ("x-default", "")] + [(tag, k + "/") for k, (_, tag) in LANGS.items()]) if path != "404.html" else ""
    script = json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("</", "<\\/") if g else ""
    html = f'''<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">{alt}
<meta property="og:type" content="website"><meta property="og:site_name" content="SUKE Acrylic"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/assets/img/light-guide-about-2.webp">
<link rel="icon" href="{r}assets/img/favicon.png"><link rel="preload" href="{r}assets/fonts/archivo-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/style.css?v={VER}">{f'<script type="application/ld+json">{script}</script>' if script else ''}
<script>document.documentElement.classList.add("js")</script><script src="{r}assets/site.js?v={VER}" defer></script></head>
<body class="{cls}">{nav(path, r, here)}
<main id="main">{body}</main>
{footer(r)}</body></html>'''
    f = OUT / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(html, "utf8")
    PAGES.append((path, title, desc, mod))
    for k in LANGS if path != "404.html" else ():
        g = OUT / k / path; g.parent.mkdir(parents=True, exist_ok=True); g.write_text(localise(html, path, k), "utf8")

APPS = [
 ("lighting", "Lighting", "Even, comfortable light for panels and architectural fittings.", ["light-guide-sheet", "pmma-diffuser-sheet", "prismatic-pmma-sheet"], [("pmma-diffuser-app-1", "Luminous ceiling panels"), ("prismatic-pmma-app-2", "Office panel lighting"), ("pmma-diffuser-app-3", "Illuminated columns")],
  "Use a light guide plate in slim edge-lit panels, a diffuser in deeper back-lit fittings, and a prismatic sheet where glare control matters."),
 ("signage", "Signage", "Faces that glow evenly, day and night.", ["opal-pmma-diffuser-sheet", "coloured-pmma-sheet", "light-guide-sheet"], [("opal-pmma-diffuser-app-2", "Illuminated letters on a shopfront"), ("light-guide-app-5", "Edge-lit sign"), ("pmma-diffuser-app-2", "Channel letter")],
  "Opal sheet hides the LEDs in light boxes and letters. Coloured sheet gives stable colour outdoors. Light guide plates suit thin edge-lit signs."),
 ("displays", "Displays", "Clear cases and evenly lit shelves.", ["clear-pmma-sheet", "opal-pmma-diffuser-sheet", "polystyrene-ps-sheet"], [("clear-pmma-app-4", "Museum display case"), ("clear-pmma-app-2", "Lit display cabinet"), ("opal-pmma-diffuser-app-4", "Back-lit retail shelving")],
  "Clear PMMA protects objects without adding much weight. Opal and polystyrene sheet light shelves and panels from behind."),
 ("architecture", "Architecture", "Daylight, colour and privacy at building scale.", ["coloured-pmma-sheet", "frosted-pmma-sheet", "clear-pmma-sheet"], [("coloured-pmma-app-2", "Coloured façade panels"), ("clear-pmma-app-5", "Skylight glazing"), ("coloured-pmma-app-1", "Roadside noise barrier")],
  "PMMA handles long outdoor exposure without significant yellowing. Check fire, wind and structural requirements against your local code."),
 ("protection", "Protection", "Guards and windows that take a knock.", ["polycarbonate-pc-sheet", "blue-light-absorbing-pmma-sheet", "blue-light-reflective-pmma-sheet"], [("polycarbonate-pc-app-1", "Machine guard"), ("blue-light-absorbing-pmma-app-3", "Amber viewing window"), ("polycarbonate-pc-app-3", "Bus shelter")],
  "Choose polycarbonate for impact and heat. Choose blue-light filtering PMMA for viewing windows and display covers."),
]

def cta(r="", h="Tell us what the light needs to do.", p="Send the size, thickness and quantity. We reply within 24 hours on working days."):
    return f'<section class="cta"><div class="wrap"><h2>{h}</h2><p>{p}</p><div class="row"><a class="btn dark" href="{MAILTO}">Email {MAIL}</a><a class="btn line" href="{r}contact.html#sample">Request samples</a></div></div></section>'
def pcard(p, r=""):
    return f'<a class="pcard" href="{r}{p["slug"]}.html">{img(p["img"] + "-" + p["cover"], p["name"], r, "(max-width:700px) 80vw, 30vw")}<span><b>{e(p["short"])}</b>{e(p["line"])}</span></a>'
def acard(a, r="", c=""):
    return f'<a class="acard {c}" href="{r}{a["kind"]}/{a["slug"]}.html">{img(a["image"], "", r)}<span><b>{e(a["title"])}</b>{e(a["summary"])}</span></a>'
def head(h, p, extra=""): return f'<div class="wrap phead"><h1>{h}</h1><p>{p}</p>{extra}</div>'
def table(rows, hd=None):
    t = f"<thead><tr>{''.join(f'<th>{x}</th>' for x in hd)}</tr></thead>" if hd else ""
    return f'<div class="table"><table>{t}<tbody>' + "".join("<tr><th>" + r[0] + "</th>" + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows) + "</tbody></table></div>"

# ---------- Home
LAB = [("clear-pmma-sheet", "Clear PMMA", "Glass clarity at about half the weight. For display cases, guards and skylights.", [("Transmission", "Up to 93%"), ("Haze", "≤ 1%")], None),
       ("prismatic-pmma-sheet", "Prismatic PMMA", "Sends light where it is needed and cuts glare. Made for office ceiling panels.", [("Surface", "Micro-prism"), ("Thickness", "1–3 mm")], None),
       ("frosted-pmma-sheet", "Frosted PMMA", "Softens light and hides fingerprints. For screens, partitions and signs.", [("Transmission", "60–90%"), ("Haze", "40–95%")], None),
       ("pmma-diffuser-sheet", "PMMA diffuser", "Blends LED dots and keeps their true colour. For panel lights and channel letters.", [("Transmission", "40–85%"), ("Haze", "95–98%")], None),
       ("opal-pmma-diffuser-sheet", "Opal diffuser", "Hides the LEDs for a clean white glow. For light boxes and shop signs.", [("Transmission", "40–50%"), ("Haze", "95–99%")], None),
       ("blue-light-absorbing-pmma-sheet", "Amber blue-light filter", "Our flagship sheet, with the widest blue-light band we make. For screens, eyewear and machine windows.", [("Absorbs", "400–500 nm"), ("Thickness", "1–12 mm")], (400, 500)),
       ("blue-light-reflective-pmma-sheet", "Blue-tint filter", "Filters blue light with little colour shift. For displays where colour must look right.", [("Filters", "400–460 nm")], (400, 460))]
def spectrum(b): return f'<div class="spec" aria-hidden="true"><i style="left:{(b[0] - 380) / 4:.0f}%;width:{(b[1] - b[0]) / 4:.0f}%"></i></div>' if b else ""
steps = "".join(f'<article class="step" data-i="{i}"><h3>{n.replace("blue-light", "<span class=nb>blue-light</span>")}</h3><p>{t}</p><dl>{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in d)}</dl>{spectrum(b)}<a class="go" href="{s}.html" aria-label="View {n}">View sheet</a></article>' for i, (s, n, t, d, b) in enumerate(LAB))
orbit = ["pmma-diffuser-app-1", "light-guide-app-5", "clear-pmma-app-4", "coloured-pmma-app-2", "polycarbonate-pc-app-1", "opal-pmma-diffuser-app-2", "clear-pmma-app-2", "coloured-pmma-app-1", "pmma-diffuser-app-4", "light-guide-app-3"]
home = f'''<section class="hero"><video muted loop playsinline preload="none" poster="assets/media/hero-poster.webp" data-lg="assets/media/hero-1080.mp4" data-sm="assets/media/hero-540.mp4" aria-hidden="true"></video>
<div class="hero-t"><h1>The sheet that shapes the light.</h1><p>SUKE extrudes optical-grade PMMA, PC and PS sheet in Nanjing, China, for lighting, display and signage makers worldwide.</p><div class="row"><a class="btn white" href="contact.html">Email us</a><a class="btn glass" href="products.html">View products</a></div></div>
<button class="vbtn" aria-label="Pause video" hidden></button></section>
<section class="lab" aria-labelledby="labh"><div class="lab-in"><div class="lab-head"><h2 id="labh">Same LEDs. Different sheet.</h2></div>
<a class="stage" href="{LAB[0][0]}.html" tabindex="-1" aria-hidden="true"><div class="leds"></div><div class="sheet"><div class="leds in"></div><div class="veil"></div><span class="badge"></span></div></a>
<div class="steps">{steps}</div><p class="note">Illustration of typical behaviour. Test a sample in your own fitting.</p></div></section>
<section class="stack navy plant"><div class="wrap"><div class="plant-in"><div><h2>About 240 tonnes a month.</h2><p>Extruded in Nanjing, China since 2013.</p></div>
<div class="slab"><svg viewBox="0 0 570 330" role="img" aria-label="Acrylic sheet, 2440 by 1200 mm"><defs><linearGradient id="gl" gradientUnits="userSpaceOnUse" x1="-160" y1="0" x2="40" y2="70"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<polygon class="f1"/><polygon class="f2"/><polygon class="f0" points="210,20 540,115 360,210 30,115"/><polygon points="210,20 540,115 360,210 30,115" fill="url(#gl)"/><g class="dim"><text class="d1">2440 mm</text><text class="d2">1200 mm</text></g></svg>
<label for="thk"><span>Drag to change thickness</span><output for="thk">3 mm</output></label><input id="thk" type="range" min="1" max="12" step="1" value="3"><p><b id="slabkg">10.5 kg</b> per PMMA sheet</p></div></div>
<ul class="icons"><li>{ico("cut")}<span><b>Cut to size</b>or 1200 × 2440 mm</span></li><li>{ico("pallet")}<span><b>From 1 tonne</b>3 tonnes for custom</span></li><li>{ico("clock")}<span><b>12–20 days</b>typical lead time</span></li><li>{ico("film")}<span><b>Film both sides</b>to prevent scratches</span></li></ul></div></section>
<section class="stack mist orbit"><div class="ring" aria-hidden="true">{"".join(img(n, "", "", "220px") for n in orbit)}</div>
<div class="orbit-t"><h2>One sheet for<br><span class="swap">{"".join(f"<i>{t.lower()}</i>" for _, t, *_ in APPS)}</span></h2><a class="btn dark" href="applications.html">See applications</a></div></section>
<section class="sec"><div class="wrap split"><h2>Eleven sheets, three materials.</h2><a class="more" href="products.html">View all products</a></div><div class="rail" tabindex="0" aria-label="Products">{"".join(pcard(p) for p in PRODUCTS)}</div></section>
<section class="sec"><div class="wrap order"><div class="order-img">{img("home-07", "Forklift loading palletised sheet into a shipping container")}</div><div><h2>From sample to container.</h2>
<ol><li><h3>Test a sample</h3><p>Check it in your own product before you commit.</p></li><li><h3>Fix the specification</h3><p>Minimum 1 tonne for standard sheet, 3 tonnes for custom.</p></li><li><h3>We extrude and inspect</h3><p>Thickness is monitored in line. Typical lead time is 12–20 days.</p></li><li><h3>We load and ship</h3><p>Film on both sides, packed on pallets, with export documents.</p></li></ol></div></div></section>
<section class="sec"><div class="wrap"><div class="split"><h2>Choose with confidence.</h2><a class="more" href="resources.html">View all resources</a></div><div class="bento">{"".join(acard(a, "", "abc"[i] if i < 3 else "") for i, a in enumerate(ARTS[:3]))}
<a class="tool" href="weight-calculator.html"><b>Sheet weight calculator</b><span>Work out sheet, order and container weight.</span><em>3.48 kg</em><small>per mm of thickness, standard PMMA sheet</small></a></div></div></section>
<section class="sec"><div class="wrap ask"><div><h2>Questions buyers ask</h2><a class="more" href="faq.html">View all questions</a></div><div class="faq">{"".join(f"<details{' open' if n == 0 else ''}><summary>{FAQ[i][0]}</summary><p>{FAQ[i][1]}</p></details>" for n, i in enumerate((1, 2, 4, 8, 7)))}</div></div></section>{cta()}'''
page("index.html", "SUKE Acrylic | PMMA, PC and PS Sheet Manufacturer", "SUKE Acrylic extrudes optical-grade PMMA, polycarbonate and polystyrene sheet in Nanjing, China, for lighting, display and signage manufacturers.", home, [ORG, {"@type": "WebSite", "name": "SUKE Acrylic", "url": SITE + "/", "publisher": {"@id": SITE + "/#org"}}], cls="home")

# ---------- Products
def sub(items):
    """Slim list of the page's parts that stays under the top menu."""
    return f'''<div class="sub"><div class="wrap"><nav aria-label="On this page">{"".join(f'<a href="#{i}">{t}</a>' for i, t in items)}</nav></div></div>'''
body = head("Products", "Eleven extruded sheets in PMMA, polycarbonate and polystyrene. Most come in 1–12 mm, at 1200 × 2440 mm or cut to size.")
GROUPS = [("optical", SERIES[0]), ("diffusion", SERIES[1]), ("blue-light", SERIES[2]), ("pc-ps", "PC and PS")]
body += sub(GROUPS)
for sid, s in GROUPS:
    ps = [p for p in PRODUCTS if p["series"] == s or (s == "PC and PS" and p["series"] in SERIES[3:])]
    body += f'<section class="wrap group" id="{sid}"><h2>{s}</h2><div class="grid">{"".join(pcard(p) for p in ps)}</div></section>'
page("products.html", "Acrylic, PC and PS Sheet Products | SUKE Acrylic", "Light guide plates, clear, coloured, frosted, diffuser, prismatic, opal and blue-light filtering PMMA sheet, plus PC and PS sheet.", body + cta(h="Not sure which sheet fits?", p="Describe the product you are making and we will suggest grades to sample."), [ORG], cls="light", crumbs=[("Products", "products.html")])
for p in PRODUCTS:
    gal = "".join(f'<li>{img(p["img"] + f"-about-{i}", p["name"] + f", view {i}", "", "(max-width:900px) 92vw, 50vw", i > 1)}</li>' for i in range(1, p["n"] + 1))
    rel = [q for q in PRODUCTS if q["series"] == p["series"] and q is not p] or []
    rel = (rel + [q for q in PRODUCTS if q["series"] in (SERIES[1], *SERIES[3:]) and q is not p and q not in rel])[:3]
    guide = [a for a in ARTS + BLOG if p["slug"] in a["products"]][:2]
    ask = mailto("Enquiry: " + p["name"], ["Thickness and size:", "Quantity:", "Destination:", "", "What we are making:", ""])
    b = sub([("overview", "Overview"), ("benefits", "Benefits"), ("uses", "Uses"), ("data", "Technical data"), ("related", "Related")]) + f'''<section class="wrap prod" id="overview"><div class="gal"><ul>{gal}</ul></div><div class="prod-t"><p class="crumb"><a href="products.html">Products</a> / {p["series"]}</p><h1>{e(p["name"])}</h1><p class="answer">{e(p["answer"])}</p><p>{e(p["body"])}</p>
<dl class="opts">{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in p["options"])}</dl><div class="row"><a class="btn dark" href="{ask}">Email about this sheet</a><a class="btn line" href="contact.html?product={p["slug"]}#sample">Request a sample</a></div></div></section>
<section class="wrap two" id="benefits"><h2>Why choose it</h2><dl class="feats">{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in p["features"])}</dl></section>
<section class="wrap" id="uses"><h2>Where it is used</h2><div class="uses">{"".join(f'<figure>{img(p["img"] + f"-app-{i}", t)}<figcaption>{t}</figcaption></figure>' for i, t in p["apps"])}</div><p class="note">Images show typical applications.</p></section>
<section class="wrap two" id="data"><h2>Technical data</h2><div>{table(p["specs"])}<p class="note">Typical values, not a guaranteed specification. Ask for data on your grade.</p></div></section>'''
    more = f'''<h3>Related guides</h3><p class="pl">{"".join(f"""<a href="{a["kind"]}/{a["slug"]}.html">{e(a["title"])}</a>""" for a in guide)}</p>''' if guide else ""
    b += f'<section class="wrap group rel" id="related"><h2>Compare with</h2><div class="grid">{"".join(pcard(q) for q in rel)}</div>{more}</section>'
    ld = {"@type": "Product", "name": p["name"], "description": p["answer"], "category": p["series"], "image": f'{SITE}/assets/img/{p["img"]}-{p["cover"]}.webp', "url": f'{SITE}/{p["slug"]}.html', "brand": {"@type": "Brand", "name": "SUKE Acrylic"}, "manufacturer": {"@id": SITE + "/#org"}, "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in p["specs"] + p["options"]]}
    page(p["slug"] + ".html", f'{p["name"]} | SUKE Acrylic', p["answer"], b + cta(), [ORG, ld], cls="light", crumbs=[("Products", "products.html"), (p["name"], p["slug"] + ".html")])

# ---------- Applications, about, resources
b = head("Applications", "Start with what you are building, then pick the sheet.", '<p class="jump">' + "".join(f'<a href="#{i}">{t}</a>' for i, t, *_ in APPS) + "</p>")
for i, t, l, ps, ims, txt in APPS:
    b += f'<section class="wrap appl" id="{i}"><div class="split"><h2>{t}</h2><p>{l}</p></div><div class="trio">{"".join(f"<figure>{img(n, c)}<figcaption>{c}</figcaption></figure>" for n, c in ims)}</div><div class="two"><p>{txt}</p><p class="pl">{"".join(f"""<a href="{s}.html">{e(BY[s]["name"])}</a>""" for s in ps)}</p></div></section>'
page("applications.html", "Acrylic Sheet Applications | SUKE Acrylic", "Which acrylic, PC or PS sheet to use for lighting, signage, displays, architecture and protection.", b + '<p class="wrap note">Images show typical applications.</p>' + cta(), [ORG], "applications", "light", [("Applications", "applications.html")])

CITIES = [("Beijing", 116.4, 39.9, ""), ("Seoul", 127, 37.55, ""), ("Tokyo", 139.7, 35.7, "l"), ("Shanghai", 121.47, 31.23, ""), ("Hong Kong", 114.17, 22.3, "")]
def locator():
    """Map drawn from Natural Earth coastlines (public domain). Coastlines only: do not add country borders."""
    pos = lambda x, y: f"left:{(x - 104) / 42 * 100:.1f}%;top:{(44 - y) / 24 * 100:.1f}%"
    pts = "".join(f'<span class="city {c}" style="{pos(x, y)}">{n}</span>' for n, x, y, c in CITIES)
    return f'''<a class="map" href="{MAP_URL}" target="_blank" rel="noopener" aria-label="Open the factory address in Google Maps">{(ROOT / "content/map.svg").read_text("utf8")}{pts}<span class="here" style="{pos(118.78, 32.06)}"><b>Nanjing, China</b></span><span class="open go">Open in Google Maps</span></a>'''
caps = [("heating", "Heating and melting", "Controlled heating melts the resin evenly, which keeps extrusion stable."), ("forming", "Forming and finishing", "The sheet is extruded and cooled to a smooth or textured surface."), ("calibration", "Calibration and inspection", "Thickness is monitored in line as the sheet runs."), ("packing", "Stacking and packing", "Sheets are stacked by batch and packed on pallets for shipping.")]
nums = [("2013", "Founded in Nanjing"), ("240 t", "Monthly capacity"), ("11", "Sheets in three materials"), ("12–20 days", "Typical lead time")]
does = [("resin", "Raw material", "Optical-grade resin from suppliers such as Sumitomo and Mitsubishi."), ("sheet", "Production", "Dedicated PMMA extrusion lines."),
        ("check", "Quality", "Batch control keeps thickness and optics consistent from one order to the next."), ("globe", "Export", "North America, Europe and Japan, with experience in full containers.")]
b = head("Plastic sheet, made in Nanjing, China since 2013.", "Nanjing Suke Photoelectric Technology Co., Ltd. extrudes sheet for lighting, display and sign makers. Overseas, we trade as SUKE Acrylic.") + f'''
<div class="wrap wide">{img("factory", "The SUKE factory entrance in Nanjing, China", "", "95vw", False)}</div>
<section class="wrap"><dl class="nums">{"".join(f"<div><dd>{n}</dd><dt>{k}</dt></div>" for n, k in nums)}</dl></section>
<section class="wrap two"><h2>Who we are</h2><div><div class="prose"><p>We specialise in extruded PMMA sheet and also produce PC and PS sheet for industrial and optical use. Our diffuser, light guide and panel sheets go into LED backlights, lighting, ultra-thin light boxes and advertising displays.</p><p>An experienced production team and a set export process support each order, from agreeing the specification to shipping full containers.</p></div><ul class="does">{"".join(f"<li>{ico(i)}<h3>{k}</h3><p>{v}</p></li>" for i, k, v in does)}</ul></div></section>
<section class="wrap made"><h2>How sheet is made</h2><ol class="proc">{"".join(f"""<li><img src="assets/img/make-{i}.webp" width="720" height="960" alt="{k}" loading="lazy"><div><h3>{k}</h3><p>{v}</p></div></li>""" for i, k, v in caps)}</ol></section>
<section class="wrap visit"><div><h2>Visit the factory</h2><div class="prose"><p>Nanjing is in eastern China, about 270 km from Shanghai.</p><p>Customers are welcome for audits and technical discussions. Please contact us first to arrange a time.</p><p>{ADDR}</p></div><a class="btn dark" href="{mailto("Factory visit", ["Company:", "Preferred date:", "Number of visitors:", "", "What we would like to see:", ""])}">{MAIL}</a></div>{locator()}</section>'''
page("about.html", "About SUKE Acrylic | Sheet Manufacturer in Nanjing, China", "Nanjing Suke Photoelectric Technology Co., Ltd. has made extruded PMMA, PC and PS sheet since 2013, with capacity of about 240 tonnes a month.", b + cta(), [ORG], "about", "light", [("About", "about.html")])

# Small drawings for the tool tiles: sheets on a scale, bars, light scattering in a sheet, speech bubbles
TOOL_ART = {
 "weight-calculator": '<path class="g1" d="M160 38l92 34-92 34-92-34z"/><path class="g2" d="M68 72v9l92 34v-9zM252 72v9l-92 34v-9z"/><path class="g1" d="M160 60l92 34-92 34-92-34z"/><path class="g2" d="M68 94v9l92 34v-9zM252 94v9l-92 34v-9z"/><path class="ln" d="M56 156h208M96 156l-10 46h148l-10-46"/><text x="160" y="190" text-anchor="middle">kg</text>',
 "technical-data": '<path class="ln faint" d="M52 190h216M52 146h216M52 102h216M52 58h216"/><path class="g1" d="M72 62h30v128H72zM122 84h30v106h-30zM172 112h30v78h-30zM222 74h30v116h-30z"/><path class="g2" d="M72 150h30v40H72zM122 128h30v62h-30zM172 138h30v52h-30zM222 164h30v26h-30z"/>',
 "glossary": '<path class="g1" d="M150 34h22v160h-22z"/><path class="ln" d="M46 114h100"/><circle class="g2" cx="46" cy="114" r="11"/><path class="ln" d="M176 114h96M176 108l88-34M176 120l88 34M176 100l66-62M176 128l66 62"/>',
 "faq": '<path class="g2" d="M60 44h122a14 14 0 0 1 14 14v56a14 14 0 0 1-14 14H98l-24 22v-22H60a14 14 0 0 1-14-14V58a14 14 0 0 1 14-14z"/><path class="g1" d="M150 98h110a14 14 0 0 1 14 14v52a14 14 0 0 1-14 14h-8v22l-24-22h-78a14 14 0 0 1-14-14v-52a14 14 0 0 1 14-14z"/><text x="121" y="103" text-anchor="middle">?</text><path class="ln dk" d="M162 128h86M162 148h58"/>'}
tools = [("weight-calculator", "Weight calculator", "By size and thickness"), ("technical-data", "Technical data", "Every sheet in one table"), ("glossary", "Glossary", "Haze, LGP and other terms"), ("faq", "FAQ", "MOQ, lead time, samples")]
b = head("Resources", "Practical guides and tools for choosing, testing and ordering plastic sheet.") + f'''<section class="wrap"><div class="tools">{"".join(f"""<a href="{h}.html"><svg viewBox="0 0 320 232" aria-hidden="true">{TOOL_ART[h]}</svg><b>{t}</b><span>{d}</span></a>""" for h, t, d in tools)}</div></section><section class="wrap group"><h2>Guides</h2><div class="grid g2">{"".join(acard(a) for a in ARTS)}</div></section>'''
page("resources.html", "Guides and Tools for Acrylic Sheet | SUKE Acrylic", "Guides, a weight calculator, technical data and a glossary for buyers of acrylic, PC and PS sheet.", b + cta(), [ORG], "resources", "light", [("Resources", "resources.html")])
b = head("Blog", "How acrylic works, how it is used, and where the research is going.") + f'<section class="wrap"><div class="grid g2">{"".join(acard(a) for a in BLOG)}</div></section>'
page("blog.html", "Blog: Acrylic Science and Applications | SUKE Acrylic", "Plain-English articles on acrylic sheet: how it is made, recycled and used in new lighting and display technology.", b + cta(), [ORG], "blog", "light", [("Blog", "blog.html")])
for a in ARTS + BLOG:
    sec = "Blog" if a["kind"] == "blog" else "Resources"
    u = f'{a["kind"]}/{a["slug"]}.html'
    b = f'''<article class="wrap art"><p class="crumb"><a href="../{a["kind"]}.html">{sec}</a></p><h1>{e(a["title"])}</h1><p class="meta">SUKE Acrylic. Updated <time datetime="{a["date"]}">{a["date"]}</time></p><div class="art-img">{img(a["image"], "", "../", "92vw", False)}</div><div class="prose">{a["body"]}</div></article>
<section class="wrap group"><h2>Sheets in this guide</h2><div class="grid">{"".join(pcard(BY[s], "../") for s in a["products"][:3])}</div></section>'''
    page(u, f'{a["title"]} | SUKE Acrylic', a["summary"], b + cta("../"), [ORG, {"@type": "BlogPosting" if sec == "Blog" else "Article", "headline": a["title"], "description": a["summary"], "datePublished": a["date"], "dateModified": a["date"], "image": f'{SITE}/assets/img/{a["image"]}.webp', "author": {"@id": SITE + "/#org"}, "publisher": {"@id": SITE + "/#org"}, "mainEntityOfPage": f"{SITE}/{u}"}], a["kind"], "light", [(sec, a["kind"] + ".html"), (a["title"], u)], a["date"])

def spec(p, k): return next((v for n, v in p["specs"] + p["options"] if n in k), "Ask us")
rows = [[f'<a href="{p["slug"]}.html">{e(p["short"])}</a>', spec(p, ("Light transmittance", "Visible light transmission")), spec(p, ("Haze",)), spec(p, ("Density",)), spec(p, ("Refractive index",)), spec(p, ("Heat distortion temperature",)), spec(p, ("Thickness",))] for p in PRODUCTS]
page("technical-data.html", "Acrylic, PC and PS Sheet Technical Data | SUKE Acrylic", "Transmission, haze, density, refractive index and heat distortion temperature for every SUKE sheet.", head("Technical data", "Typical values for every SUKE sheet. Use them to shortlist, then ask for data on your exact grade.") + f'<section class="wrap">{table(rows, ["Sheet", "Transmission", "Haze", "Density", "Refractive index", "Heat distortion", "Thickness"])}<p class="note">All sheets: 1200 × 2440 mm standard or cut to size. Thickness tolerance within ±0.05 mm.</p></section>' + cta(), [ORG], "resources", "light", [("Resources", "resources.html"), ("Technical data", "technical-data.html")])
page("faq.html", "FAQ: MOQ, Lead Time and Samples | SUKE Acrylic", "Answers on minimum order, lead time, sizes, samples, outdoor use and processing for SUKE sheet.", head("Questions buyers ask", "If yours is not here, email " + f'<a href="mailto:{MAIL}">{MAIL}</a>.') + '<section class="wrap faq">' + "".join(f"<details{' open' if i < 2 else ''}><summary>{q}</summary><p>{a}</p></details>" for i, (q, a) in enumerate(FAQ)) + "</section>" + cta(), [ORG, {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}], "resources", "light", [("Resources", "resources.html"), ("FAQ", "faq.html")])
page("glossary.html", "Acrylic and Lighting Sheet Glossary | SUKE Acrylic", "Plain-English definitions of haze, light transmittance, LGP, prismatic and other sheet terms.", head("Glossary", "Terms you will meet when buying plastic sheet for light.") + '<section class="wrap"><dl class="gloss">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in GLOSSARY) + "</dl></section>" + cta(), [ORG], "resources", "light", [("Resources", "resources.html"), ("Glossary", "glossary.html")])
wt = [[f"{t} mm"] + [f"{1.2 * 2.44 * t * d:.1f} kg" for d in (1.19, 1.20, 1.05)] for t in (1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12)]
b = head("Sheet weight calculator", "Weight equals length × width × thickness × density. A standard 1200 × 2440 mm PMMA sheet weighs about 3.48 kg per millimetre.") + f'''<section class="wrap calc"><form id="calc"><label>Material<select name="d"><option value="1.19">PMMA (acrylic), 1.19 g/cm³</option><option value="1.2">Polycarbonate, 1.20 g/cm³</option><option value="1.05">Polystyrene, 1.05 g/cm³</option></select></label><label>Width, mm<input name="w" type="number" min="1" value="1200" inputmode="decimal"></label><label>Length, mm<input name="l" type="number" min="1" value="2440" inputmode="decimal"></label><label>Thickness, mm<input name="t" type="number" min="0.1" step="0.1" value="3" inputmode="decimal"></label><label>Sheets<input name="q" type="number" min="1" value="100" inputmode="numeric"></label></form>
<div class="res" aria-live="polite"><p>One sheet<b id="r1">10.5 kg</b></p><p>Whole order<b id="r2">1,045 kg</b></p><p>Sheets per tonne<b id="r3">95</b></p></div></section>
<section class="wrap"><h2>Weight of a 1200 × 2440 mm sheet</h2>{table(wt, ["Thickness", "PMMA", "Polycarbonate", "Polystyrene"])}<p class="note">Net sheet weight, without film, pallets or packaging.</p></section>'''
page("weight-calculator.html", "Acrylic Sheet Weight Calculator and Chart | SUKE Acrylic", "Calculate acrylic, polycarbonate and polystyrene sheet weight by size and thickness, with a chart for 1200 × 2440 mm sheet.", b + cta(), [ORG], "resources", "light", [("Resources", "resources.html"), ("Weight calculator", "weight-calculator.html")])

opt = "".join(f'<option value="{p["slug"]}" data-en="{e(p["name"])}">{e(p["name"])}</option>' for p in PRODUCTS)
inc = [("sheet", "Sheet", "or what it must do"), ("size", "Thickness and size", "for example 3 mm, 1200 × 2440"), ("pallet", "Quantity", "sheets or tonnes"), ("globe", "Destination", "country and port")]
b = f'''<section class="wrap mailus"><h1>Email us your project.</h1><div class="addr"><a href="{MAILTO}">{MAIL}</a><button class="btn line copy" data-copy="{MAIL}">Copy address</button></div><p>You will hear from us within 24 hours on working days.</p>
<ul class="icons dark-i">{"".join(f"<li>{ico(i)}<span><b>{a}</b>{c}</span></li>" for i, a, c in inc)}</ul></section>
<section class="wrap reach"><div><h2>Prefer to talk?</h2><dl class="opts"><div><dt>WhatsApp</dt><dd><a class="go" href="https://wa.me/{WA}" rel="noopener">{TEL_AU}</a><small>Australia</small></dd></div><div><dt>Phone</dt><dd class="tels"><span><a class="go" href="tel:{TEL_AU.replace(" ", "")}">{TEL_AU}</a><small>Australia</small></span><span><a class="go" href="tel:{TEL_CN.replace(" ", "")}">{TEL_CN}</a><small>China</small></span></dd></div><div><dt>Hours</dt><dd>Monday to Friday<br>8:30–17:30 Sydney time</dd></div><div><dt>Factory</dt><dd>{ADDR}<br><a class="go" href="{MAP_URL}" target="_blank" rel="noopener">Open in Google Maps</a></dd></div></dl></div>
<div id="sample"><h2>Request a sample</h2><p class="lead">We send samples to companies with a real product in mind. Tell us who you are and how you will use the sheet.</p>
<form id="quote" data-mail="{MAIL}" data-wa="{WA}"><p class="note full req">Fields marked <i>*</i> are required.</p><label><span>Company <i>*</i></span><input name="Company" autocomplete="organization" required></label><label><span>Company website or LinkedIn <i>*</i></span><input name="Website" autocomplete="url" required></label><label><span>Your name <i>*</i></span><input name="Name" autocomplete="name" required></label><label><span>Country <i>*</i></span><input name="Country" autocomplete="country-name" required></label><label class="full"><span>Sheet <i>*</i></span><select name="Product" required><option value="">Choose a sheet</option>{opt}</select></label><label class="full"><span>What will you use it for? <i>*</i></span><textarea name="Use" rows="3" required placeholder="The product you make, and where the sheet goes"></textarea></label><label><span>Thickness and size</span><input name="Size"></label><label><span>Likely order quantity</span><input name="Quantity"></label>
<div class="row full"><button class="btn dark" value="mail">Open as email</button><button class="btn line" value="wa">Open in WhatsApp</button></div><p class="note full">This fills in a message in your own email or WhatsApp. Press send there to reach us.</p></form></div></section>'''
page("contact.html", "Contact and Samples | SUKE Acrylic", "Email SUKE Acrylic about PMMA, PC and PS sheet, or request a sample for your company.", b, [ORG], "contact", "light", [("Contact", "contact.html")])
JOIN = mailto("Sales role: your name", ["Name:", "City and country:", "Languages:", "Industries and buyers you know:", "LinkedIn or CV link:", "How you would like to work with us:", ""])
fit = [("You know the buyers", "You have contacts among lighting, sign, display or plastics companies."), ("You know a market", "You live there, speak the language and understand how companies buy."), ("You follow through", "You reply quickly, ask good technical questions and stay with an order until it lands.")]
send = [("Where you are", "City, country and languages"), ("Who you know", "Industries and types of buyer"), ("Your background", "A CV or LinkedIn link"), ("How you want to work", "Employee, agent or distributor")]
b = head("Sell sheet with us.", "We are looking for sales people who can introduce SUKE acrylic, PC and PS sheet to buyers in their own market.", f'<div class="row"><a class="btn dark" href="{JOIN}">Email us about sales</a></div>') + f'''
<section class="wrap two"><h2>Who fits</h2><dl class="opts wideopts">{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in fit)}</dl></section>
<section class="wrap two"><h2>What to send</h2><dl class="opts wideopts">{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in send)}</dl></section>
<section class="cta"><div class="wrap"><h2>Know a market we should be in?</h2><p>Tell us about it. We agree the terms with each person before any work starts.</p><div class="row"><a class="btn dark" href="{JOIN}">Email us about sales</a></div></div></section>'''
page("careers.html", "Careers in Sales | SUKE Acrylic", "Work with SUKE Acrylic in sales. Introduce acrylic, PC and PS sheet made in Nanjing, China, to buyers in your market.", b, [ORG], "careers", "light", [("Careers", "careers.html")])
for f, t, d in [("privacy", "Privacy", "What SUKE Acrylic does with the details you send us."), ("terms", "Terms of use", "Terms for using the SUKE Acrylic website.")]:
    page(f + ".html", t + " | SUKE Acrylic", d, head(t, "Last updated 30 December 2026.") + f'<section class="wrap"><div class="prose">{(ROOT / "content" / (f + ".html")).read_text("utf8")}</div></section>', [ORG], "", "light", [(t, f + ".html")])
page("404.html", "Page not found | SUKE Acrylic", "Page not found.", head("This page is not here.", f'Go to the <a href="{SITE}/">home page</a> or <a href="{SITE}/products.html">products</a>.'), cls="light")
f = OUT / "404.html"; f.write_text(f.read_text("utf8").replace("<head>", f'<head><base href="{SITE}/">', 1).replace("<meta name=\"description\"", '<meta name="robots" content="noindex"><meta name="description"', 1), "utf8")

# ---------- Search engines and AI crawlers
pub = [p for p in PAGES if p[0] != "404.html"]
loc = lambda p, d="": f"{SITE}/{d}{'' if p == 'index.html' else p}"
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{loc(p, d)}</loc>{f'<lastmod>{m}</lastmod>' if m else ''}</url>\n" for d in ["", *(k + "/" for k in LANGS)] for p, _, _, m in pub) + "</urlset>\n", "utf8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", "utf8")
(OUT / "llms.txt").write_text("# SUKE Acrylic\n\n> Manufacturer of extruded PMMA (acrylic), polycarbonate and polystyrene sheet in Nanjing, China. Founded 2013. About 240 tonnes a month. MOQ 1 tonne standard, 3 tonnes custom. Lead time 12–20 days.\n\nEvery page below also exists in Spanish (/es/), French (/fr/), Japanese (/ja/) and Simplified Chinese (/zh/) under the same file name.\n\n## Pages\n\n" + "".join(f"- [{t.split(' | ')[0]}]({loc(p)}): {d}\n" for p, t, d, _ in pub), "utf8")
(OUT / ".nojekyll").write_text("")
print(f"Built {len(PAGES)} pages into docs/, each in {len(LANGS) + 1} languages")
for s, ks in MISSING.items(): print(f"NOT TRANSLATED ({', '.join(sorted(ks))}): {s}")
