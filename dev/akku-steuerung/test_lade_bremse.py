"""Ablauf-Test für fronius_akku_lade_bremse.yaml (ohne Home Assistant), ab 1.79.0 (B-251: Absturz von Home Assistant).

Die Automation läuft in Sekunden-Schritten gegen eine einfache Anlage: PV, Haus, Akku und ein Wechselrichter mit Steuermodus und
PV-Ladebegrenzung. Die Spannung der höchsten Zelle ist vorgegeben. Stürzt Home Assistant ab, steht danach in den Helfern der zuletzt
gesicherte Stand; der Wechselrichter behält seinen. Werte sind erfunden. Der Kern kommt aus test_lade_grenze.py.

Aufruf (im Repository): python3 dev/akku-steuerung/test_lade_bremse.py   (braucht jinja2 und pyyaml)
Englischer oder alter Blueprint: LB=<datei> python3 dev/akku-steuerung/test_lade_bremse.py
"""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HIER, "test_lade_grenze.py"), encoding="utf-8") as f:
    kern, marke, _ = f.read().partition("\ndef alte_fassung")  # nur die Nachbildung, nicht die Abläufe
assert marke, "test_lade_grenze.py ist anders aufgebaut als erwartet"
__file__ = os.path.join(HIER, "test_lade_grenze.py")
exec(compile(kern, __file__, "exec"))

LB = os.environ.get("LB") or os.path.join(HIER, "../../blueprints/automation/fronius_akku_lade_bremse.yaml")
ZELLE, LEIST, SOC, NR, JE = "sensor.zelle", "sensor.leistung", "sensor.soc", "sensor.nummer", "sensor.je_modul"
STUFE, START, FREI, MINP, GRENZE, EINGRIFF = "input_select.bremse", "input_number.start", "input_number.frei", "input_number.minp", "input_number.grenze", "input_boolean.eingriff"
MODUS, LG, LG_MERKER, WR, ZAHL = "input_select.modus", "input_select.lade_grenze", "input_text.lade_grenze", "select.steuer", "number.pv_grenze"
EIN_LB = dict(cell_max_entity=ZELLE, power_entity=LEIST, soc_entity=SOC, cell_max_no_entity=NR, cells_per_module_entity=JE, brake_mode_entity=STUFE,
              brake_start_entity=START, brake_release_entity=FREI, brake_min_power_entity=MINP, brake_limit_entity=GRENZE, brake_active_entity=EINGRIFF,
              mode_entity=MODUS, cap_mode_entity=LG, cap_memo_entity=LG_MERKER, storage_mode_entity=WR, pv_limit_entity=ZAHL)
d = yaml.load(open(LB, encoding="utf-8").read(), Loader=L)
eingaben = {}
for k, v in d["blueprint"]["input"].items():  # auch Eingaben in Abschnitten
    eingaben.update(v["input"] if "input" in v else {k: v})
assert set(EIN_LB) <= set(eingaben), sorted(set(EIN_LB) - set(eingaben))
BP_LB = resolve({k: v for k, v in d.items() if k != "blueprint"}, {**vorgaben(d["blueprint"]["input"]), **EIN_LB})
R = []


class Anlage:
    """zelle: Funktion(anlage) → V; absturz: Sekunde; aus: so lange ist Home Assistant weg; takt15: Sekunde im Viertel, in der es selbst sichert"""
    r, roh, wahr, seq = Welt.r, Welt.roh, Welt.wahr, Welt.seq

    def __init__(self, zelle, pv=10500, haus=500, absturz=None, aus=60, takt15=None, **st):
        self.t, self.pv, self.haus, self.zelle, self.absturz, self.aus, self.takt15 = 0, pv, haus, zelle, absturz, aus, takt15
        self.z, self.log, self.schreib, self.gesichert, self.lauf, self.offen, self.davor = {}, [], [], [], None, [], None
        for e, v in {ZELLE: "3.40", LEIST: "0", SOC: "80", NR: "16", JE: "32", STUFE: "Aktiv", START: "3.45", FREI: "3.37", MINP: "1800", GRENZE: "0.0", EINGRIFF: "off",
                     MODUS: "Automatik", LG: "Aus", LG_MERKER: "", WR: "auto", ZAHL: "12800.0", **st}.items():
            self.setze(e, v)
        self.glob = dict(states=Zustaende(self), now=lambda: self.jetzt, is_state=lambda e, v: self.z[e].state == v, none=None,
                         state_attr=lambda e, a: {(ZAHL, "max"): 12800, (LEIST, "unit_of_measurement"): "W"}.get((e, a)))
        self.states = self.glob["states"]
        self.platte = self.stand()

    jetzt = property(lambda self: T0 + timedelta(seconds=self.t))
    grenze = property(lambda self: float(self.z[ZAHL].state) if self.z[WR].state == "pv_charge_limit" else 99999)

    def stand(self):
        return {e: z.state for e, z in self.z.items() if e.startswith("input_")}

    def zustand(self, e):
        return self.z[e]

    def setze(self, e, v):
        if e not in self.z or self.z[e].state != str(v):
            self.z[e] = St(state=str(v), last_changed=self.jetzt, last_reported=self.jetzt)

    def aktion(self, a, ziel, data, ctx):
        if a == "logbook.log":
            self.log.append((self.t, " ".join(self.roh(data["message"], ctx).split())))
        elif a in ("input_boolean.turn_on", "input_boolean.turn_off"):
            self.setze(ziel, a[-2:].replace("ff", "off"))
        elif a == "input_number.set_value":
            self.setze(ziel, float(self.r(data["value"], ctx)))
        elif a in ("number.set_value", "select.select_option"):
            v = float(self.r(data["value"], ctx)) if "value" in data else self.r(data["option"], ctx)
            self.setze(ziel, v)
            self.schreib.append((self.t, v))
        elif a == "homeassistant.save_persistent_states":
            self.platte = self.stand()
            self.gesichert.append(self.t)
        else:
            raise AssertionError(f"unbekannt: {a} {ziel}")

    def start(self, kennung):
        ctx = {**self.glob, "trigger": St(id=kennung)}
        for k, v in BP_LB["variables"].items():
            ctx[k] = self.r(v, ctx)
        if self.wahr(BP_LB["conditions"], ctx):
            self.lauf = self.seq(BP_LB["actions"], ctx)

    def bis(self, dauer):
        while self.t < dauer:
            if self.t == self.absturz:
                self.davor, self.lauf = self.grenze, None
                self.t += self.aus
                for e in self.z:  # nach dem Start beginnt „seit wann“ überall neu
                    self.z[e] = St(state=self.platte.get(e, self.z[e].state), last_changed=self.jetzt, last_reported=self.jetzt)
                self.start("start")
            self.setze(ZELLE, "%.3f" % self.zelle(self))
            self.setze(LEIST, -round(min(self.pv - self.haus, self.grenze)))
            if self.takt15 is not None and self.t % 900 == self.takt15:
                self.platte = self.stand()
            if self.lauf is None and self.t % 30 == 0:
                self.start("takt")
            try:
                if self.lauf:
                    next(self.lauf)
            except (StopIteration, Stop):
                self.lauf = None
            self.t += 1
        return self


def fall(name, ok, a=None, mehr=""):
    R.append(bool(ok))
    print(f"{'ok    ' if ok else 'FEHLER'} {name}{' – ' + str(mehr) if mehr else ''}")
    if a and not ok:
        print("       geschrieben:", a.schreib[:14], "| gesichert:", a.gesichert, "| Eingriff", a.z[EINGRIFF].state, "Grenze", a.z[GRENZE].state, "| Logbuch:", a.log[-2:])


frei = lambda a: a.z[WR].state == "auto" and a.z[EINGRIFF].state == "off" and float(a.z[GRENZE].state) == 0
zahlen = lambda a: [v for _, v in a.schreib if isinstance(v, float)]

a = Anlage(lambda a: 3.46 if a.t < 900 else 3.30).bis(1800)
fall("bremst in Stufen bis zur Mindestleistung, löst danach", frei(a) and zahlen(a)[:4] == [8000, 6400, 5100, 4100] and min(zahlen(a)) == 1800, a)
fall("ohne Absturz: zweimal gesichert, nie im Takt", len(a.gesichert) == 2, a)
a = Anlage(lambda a: 3.46 if a.t < 900 else 3.30, **{WR: "pv_charge_limit", ZAHL: "9000.0", LG: "Aktiv", LG_MERKER: '{"s": "an", "w": 9000, "t": 1}'}).bis(600)
fall("Lade-Grenze begrenzt schon: Merker gesetzt und gesichert", a.z[EINGRIFF].state == "on" and len(a.gesichert) == 1 and a.platte[EINGRIFF] == "on", a)
a = Anlage(lambda a: 3.46, **{STUFE: "Nur beobachten"}).bis(600)
fall("„Nur beobachten“: schreibt und sichert nichts", not a.schreib and not a.gesichert and a.log, a)

# Absturz in den Sekunden am Beginn, die Zelle ist danach wieder tief: gelöst
for sek in range(1, 7):
    a = Anlage(lambda a, s=sek: 3.46 if a.t <= s else 3.30, absturz=sek).bis(1500)
    fall(f"Absturz {sek} s nach dem Beginn, Zelle danach tief: gelöst", frei(a), a)

# Absturz irgendwann beim Bremsen, die Zelle ist danach wieder über dem Startwert: nie höher als vor dem Absturz
hoch, zahl = [], 0
for takt15 in range(5, 900, 60):
    for sek in range(35, 900, 45):
        a = Anlage(lambda a: 3.46 if a.t < 152 or a.t > 1100 and a.z[ZAHL].state != "1800.0" else 3.44, absturz=sek, takt15=takt15).bis(1500)
        zahl += 1
        danach = [v for t, v in a.schreib if t >= sek and isinstance(v, float)]
        if danach and max(danach) > a.davor + 60:
            hoch.append((takt15, sek, a.davor, max(danach)))
fall("Absturz beim Bremsen: macht danach nie weiter auf als davor", not hoch, None, f"{zahl - len(hoch)} von {zahl}" + (f", z. B. {hoch[:2]}" if hoch else ""))

print(f"\n{sum(R)}/{len(R)} Abläufe ok")
sys.exit(0 if all(R) else 1)
