"""Carousel 11 Dec 2026: '"nothing happening at my BTO one"' - simple before/after hook for newcomers.
Hook: the app's own Jan 2022 satellite photo of Jurong East Breeze (grass) -> Aug 2025 photo (building going up,
cranes), then 1 type ur BTO (map) -> 2 see when it's done (sheet: HDB est. Jun 2028, no delay announced, 75% of
est. timeline) -> 3 From above, press play (Mar 2015, Feb 2018, Jan 2022, Aug 2025 photos) -> end card.
Facts: data.json checked 10 Dec 2026 17:06 (Jurong East Breeze: launch Aug 2022, HDB est. Jun 2028, no delay
remark, no overrides, not on HDB's completed-blocks list). Screens: tag 2026-12-11 on the "screens" branch.
Usage: SHOTS=<dir with 2026-12-11/> python scripts/posts/carousel_nothing_happening.py  (writes ./nothing-happening/)
"""
import asyncio, base64, io, json, os, pathlib
from PIL import Image
from playwright.async_api import async_playwright

SHOTS = pathlib.Path(os.environ.get('SHOTS', '/home/claude/shots')) / '2026-12-11' / 'jurong-east-breeze'
META = json.load(open(SHOTS / 'meta.json'))
CR = (META.get('credit') or 'Imagery: Esri, Vantor, Earthstar Geographics, via World Imagery Wayback') + '.'
ASOF = '11 Dec 2026'
FM = '/root/vid/node_modules/@fontsource/'
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
FLY = open('/root/vid/fly.svg').read().replace('width="60" height="60"', 'width="100%" height="100%"')


def jpg(path, crop=None, w=1000):
    im = Image.open(path).convert('RGB')
    if crop:
        W, H = im.size; im = im.crop((0, int(H * crop[0]), W, int(H * crop[1])))
    im.thumbnail((w, w * 3)); b = io.BytesIO(); im.save(b, 'JPEG', quality=90)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def sat(date, w=900):
    f = [x for x in META['frames'] if x['date'] == date][0]
    return jpg(SHOTS / f['file'], w=w)


CSS = f"""
@font-face{{font-family:Fr;src:url(data:font/woff2;base64,{b64(FM+'fraunces/files/fraunces-latin-600-normal.woff2')})}}
@font-face{{font-family:Fi;src:url(data:font/woff2;base64,{b64(FM+'figtree/files/figtree-latin-600-normal.woff2')});font-weight:600}}
@font-face{{font-family:Fi;src:url(data:font/woff2;base64,{b64(FM+'figtree/files/figtree-latin-800-normal.woff2')});font-weight:800}}
*{{box-sizing:border-box}}body{{margin:0}}
.s{{width:1080px;height:1350px;position:relative;overflow:hidden;background:#FFF8EC;color:#3A2C26;font-family:Fi;padding:84px 80px}}
.s.dark{{background:#262C52;color:#FFF8EC}}
h1{{font:600 92px/1.04 Fr;margin:0}}h1 em{{font-style:normal;color:#E39A2A}}.dark h1 em{{color:#FFD36E}}
.sub{{font:600 40px/1.3 Fi;color:#7A6658;margin-top:16px}}.dark .sub{{color:#FFD36E}}
.n{{display:inline-flex;width:96px;height:96px;border-radius:50%;background:#F2B33D;color:#3A2C26;font:800 58px Fi;align-items:center;justify-content:center;margin-right:24px;vertical-align:-14px}}
.ph{{position:absolute;left:50%;transform:translateX(-50%);border-radius:52px;border:12px solid #1c2040;box-shadow:0 26px 60px rgba(0,0,0,.3);overflow:hidden;background:#fff}}
.ph img{{width:100%;display:block}}
.cred{{position:absolute;left:80px;right:80px;bottom:118px;font:600 22px/1.35 Fi;color:#9A8B7E}}.dark .cred{{color:#AFA6CF}}
.foot{{position:absolute;left:80px;right:80px;bottom:62px;display:flex;justify-content:space-between;font:600 28px Fi;color:#9A7B5F}}.dark .foot{{color:#AFA6CF}}
.dots{{letter-spacing:6px}}
.fly{{position:absolute}}
.pair{{display:flex;gap:28px;margin-top:56px}}.pair div{{flex:1}}
.pair img{{width:100%;border-radius:34px;display:block}}
.pair b{{display:block;font:600 50px Fr;margin-top:18px}}.pair span{{display:block;font:600 34px Fi;color:#D9CFE6}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:36px;width:760px;margin-left:auto;margin-right:auto}}
.grid img{{width:100%;border-radius:26px;display:block}}
.end h1{{font-size:104px}}
.pill{{display:inline-block;margin-top:50px;background:#F2B33D;color:#3A2C26;font:800 54px Fi;padding:24px 50px;border-radius:99px}}
.end p{{font:600 46px/1.4 Fi;color:#D9CFE6;margin:44px 0 0}}
"""
N = 6


def page(body, n, dark=False, cls='', fly=None):
    f = f'<div class="fly" style="{fly}">{FLY}</div>' if fly else ''
    d = ''.join('●' if i == n else '○' for i in range(1, N + 1))
    return (f'<div class="s{" dark" if dark else ""} {cls}">{body}{f}'
            f'<div class="foot"><span>TOP Already?</span><span class="dots">{d}</span></div></div>')


def phone(path, crop, top, width):
    return f'<div class="ph" style="top:{top}px;width:{width}px"><img src="{jpg(path, crop)}"></div>'


S = []
S.append(page(
    '<h1 style="font-size:88px">“nothing happening at my BTO one” <em>😤</em></h1>'
    f'<div style="margin:40px auto 0;width:620px"><img style="width:100%;border-radius:40px;display:block" src="{sat("Jan 2022", 1000)}"></div>'
    '<div class="sub" style="margin-top:32px;font-size:46px;text-align:center">Jan 2022 photo · just grass</div>'
    f'<div class="cred">Satellite photo as shown in the app (topalready.github.io), date on it. {CR}</div>',
    1, dark=True, fly='right:50px;top:330px;width:140px;height:140px;transform:rotate(12deg)'))
S.append(page(
    '<h1 style="font-size:100px">the satellite:<br><em>Aug 2025</em> 👀</h1>'
    f'<div style="margin:44px auto 0;width:640px"><img style="width:100%;border-radius:40px;display:block" src="{sat("Aug 2025", 1000)}"></div>'
    '<div class="sub" style="margin-top:36px;font-size:46px;text-align:center">same spot. going up liao 🏗️</div>'
    f'<div class="cred">Jurong East Breeze BTO, same spot as slide 1, photo as shown in the app, date on it. {CR}</div>',
    2, dark=True))
S.append(page(
    '<h1 style="font-size:84px"><span class="n">1</span>type ur BTO</h1>'
    '<div class="sub">this website works for any BTO or new condo</div>'
    + phone(SHOTS / 'map.png', (0, 0.72), 300, 540) +
    f'<div class="cred">Real screenshot of the app, {ASOF}.</div>', 3))
S.append(page(
    '<h1 style="font-size:84px"><span class="n">2</span>see when it’s done</h1>'
    '<div class="sub">Jurong East Breeze: HDB est. Jun 2028</div>'
    + phone(SHOTS / 'sheet.png', (0.06, 0.93), 290, 430) +
    f'<div class="cred">Real screenshot of the app, {ASOF}. Estimated completion from HDB, data as of {ASOF}; estimates can change.</div>', 4))
S.append(page(
    '<h1 style="font-size:70px;white-space:nowrap"><span class="n">3</span>scroll to <em>From above</em></h1>'
    '<div class="sub">press ▶ and watch that exact spot change</div>'
    '<div class="grid">' + ''.join(f'<img src="{sat(d, 500)}">' for d in ['Mar 2015', 'Feb 2018', 'Jan 2022', 'Aug 2025']) + '</div>'
    f'<div class="cred">Jurong East Breeze: Mar 2015, Feb 2018, Jan 2022 and Aug 2025 photos as shown in the app. {CR}</div>',
    5, fly='right:80px;top:200px;width:130px;height:130px;transform:rotate(-10deg)'))
S.append(page(
    '<div style="height:150px"></div><h1>see what’s <em>really</em> happening at ur BTO</h1>'
    '<p>free · no ads · no login</p>'
    '<div><span class="pill">link in bio 🪰</span></div>'
    '<p style="font-size:40px;margin-top:70px">tag the friend who keeps<br>saying nothing’s happening 👇</p>',
    6, dark=True, cls='end', fly='right:90px;bottom:200px;width:230px;height:230px;transform:rotate(-8deg)'))


async def main():
    out = pathlib.Path('nothing-happening'); out.mkdir(exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, s in enumerate(S, 1):
            await pg.set_content(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{s}</body></html>')
            await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(200)
            await pg.screenshot(path=f'{out}/{i}.png')
            Image.open(f'{out}/{i}.png').convert('RGB').save(f'{out}/nothing-happening_{i}.jpg', quality=93)
        await b.close()

asyncio.run(main())
