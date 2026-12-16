# build.py: renders the whole site into ./site from facts.py + kit.py. Run: python3 build.py
import os, re, glob, shutil, json
from kit import *

def doc(path, title, desc, body, schema=(), crumb=None):
    page_reset()
    sch = [biz_schema()] + list(schema) + ([crumbs([("Home", "")] + crumb)] if crumb else [])
    hold = ("""<script>(()=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;try{if(sessionStorage.getItem('rgIntro'))return}catch(e){}
const held=[];const hold=img=>{if(img.dataset.held||!img.hasAttribute('src')||img.closest('.hero'))return;img.dataset.held=1;if(img.hasAttribute('srcset')){img.dataset.hs=img.getAttribute('srcset');img.removeAttribute('srcset')}img.dataset.hsrc=img.getAttribute('src');img.removeAttribute('src');held.push(img)};
const mo=new MutationObserver(ms=>{for(const m of ms)for(const n of m.addedNodes){if(n.nodeType!==1)continue;if(n.tagName==='IMG'&&n.getAttribute('loading')==='lazy')hold(n);n.querySelectorAll&&n.querySelectorAll('img[loading=lazy]').forEach(hold)}});
mo.observe(document.documentElement,{childList:true,subtree:true});let released=false;
const rel=()=>{if(released)return;released=true;mo.disconnect();held.forEach(i=>{if(i.dataset.hs)i.setAttribute('srcset',i.dataset.hs);i.setAttribute('src',i.dataset.hsrc)})};
document.addEventListener('intro:done',rel,{once:true});addEventListener('load',()=>setTimeout(rel,1500));setTimeout(rel,12000)})();</script>""" if path == "index.html" and INTRO else "")
    return (head(title, desc, path, sch) + hold + header(path) + f'<main id="main">{body}</main>' + footer())


# ================= Sydonie Mansion venue pages (custom for this build) =================
import kit
def _nav():
    return [("index.html","Home"),("estate.html","The Estate"),("weddings.html","Weddings"),("tours.html","Historic Tours"),
            ("about.html","Our Story"),("gallery.html","Gallery"),("reviews.html","Reviews"),("faq.html","FAQ"),("contact.html","Contact")]
kit.nav_items = _nav
kit.REVIEWS = [(n, t) for n, s, t in REVIEWS]
TOUR_TEL = "tel:+1" + re.sub(r"\D", "", TOUR_PHONE)[-10:]
def _header(cur):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h==cur else ""}>{n}</a>' for h, n in _nav())
    return f'''<header class="nav{" is-inner" if cur!="index.html" else ""}"><div class="nav-in">
<a class="brand" href="index.html" aria-label="{E(SHORT)} home">{logo()}</a>
<nav class="links" aria-label="Main">{links}</nav>
<div class="nav-cta">{btn(PHONE, TEL, "phone", "btn btn-sm btn-ghost sm-call")}{btn("Book a Tour", "contact.html#tour", None, "btn btn-sm sm-book")}</div>
<button class="burger" aria-expanded="false" aria-controls="mnav" aria-label="Menu">{ic("menu")}</button></div>
<div id="mnav" class="mnav" hidden><nav aria-label="Mobile">{links}</nav>{btn("Book a Tour", "contact.html#tour", "arrow")}{btn("Call "+PHONE, TEL, "phone", "btn btn-ghost")}</div></header>'''
kit.header = _header
header = _header

ARCH_SVG = '<svg class="sm-archline" viewBox="0 0 200 260" aria-hidden="true" preserveAspectRatio="none"><path d="M6 258V104C6 48 48 6 100 6s94 42 94 98v154" fill="none" stroke="currentColor" stroke-width="2" vector-effect="non-scaling-stroke"/><path d="M18 258V106C18 57 55 18 100 18s82 39 82 88v152" fill="none" stroke="currentColor" stroke-width="1" opacity=".55" vector-effect="non-scaling-stroke"/></svg>'
STAR = '<svg class="sm-star" viewBox="0 0 40 40" aria-hidden="true"><path d="M20 2l4.2 9.8L34 6l-3.8 10L40 20l-9.8 4.2L34 34l-10-3.8L20 40l-4.2-9.8L6 34l3.8-10L0 20l9.8-4.2L6 6l10 3.8z" fill="currentColor"/></svg>'

def vbtns(light=False):
    return f'<div class="row">{btn("Book a Tour", "contact.html#tour", "arrow", "btn mag")}{btn("Call "+PHONE, TEL, "phone", "btn btn-ghost")}</div>'

def vhero(kicker, h1, lede, photo, sr=None):
    srh = f'<span class="sr">{E(sr)}</span>' if sr else ""
    return f'''<section class="phero sm-phero"><div class="phero-bg">{img(photo, "100vw", eager=True, alt="")}</div><div class="sm-phero-arch" aria-hidden="true">{ARCH_SVG}</div>
<div class="wrap phero-in"><p class="kicker">{kicker}</p><h1 class="split">{h1}</h1>{srh}<p class="lede">{lede}</p>{vbtns()}</div></section>'''

def vcta(title="Come see Sydonie for yourself.", sub="Tours of the estate are by appointment. Call to plan your visit and receive pricing."):
    return f'''<section class="cta sm-cta"><div class="sm-cta-bg">{img("p05", "100vw", alt="")}</div><div class="wrap cta-in rv"><p class="kicker">By appointment only</p><h2 class="split">{title}</h2><p>{sub}</p>
<div class="row">{btn("Book a Tour", "contact.html#tour", "arrow", "btn mag")}{btn("Call "+PHONE, TEL, "phone", "btn btn-ghost")}</div></div></section>'''

def split(photo, kicker, title, paras, flip=False, tone="", extra="", alt=None, cid=None):
    ps = "".join(f"<p>{p}</p>" for p in paras)
    i = f' id="{cid}"' if cid else ""
    return f'''<section class="sm-split {tone}{" flip" if flip else ""}"{i}><div class="wrap sm-split-in"><div class="sm-split-ph rv">{img(photo, "(max-width:820px) 94vw, 50vw", alt=alt)}</div>
<div class="sm-split-tx rv"><p class="kicker">{kicker}</p><h2>{title}</h2>{ps}{extra}</div></div></section>'''

def band(photo, line=None):
    t = f'<p class="sm-band-line rv">{line}</p>' if line else ""
    return f'<section class="sm-band"><div class="sm-band-bg" data-par2>{img(photo, "100vw", alt="")}</div>{t}</section>'

def laurels(tone="sm-tile"):
    items = "".join(f'<li class="rv"><svg class="sm-laurel" viewBox="0 0 120 120" aria-hidden="true"><path d="M60 108c-22-6-40-26-40-52M60 108c22-6 40-26 40-52" fill="none" stroke="currentColor" stroke-width="2"/>' + "".join(f'<ellipse cx="{20+i*3.2:.1f}" cy="{56+i*7:.1f}" rx="4" ry="9" transform="rotate({-40+i*8} {20+i*3.2:.1f} {56+i*7:.1f})" fill="currentColor"/><ellipse cx="{100-i*3.2:.1f}" cy="{56+i*7:.1f}" rx="4" ry="9" transform="rotate({40-i*8} {100-i*3.2:.1f} {56+i*7:.1f})" fill="currentColor"/>' for i in range(6)) + f'</svg><b>{y}</b><span>{E(n)}</span><small>{E(s)}</small></li>' for n, y, s in AWARDS)
    return f'''<section class="sm-awards {tone}"><div class="wrap"><div class="sec-h rv"><p class="kicker">Award-winning</p><h2 class="split">Four-time Couples&rsquo; Choice Award winner</h2>
<p class="sub">Honored by WeddingWire in {AWARDS[0][1]}, {AWARDS[1][1]}, {AWARDS[2][1]} and {AWARDS[3][1]}, thanks to the recommendations of the couples who married here. Rated {WW_RATING} out of 5 across {WW_COUNT} WeddingWire reviews, and recommended by 98% of couples.</p></div><ul class="sm-laurels">{items}</ul></div></section>'''

def rev_cards(items, cls="sm-revs"):
    return f'<div class="{cls}">' + "".join(f'<figure class="rev-card rv"><div class="sm-stars" aria-label="5 out of 5 stars">{"".join(ic("star") for _ in range(5))}</div><blockquote>&ldquo;{E(t)}&rdquo;</blockquote><p class="who">{E(n)} &middot; {E(s)} review</p></figure>' for n, s, t in items) + "</div>"

def rev_band():
    slides = "".join(f'<figure class="rev"><div class="sm-stars" aria-hidden="true">{"".join(ic("star") for _ in range(5))}</div><blockquote>&ldquo;{E(t)}&rdquo;</blockquote><p class="who">{E(n)} &middot; {E(s)} review</p></figure>' for n, s, t in REVIEWS[:6])
    return f'''<section class="sec sm-revband"><div class="wrap">{sec_h("Kind words", "Love letters to Sydonie")}<div class="car" data-car>{slides}</div>
<div class="row"><a class="btn btn-ghost" href="{MAPS}" target="_blank" rel="noopener">{ic("google")}<span class="lbl">{RATING} on Google &middot; read all {RCOUNT} reviews</span></a>{btn("More reviews", "reviews.html", "arrow", "btn")}</div></div></section>'''

ARCH_SETTINGS = [
  ("a1", "The Ceremony", "Under the oaks", "Start the day with a romantic ceremony under the shade of old-growth live oaks covered in Spanish moss."),
  ("a2", "Cocktail Hour", "The courtyard", "The inner courtyard is lush with natural foliage, with a covered porch and covered walkways for guests to mingle, relax and enjoy."),
  ("a3", "The Reception", "The grand porch", "A seated reception on the massive porch and dance floor area, set and styled with your own decor and seating."),
  ("a4", "Tented Celebrations", "The front lawn", "The front lawn has plenty of open space for a tented reception, with picturesque views of Lake Minore."),
  ("a5", "After Dark", "Under the lights", "As evening falls, string lights glow across the grounds of this 1883 estate."),
]
def signature():
    imgs = "".join(f'<div class="sm-arch-img{" on" if i==0 else ""}" data-i="{i}">{img(k, "(max-width:820px) 80vw, 460px", alt=E(t2))}</div>' for i, (k, t1, t2, d) in enumerate(ARCH_SETTINGS))
    tabs = "".join(f'<button type="button" class="sm-arch-tab{" on" if i==0 else ""}" data-i="{i}" aria-pressed="{"true" if i==0 else "false"}"><span class="sm-arch-n">{i+1:02d}</span><span><b>{E(t2)}</b><small>{E(t1)}</small></span></button>' for i, (k, t1, t2, d) in enumerate(ARCH_SETTINGS))
    texts = "".join(f'<div class="sm-arch-txt{" on" if i==0 else ""}" data-i="{i}"><p class="kicker">{E(t1)}</p><h3>{E(t2)}</h3><p>{E(d)}</p></div>' for i, (k, t1, t2, d) in enumerate(ARCH_SETTINGS))
    return f'''<section class="sm-arch-sec sm-tile" id="the-day"><div class="wrap">
<div class="sec-h rv"><p class="kicker">Through the arch</p><h2 class="split">One estate, every moment of the day</h2><p class="sub">Sydonie was fashioned after the Alhambra in Spain. Step through its arch and choose a setting.</p></div>
<div class="sm-arch" data-arch><div class="sm-arch-frame rv"><div class="sm-arch-win">{imgs}</div>{ARCH_SVG}<span class="sm-arch-key" aria-hidden="true">{STAR}</span></div>
<div class="sm-arch-side rv"><div class="sm-arch-tabs" role="group" aria-label="Choose a setting">{tabs}</div><div class="sm-arch-texts" aria-live="polite">{texts}</div>
<div class="row">{btn("Plan your day", "weddings.html", "arrow", "btn")}</div></div></div></div></section>'''

def stats_sec():
    return "<section class='stats sm-stats'><div class='wrap stats-in'>" + "".join(f'<div class="stat rv"><b class="count" data-to="{v}">{v}</b>{s}<span>{E(l)}</span></div>' for v, s, l in STATS) + "</div></section>"

def gate_intro():
    door = lambda side: f'<div class="intro-{side} sm-door"><svg class="sm-door-art" viewBox="0 0 100 200" preserveAspectRatio="none" aria-hidden="true"><path d="{"M100 196H14V70C14 36 50 12 100 10" if side=="a" else "M0 196H86V70C86 36 50 12 0 10"}" fill="none" stroke="currentColor" stroke-width=".8" vector-effect="non-scaling-stroke"/><path d="{"M100 186H24V74C24 46 54 24 100 22" if side=="a" else "M0 186H76V74C76 46 46 24 0 22"}" fill="none" stroke="currentColor" stroke-width=".5" opacity=".6" vector-effect="non-scaling-stroke"/></svg></div>'
    return f'''<div class="intro intro-curtain sm-gates" hidden aria-hidden="true">{door("a")}{door("b")}
<div class="intro-mark sm-mark"><span class="sm-mark-in"><small>Est. 1883</small><b>Sydonie</b><i>Mount Dora, Florida</i></span></div><span class="intro-line"></span></div>'''

def home():
    hero = f'''<section class="hero"><div class="hero-bg" data-par>{img(HERO, "100vw", eager=True, alt="")}</div><div class="hero-shade"></div>
<div class="streak" aria-hidden="true"></div>
<div class="wrap hero-in"><p class="kicker">{KICKER}</p><h1 class="split">{H1.replace("|","<br>")}</h1><p class="lede">{LEDE}</p>
{vbtns()}
<div class="sm-chips"><a class="chip" href="{MAPS}" target="_blank" rel="noopener">{ic("star")}<span class="lbl"><b>{RATING}</b> on Google &middot; {RCOUNT} reviews</span></a>
<a class="chip" href="reviews.html">{STAR}<span class="lbl">Couples&rsquo; Choice Award {AWARDS[0][1]}&ndash;{AWARDS[-1][1]}</span></a></div></div></section>'''
    marq = f'<div class="marq" aria-hidden="true"><div class="marq-t">{"".join(f"<span>{E(w)}</span>" for w in MARQUEE*4)}</div></div>'
    story = split("p04", "Our history", "Once called the most significant residence in Florida",
        ["Established in 1883 and remodeled by famous architect Grosvenor Atterbury in 1903, Sydonie was built as the winter retreat of James Laughlin, owner of J&amp;L Steel in Pittsburgh. With 42 rooms and over 22 thousand square feet, she reflects an era of craftsmanship difficult to find in modern homes.",
         "Built in the Mediterranean Revival and Asian styles and designed after the Alhambra in Spain, Sydonie once sat on a 9,000-acre preserve with sculptured gardens of rare plants from around the world, citrus groves, a dairy farm, a power plant and even a bowling alley."],
        tone="sm-dark", extra=f'<div class="row">{btn("Read our story", "about.html", "arrow", "btn")}</div>', alt="Aerial view of the Sydonie estate")
    cards = [("estate.html", "g02", "The Estate", "Oaks, courtyard, porch and lawn: the settings of your day."),
             ("weddings.html", "g08", "Weddings", "Your day, from getting ready to the last dance, plus pricing."),
             ("tours.html", "g17", "Historic Tours", "A 75-minute guided walk through the restored mansion.")]
    ch = "".join(f'''<a class="card tilt rv sm-card" href="{h}">{img(k, "(max-width:820px) 94vw, 30vw", alt=t)}<div class="card-b"><h3>{t}</h3><p>{d}</p><span class="more">{ic("arrow")}</span></div></a>''' for h, k, t, d in cards)
    teaser = f'<section class="sec sm-paper"><div class="wrap">{sec_h("Explore", "Step inside Sydonie")}<div class="cards">{ch}</div></div></section>'
    body = gate_intro() + hero + marq + signature() + stats_sec() + story + laurels() + teaser + rev_band() + vcta()
    return doc("index.html", f"{SHORT} | Historic Wedding Venue in Mount Dora, FL", "Sydonie Mansion is an award-winning historic wedding and event venue in Mount Dora, Florida: an 1883 estate on Lake Minore with oak-shaded ceremonies, a garden courtyard and historic tours.", body)

def estate():
    feats = ["Garden", "Historic building", "Mansion", "Museum", "Waterfront", "Covered outdoor spaces", "Uncovered outdoor spaces", "Two get-ready rooms", "Catering kitchen", "Tables, chairs and lighting", "Parking", "Wheelchair access", "Pet-friendly", "Wi-Fi"]
    fl = "".join(f"<li>{STAR}<span>{E(x)}</span></li>" for x in feats)
    body = (vhero("The Estate", "Old Florida charm,<br>Alhambra grace.", "Sydonie drops you back in time with historic structures and a beautiful setting on the north shore of Lake Minore.", "p02", sr="The estate and its spaces")
        + split("g02", "The ceremony", "Under the old live oaks", ["Hold your ceremony under the shade of old-growth oak trees covered in Spanish moss, with the mansion&rsquo;s stunning architecture and lush gardens creating a picture-perfect scene."], tone="sm-paper", alt="Ceremony chairs beneath a live oak")
        + split("g01", "Cocktail hour", "The secret-garden courtyard", ["Wander through the courtyard overflowing with flowers and greenery, a vibrant oasis that feels like stepping into a secret garden. A covered porch and several covered walkways give guests room to mingle, relax and enjoy."], flip=True, tone="sm-dark", alt="The courtyard fountain")
        + band("p13", "From intimate elopements to grand celebrations")
        + split("g03", "The reception", "The grand porch and dance floor", ["Enjoy a seated reception on the massive porch and dance floor area. Every space at Sydonie can be personalized with your own decor and seating arrangements."], tone="sm-terra", alt="Reception tables on the porch")
        + split("g05", "Tented celebrations", "The front lawn on Lake Minore", ["The front lawn has plenty of open space for a tented reception, with picturesque views of Lake Minore."], flip=True, tone="sm-paper", alt="Reception tables on the lawn")
        + split("g22", "Getting ready", "Two get-ready rooms", ["Two get-ready rooms, including the bridal suite, are part of every package, along with a catering kitchen on site."], tone="sm-dark", alt="Bride in the Princess Room")
        + f'<section class="sec sm-tile"><div class="wrap">{sec_h("At a glance", "What the estate offers")}<ul class="sm-feats">{fl}</ul></div></section>'
        + vcta())
    return doc("estate.html", f"The Estate | {SHORT}, Mount Dora", "Explore Sydonie Mansion's ceremony oaks, garden courtyard, grand porch and Lake Minore lawn in Mount Dora, Florida.", body, crumb=[("The Estate", "estate.html")])

def weddings():
    steps = "".join(f'<li class="rv"><span class="dot"></span><span class="sm-step-n">{i+1:02d}</span><h3>{E(t)}</h3><p>{E(x)}</p></li>' for i, (t, x) in enumerate(PROCESS))
    inc = ["Up to 10 hours of rental time, plus a rehearsal", "Tables and chairs", "Set-up and take-down", "Event staff", "Two get-ready rooms, including the bridal suite", "Clean-up", "Parking"]
    incl = "".join(f"<li>{ic('check')}<span>{E(x)}</span></li>" for x in inc)
    events = "".join(f'<li class="rv">{img(s["photo"], "(max-width:820px) 46vw, 15vw", alt=s["name"])}<h3>{E(s["name"])}</h3><p>{E(s["short"])}</p></li>' for s in SERVICES[:5])
    price = f'''<section class="sec sm-dark" id="pricing"><div class="wrap two"><div class="rv">{sec_h("Pricing", "Site fees")}<p>Starting site fees for ceremonies and receptions. Reach out for customized pricing and package details.</p><ul class="inc sm-inc-light">{incl}</ul></div>
<div class="sm-price rv"><div class="sm-price-row"><span>Peak season<small>September through June</small></span><b>$8,500</b></div>
<div class="sm-price-row"><span>Off-peak season<small>Ceremony and reception</small></span><b>$7,200</b></div>
<div class="sm-price-row"><span>Bar service<small>Per person</small></span><b>$28</b></div>
<p class="sm-price-note">Starting prices for ceremonies and receptions. Celebrations from 2 to 150 guests.</p>{btn("Request pricing", "contact.html#tour", "arrow", "btn")}</div></div></section>'''
    body = (vhero("Weddings &amp; Events", "A fairytale<br>setting.", "Step into a world of timeless romance at a hidden gem in the heart of Mount Dora. Built in 1883, this historic estate is a dream backdrop for couples seeking a venue with charm, elegance and a story to tell.", "p06", sr="Weddings at Sydonie Mansion")
        + split("g20", "Your celebration", "Let the romance of the past set the stage", ["From intimate elopements to grand celebrations, Sydonie Mansion offers a one-of-a-kind setting, with customizable rental options to fit your vision.", "Whether you&rsquo;re drawn to the mansion&rsquo;s rich history, enchanting details or serene lakeside views, your wedding at Sydonie Mansion will be nothing short of magical."], tone="sm-paper", alt="Bride on the mansion steps")
        + f'<section class="sec sm-tile"><div class="wrap two">{sec_h("Your day", "From first look to last dance", "A day at Sydonie moves through the estate, one beautiful setting at a time.")}<ol class="tl sm-tl" data-tl><span class="tl-fill" aria-hidden="true"></span>{steps}</ol></div></section>'
        + band("p09")
        + price
        + f'<section class="sec sm-paper"><div class="wrap">{sec_h("Celebrations we host", "More than weddings")}<ul class="sm-events">{events}</ul></div></section>'
        + split("g09", "Preferred vendors", "A team that knows the mansion", ["Sydonie Mansion has a list of preferred vendors for catering, coordinating and music to make your planning as smooth as possible. These vendors have years of experience and are familiar with events at the mansion."], flip=True, tone="sm-terra", alt="Sweetheart table in front of the mansion")
        + vcta("Picture your day at Sydonie.", "Schedule a tour of the estate and we&rsquo;ll share pricing and answers to your questions."))
    sch = [{"@context": "https://schema.org", "@type": "Service", "name": s["name"], "description": s["short"], "provider": {"@type": TYPE, "name": NAME}} for s in SERVICES]
    return doc("weddings.html", f"Weddings & Pricing | {SHORT}, Mount Dora", "Plan your wedding at Sydonie Mansion: oak-shaded ceremonies, courtyard cocktail hours, porch receptions, and site fees from $7,200.", body, sch, [("Weddings", "weddings.html")])

def tours():
    pol = ["Tours are reservation-only. Tickets must be purchased at least 24 hours before the tour time; for a tour within 24 hours, please call for availability.",
           "Tickets are nonrefundable but transferable. With a last-minute conflict, call the tour line at least 24 hours before your tour and we will do our best to reschedule you. Failure to show without notice forfeits the ticket price.",
           "Please don&rsquo;t take photos or videos of the interior of the house; anywhere outside is completely fine. Please don&rsquo;t touch any items or decorations.",
           "Tours begin on the front porch of the main house, which overlooks the lake. Parking is at the back of the property, about a 2-minute walk. Please arrive 10 minutes early and plan on 90 minutes to 2 hours.",
           "It&rsquo;s a walking tour with some stairs, and seating is available in most rooms. Comfortable walking shoes are best. The first floor is handicap accessible with a separate entrance; floors 2, 3 and B1 require stairs. Please call ahead if you need extra assistance."]
    pl = "".join(f'<li class="rv">{STAR}<p>{p}</p></li>' for p in pol)
    body = (vhero("Historic Tours", "Step back<br>in time.", "Sydonie Mansion is open for public tours. Join a 75-minute guided walkthrough as we share this unique history and architecture with the public for the first time since its restoration.", "p30", sr="Historic tours of Sydonie Mansion")
        + f'''<section class="sec sm-paper"><div class="wrap two"><div class="rv">{sec_h("Tickets", "Tour prices")}<p>All tour sizes are limited to 20 people per group, with two groups per session. Groups of 20 to 40 can still book online. New tour times are added regularly.</p>
<p>For larger groups, joining a tour last minute, or any other tour questions, call <a href="{TOUR_TEL}">{E(TOUR_PHONE)}</a> or email <a href="mailto:{TOUR_EMAIL}">{wbr_email(TOUR_EMAIL)}</a>.</p></div>
<div class="sm-price sm-price-light rv"><div class="sm-price-row"><span>Adults<small>Standard historic tour</small></span><b>$35</b></div><div class="sm-price-row"><span>Kids<small>Ages 5 to 12</small></span><b>$10</b></div><div class="sm-price-row"><span>Under 5</span><b>Free</b></div>
<div class="row">{btn("Call "+TOUR_PHONE, TOUR_TEL, "phone", "btn")}{btn("Email the tour team", "mailto:"+TOUR_EMAIL, "mail", "btn btn-ghost")}</div></div></div></section>'''
        + split("g16", "Inside the mansion", "42 rooms, one room at a time", ["Sydonie reflects an era of craftsmanship and unique architecture difficult to find in modern homes, from carved fireplaces to antique furnishings, restored with care."], tone="sm-dark", alt="Restored sitting room")
        + f'<section class="sec sm-tile"><div class="wrap">{sec_h("Before you visit", "Good to know")}<ul class="sm-policy">{pl}</ul></div></section>'
        + band("p10")
        + vcta("Visit Sydonie Mansion.", "Call the tour line to reserve your spot or ask about larger groups."))
    return doc("tours.html", f"Historic Tours | {SHORT}, Mount Dora", "Book a 75-minute guided historic tour of Sydonie Mansion in Mount Dora, Florida: $35 adults, $10 kids 5 to 12, under 5 free.", body, crumb=[("Historic Tours", "tours.html")])

HISTORY = [
  ("1878", "Exploring Central Florida", "James L. Laughlin, a co-head of J&amp;L Steel, the largest private independent steel company in the world, began exploring Central Florida with a group of friends."),
  ("1883", "The railroad, and Sydonie", "The men brought the railroad with them, and their families followed. Laughlin and his wife, Sydney Page Laughlin, chose the view north of Lake Minore to build &ldquo;Sydonie,&rdquo; far from the bustle of the Pittsburgh steel mills."),
  ("1903", "Grosvenor Atterbury", "Famous architect Grosvenor Atterbury designed the new structure, fashioned after the Alhambra in Spain in the Mediterranean Revival style with Asian influences. Sydonie remains the only example of his work in Florida. Philadelphia architect Edgar Viguers Seeler, the Laughlins&rsquo; son-in-law, built the estate with engineer Frank Roberts."),
  ("1904", "A grand estate", "Twenty or more outbuildings required 49 gardeners, countless maids, butlers and carpenters. Running Sydonie and her citrus, dairy and poultry facilities cost a whopping $80,000 a year. Andrew Carnegie and other dignitaries visited, and it is rumored that Thomas Edison designed the irrigation grid and the power station."),
  ("1919", "The Laughlin years end", "James L. Laughlin died on October 19, 1919. Sydney maintained Sydonie until her death eight years later, and their children passed it to their sister Martha."),
  ("1941", "Rare specimens sold", "The Laughlin heirs sold Sydonie to Eugene Speers, who owned it for a year, long enough to sell the rare plants on the estate."),
  ("1942", "Ewell Hall", "Dr. Pierre Wilds DuBose founded the Hampden DuBose Academy. Renamed Ewell Hall, Sydonie was a boarding house for countless girls until 1980, including the daughters of the Reverend Billy Graham, who visited numerous times. Her roof guided aircraft as a landmark through the end of WWII."),
  ("1997", "One room at a time", "Dick and Carla Durante bought Sydonie and painstakingly restored the 42-room mansion one room at a time, weathering hurricanes along the way."),
  ("2014", "Shared with the world", "In April 2014, Clark and Amy Colyer Frogley bought Sydonie with the idea that she needed to be shared and turned into a historic landmark."),
]
AMY = ["Amy focused the past 27 years of her life raising four amazing children who have now left home. To dabble in sanity during those years, she was constantly developing talents that would improve her future. She had two main areas of focus that didn't correlate at all; singing and painting, and they tugged her in opposing directions constantly. She also maintained an unusually strong affinity for history and architecture and actively sought out both wherever her journeys took her. Her love of history led her to seek out her own personal history starting at age 22, and the search has been ongoing.",
 "Her first love was singing, and after developing her skills and style, she spent seven years in Tokyo singing professionally. This included TV and radio commercials, CD recordings, theater performances, and live performances. Amy went on to see her songs released overseas on CDs with Britney Spears, the Backstreet Boys, Billy Ocean, and Survivor. She performed at weddings for members of the Imperial Family in Japan, and she has sung with Marni Nixon and Stephen Schwartz. She loved doing voice acting and motion capture and was animated for Gamecube and Nintendo. She was asked to sing the National Anthem when the USS Kitty Hawk came into port and to do promotional commercials for American Idol in 2010.",
 "A life involving frequent moves (and an ever-increasing age) caused her to redirect her focus and work on her backup talent upon returning back to the States in 2008, namely painting. She started painting with the talented Betsy Apgar Smith in Schoharie, NY, and subsequently studied with Betsy's teachers, Lois Woolley and renowned artist Hongnian Zhang at the Woodstock School of Art. While there, she studied Portraiture, Still Life, and Landscape painting. They also coached her in private, classic, Chinese-method drawing.",
 "In 2011, she moved with her husband, Clark, and her last remaining child to NYC so her daughter could study as a voice major at LaGuardia Performing Arts High School (the Fame High School). Amy decided it was time to try to advance her studies at the Art Student's League. She studied Portraiture and Still Life with Gregg Kreutz for three years and was in the Max Ginsburg Atelier class for a year. She has also studied with Brandon Soloff and Michael Siegel. In 2014 she studied sculpture with Jonathan Shahn. She has written and illustrated two children's books that she hopes to share in the near future, and she is currently working on a monster canvas by the name of \u201cSydonie Mansion.\u201d In addition to the Art Student's League, Amy is a member of the Salmagundi Club.",
 "In 2014, she came up with the idea of a company called \u201cRestorical\u201d to distract her from the impending empty nest. Along with her husband, she hopes to restore history by purchasing architectural wonders, restoring them, and sharing them with the people in the form of museums or community centers."]
CLARK = ["Clark is the fifth of ten children of the late Dr. and Mrs. H. Ronald Frogley and was raised in Davenport, IA. Although Clark grew up with his attention focused on sports, even at the young age of 8, he loved to gather a group of fellow classmates around his desk in school and serenade them with the latest songs from the 1960's pop group, The Monkees. By the time he entered college, he had discovered performing in earnest and went on to perform on The Great Wall of China, for the Crown Prince of Thailand, numerous television appearances around the world and performed for our US active military troops all over Asia and Europe. He has recorded several songs, commercial voiceovers, performed on riverboat casinos, and was hired by Disney World and Opry Land to perform in their live stage shows.",
 "It is not surprising that music eventually helped him meet his future bride, Amy Colyer. They have been married for over 34 years and have been blessed with four beautiful children and 8 grandchildren. While music and performing were a passion, providing for a family quickly became a necessity, and Clark graduated college and went straight into the FBI, where he would spend the next 11 years as a Special Agent attempting to make the world a safer place for the generations to follow. During Clark's government service, he worked against Organized Crime, drugs, kidnappings, fraud, and espionage. He served as the Assistant Legal Attach\u00e9 in the American Embassy in Tokyo and was also awarded the FBI's highest award for exceptional service in 1997.",
 "Clark has spent the last 21 years in the private sector working with a number of companies trying to reduce the impact of illegal money laundering, counter-terrorist financing, and fraud. He still loves sports and often enjoys golf, tennis, martial arts, and has been working hard on his latest passion to develop himself as a chef. Clark first discovered his love for cooking at the age of 19 when he was living in Japan and discovered the incredible flavors and techniques of Japanese cooking. After living 12 years in Japan and Singapore and traveling all over the world, he went on to study culinary techniques part time at the Institute of Culinary Education in New York City, and has been busy developing his recipes and his own techniques to share his passion of the culinary arts with friends and family over the years.",
 "Clark is launching a new YouTube channel called Sydonie Eats where he will share his passion for cooking and favorite recipes all from one of the newly remodeled kitchens at Sydonie Mansion. He will also feature short clips and inside stories of the restoration of the mansion that has been so much of a focus for Clark and Amy.",
 "Clark has always been in love with history and the stories found in ancient writings and architecture. All of this effort, together with his wife Amy, is to help ensure Sydonie Mansion will be around to share for at least another 100 years with generations to come."]

def about():
    tl = "".join(f'<li class="rv"><span class="dot"></span><span class="sm-year">{y}</span><h3>{t}</h3><p>{d}</p></li>' for y, t, d in HISTORY)
    bio = lambda name, paras, more: f'<article class="sm-bio rv"><p class="kicker">Owner</p><h3>{name}</h3>{"".join(f"<p>{E(p)}</p>" for p in paras[:2])}<details class="sm-more"><summary>Read more</summary>{"".join(f"<p>{E(p)}</p>" for p in paras[2:])}</details></article>'
    body = (vhero("Our Story", "A step back in time.", "Established in 1883 and remodeled in 1903, Sydonie was once said to be the most significant residential structure in all of Florida.", "p04", sr="The history of Sydonie Mansion")
        + f'<section class="sec sm-paper"><div class="wrap two">{sec_h("Since 1878", "The history of Sydonie", "From a steel magnate&rsquo;s winter retreat to a girls&rsquo; academy to a restored landmark, shared once again.")}<ol class="tl sm-tl sm-hist" data-tl><span class="tl-fill" aria-hidden="true"></span>{tl}</ol></div></section>'
        + band("p02", "&ldquo;Sydonie remains the only example of Grosvenor Atterbury&rsquo;s work in Florida.&rdquo;")
        + f'''<section class="sec sm-dark"><div class="wrap sm-owners"><div class="sm-owners-ph rv"><div class="frame sm-arch-frame-sm">{img("o1", "(max-width:820px) 80vw, 380px", alt="Clark and Amy Colyer Frogley")}</div></div>
<div class="rv">{sec_h("Meet the owners", "Clark &amp; Amy Colyer Frogley", "In April 2014, Clark and Amy bought Sydonie with the idea that she needed to be shared. Their focus now is to help ensure Sydonie Mansion will be around to share for at least another 100 years.")}</div></div>
<div class="wrap sm-bios">{bio("Amy Colyer Frogley", AMY, True)}{bio("Clark J. Frogley", CLARK, True)}</div></section>'''
        + split("g17", "The architect", "Grosvenor Atterbury", ["Additional Atterbury designs include John D. Rockefeller&rsquo;s house in Maine and Forest Hills in Queens. Atterbury remodeled New York City Hall, and the firm he worked for, McKim, Mead &amp; White, remodeled the East and West Wings of the White House.", "Concerned with the welfare of everyday Americans, Atterbury came up with the concept of &ldquo;prefab&rdquo; so that houses could be affordable for everyone."], tone="sm-terra", alt="Historic parlor")
        + laurels("sm-paper")
        + vcta())
    return doc("about.html", f"Our Story | {SHORT}, Mount Dora", "The history of Sydonie Mansion, built in 1883 and remodeled by Grosvenor Atterbury in 1903, and the owners Clark and Amy Colyer Frogley who restored it.", body, crumb=[("Our Story", "about.html")])

def gallery():
    def grid(keys, off):
        return '<div class="gal sm-gal">' + "".join(f'<button class="g-it rv" data-full="img/{k}-{DIMS.get(k,{}).get("widths",[1600])[-1]}.webp" aria-label="Open photo {off+i+1}">{img(k, "(max-width:820px) 46vw, 24vw")}</button>' for i, k in enumerate(keys)) + "</div>"
    estate_k = ["g01", "g02", "g04", "g18", "g03", "g05", "g16", "g17"]
    wed_k = [k for k in GALLERY[1:] if k not in estate_k]
    body = (vhero("Gallery", "Moments at Sydonie.", "The estate, the gardens and the celebrations that fill them.", "p10", sr="Photo gallery")
        + f'<section class="sec sm-paper"><div class="wrap">{sec_h("The estate", "Grounds &amp; gardens")}{grid(estate_k, 0)}</div></section>'
        + band("p13")
        + f'<section class="sec sm-dark"><div class="wrap">{sec_h("Celebrations", "Wedding days")}{grid(wed_k, len(estate_k))}</div></section>'
        + vcta())
    return doc("gallery.html", f"Gallery | {SHORT}, Mount Dora", "Photos of Sydonie Mansion's grounds, gardens and weddings in Mount Dora, Florida.", body, crumb=[("Gallery", "gallery.html")])

def reviews():
    body = (vhero("Reviews", "Love letters<br>to Sydonie.", f"Rated {RATING} on Google from {RCOUNT} reviews, and {WW_RATING} on WeddingWire, where 98% of couples recommend us.", "p09", sr="Reviews of Sydonie Mansion")
        + f'''<section class="sm-scores sm-terra"><div class="wrap sm-scores-in"><div class="rv"><b>{RATING}</b><span>Google &middot; {RCOUNT} reviews</span></div><div class="rv"><b>{WW_RATING}</b><span>WeddingWire &middot; {WW_COUNT} reviews</span></div><div class="rv"><b>98%</b><span>of couples recommend us</span></div><div class="rv"><b>4&times;</b><span>Couples&rsquo; Choice Award</span></div></div></section>'''
        + f'<section class="sec sm-paper"><div class="wrap">{rev_cards(REVIEWS[:4])}</div></section>'
        + band("p06")
        + f'<section class="sec sm-dark"><div class="wrap">{rev_cards(REVIEWS[4:])}<div class="row">{btn("Read all reviews on Google", MAPS, "google", "btn", True)}</div></div></section>'
        + laurels() + vcta())
    return doc("reviews.html", f"Reviews | {SHORT}, Mount Dora", f"Sydonie Mansion is rated {RATING} on Google from {RCOUNT} reviews and is a four-time WeddingWire Couples' Choice Award winner.", body, crumb=[("Reviews", "reviews.html")])

def faq():
    half = (len(FAQ) + 1) // 2
    qs = lambda items: "".join(f'<details class="rv"><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in items)
    sch = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    body = (vhero("FAQ", "Questions, answered.", "Planning a wedding, an event or a visit? Start here.", "p13", sr="Frequently asked questions")
        + f'<section class="sec sm-paper"><div class="wrap two">{sec_h("Weddings &amp; events", "Planning your day")}<div class="faq">{qs(FAQ[:half])}</div></div></section>'
        + band("p09")
        + f'<section class="sec sm-tile"><div class="wrap two">{sec_h("The details", "Guests, vendors &amp; tours")}<div class="faq">{qs(FAQ[half:])}</div></div></section>'
        + vcta())
    return doc("faq.html", f"FAQ | {SHORT}, Mount Dora", "Answers about weddings, pricing, capacity, vendors and historic tours at Sydonie Mansion.", body, sch, [("FAQ", "faq.html")])

def contact():
    note = "This is a design preview, so this form doesn&rsquo;t send anything yet. Please call us."
    form = f'''<form class="form rv" id="tour" data-mode="{FORM_MODE}" data-to="" novalidate><h2>Book a tour &amp; request pricing</h2>
<label>Name<input name="name" autocomplete="name" required></label><label>Phone<input name="phone" type="tel" autocomplete="tel"></label><label>Email<input name="email" type="email" autocomplete="email"></label>
<div class="sm-form2"><label>Event date<input name="date" type="date"></label><label>Guest count<input name="guests" type="number" min="2" max="150"></label></div>
<label>Tell us about your celebration<textarea name="msg" rows="4" required></textarea></label><button class="btn" type="submit"><span class="lbl">Send request</span></button>
<p class="form-note" role="status" hidden>{note}</p></form>'''
    info = f'''<div class="rv sm-contact"><h2>Visit Sydonie</h2><p>To preserve Sydonie Mansion, there are limitations on event size and activities. Visits are by appointment only.</p>
<h3>Weddings &amp; events</h3><p class="big"><a href="{TEL}">{E(PHONE)}</a></p>
<h3>Historic tours</h3><p><a href="{TOUR_TEL}">{E(TOUR_PHONE)}</a><br><a href="mailto:{TOUR_EMAIL}">{wbr_email(TOUR_EMAIL)}</a></p>
<h3>Address</h3><p>{E(ADDRESS["street"])}<br>{E(ADDRESS["city"])}, {ADDRESS["region"]} {ADDRESS["zip"]}</p><p>{btn("Find us on Google", MAPS, "google", "btn btn-ghost", True)}</p></div>'''
    mp = f'<iframe class="map" title="Map to Sydonie Mansion" loading="lazy" src="https://maps.google.com/maps?q={GEO[0]},{GEO[1]}&z=15&output=embed" referrerpolicy="no-referrer-when-downgrade"></iframe><p class="sm-maplink"><a href="{MAPS}" target="_blank" rel="noopener">Open Sydonie Mansion on Google Maps (cid={CID})</a></p>'
    body = (vhero("Contact", "Begin your story<br>at Sydonie.", "Fill out the form to request pricing and plan a tour of the estate.", "p30", sr="Contact Sydonie Mansion")
        + f'<section class="sec sm-paper"><div class="wrap two">{info}{form}</div></section>'
        + band("p05", "By appointment only")
        + f'<section class="sec sm-dark"><div class="wrap">{mp}</div></section>')
    return doc("contact.html", f"Contact & Book a Tour | {SHORT}", f"Book a tour or request wedding pricing at Sydonie Mansion, 5538 Sydonie Dr, Mount Dora, FL. Call {PHONE}.", body, crumb=[("Contact", "contact.html")])

def notfound():
    body = f'<section class="phero nf sm-phero"><div class="phero-bg">{img("p01", "100vw", eager=True, alt="")}</div><div class="wrap phero-in"><p class="kicker">404</p><h1>This hallway leads nowhere.</h1><p class="lede">Even a 42-room mansion has a few closed doors. Let&rsquo;s get you back to the estate.</p><div class="row">{btn("Back home", "index.html", "arrow", "btn")}{btn("Book a Tour", "contact.html#tour", None, "btn btn-ghost")}</div></div></section>'
    return doc("404.html", f"Page not found | {SHORT}", "Page not found.", body)

_pages = {"index.html": home(), "estate.html": estate(), "weddings.html": weddings(), "tours.html": tours(), "about.html": about(),
         "gallery.html": gallery(), "reviews.html": reviews(), "faq.html": faq(), "contact.html": contact(), "404.html": notfound()}
pages = {k: v.replace("family=Cormorant+Garamond:wght@400;500;600;700;800", "family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,500") for k, v in _pages.items()}

OUT = "site"
os.makedirs(OUT + "/assets", exist_ok=True)
if os.path.isdir("img"): shutil.copytree("img", OUT + "/img", dirs_exist_ok=True)
for f in ["site.css", "site.js"]: shutil.copy("src/" + f, OUT + "/assets/" + f)
fav = LOGO_SVG or f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="{PALETTE["brand"]}"/><text x="32" y="44" font-family="Arial Black,sans-serif" font-size="34" text-anchor="middle" fill="{PALETTE["ink"]}">{E(SHORT[0])}</text></svg>'
open(OUT + "/assets/favicon.svg", "w").write(fav)
for f, h in pages.items():
    if f == "404.html":  # absolute paths so it works at any depth
        h = re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#|data:)([^"]+)"', lambda m: f'{m.group(1)}="/{REPO}/{m.group(2)}"', h)
        h = re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + ", ".join(f"/{REPO}/" + x.strip() for x in m.group(1).split(",")) + '"', h)
    open(f"{OUT}/{f}", "w").write(h)
urls = [p for p in pages if p != "404.html"]
open(OUT + "/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f'<url><loc>{BASE}{"" if u=="index.html" else u}</loc></url>' for u in urls) + "</urlset>\n")
open(OUT + "/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
hrs = "Open 24/7" if HOURS == "24/7" else ("; ".join(f"{d} {a}-{b}" for d, a, b in HOURS) if HOURS else "Not listed")
open(OUT + "/llms.txt", "w").write(f"# {NAME}\n> {LEDE}\n\n- Phone: {PHONE}\n" + (f"- Email: {EMAIL}\n" if EMAIL else "") +
    f"- Location: {(ADDRESS['street']+', '+ADDRESS['city']) if ADDRESS else CITY}, {REGION}\n- Hours: {hrs}\n- Google profile: {MAPS}\n" +
    (f"- Google rating: {RATING} from {RCOUNT} reviews\n" if RATING and RCOUNT else "") + (f"- Service area: {', '.join(AREAS)}\n" if AREAS else "") +
    "\n## Services\n" + "".join(f"- {s['name']}: {s['short']}\n" for s in SERVICES) + "\n## Pages\n" + "".join(f"- {BASE}{'' if u=='index.html' else u}\n" for u in urls))
open(OUT + "/.nojekyll", "w").close()

# ---- guards: build fails on the known repeat mistakes ----
bad = []
old = [re.sub(r"^https?://(www\.)?", "", s).split("/")[0] for s in globals().get("OLD_SITES", [])]
for f in glob.glob(OUT + "/*.html"):
    t = open(f).read(); vis = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    for pat in [r"per their", r"from their (site|website)", r"their website", r"according to", r"please confirm", r"call to confirm", r"unconfirmed", r"lorem", r"\bTODO\b", r"Business Name", r"<figcaption", r'class="[^"]*caption']:
        if re.search(pat, vis, re.I): bad.append((f, pat))
    for d in old:
        if d and d in t: bad.append((f, "links old site " + d))
    if 'name="robots" content="noindex' not in t: bad.append((f, "missing noindex"))
    if f"cid={CID}" not in t: bad.append((f, "missing Google cid link"))
    ids = re.findall(r'\sid="([^"]+)"', t); dup = {i for i in ids if ids.count(i) > 1}
    if dup: bad.append((f, f"duplicate ids {dup}"))
    for k in re.findall(r'src="(?:/[^/]+/)?img/([^"]+?)-\d+\.webp"', t):
        if not os.path.exists(f"img/{k}-800.webp"): bad.append((f, "missing image " + k)); break
names = " ".join(open(f).read() for f in glob.glob(OUT + "/*.html"))
for s in SERVICES:
    if E(s["name"]) not in names: bad.append(("site", "service not shown: " + s["name"]))
for f in glob.glob(OUT + "/*.html"):
    if re.search(r'href="https?://(www\.)?sydoniemansion\.com', open(f).read()): bad.append((f, "links old site"))
print(f"built {len(pages)} pages ->", OUT)
if bad:
    for b in bad: print("GUARD FAIL", *b)
    raise SystemExit(1)
