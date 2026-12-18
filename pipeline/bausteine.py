"""Kanal-Werkstatt – Bausteine: Layouts für Karten, Stories, Karussells, Profilbild und Reel-Szenen.

Eine Folie ist ein dict mit "layout" und Inhaltsfeldern (Übersicht in README.md der Werkstatt).
Farben, Schriften, Wortmarke und Stichwort kommen aus design.json. Pro Kanal darf diese Datei
kopiert und angepasst werden (eigene Layouts in LAYOUTS ergänzen); werkstatt.py bleibt gleich.

Layouts: titel, text, karte, aufloesung, frage, zahl, liste, vergleich, aufruf, profil
Themen pro Folie: "hell", "dunkel", "akzent" (mit Foto automatisch "foto").
"""
from __future__ import annotations

import json
import pathlib

from werkstatt import FORMATE, SKALA, bild_uri, esc, woerter, zahl as fmt_zahl

# ------------------------------------------------------------------ Symbole (einfarbig, currentColor)
_S = {
    "sonne": '<circle cx="50" cy="50" r="19" fill="currentColor"/>' + "".join(
        f'<rect x="47" y="6" width="6" height="16" rx="3" fill="currentColor" transform="rotate({a} 50 50)"/>'
        for a in range(0, 360, 45)),
    "regen": '<g fill="currentColor"><circle cx="34" cy="46" r="15"/><circle cx="55" cy="36" r="20"/>'
             '<circle cx="74" cy="49" r="13"/><rect x="19" y="44" width="68" height="18" rx="9"/></g>' + "".join(
        f'<line x1="{x}" y1="74" x2="{x - 5}" y2="90" stroke="currentColor" stroke-width="6" stroke-linecap="round"/>'
        for x in (34, 52, 70)),
    "haken": '<path d="M18 52 L41 75 L84 27" fill="none" stroke="currentColor" stroke-width="11" '
             'stroke-linecap="round" stroke-linejoin="round"/>',
    "kreuz": '<path d="M24 24 L76 76 M76 24 L24 76" fill="none" stroke="currentColor" stroke-width="11" '
             'stroke-linecap="round"/>',
    "waage": '<g fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">'
             '<path d="M50 16 V84 M32 86 H68 M14 30 H86"/><path d="M20 30 L8 60 M20 30 L32 60 M80 30 L68 60 M80 30 L92 60"/>'
             '<path d="M6 60 Q20 76 34 60 Z M66 60 Q80 76 94 60 Z" fill="currentColor"/></g>'
             '<circle cx="50" cy="14" r="6" fill="currentColor"/>',
    "pin": '<path d="M50 92 C50 92 20 58 20 38 A30 30 0 0 1 80 38 C80 58 50 92 50 92 Z" fill="currentColor"/>'
           '<circle cx="50" cy="38" r="11" fill="var(--hg)"/>',
    "uhr": '<circle cx="50" cy="50" r="38" fill="none" stroke="currentColor" stroke-width="8"/>'
           '<path d="M50 28 V52 L66 62" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round"/>',
    "frage": '<circle cx="50" cy="50" r="40" fill="none" stroke="currentColor" stroke-width="8"/>'
             '<path d="M37 39 A13 13 0 1 1 55 51 Q50 54 50 61" fill="none" stroke="currentColor" stroke-width="8" '
             'stroke-linecap="round"/><circle cx="50" cy="74" r="5" fill="currentColor"/>',
    "paragraf": '<text x="50" y="80" text-anchor="middle" font-family="Inter Display" font-weight="800" '
                'font-size="86" fill="currentColor">§</text>',
    "stern": '<path d="M50 8 L61 38 L93 38 L67 57 L77 89 L50 70 L23 89 L33 57 L7 38 L39 38 Z" fill="currentColor"/>',
}


def symbol(name, d, groesse):
    eigen = d.get("symbole", {}).get(name)
    inner = eigen if eigen else _S.get(name, "")
    if not inner:
        return ""
    return f'<svg viewBox="0 0 100 100" width="{groesse}" height="{groesse}" aria-hidden="true">{inner}</svg>'


FEHLENDE_BILDER = []  # wird von rendern.py ausgewertet (fehlendes Bild = Problem, Folie wird ohne Foto gebaut)


def bild(base, rel):
    """data:-URI des Bildes oder "" (und Eintrag in FEHLENDE_BILDER), wenn die Datei fehlt."""
    if not rel:
        return ""
    p = pathlib.Path(base) / rel
    if not p.exists():
        FEHLENDE_BILDER.append(str(rel))
        return ""
    return bild_uri(p)


# ------------------------------------------------------------------ CSS aus design.json
def css(d, fmt):
    w, h, so, sr, su, sl = FORMATE[fmt]
    m = SKALA.get(fmt, 1.0)

    def px(n):
        return round(n * m)

    f = d["farben"]
    ti = d.get("schrift", {}).get("titel", "Inter Display")
    tx = d.get("schrift", {}).get("text", "Inter")
    r = d.get("radius", 32)
    return f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{w}px;height:{h}px;overflow:hidden;background:#000}}
body{{font-family:'{tx}';-webkit-font-smoothing:antialiased;font-kerning:normal}}
.folie{{position:absolute;inset:0;overflow:hidden;background:var(--hg);color:var(--tx)}}
.hell{{--hg:{f['hell']};--tx:{f['dunkel']};--ged:{f['ged_hell']};--fl:{f['flaeche_hell']};--li:{f['ged_hell']}55;
  --ak:{f['akzent']};--akt:{f['akzent_text']}}}
.dunkel{{--hg:{f['dunkel']};--tx:{f['hell']};--ged:{f['ged_dunkel']};--fl:{f['flaeche_dunkel']};--li:{f['ged_dunkel']}55;
  --ak:{f['akzent']};--akt:{f['akzent_text']}}}
.akzent{{--hg:{f['akzent']};--tx:{f['akzent_text']};--ged:{f['akzent_text']}cc;--fl:#ffffff24;--li:#ffffff66;
  --ak:{f['dunkel']};--akt:{f['hell']}}}
.foto{{--hg:{f['dunkel']};--tx:#ffffff;--ged:#ffffffd0;--fl:#ffffff26;--li:#ffffff66;--ak:{f['akzent']};--akt:{f['akzent_text']}}}
.rahmen{{position:absolute;inset:0;padding:{so}px {sr}px {su}px {sl}px;display:flex;flex-direction:column;gap:{px(34)}px}}
.box{{flex:1;min-height:0;overflow:hidden;display:flex;flex-direction:column;gap:{px(30)}px}}
.mitte{{justify-content:center}} .unten{{justify-content:flex-end}} .oben{{justify-content:flex-start}}
.zentriert{{align-items:center;text-align:center}}
.disp{{font-family:'{ti}';font-weight:800;letter-spacing:-.028em;line-height:1.02}}
.kopf{{display:flex;align-items:center;gap:{px(18)}px;flex:none;min-height:{px(52)}px}}
.kopf .sym{{display:flex;color:var(--tx)}}
.label{{font-weight:700;font-size:{px(28)}px;letter-spacing:.16em;text-transform:uppercase;color:var(--ged)}}
.badge{{margin-left:auto;font-weight:700;font-size:{px(26)}px;letter-spacing:.12em;text-transform:uppercase;
  border:3px solid currentColor;border-radius:999px;padding:{px(6)}px {px(18)}px;color:var(--tx)}}
.titel{{font-size:{px(128)}px;line-height:.98;letter-spacing:-.035em}}
.hl{{font-size:{px(82)}px}}
.unter{{font-size:{px(46)}px;font-weight:600;line-height:1.2;letter-spacing:-.01em}}
.txt{{font-size:{px(38)}px;line-height:1.42;font-weight:450}}
.txt p+p{{margin-top:.55em}}
.pk+.pk{{margin-top:.7em}}
.pt{{font-weight:700;font-size:.62em;letter-spacing:.14em;text-transform:uppercase;color:var(--ged);margin-bottom:.22em}}
.fuss{{flex:none;display:flex;justify-content:space-between;align-items:flex-end;gap:40px;padding-top:{px(22)}px;
  border-top:2px solid var(--li)}}
.quelle{{font-size:{px(23)}px;line-height:1.4;color:var(--ged);flex:1 1 0;min-width:0}}
.wm{{font-family:'{ti}';font-weight:800;font-size:{px(36)}px;letter-spacing:-.02em;white-space:nowrap;margin-left:auto}}
.hg-bild{{position:absolute;inset:0;overflow:hidden}}
.hg-bild img,.kbild img,.half img{{width:100%;height:100%;object-fit:cover;display:block}}
.verlauf{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.42) 0%,rgba(0,0,0,.18) 30%,
  rgba(0,0,0,.55) 62%,rgba(0,0,0,.86) 100%)}}
.kbild{{position:absolute;left:0;right:0;top:0;overflow:hidden}}
.kfade{{position:absolute;left:0;right:0;height:150px;background:linear-gradient(to bottom,transparent,var(--hg))}}
.optionen{{display:flex;flex-direction:column;gap:{px(20)}px}}
.opt{{display:flex;align-items:center;gap:{px(26)}px;background:var(--fl);border-radius:{r}px;padding:{px(22)}px {px(30)}px}}
.key{{flex:none;width:{px(88)}px;height:{px(88)}px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  font-family:'{ti}';font-weight:800;font-size:{px(50)}px;color:#fff;line-height:1}}
.otx{{font-size:{px(42)}px;font-weight:600;line-height:1.2;letter-spacing:-.01em}}
.ergebnis{{display:flex;align-items:center;gap:{px(22)}px;align-self:flex-start;background:{f.get('richtig', '#2F8F5B')};
  color:#fff;border-radius:999px;padding:{px(10)}px {px(30)}px {px(10)}px {px(12)}px;font-weight:700;font-size:{px(34)}px}}
.ergebnis .key{{width:{px(64)}px;height:{px(64)}px;font-size:{px(36)}px;background:#ffffff33}}
.zahl{{font-size:{px(250)}px;line-height:.9;letter-spacing:-.045em;font-variant-numeric:tabular-nums}}
.einheit{{font-size:{px(48)}px;font-weight:700;letter-spacing:-.01em;color:var(--ged)}}
.vgl{{display:flex;gap:{px(24)}px}}
.vgl>div{{flex:1;background:var(--fl);border-radius:{r}px;padding:{px(22)}px {px(26)}px}}
.vgl .vl{{font-size:{px(26)}px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--ged)}}
.vgl .vw{{font-family:'{ti}';font-weight:800;font-size:{px(64)}px;letter-spacing:-.03em;margin-top:6px}}
.liste{{display:flex;flex-direction:column;gap:{px(14)}px}}
.li{{display:flex;align-items:center;gap:{px(22)}px;background:var(--fl);border-radius:{r}px;padding:{px(18)}px {px(26)}px}}
.rang{{flex:none;width:{px(64)}px;font-family:'{ti}';font-weight:800;font-size:{px(52)}px;color:var(--ged)}}
.lname{{flex:1;font-size:{px(40)}px;font-weight:600}}
.lwert{{font-family:'{ti}';font-weight:800;font-size:{px(48)}px;white-space:nowrap}}
.lwert small{{font-family:'{tx}';font-weight:600;font-size:.5em;color:var(--ged);margin-left:.3em}}
.half{{position:absolute;overflow:hidden;background:var(--hg);color:var(--tx)}}
.schleier{{position:absolute;inset:0;background:var(--hg);opacity:.84}}
.hinhalt{{position:absolute;display:flex;flex-direction:column;justify-content:center;gap:{px(24)}px}}
.trenn{{position:absolute;left:0;right:0;display:flex;justify-content:center;align-items:center;z-index:3}}
.trenn span{{font-family:'{ti}';font-weight:800;font-size:{px(44)}px;background:var(--ak);color:var(--akt);
  border-radius:999px;padding:{px(8)}px {px(30)}px}}
.cta-frage{{font-size:{px(104)}px;line-height:1;letter-spacing:-.035em}}
.cta-vor{{font-size:{px(70)}px;letter-spacing:-.025em}}
.blase-wrap{{display:flex;justify-content:center;padding-bottom:{px(40)}px}}
.blase{{position:relative;background:var(--ak);color:var(--akt);font-family:'{ti}';font-weight:800;font-size:{px(170)}px;
  letter-spacing:-.03em;line-height:1;padding:{px(24)}px {px(60)}px {px(38)}px;border-radius:{px(60)}px;white-space:nowrap}}
.blase:after{{content:'';position:absolute;left:{px(84)}px;bottom:-{px(40)}px;border-width:{px(44)}px 0 0 {px(50)}px;
  border-style:solid;border-color:var(--ak) transparent transparent transparent}}
.cursor{{display:inline-block;width:.06em;height:.76em;background:currentColor;margin-left:.06em;vertical-align:-.03em;
  border-radius:3px;opacity:0}}
.cta-nach{{font-size:{px(44)}px;font-weight:600;line-height:1.25}}
.cta-teilen{{font-size:{px(38)}px;font-weight:500;line-height:1.3;color:var(--ged)}}
.handle{{flex:none;text-align:center;font-size:{px(36)}px;font-weight:600;letter-spacing:.03em;color:var(--ged)}}
.prof{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px;
  text-align:center}}
.prof .pz{{font-family:'{ti}';font-weight:800;font-size:{px(170)}px;line-height:.9;letter-spacing:-.045em}}
"""


# ------------------------------------------------------------------ Teile
def kopf(f, d, symbol_std=None):
    teile = []
    s = f.get("symbol", symbol_std)
    if s:
        teile.append(f'<span class="sym">{symbol(s, d, 50)}</span>')
    if f.get("label"):
        teile.append(f'<span class="label">{esc(f["label"])}</span>')
    if f.get("badge"):
        teile.append(f'<span class="badge">{esc(f["badge"])}</span>')
    return f'<div class="kopf">{"".join(teile)}</div>' if teile else ""


def fuss(f, d, wortmarke=True):
    zeilen = []
    if f.get("quelle"):
        zeilen.append(esc(f.get("quelle_vor", "Quelle: ") + f["quelle"]))
    if f.get("hinweis"):
        zeilen.append(esc(f["hinweis"]))
    links = f'<div class="quelle">{"<br>".join(zeilen)}</div>' if zeilen else ""
    rechts = f'<div class="wm">{esc(d.get("wortmarke", ""))}</div>' if wortmarke and d.get("wortmarke") else ""
    return f'<div class="fuss">{links}{rechts}</div>' if (links or rechts) else ""


def hintergrund(f, base, std="dunkel"):
    """Vollflächiges Foto mit Verlauf (Thema «foto») oder nichts (dann Thema der Folie bzw. std)."""
    src = bild(base, f.get("bild"))
    if not src:
        return "", f.get("thema", std)
    return (f'<div class="hg-bild"><img class="anim-zoom" src="{src}" style="object-position:{f.get("bild_pos", "50% 50%")}">'
            f'</div><div class="verlauf"></div>'), "foto"


def absaetze(f, feld="text", cls="txt", fit="0.62"):
    if f.get("punkte") and feld == "text":
        inner = "".join(f'<div class="pk"><div class="pt">{esc(t)}</div><div>{esc(x)}</div></div>' for t, x in f["punkte"])
        return f'<div class="{cls} anim-folge" data-fit="{fit}">{inner}</div>'
    wert = f.get(feld)
    if not wert:
        return ""
    liste = wert if isinstance(wert, list) else [wert]
    return f'<div class="{cls} anim-folge" data-fit="{fit}">' + "".join(f"<p>{esc(a)}</p>" for a in liste) + "</div>"


def optionen(opts, d, richtig=None):
    farben = d["farben"].get("option", ["#2E6DA4", "#C8553D", "#5B8C5A", "#8A5BB0"])
    zeilen = []
    for i, o in enumerate(opts):
        key = o.get("key", "ABCD"[i % 4])
        c = o.get("farbe") or farben[i % len(farben)]
        stil = ' style="opacity:.45"' if richtig and key != richtig else ""
        zeilen.append(f'<div class="opt"{stil}><div class="key" style="background:{c}">{esc(key)}</div>'
                      f'<div class="otx" data-fit="0.6">{esc(o.get("text", ""))}</div></div>')
    return f'<div class="optionen anim-folge">{"".join(zeilen)}</div>'


# ------------------------------------------------------------------ Layouts
def l_titel(f, d, fmt, base):
    hg, thema = hintergrund(f, base)
    teile = []
    if f.get("titel"):
        teile.append(f'<div class="titel disp anim-woerter" data-fit="0.42">{woerter(f["titel"])}</div>')
    if f.get("unter"):
        teile.append(f'<div class="unter anim-ein" data-fit="0.6">{esc(f["unter"])}</div>')
    box = f'<div class="box {f.get("position", "mitte")}" data-box="titel">{"".join(teile)}</div>'
    return thema, hg + f'<div class="rahmen">{kopf(f, d)}{box}{fuss(f, d, f.get("wortmarke", False))}</div>'


def l_text(f, d, fmt, base):
    hg, thema = hintergrund(f, base, "hell")
    teile = []
    if f.get("headline"):
        teile.append(f'<div class="hl disp anim-woerter" data-fit="0.55">{woerter(f["headline"])}</div>')
    teile.append(absaetze(f))
    box = f'<div class="box {f.get("position", "mitte")}" data-box="text">{"".join(teile)}</div>'
    return thema, hg + f'<div class="rahmen">{kopf(f, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


def l_karte(f, d, fmt, base, label_std=None, symbol_std=None):
    """Karte mit Foto oben (wie die DM-Karten von «Beide wahr»). Auch für die Auflösung eines Quiz."""
    w, h = FORMATE[fmt][:2]
    thema = f.get("thema", "hell")
    foto, oben = "", None
    src = bild(base, f.get("bild"))
    if src:
        bh = f.get("bild_hoehe", 440 if h >= 1350 else 360)
        foto = (f'<div class="kbild" style="height:{bh}px"><img class="anim-zoom" src="{src}" '
                f'style="object-position:{f.get("bild_pos", "50% 50%")}"></div><div class="kfade" style="top:{bh - 149}px"></div>')
        oben = bh - 24
    g = dict(f)
    if label_std:
        g.setdefault("label", label_std)
    teile = []
    if f.get("ergebnis"):
        e = f["ergebnis"]
        teile.append(f'<div class="ergebnis anim-pop"><span class="key">{esc(e.get("key", ""))}</span>'
                     f'{esc(e.get("text", ""))}</div>')
    if f.get("headline"):
        teile.append(f'<div class="hl disp anim-woerter" data-fit="0.62">{woerter(f["headline"])}</div>')
    teile.append(absaetze(f))
    stil = f' style="padding-top:{oben}px"' if oben else ""
    box = f'<div class="box" data-box="karte">{"".join(teile)}</div>'
    return thema, foto + f'<div class="rahmen"{stil}>{kopf(g, d, symbol_std)}{box}{fuss(f, d, True)}</div>'


def l_aufloesung(f, d, fmt, base):
    return l_karte(f, d, fmt, base, label_std="Auflösung", symbol_std="haken")


def l_frage(f, d, fmt, base):
    hg, thema = hintergrund(f, base, "hell")
    teile = [absaetze(f, "sachverhalt", fit="0.6")]
    if f.get("frage"):
        teile.append(f'<div class="hl disp anim-woerter" data-fit="0.55">{woerter(f["frage"])}</div>')
    if f.get("optionen"):
        teile.append(optionen(f["optionen"], d, f.get("richtig")))
    if f.get("aufruf"):  # gut sichtbare Handlungsaufforderung, z. B. in der Story «Antworte mit A oder B»
        teile.append(f'<div class="cta-nach anim-ein" data-fit="0.6">{esc(f["aufruf"])}</div>')
    box = f'<div class="box {f.get("position", "mitte")}" data-box="frage">{"".join(teile)}</div>'
    return thema, hg + f'<div class="rahmen">{kopf(f, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


def l_zahl(f, d, fmt, base):
    hg, thema = hintergrund(f, base, "dunkel")
    zf = d.get("zahlformat", {})
    tsd, dzl = zf.get("tausender", "’"), zf.get("dezimal", ",")
    z = f.get("zahl", "")
    if isinstance(z, (int, float)):
        dez = int(f.get("dezimalen", 0))
        attr = (f' data-wert="{z}" data-dez="{dez}" data-tsd="{esc(tsd)}" data-dzl="{esc(dzl)}"')
        anzeige = fmt_zahl(z, dez, tsd, dzl)
        cls = "zahl disp anim-zaehlen"
    else:
        attr, anzeige, cls = "", esc(z), "zahl disp anim-ein"
    teile = []
    if f.get("headline"):
        teile.append(f'<div class="unter anim-ein" data-fit="0.6">{esc(f["headline"])}</div>')
    teile.append(f'<div><span class="{cls}" data-fit="0.4"{attr}>{anzeige}</span></div>')
    if f.get("einheit"):
        teile.append(f'<div class="einheit anim-ein" data-fit="0.6">{esc(f["einheit"])}</div>')
    teile.append(absaetze(f))
    if f.get("vergleich"):
        teile.append('<div class="vgl anim-folge">' + "".join(
            f'<div><div class="vl">{esc(v.get("label", ""))}</div><div class="vw">{esc(v.get("wert", ""))}</div></div>'
            for v in f["vergleich"]) + "</div>")
    box = f'<div class="box {f.get("position", "mitte")}" data-box="zahl">{"".join(teile)}</div>'
    return thema, hg + f'<div class="rahmen">{kopf(f, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


def l_liste(f, d, fmt, base):
    thema = f.get("thema", "hell")
    teile = []
    if f.get("headline"):
        teile.append(f'<div class="hl disp anim-woerter" data-fit="0.55">{woerter(f["headline"])}</div>')
    zeilen = []
    for i, e in enumerate(f.get("eintraege", []), 1):
        einheit = f'<small>{esc(e["einheit"])}</small>' if e.get("einheit") else ""
        zeilen.append(f'<div class="li"><div class="rang">{esc(e.get("rang", i))}</div>'
                      f'<div class="lname" data-fit="0.6">{esc(e.get("name", ""))}</div>'
                      f'<div class="lwert">{esc(e.get("wert", ""))}{einheit}</div></div>')
    teile.append(f'<div class="liste anim-folge">{"".join(zeilen)}</div>')
    box = f'<div class="box {f.get("position", "mitte")}" data-box="liste">{"".join(teile)}</div>'
    return thema, f'<div class="rahmen">{kopf(f, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


def l_vergleich(f, d, fmt, base):
    """Zwei Hälften (waagrecht = oben/unten, senkrecht = links/rechts), z. B. gut/schlecht oder damals/heute."""
    w, h, so, sr, su, sl = FORMATE[fmt]
    waag = f.get("richtung", "waagrecht") == "waagrecht"
    teile = f.get("teile", [])[:2]
    html_teile = []
    for i, t in enumerate(teile):
        th = t.get("thema", "hell" if i == 0 else "dunkel")
        if waag:
            pos = f"left:0;right:0;top:{0 if i == 0 else h // 2}px;height:{h // 2}px"
            pad = (f"left:{sl}px;right:{sr}px;top:{so if i == 0 else 60}px;"
                   f"bottom:{60 if i == 0 else su}px")
        else:
            pos = f"top:0;bottom:0;left:{0 if i == 0 else w // 2}px;width:{w // 2}px"
            pad = f"left:{sl if i == 0 else 50}px;right:{50 if i == 0 else sr}px;top:{so}px;bottom:{su}px"
        foto = ""
        src = bild(base, t.get("bild"))
        if src:
            foto = (f'<img class="anim-zoom" src="{src}" style="position:absolute;inset:0;'
                    f'object-position:{t.get("bild_pos", "50% 50%")}"><div class="schleier"></div>')
        k = kopf(t, d)
        hl = f'<div class="hl disp anim-woerter" data-fit="0.5">{woerter(t.get("headline", ""))}</div>' if t.get("headline") else ""
        txt = absaetze(t)
        html_teile.append(f'<div class="half {th}" style="{pos}">{foto}<div class="hinhalt" style="{pad}" '
                          f'data-box="teil{i}">{k}{hl}{txt}</div></div>')
    mitte = ""
    if f.get("mitte"):  # kurzer Text auf der Trennlinie, z. B. «oder» oder «?»
        mitte = (f'<div class="trenn" style="top:{h // 2 - 40}px;height:80px">'
                 f'<span class="anim-pop">{esc(f["mitte"])}</span></div>')
    return f.get("thema", "dunkel"), "".join(html_teile) + mitte


def l_aufruf(f, d, fmt, base):
    """Schluss-Szene: Frage, Stichwort-Sprechblase (wird im Reel getippt), Hinweis, Weiterschick-Zeile."""
    thema = f.get("thema", "dunkel")
    wort = f.get("stichwort") or d.get("stichwort", "INFO")
    teile = []
    if f.get("frage"):
        teile.append(f'<div class="cta-frage disp anim-woerter" data-fit="0.5">{woerter(f["frage"])}</div>')
    if f.get("vor"):
        teile.append(f'<div class="cta-vor disp anim-ein" data-fit="0.55">{esc(f["vor"])}</div>')
    buchst = "".join(f'<span class="b">{esc(ch)}</span>' for ch in wort)
    teile.append(f'<div class="blase-wrap"><div class="blase anim-pop anim-tippen" data-fit="0.45">{buchst}'
                 f'<span class="cursor"></span></div></div>')
    if f.get("nach"):
        teile.append(f'<div class="cta-nach anim-ein" data-fit="0.6">{esc(f["nach"])}</div>')
    if f.get("teilen"):
        teile.append(f'<div class="cta-teilen anim-ein" data-fit="0.6">{esc(f["teilen"])}</div>')
    if f.get("statistik"):
        teile.append(f'<div class="cta-teilen anim-ein" data-fit="0.6">{esc(f["statistik"])}</div>')
    box = f'<div class="box mitte zentriert" data-box="aufruf">{"".join(teile)}</div>'
    handle = f'<div class="handle">{esc(d.get("handle", ""))}</div>' if f.get("handle", True) and d.get("handle") else ""
    return thema, f'<div class="rahmen">{box}{handle}</div>'


def l_profil(f, d, fmt, base):
    """Profilbild (quadratisch; Instagram schneidet einen Kreis aus -> Inhalt mittig halten)."""
    thema = f.get("thema", "dunkel")
    zeilen = f.get("zeilen") or [d.get("wortmarke", "")]
    s = symbol(f["symbol"], d, 180) if f.get("symbol") else ""
    pz = "".join(f'<div class="pz">{esc(z)}</div>' for z in zeilen)
    return thema, f'<div class="prof">{s}<div style="max-width:760px">{pz}</div></div>'


LAYOUTS = {"titel": l_titel, "text": l_text, "karte": l_karte, "aufloesung": l_aufloesung, "frage": l_frage,
           "zahl": l_zahl, "liste": l_liste, "vergleich": l_vergleich, "aufruf": l_aufruf, "profil": l_profil}


# ================================================================== Städteliga: eigene Layouts (duell, runde, endstand, tabelle)
_css_basis = css


def css(d, fmt):  # noqa: F811  (erweitert die Basis-CSS um die Liga-Klassen)
    m = SKALA.get(fmt, 1.0)

    def px(n):
        return round(n * m)
    f = d["farben"]
    r = d.get("radius", 32)
    ti = d.get("schrift", {}).get("titel", "Inter Display")
    return _css_basis(d, fmt) + f"""
.sl-heim{{--team:{f.get('heim', '#2F6FED')};--teamt:{f.get('heim_text', '#ffffff')}}}
.sl-gast{{--team:{f.get('gast', '#E4572E')};--teamt:{f.get('gast_text', '#ffffff')}}}
.sl-half{{position:absolute;left:0;right:0;overflow:hidden}}
.sl-half img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.sl-tint{{position:absolute;inset:0;background:var(--team);opacity:{f.get('tint', .55)}}}
.sl-tint2{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.05),rgba(0,0,0,.45))}}
.sl-stadt{{position:absolute;left:{px(70)}px;right:{px(110)}px;display:flex;flex-direction:column;gap:{px(10)}px;color:#fff}}
.sl-name{{font-family:'{ti}';font-weight:800;font-size:{px(130)}px;line-height:.95;letter-spacing:-.035em;
  text-shadow:0 4px 30px rgba(0,0,0,.35)}}
.sl-land{{align-self:flex-start;font-weight:800;font-size:{px(30)}px;letter-spacing:.14em;background:#fff;color:#111;
  border-radius:{px(10)}px;padding:{px(6)}px {px(16)}px}}
.sl-mitte{{position:absolute;left:0;right:0;display:flex;justify-content:center;z-index:4}}
.sl-mitte span{{font-family:'{ti}';font-weight:800;font-size:{px(54)}px;background:var(--ak);color:var(--akt);
  border-radius:999px;padding:{px(12)}px {px(44)}px;box-shadow:0 8px 30px rgba(0,0,0,.3)}}
.sl-oben{{position:absolute;left:{px(70)}px;right:{px(110)}px;z-index:5;display:flex;flex-direction:column;gap:{px(10)}px}}
.sl-tag{{align-self:flex-start;font-weight:800;font-size:{px(28)}px;letter-spacing:.16em;text-transform:uppercase;
  background:var(--ak);color:var(--akt);border-radius:{px(8)}px;padding:{px(8)}px {px(18)}px}}
.sl-thema{{display:block;font-family:'{ti}';font-weight:800;font-size:{px(76)}px;line-height:1.05;letter-spacing:-.02em;margin-top:{px(6)}px;color:#fff;text-shadow:0 2px 16px rgba(0,0,0,.5)}}
.sl-zeile{{position:relative;background:var(--fl);border-radius:{r}px;padding:{px(26)}px {px(32)}px;display:flex;
  flex-direction:column;gap:{px(14)}px;border:{px(5)}px solid transparent}}
.sl-zeile.sieg{{border-color:var(--team);background:color-mix(in srgb,var(--team) 16%,var(--fl))}}
.sl-zeile.nieder{{opacity:.62}}
.sl-zk{{display:flex;align-items:baseline;justify-content:space-between;gap:{px(20)}px}}
.sl-zn{{white-space:nowrap;font-family:'{ti}';font-weight:800;font-size:{px(50)}px;letter-spacing:-.02em;display:flex;align-items:center;gap:{px(16)}px}}
.sl-punkt{{width:{px(26)}px;height:{px(26)}px;border-radius:50%;background:var(--team);flex:none}}
.sl-zw{{font-family:'{ti}';font-weight:800;font-size:{px(80)}px;letter-spacing:-.04em;line-height:1;
  font-variant-numeric:tabular-nums;white-space:nowrap}}
.sl-zw small{{font-family:inherit;font-size:.36em;font-weight:700;letter-spacing:0;color:var(--ged);margin-left:.25em}}
.sl-balken{{height:{px(22)}px;border-radius:999px;background:var(--li);overflow:hidden}}
.sl-balken i{{display:block;height:100%;border-radius:999px;background:var(--team)}}
.sl-sieg{{position:absolute;right:{px(26)}px;top:-{px(22)}px;font-weight:800;font-size:{px(26)}px;letter-spacing:.1em;
  text-transform:uppercase;background:var(--team);color:var(--teamt);border-radius:999px;padding:{px(6)}px {px(18)}px}}
.sl-tipp span{{display:inline-block;font-family:'{ti}';font-weight:800;font-size:{px(44)}px;background:var(--ak);color:var(--akt);
  padding:{px(10)}px {px(30)}px;border-radius:999px}}
.sl-stand{{font-weight:700;font-size:{px(32)}px;color:var(--ged);letter-spacing:.04em}}
.sl-score{{display:flex;align-items:center;justify-content:center;gap:{px(30)}px}}
.sl-score .z{{font-family:'{ti}';font-weight:800;font-size:{px(260)}px;line-height:.9;letter-spacing:-.05em;
  font-variant-numeric:tabular-nums}}
.sl-score .dp{{font-family:'{ti}';font-weight:800;font-size:{px(160)}px;color:var(--ged)}}
.sl-teams{{display:flex;justify-content:space-between;gap:{px(30)}px}}
.sl-teams div{{flex:1;text-align:center;font-family:'{ti}';font-weight:800;font-size:{px(50)}px;letter-spacing:-.02em}}
.sl-teams .sl-heim{{color:var(--team)}} .sl-teams .sl-gast{{color:var(--team)}}
.sl-tab{{display:flex;flex-direction:column;gap:{px(3)}px}}
.sl-tr{{display:grid;grid-template-columns:{px(56)}px 1fr {px(70)}px {px(80)}px {px(90)}px;align-items:center;
  gap:{px(12)}px;padding:{px(5)}px {px(16)}px;border-radius:{px(10)}px;font-size:{px(27)}px;font-weight:600}}
.sl-tr:nth-child(even){{background:var(--fl)}}
.sl-tr.kopfz{{font-size:{px(22)}px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--ged);background:none}}
.sl-tr.hervor{{background:var(--ak);color:var(--akt)}}
.sl-tr .r{{font-family:'{ti}';font-weight:800}} .sl-tr .n{{text-align:right;font-variant-numeric:tabular-nums}}
.sl-tr .p{{text-align:right;font-family:'{ti}';font-weight:800}}
"""


def _zahl_html(w, d, dez=0):
    zf = d.get("zahlformat", {})
    tsd, dzl = zf.get("tausender", "’"), zf.get("dezimal", ",")
    if isinstance(w, (int, float)):
        return (f'<span class="anim-zaehlen" data-wert="{w}" data-dez="{dez}" data-tsd="{esc(tsd)}" '
                f'data-dzl="{esc(dzl)}">{fmt_zahl(w, dez, tsd, dzl)}</span>')
    return esc(w)


def l_duell(f, d, fmt, base):
    """Spiel-Einstieg: zwei Stadtfotos (oben Heim, unten Gast) in Teamfarben, «gegen» in der Mitte."""
    w, h, so, sr, su, sl = FORMATE[fmt]
    halb = h // 2
    teile = []
    for i, key in enumerate(("heim", "gast")):
        t = f.get(key, {})
        src = bild(base, t.get("bild"))
        img = f'<img class="anim-zoom" src="{src}" style="object-position:{t.get("bild_pos", "50% 50%")}">' if src else ""
        top = 0 if i == 0 else halb
        # Namen so platzieren, dass sie ausserhalb der Schutzzonen liegen
        if i == 0:
            pos = f"bottom:{70}px"
        else:
            pos = f"top:{90}px"
        land = f'<span class="sl-land">{esc(t.get("land", ""))}</span>' if t.get("land") else ""
        teile.append(f'<div class="sl-half sl-{key}" style="top:{top}px;height:{halb}px">{img}<div class="sl-tint"></div>'
                     f'<div class="sl-tint2"></div><div class="sl-stadt" data-box="stadt-{key}" data-nur-breite style="{pos}">{land}'
                     f'<div class="sl-name" data-fit="0.5">{esc(t.get("name", ""))}</div></div></div>')
    oben = ""
    if f.get("label") or f.get("thema_label"):
        tag = f'<span class="sl-tag">{esc(f["label"])}</span>' if f.get("label") else ""
        th_txt = esc(f.get("thema_label", ""))
        if f.get("thema_hervor"):  # Schlüsselwort des Mottos in Senf hervorheben (Entscheid Timo 05.12.2026)
            hv = esc(f["thema_hervor"])
            th_txt = th_txt.replace(hv, f'<span class="sl-hv">{hv}</span>', 1)
        th = f'<span class="sl-thema">{th_txt}</span>' if f.get("thema_label") else ""
        oben = f'<div class="sl-oben" style="top:{so}px">{tag}{th}</div>'
    mitte = f'<div class="sl-mitte" style="top:{halb - 48}px"><span>{esc(f.get("mitte", "gegen"))}</span></div>'
    return "dunkel", "".join(teile) + oben + mitte


def l_runde(f, d, fmt, base):
    """Eine Runde: Frage, zwei Werte mit Balken, Sieger markiert."""
    thema = f.get("thema", "hell")
    heim, gast = f.get("heim", {}), f.get("gast", {})
    verdeckt = bool(f.get("verdeckt"))
    sieger = None if verdeckt else f.get("sieger")
    werte = [x.get("wert") for x in (heim, gast)]
    mx = max([v for v in werte if isinstance(v, (int, float))] or [1]) or 1
    dez = int(f.get("dezimalen", 0))
    zeilen = []
    for key, t in (("heim", heim), ("gast", gast)):
        v = t.get("wert")
        breite = 0 if verdeckt else (round(100 * v / mx) if isinstance(v, (int, float)) else 0)
        cls = "sieg" if sieger == key else ("nieder" if sieger in ("heim", "gast") else "")
        marke = f'<span class="sl-sieg">{esc(f.get("sieg_text", "Punkt"))}</span>' if sieger == key else ""
        einh = f'<small>{esc(f.get("einheit", ""))}</small>' if f.get("einheit") else ""
        zeilen.append(f'<div class="sl-zeile sl-{key} {cls}">{marke}<div class="sl-zk"><div class="sl-zn">'
                      f'<span class="sl-punkt"></span>{esc(t.get("name", ""))}</div>'
                      f'<div class="sl-zw">{"?" if verdeckt else _zahl_html(v, d, dez)}{"" if verdeckt else einh}</div></div>'
                      f'<div class="sl-balken"><i style="width:{breite}%"></i></div></div>')
    teile = []
    if f.get("headline"):
        teile.append(f'<div class="hl disp anim-woerter" data-fit="0.55">{woerter(f["headline"])}</div>')
    teile.append(f'<div class="anim-folge" style="display:flex;flex-direction:column;gap:{round(34 * SKALA.get(fmt, 1))}px">'
                 + "".join(zeilen) + "</div>")
    if verdeckt:
        teile.append(f'<div class="sl-tipp anim-pop"><span>{esc(f.get("tipp_text", "Dein Tipp?"))}</span></div>')
    elif f.get("stand"):
        teile.append(f'<div class="sl-stand anim-ein">{esc(f["stand"])}</div>')
    box = f'<div class="box {f.get("position", "mitte")}" data-box="runde">{"".join(teile)}</div>'
    return thema, f'<div class="rahmen">{kopf(f, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


def l_endstand(f, d, fmt, base):
    thema = f.get("thema", "dunkel")
    heim, gast = f.get("heim", {}), f.get("gast", {})
    teile = [f'<div class="sl-teams anim-ein"><div class="sl-heim">{esc(heim.get("name", ""))}</div>'
             f'<div class="sl-gast">{esc(gast.get("name", ""))}</div></div>',
             f'<div class="sl-score anim-pop"><span class="z">{esc(heim.get("punkte", 0))}</span><span class="dp">:</span>'
             f'<span class="z">{esc(gast.get("punkte", 0))}</span></div>']
    if f.get("headline"):
        teile.append(f'<div class="hl disp anim-woerter zentriert" style="text-align:center" data-fit="0.55">'
                     f'{woerter(f["headline"])}</div>')
    if f.get("unter"):
        teile.append(f'<div class="unter anim-ein" style="text-align:center;color:var(--ged)" data-fit="0.6">'
                     f'{esc(f["unter"])}</div>')
    box = f'<div class="box mitte" data-box="endstand">{"".join(teile)}</div>'
    return thema, f'<div class="rahmen">{kopf(f, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


def l_tabelle(f, d, fmt, base):
    thema = f.get("thema", "hell")
    zeilen = ['<div class="sl-tr kopfz"><span>#</span><span>Stadt</span><span class="n">Sp.</span>'
              '<span class="n">Diff.</span><span class="n">Pkt.</span></div>']
    for z in f.get("zeilen", []):
        cls = " hervor" if z.get("hervor") else ""
        land = f' <span style="opacity:.6;font-size:.7em">{esc(z.get("land", ""))}</span>' if z.get("land") else ""
        zeilen.append(f'<div class="sl-tr{cls}"><span class="r">{esc(z.get("rang", ""))}</span>'
                      f'<span>{esc(z.get("name", ""))}{land}</span><span class="n">{esc(z.get("sp", 0))}</span>'
                      f'<span class="n">{esc(z.get("diff", ""))}</span><span class="p">{esc(z.get("pkt", 0))}</span></div>')
    teile = []
    if f.get("headline"):
        teile.append(f'<div class="hl disp anim-woerter" data-fit="0.55">{woerter(f["headline"])}</div>')
    teile.append(f'<div class="sl-tab anim-folge" data-fit="0.6">{"".join(zeilen)}</div>')
    box = f'<div class="box oben" data-box="tabelle">{"".join(teile)}</div>'
    return thema, f'<div class="rahmen">{kopf(f, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


LAYOUTS.update({"duell": l_duell, "runde": l_runde, "endstand": l_endstand, "tabelle": l_tabelle})


def folie_html(f, d, fmt, base):
    lay = f.get("layout", "text")
    if lay not in LAYOUTS:
        raise ValueError(f"Unbekanntes Layout «{lay}». Vorhanden: {', '.join(LAYOUTS)}")
    thema, inner = LAYOUTS[lay](f, d, fmt, pathlib.Path(base))
    return f'<div class="folie {thema} lay-{lay}">{inner}</div>'


def seite(f, d, fmt, base):
    """Vollständiges HTML-Dokument für ein Bild (Karte, Story, Karussell-Folie, Profilbild)."""
    return (f'<!doctype html><html lang="{d.get("sprache", "de-CH")}"><head><meta charset="utf-8">'
            f'<style>{css(d, fmt)}</style></head><body>{folie_html(f, d, fmt, base)}</body></html>')


# ------------------------------------------------------------------ Reel: Szenen + Zeitachse
REEL_JS = r"""
const SZ = __SZENEN__;
const clamp = x => Math.max(0, Math.min(1, x));
const ease = x => 1 - Math.pow(1 - clamp(x), 3);
const pop = x => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const fmtZ = (v, dez, tsd, dzl) => { const s = v.toFixed(dez).split('.');
  s[0] = s[0].replace(/\B(?=(\d{3})+(?!\d))/g, tsd); return s.length > 1 ? s[0] + dzl + s[1] : s[0]; };
const L = [...document.querySelectorAll('.szene')];
let PLAN = [];
window.vorbereiten = function () {
  PLAN = L.map((el, i) => {
    const sel = '.anim-woerter,.anim-ein,.anim-folge,.anim-pop,.anim-zaehlen';
    const els = [...el.querySelectorAll(sel)];
    let cur = 0.2; const items = [];
    for (const e of els) {
      const c = e.classList; let dur = 0.4;
      if (c.contains('anim-woerter')) dur = 0.3 + 0.1 * e.querySelectorAll('.w').length;
      else if (c.contains('anim-folge')) dur = 0.25 + 0.33 * e.children.length;
      else if (c.contains('anim-zaehlen')) dur = 1.1;
      if (c.contains('anim-tippen')) dur = 0.45 + 0.14 * e.querySelectorAll('.b').length;
      items.push({e, start: cur, dur}); cur += dur * 0.72;
    }
    const platz = Math.max(0.6, SZ[i].dauer - 0.8);
    const k = cur > platz ? platz / cur : 1;
    items.forEach(it => { it.start *= k; it.dur = Math.max(0.25, it.dur * k); });
    return {items, zoom: [...el.querySelectorAll('.anim-zoom')]};
  });
};
function zeige(e, a, dy) { e.style.opacity = a; if (dy) e.style.transform = 'translateY(' + (dy * (1 - a)) + 'px)'; }
function animiere(e, lt, dur, fest) {
  const c = e.classList;
  if (c.contains('anim-woerter')) {
    const ws = e.querySelectorAll('.w'); const schritt = Math.min(0.1, (dur - 0.25) / Math.max(1, ws.length));
    ws.forEach((w, k) => { w.style.opacity = fest ? 1 : ease((lt - k * schritt) / 0.25); });
    zeige(e, 1, 0); e.style.transform = fest ? '' : 'translateY(' + (14 * (1 - ease(lt / 0.5))) + 'px)';
  }
  if (c.contains('anim-ein')) zeige(e, fest ? 1 : ease(lt / 0.35), 18);
  if (c.contains('anim-folge')) [...e.children].forEach((ch, k) => zeige(ch, fest ? 1 : ease((lt - k * 0.33) / 0.3), 20));
  if (c.contains('anim-pop')) { const a = fest ? 1 : pop(lt / 0.45); e.style.transform = 'scale(' + Math.max(0.01, a) + ')';
    e.style.opacity = fest ? 1 : clamp(lt / 0.1); }
  if (c.contains('anim-tippen')) {
    const bs = e.querySelectorAll('.b');
    bs.forEach((b, k) => { b.style.opacity = (fest || lt >= 0.35 + k * 0.14) ? 1 : 0; });
    const cu = e.querySelector('.cursor');
    const fertig = 0.35 + bs.length * 0.14;
    if (cu) cu.style.opacity = (!fest && lt < fertig + 0.5 && Math.floor(lt * 2.6) % 2 === 0) ? 1 : 0;
    if (!fest && lt > fertig + 0.3) e.style.transform = 'scale(' + (1 + 0.03 * Math.sin((lt - fertig) * Math.PI * 2 / 1.1)) + ')';
  }
  if (c.contains('anim-zaehlen')) {
    const v = parseFloat(e.dataset.wert), dez = parseInt(e.dataset.dez || '0');
    e.textContent = fmtZ(v * (fest ? 1 : ease(lt / Math.max(0.3, dur))), dez, e.dataset.tsd, e.dataset.dzl);
  }
}
window.render = function (t) {
  if (!PLAN.length) window.vorbereiten();
  L.forEach((el, i) => {
    const s = SZ[i]; let op;
    if (s.schleife) op = ease((t - s.t0) / s.dauer);
    else if (i === 0) op = t < s.t0 + s.dauer + 0.4 ? 1 : 0;
    else op = (t >= s.t0 && t < s.t0 + s.dauer + 0.4) ? ease((t - s.t0) / 0.3) : 0;
    el.style.opacity = op; el.style.visibility = op > 0 ? 'visible' : 'hidden';
    if (op <= 0) return;
    const tau = t - s.t0, P = PLAN[i];
    const z = s.schleife ? 1.04 : 1.04 + 0.08 * clamp(tau / s.dauer);
    P.zoom.forEach(e => { e.style.transform = 'scale(' + z + ')'; });
    P.items.forEach(({e, start, dur}) => animiere(e, tau - start, dur, s.fest));
  });
};
"""


def reel_seite(reel, d, base):
    """Baut aus reel["szenen"] (je {"folie": {...}, "dauer": s}) eine HTML-Animation.
    Szene 1 ist ab dem ersten Bild vollständig sichtbar (Skip-Rate!). Mit "schleife": true
    blendet am Ende Szene 1 wieder ein, damit das Reel nahtlos von vorne beginnt."""
    base = pathlib.Path(base)
    szenen = reel["szenen"]
    schichten, meta, t = [], [], 0.0
    for i, s in enumerate(szenen):
        dauer = float(s.get("dauer", 3.0))
        schichten.append(f'<div class="szene" style="position:absolute;inset:0;z-index:{i + 1}">'
                         f'{folie_html(s["folie"], d, "reel", base)}</div>')
        meta.append({"t0": round(t, 3), "dauer": dauer, "fest": i == 0 and not reel.get("start_animiert")})
        t += dauer
    if reel.get("schleife", True) and szenen:
        schichten.append(f'<div class="szene" style="position:absolute;inset:0;z-index:{len(szenen) + 1}">'
                         f'{folie_html(szenen[0]["folie"], d, "reel", base)}</div>')
        meta.append({"t0": round(t - 0.5, 3), "dauer": 0.5, "fest": True, "schleife": True})
    js = REEL_JS.replace("__SZENEN__", json.dumps(meta))
    doc = (f'<!doctype html><html lang="{d.get("sprache", "de-CH")}"><head><meta charset="utf-8">'
           f'<style>{css(d, "reel")}</style></head><body>{"".join(schichten)}<script>{js}</script></body></html>')
    return doc, t, meta


# ------------------------------------------------------------------ Städteliga v3 (04.12.2026): ruhige Zeitachse
# Elemente mit class="anim-t" haben eine feste Startzeit (data-s, Sekunden ab Szenenbeginn), Dauer (data-d) und
# Art (data-a): ein | pop | zaehlen | balken | klasse | rolle | fuellen. Ohne JS (PNG) gilt der Endzustand.
_S["frost"] = ('<g stroke="currentColor" stroke-width="7" stroke-linecap="round" fill="none">'
               + "".join(f'<g transform="rotate({a} 50 50)"><path d="M50 10 V90"/><path d="M38 20 L50 30 L62 20"/>'
                         f'<path d="M38 80 L50 70 L62 80"/></g>' for a in (0, 60, 120)) + '</g>')

REEL_JS = REEL_JS.replace(
    "return {items, zoom: [...el.querySelectorAll('.anim-zoom')]};",
    "el.querySelectorAll('.anim-t').forEach(e => items.push({e, start: parseFloat(e.dataset.s || '0'),"
    " dur: parseFloat(e.dataset.d || '0.5')}));\n    return {items, zoom: [...el.querySelectorAll('.anim-zoom')]};"
).replace(
    "function animiere(e, lt, dur, fest) {\n  const c = e.classList;",
    r"""function animiere(e, lt, dur, fest) {
  const c = e.classList;
  if (c.contains('anim-t')) {
    const a = e.dataset.a, x = fest ? 1 : ease(lt / dur);
    if (a === 'ein') zeige(e, x, 16);
    else if (a === 'pop') { const p = fest ? 1 : pop(lt / dur); e.style.transform = 'scale(' + Math.max(0.01, p) + ')';
      e.style.opacity = fest ? 1 : clamp(lt / 0.08); }
    else if (a === 'zaehlen') { const v = parseFloat(e.dataset.wert), dez = parseInt(e.dataset.dez || '0');
      e.textContent = fmtZ(v * x, dez, e.dataset.tsd, e.dataset.dzl); }
    else if (a === 'balken') e.style.width = (parseFloat(e.dataset.ziel) * x) + '%';
    else if (a === 'klasse') e.classList.toggle(e.dataset.k, fest || lt >= 0);
    else if (a === 'rolle') e.style.transform = 'translateY(' + (-50 * x) + '%)';
    else if (a === 'fuellen') e.style.width = (100 * x) + '%';
    return;
  }""")


def _t(art, s, d=0.5, **attr):
    """Gibt 'anim-t" data-… x="' zurück: schliesst das class-Attribut und öffnet ein Dummy-Attribut (data-x)."""
    extra = "".join(f' data-{k}="{esc(v)}"' for k, v in attr.items())
    return f'anim-t" data-a="{art}" data-s="{s}" data-d="{d}"{extra} data-x="'


def _ikon(name, d, gross, cls="sl-ikon"):
    return f'<span class="{cls}">{symbol(name, d, gross)}</span>'


def l_fragen(f, d, fmt, base):
    """Alle drei Fragen nacheinander, je mit Symbol; danach Pause (Zeit zum Tippen)."""
    thema = f.get("thema", "hell")
    s0, schritt = float(f.get("start", 0.7)), float(f.get("schritt", 1.2))
    teile = []
    if f.get("headline"):
        teile.append(f'<div class="hl disp {_t("ein", 0.15, 0.6)}" data-fit="0.55">{esc(f["headline"])}</div>')
    zeilen = []
    for k, q in enumerate(f.get("fragen", [])):
        zeilen.append(f'<div class="sl-frage {_t("ein", round(s0 + k * schritt, 2), 0.7)}">'
                      f'{_ikon(q.get("symbol", "frage"), d, 64)}<div class="sl-ftext"><span class="sl-fnr">Runde {k + 1}</span>'
                      f'<span class="sl-fq">{esc(q.get("frage", ""))}</span></div></div>')
    teile.append(f'<div class="sl-fragen">{"".join(zeilen)}</div>')
    if f.get("unter"):
        s = round(s0 + len(zeilen) * schritt + 0.2, 2)
        teile.append(f'<div class="unter {_t("ein", s, 0.8)}" style="color:var(--ged)" data-fit="0.6">{esc(f["unter"])}</div>')
    box = f'<div class="box mitte" data-box="fragen">{"".join(teile)}</div>'
    return thema, f'<div class="rahmen">{kopf(f, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


def _zwischenstand(f, d):
    """Anzeige-Kapsel: Namen, rollende Ziffern (alt -> neu) und drei Rundensegmente."""
    heim, gast = f.get("heim", {}), f.get("gast", {})
    vor, nach = f.get("stand_vorher", {"heim": 0, "gast": 0}), f.get("stand_nachher", {"heim": 0, "gast": 0})
    t = float(f.get("t_stand", 3.5))

    def ziffer(key):
        a, b = vor.get(key, 0), nach.get(key, 0)
        if a == b:
            return f'<span class="sl-roll"><span class="sl-rollin" style="transform:translateY(-50%)"><b>{b}</b><b>{b}</b></span></span>'
        return (f'<span class="sl-roll an"><span class="sl-rollin {_t("rolle", t, 0.55)}" '
                f'style="transform:translateY(-50%)"><b>{a}</b><b>{b}</b></span></span>')
    segs = []
    for k, w in enumerate(f.get("runden", [None, None, None])):
        nr = k + 1
        if w and nr == f.get("nr"):
            fill = f'<i class="sl-{w} {_t("fuellen", t, 0.55)}" style="width:100%"></i>'
        elif w:
            fill = f'<i class="sl-{w}" style="width:100%"></i>'
        else:
            fill = ""
        segs.append(f'<span class="sl-seg">{fill}</span>')
    return (f'<div class="sl-zs {_t("ein", 0.5, 0.5)}"><div class="sl-zsz">'
            f'<span class="sl-zsn sl-heim"><span class="sl-punkt"></span>{esc(heim.get("name", ""))}</span>'
            f'<span class="sl-zsd">{ziffer("heim")}<span class="dp">:</span>{ziffer("gast")}</span>'
            f'<span class="sl-zsn sl-gast r">{esc(gast.get("name", ""))}<span class="sl-punkt"></span></span></div>'
            f'<div class="sl-segs">{"".join(segs)}</div></div>')


def l_runde3(f, d, fmt, base):
    """Runde aufgelöst: Symbol, Frage, Werte zählen hoch, Balken wachsen, Punkt, Zwischenstand rollt."""
    thema = f.get("thema", "hell")
    heim, gast = f.get("heim", {}), f.get("gast", {})
    sieger = f.get("sieger")
    werte = [x.get("wert") for x in (heim, gast)]
    mx = max([abs(v) for v in werte if isinstance(v, (int, float))] or [1]) or 1
    dez = int(f.get("dezimalen", 0))
    zf = d.get("zahlformat", {})
    tsd, dzl = zf.get("tausender", "’"), zf.get("dezimal", ",")
    t_balken, d_balken = float(f.get("t_balken", 1.0)), float(f.get("d_balken", 1.5))
    t_zahl = float(f.get("t_zahl", 2.3))
    t_sieg = float(f.get("t_sieg", 3.0))
    zeilen = []
    for k, (key, tm) in enumerate((("heim", heim), ("gast", gast))):
        v = tm.get("wert")
        breite = round(100 * abs(v) / mx) if isinstance(v, (int, float)) else 0
        rolle = "sieg" if sieger == key else ("nieder" if sieger in ("heim", "gast") else "")
        kl = f'{_t("klasse", t_sieg, 0.3, k=rolle)}' if rolle else ""
        marke = (f'<span class="sl-sieg {_t("pop", t_sieg, 0.45)}">{esc(f.get("sieg_text", "Punkt"))}</span>'
                 if sieger == key else "")
        einh = f'<small>{esc(f.get("einheit", ""))}</small>' if f.get("einheit") else ""
        zahl = fmt_zahl(v, dez, tsd, dzl).replace("-", "\u2212") if isinstance(v, (int, float)) else esc(v)
        zahl = f'<span class="sl-zwin {_t("ein", t_zahl, 0.6)}" style="display:inline-block">{zahl}{einh}</span>'
        einh = ""
        zeilen.append(f'<div class="{_t("ein", 0.55 + 0.2 * k, 0.45)}"><div class="sl-zeile sl-{key} {rolle} {kl}">'
                      f'{marke}<div class="sl-zk"><div class="sl-zn"><span class="sl-punkt"></span>{esc(tm.get("name", ""))}</div>'
                      f'<div class="sl-zw">{zahl}{einh}</div></div>'
                      f'<div class="sl-balken"><i class="{_t("balken", t_balken, d_balken, ziel=breite)}" style="width:{breite}%"></i></div></div></div>')
    teile = [f'<div class="sl-rkopf">{_ikon(f.get("symbol", "frage"), d, 76, "sl-ikon gross " + _t("pop", 0.0, 0.5))}'
             f'<span class="sl-rnr {_t("ein", 0.1, 0.4)}">{esc(f.get("label", ""))}</span></div>']
    if f.get("headline"):
        teile.append(f'<div class="hl disp {_t("ein", 0.15, 0.45)}" data-fit="0.55">{esc(f["headline"])}</div>')
    teile.append(f'<div style="display:flex;flex-direction:column;gap:{round(34 * SKALA.get(fmt, 1))}px">' + "".join(zeilen) + "</div>")
    teile.append(_zwischenstand(f, d))
    box = f'<div class="box mitte" data-box="runde">{"".join(teile)}</div>'
    g = dict(f); g.pop("symbol", None); g.pop("label", None)
    return thema, f'<div class="rahmen">{kopf(g, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


_css_v2 = css


def css(d, fmt):  # noqa: F811
    m = SKALA.get(fmt, 1.0)

    def px(n):
        return round(n * m)
    ti = d.get("schrift", {}).get("titel", "Inter Display")
    return _css_v2(d, fmt) + f"""
.sl-ikon{{display:inline-flex;align-items:center;justify-content:center;flex:none;width:{px(104)}px;height:{px(104)}px;
  border-radius:50%;background:var(--ak);color:var(--akt)}}
.sl-ikon.gross{{width:{px(124)}px;height:{px(124)}px}}
.sl-fragen{{display:flex;flex-direction:column;gap:{px(30)}px}}
.sl-frage{{display:flex;align-items:center;gap:{px(30)}px;background:var(--fl);border-radius:{px(26)}px;padding:{px(24)}px {px(30)}px}}
.sl-ftext{{display:flex;flex-direction:column;gap:{px(4)}px}}
.sl-fnr{{font-weight:800;font-size:{px(24)}px;letter-spacing:.14em;text-transform:uppercase;color:var(--ged)}}
.sl-fq{{font-family:'{ti}';font-weight:800;font-size:{px(50)}px;letter-spacing:-.02em;line-height:1.08}}
.sl-rkopf{{display:flex;align-items:center;gap:{px(24)}px}}
.sl-rnr{{font-weight:800;font-size:{px(28)}px;letter-spacing:.16em;text-transform:uppercase;color:var(--ged)}}
.sl-zs{{background:{d['farben']['dunkel']};color:#fff;border-radius:{px(26)}px;padding:{px(22)}px {px(30)}px {px(24)}px;
  display:flex;flex-direction:column;gap:{px(16)}px}}
.sl-zsz{{display:flex;align-items:center;justify-content:space-between;gap:{px(16)}px}}
.sl-zsn{{flex:1;display:flex;align-items:center;gap:{px(12)}px;font-weight:700;font-size:{px(32)}px;white-space:nowrap}}
.sl-zsn.r{{justify-content:flex-end}}
.sl-zsn .sl-punkt{{width:{px(20)}px;height:{px(20)}px}}
.sl-zsd{{display:flex;align-items:center;gap:{px(10)}px;font-family:'{ti}';font-weight:800;font-size:{px(64)}px;
  font-variant-numeric:tabular-nums;line-height:1}}
.sl-zsd .dp{{color:#ffffff80}}
.sl-roll{{display:inline-block;height:1em;overflow:hidden;line-height:1}}
.sl-rollin{{display:flex;flex-direction:column}} .sl-rollin b{{display:block;height:1em;font-weight:800}}
.sl-roll.an .sl-rollin b:last-child{{color:{d['farben']['akzent']}}}
.sl-segs{{display:grid;grid-template-columns:repeat(3,1fr);gap:{px(10)}px}}
.sl-seg{{height:{px(12)}px;border-radius:999px;background:#ffffff26;overflow:hidden}}
.sl-seg i{{display:block;height:100%;background:var(--team);border-radius:999px}}
.sl-hinweis{{font-size:{px(26)}px;color:var(--ged)}}
"""


LAYOUTS.update({"fragen": l_fragen, "runde": l_runde3})


def l_tipp(f, d, fmt, base):
    """Aufruf zum Tipp: nächstes Spiel, zwei Stadt-Pillen in Heim-/Gastfarbe, Hinweis «nur die Stadt kommentieren»."""
    thema = f.get("thema", "dunkel")
    heim, gast = f.get("heim", {}), f.get("gast", {})
    teile = [f'<div class="sl-tlabel {_t("ein", 0.1, 0.5)}">{esc(f.get("label", "Morgen"))}</div>',
             f'<div class="sl-tfrage disp {_t("ein", 0.3, 0.6)}">{esc(f.get("frage", "Wer gewinnt?"))}</div>',
             f'<div class="sl-tpillen"><span class="sl-tp sl-heim {_t("pop", 0.9, 0.5)}">{esc(heim.get("name", ""))}</span>'
             f'<span class="sl-toder {_t("ein", 1.2, 0.4)}">oder</span>'
             f'<span class="sl-tp sl-gast {_t("pop", 1.4, 0.5)}">{esc(gast.get("name", ""))}</span></div>',
             f'<div class="sl-thin {_t("ein", 2.1, 0.6)}">'
             f'<span>{esc(f.get("aufruf", "Schreib einfach den Namen der Stadt in die Kommentare."))}</span></div>']
    if f.get("teilen"):
        teile.append(f'<div class="sl-tteilen {_t("ein", 2.8, 0.6)}">{esc(f["teilen"])}</div>')
    box = f'<div class="box mitte" data-box="tipp" style="align-items:center;text-align:center">{"".join(teile)}</div>'
    g = dict(f); g.pop("label", None)
    return thema, f'<div class="rahmen">{kopf(g, d)}{box}{fuss(f, d, f.get("wortmarke", True))}</div>'


_css_v3 = css


def css(d, fmt):  # noqa: F811
    m = SKALA.get(fmt, 1.0)

    def px(n):
        return round(n * m)
    ti = d.get("schrift", {}).get("titel", "Inter Display")
    return _css_v3(d, fmt) + f"""
.sl-tlabel{{font-weight:800;font-size:{px(52)}px;letter-spacing:.12em;text-transform:uppercase;color:var(--ak)}}
.sl-tfrage{{font-family:'{ti}';font-weight:800;font-size:{px(96)}px;letter-spacing:-.03em;line-height:1}}
.sl-tpillen{{display:flex;flex-direction:column;align-items:center;gap:{px(18)}px;margin:{px(20)}px 0}}
.sl-tp{{display:inline-block;font-family:'{ti}';font-weight:800;font-size:{px(78)}px;letter-spacing:-.02em;line-height:1;
  background:var(--team);color:var(--teamt);border-radius:999px;padding:{px(22)}px {px(60)}px}}
.sl-toder{{font-weight:700;font-size:{px(34)}px;color:var(--ged)}}
.sl-thin{{display:flex;align-items:center;gap:{px(18)}px;background:var(--ak);color:var(--akt);border-radius:{px(22)}px;
  padding:{px(20)}px {px(28)}px;font-weight:700;font-size:{px(34)}px;line-height:1.25;text-align:left}}
.sl-thin{{position:relative;margin-bottom:{px(26)}px}}
.sl-thin::after{{content:"";position:absolute;left:{px(48)}px;bottom:-{px(26)}px;border-style:solid;
  border-width:{px(28)}px {px(30)}px 0 0;border-color:var(--ak) transparent transparent transparent}}
.sl-tteilen{{font-size:{px(28)}px;color:var(--ged)}}
"""


LAYOUTS.update({"tipp": l_tipp})

_S["thermometer"] = ('<rect x="40" y="8" width="20" height="58" rx="10" fill="none" stroke="currentColor" stroke-width="7"/>'
                     '<circle cx="50" cy="76" r="16" fill="currentColor"/><rect x="46" y="38" width="8" height="34" fill="currentColor"/>')
_S["eiszapfen"] = ('<path d="M10 14 H90" stroke="currentColor" stroke-width="8" stroke-linecap="round"/>'
                   '<path d="M18 18 L26 70 L34 18 Z M40 18 L50 90 L60 18 Z M66 18 L74 58 L82 18 Z" fill="currentColor"/>')

_css_v4 = css


def css(d, fmt):  # noqa: F811
    return _css_v4(d, fmt) + ".sl-hv{color:var(--ak)}\n"


# ================================================================== Kleine DACH-Karte auf der Duell-Karte (12.12.2026)
_KARTE = None


def _karte_daten():
    global _KARTE
    if _KARTE is None:
        import pathlib as _pl
        h = _pl.Path(__file__).resolve().parent
        kand = [h / "daten" / "dach_karte.json", h.parent / "daten" / "dach_karte.json"]
        p = next((k for k in kand if k.exists()), None)
        _KARTE = json.loads(p.read_text()) if p else {}
    return _KARTE


def karte_svg(heim, gast, d, breite):
    """DACH-Umriss (Natural Earth, gemeinfrei) mit zwei Punkten in Heim- und Gastfarbe."""
    k = _karte_daten()
    if not k or heim not in k["staedte"] or gast not in k["staedte"]:
        return ""
    f = d["farben"]
    W, H = k["breite"], k["hoehe"]
    pfade = "".join(f'<path d="{p}"/>' for p in k["laender"].values())
    r = 46
    punkte = ""
    for name, farbe, t0 in ((heim, f.get("heim", "#0E8C8C"), 0.9), (gast, f.get("gast", "#D9603B"), 1.2)):
        x, y = k["staedte"][name]
        punkte += (f'<g class="anim-t" data-a="pop" data-s="{t0}" data-d="0.5" style="transform-origin:{x}px {y}px">'
                   f'<circle cx="{x}" cy="{y}" r="{r + 14}" fill="#fff"/><circle cx="{x}" cy="{y}" r="{r}" fill="{farbe}"/></g>')
    hoehe = round(breite * H / W)
    return (f'<svg class="sl-karte" viewBox="-30 -30 {W + 60} {H + 60}" width="{breite}" height="{hoehe}" '
            f'xmlns="http://www.w3.org/2000/svg"><g fill="rgba(31,42,48,.72)" stroke="rgba(255,255,255,.85)" '
            f'stroke-width="7" stroke-linejoin="round">{pfade}</g>{punkte}</svg>')


_l_duell_v1 = l_duell


def l_duell(f, d, fmt, base):  # noqa: F811
    thema, html = _l_duell_v1(f, d, fmt, base)
    if f.get("karte", True) is False:
        return thema, html
    w, h, so, sr, su, sl = FORMATE[fmt]
    m = SKALA.get(fmt, 1.0)
    breite = round(230 * m)
    svg = karte_svg(f.get("heim", {}).get("name"), f.get("gast", {}).get("name"), d, breite)
    if not svg:
        return thema, html
    hoehe = round(breite * _karte_daten()["hoehe"] / _karte_daten()["breite"])
    halb = h // 2
    box = (f'<div class="sl-kartebox" style="right:{sr + round(10 * m)}px;top:{halb - hoehe // 2}px">{svg}</div>')
    return thema, html + box


LAYOUTS.update({"duell": l_duell})
_css_v5 = css


def css(d, fmt):  # noqa: F811
    m = SKALA.get(fmt, 1.0)
    return _css_v5(d, fmt) + (
        f".sl-kartebox{{position:absolute;z-index:6;filter:drop-shadow(0 8px 24px rgba(0,0,0,.35))}}\n"
        f".sl-kartebox svg{{display:block;overflow:visible}}\n"
        f".sl-stadt{{right:{round(380 * m)}px}}\n"
        f".sl-thema{{font-size:{round(92 * m)}px}}\n"
        f".sl-mitte{{justify-content:flex-start;padding-left:{FORMATE[fmt][5]}px}}\n")
