"""Ablauf-Test für blueprints/automation/akku_wochenbericht.yaml (ohne Home Assistant).

Spielt Logbuch-Einträge, Ladestand-Änderungen, Kalibrierungen und Moduswechsel einer Woche durch und prüft die
Zählerstände im Merker, die Vorab-Bedingung (zählt der Lauf überhaupt?) und die Meldung am Berichtstag.

Wie Home Assistant: Vorlagen-Ergebnisse werden in Zahlen, Listen und Wörterbücher umgewandelt; ein Wörterbuch behält
dabei seinen Text (str() gibt das JSON zurück, wie HAs ResultWrapper), to_json schreibt kompakt (orjson).

Aufruf (im Repository): python3 dev/akku-steuerung/test_wochenbericht.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Englischer Blueprint: WB=<datei> python3 dev/akku-steuerung/test_wochenbericht.py
"""
import functools
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HIER, "test_laden_halten.py"), encoding="utf-8") as f:
    kern, marke, _ = f.read().partition("\nclass Sim:")  # nur Vorlagen-Umgebung und Hilfen
assert marke, "test_laden_halten.py ist anders aufgebaut als erwartet"
__file__ = os.path.join(HIER, "test_laden_halten.py")
exec(compile(kern, __file__, "exec"))
env.filters["to_json"] = lambda v: json.dumps(v, separators=(",", ":"), ensure_ascii=False)
env.filters["from_json"] = json.loads  # wie Home Assistant: ein Argument, wirft bei ungültigem JSON (B-035)
env.tests["match"] = lambda v, pat, ignorecase=False: re.match(pat, str(v), re.I if ignorecase else 0) is not None
env.filters["regex_replace"] = lambda v, find="", replace="", ignorecase=False: re.sub(find, replace, str(v), flags=re.I if ignorecase else 0)
env.filters["regex_findall"] = lambda v, find="", ignorecase=False: re.findall(find, str(v), re.I if ignorecase else 0)
env.tests["search"] = lambda v, pat, ignorecase=False: re.search(pat, str(v), re.I if ignorecase else 0) is not None
env.from_string = functools.lru_cache(None)(env.from_string)

DATEI = os.environ.get("WB") or os.path.join(HIER, "../../blueprints/automation/akku_wochenbericht.yaml")
WBY = yaml.load(open(DATEI, encoding="utf-8"), Loader=L)
EIN = vorgaben(WBY["blueprint"]["input"])
EIN["price_entities"] = ["sensor.strompreis"]
EIN["notify_actions"] = [{"action": "notify.handy", "data": {"title": "{{ title }}", "message": "{{ message }}", "anlass": "{{ anlass }}", "url": "{{ url }}"}}]
EIN["dashboard_url"] = "/akku/steuerung"
BLUE = resolve({k: v for k, v in WBY.items() if k != "blueprint"}, EIN)
MEMO, SOC, MODUS, KAL = EIN["memo_entity"], EIN["soc_entity"], EIN["mode_entity"], EIN["calibration_entity"]
STUFEN = EIN["stage_entities"]
BREMSE, ENTLADE, VOLL = "input_select.akku_lade_bremse", "input_select.akku_entlade_bremse", "input_select.akku_vollladen"
SPITZEN = "input_select.akku_lastspitzen"
ZEIT = BLUE["triggers"][-1]["at"]


class WDict(dict):  # HA: Ergebnis-Wörterbuch, str() = ursprünglicher Text
    def __init__(self, v, src):
        super().__init__(v)
        self.src = src

    def __str__(self):
        return self.src


def ha(r):
    v = native(r)
    return WDict(v, r.strip()) if isinstance(v, dict) else v


class Sim:
    def __init__(self, t0, memo="", nacht=True, soc=3, modus="Automatik"):
        self.now = t0
        self.st = {MEMO: memo, SOC: str(soc), MODUS: modus, KAL: "2026-12-02T20:06:17+00:00", "sun.sun": "below_horizon" if nacht else "above_horizon",
                   "sensor.strompreis": "0.2191", BREMSE: "Nur beobachten", ENTLADE: "Aktiv", VOLL: "Aktiv"}
        self.attrs = {"sensor.strompreis": {"unit_of_measurement": "EUR/kWh"}, BREMSE: {"friendly_name": "Akku Lade-Bremse"},
                      ENTLADE: {"friendly_name": "Akku Entlade-Bremse"}, VOLL: {"friendly_name": "Akku Vollladen"}}
        self.notes, self.laeufe, self.fehler = [], 0, []

    def g(self, trig):
        return dict(states=lambda e: self.st.get(e, "unknown"), is_state=lambda e, v: self.st.get(e) == v,
                    state_attr=lambda e, a: self.attrs.get(e, {}).get(a), now=lambda: self.now, trigger=trig)

    def render(self, t, ctx):
        if isinstance(t, str) and ("{{" in t or "{%" in t):
            return ha(env.from_string(t).render(**ctx))
        return t

    def run(self, trig):
        ctx = self.g(trig)
        for k, v in BLUE["variables"].items():
            ctx[k] = self.render(v, ctx)
        if not all(self.cond(c, ctx) for c in BLUE["conditions"]):
            return False
        self.laeufe += 1
        try:
            self.seq(BLUE["actions"], ctx)
        except Stop:
            pass
        return True

    def cond(self, c, ctx):
        assert c["condition"] == "template", c
        return self.render(c["value_template"], ctx) is True

    def seq(self, seq, ctx):
        for step in seq:
            if "choose" in step:
                for opt in step["choose"]:
                    if all(self.cond(c, ctx) for c in opt["conditions"]):
                        self.seq(opt["sequence"], ctx)
                        break
                else:
                    self.seq(step.get("default") or [], ctx)
            elif "if" in step:
                self.seq(step["then"] if all(self.cond(c, ctx) for c in step["if"]) else step.get("else") or [], ctx)
            elif "variables" in step:
                for k, v in step["variables"].items():
                    ctx[k] = self.render(v, ctx)
            elif "condition" in step:
                if not self.cond(step, ctx):
                    raise Stop()
            elif "action" in step:
                a, data = step["action"], {k: self.render(v, ctx) for k, v in (step.get("data") or {}).items()}
                if a == "input_text.set_value":
                    v = str(data["value"])
                    if len(v) > 255:
                        self.fehler.append(("zu lang", v))
                    self.st[step["target"]["entity_id"]] = v
                elif a.startswith("notify.") or a == "persistent_notification.create":
                    self.notes.append(data)
                else:
                    raise AssertionError("unbekannte Aktion " + a)
            else:
                raise AssertionError("unbekannter Schritt " + str(step))

    # ---- Auslöser ----
    def log(self, eid, msg):
        return self.run({"id": "log", "platform": "event", "event": {"data": {"name": "x", "message": msg, "entity_id": eid}}})

    def setze(self, eid, neu, tid):
        alt = self.st.get(eid)
        self.st[eid] = str(neu)
        return self.run({"id": tid, "platform": "state", "entity_id": eid, "from_state": St(state=alt) if alt is not None else None,
                         "to_state": St(state=str(neu))})

    def modus(self, neu):  # Moduswechsel löst wie im Blueprint „netz“ (nach) und „netzende“ (von „Laden aus Netz“) aus
        alt = self.st[MODUS]
        for t in BLUE["triggers"]:
            if t.get("entity_id") == MODUS and t.get("to", neu) == neu and t.get("from", alt) == alt and alt != neu:
                self.st[MODUS] = alt
                self.setze(MODUS, neu, t["id"])
        self.st[MODUS] = neu

    def soc(self, x):
        return self.setze(SOC, x, "soc")

    def bericht(self):
        return self.run({"id": "bericht", "platform": "time"})

    def memo(self):
        t = self.st[MEMO]
        return json.loads(t) if t.startswith("{") else {}


def tag(m, i, h=12, mi=0):  # 2026-12-07 ist ein Montag
    return datetime(2026, 12, 7 + i, h, mi, tzinfo=timezone.utc)


ERG = []
WAHL = [a for a in sys.argv[1:] if not a.startswith("-")]


def fall(name, fn):
    if WAHL and not any(w.lower() in name.lower() for w in WAHL):
        return
    try:
        ok, msg = fn()
    except Exception as e:  # Vorlagenfehler o. Ä.
        import traceback
        ok, msg = False, f"{type(e).__name__}: {e}"
        if "-v" in sys.argv:
            traceback.print_exc()
    print(f"{'ok ' if ok else 'FEHLER'} {name}: {msg}")
    ERG.append(bool(ok))


# 1) Einordnung wie im Prüfstand: Eingriff, „würde“, Warnung; anderes und fremde Stufen zählen nicht (und laufen nicht)
def f1():
    s = Sim(tag(0, 1))
    r = [s.log(ENTLADE, "bremst: tiefste Zelle 2.98 V – Reserve auf 4 % (vorher 5 %)"),
         s.log(BREMSE, "würde auf 1800 W bremsen (nur beobachtet)"),
         s.log(VOLL, "Achtung: Ladeleistung ließ sich nicht setzen"),
         s.log(VOLL, "fällig (seit 14 Tagen nicht voll), ausgesetzt bis 08.12. 22:30"),
         s.log("input_select.fremd", "bremst: irgendwas"),
         s.log(ENTLADE, "brakes: lowest cell 2.98 V")]  # zweiter Eingriff am selben Tag
    m = s.memo().get("f", {})
    i = {e: str(STUFEN.index(e)) for e in (ENTLADE, BREMSE, VOLL)}
    soll = {i[ENTLADE]: 2 ** 1, i[BREMSE]: 2 ** 1 * 128, i[VOLL]: 2 ** 1 * 16384}
    return r == [True, True, True, False, False, True] and m == soll and not s.fehler, f"läuft {r}, Merker f={m}"


fall("Einordnung der Logbuch-Einträge", f1)


# 1b) B-204: Lastspitzen ausgeschaltet, während sie begrenzen: „begrenzt nicht mehr …“ ist das Ende, kein Eingriff. Beginnt die
# Begrenzung am Montag und endet am Dienstag so, bleibt es bei einem Tag – deutsch wie englisch
def f1b():
    erg = []
    for an, aus in (("begrenzt das Laden aus dem Netz: 5000 → 2400 W · Netzbezug 6900 W, Obergrenze 4300 W", "begrenzt nicht mehr · Netz-Ladeleistung wieder 5000 W"),
                    ("limits charging from the grid: 5000 → 2400 W · grid import 6900 W, limit 4300 W", "no longer limiting · grid charging power back to 5000 W")):
        s = Sim(tag(0, 0, 23))
        a = s.log(SPITZEN, an)
        s.now = tag(0, 1, 1)
        b = s.log(SPITZEN, aus)
        erg.append((a, b, s.memo().get("f"), s.fehler))
    soll = (True, False, {str(STUFEN.index(SPITZEN)): 2 ** 0}, [])  # nur das Bit des Montags
    return erg == [soll, soll], f"deutsch {erg[0]}, englisch {erg[1]}"


fall("Lastspitzen: „begrenzt nicht mehr“ zählt nicht", f1b)


# 2) Tage zählen, nicht Einträge: Mo, Mo, Mi → 2 Tage
def f2():
    s = Sim(tag(0, 0))
    for d, h in ((0, 1), (0, 5), (2, 3)):
        s.now = tag(0, d, h)
        s.log(ENTLADE, "bremst: …")
    v = s.memo()["f"][str(STUFEN.index(ENTLADE))]
    return v == 1 + 4, f"Bits {v:b}"


fall("Tage statt Einträge", f2)


# 3) Nachladen durch den Wechselrichter nachts (3 → 4 → 5 %, 15 min Abstand): 1×, 2 × 128 Wh, Kosten
def f3():
    s = Sim(tag(0, 5, 22, 13))
    a = s.soc(4)
    s.now = tag(0, 5, 22, 28)
    b = s.soc(5)
    s.now = tag(0, 5, 23, 0)
    c = s.soc(4)  # fällt: zählt nicht
    m = s.memo()
    ok = (a, b, c) == (True, True, False) and m.get("n") == 1 and m.get("nk") == 256 and m.get("c") == 56 and "l" not in m
    return ok, f"läuft {(a, b, c)}, Merker {m}"


fall("Nachladen nachts", f3)


# 4) tagsüber steigt der Ladestand durch die Sonne: kein Lauf; mit PV-Sensor unter 50 W zählt es als Nacht
def f4():
    s = Sim(tag(0, 2), nacht=False)
    a = s.soc(4)
    s.st["sensor.pv"] = "20"
    alt = BLUE["variables"]["nacht"]
    try:
        EIN2 = dict(EIN, pv_entities=["sensor.pv"])
        BLUE["variables"]["pv_entities"] = EIN2["pv_entities"]
        b = s.soc(5)
    finally:
        BLUE["variables"]["pv_entities"] = EIN["pv_entities"]
    return (a, b) == (False, True) and s.memo().get("n") == 1, f"Sonne {a}, PV 20 W {b}, Merker {s.memo()}"


fall("tagsüber nicht, PV unter 50 W schon", f4)


# 5) Laden aus Netz: Modus wechselt (1×), Ladestand 10 → 60 % in Schritten, auch tagsüber
def f5():
    s = Sim(tag(0, 3, 13), nacht=False, soc=10)
    s.modus("Laden aus Netz")
    for x in range(11, 61):
        s.soc(x)
    s.modus("Automatik")
    m = s.memo()
    return m.get("l") == 1 and m.get("lk") == 6400 and m.get("c") == 50 * 28 and "n" not in m, f"Merker {m}"


fall("Laden aus Netz", f5)


# 5b) B-169 (1.73.0): Der Akku meldet den letzten Schritt oft erst Sekunden nach „Automatik“ – das ist noch Netzladen, kein
#     Nachladen durch den Wechselrichter. Das gilt 2 Minuten lang und nur nach „Laden aus Netz“, nicht nach „Entladen“.
def f5b():
    s = Sim(tag(0, 3, 23), soc=98)
    s.modus("Laden aus Netz")
    s.soc(99)
    s.now += timedelta(minutes=5)
    s.modus("Automatik")
    s.now += timedelta(seconds=19)
    s.soc(100)
    m1 = s.memo()
    s.now += timedelta(seconds=101)  # genau 2 Minuten nach dem Wechsel
    s.soc(99)
    s.soc(100)
    m2 = s.memo()
    return m1.get("lk") == 256 and "n" not in m1 and m2.get("lk") == 256 and m2.get("n") == 1 and m2.get("nk") == 128, f"nach 19 s {m1}, nach 2 min {m2}"


fall("letzter Schritt kurz nach „Automatik“ ist noch Netzladen", f5b)


def f5c():
    s = Sim(tag(0, 3, 13), nacht=False, soc=80)
    s.modus("Laden aus Netz")
    s.modus("Automatik")
    s.now += timedelta(seconds=30)
    a = s.soc(81)
    s.now += timedelta(seconds=100)
    b = s.soc(82)
    m = s.memo()
    return (a, b) == (True, False) and m.get("lk") == 128 and "n" not in m, f"läuft {(a, b)}, Merker {m}"


fall("… auch tagsüber, danach zählt die Sonne nicht", f5c)


def f5d():
    aus = []
    for nacht in (False, True):  # „Entladen“ → „Automatik“, danach steigt der Ladestand
        s = Sim(tag(0, 3, 13), nacht=nacht, soc=50)
        s.modus("Entladen")
        s.now += timedelta(minutes=5)
        s.modus("Automatik")
        s.now += timedelta(seconds=30)
        aus.append((s.soc(51), s.memo().get("lk"), s.memo().get("n")))
    s = Sim(tag(0, 3, 13), nacht=False, soc=50)  # „Laden aus Netz“ → „Entladen“: Anstieg im Entladen ist kein Netzladen
    s.modus("Laden aus Netz")
    s.modus("Entladen")
    s.now += timedelta(seconds=30)
    aus.append((s.soc(51), s.memo().get("lk"), s.memo().get("n")))
    return aus == [(False, None, None), (True, None, 1), (False, None, None)], f"am Tag, nachts, im Entladen: {aus}"


fall("nach „Entladen“ kein Netzladen", f5d)


# 5e) B-196: PV-Sensor in kW oder MW – Sonnenladung zählt nicht als Netzladung; unter 50 W zählt sie wie bei W
def f5e():
    r = {}
    for unit, tags, abends in (("W", "3200", "20"), ("kW", "3.2", "0.02"), ("MW", "0.0032", "0.00002"), (None, "3200", "20")):
        pv = BLUE["variables"]["pv_entities"]
        BLUE["variables"]["pv_entities"] = ["sensor.pv"]
        try:
            for wert, w in ((tags, "Sonne"), (abends, "Abend")):
                s = Sim(tag(0, 0), nacht=False, soc=55)
                s.st["sensor.pv"] = wert
                s.attrs["sensor.pv"] = {"unit_of_measurement": unit} if unit else {}
                r[unit, w] = s.soc(56)
        finally:
            BLUE["variables"]["pv_entities"] = pv
    return all(v == (w == "Abend") for (_, w), v in r.items()), f"zählt: {r}"


fall("PV-Leistung in W, kW, MW", f5e)


# 6) Kalibrierung: jede Änderung des Sensors zählt; nach „nicht verfügbar“ (Neustart) nicht
def f6():
    s = Sim(tag(0, 3))
    a = s.setze(KAL, "2026-12-09T19:48:53+00:00", "kal")
    b = s.setze(KAL, "unavailable", "kal")
    c = s.setze(KAL, "2026-12-09T19:48:53+00:00", "kal")
    d = s.setze(KAL, "2026-12-10T21:00:00+00:00", "kal")
    return (a, b, c, d) == (True, False, False, True) and s.memo().get("k") == 2, f"läuft {(a, b, c, d)}, Merker {s.memo()}"


fall("Kalibrierungen", f6)


# 7) Bericht am Montag 09:00: Meldung mit allem, Link auf den Prüfstand, danach neu gezählt; am Dienstag nichts
def f7():
    s = Sim(tag(0, 0))
    for d, eid, msg in ((0, ENTLADE, "bremst: …"), (1, ENTLADE, "bremst: …"), (1, BREMSE, "würde bremsen (nur beobachtet)"),
                        (2, BREMSE, "würde bremsen (nur beobachtet)"), (3, BREMSE, "würde bremsen (nur beobachtet)"), (4, VOLL, "Achtung: …")):
        s.now = tag(0, d, 2)
        s.log(eid, msg)
    s.now = tag(0, 5, 22, 13)
    s.soc(4)
    s.soc(5)
    s.setze(KAL, "2026-12-11T19:48:53+00:00", "kal")
    s.now = tag(0, 7, 9)  # Montag darauf
    s.now = s.now.replace(hour=int(ZEIT[:2]), minute=int(ZEIT[3:5]))
    a = s.bericht()
    n = s.notes[0] if s.notes else {}
    msg = str(n.get("message", ""))
    nach = s.memo()
    s.now = tag(0, 8, 9)
    b = s.bericht()
    zeilen = msg.split("\n")
    ok = (a and not b and n.get("anlass") == "woche" and n.get("url") == "/akku/steuerung?aks=rev" and len(zeilen) == 6
          and re.search(r"Entlade-Bremse: (an 2 Tagen eingegriffen|stepped in on 2 days)", msg)
          and re.search(r"Lade-Bremse: (hätte an 3 Tagen|would have stepped in on 3 days)", msg)
          and re.search(r"Vollladen: (Warnung an 1 Tag|warning on 1 day)", msg)
          and re.search(r"(1× selbst kalibriert|calibrated itself 1×)", msg)
          and re.search(r"0[,.]3 kWh", msg) and list(nach) == ["s"] and len(s.notes) == 1)
    return bool(ok), f"Bericht {a}, Dienstag {b}, Merker danach {nach}, Meldung: {zeilen}"


fall("Bericht am Berichtstag", f7)


# 8) Woche ohne Ereignis: keine Meldung, aber neu gezählt
def f8():
    s = Sim(tag(0, 7, 9), memo='{"s":1796000000}')
    s.now = s.now.replace(hour=int(ZEIT[:2]), minute=int(ZEIT[3:5]))
    a = s.bericht()
    return a and not s.notes and list(s.memo()) == ["s"], f"lief {a}, Meldungen {len(s.notes)}"


fall("leere Woche – keine Meldung", f8)


# 9) Merker passt in 255 Zeichen, auch wenn alle Automatiken an allen Tagen alles hatten
def f9():
    s = Sim(tag(0, 0))
    for d in range(7):
        s.now = tag(0, d, 1)
        for e in STUFEN:
            s.attrs.setdefault(e, {"friendly_name": "Akku " + e.split(".")[1]})
            for msg in ("bremst: x", "würde (nur beobachtet)", "Achtung: x"):
                s.log(e, msg)
        s.soc(int(float(s.st[SOC])) + 1)
        s.modus("Laden aus Netz")
        s.soc(int(float(s.st[SOC])) + 1)
        s.modus("Automatik")
        s.setze(KAL, f"2026-12-{7 + d}T19:48:53+00:00", "kal")
    t = s.st[MEMO]
    return len(t) <= 255 and not s.fehler and all(v == 127 * (1 + 128 + 16384) for v in s.memo()["f"].values()), f"{len(t)} Zeichen: {t}"


fall("Merker höchstens 255 Zeichen", f9)

print(f"\n{sum(ERG)}/{len(ERG)} Abläufe ok")
sys.exit(0 if all(ERG) else 1)
