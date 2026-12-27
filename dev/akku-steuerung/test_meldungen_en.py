"""Englische Blueprints: Helferwerte stehen in Meldungen auf Englisch, wie in der Karte (ohne Home Assistant).

Die Helfer haben deutsche Werte („Laden aus Netz“, „Nur beobachten“), auf die Automationen und Karte prüfen. Wo eine
englische Meldung so einen Wert anzeigt, setzt die Vorlage ihn um: {…}.get(x, x). Geprüft wird
  1. jede Vorlage aller …_en.yaml ist gültiges Jinja,
  2. jede Vorlage mit einer Umsetzung wird mit allen Helferwerten gerendert: Jede Umsetzung kommt dabei mindestens einmal
     in die Ausgabe, und nie steht ein deutscher Wert darin,
  3. unbekannte Werte (unavailable, unknown, 3000) bleiben, wie sie sind,
  4. kein angezeigter Text (message, title, name, stop, text) gibt einen Helferwert unübersetzt aus – auch nicht über
     Variablen, {% set %}, else-Zweige oder Zuordnungen. Dafür wird der Weg der Werte im Syntaxbaum verfolgt.

Aufruf (im Repository): python3 dev/akku-steuerung/test_meldungen_en.py   (braucht jinja2 und pyyaml)
"""
import datetime
import glob
import itertools
import os
import re
import sys

import jinja2
import jinja2.meta
import yaml

BP = os.environ.get("BPDIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../blueprints/automation")
MODE = {"Automatik": "Automatic", "Laden aus Netz": "Charge from grid", "Entladen": "Discharge"}
STAGE = {"Aus": "Off", "Nur beobachten": "Observe", "Nur erinnern": "Remind", "Aktiv": "Active"}
FREMD = ["unavailable", "unknown", "3000"]
DEUTSCH = re.compile("|".join(r"\b" + x + r"\b" for x in {**MODE, **STAGE}))
# Umsetzungen je Blueprint – eine weggefallene oder neue fällt so auf
SOLL = dict(fronius_akku_ausgleich=3, fronius_akku_entlade_bremse=2, fronius_akku_kalibrierhilfe=1, fronius_akku_lade_grenze=1,
            fronius_akku_laden_halten=1, fronius_akku_ladesperre=1, fronius_akku_netzladen_sanft=1, fronius_akku_steuerung=7,
            fronius_akku_spitzen_modbus=3, fronius_akku_vollladen=3, fronius_akku_winter_schonung=2, fronius_akku_zeitplan=3)
HULLE = re.compile(r"\{'(?:Automatik|Aus)': '[^{}]*\}\.get\(")


class L(yaml.SafeLoader):
    pass


L.add_constructor("!input", lambda l, n: "input_" + l.construct_scalar(n))


ANZEIGE = ("message", "title", "name", "stop", "text")
N = jinja2.nodes


def quellen(k, lokal):
    """Woher kann der Wert eines Ausdrucks kommen? Namen, „states:<Eingabe>“, „auslöser“ und feste deutsche Werte („fest:…“)."""
    q = lambda *ks: set().union(*(quellen(x, lokal) for x in ks if x is not None))
    if isinstance(k, N.Const):
        return {"fest:" + k.value} if isinstance(k.value, str) and DEUTSCH.search(k.value) else set()
    if isinstance(k, N.Name):
        return lokal.get(k.name, {k.name})
    if isinstance(k, (N.Compare, N.Not, N.Test)):
        return set()
    if isinstance(k, N.CondExpr):
        return q(k.expr1, k.expr2)
    if isinstance(k, N.Call):
        f = k.node
        if isinstance(f, N.Name):
            return {"states:" + a.name for a in k.args if isinstance(a, N.Name)} if f.name == "states" else set() if f.name in ("is_state", "state_attr") else q(*k.args)
        if isinstance(f, N.Getattr) and f.attr == "get" and isinstance(f.node, N.Dict):
            paare = {p.key.value: getattr(p.value, "value", None) for p in f.node.items if isinstance(p.key, N.Const)}
            if paare in (MODE, STAGE) and len(k.args) == 2 and k.args[0] == k.args[1]:
                return {("modus" if paare == MODE else "stufe") + "⇒" + x for x in q(k.args[0])}  # umgesetzt: nur die Art zählt noch
            return q(*(p.value for p in f.node.items), *k.args[1:])
        return q(f, *k.args)
    if isinstance(k, N.Getattr) and k.attr == "state":
        if isinstance(k.node, N.Getitem) and isinstance(k.node.arg, N.Name):  # states[mode_entity].state
            return {"states:" + k.node.arg.name}
        if isinstance(k.node, N.Getattr) and k.node.attr in ("to_state", "from_state"):
            return {"auslöser"}
    if isinstance(k, N.Getattr) and isinstance(k.node, N.Name) and k.node.name + "." + k.attr in lokal:
        return lokal[k.node.name + "." + k.attr]
    if isinstance(k, N.Dict):
        return q(*(p.value for p in k.items))
    return q(*k.iter_child_nodes())


def ausgabe(t):
    """Quellen aller Ausgaben einer Vorlage; Text außerhalb von Jinja zählt als fester Text."""
    lokal, aus = {}, set()

    def lauf(knoten):
        for k in knoten:
            if isinstance(k, N.Output):
                for x in k.nodes:
                    if isinstance(x, N.TemplateData):
                        if DEUTSCH.search(x.data):
                            aus.add("fest:" + x.data.strip()[:60])
                    else:
                        aus.update(quellen(x, lokal))
            elif isinstance(k, N.Assign):
                z = k.target.name + "." + k.target.attr if isinstance(k.target, N.NSRef) else getattr(k.target, "name", "?")
                lokal[z] = lokal.get(z, set()) | quellen(k.node, lokal)
            elif isinstance(k, N.For):
                for x in ([k.target] if isinstance(k.target, N.Name) else k.target.find_all(N.Name)):
                    lokal[x.name] = quellen(k.iter, lokal)
                lauf(k.body + k.else_)
            elif isinstance(k, N.If):
                lauf(k.body + k.elif_ + k.else_)
            elif isinstance(k, N.AssignBlock):
                lauf(k.body)
    lauf(env.parse(t).body)
    return aus


def alle(o, pfad=()):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from alle(v, pfad + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from alle(v, pfad + (i,))
    elif isinstance(o, str):
        yield pfad, o


def rohe_werte(d, eingaben):
    """Angezeigte Texte, in die ein Helferwert unübersetzt gelangt. eingaben: Auswahl-Helfer des Blueprints → „modus“ oder „stufe“."""
    var, art = {}, {}
    for pfad, t in alle(d):
        if len(pfad) > 1 and (pfad[-2] == "variables" or pfad[-2] == "trigger_variables"):
            if t.startswith("input_") and t[6:] in eingaben:
                art["states:" + pfad[-1]] = eingaben[t[6:]]
            var.setdefault(pfad[-1], set()).update(ausgabe(t))
    belastet = {k: {k} for k in art}
    belastet["auslöser"] = {"auslöser"}
    while True:  # über Variablen bis zum Verbraucher verfolgen
        neu = {v: set().union(*(belastet.get(x, {x} if x.startswith("fest:") else set()) for x in q)) for v, q in var.items()}
        if all(belastet.get(v, set()) == x for v, x in neu.items() if x):
            break
        belastet.update({v: x for v, x in neu.items() if x})
    for pfad, t in alle(d):
        if pfad[-1] in ANZEIGE:
            for x in ausgabe(t):
                if "⇒" in x:  # umgesetzt – aber mit der richtigen Zuordnung?
                    soll, x = x.split("⇒", 1)
                    for y in belastet.get(x, ()):
                        if art.get(y, soll) != soll:
                            yield pfad, f"falsche Zuordnung ({soll}) für {y}"
                elif x.startswith("fest:") or belastet.get(x):
                    yield pfad, f"{x} ← {', '.join(sorted(belastet.get(x, {x})))}"


def zahl(v, d=0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(d) if isinstance(d, (int, float)) else 0.0


env = jinja2.Environment(extensions=["jinja2.ext.loopcontrols", "jinja2.ext.do"])
env.filters.update(float=zahl, int=lambda v, d=0: int(zahl(v, d)), round=lambda v, *a, **k: round(zahl(v)),
                   timestamp_custom=lambda v, *a, **k: "25 Dec 14:00", format=lambda f, *a: f)
# Filter und Tests, die es nur in Home Assistant gibt: für die Syntaxprüfung genügt der Name
for f in ("as_timestamp", "as_datetime", "as_local", "regex_replace", "regex_match", "regex_search", "regex_findall", "regex_findall_index",
          "from_json", "to_json", "expand", "state_attr", "states", "is_state", "bool", "timestamp_local", "as_timedelta", "slugify", "contains", "is_number"):
    env.filters.setdefault(f, lambda v, *a, **k: v)
for t in ("match", "search", "is_number", "contains", "datetime", "list"):
    env.tests.setdefault(t, lambda v, *a, **k: False)


def texte(o, pfad=()):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from texte(v, pfad + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from texte(v, pfad + (i,))
    elif isinstance(o, str) and ("{{" in o or "{%" in o):
        yield pfad, o


WERTE = {"stufe", "modus", "war", "rf_modus", "l_modus"}  # Variablen mit einem Helferwert
WORTE = {"grund", "abbruch", "aufgabe"}  # wählen in Zuordnungen und Vergleichen den Satz aus
FEST = {"states", "is_state", "state_attr", "now", "seit", "trigger", "mode_entity", "stage_entity", "storage_mode_entity"}


def lagen(t):
    """Wahr und falsch für die übrigen Variablen einer Vorlage: bis 7 Variablen alle Kombinationen, darüber höchstens drei
    wahre oder höchstens zwei falsche. Ob das reicht, zeigt der Lauf: Jede Umsetzung muss einmal in der Ausgabe stehen."""
    frei = sorted(jinja2.meta.find_undeclared_variables(env.parse(t)) - WERTE - WORTE - FEST) + ["_is_state"]
    n = len(frei)
    if n <= 7:
        wahr = [c for k in range(n + 1) for c in itertools.combinations(frei, k)]
    else:
        wahr = [c for k in (0, 1, 2, 3, n - 2, n - 1, n) for c in itertools.combinations(frei, k)]
    listen = set(re.findall(r"\bin (\w+)", t))  # „… in rf_abw“: Liste statt wahr/falsch
    text = set(re.findall(r"\b(\w+) != ''", t))  # „… != ''“: Text oder leer
    return [{x: (["auto"] if x in c else []) if x in listen else ("x" if x in c else "") if x in text else x in c for x in frei} for c in wahr]


class Lange(dict):
    """„seit“ aus „Spitzen kappen ohne Web-Zugang“: Sekunden je Entität, hier immer lange her"""
    def __missing__(self, k):
        return 999999


def rendern(vorlage, modus, stufe, lage, wort):
    zustand = {"modus": modus, "stage": stufe, "storage": "auto"}
    trig = type("T", (), dict(id="modus", to_state=type("S", (), dict(state=modus, name="Battery mode"))))
    return vorlage.render({k: v for k, v in lage.items() if k != "_is_state"}, states=lambda e=None, *a: zustand.get(e, "0"),
                          is_state=lambda *a: lage["_is_state"], state_attr=lambda *a: None, now=lambda: datetime.datetime(2026, 12, 25, 14), seit=Lange(), trigger=trig, mode_entity="modus",
                          stage_entity="stage", storage_mode_entity="storage", **{k: modus for k in WERTE - {"stufe"}}, stufe=stufe,
                          **{k: wort for k in WORTE})


fehler, vorlagen, stellen, auswahl = [], 0, 0, 0
for datei in sorted(glob.glob(os.path.join(BP, "*_en.yaml"))):
    name = os.path.basename(datei)
    d = yaml.load(open(datei, encoding="utf-8"), Loader=L)
    eingaben = {}
    for pfad, t in alle(d.pop("blueprint")["input"]):
        if pfad[-1] == "domain" and t == "input_select":
            eingaben[pfad[pfad.index("selector") - 1]] = "modus" if pfad[pfad.index("selector") - 1] == "mode_entity" else "stufe"
    auswahl += len(eingaben)
    for pfad, grund in rohe_werte(d, eingaben):
        fehler.append(f"{name} {pfad}: Helferwert ohne Übersetzung in der Ausgabe: {grund}")
    n = 0
    for pfad, t in texte(d):
        vorlagen += 1
        try:
            v = env.from_string(t)
        except jinja2.TemplateError as e:
            fehler.append(f"{name} {pfad}: {e}")
            continue
        treffer = [m.start() for m in HULLE.finditer(t)]
        if not treffer:
            continue
        n += len(treffer)
        # je Umsetzung eine Fassung, in der nur sie markiert ist – so ist sicher, dass genau diese Stelle ausgegeben wurde
        for nr, a in enumerate(treffer):
            werte = STAGE if t[a:].startswith("{'Aus'") else MODE
            ende = re.compile(r"\.get\(((?:[^()]|\([^()]*\))+), \1\)").search(t, a)
            mark = env.from_string(t[:a] + "('⟦' ~ " + t[a:ende.end()] + " ~ '⟧')" + t[ende.end():])
            gesehen = {}
            for w, lage, wort in itertools.product(list(werte) + FREMD, lagen(t), ("modus", "stufe", "abbruch") if any(x in t for x in WORTE) else ("modus",)):
                arg = (w, "Aktiv") if werte is MODE else ("Automatik", w)
                aus = rendern(v, *arg, lage, wort)
                if DEUTSCH.search(aus):
                    fehler.append(f"{name} {pfad}: deutscher Wert in der Ausgabe: {aus[:160]!r}")
                for x in re.findall("⟦(.*?)⟧", rendern(mark, *arg, lage, wort)):
                    gesehen.setdefault(w, set()).add(x)
            # „Aktiv“ und „Automatik“ schließen manche Meldungen aus (stufe != 'Aktiv') – alle anderen müssen vorkommen
            for w in list(werte) + FREMD:
                if w not in gesehen and w in ("Aktiv", "Automatik"):
                    continue
                if gesehen.get(w) != {werte.get(w, w)}:
                    fehler.append(f"{name} {pfad} Stelle {nr + 1}: {w!r} → {gesehen.get(w)}, erwartet {werte.get(w, w)!r}")
    stellen += n
    if n != SOLL.get(name[:-8], 0):
        fehler.append(f"{name}: {n} Umsetzungen statt {SOLL.get(name[:-8], 0)} – Meldung geändert? Dann SOLL anpassen")
    if n:
        print(f"{'ok ' if not any(f.startswith(name) for f in fehler) else 'FEHLER'} {name}: {n} Stellen")
for f in dict.fromkeys(fehler):
    print("FEHLER", f)
print(f"{vorlagen} Vorlagen übersetzt, {auswahl} Auswahl-Helfer verfolgt, {stellen} Stellen gerendert, {len(set(fehler))} Fehler")
sys.exit(1 if fehler else 0)
