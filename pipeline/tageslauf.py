"""Städteliga – Tagesteil ohne Veröffentlichung: Spiel des Tages finden, post.json bauen, Musik, rendern.

    python3 pipeline/tageslauf.py <D> [--repo .] [--musik ../musik] [--ohne-musik]

Gibt am Ende eine JSON-Zeile aus (Spiel, Stand, Sieger, Morgen, Musik, Ausgabeordner, Bildunterschrift).
Exit 4 = kein Spiel an D, oder gar keine Matrix passt zur Paarung (nichts veröffentlichen, im Bericht melden).
Fehlt die Matrix des Spieltags, wird die neueste passende Matrix verwendet ("matrix_ersatz" in der JSON-Zeile).
"""
import argparse, datetime as dt, json, os, pathlib, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("datum"); ap.add_argument("--repo", default=".")
ap.add_argument("--musik", default="../musik"); ap.add_argument("--ohne-musik", action="store_true")
a = ap.parse_args()
R = pathlib.Path(a.repo).resolve(); P = R / "pipeline"
D = dt.date.fromisoformat(a.datum)
plan = json.loads((R / "daten/spielplan_2026_27.json").read_text())


def finde(tag):
    for st in plan["spieltage"]:
        for s in st["spiele"]:
            if s["datum"] == str(tag):
                return st, s
    return None, None


st, sp = finde(D)
if not sp:
    print(json.dumps({"fehler": f"kein Spiel am {D}"}, ensure_ascii=False)); sys.exit(4)
def _passt(mpfad, heim, gast):  # Matrix liefert für die Paarung mind. 3 Kennzahlen ohne Gleichstand
    try:
        M = json.loads((R / mpfad).read_text()); S, K = M["staedte"], M["kennzahlen"]
        h, g = S[heim]["werte"], S[gast]["werte"]
    except Exception:
        return False
    return sum(1 for k, v in K.items() if k in h and k in g
               and round(h[k], v["dezimalen"]) != round(g[k], v["dezimalen"])) >= 3


# Vorrang hat das tägliche Veröffentlichen (Entscheid Timo 22.12.2026): fehlt die Matrix des Spieltags oder passt sie
# nicht zur Paarung, nimm die neueste vorhandene Matrix eines früheren (sonst späteren) Spieltags, die passt.
matrix = st.get("matrix"); ersatz = None
if not (matrix and (R / matrix).exists() and _passt(matrix, sp["heim"], sp["gast"])):
    nr = st["spieltag"]
    kandidaten = [s.get("matrix") for s in sorted(plan["spieltage"], key=lambda s: (s["spieltag"] > nr, -s["spieltag"] if s["spieltag"] < nr else s["spieltag"]))]
    for k in dict.fromkeys(m for m in kandidaten if m):
        if (R / k).exists() and _passt(k, sp["heim"], sp["gast"]):
            ersatz = {"geplant": matrix, "verwendet": k}; matrix = k; break
    else:
        print(json.dumps({"fehler": f"Spieltag {st['spieltag']}: keine passende Matrix (Thema fehlt)"}, ensure_ascii=False)); sys.exit(4)

st2, sp2 = finde(D + dt.timedelta(days=1))
if sp2:
    naechstes = [sp2["heim"], sp2["gast"]]
    label = f"Morgen · Spiel {sp2['spiel']}" if st2["spieltag"] == st["spieltag"] else f"Morgen · Spieltag {st2['spieltag']}"
else:
    naechstes = None

out = R / "posts" / str(D); out.mkdir(parents=True, exist_ok=True)
# Bildpfade relativ zum Post-Ordner
bilder = json.loads((R / "daten/bilder.json").read_text())
for v in bilder.values():
    v["datei"] = os.path.relpath(R / v["datei"], out)
(out / "bilder_rel.json").write_text(json.dumps(bilder, ensure_ascii=False))

cmd = [sys.executable, str(P / "spiel.py"), str(R / matrix), sp["heim"], sp["gast"], str(out / "post.json"),
       "--spieltag", str(st["spieltag"]), "--spiel", str(sp["spiel"]), "--bilder", str(out / "bilder_rel.json"),
       "--naechstes", *(naechstes or [sp["heim"], sp["gast"]])]
if naechstes:
    cmd += ["--tipp-label", label]
spiel = json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip().splitlines()[-1])

post = json.loads((out / "post.json").read_text())
if not naechstes:  # Saisonende: keine Tipp-Szene
    post["reel"]["szenen"] = [s for s in post["reel"]["szenen"] if s["folie"].get("layout") != "tipp"]
post["datum"] = str(D)
(out / "post.json").write_text(json.dumps(post, ensure_ascii=False, indent=1))
dauer = round(sum(s["dauer"] for s in post["reel"]["szenen"]), 1)

# Musik: ruhig, kein Titel der letzten 7 Tage
musik = None; wav = out / "musik.wav"
if not a.ohne_musik:
    verlauf = json.loads((R / "verlauf.json").read_text()) if (R / "verlauf.json").exists() else []
    def _titel(e):  # verlauf.json: musik als Text oder als {"titel": …}
        m = e.get("musik")
        return m.get("titel", "") if isinstance(m, dict) else (m or "")
    nicht = [_titel(e) for e in verlauf if e.get("datum", "") >= str(D - dt.timedelta(days=7)) and _titel(e)]
    for art in ("katalog", "ersatz"):
        if art == "katalog" and not pathlib.Path(a.musik).exists():
            continue
        c = [sys.executable, str(P / "musik.py"), art]
        c += [a.musik] if art == "katalog" else []
        c += ["--stimmung", "ruhig", "--dauer", str(dauer)]
        c += ["--nicht", ",".join(nicht)] if (art == "katalog" and nicht) else []
        c += ["--seed", D.strftime("%Y%m%d")] if art == "ersatz" else []
        c += [str(wav)]  # musik.py liest die Ausgabedatei als letztes Argument
        r = subprocess.run(c, capture_output=True, text=True)
        if r.returncode == 0 and wav.exists():
            musik = json.loads(r.stdout.strip().splitlines()[-1]); break

rc = [sys.executable, str(P / "rendern.py"), str(out / "post.json"), str(out / "out"), "--design", str(R / "design.json")]
if musik:
    rc += ["--audio", str(wav)]
r = subprocess.run(rc, capture_output=True, text=True)
print(json.dumps({"datum": str(D), "spieltag": st["spieltag"], "spiel": sp["spiel"], "thema": st.get("thema"), "matrix": matrix, "matrix_ersatz": ersatz,
                  "heim": sp["heim"], "gast": sp["gast"], "stand": spiel["stand"], "sieger": spiel["sieger"],
                  "morgen": naechstes, "reel_dauer": dauer, "musik": musik, "render_exit": r.returncode,
                  "render_log": r.stdout[-600:] + r.stderr[-600:], "ausgabe": str(out / "out"),
                  "sonntag": D.weekday() == 6, "bildunterschrift": post["bildunterschrift"]}, ensure_ascii=False))
sys.exit(3 if r.returncode == 3 else 0)
