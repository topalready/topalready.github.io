"""Reel 14 Dec 2026: plain before/after for newcomers. Hook: "ur reno moodboard: 300 pins 📌" (tile grid)
-> "ur actual BTO: 👇": the app's own satellite photos of Aranda Breeze @ Yishun (Aug 2022 all trees, 3 months
before launch -> Feb 2025 building site), then 3 steps on a real screen recording (record.yml):
type ur BTO -> see when it's done (HDB est.) -> watch it from above; end card: free, no ads, no login, link in bio.
Usage: python scripts/posts/reel_moodboard.py <recording dir> <screens dir> <out dir>
"""
import asyncio, base64, json, pathlib, subprocess, sys
from playwright.async_api import async_playwright

REC, SCR, OUT = map(pathlib.Path, sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)
SRC = REC / "screen.mp4"
EV = {e["what"]: e["t"] for e in json.loads((REC / "events.json").read_text())["events"]}
META = json.loads((SCR / "meta.json").read_text())
FM = '/root/vid/node_modules/@fontsource/'
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
FLY = open('/root/vid/fly.svg').read().replace('width="60" height="60"', 'width="100%" height="100%"')
CREDIT = META.get("credit") or "Imagery: Esri, Vantor, Earthstar Geographics, via World Imagery Wayback"
CSS = f"""@font-face{{font-family:Fr;src:url(data:font/woff2;base64,{b64(FM+'fraunces/files/fraunces-latin-600-normal.woff2')})}}
@font-face{{font-family:Fi;src:url(data:font/woff2;base64,{b64(FM+'figtree/files/figtree-latin-600-normal.woff2')});font-weight:600}}
@font-face{{font-family:Fi;src:url(data:font/woff2;base64,{b64(FM+'figtree/files/figtree-latin-800-normal.woff2')});font-weight:800}}
*{{box-sizing:border-box}}body{{margin:0}}
.s{{width:1080px;height:1920px;position:relative;background:#262C52;color:#FFF8EC;font-family:Fi;overflow:hidden}}
.top{{position:absolute;left:70px;right:70px;top:110px}}
.n{{display:inline-flex;width:96px;height:96px;border-radius:50%;background:#F2B33D;color:#3A2C26;font:800 60px Fi;align-items:center;justify-content:center;margin-right:26px;vertical-align:middle}}
.h{{font:600 84px/1.08 Fr;margin:0}}
.sub{{font:600 44px/1.3 Fi;color:#FFD36E;margin-top:18px}}
.ph{{position:absolute;left:{(1080-692)//2}px;top:430px;width:692px;height:1430px;border-radius:70px;background:#12142b;box-shadow:0 30px 80px rgba(0,0,0,.45)}}
.tag{{position:absolute;left:0;right:0;bottom:22px;text-align:center;font:600 24px Fi;color:#AFA6CF}}
.sat{{position:absolute;left:70px;top:520px;width:940px;height:940px;border-radius:44px;overflow:hidden}}
.sat img{{width:100%;height:100%;object-fit:cover}}
.pair{{position:absolute;left:220px;top:440px;width:640px}}
.pair .im{{position:relative;width:640px;height:640px;border-radius:40px;overflow:hidden;margin-bottom:26px}}
.pair img{{width:100%;height:100%;object-fit:cover}}
.pair .lb{{position:absolute;left:22px;bottom:22px;background:rgba(18,20,43,.85);padding:14px 26px;border-radius:24px;font:800 44px Fi}}
.big{{position:absolute;left:80px;right:80px;top:560px;font:600 118px/1.06 Fr;margin:0}}.big em{{font-style:normal;color:#FFD36E}}
.cr{{position:absolute;left:70px;right:70px;top:1480px;font:600 26px/1.3 Fi;color:#AFA6CF}}
.mb{{position:absolute;left:80px;top:470px;display:grid;grid-template-columns:repeat(3,290px);gap:20px}}
.mb div{{height:290px;border-radius:30px;display:flex;align-items:center;justify-content:center;font-size:130px}}
.gc{{position:absolute;left:80px;top:470px;font:800 54px Fi;color:#FFD36E}}
.bub{{position:absolute;left:80px;right:110px;top:580px;background:#FFF8EC;color:#3A2C26;border-radius:20px 64px 64px 64px;padding:50px 60px;font:600 96px/1.1 Fr}}.bub b{{display:block;font:800 40px Fi;color:#8A7A70;margin-bottom:18px}}.bub em{{font-style:normal;color:#C98A12}}
.end{{display:flex;flex-direction:column;justify-content:center;padding:0 90px}}
.end h1{{font:600 110px/1.02 Fr;margin:0}}.end h1 em{{font-style:normal;color:#FFD36E}}
.end p{{font:600 52px/1.35 Fi;color:#D9CFE6;margin:40px 0 0}}
.pill{{display:inline-block;margin-top:60px;background:#F2B33D;color:#3A2C26;font:800 60px Fi;padding:28px 56px;border-radius:99px}}
"""
TAG = '<div class="tag">real screen recording of topalready.github.io</div>'


def step(n, h, sub=""):
    return (f'<div class="s"><div class="top"><p class="h"><span class="n">{n}</span>{h}</p>'
            f'{f"<div class=sub>{sub}</div>" if sub else ""}</div><div class="ph"></div>{TAG}</div>')


def sat(i, h, sub):
    f = META["frames"][i]
    img = b64(str(SCR / f["file"]))
    return (f'<div class="s"><div class="top"><p class="h">{h}</p><div class="sub">{sub}</div></div>'
            f'<div class="sat"><img src="data:image/png;base64,{img}"></div>'
            f'<div class="cr">{f["date"]} satellite photo, as shown in the app · {CREDIT}</div></div>')


FR = {f["date"]: f for f in META["frames"]}
A, B = FR["Aug 2022"], FR["Feb 2025"]


def pair():
    im = lambda f, lab: (f'<div class="im"><img src="data:image/png;base64,{b64(str(SCR / f["file"]))}">'
                         f'<div class="lb">{lab}</div></div>')
    return (f'<div class="s"><div class="top"><p class="h">ur actual BTO: 👇</p>'
            f'<div class="sub">same spot from above · Aranda Breeze @ Yishun</div></div>'
            f'<div class="pair">{im(A, A["date"] + ": all trees 🌳")}{im(B, B["date"] + ": building site 🏗️")}</div>'
            f'<div class="cr" style="top:1800px">{A["date"]} + {B["date"]} satellite photos, as shown in the app · {CREDIT}</div></div>')


CARDS = {
    "hook1": ('<div class="s"><div class="top"><p class="h">ur reno moodboard:<br><span style="color:#FFD36E">300 pins</span> 📌✨</p></div>'
              '<div class="mb" style="top:520px"><div style=\"background:#E8D5C0\">🛋️</div><div style=\"background:#C9D8C5\">🪴</div><div style=\"background:#F2E3B3\">🪑</div><div style=\"background:#D8C8E8\">🛏️</div><div style=\"background:#F4CFC4\">🖼️</div><div style=\"background:#BFD7E0\">🛁</div><div style=\"background:#E3E0CF\">💡</div><div style=\"background:#F2B33D\">🍳</div><div style=\"background:#CFE3D0\">🧺</div></div>'),
    "hook2": pair(),
    "s1": step(1, "type ur BTO"),
    "s2": step(2, "see when it's done", "Aranda Breeze @ Yishun: HDB est. Jun 2028"),
    "s3": step(3, "watch it get built 👀", "2012 → 2025, real satellite photos"),
    "end": ('<div class="s end"><h1>moodboard ready? <em>check ur BTO</em> 🪰</h1>'
            '<p>search any BTO or new condo<br>free · no ads · no login</p><div><span class="pill">link in bio 🪰</span></div>'
            '<p style="font-size:42px;margin-top:64px">topalready.github.io</p></div>'),
}


async def render():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        async def shot(html, path, omit=False, clip=None):
            await pg.set_content(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{html}</body></html>')
            await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(150)
            await pg.screenshot(path=str(path), omit_background=omit, clip=clip)
        for k, h in CARDS.items(): await shot(h, OUT / f'{k}.png')
        await shot(f'<div style="width:210px;height:210px">{FLY}</div>', OUT / 'fly.png', True, {'x': 0, 'y': 0, 'width': 210, 'height': 210})
        await shot('<div style="width:660px;height:1428px;background:#000"><div style="width:660px;height:1428px;border-radius:56px;background:#fff"></div></div>',
                   OUT / 'mask.png', False, {'x': 0, 'y': 0, 'width': 660, 'height': 1428})
        await b.close()
asyncio.run(render())

ENC = ['-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast']
FLYXY = "x=850+8*sin(t*2.1):y=1560+12*sin(t*3.3)"
clips = []


def still(name, dur, fly=True):
    out = OUT / f'seg_{name}.mp4'; clips.append(out)
    fc = f"[0:v][1:v]overlay={FLYXY},format=yuv420p[o]" if fly else "[0:v]format=yuv420p[o]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-i', str(OUT / f'{name}.png'),
                    '-loop', '1', '-framerate', '30', '-i', str(OUT / 'fly.png'), '-filter_complex', fc, '-map', '[o]',
                    '-t', str(dur), *ENC, str(out)], check=True)


def screen(name, a, e, sp):
    out = OUT / f'seg_{name}_{len(clips)}.mp4'; clips.append(out)
    X, Y = (1080 - 660) // 2, 430 + 1
    fc = (f"[0:v]trim={a}:{e},setpts=(PTS-STARTPTS)/{sp},fps=30,scale=660:1428:flags=lanczos,format=rgba[sv];"
          f"[3:v]format=gray,scale=660:1428[m];[sv][m]alphamerge[sr];[1:v][sr]overlay={X}:{Y}[t];"
          f"[t][2:v]overlay={FLYXY}:shortest=1,format=yuv420p[o]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(SRC), '-loop', '1', '-framerate', '30', '-i', str(OUT / f'{name}.png'),
                    '-loop', '1', '-framerate', '30', '-i', str(OUT / 'fly.png'), '-loop', '1', '-i', str(OUT / 'mask.png'),
                    '-filter_complex', fc, '-map', '[o]', '-t', f'{(e - a) / sp:.3f}', *ENC, str(out)], check=True)


still("hook1", 2.4)
still('hook2', 3.0, fly=False)
start1 = EV.get('tap_find_my_project', EV['typing']) - 0.3
screen('s1', start1, EV['tap_result'] + 0.4, 1.6)
screen('s1', EV['tap_result'] + 0.4, EV['sheet_open'], 2.5)
screen('s2', EV['sheet_open'], EV['sheet_open'] + 3.0, 1.0)
screen('s3', EV['press_play'] - 0.3, EV['play_done'] + 0.4, 1.4)
still('end', 3.0)
(OUT / 'list.txt').write_text(''.join(f"file '{c}'\n" for c in clips))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(OUT / 'list.txt'), '-f', 'lavfi', '-t', '60',
                '-i', 'anullsrc=r=44100:cl=stereo', '-map', '0:v', '-map', '1:a', '-shortest', '-c:v', 'libx264', '-crf', '19',
                '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart',
                str(OUT / 'moodboard.mp4')], check=True)
print('done', OUT / 'moodboard.mp4')
