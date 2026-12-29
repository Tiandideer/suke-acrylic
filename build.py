#!/usr/bin/env python3
"""Builds the SUKE Acrylic website into docs/. Run: python3 build.py"""
import json, re, sys
from html import escape as e
from pathlib import Path
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "content"))
from urllib.parse import quote
from products import PRODUCTS, FAQ, GLOSSARY
from languages import LANGS

# Change this one line when the real domain is connected.
SITE = "https://tiandideer.github.io/suke-acrylic"
MAIL, TEL_CN, TEL_AU, WA = "sales@suke-acrylic.com", "+86 153 6508 7585", "+61 411 984 116", "61411984116"
ADDR = "No. 8 Jielin Road, Huatang Community, Lulang Town, Jiangning District, Nanjing, Jiangsu Province, China"
OUT = ROOT / "docs"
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

def nav(r, here, lang="en"):
    item = lambda p: f'<a href="{r}{p["slug"]}.html"><img src="{r}assets/img/nav-{p["slug"]}.webp" width="56" height="56" alt="" loading="lazy"><span><b>{e(p["short"])}</b>{e(p["line"])}</span></a>'
    cols = "".join(f'<div><p>{s}</p>' + "".join(item(p) for p in PRODUCTS if p["series"] == s) + "</div>" for s in SERIES[:3])
    cols += '<div><p>PC and PS</p>' + "".join(item(p) for p in PRODUCTS if p["series"] in SERIES[3:]) + f'<a class="all" href="{r}products.html">View all products</a></div>'
    cur = LANGS[lang]["name"] if lang in LANGS else "English"
    langs = f'<a href="{r}index.html" lang="en" hreflang="en"{" aria-current=true" if lang == "en" else ""}>English</a>' + "".join(f'<a href="{r}{k}.html" lang="{l["tag"]}" hreflang="{l["tag"]}"{" aria-current=true" if k == lang else ""}>{l["name"]}</a>' for k, l in LANGS.items())
    links = "".join(f'<a href="{r}{h}.html"{" aria-current=page" if here == h else ""}>{t}</a>' for h, t in [("applications", "Applications"), ("resources", "Resources"), ("blog", "Blog"), ("about", "About")])
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="nav-in"><a class="brand" href="{r}index.html"><img src="{r}assets/img/logo.webp" width="42" height="32" alt=""><span>SUKE Acrylic</span></a>
<button class="burger" aria-expanded="false" aria-controls="menu" aria-label="Menu"><i></i><i></i></button>
<nav id="menu" aria-label="Main"><div class="dd"><button class="drop" aria-expanded="false" aria-controls="mega">Products</button><div class="mega" id="mega">{cols}</div></div>{links}<div class="dd lang"><button class="drop" aria-expanded="false" aria-controls="langs" aria-label="Language: {cur}"><svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="9" cy="9" r="7.2"/><path d="M1.8 9h14.4M9 1.8c4.4 4.6 4.4 9.8 0 14.4M9 1.8c-4.4 4.6-4.4 9.8 0 14.4"/></svg>{cur}</button><div class="langs" id="langs">{langs}</div></div></nav>
<a class="btn dark" href="{r}contact.html">Get a quote</a></div></header>'''

def footer(r):
    def col(t, ls): return f"<div><h2>{t}</h2>" + "".join(f'<a href="{h if ":" in h else r + h}">{x}</a>' for h, x in ls) + "</div>"
    return f'''<footer class="foot"><div class="wrap"><div class="cols"><img src="{r}assets/img/logo-white.webp" width="58" height="44" alt="SUKE Acrylic" loading="lazy">
{col("Products", [(p["slug"] + ".html", p["short"]) for p in PRODUCTS[:9]])}
{col("Materials", [("clear-pmma-sheet.html", "PMMA"), ("polycarbonate-pc-sheet.html", "Polycarbonate (PC)"), ("polystyrene-ps-sheet.html", "Polystyrene (PS)"), ("technical-data.html", "Compare all")])}
{col("Applications", [("applications.html#" + i, t) for i, t, *_ in APPS])}
{col("Resources", [("blog.html", "Blog"), ("resources.html", "Guides"), ("weight-calculator.html", "Weight calculator"), ("technical-data.html", "Technical data"), ("glossary.html", "Glossary"), ("faq.html", "FAQ")])}
{col("Company", [("about.html", "About"), ("contact.html", "Contact"), ("contact.html?type=sample", "Request samples"), (MAILTO, "Email sales")])}
</div><p class="big">The sheet that<br>shapes the light.</p>
<div class="legal"><p>Nanjing Suke Photoelectric Technology Co., Ltd.<br>{ADDR}</p><p>{TEL_CN}<br>{TEL_AU}</p><p>© 2026 SUKE Acrylic</p></div></div></footer>'''

ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "SUKE Acrylic", "legalName": "Nanjing Suke Photoelectric Technology Co., Ltd.", "url": SITE + "/", "logo": SITE + "/assets/img/favicon.png", "foundingDate": "2013", "email": MAIL, "telephone": TEL_CN,
       "description": "Manufacturer of extruded PMMA (acrylic), polycarbonate and polystyrene sheet in Nanjing, China.",
       "address": {"@type": "PostalAddress", "streetAddress": "No. 8 Jielin Road, Huatang Community, Lulang Town, Jiangning District", "addressLocality": "Nanjing", "addressRegion": "Jiangsu", "addressCountry": "CN"}}

def page(path, title, desc, body, ld=(), here="", cls="", crumbs=(), mod=None, lang="en"):
    r = "../" * path.count("/")
    url = f"{SITE}/{'' if path == 'index.html' else path}"
    g = list(ld)
    if crumbs:
        g.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}/{h}"} for i, (n, h) in enumerate([("Home", ""), *crumbs])]})
    alt = "".join(f'<link rel="alternate" hreflang="{t}" href="{SITE}/{h}">' for t, h in [("en", ""), ("x-default", "")] + [(l["tag"], k + ".html") for k, l in LANGS.items()]) if path == "index.html" or lang != "en" else ""
    script = json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("</", "<\\/") if g else ""
    html = f'''<!DOCTYPE html>
<html lang="{LANGS[lang]["tag"] if lang in LANGS else "en-AU"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">{alt}
<meta property="og:type" content="website"><meta property="og:site_name" content="SUKE Acrylic"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/assets/img/light-guide-about-2.webp">
<link rel="icon" href="{r}assets/img/favicon.png"><link rel="preload" href="{r}assets/fonts/archivo-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/style.css">{f'<script type="application/ld+json">{script}</script>' if script else ''}
<script>document.documentElement.classList.add("js")</script><script src="{r}assets/site.js" defer></script></head>
<body class="{cls}">{nav(r, here, lang)}
<main id="main">{body}</main>
{footer(r)}</body></html>'''
    f = OUT / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(html, "utf8")
    PAGES.append((path, title, desc, mod))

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
    return f'<section class="cta"><div class="wrap"><h2>{h}</h2><p>{p}</p><div class="row"><a class="btn dark" href="{MAILTO}">Email {MAIL}</a><a class="btn line" href="{r}contact.html?type=sample">Request samples</a></div></div></section>'
def pcard(p, r=""):
    return f'<a class="pcard" href="{r}{p["slug"]}.html">{img(p["img"] + "-" + p["cover"], p["name"], r, "(max-width:700px) 80vw, 30vw")}<span><b>{e(p["short"])}</b>{e(p["line"])}</span></a>'
def acard(a, r="", c=""):
    return f'<a class="acard {c}" href="{r}{a["kind"]}/{a["slug"]}.html">{img(a["image"], "", r)}<span><b>{e(a["title"])}</b>{e(a["summary"])}</span></a>'
def head(h, p, extra=""): return f'<div class="wrap phead"><h1>{h}</h1><p>{p}</p>{extra}</div>'
def table(rows, hd=None):
    t = f"<thead><tr>{''.join(f'<th>{x}</th>' for x in hd)}</tr></thead>" if hd else ""
    return f'<div class="table"><table>{t}<tbody>' + "".join("<tr><th>" + r[0] + "</th>" + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows) + "</tbody></table></div>"

# ---------- Home
LAB = [("clear-pmma-sheet", "Clear", "Up to 93%", "≤ 1%", "Every LED stays visible. Use it where you want to see through."),
       ("prismatic-pmma-sheet", "Prismatic", "High", "Low", "Tiny prisms bend the light and cut glare."),
       ("frosted-pmma-sheet", "Frosted", "60–90%", "40–95%", "The points soften into a gentle glow."),
       ("pmma-diffuser-sheet", "Diffuser", "40–85%", "95–98%", "The LEDs merge. Colour stays true."),
       ("opal-pmma-diffuser-sheet", "Opal", "40–50%", "95–99%", "One smooth surface. No visible source."),
       ("blue-light-reflective-pmma-sheet", "Blue tint", "80–90%", (400, 460), "Filters blue light and keeps colours natural."),
       ("blue-light-absorbing-pmma-sheet", "Amber tint", "", (400, 500), "Absorbs a wider band of blue light, with a warm tint.")]
def labdata(n, a, b):
    if isinstance(b, str): return f'<dl><div><dt>Transmission</dt><dd>{a}</dd></div><div><dt>{"Glare" if n == "Prismatic" else "Haze"}</dt><dd>{b}</dd></div></dl>'
    return f'<dl><div><dt>Filters</dt><dd>{b[0]}–{b[1]} nm</dd></div>' + (f"<div><dt>Transmission</dt><dd>{a}</dd></div>" if a else "") + f'</dl><div class="spec" aria-hidden="true"><i style="left:{(b[0] - 380) / 4:.0f}%;width:{(b[1] - b[0]) / 4:.0f}%"></i></div>'
steps = "".join(f'<article class="step" data-i="{i}"><h3>{n}</h3><p>{t}</p>{labdata(n, a, b)}<a href="{s}.html">See {n.lower()} sheet</a></article>' for i, (s, n, a, b, t) in enumerate(LAB))
orbit = ["pmma-diffuser-app-1", "light-guide-app-5", "clear-pmma-app-4", "coloured-pmma-app-2", "polycarbonate-pc-app-1", "opal-pmma-diffuser-app-2", "clear-pmma-app-2", "coloured-pmma-app-1", "pmma-diffuser-app-4", "light-guide-app-3"]
home = f'''<section class="hero"><video muted loop playsinline preload="none" poster="assets/media/hero-poster.webp" data-lg="assets/media/hero-1080.mp4" data-sm="assets/media/hero-540.mp4" aria-hidden="true"></video>
<div class="hero-t"><h1>The sheet that shapes the light.</h1><p>SUKE extrudes optical-grade PMMA, PC and PS sheet in Nanjing for lighting, display and signage makers worldwide.</p><div class="row"><a class="btn white" href="contact.html">Get a quote</a><a class="btn glass" href="products.html">View products</a></div></div>
<button class="vbtn" aria-label="Pause video" hidden></button></section>
<section class="lab" aria-labelledby="labh"><div class="lab-in"><div class="lab-head"><h2 id="labh">Same LEDs. Different sheet.</h2></div>
<div class="stage" aria-hidden="true"><div class="leds"></div><div class="sheet"><div class="leds in"></div><div class="veil"></div></div></div>
<div class="steps">{steps}</div><p class="note">Illustration of typical behaviour. Test a sample in your own fitting.</p></div></section>
<section class="stack navy"><div class="wrap"><h2 class="words">About 240 tonnes of sheet a month, from one extrusion plant in Nanjing.</h2>
<dl class="facts"><div><dt>Founded</dt><dd>2013</dd></div><div><dt>Thickness</dt><dd>1–12 mm</dd></div><div><dt>Standard sheet</dt><dd>1200 × 2440 mm</dd></div><div><dt>Lead time</dt><dd>12–20 days</dd></div></dl></div></section>
<section class="stack mist orbit"><div class="ring" aria-hidden="true">{"".join(img(n, "", "", "220px") for n in orbit)}</div>
<div class="orbit-t"><h2>One sheet for<br><span class="swap">{"".join(f"<i>{t.lower()}</i>" for _, t, *_ in APPS)}</span></h2><a class="btn dark" href="applications.html">See applications</a></div></section>
<section class="sec"><div class="wrap split"><h2>Eleven sheets, three materials.</h2><a class="more" href="products.html">View all products</a></div><div class="rail" tabindex="0" aria-label="Products">{"".join(pcard(p) for p in PRODUCTS)}</div></section>
<section class="sec"><div class="wrap order"><div class="order-img">{img("home-07", "Forklift loading palletised sheet into a shipping container")}</div><div><h2>From sample to container.</h2>
<ol><li><h3>Test a sample</h3><p>Check it in your own product before you commit.</p></li><li><h3>Fix the specification</h3><p>Minimum 1 tonne for standard sheet, 3 tonnes for custom.</p></li><li><h3>We extrude and inspect</h3><p>Thickness is monitored in line. Typical lead time is 12–20 days.</p></li><li><h3>We load and ship</h3><p>Film on both sides, packed on pallets, with export documents.</p></li></ol></div></div></section>
<section class="sec"><div class="wrap"><div class="split"><h2>Choose with confidence.</h2><a class="more" href="resources.html">View all resources</a></div><div class="bento">{"".join(acard(a, "", "abc"[i] if i < 3 else "") for i, a in enumerate(ARTS[:3]))}
<a class="tool" href="weight-calculator.html"><b>Sheet weight calculator</b><span>Work out sheet, order and container weight.</span><em>3.48 kg</em><small>per mm of thickness, standard PMMA sheet</small></a></div></div></section>{cta()}'''
page("index.html", "SUKE Acrylic | PMMA, PC and PS Sheet Manufacturer", "SUKE Acrylic extrudes optical-grade PMMA, polycarbonate and polystyrene sheet in Nanjing, China, for lighting, display and signage manufacturers.", home, [ORG, {"@type": "WebSite", "name": "SUKE Acrylic", "url": SITE + "/", "publisher": {"@id": SITE + "/#org"}}], cls="home")

# ---------- Products
body = head("Products", "Eleven extruded sheets in PMMA, polycarbonate and polystyrene. Most come in 1–12 mm, at 1200 × 2440 mm or cut to size.")
for s in SERIES[:3] + ["PC and PS"]:
    ps = [p for p in PRODUCTS if p["series"] == s or (s == "PC and PS" and p["series"] in SERIES[3:])]
    body += f'<section class="wrap group"><h2>{s}</h2><div class="grid">{"".join(pcard(p) for p in ps)}</div></section>'
page("products.html", "Acrylic, PC and PS Sheet Products | SUKE Acrylic", "Light guide plates, clear, coloured, frosted, diffuser, prismatic, opal and blue-light filtering PMMA sheet, plus PC and PS sheet.", body + cta(h="Not sure which sheet fits?", p="Describe the product you are making and we will suggest grades to sample."), [ORG], cls="light", crumbs=[("Products", "products.html")])
for p in PRODUCTS:
    gal = "".join(f'<li>{img(p["img"] + f"-about-{i}", p["name"] + f", view {i}", "", "(max-width:900px) 92vw, 50vw", i > 1)}</li>' for i in range(1, p["n"] + 1))
    rel = [q for q in PRODUCTS if q["series"] == p["series"] and q is not p] or []
    rel = (rel + [q for q in PRODUCTS if q["series"] in (SERIES[1], *SERIES[3:]) and q is not p and q not in rel])[:3]
    guide = [a for a in ARTS + BLOG if p["slug"] in a["products"]][:2]
    b = f'''<section class="wrap prod"><div class="gal"><ul>{gal}</ul></div><div class="prod-t"><p class="crumb"><a href="products.html">Products</a> / {p["series"]}</p><h1>{e(p["name"])}</h1><p class="answer">{e(p["answer"])}</p><p>{e(p["body"])}</p>
<dl class="opts">{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in p["options"])}</dl><div class="row"><a class="btn dark" href="contact.html?product={p["slug"]}">Get a quote</a><a class="btn line" href="contact.html?type=sample&amp;product={p["slug"]}">Request a sample</a></div></div></section>
<section class="wrap two"><h2>Why choose it</h2><dl class="feats">{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in p["features"])}</dl></section>
<section class="wrap"><h2>Where it is used</h2><div class="uses">{"".join(f'<figure>{img(p["img"] + f"-app-{i}", t)}<figcaption>{t}</figcaption></figure>' for i, t in p["apps"])}</div><p class="note">Images show typical applications.</p></section>
<section class="wrap two"><h2>Technical data</h2><div>{table(p["specs"])}<p class="note">Typical values, not a guaranteed specification. Ask for data on your grade.</p></div></section>'''
    if guide: b += f'<section class="wrap"><h2>Related guides</h2><div class="grid g2">{"".join(acard(a) for a in guide)}</div></section>'
    b += f'<section class="wrap group"><h2>Compare with</h2><div class="grid">{"".join(pcard(q) for q in rel)}</div></section>'
    ld = {"@type": "Product", "name": p["name"], "description": p["answer"], "category": p["series"], "image": f'{SITE}/assets/img/{p["img"]}-{p["cover"]}.webp', "url": f'{SITE}/{p["slug"]}.html', "brand": {"@type": "Brand", "name": "SUKE Acrylic"}, "manufacturer": {"@id": SITE + "/#org"}, "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in p["specs"] + p["options"]]}
    page(p["slug"] + ".html", f'{p["name"]} | SUKE Acrylic', p["answer"], b + cta(), [ORG, ld], cls="light", crumbs=[("Products", "products.html"), (p["name"], p["slug"] + ".html")])

# ---------- Applications, about, resources
b = head("Applications", "Start with what you are building, then pick the sheet.", '<p class="jump">' + "".join(f'<a href="#{i}">{t}</a>' for i, t, *_ in APPS) + "</p>")
for i, t, l, ps, ims, txt in APPS:
    b += f'<section class="wrap appl" id="{i}"><div class="split"><h2>{t}</h2><p>{l}</p></div><div class="trio">{"".join(f"<figure>{img(n, c)}<figcaption>{c}</figcaption></figure>" for n, c in ims)}</div><div class="two"><p>{txt}</p><p class="pl">{"".join(f"""<a href="{s}.html">{e(BY[s]["name"])}</a>""" for s in ps)}</p></div></section>'
page("applications.html", "Acrylic Sheet Applications | SUKE Acrylic", "Which acrylic, PC or PS sheet to use for lighting, signage, displays, architecture and protection.", b + '<p class="wrap note">Images show typical applications.</p>' + cta(), [ORG], "applications", "light", [("Applications", "applications.html")])

caps = [("Heating and melting", "Controlled heating melts the resin evenly, which keeps extrusion stable."), ("Forming and finishing", "The sheet is extruded and cooled to a smooth or textured surface."), ("Calibration and inspection", "Thickness is monitored in line as the sheet runs."), ("Stacking and packing", "Sheets are stacked by batch and packed on pallets for shipping.")]
b = head("Plastic sheet, made in Nanjing since 2013.", "Nanjing Suke Photoelectric Technology Co., Ltd. extrudes sheet for lighting, display and sign makers. Overseas, we trade as SUKE Acrylic.") + f'''
<div class="wrap wide">{img("factory", "The SUKE factory entrance in Nanjing", "", "95vw", False)}</div>
<section class="wrap two"><h2>What we do</h2><div class="prose"><p>We extrude PMMA sheet and also produce PC and PS sheet for industrial and optical use. Monthly capacity is about 240 tonnes.</p><p>Raw material comes from optical-grade suppliers such as Sumitomo and Mitsubishi. Batch control keeps thickness and optical performance consistent from one order to the next.</p><p>We export to North America, Europe and Japan, with long experience in full-container shipments.</p></div></section>
<section class="wrap two"><h2>How sheet is made</h2><ol class="proc">{"".join(f"<li><h3>{k}</h3><p>{v}</p></li>" for k, v in caps)}</ol></section>
<section class="wrap two"><h2>Visit the factory</h2><div class="prose"><p>Customers are welcome for audits and technical discussions. Please contact us first to arrange a time.</p><p>{ADDR}</p><p><a href="https://www.google.com/maps/search/?api=1&amp;query=Nanjing+Jiangning+Lulang+Jielin+Road+8" rel="noopener">Open in Google Maps</a></p></div></section>'''
page("about.html", "About SUKE Acrylic | Nanjing Sheet Manufacturer", "Nanjing Suke Photoelectric Technology Co., Ltd. has made extruded PMMA, PC and PS sheet since 2013, with capacity of about 240 tonnes a month.", b + cta(), [ORG], "about", "light", [("About", "about.html")])

tools = [("weight-calculator", "Weight calculator", "Sheet and order weight by material, size and thickness."), ("technical-data", "Technical data", "Every sheet compared in one table."), ("glossary", "Glossary", "Plain meanings for haze, LGP and other terms."), ("faq", "FAQ", "MOQ, lead time, samples and processing.")]
b = head("Resources", "Practical guides and tools for choosing, testing and ordering plastic sheet.") + f'<section class="wrap"><div class="grid g2">{"".join(acard(a) for a in ARTS)}</div></section><section class="wrap group"><h2>Tools and reference</h2><div class="tools">{"".join(f"""<a href="{h}.html"><b>{t}</b><span>{d}</span></a>""" for h, t, d in tools)}</div></section>'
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
page("technical-data.html", "Acrylic, PC and PS Sheet Technical Data | SUKE Acrylic", "Transmission, haze, density, refractive index and heat distortion temperature for every SUKE sheet.", head("Technical data", "Typical values for every SUKE sheet. Use them to shortlist, then ask for data on your exact grade.") + f'<section class="wrap">{table(rows, ["Sheet", "Transmission", "Haze", "Density", "Refractive index", "Heat distortion", "Thickness"])}<p class="note">All sheets: 1200 × 2440 mm standard or cut to size. Thickness tolerance within ±0.10 mm.</p></section>' + cta(), [ORG], "resources", "light", [("Resources", "resources.html"), ("Technical data", "technical-data.html")])
page("faq.html", "FAQ: MOQ, Lead Time and Samples | SUKE Acrylic", "Answers on minimum order, lead time, sizes, samples, outdoor use and processing for SUKE sheet.", head("Questions buyers ask", "If yours is not here, email " + f'<a href="mailto:{MAIL}">{MAIL}</a>.') + '<section class="wrap faq">' + "".join(f"<details{' open' if i < 2 else ''}><summary>{q}</summary><p>{a}</p></details>" for i, (q, a) in enumerate(FAQ)) + "</section>" + cta(), [ORG, {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}], "resources", "light", [("Resources", "resources.html"), ("FAQ", "faq.html")])
page("glossary.html", "Acrylic and Lighting Sheet Glossary | SUKE Acrylic", "Plain-English definitions of haze, light transmittance, LGP, prismatic and other sheet terms.", head("Glossary", "Terms you will meet when buying plastic sheet for light.") + '<section class="wrap"><dl class="gloss">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in GLOSSARY) + "</dl></section>" + cta(), [ORG], "resources", "light", [("Resources", "resources.html"), ("Glossary", "glossary.html")])
wt = [[f"{t} mm"] + [f"{1.2 * 2.44 * t * d:.1f} kg" for d in (1.19, 1.20, 1.05)] for t in (1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12)]
b = head("Sheet weight calculator", "Weight equals length × width × thickness × density. A standard 1200 × 2440 mm PMMA sheet weighs about 3.48 kg per millimetre.") + f'''<section class="wrap calc"><form id="calc"><label>Material<select name="d"><option value="1.19">PMMA (acrylic), 1.19 g/cm³</option><option value="1.2">Polycarbonate, 1.20 g/cm³</option><option value="1.05">Polystyrene, 1.05 g/cm³</option></select></label><label>Width, mm<input name="w" type="number" min="1" value="1200" inputmode="decimal"></label><label>Length, mm<input name="l" type="number" min="1" value="2440" inputmode="decimal"></label><label>Thickness, mm<input name="t" type="number" min="0.1" step="0.1" value="3" inputmode="decimal"></label><label>Sheets<input name="q" type="number" min="1" value="100" inputmode="numeric"></label></form>
<div class="res" aria-live="polite"><p>One sheet<b id="r1">10.5 kg</b></p><p>Whole order<b id="r2">1,045 kg</b></p><p>Sheets per tonne<b id="r3">95</b></p></div></section>
<section class="wrap"><h2>Weight of a 1200 × 2440 mm sheet</h2>{table(wt, ["Thickness", "PMMA", "Polycarbonate", "Polystyrene"])}<p class="note">Net sheet weight, without film, pallets or packaging.</p></section>'''
page("weight-calculator.html", "Acrylic Sheet Weight Calculator and Chart | SUKE Acrylic", "Calculate acrylic, polycarbonate and polystyrene sheet weight by size and thickness, with a chart for 1200 × 2440 mm sheet.", b + cta(), [ORG], "resources", "light", [("Resources", "resources.html"), ("Weight calculator", "weight-calculator.html")])

opt = "".join(f'<option value="{p["slug"]}">{e(p["name"])}</option>' for p in PRODUCTS)
b = f'''<section class="wrap contact"><div><h1>Get a quote</h1><p>Tell us the sheet, thickness and quantity. We reply within 24 hours on working days.</p><dl class="opts"><div><dt>Email</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div><div><dt>WhatsApp</dt><dd><a href="https://wa.me/{WA}" rel="noopener">{TEL_AU}</a></dd></div><div><dt>China</dt><dd><a href="tel:{TEL_CN.replace(" ", "")}">{TEL_CN}</a></dd></div><div><dt>Hours</dt><dd>Monday to Friday, 8:30–17:30 (UTC+8)</dd></div><div><dt>Factory</dt><dd>{ADDR}</dd></div></dl></div>
<form id="quote" data-mail="{MAIL}" data-wa="{WA}"><label>I need<select name="Request"><option value="quote">A quote</option><option value="sample">Samples</option><option value="advice">Help choosing</option></select></label><label>Product<select name="Product"><option value="">Not sure yet</option>{opt}</select></label><label>Thickness and size<input name="Size" placeholder="3 mm, 1200 × 2440 mm"></label><label>Quantity<input name="Quantity" placeholder="1 tonne, or 100 sheets"></label><label>Your name<input name="Name" autocomplete="name" required></label><label>Company<input name="Company" autocomplete="organization"></label><label class="full">Country and destination port<input name="Destination"></label><label class="full">What are you making?<textarea name="Details" rows="4"></textarea></label>
<div class="row full"><button class="btn dark" value="mail">Open as email</button><button class="btn line" value="wa">Open in WhatsApp</button></div><p class="note full" role="status">This opens your own email or WhatsApp with the details filled in. Nothing is sent until you press send there.</p></form></section>'''
page("contact.html", "Get a Quote or Sample | SUKE Acrylic", "Request a quote or samples of PMMA, PC and PS sheet from SUKE Acrylic by email or WhatsApp.", b, [ORG], "contact", "light", [("Contact", "contact.html")])
for k, l in LANGS.items():
    cards = "".join(f'<a class="pcard" href="{p["slug"]}.html" hreflang="en">{img(p["img"] + "-" + p["cover"], n, "", "(max-width:700px) 45vw, 30vw")}<span><b>{n}</b>{t}</span></a>' for p, n, t in zip(PRODUCTS, l["names"], l["lines"], strict=True))
    b = f'''{head(l["h1"], l["intro"], f'<div class="row"><a class="btn dark" href="mailto:{MAIL}">{l["mail"]}</a><a class="btn line" href="contact.html">{l["quote"]}</a></div>')}
<section class="wrap two"><h2>{l["facts"]}</h2><dl class="opts wideopts">{"".join(f"<div><dt>{a}</dt><dd>{c}</dd></div>" for a, c in l["f"])}</dl></section>
<section class="wrap group"><h2>{l["prod"]}</h2><p class="note up">{l["en"]}</p><div class="grid">{cards}</div></section>
<section class="wrap two"><h2>{l["order"]}</h2><ol class="prose">{"".join(f"<li>{x}</li>" for x in l["s"])}</ol></section>
<section class="cta"><div class="wrap"><h2>{l["ask"]}</h2><div class="row mt"><a class="btn dark" href="mailto:{MAIL}">{MAIL}</a><a class="btn line" href="https://wa.me/{WA}" rel="noopener">WhatsApp</a></div></div></section>'''
    page(k + ".html", f'{l["title"]} | SUKE Acrylic', l["intro"], b, [ORG], "", "light", lang=k)
page("404.html", "Page not found | SUKE Acrylic", "Page not found.", head("This page is not here.", f'Go to the <a href="{SITE}/">home page</a> or <a href="{SITE}/products.html">products</a>.'), cls="light")
f = OUT / "404.html"; f.write_text(f.read_text("utf8").replace("<head>", f'<head><base href="{SITE}/">', 1).replace("<meta name=\"description\"", '<meta name="robots" content="noindex"><meta name="description"', 1), "utf8")

# ---------- Search engines and AI crawlers
pub = [p for p in PAGES if p[0] != "404.html"]
loc = lambda p: f"{SITE}/{'' if p == 'index.html' else p}"
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{loc(p)}</loc>{f'<lastmod>{m}</lastmod>' if m else ''}</url>\n" for p, _, _, m in pub) + "</urlset>\n", "utf8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", "utf8")
(OUT / "llms.txt").write_text("# SUKE Acrylic\n\n> Manufacturer of extruded PMMA (acrylic), polycarbonate and polystyrene sheet in Nanjing, China. Founded 2013. About 240 tonnes a month. MOQ 1 tonne standard, 3 tonnes custom. Lead time 12–20 days.\n\n## Pages\n\n" + "".join(f"- [{t.split(' | ')[0]}]({loc(p)}): {d}\n" for p, t, d, _ in pub), "utf8")
(OUT / ".nojekyll").write_text("")
print(f"Built {len(PAGES)} pages into docs/")
