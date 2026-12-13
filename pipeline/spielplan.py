"""Städteliga – Saison-Spielplan (jede gegen jede, 15 Spieltage à 7 Spiele, 1 Stadt spielfrei)."""
import json, itertools, random, sys
m = json.load(open("daten/matrix_winter_2024_25.json"))
S, K = m["staedte"], m["kennzahlen"]
staedte = list(S)
def tie(a, b):
    out = []
    for k, d in K.items():
        if round(S[a]["werte"][k], d["dezimalen"]) == round(S[b]["werte"][k], d["dezimalen"]):
            out.append(k)
    return out
def runden(order):
    t = order + ["FREI"]; n = len(t); R = []
    for r in range(n - 1):
        paare = []
        for i in range(n // 2):
            a, b = t[i], t[n - 1 - i]
            if r % 2: a, b = b, a
            paare.append((a, b))
        R.append(paare)
        t = [t[0]] + [t[-1]] + t[1:-1]
    return R
best = None
for seed in range(4000):
    rnd = random.Random(seed); o = staedte[:]; rnd.shuffle(o)
    R = runden(o)
    for i, r in enumerate(R):
        spiele = [p for p in r if "FREI" not in p]
        if any(tie(a, b) for a, b in spiele):
            continue
        quer = sum(S[a]["land"] != S[b]["land"] for a, b in spiele)
        # Sieger-Vielfalt: Anzahl verschiedener Länder unter Siegern
        score = quer
        if not best or score > best[0]:
            best = (score, seed, i, R)
    if best and best[0] == 7:
        break
score, seed, i, R = best
R = R[i:] + R[:i]   # Woche 1 = gleichstandsfreie Runde
print("seed", seed, "Länderduelle in Woche 1:", score)
plan = []
for w, r in enumerate(R, 1):
    spiele = [p for p in r if "FREI" not in p]
    frei = [x for p in r for x in p if "FREI" in p and x != "FREI"][0]
    # Länder-Mix über die Woche: Länderduelle zuerst verteilen
    spiele.sort(key=lambda p: (S[p[0]]["land"] == S[p[1]]["land"]))
    plan.append({"spieltag": w, "spielfrei": frei,
                 "spiele": [{"spiel": n, "heim": a, "gast": b} for n, (a, b) in enumerate(spiele, 1)]})
json.dump({"saison": "2026/27", "start": "2026-12-14", "spieltage": plan}, open("daten/spielplan_2026_27.json", "w"), ensure_ascii=False, indent=1)
# Prüfung
alle = [frozenset((s["heim"], s["gast"])) for p in plan for s in p["spiele"]]
assert len(alle) == 105 and len(set(alle)) == 105
