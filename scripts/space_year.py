"""The last 12 months of every project site from space (the "from space" timelapse).

Same satellite and crop as space.py, but instead of only the newest clear
picture this keeps the clearest one of each calendar month, from this month last year to
this month. A month with no clear view of a site gets no picture: it is left out here and
the site says so. Clouds are caught in two steps: the checks from space.py on each picture
alone, then stray() compares it with the site's own pictures before and after. Nothing is borrowed from another month, blended or colour-corrected.

Writes argv[1]/year.json and argv[1]/year/<lat_lng>/<date>.jpg. year.json lists the months
covered and, for each site, the dates it has a picture for. space_skip.json applies here
too: list a date there and the month falls back to its next clearest pass, or to a gap.
Run after space.py by .github/workflows/space.yml.
"""
import datetime, json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, rasterio
from rasterio.warp import transform
from rasterio.windows import Window, from_bounds
from PIL import Image
from space import BAD, HALF, ROOT, SG, clear, cloudy, scenes

SIZE = 240      # pixels saved per side: the crop is only 80 satellite pixels wide, so bigger adds nothing
MARGIN = 1000   # metres read around the outermost sites
CLOUD_LOOSE = 0.08  # first pass only: big white roofs score up to here too, stray() decides
CLOUD_MAX = 0.007   # share of a picture that may be a white patch missing before and after (0.0075+ was cloud by eye)
SHADOW_MAX = 0.015  # same for dark patches (cloud shadow)
HAZE_MAX = 30       # overall brightening (0-255) compared with the pictures around it


def months(today):
    """The 13 calendar months from this month last year to this month, as YYYY-MM."""
    n = today.year * 12 + today.month - 1
    return [f"{i // 12}-{i % 12 + 1:02d}" for i in range(n - 12, n + 1)]


class Band:
    """One band of one pass over all of Singapore, read once and then cut up per site."""

    def __init__(self, href, box):
        with rasterio.open(href) as ds:
            self.crs, self.res = ds.crs, ds.res[0]
            (x0, x1), (y0, y1) = transform("EPSG:4326", ds.crs, [box[0], box[2]], [box[1], box[3]])
            w = from_bounds(x0 - MARGIN, y0 - MARGIN, x1 + MARGIN, y1 + MARGIN, ds.transform)
            c0, r0 = max(0, int(w.col_off)), max(0, int(w.row_off))
            w = Window(c0, r0, min(ds.width - c0, int(w.width) + 1), min(ds.height - r0, int(w.height) + 1))
            self.a, t = ds.read(window=w), ds.window_transform(w)
            self.left, self.top = t.c, t.f
            self.scale, self.offset = (ds.scales[0] or 1), (ds.offsets[0] or 0)
            if self.scale == 1:  # see refl() in space.py
                self.scale, self.offset = 0.0001, -0.1

    def cut(self, x, y, half):
        n = round(half / self.res)
        c, r = round((x - self.left) / self.res), round((self.top - y) / self.res)
        if r < n or c < n or r + n > self.a.shape[1] or c + n > self.a.shape[2]:
            return self.a[:, :0, :0]  # site is off the edge of this pass
        return self.a[:, r - n:r + n, c - n:c + n]

    def refl(self, x, y, half):
        return self.cut(x, y, half)[0].astype("float32") * self.scale + self.offset


def load_sites():
    data, sites = json.load(open(ROOT / "data.json")), {}
    for row in data["bto"] + data["condo"]:
        ll = row[-1]
        if isinstance(ll, list) and len(ll) == 2:
            sites[f"{ll[0]:.4f},{ll[1]:.4f}"] = ll
    return sites


def look(f, sites, skip):
    """Check one satellite pass against every site. Returns {site: (date, picture)} where it looks clear."""
    day, A, got = f["properties"]["datetime"][:10], f["assets"], {}
    scl = Band(A["scl"]["href"], SG)
    xs, ys = transform("EPSG:4326", scl.crs, [ll[1] for ll in sites.values()], [ll[0] for ll in sites.values()])
    ok = []
    for k, x, y in zip(sites, xs, ys):
        m = scl.cut(x, y, HALF + 200)
        if m.size and day not in skip.get(k, []) and np.isin(m, BAD).mean() <= 0.01:
            ok.append((k, x, y, m[0]))
    if not ok:
        return got
    blue, red, vis = (Band(A[b]["href"], SG) for b in ("blue", "red", "visual"))
    for k, x, y, m in ok:
        b, r, rgb = blue.refl(x, y, HALF + 100), red.refl(x, y, HALF + 100), vis.cut(x, y, HALF)
        if not b.size or not rgb.size:
            continue
        if cloudy(b, r) <= CLOUD_LOOSE and clear(m, rgb):
            got[k] = (day, np.moveaxis(rgb, 0, -1).copy())
    return got


def solid(mask, n, edge=False):
    """Keep only patches at least 2n+1 pixels across, marked at their centres, so lone glinting roofs don't count."""
    keep, m = np.ones_like(mask), np.pad(mask, n, constant_values=edge)
    h, w = mask.shape
    for i in range(2 * n + 1):
        for j in range(2 * n + 1):
            keep &= m[i:i + h, j:j + w]
    return keep


def stray(pics, i):
    """Judge picture i against the same spot at other times: (share under cloud, share in cloud shadow, overall haze).

    A cloud is a white patch that is missing both before and after; its shadow is a dark one. A new
    roof or cleared land stays, and bare soil is orange rather than white, so real building work is
    not mistaken for cloud.
    """
    img = pics[i][1].astype("int16")
    lum, blue = img.mean(axis=2), img[..., 2]
    sides = [side for side in (pics[max(0, i - 3):i], pics[i + 1:i + 4]) if side]
    if not sides:
        return 1.0, 1.0, 0.0  # nothing to compare with, so we can't vouch for it
    # The first and last picture can only be compared one way, where fresh building work looks just as
    # new as a cloud does. There, only a neutral white counts as cloud, and only a big dark area as shadow.
    end = len(sides) == 1
    white, dark, lift = blue >= (0.93 if end else 0.8) * img[..., 0], np.ones(lum.shape, bool), []
    for side in sides:
        diff = blue - np.median([p[1][..., 2] for p in side], axis=0)
        lift.append(float(np.median(diff)))
        white &= diff - max(0, lift[-1]) > 40
        ref = np.median([p[1].mean(axis=2) for p in side], axis=0)
        dark &= (lum < 0.72 * ref) & (lum - ref - np.median(lum - ref) < -15)
    cloud = ~solid(~solid(white, 1), 1, edge=True)  # patches of 3 x 3 or more, grown back to full size
    return float(cloud.mean()), float(solid(dark, 2).mean()) / (5 if end else 1), min(lift)


def choose(pics):
    """The clearest picture of each month from all of a site's candidates."""
    pics, best = sorted(pics, key=lambda p: p[0]), {}
    for i, (day, img) in enumerate(pics):
        cloud, shadow, haze = stray(pics, i)
        if cloud > CLOUD_MAX or shadow > SHADOW_MAX or haze > HAZE_MAX:
            continue
        score = cloud + shadow + max(0, haze) / 2000
        if day[:7] not in best or score < best[day[:7]][0]:
            best[day[:7]] = (score, day, img)
    return {mon: (day, img) for mon, (_, day, img) in best.items()}


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "space_out")
    sites, today = load_sites(), datetime.date.today()
    try:
        skip = json.load(open(ROOT / "space_skip.json"))
    except Exception:
        skip = {}
    span, found, failed = months(today), {}, 0
    feats = scenes(span[0] + "-01", today.isoformat())
    print(len(sites), "sites,", len(feats), "satellite passes,", span[0], "to", span[-1])
    feats = [f for f in feats if f["properties"].get("eo:cloud_cover", 0) <= 95]
    with ThreadPoolExecutor(6) as pool:  # nearly all the time is spent downloading
        jobs = [(f, pool.submit(look, f, sites, skip)) for f in feats]
        for f, job in jobs:
            try:
                got = job.result()
            except Exception as ex:
                failed += 1
                print("pass failed", f.get("id"), ex)
                continue
            print(f["properties"]["datetime"][:10], f["id"], "clear for", len(got), flush=True)
            for k, pic in got.items():
                found.setdefault(k, []).append(pic)
    best = {k: b for k, b in ((k, choose(pics)) for k, pics in found.items()) if b}
    # A gap must mean "too cloudy", never "the download broke", so a bad run publishes nothing.
    if failed > 0.05 * max(1, len(feats)) or len(best) < 0.5 * len(sites):
        sys.exit(f"{failed} of {len(feats)} passes failed, {len(best)} of {len(sites)} sites have pictures; not publishing")
    index = {}
    for k, slots in best.items():
        folder = out / "year" / k.replace(",", "_")
        folder.mkdir(parents=True, exist_ok=True)
        for mon in sorted(slots):
            day, img = slots[mon]
            Image.fromarray(img).resize((SIZE, SIZE), Image.LANCZOS).save(folder / f"{day}.jpg", "JPEG", quality=85)
            index.setdefault(k, []).append(day)
    json.dump({"checked": today.isoformat(), "months": span, "sites": index}, open(out / "year.json", "w"), separators=(",", ":"))
    n = sorted(len(v) for v in index.values())
    print("year:", len(index), "of", len(sites), "sites; months with a picture: fewest", n[0], "median", n[len(n) // 2], "most", n[-1])


if __name__ == "__main__":
    main()
