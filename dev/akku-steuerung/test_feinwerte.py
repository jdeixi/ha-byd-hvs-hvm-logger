"""Prüft die Feineinstellungen (Text-Helfer „Akku … Werte“) in den Akku-Blueprints – ohne Home Assistant.

1. Gleichwertigkeit: Ohne Helfer (fehlt, unknown, leer, {}, kaputtes JSON, keine Zuordnung) ergeben alle Variablen dasselbe wie
   im Blueprint vor den Feineinstellungen (Standard: Tag v1.22.1, anderer Stand mit ALTREF=<git-ref>, Ordner mit ALT=<ordner>).
2. Vorrang: Werte im Helfer gelten; außerhalb des Bereichs der Eingabe wird auf die Grenze gesetzt; Unsinn (Text, true,
   falsche Uhrzeit) fällt auf die Eingabe zurück.
3. Auslöser als Vorlage (Vollladen, Entlade-Bremse, Sanftes Netzladen): verhalten sich ohne Helfer wie die alten Auslöser
   (numeric_state / time) und folgen mit Helfer dem neuen Wert; ein nicht lesbarer Sensor löst nie aus.
4. Karte → Blueprint: Was die Karte in den Helfer schreibt (feinwerte_karte.jsonl, aus der Testseite), ergibt im Blueprint
   genau die Werte, die die Karte anzeigt.
5. Die Felder der Karte (AKS_FINE in dist/akku-steuerung-card.js) passen zu Schlüsseln, Eingaben und Bereichen der Blueprints.

Aufruf (im Repository): python3 dev/akku-steuerung/test_feinwerte.py [-v]   (braucht jinja2 und pyyaml)
Englische Blueprints: EN=1 python3 dev/akku-steuerung/test_feinwerte.py
Alte Blueprints aus einem Ordner statt aus Git: ALT=<ordner> …
"""
import ast
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import jinja2
import yaml

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, "../.."))
EN = bool(os.environ.get("EN"))
V = "-v" in sys.argv


class L(yaml.SafeLoader):
    pass


L.add_constructor("!input", lambda l, n: {"__input__": l.construct_scalar(n)})


def laden(name, alt=False):
    datei = f"blueprints/automation/{name}{'_en' if EN else ''}.yaml"
    if alt:
        if os.environ.get("ALT"):
            text = open(os.path.join(os.environ["ALT"], os.path.basename(datei)), encoding="utf-8").read()
        else:
            text = subprocess.run(["git", "show", os.environ.get("ALTREF", "v1.22.1") + ":" + datei], cwd=REPO, capture_output=True, text=True, check=True).stdout
    else:
        text = open(os.path.join(REPO, datei), encoding="utf-8").read()
    return yaml.load(text, Loader=L)


def vorgaben(node):
    out = {}
    for k, v in (node or {}).items():
        if isinstance(v, dict) and "input" in v:
            out.update(vorgaben(v["input"]))
        elif isinstance(v, dict) and "default" in v:
            out[k] = v["default"]
    return out


def resolve(x, inputs):
    if isinstance(x, dict) and "__input__" in x:
        n = x["__input__"]
        return inputs[n] if n in inputs else "sensor.ohne_vorgabe_" + n  # Eingaben ohne Vorgabe (z. B. Wechselrichter)
    if isinstance(x, dict):
        return {k: resolve(v, inputs) for k, v in x.items()}
    if isinstance(x, list):
        return [resolve(v, inputs) for v in x]
    return x


# ---- Vorlagen wie in Home Assistant (nur, was diese Blueprints brauchen) ----
env = jinja2.Environment(extensions=["jinja2.ext.loopcontrols"])


def flt(v, d="__x"):
    try:
        return float(v)
    except (TypeError, ValueError):
        if d == "__x":
            raise ValueError(f"float got invalid input '{v}'")
        return d


def is_number(v):
    if isinstance(v, bool):
        return False
    try:
        float(v)
        return True
    except (TypeError, ValueError):
        return False


def from_json(v):
    """wie Home Assistant vor 2025.7: ohne Ersatzwert, wirft bei ungültigem JSON (B-035) – ein Ersatzwert als
    zweites Argument fällt hier wie dort als TypeError auf"""
    import json
    return json.loads(v)


def rnd(v, p=0, method="common", default="__x"):
    try:
        x = float(v)
    except (TypeError, ValueError):
        if default == "__x":
            raise
        return default
    return round(x, int(p)) if int(p) else int(round(x))


env.filters.update({"round": rnd, "timestamp_custom": lambda ts, fmt="%Y-%m-%d %H:%M:%S", local=True: datetime.fromtimestamp(float(ts), timezone.utc).strftime(fmt),
                    "regex_search": lambda v, pat: re.search(pat, str(v)) is not None, "as_timestamp": lambda t: t.timestamp()})
env.filters.update({"float": flt, "int": lambda v, d=0: int(flt(v, d)), "is_number": is_number, "from_json": from_json,
                    "to_json": json.dumps})
env.tests.update({"is_number": is_number, "match": lambda v, pat: re.match(pat, str(v)) is not None,
                  "search": lambda v, pat: re.search(pat, str(v)) is not None})


def native(r):
    try:
        v = ast.literal_eval(r.strip())
        return r.strip() if isinstance(v, set) else v
    except Exception:
        return r.strip()


def render(t, ctx):
    if isinstance(t, str) and ("{{" in t or "{%" in t):
        return native(env.from_string(t).render(**ctx))
    return t


class States:
    """states('x.y') und states['x.y'] wie in Home Assistant: ohne die Entität „unknown“ bzw. None; zuletzt geändert vor einem Tag"""
    def __init__(self, st, now):
        self.st, self.now = st, now

    def __call__(self, e):
        return self.st.get(e, "unknown")

    def __getitem__(self, e):
        return type("S", (), {"state": self.st[e], "last_changed": self.now - timedelta(days=1)}) if e in self.st else None


def glob(st, now):
    return {"states": States(st, now), "is_state": lambda e, v: st.get(e) == v, "now": lambda: now,
            "state_attr": lambda e, a: None, "none": None, "expand": lambda *e: [], "as_timestamp": lambda t, d=None: t.timestamp() if hasattr(t, "timestamp") else d,
            "strptime": datetime.strptime, "timedelta": timedelta,
            "today_at": lambda s="00:00": now.replace(hour=int(str(s)[:2]), minute=int(str(s)[3:5]), second=0, microsecond=0)}


def variablen(bp, inputs, st, now):
    blue = resolve({k: v for k, v in bp.items() if k != "blueprint"}, inputs)
    ctx = {**glob(st, now), "trigger": {"platform": None}}  # wie „Ausführen“ von Hand in Home Assistant
    for k, v in blue.get("variables", {}).items():
        ctx[k] = render(v, ctx)
    return blue, ctx


NOW = datetime(2026, 12, 5, 1, 0, 30, tzinfo=timezone.utc)
FEHLER = []


def pruefe(ok, text):
    if not ok:
        FEHLER.append(text)
    if V or not ok:
        print(("ok  " if ok else "FEHLER ") + text)


# Blueprint: (Name, Text-Helfer-Eingabe, {Variable: (Schlüssel, Art, lo, hi)})
FW = {
    "fronius_akku_vollladen": ("values_entity", {"check_time": ("u", "t"), "charge_power": ("p", "n", 300, 12800),
                               "taper_voltage": ("w", "n", 3.35, 3.6), "taper_power": ("q", "n", 100, 5000),
                               "cutoff_voltage": ("v", "n", 3.5, 3.75), "max_hours": ("h", "n", 1, 12), "retry_days": ("n", "n", 1, 14)}),
    "fronius_akku_laden_halten": ("values_entity", {"grid_charge": ("n", "b"), "max_days": ("t", "n", 1, 14),
                                  "reserve_max": ("o", "n", 50, 100), "hold_block": ("s", "b")}),
    "akku_reserve_nachfuehren": ("values_entity", {"margin": ("a", "n", 1, 1.5), "confirm_minutes": ("m", "n", 0, 60)}),
    "fronius_akku_netzladen_sanft": ("values_entity", {"stage1_voltage": ("u", "n", 3.35, 3.5), "stage1_power": ("p", "n", 100, 12800),
                                     "stage2_voltage": ("v", "n", 3.35, 3.55), "stage2_power": ("q", "n", 100, 12800),
                                     "hint_minutes": ("m", "n", 0, 180), "per_tower": ("t", "b")}),
    "fronius_akku_entlade_bremse": ("values_entity", {"stop_voltage": ("u", "n", 2.9, 3.2), "max_soc": ("s", "n", 5, 50),
                                    "exception_days": ("l", "n", 0, 90)}),
    "fronius_akku_kalibrierhilfe": ("values_entity", {"start_time": ("a", "t"), "end_time": ("e", "t"), "start_soc": ("s", "n", 5, 60),
                                    "current_per_tower": ("i", "n", 0.5, 1.9), "stop_voltage": ("f", "n", 3.0, 3.25),
                                    "min_days": ("t", "n", 0, 30)}),
    "fronius_akku_zeitplan": ("full_values_entity", {"full_check_time": ("u", "t")}),
    "fronius_akku_winter_schonung": ("values_entity", {"cell_voltage": ("u", "n", 2.9, 3.2), "max_soc": ("s", "n", 3, 15),
                                     "low_hours": ("h", "n", 1, 48), "target": ("z", "n", 10, 30), "hold_hours": ("d", "n", 2, 72)}),
    "fronius_akku_ausgleich": ("values_entity", {"window": ("f", "n", 50, 80), "search": ("a", "b")}),  # ab 1.76.0, a ab 1.77.0
}
VAR = {"search": "suche"}  # heißt im Blueprint anders als die Eingabe
OHNE = {"fehlt": None, "unknown": "unknown", "unavailable": "unavailable", "leer": "", "{}": "{}", "kaputt": '{"p": 1',
        "Liste": "[1, 2]", "null": "null", "fremde Schlüssel": '{"zz": 5, "x": "a"}',
        "Entladesperre für einen Lauf (B-206)": '{"e":"2026-12-25 14:00:00"}'}


def gleich(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        return abs(float(a) - float(b)) < 1e-9
    return a == b


# ---- 1. und 2.: Variablen ----
for name, (eing, felder) in FW.items():
    try:
        alt = laden(name, alt=True)
    except subprocess.CalledProcessError:  # neu seit der Vergleichsversion (Winter-Schonung): ohne Helfer gelten die Eingaben
        alt = laden(name)
    neu = laden(name)
    vorg_alt, vorg_neu = vorgaben(alt["blueprint"]["input"]), vorgaben(neu["blueprint"]["input"])
    helfer = vorg_neu[eing]
    pruefe(helfer.startswith("input_text.akku_"), f"{name}: Vorgabe des Helfers {helfer}")
    _, ref = variablen(alt, vorg_alt, {}, NOW)
    for fall, wert in OHNE.items():
        st = {} if wert is None else {helfer: wert}
        _, ctx = variablen(neu, vorg_neu, st, NOW)
        diff = [k for k in alt.get("variables", {}) if k != "werte" and not gleich(ref.get(k), ctx.get(k))]  # werte = der Helfer selbst
        pruefe(not diff, f"{name}: ohne Helfer ({fall}) wie vorher" + (f" – anders: {[(k, ref.get(k), ctx.get(k)) for k in diff]}" if diff else ""))
    # Vorrang, Grenzen, Unsinn
    for var, (k, art, *rng) in felder.items():
        inp = ctx[var + "_in"] if var + "_in" in ctx else None
        if art == "n":
            lo, hi = rng
            mitte = round((lo + hi) / 2, 3)
            faelle = [(mitte, mitte), (str(mitte), mitte), (lo - 1, lo), (hi + 1000, hi), ("abc", inp), (True, inp), (None, inp)]
        elif art == "t":
            faelle = [("23:30", "23:30:00"), ("00:05", "00:05:00"), ("24:00", inp), ("7:00", inp), ("abc", inp), (5, inp)]
        else:
            faelle = [(0, False), (1, True), (False, False), (True, True), ("0", False), ("abc", inp), (2, inp)]
            if var == "per_tower":  # liest nur Zahlen; die Karte schreibt 1 und 0
                faelle[3] = (True, inp)
        for x, soll in faelle:
            _, c = variablen(neu, vorg_neu, {helfer: json.dumps({k: x})}, NOW)
            pruefe(gleich(c[VAR.get(var, var)], soll), f"{name}: {var} mit {k}={x!r} → {c[VAR.get(var, var)]!r} (soll {soll!r})")


# ---- Einspeisen: Mindest-Vorhersage (in den Variablen der Aktion) ----
nz = laden("fronius_akku_netzziel")
schritt = next(s for s in nz["actions"] if "variables" in s)["variables"]
tpl = schritt["f_prog_min"]
for wf, soll in [({}, 25), ({"v": 40}, 40), ({"v": "12"}, 12), ({"v": 999}, 200), ({"v": -5}, 0), ({"v": "x"}, 25), ({"v": True}, 25), ({"k": 40}, 25)]:
    r = render(tpl, {**glob({}, NOW), "wf": wf, "forecast_min_in": 25})
    pruefe(gleich(r, soll), f"fronius_akku_netzziel: Mindest-Vorhersage bei {wf} → {r!r} (soll {soll})")
pruefe("f_prog_min | float(0)" in json.dumps(nz["actions"], ensure_ascii=False), "fronius_akku_netzziel: Einspeisen prüft f_prog_min")


# ---- 3. Auslöser ----
def ausloeser(name, tid, inputs_extra=None):
    bp = laden(name)
    vorg = {**vorgaben(bp["blueprint"]["input"]), **(inputs_extra or {})}
    blue = resolve({k: v for k, v in bp.items() if k != "blueprint"}, vorg)
    return [t for t in blue["triggers"] if t.get("id") == tid], blue.get("trigger_variables", {}), vorg


def tvorlage(t, tv, st, now):
    ctx = {**glob(st, now), **tv}
    return render(t["value_template"], ctx) is True


ZELLE = ["unavailable", "unknown", "", "abc", "0", "2.5", "3.0", "3.449", "3.45", "3.4501", "3.69", "3.7", "3.7001", "3.75", "3.9"]

# Vollladen: zelle (über Endleistungsspannung), grenze (über Abbruchspannung), pruefen (Uhrzeit)
for tid, eing, k, lo, hi in [("zelle", "taper_voltage", "w", 3.35, 3.6), ("grenze", "cutoff_voltage", "v", 3.5, 3.75)]:
    tr, tv, vorg = ausloeser("fronius_akku_vollladen", tid)
    pruefe(len(tr) == 1 and tr[0]["trigger"] == "template" and tr[0].get("for") == {"minutes": 1}, f"Vollladen: Auslöser {tid} als Vorlage mit 1 min")
    zelle, helfer = vorg["cell_max_entity"], vorg["values_entity"]
    for werte, g in [(None, vorg[eing]), ({k: 3.55 if tid == "zelle" else 3.68}, 3.55 if tid == "zelle" else 3.68), ({k: 9}, hi), ({k: "x"}, vorg[eing])]:
        for z in ZELLE:
            st = {zelle: z, **({helfer: json.dumps(werte)} if werte else {})}
            alt = is_number(z) and float(z) > g  # numeric_state above: nur Zahlen, echt größer
            pruefe(tvorlage(tr[0], tv, st, NOW) == alt, f"Vollladen {tid}: Zelle {z!r}, Helfer {werte} → {not alt if False else alt}")
tr, tv, vorg = ausloeser("fronius_akku_vollladen", "pruefen")
pruefe(len(tr) == 1 and tr[0]["trigger"] == "template", "Vollladen: Prüfzeit als Vorlage")
helfer = vorg["values_entity"]
for werte, h, m, soll in [(None, 1, 0, True), (None, 1, 1, False), (None, 0, 59, False), ({"u": "23:30"}, 23, 30, True), ({"u": "23:30"}, 1, 0, False),
                          ({"u": "25:00"}, 1, 0, True), ({"u": 5}, 1, 0, True)]:
    st = {helfer: json.dumps(werte)} if werte else {}
    r = tvorlage(tr[0], tv, st, NOW.replace(hour=h, minute=m))
    pruefe(r == soll, f"Vollladen Prüfzeit: Helfer {werte}, {h:02d}:{m:02d} → {r} (soll {soll})")

# Entlade-Bremse: tief (unter der Schwelle)
tr, tv, vorg = ausloeser("fronius_akku_entlade_bremse", "tief")
pruefe(len(tr) == 1 and tr[0]["trigger"] == "template" and tr[0].get("for") == {"minutes": 1}, "Entlade-Bremse: Auslöser tief als Vorlage mit 1 min")
zelle, helfer = vorg["cell_min_entity"], vorg["values_entity"]
for werte, g in [(None, vorg["stop_voltage"]), ({"u": 3.1}, 3.1), ({"u": 1}, 2.9), ({"u": "abc"}, vorg["stop_voltage"])]:
    for z in ["unavailable", "unknown", "", "abc", "0", "2.5", "2.89", "2.9", "2.99", "3.0", "3.01", "3.09", "3.1", "3.3"]:
        st = {zelle: z, **({helfer: json.dumps(werte)} if werte else {})}
        alt = is_number(z) and float(z) < g  # numeric_state below
        pruefe(tvorlage(tr[0], tv, st, NOW) == alt, f"Entlade-Bremse tief: Zelle {z!r}, Helfer {werte} → {alt}")

# Sanftes Netzladen: zwei Stufen-Auslöser
tr, tv, vorg = ausloeser("fronius_akku_netzladen_sanft", "stufe")
pruefe(len(tr) == 2, "Sanftes Netzladen: zwei Stufen-Auslöser")
alt_tr, alt_tv, _ = (lambda bp: ([t for t in resolve(bp["triggers"], vorg) if t.get("id") == "stufe"], resolve(bp["trigger_variables"], vorg), 0))(
    laden("fronius_akku_netzladen_sanft", alt=True))
zelle, helfer, modus, steuer = vorg["cell_max_entity"], vorg["values_entity"], vorg["mode_entity"], vorg.get("storage_mode_entity", "sensor.ohne_vorgabe_storage_mode_entity")
for i, k in [(0, "u"), (1, "v")]:
    for werte in [None, {k: 3.38}, {k: 9}, {k: "x"}]:
        for z in ["unavailable", "", "2.4", "3.37", "3.38", "3.4", "3.405", "3.41", "3.5", "3.56", "4.1"]:
            for mo in ["Laden aus Netz", "Automatik"]:
                st = {zelle: z, modus: mo, steuer: vorg["option_charge"], **({helfer: json.dumps(werte)} if werte else {})}
                r = tvorlage(tr[i], tv, st, NOW)
                if werte is None or werte[k] == "x":
                    soll = tvorlage(alt_tr[i], alt_tv, st, NOW)
                else:
                    g = 3.38 if werte[k] == 3.38 else (3.5 if k == "u" else 3.55)
                    soll = mo == "Laden aus Netz" and is_number(z) and 2.5 < float(z) < 4.0 and float(z) >= g
                pruefe(r == soll, f"Sanftes Netzladen Stufe {i + 1}: Zelle {z!r}, {mo}, Helfer {werte} → {r} (soll {soll})")

# ---- 4. Karte → Blueprint: JSON, das die Akku-Steuerungs-Karte schreibt (feinwerte_karte.jsonl, auf der Testseite mit
#      ?fine=1 über die Bedienung erzeugt: je Funktion alle Felder auf min, max und einen Wert dazwischen), liest die Automation
#      so, wie die Karte ihn anzeigt; Eingaben der Automation = Vorgaben des Blueprints (wie auf der Testseite) ----
KARTE = {"hold": "fronius_akku_laden_halten", "full": "fronius_akku_vollladen", "res": "akku_reserve_nachfuehren",
         "gr": "fronius_akku_netzladen_sanft", "dis": "fronius_akku_entlade_bremse", "cal": "fronius_akku_kalibrierhilfe",
         "winter": "fronius_akku_winter_schonung", "balance": "fronius_akku_ausgleich"}
for zeile in open(os.path.join(HIER, "feinwerte_karte.jsonl"), encoding="utf-8"):
    x = json.loads(zeile)
    if x["k"] == "feed_in":
        r = render(tpl, {**glob({}, NOW), "wf": json.loads(x["state"]), "forecast_min_in": 25})
        pruefe(gleich(r, float(x["shown"]["v"])), f"Karte → fronius_akku_netzziel ({x['mode']}): Mindest-Vorhersage {r!r}, Karte zeigt {x['shown']['v']}")
        continue
    name = KARTE[x["k"]]
    bp = laden(name)
    eing, felder = FW[name]
    vorg = vorgaben(bp["blueprint"]["input"])
    _, c = variablen(bp, vorg, {vorg[eing]: x["state"]}, NOW)
    for var, (k, art, *_) in felder.items():
        if var in ("per_tower", "search") and k not in x["shown"]:  # aufgenommen vor 1.63.0 bzw. 1.77.0, da gab es den Schalter noch nicht
            continue
        soll, ist = x["shown"][k], c[VAR.get(var, var)]
        ok = str(ist)[:5] == soll and str(ist)[5:] == ":00" if art == "t" else ist is soll if art == "b" else gleich(ist, float(soll))
        pruefe(ok, f"Karte → {name} ({x['mode']}): {var} = {ist!r}, Karte zeigt {soll!r}")

# ---- 5. Tabelle der Karte (AKS_FINE in dist/akku-steuerung-card.js) passt zu den Blueprints: Schlüssel, Eingabe, Art,
#      Bereich und Schritt wie der Selektor der Eingabe ----
quelle = open(os.path.join(REPO, "dist/akku-steuerung-card.js"), encoding="utf-8").read()
m = re.search(r"const AKS_FINE = (\{.*?\n\});", quelle, re.S)
pruefe(bool(m), "Karte: AKS_FINE gefunden")
if m:
    tab = json.loads(subprocess.run(["node", "-e", "process.stdout.write(JSON.stringify(eval('(' + require('fs').readFileSync(0, 'utf8') + ')')))"],
                                    input=m.group(1), capture_output=True, text=True, check=True).stdout)
    pruefe(sorted(tab) == sorted([*KARTE, "feed_in"]), f"Karte: Funktionen {sorted(tab)}")

    def selektoren(node, out):
        for k, v in (node or {}).items():
            if isinstance(v, dict) and "input" in v:
                selektoren(v["input"], out)
            elif isinstance(v, dict):
                out[k] = v.get("selector") or {}
        return out
    for fn, zeilen in tab.items():
        name = KARTE.get(fn, "fronius_akku_netzziel")
        sel = selektoren(laden(name)["blueprint"]["input"], {})
        felder = FW.get(name, ("", {"forecast_min": ("v", "n", 0, 200)}))[1]
        pruefe(sorted(z[1] for z in zeilen) == sorted(felder), f"Karte {fn}: Eingaben {sorted(z[1] for z in zeilen)} = {sorted(felder)}")
        for z in zeilen:
            key, inp, art = z[:3]
            fw = felder.get(inp, ())
            pruefe(fw[:2] == (key, art), f"Karte {fn}.{key}: Schlüssel/Art {(key, art)} = Blueprint {fw[:2]}")
            s = sel.get(inp, {})
            if art == "n":
                n = s.get("number", {})
                pruefe((z[3], z[4], z[5]) == (n.get("min"), n.get("max"), n.get("step", 1)),
                       f"Karte {fn}.{key}: Bereich {z[3:6]} = Selektor {(n.get('min'), n.get('max'), n.get('step', 1))}")
            else:
                pruefe(("time" if art == "t" else "boolean") in s, f"Karte {fn}.{key}: Selektor {list(s)}")

# ---- Ergebnis ----
print()
print(f"{'englische' if EN else 'deutsche'} Blueprints: " + (f"{len(FEHLER)} Fehler" if FEHLER else "alle Prüfungen ok"))
sys.exit(1 if FEHLER else 0)
