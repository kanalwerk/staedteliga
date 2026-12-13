"""Städteliga – baut aus der Städte-Matrix ein Spiel (post.json für rendern.py).

  python3 spiel.py <matrix.json> "<Heim>" "<Gast>" <out/post.json> --spieltag 1 --spiel 1
        --naechstes "Linz" "Basel" --bilder bilder.json [--runden eistage,frosttage,tiefstwert]

Regeln (Phase 4, 04.12.2026):
- Die Frage bestimmt den Sieger: jede Kennzahl hat "sieg": "mehr" | "weniger".
- Gleichstand nach Rundung (angezeigte Stellen) -> Kennzahl wird übersprungen (Fehler, wenn zu wenige übrig).
- Quelle, Station und Zeitraum stehen auf jeder Runden-Karte.
"""
import argparse
import json
import pathlib
import sys


def runde_gewinner(k, a, b):
    ra, rb = round(a, k["dezimalen"]), round(b, k["dezimalen"])
    if ra == rb:
        return None
    if k["sieg"] == "mehr":
        return "heim" if ra > rb else "gast"
    return "heim" if ra < rb else "gast"


def baue(m, heim, gast, spieltag, spiel, naechstes, bilder, runden=None, tipp_label=None):
    K, S = m["kennzahlen"], m["staedte"]
    h, g = S[heim], S[gast]
    pool = runden or list(K)
    gewaehlt = []
    for key in pool:
        if key in h["werte"] and key in g["werte"] and runde_gewinner(K[key], h["werte"][key], g["werte"][key]):
            gewaehlt.append(key)
        if len(gewaehlt) == 3:
            break
    if len(gewaehlt) < 3:
        sys.exit(f"Zu wenige Kennzahlen ohne Gleichstand für {heim} – {gast}: {gewaehlt}")

    def team(name, extra=None):
        t = {"name": name, "land": S[name]["land"], "bild": bilder[name]["datei"], "bild_pos": bilder[name].get("pos", "50% 50%")}
        t.update(extra or {})
        return t

    label = f"Spieltag {spieltag} · Spiel {spiel}"
    motto = m.get("motto", f"Thema der Woche: {m['thema']}")
    duell = {"layout": "duell", "label": label, "thema_label": motto, "thema_hervor": m.get("motto_hervor"),
             "heim": team(heim), "gast": team(gast), "mitte": "gegen"}
    fragen = {"layout": "fragen", "label": f"{label} · 3 Runden", "symbol": "pokal", "headline": motto,
              "fragen": [{"symbol": K[k]["symbol"], "frage": K[k]["frage"]} for k in gewaehlt],
              "unter": "Wer holt welche Runde? Tipp mit – die Auflösung folgt."}
    stand, sieger_liste, runden_folien = [0, 0], [], []
    for i, key in enumerate(gewaehlt):
        k = K[key]
        w = runde_gewinner(k, h["werte"][key], g["werte"][key])
        vor = {"heim": stand[0], "gast": stand[1]}
        stand[0 if w == "heim" else 1] += 1
        sieger_liste.append(w)
        quelle = f"{h['quelle']} · {g['quelle']} · {m['zeitraum']}"
        if h["quelle"].split(",")[0] == g["quelle"].split(",")[0]:
            quelle = f"{h['quelle'].split(',')[0]} ({h['quelle'].split(', ')[1]}, {g['quelle'].split(', ')[1]}) · {m['zeitraum']}"
        runden_folien.append({
            "layout": "runde", "label": f"Runde {i + 1} von 3", "symbol": k["symbol"], "nr": i + 1,
            "headline": k["frage"], "einheit": k["einheit"], "dezimalen": k["dezimalen"],
            "heim": {"name": heim, "wert": h["werte"][key]}, "gast": {"name": gast, "wert": g["werte"][key]},
            "sieger": w, "stand_vorher": vor, "stand_nachher": {"heim": stand[0], "gast": stand[1]},
            "runden": sieger_liste + [None] * (3 - len(sieger_liste)),
            "quelle": quelle, "hinweis": k.get("hinweis")})
    sieger = heim if stand[0] > stand[1] else gast
    verlierer = gast if sieger == heim else heim
    if min(stand) == 0:
        unter = f"Alle 3 Runden und 3 Punkte gehen an {sieger}."
    else:
        i_v = next(i for i, w in enumerate(sieger_liste) if (heim if w == "heim" else gast) == verlierer)
        satz = K[gewaehlt[i_v]].get("satz", "{s} holt «" + K[gewaehlt[i_v]]["kurz"] + "»").format(s=verlierer)
        unter = f"{satz} – doch 2 von 3 Runden und 3 Punkte gehen an {sieger}."
    endstand = {"layout": "endstand", "label": "Endstand", "symbol": "pokal",
                "heim": {"name": heim, "punkte": stand[0]}, "gast": {"name": gast, "punkte": stand[1]},
                "headline": m.get("sieger_titel", "{s} holt 3 Punkte").format(s=sieger), "unter": unter}
    nh, ng = naechstes
    tipp = {"layout": "tipp", "label": tipp_label or f"Morgen · Spiel {spiel + 1}", "frage": "Wer gewinnt?",
            "heim": {"name": nh}, "gast": {"name": ng},
            "aufruf": "Schreib einfach den Namen der Stadt in die Kommentare.",
            "teilen": f"Schick das jemandem aus {heim} oder {gast}."}
    szenen = [{"dauer": 2.4, "folie": duell}, {"dauer": 6.2, "folie": fragen}]
    szenen += [{"dauer": 5.2, "folie": r} for r in runden_folien]
    szenen += [{"dauer": 2.6, "folie": endstand}, {"dauer": 5.5, "folie": tipp}]
    tags = " ".join("#" + x.lower().replace(" ", "").replace(".", "").replace("ü", "ue").replace("ö", "oe")
                    for x in (heim, gast)) + f" #{m['thema'].lower()} #städteliga"
    caption = (f"{heim} oder {gast}: {motto}\n"
               f"{label} der Städteliga: 3 Runden, 3 Punkte – wer holt sie? Die Auflösung kommt im Reel.\n"
               f"Morgen: {nh} gegen {ng}. Wer gewinnt? Schreib einfach den Namen der Stadt in die Kommentare.\n"
               f"Schick das jemandem aus {heim} oder {gast}.\n\n"
               f"Quellen: {h['quelle']}; {g['quelle']}; {m['zeitraum']}.\nMit KI erstellt.\n{tags}")
    return {
        "datum": m.get("abruf"), "thema": f"{heim} gegen {gast} ({m['thema']})",
        "quellen": [{"titel": v, "url": v} for v in m.get("quellen_url", {}).values()],
        "reel": {"datei": "reel.mp4", "cover": "cover.jpg", "schleife": True, "szenen": szenen},
        "karussell": {"format": "karte", "datei": "karussell_{n}.png",
                      "folien": [duell, fragen] + runden_folien + [endstand]},
        "bilder": [{"datei": "story.png", "format": "story",
                    "folie": dict(endstand, unter=f"Morgen: {nh} gegen {ng} – wer gewinnt?")}],
        "bildunterschrift": caption,
        "spiel": {"heim": heim, "gast": gast, "stand": stand, "sieger": sieger, "kennzahlen": gewaehlt},
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("matrix"); ap.add_argument("heim"); ap.add_argument("gast"); ap.add_argument("out")
    ap.add_argument("--spieltag", type=int, default=1); ap.add_argument("--spiel", type=int, default=1)
    ap.add_argument("--naechstes", nargs=2, required=True); ap.add_argument("--bilder", required=True)
    ap.add_argument("--runden"); ap.add_argument("--tipp-label")
    a = ap.parse_args()
    m = json.load(open(a.matrix, encoding="utf-8"))
    post = baue(m, a.heim, a.gast, a.spieltag, a.spiel, a.naechstes, json.load(open(a.bilder, encoding="utf-8")),
                a.runden.split(",") if a.runden else None, a.tipp_label)
    txt = json.dumps(post, ensure_ascii=False, indent=1)
    for d in ("St. Gallen",):  # Stadtnamen mit Leerzeichen nie umbrechen (nur in Texten, nicht in Dateinamen)
        txt = txt.replace(d, d.replace(" ", "\u00a0"))
    pathlib.Path(a.out).write_text(txt, encoding="utf-8")
    print(json.dumps(post["spiel"], ensure_ascii=False))
