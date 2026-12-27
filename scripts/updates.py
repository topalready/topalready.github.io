"""Keeps updates.json: dated changes to each project, shown as "Latest updates" on the site.

Runs in the publish workflow after the data refresh. It compares today's data with what it saw
last time (scripts/updates_state.json) and records only real changes:
  top     completion or TOP confirmed (HDB's list, or a hand-checked override)
  blocks  HDB's completed-blocks count changed
  est     the estimated date changed
A project seen for the first time is remembered without an update. Dates are Singapore dates of
when our records changed, not when the event itself happened."""
import datetime, json, os

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT, STATE = os.path.join(ROOT, "updates.json"), os.path.join(ROOT, "scripts", "updates_state.json")


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def snapshot(data, overrides):
    out = {}
    for kind, rows in (("BTO", data["bto"]), ("Condo", data["condo"])):
        for r in rows:
            key = f"{kind}:{r[0]}"
            o = overrides.get(key) or {}
            h = (data.get("hdb") or {}).get(r[0]) if kind == "BTO" else None
            out[key] = {
                "est": o.get("est") or ((r[4] or r[3]) if kind == "BTO" else r[2]),
                "top": o.get("top") or (str(h[2]) if h and h[0] >= h[1] else ""),
                "blocks": h[:2] if h else None,
            }
    return out


def changes(old, new, day):
    if new["top"]:
        return [[day, "top", new["top"]]] if not old["top"] else []
    out = []
    if old["est"] and new["est"] and old["est"] != new["est"]:
        out.append([day, "est", old["est"], new["est"]])
    if new["blocks"] and new["blocks"] != old["blocks"]:
        out.append([day, "blocks", old["blocks"], new["blocks"]])
    return out


def main():
    day = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).date().isoformat()
    now = snapshot(load(os.path.join(ROOT, "data.json"), None), load(os.path.join(ROOT, "overrides.json"), {}))
    state, log, n = load(STATE, {}), load(OUT, {}), 0
    for key, new in now.items():
        found = changes(state[key], new, day) if key in state else []
        if found:
            log.setdefault(key, []).extend(found)
            n += len(found)
        state[key] = new
    for path, value in ((OUT, log), (STATE, state)):
        with open(path, "w") as f:
            f.write("{\n" + ",\n".join(json.dumps(k, ensure_ascii=False) + ":" + json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in sorted(value.items())) + "\n}\n")
    print(f"updates: {n} new")


if __name__ == "__main__":
    main()
