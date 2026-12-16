# kit.py: shared components. Restyle via facts.PALETTE/FONTS and src/site.css; don't rewrite per client.
import json, html, re, os
from facts import *
E = html.escape
MAPS = f"https://www.google.com/maps?cid={CID}"
TEL = "tel:+1" + re.sub(r"\D", "", PHONE)[-10:]
DIMS = json.load(open("img/dims.json")) if os.path.exists("img/dims.json") else {}
_used = set()           # photo keys used on the current page (dup guard)

def page_reset(): _used.clear()

def img(k, sizes="(max-width:800px) 94vw, 46vw", eager=False, alt=None, cls=""):
    """Responsive WebP. Raises if the same photo repeats on one page."""
    if k in _used: raise SystemExit(f"DUPLICATE PHOTO on page: {k}")
    _used.add(k)
    d = DIMS.get(k, {"w": 1600, "h": 1067, "alt": ""})
    srcset = ", ".join(f"img/{k}-{w}.webp {w}w" for w in d.get("widths", [800, 1600]))
    big = d.get("widths", [800, 1600])[-1]
    a = E(alt if alt is not None else d.get("alt", ""))
    lz = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async" fetchpriority="low"'
    return (f'<img class="{cls}" src="img/{k}-{big}.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{d["w"]}" height="{d["h"]}" alt="{a}" {lz}>')

def wbr_email(e): return E(e).replace("@", "<wbr>@").replace(".", "<wbr>.")

ICONS = {
 "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
 "pin": '<path d="M12 22s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="10" r="2.5"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "check": '<path d="m5 12 4.5 4.5L19 7"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
 "close": '<path d="M6 6l12 12M18 6 6 18"/>',
 "google": '<path d="M21 12.2c0-.7-.1-1.3-.2-1.9H12v3.6h5.1a4.4 4.4 0 0 1-1.9 2.9v2.4h3.1c1.7-1.6 2.7-4 2.7-7z"/><path d="M12 21c2.6 0 4.7-.9 6.3-2.3l-3.1-2.4c-.9.6-2 .9-3.2.9-2.5 0-4.6-1.7-5.3-3.9H3.5v2.5A9 9 0 0 0 12 21z"/>',
}
def ic(n): return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[n]}</svg>'
def btn(label, href, icon=None, cls="btn", ext=False):
    t = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a class="{cls}" href="{href}"{t}>{ic(icon) if icon else ""}<span class="lbl">{label}</span></a>'

def logo():
    if LOGO_SVG: return f'<span class="logo-svg">{LOGO_SVG}</span>'
    w = E(SHORT).split(" ", 1)
    return f'<span class="wordmark"><b>{w[0]}</b>{(" <i>"+w[1]+"</i>") if len(w)>1 else ""}</span>'

def nav_items():
    items = [("index.html", "Home"), ("services.html", "Services"), ("about.html", "About")]
    if len(GALLERY) >= 8: items.append(("gallery.html", "Gallery"))
    if REVIEWS: items.append(("reviews.html", "Reviews"))
    if FAQ: items.append(("faq.html", "FAQ"))
    items.append(("contact.html", "Contact"))
    return items

def head(title, desc, path, schema):
    f = FONTS
    fam = "&".join("family=" + x.replace(" ", "+") + ":wght@400;500;600;700;800" for x in dict.fromkeys([f["display"], f["body"]]))
    og = f"{BASE}img/{HERO}-1600.webp"
    canon = BASE + ("" if path == "index.html" else path)
    pal = ";".join(f"--{k}:{v}" for k, v in PALETTE.items())
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{og}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{fam}&display=swap" rel="stylesheet">
<style>:root{{{pal};--fd:"{f["display"]}",Impact,sans-serif;--fb:"{f["body"]}",system-ui,sans-serif}}</style>
{(lambda d: f'<link rel="preload" as="image" href="img/{HERO}-{d["widths"][-1]}.webp" imagesrcset="' + ", ".join(f"img/{HERO}-{w}.webp {w}w" for w in d["widths"]) + '" imagesizes="100vw" fetchpriority="high">')(DIMS.get(HERO, {"widths": [800, 1600]})) if path == "index.html" else ""}
<link rel="stylesheet" href="assets/site.css">
{"".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schema)}
</head><body><a class="skip" href="#main">Skip to content</a><div class="progress" aria-hidden="true"></div>'''

def header(cur):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h==cur else ""}>{n}</a>' for h, n in nav_items())
    badge = '<span class="status" data-hours aria-live="polite"></span>' if HOURS else ""
    return f'''<header class="nav{" is-inner" if cur!="index.html" else ""}"><div class="nav-in">
<a class="brand" href="index.html" aria-label="{E(SHORT)} home">{logo()}</a>
<nav class="links" aria-label="Main">{links}</nav>
<div class="nav-cta">{badge}{btn(PHONE, TEL, "phone", "btn btn-sm")}</div>
<button class="burger" aria-expanded="false" aria-controls="mnav" aria-label="Menu">{ic("menu")}</button></div>
<div id="mnav" class="mnav" hidden><nav aria-label="Mobile">{links}</nav>{btn("Call "+PHONE, TEL, "phone")}</div></header>'''

def hours_rows():
    if HOURS == "24/7": return "<li><span>Every day</span><span>Open 24 hours</span></li>"
    if not HOURS: return ""
    names = dict(Mo="Monday", Tu="Tuesday", We="Wednesday", Th="Thursday", Fr="Friday", Sa="Saturday", Su="Sunday")
    def t(x):
        h, m = map(int, x.split(":")); return f'{(h%12) or 12}{":%02d"%m if m else ""} {"AM" if h<12 else "PM"}'
    got = {d: (a, b) for d, a, b in HOURS}
    return "".join(f'<li><span>{names[d]}</span><span>{t(got[d][0])} to {t(got[d][1])}</span></li>' if d in got else f'<li><span>{names[d]}</span><span>Closed</span></li>' for d in names)

def footer():
    links = "".join(f'<a href="{h}">{n}</a>' for h, n in nav_items())
    addr = f'{E(ADDRESS["street"])}<br>{E(ADDRESS["city"])}, {ADDRESS["region"]} {ADDRESS.get("zip","")}' if ADDRESS else f'Serving {E(CITY)}, {REGION}{" and nearby" if AREAS else ""}'
    mail = f'<a href="mailto:{EMAIL}">{wbr_email(EMAIL)}</a>' if EMAIL else ""
    hrs = f'<ul class="hours">{hours_rows()}</ul>' if HOURS else ""
    return f'''<footer class="foot"><div class="foot-big" aria-hidden="true">{E(SHORT)}</div><div class="wrap foot-grid">
<div><a class="brand" href="index.html">{logo()}</a><p class="addr">{ic("pin")}<span>{addr}</span></p>
<p><a href="{TEL}">{E(PHONE)}</a>{"<br>"+mail if mail else ""}</p>
<p><a class="gbp" href="{MAPS}" target="_blank" rel="noopener">{ic("google")}<span class="lbl">Find us on Google</span></a></p></div>
<nav aria-label="Footer">{links}</nav><div>{hrs}</div></div>
<p class="wrap legal">&copy; <span data-year></span> {E(NAME)}. Website design preview by RGWebD.</p></footer>
<div class="mbar">{btn("Call", TEL, "phone", "btn")}{btn("Directions" if ADDRESS else "Google", MAPS, "pin", "btn btn-ghost", True)}</div>
<aside class="preview-tab" aria-label="Design preview"><span>Design preview by RGWebD</span><button type="button" aria-label="Hide preview label">{ic("close")}</button></aside>
<div class="lb" hidden role="dialog" aria-modal="true" aria-label="Photo viewer"><button class="lb-x" aria-label="Close">{ic("close")}</button><button class="lb-p" aria-label="Previous">&#8249;</button><img alt=""><button class="lb-n" aria-label="Next">&#8250;</button></div>
<script>window.SITE={json.dumps(dict(hours=HOURS, tz=TZ))}</script><script src="assets/site.js" defer></script></body></html>'''

def sec_h(kicker, title, sub=""):
    return f'<div class="sec-h rv"><p class="kicker">{kicker}</p><h2 class="split">{title}</h2>{f"<p class=sub>{sub}</p>" if sub else ""}</div>'

def phero(kicker, h1, lede, photo):
    return f'''<section class="phero"><div class="phero-bg">{img(photo, "100vw", eager=True, alt="")}</div>
<div class="wrap phero-in"><p class="kicker">{kicker}</p><h1 class="split">{h1}</h1><p class="lede">{lede}</p>
<div class="row">{btn("Call "+PHONE, TEL, "phone", "btn mag")}</div></div></section>'''

def cta_band(title="Ready when you are.", sub=None):
    return f'''<section class="cta"><div class="wrap cta-in rv"><h2 class="split">{title}</h2><p>{sub or "Call "+E(SHORT)+" today."}</p>
<div class="row">{btn("Call "+PHONE, TEL, "phone", "btn mag")}{btn("Contact us", "contact.html", "arrow", "btn btn-ghost")}</div></div></section>'''

def biz_schema():
    s = {"@context": "https://schema.org", "@type": TYPE, "name": NAME, "url": BASE, "telephone": PHONE,
         "image": f"{BASE}img/{HERO}-1600.webp", "hasMap": MAPS, "sameAs": [MAPS] + SAMEAS}
    if EMAIL: s["email"] = EMAIL
    s["address"] = ({"@type": "PostalAddress", "streetAddress": ADDRESS["street"], "addressLocality": ADDRESS["city"], "addressRegion": ADDRESS["region"], "postalCode": ADDRESS.get("zip", ""), "addressCountry": "US"}
                    if ADDRESS else {"@type": "PostalAddress", "addressLocality": CITY, "addressRegion": REGION, "addressCountry": "US"})
    if AREAS: s["areaServed"] = [{"@type": "Place", "name": a} for a in AREAS]
    if GEO: s["geo"] = {"@type": "GeoCoordinates", "latitude": GEO[0], "longitude": GEO[1]}
    if HOURS == "24/7": s["openingHours"] = "Mo-Su 00:00-23:59"
    elif HOURS: s["openingHoursSpecification"] = [{"@type": "OpeningHoursSpecification", "dayOfWeek": {"Mo":"Monday","Tu":"Tuesday","We":"Wednesday","Th":"Thursday","Fr":"Friday","Sa":"Saturday","Su":"Sunday"}[d], "opens": a, "closes": b} for d, a, b in HOURS]
    if RATING and RCOUNT: s["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": RATING, "reviewCount": RCOUNT}
    if REVIEWS: s["review"] = [{"@type": "Review", "author": {"@type": "Person", "name": n}, "reviewBody": t} for n, t in REVIEWS[:8]]
    if OWNER: s["founder"] = {"@type": "Person", "name": OWNER}
    return s

def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i+1, "name": n, "item": BASE + p} for i, (n, p) in enumerate(items)]}
