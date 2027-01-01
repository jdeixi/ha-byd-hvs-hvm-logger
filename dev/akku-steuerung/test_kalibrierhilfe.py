"""Ablauf-Test für blueprints/automation/fronius_akku_kalibrierhilfe.yaml (ohne Home Assistant).

Führt die Kalibrierhilfe in einer kleinen Nachbildung aus (Sekunden-Schritte, Modus „queued“) – zusammen mit Akku,
Wechselrichter und einem vereinfachten Laden & Halten:

- Der Akku entlädt mit der Hauslast (900 W), bei „discharge_limit“ höchstens mit der Entladebegrenzung, und nur
  oberhalb der Notstromreserve; darunter steht er mit genau 0 W (so meldet es byd_hvs: 12 Stillstände in 5 Tagen, 02.12.2026).
- Laden & Halten setzt beim Einschalten die Notstromreserve auf den Ladestand und beim Ausschalten wieder auf 5 %.
  Das Schreiben der Reserve (Web-Zugang) stört Modbus 70 s lang: Schreibbefehle in dieser Zeit hängen. Nach dem Senken
  der Reserve entlädt der Akku erst 3 Minuten später wieder (beides am 02.12.2026 beobachtet).

Aufruf (im Repository): python3 dev/akku-steuerung/test_kalibrierhilfe.py [-v]   (braucht jinja2 und pyyaml)
Andere Fassung (alter oder englischer Blueprint): BP=<datei> python3 dev/akku-steuerung/test_kalibrierhilfe.py
"""
import ast
import functools
import math
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import jinja2
import yaml

BP = os.environ.get("BP") or os.path.join(os.path.dirname(__file__), "../../blueprints/automation/fronius_akku_kalibrierhilfe.yaml")
STOER = 70    # Sekunden Modbus-Störung nach dem Schreiben der Reserve
ANLAUF = 180  # Sekunden, bis der Akku nach dem Senken der Reserve wieder entlädt
LAST = 900    # Hauslast in W
WH = 128      # Wh je % Ladestand


class L(yaml.SafeLoader):
    pass


L.add_constructor("!input", lambda l, n: {"__input__": l.construct_scalar(n)})
D = yaml.load(open(BP, encoding="utf-8"), Loader=L)

STUFE, MERKER, ZULETZT, MODUS, HOLD = ("input_select.akku_kalibrierhilfe", "input_boolean.akku_kalibrierhilfe_eingriff",
                                       "input_datetime.akku_kalibrierhilfe_zuletzt", "input_select.akku_modus", "input_boolean.akku_laden_halten")
STM, LIMIT = "select.steuermodus", "number.entladebegrenzung"


def eingaben(node):
    """Alle Eingaben des Blueprints mit ihrer Vorgabe – so, wie eine bestehende Automation sie ohne Änderung bekommt."""
    out = {}
    for k, v in node.items():
        if isinstance(v, dict) and "input" in v:
            out.update(eingaben(v["input"]))
        elif isinstance(v, dict) and "default" in v:
            out[k] = v["default"]
    return out


VORGABEN = eingaben(D["blueprint"]["input"])


def resolve(x, inputs):
    if isinstance(x, dict) and "__input__" in x:
        return inputs[x["__input__"]]
    if isinstance(x, dict):
        return {k: resolve(v, inputs) for k, v in x.items()}
    if isinstance(x, list):
        return [resolve(v, inputs) for v in x]
    return x


def flt(v, d="__x"):
    try:
        return float(v)
    except (TypeError, ValueError):
        if d == "__x":
            raise
        return d


def rnd(v, p=0, method="common"):
    m = 10 ** int(p)
    x = {"floor": math.floor, "ceil": math.ceil}.get(method, round)(float(v) * m) / m
    return x if int(p) else int(x)


def native(r):
    try:
        v = ast.literal_eval(r.strip())
        return r if isinstance(v, set) else v
    except Exception:
        return r.strip()


env = jinja2.Environment()
env.filters["float"] = flt
env.filters["int"] = lambda v, d=0: int(flt(v, d))
env.filters["round"] = rnd
env.tests["search"] = lambda v, pat: re.search(pat, str(v)) is not None
env.filters["is_number"] = lambda v: not isinstance(v, bool) and str(v).replace(".", "", 1).lstrip("-").isdigit()

def from_json(v):
    """wie Home Assistant vor 2025.7: ohne Ersatzwert, wirft bei ungültigem JSON (B-035) – ein Ersatzwert als
    zweites Argument fällt hier wie dort als TypeError auf"""
    import json
    return json.loads(v)


env.filters["from_json"] = from_json
env.tests["match"] = lambda v, pat: re.match(pat, str(v)) is not None
vorlage = functools.lru_cache(None)(env.from_string)


def zelle(soc):
    """Tiefste Zelle (V) bei kleinem Strom, HVS – Stützstellen aus fronius-gen24/README.md, darunter angenommen."""
    pts = [(0, 3.0), (7, 3.135), (9, 3.15), (18, 3.19), (22, 3.20), (30, 3.22), (100, 3.4)]
    for (a, u), (b, v) in zip(pts, pts[1:]):
        if soc <= b:
            return u + (v - u) * (soc - a) / (b - a)
    return 3.4


class Sim:
    def __init__(self, soc, reserve=5, stufe="Aktiv", hold="off", hold_da=True, t0=None, last=LAST, ereignisse=(), **eingabe):
        self.inputs = {**VORGABEN, "storage_mode_entity": STM, "discharge_limit_entity": LIMIT, **eingabe}
        self.blue = resolve({k: v for k, v in D.items() if k != "blueprint"}, self.inputs)
        self.now = t0 or datetime(2026, 12, 4, 1, 30, tzinfo=timezone.utc)
        self.soc, self.reserve, self.last = float(soc), reserve, last
        self.weg = False  # Akku-Leistung „nicht verfügbar“ (byd_hvs nach einer gescheiterten Abfrage)
        self.st, self.changed, self.merker = {}, {}, []  # merker: (Uhrzeit, on/off) von „Kalibrierhilfe greift ein“
        alt = self.now - timedelta(hours=8)
        for e, v in {STUFE: stufe, MERKER: "off", MODUS: "Automatik", "input_boolean.akku_bremse_eingriff": "off",
                     STM: "auto", LIMIT: "12800", "sensor.byd_towers": "1", "sensor.byd_battery_voltage": "400"}.items():
            self.st[e], self.changed[e] = v, alt
        if hold_da:
            self.st[HOLD], self.changed[HOLD] = hold, alt
        self.zuletzt = self.soc_fertig = None
        self.laeufe = self.gesperrt = 0
        self.ereignisse = {self.um(t): f for t, f in ereignisse}
        self.stoer_bis = self.entlaedt_ab = alt
        self.queue, self.cur = [], None
        self.log, self.notes, self.fehler, self.hing = [], [], [], []  # hing: Modbus-Befehle in der Störung
        self.akku()

    def um(self, hhmm):
        h, m = (int(x) for x in hhmm.split(":"))
        return self.now.replace(hour=h, minute=m, second=20)

    def set(self, e, v):
        if self.st.get(e) != str(v):
            self.st[e], self.changed[e] = str(v), self.now
            if e == STUFE:
                self.queue.append({"id": "einstellung"})
            if e == MERKER:
                self.merker.append((f"{self.now:%H:%M}", v))

    # ---- Laden & Halten (vereinfacht, Ladestand schon am Ziel) ----
    def schreibe_reserve(self, v):
        if v < self.reserve:
            self.entlaedt_ab = self.now + timedelta(seconds=ANLAUF)
        self.reserve = v
        self.stoer_bis = self.now + timedelta(seconds=STOER)

    def halten_an(self):
        self.set(HOLD, "on")
        self.schreibe_reserve(math.ceil(self.soc))

    def halten_aus(self):
        self.set(HOLD, "off")
        self.schreibe_reserve(5)

    # ---- Akku ----
    def akku(self):
        p = 0
        if self.soc > self.reserve and self.now >= self.entlaedt_ab:
            p = min(self.last, float(self.st[LIMIT])) if self.st[STM] == "discharge_limit" else self.last
        self.soc -= p / 3600 / WH
        self.set("sensor.byd_power", "unavailable" if self.weg else p)
        self.st["sensor.byd_state_of_charge"] = f"{self.soc:.1f}"
        self.st["sensor.akku_tiefste_zellspannung"] = f"{zelle(self.soc):.3f}"

    # ---- Vorlagen und Ablauf ----
    def g(self):
        def expand(e):
            return [SimpleNamespace(entity_id=e, state=self.st[e], last_changed=self.changed[e])] if e in self.st else []

        def states(e):
            if e == ZULETZT:
                return (self.zuletzt or self.now.replace(hour=0, minute=0, second=0)).strftime("%Y-%m-%d %H:%M:%S")
            return self.st.get(e, "unknown")

        return dict(states=states, is_state=lambda e, v: self.st.get(e) == v, expand=expand, now=lambda: self.now, none=None,
                    state_attr=lambda e, a: self.zuletzt.timestamp() if e == ZULETZT and self.zuletzt else None,
                    as_timestamp=lambda t: t.timestamp())

    def render(self, t, ctx):
        return native(vorlage(t).render(**ctx)) if isinstance(t, str) and ("{{" in t or "{%" in t) else t

    def run(self, trig):
        ctx = {**self.g(), "trigger": trig}
        for k, v in self.blue["variables"].items():  # wie HA: der Reihe nach, spätere sehen die früheren
            ctx[k] = self.render(v, ctx)
        # Bedingungen der Automation (1.26.0: Takt nur, wenn es etwas zu tun gibt). Ein gesperrter Lauf wird
        # trotzdem einmal ohne Wirkung durchgespielt: Hätte er etwas geändert, ist das ein Fehler.
        if not all(self.render(c["value_template"], ctx) is True for c in self.blue.get("conditions") or []):
            self.gesperrt += 1
            self.leerlauf(ctx)
            return
        self.laeufe += 1
        yield from self.seq(self.blue["actions"], ctx)

    def leerlauf(self, ctx):
        import copy
        cur, self.cur = self.cur, None
        vorher = copy.deepcopy({k: v for k, v in self.__dict__.items() if k != "cur"})
        try:
            for _ in self.seq(self.blue["actions"], dict(ctx)):
                pass
            geaendert = [k for k in ("st", "log", "notes", "merker", "zuletzt", "reserve") if getattr(self, k) != vorher[k]]
        except Exception as e:
            geaendert = [f"{type(e).__name__}: {e}"]
        self.__dict__.update(vorher)
        self.cur = cur
        if geaendert:
            self.fehler.append((self.now, f"Bedingung hat einen Lauf mit Wirkung gesperrt ({', '.join(geaendert)})"))

    def seq(self, seq, ctx):
        for s in seq:
            if "choose" in s:
                for o in s["choose"]:
                    if all(self.render(c["value_template"], ctx) is True for c in o["conditions"]):
                        yield from self.seq(o["sequence"], ctx)
                        break
                else:
                    yield from self.seq(s.get("default") or [], ctx)
            elif "if" in s:
                if all(self.render(c["value_template"], ctx) is True for c in s["if"]):
                    yield from self.seq(s["then"], ctx)
            elif "variables" in s:
                for k, t in s["variables"].items():
                    ctx[k] = self.render(t, ctx)
            elif "delay" in s:
                for _ in range(int(s["delay"]["seconds"])):
                    yield
            elif "action" in s:
                yield from self.action(s, ctx)
            else:
                raise AssertionError("unbekannter Schritt " + str(s))

    def action(self, s, ctx):
        a, ent = s["action"], self.render((s.get("target") or {}).get("entity_id"), ctx)
        data = {k: self.render(v, ctx) for k, v in (s.get("data") or {}).items()}
        if a in ("select.select_option", "number.set_value"):  # Modbus
            if self.now < self.stoer_bis:
                self.hing.append((self.now, ent))
            while self.now < self.stoer_bis:
                yield
            von, bis = getattr(self, "wahl_kaputt", (self.now, self.now))
            if ent == STM and von <= self.now < bis:
                if getattr(self, "wahl_doch", False):  # meldet einen Fehler und stellt doch um
                    self.set(ent, data["option"])
                raise RuntimeError("Steuermodus: Schreiben abgelehnt")
            if ent == LIMIT and self.now < getattr(self, "zahl_kaputt", self.now):
                if s.get("continue_on_error"):  # wie Home Assistant: protokolliert, der Lauf geht weiter
                    return
                raise RuntimeError("Schreiben abgelehnt")
            self.set(ent, data.get("option", data.get("value")))
        elif a in ("input_boolean.turn_on", "input_boolean.turn_off"):
            self.set(ent, a.rsplit("_", 1)[1])
        elif a == "input_datetime.set_datetime" and ent == ZULETZT:
            self.zuletzt, self.soc_fertig = datetime.fromtimestamp(data["timestamp"], timezone.utc), self.soc
        elif a == "logbook.log":
            self.log.append((self.now, data["message"]))
        elif a == "persistent_notification.create":
            self.notes.append((self.now, data["message"]))
        elif a == "homeassistant.save_persistent_states":  # B-251
            assert s.get("continue_on_error") is True and not s.get("target")
            self.gesichert = getattr(self, "gesichert", []) + [(self.now, dict(self.st))]
        else:
            raise AssertionError("unbekannte Aktion " + a)

    def step(self):
        self.now += timedelta(seconds=1)
        self.akku()
        if self.now in self.ereignisse:
            self.ereignisse[self.now](self)
        if self.now.second == 0:
            self.queue.append({"id": "takt"})
        while self.cur or self.queue:
            self.cur = self.cur or self.run(self.queue.pop(0))
            try:
                next(self.cur)
                return
            except StopIteration:
                self.cur = None
            except Exception as e:
                self.fehler.append((self.now, f"{type(e).__name__}: {e}"))
                self.cur = None

    def bis(self, hhmm):
        ende = self.um(hhmm)
        while self.now < ende:
            self.step()
        return self

    def erste(self, v):
        """Uhrzeit des ersten Eingriffs („on“) bzw. Lösens („off“), „–“ = nie."""
        return next((t for t, w in self.merker if w == v), "–")


AUS, AN = Sim.halten_aus, Sim.halten_an
WEG, DA = (lambda s: setattr(s, "weg", True)), (lambda s: setattr(s, "weg", False))
LEER, VOLL = (lambda s: setattr(s, "last", 0)), (lambda s: setattr(s, "last", LAST))


def frei(s):
    """Wechselrichter freigegeben, nichts hängen geblieben, kein Fehler im Lauf."""
    return s.st[MERKER] == "off" and s.st[STM] == "auto" and float(s.st[LIMIT]) == 12800 and not s.hing and not s.fehler


def pruefe(name, sim, ende, check):
    s = sim.bis(ende)
    ok = bool(check(s)) and not any("Bedingung hat" in m for _, m in s.fehler)
    print(f"{'ok ' if ok else 'FEHLER'} {name}: begrenzt {s.erste('on')}, gelöst {s.erste('off')}, "
          f"vollständig {f'{s.zuletzt:%H:%M}' if s.zuletzt else '–'}, Ladestand {s.soc:.0f} %, hängende Modbus-Befehle {len(s.hing)}, "
          f"Läufe {s.laeufe} (gesperrt {s.gesperrt})")
    if not ok or "-v" in sys.argv:
        for t, m in s.log:
            print(f"     {t:%H:%M:%S} {m}")
        for t, m in s.notes:
            print(f"     {t:%H:%M:%S} MELDUNG: {m}")
        for t, m in s.fehler:
            print(f"     {t:%H:%M:%S} ABBRUCH: {m}")
    return ok


def main():
    R = []
    ohne = lambda s: not s.zuletzt and not s.notes and frei(s)  # kein „vollständiger Durchgang“
    nie = lambda s: not s.log and ohne(s)                       # gar kein Eingriff
    voll = lambda s: s.zuletzt and len(s.notes) == 1 and frei(s)

    def gemeldet(s):
        """B-262 (1.79.5): Minuten nach dem Beginn, in denen „nimmt die Entladeleistung nicht an“ gemeldet wurde (Meldung und Logbuch)"""
        an = [s.um(t) - timedelta(seconds=20) for t, w in s.merker if w == "on"]
        text = "nimmt die Entladeleistung nicht an|does not accept the discharge power"
        zeiten = [t for t, m in s.notes if re.search(text, m)]
        assert zeiten == [t for t, m in s.log if re.search(text, m)]
        return [int((t - max(a for a in an if a <= t)).total_seconds() // 60) for t in zeiten]

    # 1) Der gemeldete Fehler. Keine Eingabe gesetzt – so läuft eine bestehende Automation nach dem Aktualisieren.
    R.append(pruefe("Laden & Halten hält 25 % die ganze Nacht", Sim(25, reserve=25, hold="on"), "09:55", nie))
    # 2) Halten beginnt nach 2,5 h Eingriff: lösen (nicht in die Modbus-Störung hinein), aber nicht als Durchgang zählen
    R.append(pruefe("Halten beginnt im Eingriff", Sim(29, ereignisse=[("04:30", AN)]), "09:55",
                    lambda s: ohne(s) and s.erste("off") in ("04:35", "04:36")))
    # 3) Kurz an und wieder aus: Der Akku entlädt erst nach 3 min wieder – auch das ist kein Durchgang
    R.append(pruefe("Halten 3 Minuten an", Sim(29, ereignisse=[("04:30", AN), ("04:33", AUS)]), "04:45",
                    lambda s: not s.zuletzt and s.st[MERKER] == "on" and not s.hing and not s.fehler))
    # 4) Halten endet im Zeitfenster: danach ein normaler Durchgang
    R.append(pruefe("Halten endet um 03:00", Sim(20, reserve=20, hold="on", ereignisse=[("03:00", AUS)]), "09:55",
                    lambda s: voll(s) and s.erste("on") in ("03:05", "03:06")))
    R.append(pruefe("Halten beginnt nach 1 h Eingriff", Sim(29, ereignisse=[("03:00", AN)]), "09:55",
                    lambda s: ohne(s) and s.erste("off") in ("03:05", "03:06")))
    # Reserve steht ohne Laden & Halten auf dem Ladestand (z. B. Reserve nachführen, Entlade-Bremse)
    R.append(pruefe("Reserve = Ladestand von Anfang an", Sim(25, reserve=25), "09:55", nie))
    R.append(pruefe("Reserve kurz nach dem Start erreicht", Sim(29, reserve=24), "09:55",
                    lambda s: ohne(s) and len(s.merker) == 2 and s.erste("off") < "02:45"))
    R.append(pruefe("Nur beobachten, Reserve = Ladestand", Sim(25, reserve=25, stufe="Nur beobachten"), "09:55", nie))
    # kurze Nullwerte beim Entladen (kommen nachts vor, unter 10 min) brechen den Durchgang nicht ab
    R.append(pruefe("Hauslast 5 Minuten weg", Sim(24, ereignisse=[("03:00", LEER), ("03:05", VOLL)]), "09:55",
                    lambda s: voll(s) and len(s.merker) == 2 and s.soc_fertig < 8))
    # Akku-Leistung fehlt: byd_hvs fragt ab Werk alle 10 min ab, eine gescheiterte Abfrage dauert gut 10 min (B-238, 1.79.0)
    R.append(pruefe("Akku-Leistung 11 Minuten weg", Sim(24, ereignisse=[("03:00", WEG), ("03:11", DA)]), "09:55",
                    lambda s: voll(s) and len(s.merker) == 2 and s.soc_fertig < 8))
    R.append(pruefe("Akku-Leistung bleibt weg", Sim(24, ereignisse=[("03:00", WEG)]), "03:40",
                    lambda s: ohne(s) and s.erste("off") in ("03:15", "03:16") and re.search("fehlt seit 15 Minuten|missing for 15 minutes", s.log[-1][1])))
    # Ohne Halten wie bisher
    R.append(pruefe("Durchgang bis unter 3,14 V", Sim(24), "09:55", lambda s: voll(s) and zelle(s.soc_fertig) < 3.14))
    R.append(pruefe("Durchgang bis zur Reserve", Sim(25, reserve=10), "09:55", lambda s: voll(s) and round(s.soc_fertig) == 10))
    R.append(pruefe("Eingabe Laden & Halten geleert", Sim(24, hold_entity=""), "09:55", voll))
    R.append(pruefe("Helfer Laden & Halten fehlt", Sim(24, hold_da=False), "09:55", voll))
    # Nur beobachten: im Halten kein „würde begrenzen“
    R.append(pruefe("Nur beobachten, Halten an", Sim(25, reserve=25, hold="on", stufe="Nur beobachten"), "09:55", nie))
    R.append(pruefe("Nur beobachten, Halten aus", Sim(25, stufe="Nur beobachten", last=200), "05:30",
                    lambda s: len(s.log) == 4 and not s.merker and ohne(s)))
    # B-251 (1.79.0): zweimal gesichert – am Beginn schon mit Merker, bevor die Leistung geschrieben wird, und am Ende
    R.append(pruefe("Beginn und Ende gesichert, der Beginn vor der Leistung", Sim(24), "09:55",
                    lambda s: voll(s) and [g[1][MERKER] for g in getattr(s, "gesichert", [])] == ["on", "off"] and s.gesichert[0][1][LIMIT] == Sim(24).st[LIMIT]))
    # Die Leistung lässt sich beim Beginn nicht schreiben, der Lauf bricht ab (wie nach einem Absturz in den 2 s davor): Der nächste Takt holt
    # es nach, höchstens 10 min lang. Danach zählt der Durchgang nicht, und am Ende bleibt keine Entladebegrenzung stehen
    for bis, zaehlt in (("02:00", True), ("03:00", False), ("10:31", False)):
        for soc in (24, 30):
            kaputt = Sim(soc)
            kaputt.zahl_kaputt = kaputt.um(bis)
            kaputt.ereignisse[kaputt.um("02:15")] = lambda s: setattr(s, "um_viertel", float(s.st[LIMIT]))
            R.append(pruefe(f"Leistung bis {bis} nicht zu schreiben, Beginn bei {soc} %", kaputt, "10:30",
                            lambda s: s.st[STM] == "auto" and s.st[MERKER] == "off" and s.erste("on") != "–" and len(s.fehler) == (1 if zaehlt else 10)
                            and (s.um_viertel < 1500) == zaehlt and bool(s.zuletzt) == (zaehlt and s.erste("off") >= "04:00")
                            and gemeldet(s) == ([] if zaehlt else [11])))
    # Fehlen Akku-Spannung oder Zahl der Türme kurz, bleibt die richtige Begrenzung stehen, und der Durchgang zählt trotzdem
    for ent, wert, tuerme in (("sensor.byd_battery_voltage", "unavailable", 1), ("sensor.byd_battery_voltage", "0", 1), ("sensor.byd_towers", "unavailable", 3), ("sensor.byd_towers", "0", 3)):
        for von, bis in (("02:03", "02:08"), ("03:59", "09:00")):
            weg = Sim(24 if tuerme == 1 else 30)  # mit 3 Türmen begrenzt es das Haus nicht, der Akku ist schneller leer
            weg.st["sensor.byd_towers"] = str(tuerme)
            gut = weg.st[ent]
            weg.grenzen = set()
            weg.ereignisse[weg.um(von)] = lambda s, e=ent, w=wert: s.st.__setitem__(e, w)
            weg.ereignisse[weg.um(bis)] = lambda s, e=ent, g=gut: s.st.__setitem__(e, g)
            weg.ereignisse[weg.um("02:10")] = lambda s: s.grenzen.add(float(s.st[LIMIT]))
            R.append(pruefe(f"{ent} {wert} von {von} bis {bis}, Türme {tuerme}", weg, "09:55",
                            lambda s, n=tuerme: voll(s) and s.grenzen == {n * 1.7 * 400 // 100 * 100}))
    # Die Leistung steht beim Lösen schon wieder oben, erst dann scheitert „auto“: Der nächste Takt löst, und der Durchgang zählt trotzdem
    halb = Sim(24)
    halb.wahl_kaputt = (halb.um("04:44"), halb.um("04:45"))
    R.append(pruefe("„auto“ beim Lösen einmal nicht zu schreiben", halb, "09:55",
                    lambda s: s.st[STM] == "auto" and s.st[MERKER] == "off" and s.zuletzt and s.zuletzt.strftime("%H:%M") == "04:45" and len(s.fehler) == 1))
    # Strom je Turm während des Durchgangs gesenkt: Er war begrenzt und zählt
    werte = "input_text.akku_kalibrierhilfe_werte"
    strom = Sim(24)
    strom.st[werte] = '{"i": 1.7}'
    strom.ereignisse[strom.um("03:00")] = lambda s: s.st.__setitem__(werte, '{"i": 0.5}')
    R.append(pruefe("Strom je Turm um 03:00 auf 0,5 A gesenkt", strom, "09:55", voll))
    # Ohne Sensor für die Türme: Die Leistung wird trotzdem nachgeschrieben
    ohne_t = Sim(30)
    del ohne_t.st["sensor.byd_towers"]
    ohne_t.zahl_kaputt = ohne_t.um("02:00")
    ohne_t.ereignisse[ohne_t.um("02:15")] = lambda s: setattr(s, "um_viertel", float(s.st[LIMIT]))
    R.append(pruefe("Sensor für die Türme fehlt, Leistung erst im zweiten Anlauf", ohne_t, "09:55",
                    lambda s: s.um_viertel == 600 and s.st[STM] == "auto" and s.st[MERKER] == "off" and bool(s.zuletzt) and s.erste("off") >= "06:00" and len(s.fehler) == 1))
    # Absturz in den 2 s vor der Leistung: Nach dem Neustart zählt jedes „seit wann“ neu. Nachgeschrieben wird trotzdem beim nächsten Takt
    neu = Sim(24)
    neu.zahl_kaputt = neu.um("02:00")
    neu.ereignisse[neu.um("02:00")] = lambda s: s.changed.update({e: s.now for e in s.changed})
    neu.ereignisse[neu.um("02:02")] = lambda s: setattr(s, "um_zwei", float(s.st[LIMIT]))
    R.append(pruefe("Neustart gleich nach dem Beginn: Leistung im nächsten Takt nachgeschrieben", neu, "09:55",
                    lambda s: s.um_zwei == 600 and s.st[STM] == "auto" and s.st[MERKER] == "off" and bool(s.zuletzt)))
    # Laden & Halten beginnt, bevor nachgeschrieben ist: nicht mehr schreiben, nur lösen
    dazu = Sim(24, ereignisse=[("02:03", AN)])
    dazu.zahl_kaputt = dazu.um("02:03")
    dazu.ereignisse[dazu.um("02:07")] = lambda s: setattr(s, "um_sieben", float(s.st[LIMIT]))
    R.append(pruefe("Halten beginnt vor dem Nachschreiben", dazu, "03:00", lambda s: s.um_sieben == 12800 and s.st[STM] == "auto" and s.st[MERKER] == "off" and not s.zuletzt))
    # B-262: Laden & Halten beginnt in der 11. Minute, oder die Leistung kommt nach 9 Minuten doch an: keine Meldung
    for name, ab, was in (("Halten beginnt nach 9 min", "10:31", [("02:09", AN)]), ("Leistung kommt beim letzten Versuch nach 9 min an", "02:08", [])):
        spaet = Sim(24, ereignisse=was)
        spaet.zahl_kaputt = spaet.um(ab)
        R.append(pruefe(f"{name}: keine Meldung über die Entladeleistung", spaet, "03:30", lambda s: s.erste("on") != "–" and gemeldet(s) == []))
    # Neustart nach 5 min: Die Zeit zählt neu, gemeldet wird trotzdem nur einmal
    neu2 = Sim(24)
    neu2.zahl_kaputt = neu2.um("10:31")
    neu2.ereignisse[neu2.um("02:05")] = lambda s: s.changed.update({e: s.now for e in s.changed})
    R.append(pruefe("Neustart nach 5 min, Leistung nie zu schreiben: eine Meldung", neu2, "10:30", lambda s: gemeldet(s) == [16] and s.st[STM] == "auto" and s.st[MERKER] == "off"))
    # B-315 (1.80.4): Das Umstellen auf die Entladebegrenzung meldet einen Fehler. Stellt der Wechselrichter doch um, darf die Begrenzung nicht stehen
    # bleiben; stellt er nicht um, folgt nach 1 h ein neuer Versuch
    for doch in (True, False):
        wahl = Sim(24 if doch else 40)  # bei 40 % beginnt es um 02:55
        wahl.wahl_kaputt, wahl.wahl_doch = (wahl.um("01:59"), wahl.um("02:01")) if doch else (wahl.um("02:54"), wahl.um("02:56")), doch
        wahl.ereignisse[wahl.um("02:20" if doch else "03:20")] = lambda s: setattr(s, "um_20", (s.st[STM], float(s.st[LIMIT]), s.st[MERKER]))
        soll = ("discharge_limit", 600.0, "on") if doch else ("auto", 12800.0, "off")
        R.append(pruefe(f"Umstellen meldet Fehler, der Wechselrichter stellt {'doch' if doch else 'nicht'} um", wahl, "10:30",
                        lambda s, soll=soll: s.um_20 == soll and s.st[STM] == "auto" and s.st[MERKER] == "off" and bool(s.zuletzt) and len(s.fehler) == 1
                        and len([1 for _, w in s.merker if w == "on"]) == (1 if soll[2] == "on" else 2)))
    print(f"\n{sum(R)}/{len(R)} Abläufe ok")
    return 0 if all(R) else 1


if __name__ == "__main__":
    print(f"Blueprint: {os.path.basename(BP)} ({'mit' if 'hold_entity' in VORGABEN else 'ohne'} Eingabe Laden & Halten)")
    sys.exit(main())
