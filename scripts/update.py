"""Daily refresh of Storeys data.
BTO dates + delays: BTO HQ TOP tracker. BTO blocks/postal codes: OneMap.
Condo launch + expected TOP: EdgeProp new-launch pages."""
import json, re, time, html, urllib.parse, urllib.request, datetime, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import hdb

UA = "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/124 Safari/537.36"
DATA = os.path.join(os.path.dirname(__file__), "..", "data.json")
MONTHS = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

def onemap_token():
    """OneMap has answered every search with 401 Unauthorized since about 20 Nov 2026, so new projects get no
    map point. If a free OneMap account is set up (GitHub secrets ONEMAP_EMAIL and ONEMAP_PASSWORD), log in."""
    email, pw = os.environ.get("ONEMAP_EMAIL"), os.environ.get("ONEMAP_PASSWORD")
    if not (email and pw):
        print("::warning::No OneMap login set (ONEMAP_EMAIL / ONEMAP_PASSWORD); OneMap may refuse searches")
        return ""
    try:
        req = urllib.request.Request("https://www.onemap.gov.sg/api/auth/post/getToken",
                                     json.dumps({"email": email, "password": pw}).encode(),
                                     {"Content-Type": "application/json", "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.load(r).get("access_token", "")
    except Exception as e:
        print("::warning::OneMap login failed", e)
        return ""

ONEMAP_TOKEN = onemap_token()

def get(url, tries=2):
    for i in range(tries):
        try:
            h = {"User-Agent": UA}
            if ONEMAP_TOKEN and "onemap.gov.sg" in url:
                h["Authorization"] = ONEMAP_TOKEN
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            print("fetch failed", url, e)
            time.sleep(2)
    return ""

def next_data(s):
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s, re.S)
    return json.loads(m.group(1)) if m else None

# Sites OneMap can't find by name yet (no blocks or postal codes published)
KNOWN_SITES = {
    "Mount Pleasant Crest": [1.3297, 103.8344],  # former Old Police Academy, Thomson Road, by Mount Pleasant MRT
}

old = json.load(open(DATA))
old_bto = {r[0]: r for r in old["bto"]}
old_condo = {r[0]: r for r in old["condo"]}

# ---------- BTO ----------
raw = []
for p in range(1, 15):
    d = next_data(get(f"https://www.btohq.com/bto-top-tracker/{p}"))
    rows = (d or {}).get("props", {}).get("pageProps", {}).get("data")
    if not rows:
        break
    raw += rows
    time.sleep(0.5)
print("BTO HQ rows", len(raw))

def onemap(name):
    roads, blks, postals, ll = [], [], [], None
    q = urllib.parse.quote(name)
    for page in range(1, 7):
        s = get(f"https://www.onemap.gov.sg/api/common/elastic/search?searchVal={q}&returnGeom=Y&getAddrDetails=Y&pageNum={page}")
        try:
            j = json.loads(s)
        except Exception:
            break
        for it in j.get("results", []):
            if it["BUILDING"].upper() != name.upper():
                continue
            if it["ROAD_NAME"] not in ("NIL", "") and it["ROAD_NAME"] not in roads: roads.append(it["ROAD_NAME"])
            if it["BLK_NO"] not in ("NIL", "") and it["BLK_NO"] not in blks: blks.append(it["BLK_NO"])
            if it["POSTAL"] not in ("NIL", "") and it["POSTAL"] not in postals: postals.append(it["POSTAL"])
            if ll is None: ll = [round(float(it["LATITUDE"]), 4), round(float(it["LONGITUDE"]), 4)]
        if page >= j.get("totalNumPages", 1):
            break
        time.sleep(0.2)
    return "|".join(roads), " ".join(blks), " ".join(postals), ll

def point(name, addr=""):
    """Best-effort map point for a project: name variants, then postal code, then street."""
    base = re.sub(r"\(.*?\)", "", name).replace("’", "'").strip()
    plain = re.sub(r"\s+I\s*&\s*II", "", base)
    cands = [base, plain, plain.split("@")[0].strip(), plain.split("@")[0].strip() + " I"]
    cands += re.findall(r"\b\d{6}\b", addr)[:1]
    m = re.search(r"([A-Za-z][A-Za-z ']+(Road|Rd|Drive|Dr|Avenue|Ave|Street|St|Lane|Close|Way|Walk|Link|Central|Crescent|Rise|Green|Gardens|Grove|View|Place|Promenade|Vista|Circle|Boulevard))", addr)
    if m: cands.append(m.group(1))
    for c in cands:
        s = get("https://www.onemap.gov.sg/api/common/elastic/search?searchVal=" + urllib.parse.quote(c) + "&returnGeom=Y&getAddrDetails=N&pageNum=1")
        try:
            r = json.loads(s).get("results") or []
        except Exception:
            r = []
        if r:
            return [round(float(r[0]["LATITUDE"]), 4), round(float(r[0]["LONGITUDE"]), 4)]
        time.sleep(0.2)
    return None

bto = []
if len(raw) >= 0.7 * len(old["bto"]):
    names = [(x["PROJECT_DISPLAY_NAME"] or x["PROJECT_NAME"].replace("-", " ")).strip() for x in raw]
    launches = {}
    for x, name in zip(raw, names):
        launches.setdefault(name, set()).add(x["LAUNCH_DATE"][:7])
    seen_rows = set()
    for x, name in zip(raw, names):
        # BTO HQ sometimes lists the same project twice (1-2 Dec 2026: Tampines Nova, Bishan Terraces,
        # Teban Heights). Same name + same launch = one project; only different launches get a label.
        if (name, x["LAUNCH_DATE"][:7]) in seen_rows:
            print("BTO: skipped a repeated BTO HQ entry for", name)
            continue
        seen_rows.add((name, x["LAUNCH_DATE"][:7]))
        label = name
        if len(launches[name]) > 1:
            l = x["LAUNCH_DATE"][:7]
            label = f"{name} ({MONTHS[int(l[5:7])]} {l[:4]} launch)"
        prev = old_bto.get(label)
        if prev and prev[7]:
            roads, blks, postals, ll = prev[6], prev[7], prev[8], prev[9]
        else:
            roads, blks, postals, ll = onemap(name)
            if not blks and prev:
                roads, blks, postals, ll = prev[6], prev[7], prev[8], prev[9] or ll
        if not ll:
            ll = (prev[9] if prev else None) or point(name) or KNOWN_SITES.get(name)
        bto.append([label, x["PROJECT_TYPE"], x["LAUNCH_DATE"][:7], (x["ESTIMATED_TOP"] or "")[:7],
                    (x["ESTIMATED_DELAYED_TOP"] or "")[:7], x["REMARKS"] or "", roads, blks, postals, ll])
    # BTO HQ sometimes drops a project for a day or for good (Plantation Edge on 16 Nov 2026,
    # Heart of Yew Tee on 29 Nov 2026, neither complete). Keep yesterday's row so nobody's BTO vanishes
    # from the app; completion still only comes from HDB's list or a verified override.
    labels = {r[0] for r in bto}
    for r in old["bto"]:
        if r[0] in labels:
            continue
        # A "Name (Mon YYYY launch)" row whose plain Name is listed today with the same launch month
        # is a leftover copy from a day BTO HQ repeated the project, not a separate BTO: drop it.
        m = re.fullmatch(r"(.*) \((\w{3}) (\d{4}) launch\)", r[0])
        if m and m.group(1) in labels and r[2] == f"{m.group(3)}-{MONTHS.index(m.group(2)):02d}":
            print("BTO: dropped leftover repeated row", r[0])
            continue
        print("BTO: not on BTO HQ today, kept previous row for", r[0])
        labels.add(r[0])
        bto.append(r)
else:
    print("BTO source looks broken, keeping previous data")
    bto = old["bto"]

# ---------- Condos ----------
cand = list(old_condo.keys())
d = next_data(get("https://www.edgeprop.sg/new-launches"))
if d:
    pp = d["props"]["pageProps"]
    for k in ["MAPMARKER_NEWLAUNCHES", "MAPMARKER_PASTLAUNCHES", "latestLaunchesData", "upcomingLaunchesData"]:
        for x in pp.get(k) or []:
            n = (x.get("project_name") or x.get("title") or "").strip()
            if n and n.lower() not in [c.lower() for c in cand]:
                cand.append(n)
print("condo candidates", len(cand))

def slugs(n):
    b = n.lower().replace("’", "'").strip()
    a = re.sub(r"[^a-z0-9@&' ]", "", b)
    c = [a.replace(" ", "-"), re.sub(r"['&]", "", a).replace(" ", "-"), re.sub(r"\s*@\s*", "-", a).replace(" ", "-"),
         re.sub(r"\s+ec$", "", a).replace(" ", "-"), re.sub(r"[^a-z0-9 ]", "", b).replace(" ", "-")]
    return list(dict.fromkeys(re.sub("-+", "-", x) for x in c))

QM = {"Q1": "03", "Q2": "06", "Q3": "09", "Q4": "12"}
MON = {m: i for i, m in enumerate(["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"], 1)}
def parse_top(s):
    """EdgeProp completion date -> YYYY-MM. Handles 'Q4 2028', 'Dec 2028', '31 Dec 2028', '2028-12-31'."""
    s = (s or "").strip()
    m = re.match(r"(Q[1-4])\s*(\d{4})", s, re.I)
    if m: return f"{m.group(2)}-{QM[m.group(1).upper()]}"
    m = re.match(r"(\d{4})-(\d{2})", s)
    if m: return f"{m.group(1)}-{m.group(2)}"
    m = re.search(r"\b([A-Za-z]{3})[a-z]*\.?\s+(\d{4})\b", s)
    if m and m.group(1).lower() in MON: return f"{m.group(2)}-{MON[m.group(1).lower()]:02d}"
    return ""
def keep_old(n):
    """Keep yesterday's row for a project we couldn't refresh; fill in a map point if it has none."""
    r = list(old_condo[n])
    if len(r) > 4 and not r[4]:
        r[4] = point(n, r[3])
    print("condo: kept previous row for", n, "(map point", r[4], ")")
    condo.append(r)
def mnum(s): return int(s[:4]) * 12 + int(s[5:7])
condo, seen = [], set()
for n in cand:
    if n.lower() in seen:
        continue
    seen.add(n.lower())
    got = None
    for sl in slugs(n):
        t = get("https://www.edgeprop.sg/new-launches/" + urllib.parse.quote(sl, safe="@-,"), tries=1)
        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', t, re.S)
        if not m:
            continue
        try:
            det = json.loads(m.group(1))["props"]["pageProps"]["projectDetails"]["details"]
        except Exception:
            continue
        det = det if isinstance(det, list) else [det]
        def field(k):  # this project's own value only (related projects on the page are ignored)
            return next((str(x.get(k)) for x in det if isinstance(x, dict) and x.get(k)), "")
        cd, ld, sa = field("completion_date"), field("launch_date_text"), field("site_address")
        if cd or ld:
            got = (cd, ld[:7], sa)
            break
        time.sleep(0.3)
    if not got:
        if n in old_condo: keep_old(n)
        continue
    top = parse_top(got[0])
    launch = got[1] if re.match(r"\d{4}-\d{2}", got[1]) else ""
    if not top:  # date format we can't read: keep what we had rather than drop the project
        print("condo: unreadable completion date", repr(got[0]), "for", n)
        if n in old_condo: keep_old(n)
        continue
    if top < "2026-01":
        print("condo: dropped (completed before 2026)", n, top)
        continue
    if launch and mnum(top) - mnum(launch) < 18:
        print("condo: dropped (launch to TOP under 18 months)", n, launch, top)
        continue
    addr = html.unescape(got[2].encode().decode("unicode_escape", "ignore") if "\\u" in got[2] else got[2]).strip()
    prev = old_condo.get(n)
    ll = (prev[4] if prev and len(prev) > 4 else None) or point(n, addr)
    condo.append([n, launch, top, addr, ll])
if len(condo) < 0.7 * len(old["condo"]):
    print("Condo source looks broken, keeping previous data")
    condo = old["condo"]

now_sg = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
# "checked" = last time each source was read successfully (kept from before when a source fails)
checked = dict(old.get("checked") or {})
if bto is not old["bto"]:
    checked["bto"] = now_sg
if condo is not old["condo"]:
    checked["condo"] = now_sg
# ---------- Official completions: HDB's own list of completed blocks ----------
hdb_done = old.get("hdb") or {}
try:
    rows = hdb.fetch(lambda u: json.loads(get(u) or "{}"))
    if len(rows) > 10000:
        hdb_done = hdb.completed(bto, rows)
        checked["hdb"] = now_sg
        print("HDB completed-block matches:", len(hdb_done))
    else:
        print("HDB list looks incomplete, keeping previous", len(rows))
except Exception as e:
    print("HDB check failed, keeping previous", e)
out = {"updated": now_sg, "checked": checked, "bto": bto, "condo": condo, "hdb": hdb_done}
json.dump(out, open(DATA, "w"), ensure_ascii=False, separators=(",", ":"))
print("saved", len(bto), "BTO,", len(condo), "condos")
