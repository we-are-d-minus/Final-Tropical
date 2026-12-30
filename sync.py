"""ينقل تغييرات الأسئلة من الشيت إلى index.html (المحاضرات اللي اتغيرت في الشيت بس)."""
import csv, io, json, re, time, urllib.request

BASE = "https://docs.google.com/spreadsheets/d/e/2PACX-1vSwVc5tV5efxRvEI0rkVJrCwh5s9FGqefT90AHHatKREaxBmiHqy8wtDFYDKU6qOQFa7ZrVU4PyjoeY/pub?single=true&output=csv&gid="
TABS = {"QZ": "766687335", "GQ": "211811653", "VQ": "555001"}

def fetch(gid):
    with urllib.request.urlopen(f"{BASE}{gid}&t={int(time.time())}", timeout=60) as r:
        return r.read().decode("utf-8-sig")

def parse(text):
    """يرجع (أسئلة كل محاضرة، محاضرات فيها صف غلط)."""
    rows = list(csv.reader(io.StringIO(text, newline="")))
    if not rows or "section" not in ",".join(rows[0]).lower():
        raise ValueError("رد غير متوقع من الشيت")
    out, bad = {}, set()
    head = [h.strip().upper() for h in rows[0]]
    cols = [head.index(n) if n in head else d for n, d in zip("ABCDE", (3, 4, 5, 6, 9))]
    ai = head.index("ANSWER") if "ANSWER" in head else 7
    for n, row in enumerate(rows[1:], 2):
        r = [c.strip() for c in row] + [""] * len(head + [""] * 10)
        if not any(r):
            continue
        key = r[0].lower() + "|" + r[1].lower()
        opts = [r[i] for i in cols]
        ans = "ABCDE".find(r[ai].upper()) if len(r[ai]) == 1 else -1
        if not r[2] or ans < 0 or not opts[ans] or len([o for o in opts if o]) < 2:
            print(f"::warning::صف {n} فيه غلط ({key})")
            bad.add(key)
            continue
        out.setdefault(key, []).append(
            {"q": r[2], "o": [o for o in opts if o], "a": len([o for o in opts[:ans] if o])})
    return out, bad

def main():
    html = open("index.html", encoding="utf-8", newline="").read()
    try:
        state = json.load(open("sync-state.json", encoding="utf-8"))
    except FileNotFoundError:
        state = {}
    for name, gid in TABS.items():
        try:
            sheet, bad = parse(fetch(gid))
        except Exception as e:
            print(f"::warning::تخطيت {name}: {e}")
            continue
        m = re.search(rf"^var {name}=(\{{.*\}});", html, re.M)
        if not m:
            raise SystemExit(f"مش لاقي var {name} في index.html")
        data, old = json.loads(m.group(1)), state.get(name, {})
        # محاضرة فيها صف غلط: سيبها زي ما هي لحد ما الصف يتصلح
        for key in (set(sheet) | set(old)) - bad:
            new = sheet.get(key)
            if new == old.get(key):
                continue
            if key in old and data.get(key) not in (old[key], new):
                print(f"::warning::تعارض في {name} / {key}: اتاخدت نسخة الشيت")
            if new is None:
                data.pop(key, None)
                old.pop(key, None)
            else:
                data[key] = old[key] = new
        state[name] = old
        js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
        html = html[:m.start(1)] + js + html[m.end(1):]
    open("index.html", "w", encoding="utf-8", newline="").write(html)
    json.dump(state, open("sync-state.json", "w", encoding="utf-8"), ensure_ascii=False, sort_keys=True)

if __name__ == "__main__":
    main()
