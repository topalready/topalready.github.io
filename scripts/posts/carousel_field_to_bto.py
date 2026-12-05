"""Carousel 5 Dec 2026: 'same spot, 2.5 years apart' - simplest explainer, told as 3 numbered steps.
Hook: the app's own satellite photos of Fernvale Sails (Aug 2022 field -> Feb 2025 construction site),
then 1 type ur BTO (map) -> 2 see when it's done (sheet: HDB est. Dec 2027, no delay announced)
-> 3 scroll to From above (slider) -> press play (4 photos 2012-2025) -> end card.
Facts: data.json checked 5 Dec 2026 09:31 (Fernvale Sails: launch Oct 2024, HDB est. Dec 2027, no delay
remark, no overrides, not on HDB's completed-blocks list). Screens: tag 2026-12-05 on the "screens" branch.
Usage: SHOTS=<dir with 2026-12-05/> python scripts/posts/carousel_field_to_bto.py  (writes ./field-to-bto/)
"""
import asyncio, base64, io, json, os, pathlib
from PIL import Image
from playwright.async_api import async_playwright

SHOTS = pathlib.Path(os.environ.get('SHOTS', '/home/claude/shots')) / '2026-12-05' / 'fernvale-sails'
META = json.load(open(SHOTS / 'meta.json'))
CR = (META.get('credit') or 'Imagery: Esri, Vantor, Earthstar Geographics, via World Imagery Wayback') + '.'
ASOF = '5 Dec 2026'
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
# 1 hook: plain before/after from the app's own satellite photos
S.append(page(
    '<h1 style="font-size:100px">same spot.<br><em>2½ years</em> apart.</h1>'
    '<div class="pair">'
    f'<div><img src="{sat("Aug 2022")}"><b>Aug 2022</b><span>just a field</span></div>'
    f'<div><img src="{sat("Feb 2025")}"><b>Feb 2025</b><span>BTO construction site</span></div></div>'
    '<div class="sub" style="margin-top:70px;font-size:46px;color:#FFF8EC">this website shows u this for <em style="font-style:normal;color:#FFD36E">any BTO</em> 👇</div>'
    f'<div class="cred">Fernvale Sails BTO. Satellite photos as shown in the app (topalready.github.io), date on each. {CR}</div>',
    1, dark=True, fly='right:70px;top:70px;width:150px;height:150px;transform:rotate(12deg)'))
# 2 step 1: map
S.append(page(
    '<h1 style="font-size:84px"><span class="n">1</span>type ur BTO</h1>'
    '<div class="sub">any BTO or new condo, or ur postal code</div>'
    + phone(SHOTS / 'map.png', (0, 0.72), 300, 540) +
    f'<div class="cred">Real screenshot of the app, {ASOF}.</div>', 2))
# 3 step 2: sheet
S.append(page(
    '<h1 style="font-size:84px"><span class="n">2</span>see when it’s done</h1>'
    '<div class="sub">Fernvale Sails: HDB est. Dec 2027</div>'
    + phone(SHOTS / 'sheet.png', (0.06, 0.885), 300, 450) +
    f'<div class="cred">Real screenshot of the app, {ASOF}. Estimated completion from HDB, data as of {ASOF}; estimates can change.</div>', 3))
# 4 step 3: From above
S.append(page(
    '<h1 style="font-size:70px;white-space:nowrap"><span class="n">3</span>scroll to <em>From above</em></h1>'
    '<div class="sub">satellite photos of that exact spot, since 2012</div>'
    + phone(SHOTS / 'aerial.png', (0.07, 0.75), 300, 540) +
    f'<div class="cred">Real screenshot of the app, {ASOF}. {CR}</div>', 4))
# 5 press play
S.append(page(
    '<h1 style="font-size:84px">press ▶</h1><div class="sub">watch the field turn into a BTO site</div>'
    '<div class="grid">' + ''.join(f'<img src="{sat(d, 500)}">' for d in ['Jun 2012', 'Feb 2018', 'Aug 2022', 'Feb 2025']) + '</div>'
    f'<div class="cred">Fernvale Sails: Jun 2012, Feb 2018, Aug 2022 and Feb 2025 photos as shown in the app. {CR}</div>',
    5, fly='right:90px;top:60px;width:150px;height:150px;transform:rotate(-10deg)'))
# 6 end card
S.append(page(
    '<div style="height:150px"></div><h1>check ur BTO in <em>10 sec</em></h1>'
    '<p>free · no ads · no login</p>'
    '<div><span class="pill">link in bio 🪰</span></div>'
    '<p style="font-size:40px;margin-top:70px">which BTO should the fly<br>show next? comment 👇</p>',
    6, dark=True, cls='end', fly='right:90px;bottom:200px;width:230px;height:230px;transform:rotate(-8deg)'))


async def main():
    out = pathlib.Path('field-to-bto'); out.mkdir(exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, s in enumerate(S, 1):
            await pg.set_content(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{s}</body></html>')
            await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(200)
            await pg.screenshot(path=f'{out}/{i}.png')
            Image.open(f'{out}/{i}.png').convert('RGB').save(f'{out}/field-to-bto_{i}.jpg', quality=93)
        await b.close()

asyncio.run(main())
