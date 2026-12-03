"""Record a real screen video of the live app, as a phone user would use it, for Reels.

Runs in GitHub Actions (.github/workflows/record.yml). The flow:
  open the site (night lighting, the app's own setting) -> tap "Find my project" -> type the
  search -> tap the result (map flies there, sheet opens) -> scroll to "From above" ->
  press play on the satellite timelapse -> scroll to "Latest from space" -> close the sheet.
Frames come from Chrome's screencast at full phone resolution; events.json records when
each step happened so the edit can cut on them. Analytics calls are blocked so the
recording doesn't count as a visitor.
Usage: python scripts/posts/record.py <tag> <search text> <exact project name>
"""
import asyncio, base64, json, pathlib, subprocess, sys, time
from playwright.async_api import async_playwright

SITE = "https://topalready.github.io/"
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


async def main():
    tag, query, name = sys.argv[1], sys.argv[2], sys.argv[3]
    out = ROOT / "social" / "recordings" / tag
    fr = out / "frames"
    fr.mkdir(parents=True, exist_ok=True)
    frames, events, t0 = [], [], [None]

    def mark(what):
        events.append({"t": round(time.time() - t0[0], 2), "what": what})
        print(events[-1], flush=True)

    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        cx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                                 locale="en-SG", timezone_id="Asia/Singapore",
                                 record_video_dir=str(out / "pw"), record_video_size={"width": 390, "height": 844})
        await cx.add_init_script("try{localStorage.setItem('storeys.light','night');sessionStorage.setItem('storeys.v','1')}catch(e){}")
        await cx.route("**/rest/v1/events*", lambda r: r.abort())  # no analytics from the recording
        pg = await cx.new_page()
        cdp = await cx.new_cdp_session(pg)

        def on_frame(ev):
            if t0[0] is not None:
                n = len(frames)
                (fr / f"{n:05d}.jpg").write_bytes(base64.b64decode(ev["data"]))
                frames.append(round(time.time() - t0[0], 3))
            asyncio.ensure_future(cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]}))
        cdp.on("Page.screencastFrame", on_frame)

        await pg.goto(SITE, wait_until="networkidle", timeout=90000)
        await pg.wait_for_timeout(4000)  # map tiles settle
        t0[0] = time.time()
        await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 88, "maxWidth": 780, "maxHeight": 1688, "everyNthFrame": 1})
        mark("start")
        await pg.wait_for_timeout(2500)
        if await pg.locator("#welcome:not([hidden]) #welcomesearch").count():
            mark("tap_find_my_project")
            await pg.locator("#welcomesearch").tap()
        else:
            await pg.locator("#q").tap()
        await pg.wait_for_timeout(900)
        mark("typing")
        await pg.keyboard.type(query, delay=190)
        await pg.wait_for_timeout(1300)
        mark("tap_result")
        await pg.locator("#sugg [data-i]", has_text=name).first.tap()
        mark("flying")
        await pg.wait_for_selector("#sheetbody h2, #sheetbody h1", timeout=30000)
        mark("sheet_open")
        await pg.wait_for_timeout(4000)
        # load every satellite frame before scrolling there, so the timelapse doesn't show half-loaded tiles
        await pg.wait_for_selector(".aerial .aslide", timeout=20000)
        n = await pg.evaluate("+document.querySelector('.aerial .aslide').max+1")
        for i in range(n):
            try:
                await pg.wait_for_function("""i=>{const m=[...document.querySelectorAll(`.aerial .aframe[data-f="${i}"] img`)];
                    return m.length>0&&m.every(x=>x.complete&&x.naturalWidth>0)}""", arg=i, timeout=30000)
            except Exception:
                print("tiles incomplete", i)
        mark("scroll_to_from_above")
        await pg.evaluate("document.querySelector('.aerial').scrollIntoView({behavior:'smooth',block:'start'})")
        await pg.wait_for_timeout(2500)
        mark("press_play")
        await pg.locator(".aerial .aplay").tap()
        await pg.wait_for_timeout(1100 * n + 1500)
        mark("play_done")
        # tap "Share timelapse video": the app draws its own 9:16 timelapse. Headless Chrome has no share sheet,
        # so the app falls back to saving the file, which we keep as share.<ext> (exactly what a friend would receive).
        sh = pg.locator(".aerial .avid").first
        if await sh.count():
            bb = await sh.bounding_box()
            await pg.wait_for_timeout(800)
            mark("share_tap")
            events[-1]["box"] = bb
            async with pg.expect_download(timeout=120000) as dl:
                await sh.tap()
            d = await dl.value
            ext = d.suggested_filename.rsplit(".", 1)[-1]
            await d.save_as(str(out / f"share.{ext}"))
            mark("share_saved")
            await pg.wait_for_timeout(1800)
        sp =pg.locator(".aerial .space:not([hidden])")
        if await sp.count():
            await pg.wait_for_function("(()=>{const i=document.querySelector('.aerial .space img');return i&&i.complete&&i.naturalWidth>0})()", timeout=15000)
            mark("scroll_to_space")
            await pg.evaluate("document.querySelector('.aerial .space').scrollIntoView({behavior:'smooth',block:'center'})")
            await pg.wait_for_timeout(4000)
        mark("close_sheet")
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(4500)
        mark("end")
        await cdp.send("Page.stopScreencast")
        await cx.close()
        await b.close()

    # constant 30fps video from the screencast frames (each frame held until the next one)
    lst = out / "frames.txt"
    with lst.open("w") as f:
        for i, t in enumerate(frames):
            d = (frames[i + 1] if i + 1 < len(frames) else events[-1]["t"]) - t
            f.write(f"file 'frames/{i:05d}.jpg'\nduration {max(d, 0.001):.3f}\n")
        f.write(f"file 'frames/{len(frames) - 1:05d}.jpg'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf",
                    "fps=30,scale=780:1688:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                    str(out / "screen.mp4")], check=True)
    first = events[0]["t"]
    (out / "events.json").write_text(json.dumps({"name": name, "query": query, "frames": len(frames),
                                                 "events": events, "first_frame_t": frames[0] if frames else None}, indent=1))
    print("ok", len(frames), "frames")


asyncio.run(main())
