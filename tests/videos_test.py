"""Run: python tests/videos_test.py   (no network)"""
import datetime, json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from videos import matches, patterns, pick, title_date, turn

names = [b[0] for b in json.load(open(os.path.join(ROOT, "data.json")))["bto"]]
P = patterns(names)
UP = "2026-12-01"
m = lambda t: sorted(matches(t, UP, P))
# Real titles, seen on YouTube on 31 Dec 2026
assert m("🏗[Sep 26] Petir Park Edge & Bangkit Breeze HDB BTO Construction Update") == ["Bangkit Breeze", "Petir Park Edge"]
assert m("🏗[Sep 26] Kallang View, Kallang Horizon & Verandah@Kallang HDB BTO Construction Update") == ["Kallang Horizon", "Kallang View", "Verandah @ Kallang"]
assert m("🏗️ ❲18 Oct 2026❳ Ghim Moh Ascent & Natura HDB BTO site progress 😷👣🌤️") == ["Ghim Moh Ascent", "Ghim Moh Natura"]
assert m("🏗[Nov 26] Aranda Breeze HDB BTO ⏩️ 4 years after Nov 2022 launch") == ["Aranda Breeze @ Yishun"]
assert m("[15 Mar 2026] King George's Heights HDB BTO Construction Progress") == ["King George’s Heights"]
assert m("Tampines Bliss (24 Jun 2026)") == ["Tampines Bliss"]
assert m("Rail Green II @ CCK May Progress 2026") == ["Rail Green I & II @ CCK"]
for t in ("Dakota Crest BTO Virtual Tour - Detailed 3D Model", "Dakota Crest HDB BTO Review (Feb 2022) with 3D Virtual Model Flythrough",
          "Bishan Ridges Singapore BTO 2020 - Traffic Situation", "Woodlands South Plains August 2022 BTO 3D Model",
          "Dakota Breeze HDB BTO 2Rm 48 sq mtr- Renovated!", "🏗️ ❲29 Aug 2026❳ Alexandra Peaks HDB BTO site progress"):
    assert m(t) == [], t   # the last one: two launches share the name
d = lambda t, up=UP: title_date(t, up)
assert d("❲18 Oct 2026❳ x") == "2026-10-18" and d("[Sep 26] x") == "2026-09" and d("[8_26] x") == "2026-08" and d("(June 2026)") == "2026-06"
assert d("[Nov 26] x", "2026-10-02") == "" and d("(Dec 2023 & Jul 2025 BTO Launch)") == ""
assert set(turn(names, datetime.date(2026, 12, 31), 80)) | set(turn(names, datetime.date(2027, 1, 1), 80)) == set(names)


def v(title, up, **st):
    return {"snippet": {"title": title, "publishedAt": up + "T04:00:00Z", "channelTitle": "C", "channelId": "U"},
            "status": {"embeddable": True, "privacyStatus": "public", **st}}


D = {"a": v("[Mar 2026] Bangkit Breeze BTO progress", "2026-03-20"), "b": v("[Sep 26] Bangkit Breeze BTO progress", "2026-09-20"),
     "c": v("[Nov 26] Bangkit Breeze BTO progress", "2026-11-20", embeddable=False), "d": v("Bangkit Breeze BTO progress", "2024-01-01"),
     "e": v("Bangkit Breeze BTO progress", "2026-12-01")}
got = pick(["a", "b", "c", "d", "e", "gone"], D, {"Bangkit Breeze"}, P, {"Bangkit Breeze": "2025-07"}, {"e"}, datetime.date(2026, 12, 31))
assert [x["id"] for x in got["BTO:Bangkit Breeze"]] == ["b", "a"]
print("videos checks passed")
