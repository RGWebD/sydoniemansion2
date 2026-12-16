#!/usr/bin/env python3
"""One-pass QA on the LIVE site (default). Checks every page at 1440 and 390 plus a reduced-motion pass:
HTTP 200, console errors, broken images, horizontal overflow (flagged at 390), nav links (main, mobile, footer),
plus the kit's usual checks (duplicate photos, JSON-LD, counters, header icons, captions, mobile menu, reduced motion).
Saves a small screenshot set: desktop hero, mobile hero, full home at 1440 and 390, and the intro only if one exists.
Prints only failures + a summary.

Usage:
  python3 tools/qa.py                                  # live: facts.BASE (https://rgwebd.github.io/<REPO>/)
  python3 tools/qa.py https://rgwebd.github.io/<REPO>/ # live: explicit base URL
  python3 tools/qa.py <url> <tag>                      # same, screenshot prefix qa/<tag>_ (default "live")
  python3 tools/qa.py --local [tag]                    # optional: serve ./site locally instead (default tag "local")
"""
import asyncio, sys, os, glob, threading, http.server, functools, socketserver, time
from urllib.parse import urljoin, urlparse, urldefrag
sys.path.insert(0, os.getcwd()); import facts
from playwright.async_api import async_playwright

args = sys.argv[1:]
LOCAL = "--local" in args
args = [a for a in args if a != "--local"]
BASE_ARG = next((a for a in args if a.startswith(("http://", "https://"))), None)
TAG = next((a for a in args if not a.startswith(("http://", "https://"))), "local" if LOCAL else "live")
os.makedirs("qa", exist_ok=True)

def serve():
    root = "/tmp/qa-root-" + facts.REPO; os.makedirs(root, exist_ok=True)
    link = f"{root}/{facts.REPO}"
    if not os.path.islink(link): os.symlink(os.path.abspath("site"), link)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=root))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{s.server_address[1]}/{facts.REPO}/"

if LOCAL: BASE = serve()
else:
    BASE = BASE_ARG or getattr(facts, "BASE", None) or f"https://rgwebd.github.io/{facts.REPO}/"
    if not BASE.endswith("/"): BASE += "/"
PAGES = sorted(os.path.basename(f) for f in glob.glob("site/*.html")) or ["index.html"]
NAV_SEL = 'nav[aria-label="Main"] a[href], #mnav a[href], nav[aria-label="Mobile"] a[href], nav[aria-label="Footer"] a[href], .nav a[href]'

CHECK = r'''async()=>{
 document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager');
 await Promise.all([...document.images].map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r;setTimeout(r,4000)})));
 const vis=e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return s.display!=='none'&&s.visibility!=='hidden'&&r.width>0};
 const srcs=[...document.querySelectorAll('main img')].map(i=>(i.currentSrc||i.src).replace(/-\d+\.webp.*/,'')).filter(Boolean);
 return {sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,
  broken:[...document.images].filter(i=>i.getAttribute('src')&&i.complete&&i.naturalWidth===0).map(i=>i.src.split('/').pop()),
  dupImg:[...new Set(srcs.filter((s,i)=>srcs.indexOf(s)!==i))].map(s=>s.split('/').pop()),
  ld:[...document.querySelectorAll('script[type="application/ld+json"]')].filter(s=>{try{JSON.parse(s.textContent);return 0}catch(e){return 1}}).length,
  counts:[...document.querySelectorAll('.count')].filter(c=>c.textContent!==c.dataset.to).map(c=>c.textContent+'!='+c.dataset.to),
  navIcon:[...document.querySelectorAll('.nav .ic')].some(vis),
  caption:[...document.querySelectorAll('figcaption,.caption,[class*=caption]')].filter(vis).length,
  nav:[...document.querySelectorAll('NAVSEL')].map(a=>a.getAttribute('href')),
  wide:[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.right>innerWidth+1&&r.width>0&&!e.closest('.marq,.car,.hero-bg,.phero-bg,.foot-big,.intro,.streak,.cta')}).slice(0,3).map(e=>e.tagName+'.'+e.className)}}'''.replace("NAVSEL", NAV_SEL)

async def main():
    t0 = time.time(); fails, shots, nav_urls = [], [], {}
    req = None
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        req = await p.request.new_context()
        async def run_pass(w, h, mob, rm):
                ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob, reduced_motion="reduce" if rm else "no-preference")
                await ctx.add_init_script("try{sessionStorage.setItem('rgIntro','1')}catch(e){}")
                for pg_ in PAGES:
                    pg = await ctx.new_page(); errs = []
                    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "favicon" not in m.text else None)
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.on("response", lambda r: errs.append(f"HTTP {r.status} {r.url}") if r.status >= 400 and "favicon" not in r.url else None)
                    tag = f"{w}{'rm' if rm else ''} {pg_}"
                    try:
                        resp = await pg.goto(BASE + pg_, wait_until="load", timeout=45000)
                    except Exception as e:
                        fails.append(f"{tag}: did not load ({str(e).splitlines()[0]})"); await pg.close(); continue
                    st = resp.status if resp else 0
                    if st != 200: fails.append(f"{tag}: HTTP {st} (expected 200)")
                    hgt = await pg.evaluate("document.body.scrollHeight")
                    for y in range(0, hgt, 600): await pg.evaluate(f"scrollTo(0,{y})"); await pg.wait_for_timeout(60)
                    await pg.wait_for_timeout(1300); r = await pg.evaluate(CHECK)
                    if r["sw"] > r["cw"]: fails.append(f"{tag}: horizontal overflow {r['sw']}>{r['cw']} {r['wide']}")
                    for k, msg in [("broken", "broken images"), ("dupImg", "same photo twice"), ("counts", "counter off"), ("ld", "bad JSON-LD")]:
                        if r[k]: fails.append(f"{tag}: {msg} {r[k]}")
                    if r["caption"]: fails.append(f"{tag}: visible photo caption")
                    if not r["navIcon"] and await pg.evaluate("!!document.querySelector('.nav')"): fails.append(f"{tag}: header icons hidden")
                    if errs: fails.append(f"{tag}: console {errs[:3]}")
                    if not rm and w == 1440:
                        for href in r["nav"]:
                            if not href or href.startswith(("mailto:", "tel:", "javascript:")): continue
                            u = urldefrag(urljoin(BASE + pg_, href))[0]
                            if urlparse(u).netloc == urlparse(BASE).netloc: nav_urls.setdefault(u, set()).add(pg_)
                    await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(400)
                    if rm:
                        hid = await pg.evaluate("[...document.querySelectorAll('.rv,.split')].filter(e=>parseFloat(getComputedStyle(e).opacity)<.5).length")
                        if hid: fails.append(f"{tag}: {hid} elements hidden under reduced motion")
                    elif pg_ == "index.html":
                        nm = f"qa/{TAG}_hero_{w}.png"; await pg.screenshot(path=nm); shots.append(nm)
                        fn = f"qa/{TAG}_home_{w}_full.png"; await pg.screenshot(path=fn, full_page=True); shots.append(fn)
                        if mob:
                            try:
                                await pg.click(".burger", timeout=3000); await pg.wait_for_timeout(250)
                                if await pg.evaluate("document.getElementById('mnav').hidden"): fails.append("390: mobile menu does not open")
                                # mobile nav links should be visible once open and point somewhere
                                if not await pg.evaluate("[...document.querySelectorAll('#mnav a[href]')].length"): fails.append("390: mobile menu has no links")
                            except Exception: fails.append("390: mobile menu button not clickable")
                    await pg.close()
                await ctx.close()
        await asyncio.gather(*(run_pass(*a) for a in [(1440, 900, False, False), (390, 844, True, False), (390, 844, True, True)]))
        # nav links
        for u, srcs in sorted(nav_urls.items()):
            try:
                rr = await req.get(u, timeout=20000); code = rr.status
            except Exception: code = 0
            if code != 200: fails.append(f"nav link {u} -> HTTP {code} (linked from {', '.join(sorted(srcs))})")
        # intro: only if the home page has one
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}); pg = await ctx.new_page()
        intro_shot = None
        try:
            await pg.goto(BASE + "index.html", wait_until="domcontentloaded"); await pg.wait_for_timeout(300)
            if await pg.evaluate("!!document.querySelector('.intro')"):
                intro_shot = f"qa/{TAG}_intro.png"; await pg.screenshot(path=intro_shot); await pg.wait_for_timeout(3200)
                if await pg.evaluate("!!document.querySelector('.intro')"): fails.append("intro did not clear within 3.5s")
        except Exception as e:
            fails.append(f"intro check: home did not load ({str(e).splitlines()[0]})")
        await b.close()
    print("\n".join("FAIL " + f for f in fails) or "ALL CHECKS PASSED")
    review = [s for s in shots] + ([intro_shot] if intro_shot else [])
    print(f"{'LOCAL ' + BASE if LOCAL else 'LIVE ' + BASE}: {len(PAGES)} pages x 1440 + 390 + reduced motion, {len(nav_urls)} nav links checked, {len(fails)} failures, {time.time()-t0:.0f}s.")
    print("Review: " + ", ".join(review) + ("" if intro_shot else " (no intro on this build)"))
asyncio.run(main())
