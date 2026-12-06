"""Ablauf-Test für fronius_akku_lastspitzen.yaml und fronius_akku_netzziel.yaml (ohne Home Assistant).

Beide Automationen laufen jede Minute gegen eine einfache Anlage in 10-Sekunden-Schritten: Haus, PV, Akku (12,8 kWh) und ein
Wechselrichter, der am Netzanschluss auf 0 W, den Zielwert oder die Netz-Ladeleistung regelt. Werte sind erfunden.

Aufruf (im Repository): python3 dev/akku-steuerung/test_lastspitzen.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Englische Blueprints: LS=<datei> NZ=<datei> python3 dev/akku-steuerung/test_lastspitzen.py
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
env.filters["from_json"] = json.loads
env.filters["to_json"] = json.dumps
env.tests["match"] = lambda v, pat: re.match(pat, str(v)) is not None
env.from_string = functools.lru_cache(None)(env.from_string)
env.globals["dict"] = dict

BP = os.path.join(HIER, "../../blueprints/automation/")
EIN = dict(import_entity="sensor.zaehler", grid_power_entity="sensor.netz", storage_mode_entity="select.steuer",
           grid_charge_entity="number.netzladen", option_charge="charge_from_grid", stage_entity="input_select.ls",
           values_entity="input_text.ls_werte", months_entity="input_text.ls_monate", memo_entity="input_text.ls_merker",
           mode_entity="input_select.modus", power_entity="input_number.leistung", soft_stage_entity="input_select.sanft",
           soft_memo_entity="input_text.sanft")
EIN2 = dict(optimisation_entity="select.sco", feed_target_entity="number.ziel", storage_mode_entity="select.steuer", forecast_entity=[],
            forecast_min=25, soc_entity="sensor.soc", peak_stage_entity="input_select.ls", peak_values_entity="input_text.ls_werte",
            feed_stage_entity="input_select.ein", feed_values_entity="input_text.ein_werte", memo_entity="input_text.nz",
            mode_entity="input_select.modus", hold_entity="input_boolean.halten",
            notify_actions=[{"action": "notify.x", "data": {"title": "{{ title }}", "message": "{{ message }}"}}])


def lade(var, name, ein):
    d = yaml.load(open(os.environ.get(var) or BP + name, encoding="utf-8"), Loader=L)
    return resolve({k: v for k, v in d.items() if k != "blueprint"}, ein)


LS = lade("LS", "fronius_akku_lastspitzen.yaml", EIN)


class Welt:
    """Anlage und Zustände; haus/pv: Funktion Uhrzeit → W; ereignisse: {Zeitpunkt: Funktion(welt)}."""

    def __init__(self, t0, soc=50, haus=lambda t: 400, pv=lambda t: 0, ereignisse=None, ein2=None, sco_tot=(), **st):
        self.now, self.soc, self.haus, self.pv, self.ereignisse = t0, soc, haus, pv, dict(ereignisse or {})
        self.sco_tot = sco_tot  # (von, bis): Web-Zugang nimmt nichts an
        self.zaehler, self.laden, self.ziel, self.netz = 1000.0, 0.0, 20.0, 0.0
        self.NZ = lade("NZ", "fronius_akku_netzziel.yaml", {**EIN2, **(ein2 or {})})
        self.st = {"input_select.ls": "Aus", "input_select.ein": "Aus", "input_select.modus": "Automatik", "select.steuer": "auto",
                   "select.sco": "auto", "number.netzladen": "unavailable", "input_number.leistung": "2500.0", "input_select.sanft": "Aus",
                   "input_text.sanft": "", "input_text.ls_werte": "", "input_text.ls_monate": "unknown", "input_text.ls_merker": "unknown",
                   "input_text.ein_werte": "", "input_text.nz": "unknown", "input_boolean.halten": "off", **st}
        self.log, self.fehler, self.notiz, self.schreib, self.spur = [], [], [], [], []
        self.laeufe = {}
        self.zahl, self.gesperrt = {}, {}
        self.ablesen()

    # ---- Vorlagen ----
    def g(self, extra=None):
        sim = self

        def heute(s):
            x = [int(i) for i in str(s).split(":")] + [0]
            return sim.now.replace(hour=x[0], minute=x[1], second=x[2], microsecond=0)
        return dict(states=lambda e: sim.st.get(e, "unknown"), is_state=lambda e, v: sim.st.get(e) == v, now=lambda: sim.now, none=None,
                    timedelta=timedelta, today_at=heute, as_timestamp=lambda d: d.timestamp(),
                    state_attr=lambda e, a: {"sensor.zaehler": "Wh"}.get(e) if a == "unit_of_measurement" else None,
                    expand=lambda e: [St(state=sim.st[e], last_reported=sim.gemeldet)] if e in sim.st else [], **(extra or {}))

    def r(self, x, ctx):
        if isinstance(x, dict):
            return {k: self.r(v, ctx) for k, v in x.items()}
        if isinstance(x, str) and ("{{" in x or "{%" in x):
            return native(env.from_string(x).render(**{**ctx, **self.g()}))
        return x

    # ---- Ablauf ----
    def seq(self, schritte, ctx):
        for s in schritte or []:
            if "variables" in s:
                for k, v in s["variables"].items():
                    ctx[k] = self.r(v, ctx)
            elif "if" in s:
                yield from self.seq(s["then"] if all(self.r(c["value_template"], ctx) is True for c in s["if"]) else s.get("else"), ctx)
            elif "choose" in s:
                for c in s["choose"]:
                    if all(self.r(x["value_template"], ctx) is True for x in c["conditions"]):
                        yield from self.seq(c["sequence"], ctx)
                        break
                else:
                    yield from self.seq(s.get("default"), ctx)
            elif "wait_template" in s:
                h, m, sek = map(int, s["timeout"].split(":"))
                ende = self.now + timedelta(hours=h, minutes=m, seconds=sek)
                while self.r(s["wait_template"], ctx) is not True and self.now < ende:
                    yield
                ctx["wait"] = St(completed=self.r(s["wait_template"], ctx) is True)
                if not ctx["wait"].completed and s.get("continue_on_timeout") is False:
                    raise Stop()
            elif "condition" in s:
                if self.r(s["value_template"], ctx) is not True:
                    raise Stop()
            elif "action" in s:
                self.aktion(s["action"], (s.get("target") or {}).get("entity_id"), self.r(s.get("data") or {}, ctx), ctx)
            else:
                raise AssertionError(f"unbekannter Schritt {s}")

    def aktion(self, a, ziel, data, ctx):
        ziel = self.r(ziel, ctx)
        if a == "logbook.log":
            self.log.append((self.now, " ".join(str(data["message"]).split())))
        elif a == "notify.x":
            self.notiz.append((self.now, data["message"]))
        elif a == "input_text.set_value":
            v = data["value"] if isinstance(data["value"], str) else json.dumps(data["value"])
            assert len(v) <= (255 if "monate" in ziel else 160), f"Text zu lang: {v}"
            self.st[ziel] = v
        elif ziel in ("select.sco", "number.ziel"):
            if any(a0 <= self.now < b0 for a0, b0 in self.sco_tot):
                return
            self.schreib.append((self.now, ziel, data.get("option", data.get("value"))))
            if ziel == "select.sco":
                self.st[ziel] = data["option"]
            else:
                assert self.st["select.sco"] == "manual", "Zielwert bei auto geschrieben"
                self.ziel = float(data["value"])
        elif ziel == "number.netzladen":
            assert self.st[ziel] != "unavailable"
            self.schreib.append((self.now, ziel, data["value"]))
            self.st[ziel] = str(float(data["value"]))
        else:
            raise AssertionError(f"unbekannt: {a} {ziel}")
        self.ablesen()

    def ablesen(self):
        self.gemeldet = getattr(self, "soc_fest", None) or self.now
        self.st["sensor.soc"] = str(round(self.soc)) if not getattr(self, "soc_weg", False) else "unavailable"
        self.st["sensor.zaehler"] = str(round(self.zaehler)) if not getattr(self, "zaehler_weg", False) else "unavailable"
        self.st["sensor.netz"] = str(round(self.netz, 1))
        self.st["number.ziel"] = str(self.ziel) if self.st["select.sco"] == "manual" else "unavailable"
        if self.st["select.steuer"] != "charge_from_grid":
            self.st["number.netzladen"] = "unavailable"
        elif self.st["number.netzladen"] == "unavailable":
            self.st["number.netzladen"] = "2500.0"

    def schritt(self):
        self.now += timedelta(seconds=10)
        for t in [t for t in self.ereignisse if t <= self.now]:
            self.ereignisse.pop(t)(self)
        h, pv = self.haus(self.now), self.pv(self.now)
        if self.st["select.steuer"] == "charge_from_grid":  # Ladeleistung läuft in etwa einer halben Minute nach
            self.laden += (float(self.st["number.netzladen"] if self.st["number.netzladen"] != "unavailable" else 0) - self.laden) * 0.4
            akku = self.laden
        else:  # am Netzanschluss auf das Ziel regeln (+ = Einspeisung), soweit der Akku kann
            self.laden = 0
            akku = pv - h - (self.ziel if self.st["select.sco"] == "manual" else 0)
            akku = max(akku, 0 if self.soc <= 5 else -6000)
            akku = min(akku, 0 if self.soc >= 100 else 8000)
        self.netz = h - pv + akku
        self.soc = min(100, max(0, self.soc + akku * 10 / 3600 / 128))
        self.zaehler += max(self.netz, 0) * 10 / 3600
        self.ablesen()
        self.spur.append((self.now, self.netz))
        if self.now.second == 0 and not getattr(self, "ha_aus", False):
            for name, b in (("ls", LS), ("nz", self.NZ)):
                if name in self.laeufe:
                    continue
                ctx = dict(self.g())
                ctx.update({k: self.r(v, ctx) for k, v in b["variables"].items()})
                if all(self.r(c["value_template"], ctx) is True for c in b["conditions"]):
                    self.laeufe[name] = self.seq(b["actions"], ctx)
                    self.zahl[name] = self.zahl.get(name, 0) + 1
                elif all(self.r(c["value_template"], ctx) is True for c in b["conditions"][:-1]):
                    # nur die letzte Bedingung (1.26.0: Takt nur, wenn es etwas zu tun gibt) sperrt: ohne Wirkung
                    # durchspielen – hätte der Lauf etwas geändert, ist das ein Fehler
                    self.gesperrt[name] = self.gesperrt.get(name, 0) + 1
                    self.leerlauf(name, b, ctx)
        for name in list(self.laeufe):
            try:
                next(self.laeufe[name])
            except (StopIteration, Stop):
                del self.laeufe[name]
            except Exception as e:
                self.fehler.append((self.now, name, f"{type(e).__name__}: {e}"))
                del self.laeufe[name]

    def leerlauf(self, name, b, ctx):
        import copy
        laeufe, self.laeufe = self.laeufe, {}
        vorher = copy.deepcopy(self.__dict__)
        try:
            n = 0
            for _ in self.seq(b["actions"], dict(ctx)):
                n += 1
                if n > 50:
                    raise AssertionError("wartet")
            geaendert = []
        except Stop:
            geaendert = []
        except Exception as e:
            geaendert = [f"{type(e).__name__}: {e}"]
        geaendert += [k for k in ("st", "log", "notiz", "schreib", "ziel") if getattr(self, k) != vorher[k]]
        self.__dict__.update(vorher)
        self.laeufe = laeufe
        if geaendert:
            self.fehler.append((self.now, name, f"Bedingung hat einen Lauf mit Wirkung gesperrt ({', '.join(geaendert)})"))

    def viertel(self, ab=None):
        q = {}
        for t, p in self.spur:
            x = t - timedelta(seconds=10)
            if ab is None or x >= ab:
                q.setdefault((x.day, x.hour, x.minute // 15), []).append(max(p, 0))
        return {k: sum(v) / len(v) for k, v in q.items()}


T0 = datetime(2026, 12, 7, 18, 0, tzinfo=timezone.utc)
R = []


def um(h, m=0, tag=0):
    return T0.replace(hour=h, minute=m) + timedelta(days=tag)


def lauf(name, check, stunden=4, t0=T0, **kw):
    if len(sys.argv) > 1 and sys.argv[-1] != "-v" and sys.argv[-1].lower() not in name.lower():
        return
    w = Welt(t0, **kw)
    for _ in range(int(stunden * 360)):
        w.schritt()
    ok = bool(check(w)) and not w.fehler
    R.append(ok)
    print(f"{'ok ' if ok else 'FEHLER'} {name}: " + (" | ".join(f"{t:%H:%M} {m}" for t, m in w.log[:8]) or "kein Eintrag"))
    if os.environ.get("ZAEHL"):
        print("   Läufe:", w.zahl, "gesperrt:", w.gesperrt)
    if not ok or "-v" in sys.argv:
        print("   Monate:", w.st["input_text.ls_monate"], "| Merker:", w.st["input_text.ls_merker"], w.st["input_text.nz"])
        print("   geschrieben:", [(f"{t:%H:%M:%S}", z.split(".")[1], v) for t, z, v in w.schreib[:14]], f"SOC {w.soc:.1f}", w.st["select.sco"])
        print("   Meldungen:", w.notiz, "Abbrüche:", w.fehler[:2])


def setze(**kw):
    return lambda w: [w.st.__setitem__(k.replace("__", "."), v) for k, v in kw.items()] and w.ablesen()


def attr(**kw):
    return lambda w: [setattr(w, k, v) for k, v in kw.items()]


def monate(w):
    return [x.split(":") for x in w.st["input_text.ls_monate"].split() if x != "unknown"]


kocht = lambda t: 3400 if t.hour == 19 and 7 <= t.minute < 35 else 400
LEER = dict(soc=5, haus=kocht)
NETZLADEN = {"input_select.modus": "Laden aus Netz", "select.steuer": "charge_from_grid"}
KAPPEN = {"input_select.ls": "Aktiv", "input_text.ls_werte": '{"l":2000,"la":1,"ka":1,"k":[[24,500],[15,1200],[10,1900]],"m":[12]}'}
EINSP = {"input_select.ein": "Aktiv", "input_text.ein_werte": '{"a":"20:00","e":"23:00","p":1500,"s":45,"m":[12]}'}

# ---- Monatsspitze ----
lauf("Monatsspitze zählt auch bei „Aus“", lambda w: monate(w) == [["2612", "3.4", "071915"]], **LEER)
lauf("Monatsspitze über den Jahreswechsel, Monat nach Beginn der Viertelstunde",
     lambda w: [m[0] for m in monate(w)] == ["2612", "2701"] and monate(w)[0][2] == "312345", t0=datetime(2026, 12, 31, 22, 0, tzinfo=timezone.utc),
     soc=5, haus=lambda t: 3000 if t.hour == 23 and t.minute >= 45 else 400)
lauf("Monatsspitze: höchstens zwölf Monate", lambda w: len(monate(w)) == 12 and monate(w)[-1][0] == "2612" and monate(w)[0][0] == "2601",
     **LEER, **{"input_text.ls_monate": " ".join(f"{m}:12.34:011200" for m in ["2512"] + [f"26{i:02d}" for i in range(1, 12)])})
lauf("Zähler fehlt während der Spitze: keine falsche Spitze", lambda w: all(float(m[1]) < 3.5 for m in monate(w)), **LEER,
     ereignisse={um(19, 10): attr(zaehler_weg=True), um(19, 40): attr(zaehler_weg=False)})
lauf("Home Assistant steht 40 min: keine falsche Spitze", lambda w: monate(w) and all(float(m[1]) < 1 for m in monate(w)), **LEER,
     ereignisse={um(19, 2): attr(ha_aus=True), um(19, 42): attr(ha_aus=False)})

# ---- Netzladen begrenzen ----
spitze = lambda w, ab=None: max(w.viertel(ab).values())
lauf("Ohne Begrenzung: 2,9 kW", lambda w: spitze(w) > 2800, soc=20, stunden=2, **NETZLADEN)
lauf("Begrenzt auf 2 kW", lambda w: spitze(w, um(18, 15)) <= 2010 and len(w.log) == 1 and w.soc > 33, soc=20, stunden=2, **NETZLADEN,
     **{"input_select.ls": "Aktiv"})
lauf("Begrenzt auch mit Wasserkocher", lambda w: spitze(w, um(18, 15)) <= 2050 and len(w.log) == 1, soc=20, stunden=2, **NETZLADEN,
     haus=lambda t: 2400 if t.minute % 20 < 4 else 400, **{"input_select.ls": "Aktiv"})
lauf("Beobachten: ein Eintrag, nichts geschrieben", lambda w: len(w.log) == 1 and not w.schreib, soc=20, stunden=2, **NETZLADEN,
     **{"input_select.ls": "Nur beobachten"})
lauf("Begrenzen: „Aus“ gibt die Leistung zurück", lambda w: w.schreib[-1][2] == 2500 and len(w.log) == 2, soc=20, stunden=2, **NETZLADEN,
     **{"input_select.ls": "Aktiv"}, ereignisse={um(19): setze(input_select__ls="Aus")})
lauf("Sanftes Netzladen hat Vorrang", lambda w: max(v for t, z, v in w.schreib if t > um(19, 1)) <= 600, soc=20, stunden=3, **NETZLADEN,
     haus=lambda t: 1700 if t.hour == 19 and t.minute < 20 else 400,
     **{"input_select.ls": "Aktiv"}, ereignisse={um(19): setze(input_select__sanft="Aktiv", input_text__sanft='{"s": 2, "p": 600, "t": 1}')})

# ---- Spitzen kappen ----
nacht = lambda t: 3500 if t.hour == 6 and t.minute >= 30 else 350
lauf("Ohne Kappen: Akku leer, Spitze am Morgen", lambda w: spitze(w) > 3300, soc=18, haus=nacht, stunden=14)
lauf("Kappen: Morgenspitze unter 2 kW", lambda w: spitze(w) < 2000 and len(w.schreib) <= 14, soc=26, haus=nacht, stunden=14, **KAPPEN)
lauf("Kappen endet, wenn die Sonne lädt", lambda w: w.st["select.sco"] == "auto" and w.ziel == 20, soc=22, stunden=3, t0=um(9),
     pv=lambda t: 5000, **KAPPEN)
lauf("Kappen nur in den gewählten Monaten", lambda w: not w.schreib, soc=12, t0=datetime(2026, 7, 7, 1, 0, tzinfo=timezone.utc), **KAPPEN)
lauf("Kappen beobachten: nichts geschrieben", lambda w: not w.schreib and w.log, soc=26, haus=nacht, stunden=14,
     **{**KAPPEN, "input_select.ls": "Nur beobachten"})
lauf("Laden & Halten beendet das Kappen", lambda w: w.st["select.sco"] == "auto" and w.ziel == 20, soc=20, stunden=2, **KAPPEN,
     ereignisse={um(19): setze(input_boolean__halten="on")})
lauf("Von Hand auf automatisch: bleibt so, auch bei der nächsten Stufe", lambda w: w.st["select.sco"] == "auto" and len(w.schreib) == 2 and w.soc < 14,
     soc=20, haus=lambda t: 480, stunden=5, **KAPPEN, ereignisse={um(19): setze(select__sco="auto")})
lauf("Von Hand geändert, Stufe neu eingeschaltet: geht weiter", lambda w: w.st["select.sco"] == "manual" and w.ziel < 0, soc=20, stunden=3,
     haus=lambda t: 480, **KAPPEN, ereignisse={um(19): setze(select__sco="auto"), um(20): setze(input_select__ls="Aus"),
                                               um(20, 5): setze(input_select__ls="Aktiv")})
lauf("Von Hand auf 50 W: bleibt so", lambda w: w.st["select.sco"] == "manual" and w.ziel == 50 and len(w.schreib) == 2, soc=20, stunden=3,
     **KAPPEN, ereignisse={um(19): lambda w: (setattr(w, "ziel", 50.0), w.ablesen())})
lauf("Alter Wert wird kurz zurückgelesen: steuert weiter und stellt am Ende zurück",
     lambda w: w.st["select.sco"] == "auto" and w.ziel == 20 and not any("Hand" in m for _, m in w.log), soc=20, stunden=4, **KAPPEN,
     ereignisse={um(18, 30): lambda w: (setattr(w, "ziel", 20.0), w.ablesen()), um(18, 32): lambda w: (setattr(w, "ziel", -500.0), w.ablesen()),
                 um(20): setze(input_select__ls="Aus")})
lauf("Wechselrichter begrenzt den Wert: stellt am Ende trotzdem zurück", lambda w: w.st["select.sco"] == "auto" and w.ziel == 20, soc=20, stunden=3,
     haus=lambda t: 480, **KAPPEN, ereignisse={um(18, 30): lambda w: (setattr(w, "ziel", -300.0), w.ablesen()), um(20): setze(input_select__ls="Aus")})
lauf("Eigener Zielwert des Nutzers bleibt unberührt", lambda w: not w.schreib, soc=12, **KAPPEN, **{"select.sco": "manual"})
lauf("Ladestand-Sensor eingefroren: Kappen endet nach 1 h", lambda w: w.st["select.sco"] == "auto" and w.ziel == 20, soc=20, **KAPPEN,
     ereignisse={um(18, 30): lambda w: setattr(w, "soc_fest", w.now)})
lauf("Ladestand weg: Kappen endet", lambda w: w.st["select.sco"] == "auto" and w.ziel == 20, soc=20, stunden=2, **KAPPEN,
     ereignisse={um(19): attr(soc_weg=True)})
lauf("Home Assistant steht: danach geht es richtig weiter", lambda w: w.st["select.sco"] == "auto" and w.ziel == 20, soc=14, stunden=12, **KAPPEN,
     haus=lambda t: 300, ereignisse={um(18, 30): attr(ha_aus=True), um(23, 30): attr(ha_aus=False)})
lauf("Web-Zugang weg beim Beenden: meldet einmal, stellt später zurück",
     lambda w: len(w.notiz) == 1 and w.st["select.sco"] == "auto" and w.ziel == 20, soc=20, stunden=3, **KAPPEN,
     sco_tot=[(um(18, 50), um(19, 40))], ereignisse={um(19): setze(input_select__ls="Aus")})
lauf("Web-Zugang weg beim Start: klappt später", lambda w: w.st["select.sco"] == "manual" and w.ziel == -500, soc=20, stunden=1,
     haus=lambda t: 480, **KAPPEN, sco_tot=[(um(18), um(18, 20))])

# ---- Einspeisen ----
lauf("Einspeisen bis 45 %", lambda w: w.st["select.sco"] == "auto" and w.ziel == 20 and 43 <= w.soc <= 46 and len(w.log) == 2, soc=70,
     stunden=4.2, haus=lambda t: 200, **EINSP)
lauf("Einspeisen endet mit dem Zeitfenster", lambda w: w.st["select.sco"] == "auto" and w.soc > 46 and len(w.log) == 2, soc=100, stunden=5.2, **EINSP)
lauf("Einspeisen über Mitternacht", lambda w: w.st["select.sco"] == "auto" and [t.hour for t, _ in w.log] == [23, 1], soc=100, stunden=9,
     haus=lambda t: 100, **{**EINSP, "input_text.ein_werte": '{"a":"23:00","e":"01:00","p":1500,"s":20,"m":[12]}'})
lauf("Einspeisen nur bei genug Sonne", lambda w: not w.schreib, soc=90, stunden=5, ein2={"forecast_entity": "sensor.morgen"}, **EINSP,
     **{"sensor.morgen": "12.5"})
lauf("Einspeisen beobachten", lambda w: not w.schreib and len(w.log) == 1, soc=90, stunden=5, **{**EINSP, "input_select.ein": "Nur beobachten"})
lauf("Einspeisen wartet auf Laden & Halten", lambda w: not w.schreib, soc=90, stunden=5, **EINSP, **{"input_boolean.halten": "on"})
lauf("Einspeisen, danach Kappen", lambda w: w.st["select.sco"] == "manual" and w.ziel < 0, soc=40, stunden=14, haus=lambda t: 900, **{**EINSP, **KAPPEN,
     "input_text.ein_werte": '{"a":"20:00","e":"23:00","p":1500,"s":20,"m":[12]}'})

print(f"\n{sum(R)} von {len(R)} bestanden")
sys.exit(0 if all(R) else 1)
