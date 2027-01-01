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
        self.plan = {}  # Sekunde → was dann geschieht (Funktionen der Anlage)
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

    def start(self, kennung, **trigger):
        ctx = {**self.glob, "trigger": St(id=kennung, **trigger)}
        for k, v in BP_LB["variables"].items():
            ctx[k] = self.r(v, ctx)
        if self.wahr(BP_LB["conditions"], ctx):
            self.lauf = self.seq(BP_LB["actions"], ctx)

    def bis(self, dauer):
        while self.t < dauer:
            for tut in self.plan.pop(self.t, []):
                tut(self)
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

# B-273 (1.79.1): „Laden aus Netz“ endet bei hoher Zellspannung. Die Akku-Steuerung schreibt „auto“ erst einige Sekunden nach dem Wechsel auf
# „Automatik“: Die Bremse wartet darauf (höchstens 10 s), sonst höbe „auto“ ihre Begrenzung wieder auf.
def netzladen_ende(nach, plan=None, bis=125, **st):
    def modus(a, neu):
        alt = a.z[MODUS]
        a.setze(MODUS, neu)
        if a.lauf is None:  # läuft sie gerade, wartet der Auslöser (mode: queued) – hier nicht gebraucht
            a.start("einstellung", entity_id=MODUS, from_state=alt, to_state=a.z[MODUS])

    def auto(a):
        a.setze(WR, "auto")
        a.schreib.append((a.t, "auto"))
    a = Anlage(lambda a: 3.46, **{MODUS: "Laden aus Netz", WR: "charge_from_grid", **st})
    a.plan = {95: [lambda a: modus(a, "Automatik")], **{k: [lambda a, f=f: f(a, modus)] for k, f in (plan or {}).items()}}
    if nach is not None:
        a.plan.setdefault(95 + nach, []).append(auto)
    return a.bis(bis)


wahl = lambda a: [(t, v) for t, v in a.schreib if isinstance(v, str)]
for nach in (1, 3, 8):
    a = netzladen_ende(nach, bis=115)
    fall(f"Netzladen endet, „auto“ kommt nach {nach} s: Bremse erst danach, gleich wirksam", [v for _, v in wahl(a)] == ["auto", "pv_charge_limit"] and wahl(a)[1][0] <= 95 + nach + 3 and a.grenze == 8000 and a.z[EINGRIFF].state == "on", a)
a = netzladen_ende(None, bis=115)
fall("„auto“ bleibt aus: Bremse nach 10 s trotzdem", [v for _, v in wahl(a)] == ["pv_charge_limit"] and 104 <= wahl(a)[0][0] <= 108 and a.grenze == 8000, a)
a = netzladen_ende(1, bis=115, **{WR: "discharge_to_grid", MODUS: "Entladen"})
fall("„Entladen“ endet: ebenso erst nach „auto“", [v for _, v in wahl(a)] == ["auto", "pv_charge_limit"], a)
a = netzladen_ende(None, {98: lambda a, m: a.setze(MODUS, "Laden aus Netz")}, bis=118)
fall("beim Warten wieder „Laden aus Netz“ gewählt: bremst nicht", not a.schreib and a.z[EINGRIFF].state == "off", a)
a = netzladen_ende(None, bis=100, **{WR: "auto"})
fall("Wechselrichter steht schon auf „auto“: kein Warten", wahl(a) and wahl(a)[0][0] <= 97, a)
a = netzladen_ende(3, bis=115, **{STUFE: "Nur beobachten"})
fall("„Nur beobachten“: schreibt auch hier nichts", [v for _, v in wahl(a)] == ["auto"] and not zahlen(a), a)

# B-313 (1.80.4): Der Merker der Lade-Grenze ist beschädigt. Bis 1.80.3 brach jeder Lauf ab, und die Zellen blieben ohne Schutz
for text in ('{"s": "an", "w"', '{"s":"an","w":9000,}', "{"):
    for lg in ("Aktiv", "Aus"):
        try:
            a = Anlage(lambda a: 3.46 if a.t < 900 else 3.30, **{LG: lg, LG_MERKER: text}).bis(1800)
            fall(f"Merker der Lade-Grenze {text!r}, Stufe {lg}: bremst und löst wie ohne", frei(a) and zahlen(a)[:4] == [8000, 6400, 5100, 4100], a)
        except json.JSONDecodeError as x:
            fall(f"Merker der Lade-Grenze {text!r}, Stufe {lg}: bremst und löst wie ohne", False, None, x)


# B-314 (1.80.4): Es lädt seit 10 min nicht mehr, aber der Wechselrichter ist in dem Moment nicht lesbar. Der Auslöser „ruhe“ zählt nach der Rückkehr neu
def nacht(weg_ab, weg_bis, bis=3600):
    vorlage_r, seit, da = next(t["value_template"] for t in BP_LB["triggers"] if t.get("id") == "ruhe"), [None], [False]

    def zelle(a):  # läuft jede Sekunde: hier hängt der Auslöser mit seinen 10 Minuten dran
        a.haus = 500 + a.t % 60  # die Leistung schwankt: Der Takt allein löst dann nicht (er braucht 10 min ohne Änderung)
        if a.t == 300:
            a.pv = 0
        if a.t == weg_ab:
            a.steht = a.z[WR].state
            a.setze(WR, "unavailable")
        if a.t == weg_bis:
            a.setze(WR, a.steht)
        ctx = dict(a.glob)
        for k, v in BP_LB["trigger_variables"].items():
            ctx[k] = a.r(v, ctx)
        wahr = a.r(vorlage_r, ctx) is True
        seit[0] = (a.t if seit[0] is None else seit[0]) if wahr else None
        if wahr and not da[0] and a.t - seit[0] >= 600:
            if a.lauf is None:
                da[0] = True
                a.start("ruhe")
        da[0] = da[0] and wahr
        return 3.46 if a.t < 300 else 3.40  # über dem Löse-Wert: Nur „10 Minuten nicht geladen“ löst
    return Anlage(zelle).bis(bis)


wann_frei = lambda a: [t for t, v in a.schreib if v == "auto"]
a = nacht(9999, 9999)
fall("Ruhe, Wechselrichter da: gelöst nach 10 min", frei(a) and 900 <= wann_frei(a)[0] <= 910, a, wann_frei(a))
a = nacht(880, 1500)
fall("Ruhe, Wechselrichter in dem Moment nicht lesbar: gelöst 10 min nach seiner Rückkehr", frei(a) and 2100 <= wann_frei(a)[0] <= 2110, a, wann_frei(a))
a = nacht(400, 440)
fall("Ruhe, Wechselrichter davor 40 s weg: gelöst 10 min danach", frei(a) and 1040 <= wann_frei(a)[0] <= 1050, a, wann_frei(a))

print(f"\n{sum(R)}/{len(R)} Abläufe ok")
sys.exit(0 if all(R) else 1)
