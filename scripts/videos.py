"""Finds the newest on-site progress video for each unfinished BTO and saves it to videos.json.

Uses the YouTube Data API with the key in YOUTUBE_API_KEY (without a key it only drops stale data).
A video is matched by its title alone, so the rules are strict: the title must name the project and
read like a site update, and must not be a review, 3D model, renovation or launch video. When two
launches share a name, neither gets a video, because the title can't tell them apart.
Google allows 100 searches a day, so projects take turns; every saved video is re-checked on each run,
and nothing is kept for more than 25 days without a re-check (YouTube's own limit is 30).
Wrong match? Add the video id to scripts/videos_block.json."""
import datetime, json, os, re, urllib.error, urllib.parse, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT, BLOCK = os.path.join(ROOT, "videos.json"), os.path.join(ROOT, "scripts", "videos_block.json")
API = "https://www.googleapis.com/youtube/v3/"
SEARCHES, KEEP, MAX_AGE, MAX_STALE = 80, 3, 365, 25   # searches a run, spares per project, days, days

MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
GOOD = re.compile(r"\b(progress|construction|under construction|site (?:update|visit|walk)|update)\b")
BAD = re.compile(r"\b(3d|virtual|model(?:ling)?|review|renovation|reno|interior|tour|fly ?through|animation|show ?flat|"
                 r"analysis|feng ?shui|resale|ballot\w*|price|pricing|worth|should you|apply|applying|site plan|defects?|traffic)\b")


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def norm(s):
    s = s.lower().replace("’", "'").replace("'", "")
    return " ".join(re.sub(r"[^a-z0-9&,/+]+", " ", s).split())


def core(name):
    """'Rail Green I & II @ CCK' -> 'rail green'"""
    s = re.sub(r"\(.*?\)|@.*", "", name)
    return norm(re.sub(r"\s+I\s*&\s*II\s*$", "", s.strip()))


def patterns(names):
    """name -> regex. Also reads shared names such as 'Ghim Moh Ascent & Natura'."""
    cores = {n: core(n) for n in names}
    count = {}
    for c in cores.values():
        count[c] = count.get(c, 0) + 1
    out = {}
    for n, c in cores.items():
        if count[c] > 1:
            continue
        words = c.split()
        alts = [re.escape(c)]
        head, last = " ".join(words[:-1]), words[-1]
        sib = [o.split()[-1] for o in count if o != c and o.split()[:-1] == words[:-1]]
        if head and sib:
            alts.append(rf"{re.escape(head)} (?:(?:{'|'.join(map(re.escape, sib))})(?: i & ii)? ?(?:&|,|/|\+|and) ?)+{re.escape(last)}")
        out[n] = re.compile(rf"\b(?:{'|'.join(alts)})\b")
    return out


def title_date(title, uploaded):
    """Date the maker put in brackets, as YYYY-MM or YYYY-MM-DD. Ignored if it is after the upload."""
    for tag in re.findall(r"[\[(❲【]\s*([^\])❳】]{3,20}?)\s*[\])❳】]", title):
        t = tag.lower().replace(".", "")
        d = mo = yr = None
        if m := re.fullmatch(r"(?:(\d{1,2})\s+)?([a-z]{3,9})\s+(\d{4}|\d{2})", t):
            d, mo, yr = m[1], MONTHS.get(m[2][:3]), int(m[3])
        elif m := re.fullmatch(r"(\d{1,2})[_/](\d{4}|\d{2})", t):
            mo, yr = int(m[1]), int(m[2])
        if not mo or not 1 <= mo <= 12:
            continue
        yr += 2000 if yr < 100 else 0
        try:
            datetime.date(yr, mo, int(d or 1))
        except ValueError:
            continue
        got = f"{yr}-{mo:02d}" + (f"-{int(d):02d}" if d else "")
        if got[:7] <= uploaded[:7] and (not d or got <= uploaded):
            return got
    return ""


def matches(title, uploaded, pats):
    t = norm(title)
    if BAD.search(t) or not (GOOD.search(t) or title_date(title, uploaded)):
        return []
    return [n for n, p in pats.items() if p.search(t)]


def sg_day(iso):
    t = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")) + datetime.timedelta(hours=8)
    return t.date().isoformat()


def call(path, key, **q):
    req = urllib.request.Request(API + path + "?" + urllib.parse.urlencode(q), headers={"X-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def unfinished(data, overrides):
    hdb = data.get("hdb") or {}
    return [b[0] for b in data["bto"]
            if not (overrides.get("BTO:" + b[0]) or {}).get("top")
            and not (b[0] in hdb and hdb[b[0]][0] >= hdb[b[0]][1])]


def turn(names, day, n):
    """Which projects to search today: everyone gets a turn before anyone gets a second."""
    if len(names) <= n:
        return names
    start = day.toordinal() * n % len(names)
    return (names + names)[start:start + n]


def pick(found, details, names, pats, launches, blocked, today):
    """Newest videos per project, using only what YouTube says about each video right now."""
    oldest, out = (today - datetime.timedelta(days=MAX_AGE)).isoformat(), {}
    for vid in found:
        v = details.get(vid)
        if not v or vid in blocked:
            continue
        s, st = v["snippet"], v["status"]
        if not st.get("embeddable") or st.get("privacyStatus") != "public" or s.get("liveBroadcastContent") == "upcoming":
            continue
        up = sg_day(s["publishedAt"])
        when = title_date(s["title"], up)
        for n in matches(s["title"], up, pats):
            shot = when or up
            if n in names and shot >= oldest[:len(shot)] and shot[:7] >= (launches.get(n) or ""):
                out.setdefault("BTO:" + n, []).append({"id": vid, "title": s["title"], "by": s["channelTitle"], "ch": s["channelId"], "up": up, "date": when})
    for v in out.values():
        v.sort(key=lambda x: (x["date"] or x["up"], x["up"]), reverse=True)
        del v[KEEP:]
    return out


def main():
    now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)
    today, key = now.date(), os.environ.get("YOUTUBE_API_KEY", "").strip()
    old = load(OUT, {"checked": "", "videos": {}})
    data, overrides = load(os.path.join(ROOT, "data.json"), None), load(os.path.join(ROOT, "overrides.json"), {})
    names = unfinished(data, overrides)
    try:
        if not key:
            raise RuntimeError("no YOUTUBE_API_KEY")
        pats = patterns([b[0] for b in data["bto"]])
        found = dict.fromkeys(v["id"] for vs in old["videos"].values() for v in vs)
        after = (now - datetime.timedelta(days=MAX_AGE + 8)).strftime("%Y-%m-%dT00:00:00Z")
        searchable = [n for n in names if n in pats]
        for n in turn(searchable, today, int(os.environ.get("VIDEO_SEARCHES") or SEARCHES)):
            r = call("search", key, part="id", q=f'"{core(n)}" BTO progress', type="video", order="date",
                     videoEmbeddable="true", publishedAfter=after, regionCode="SG", maxResults=25)
            found.update(dict.fromkeys(i["id"]["videoId"] for i in r.get("items", [])))
        ids, details = list(found), {}
        for i in range(0, len(ids), 50):
            for v in call("videos", key, part="snippet,status", id=",".join(ids[i:i + 50]), maxResults=50).get("items", []):
                details[v["id"]] = v
        launches = {b[0]: b[2] for b in data["bto"]}
        new = {"checked": today.isoformat(),
               "videos": pick(ids, details, set(names), pats, launches, set(load(BLOCK, [])), today)}
        print(f"videos: {len(new['videos'])} of {len(names)} unfinished BTOs, {len(ids)} videos looked at")
    except (RuntimeError, urllib.error.URLError, TimeoutError, KeyError, ValueError) as e:
        print(f"::warning::videos not refreshed: {type(e).__name__} {getattr(e, 'code', '') or (e if isinstance(e, RuntimeError) else '')}")
        limit = (today - datetime.timedelta(days=MAX_STALE)).isoformat()
        if old["checked"] >= limit or not old["videos"]:
            return
        new = {"checked": "", "videos": {}}
    with open(OUT, "w") as f:
        json.dump(new, f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
