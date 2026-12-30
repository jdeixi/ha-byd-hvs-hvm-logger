"""Ablauf-Test für fronius_akku_lastspitzen.yaml und fronius_akku_netzziel.yaml (ohne Home Assistant).

Beide Automationen laufen jede Minute gegen eine einfache Anlage in 10-Sekunden-Schritten: Haus, PV, Akku (12,8 kWh) und ein
Wechselrichter, der am Netzanschluss auf 0 W, den Zielwert oder die Netz-Ladeleistung regelt. Werte sind erfunden.

Aufruf (im Repository): python3 dev/akku-steuerung/test_lastspitzen.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Englische Blueprints: LS=<datei> NZ=<datei> python3 dev/akku-steuerung/test_lastspitzen.py
Nur Netzziel mit einer älteren Fassung vergleichen (ohne kurze Ausfälle muss alles gleich bleiben): NZ_ALT=<datei> …, die Datei z. B.
aus git show v1.78.1:blueprints/automation/fronius_akku_netzziel.yaml
"""
import functools
import json
import os
import random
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
env.undefined = jinja2.StrictUndefined  # unbekannte Variablen sind hier ein Fehler (in Home Assistant steht nur eine Warnung im Log)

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


@functools.lru_cache(None)
def gelesen(datei):
    with open(datei, encoding="utf-8") as f:
        return yaml.load(f, Loader=L)


def lade(var, name, ein, datei=None):
    d = gelesen(datei or os.environ.get(var) or BP + name)
    return resolve({k: v for k, v in d.items() if k != "blueprint"}, ein)


LS = lade("LS", "fronius_akku_lastspitzen.yaml", EIN)


class Welt:
    """Anlage und Zustände; haus/pv: Funktion Uhrzeit → W; ereignisse: {Zeitpunkt: Funktion(welt)}.

    Wie in Home Assistant hat jede Entität last_changed (geaendert). Fällt der Ladestand aus (soc_weg), schreibt die Integration ihn
    einmal als „unavailable“ und dann nicht mehr: last_reported bleibt stehen."""

    def __init__(self, t0, soc=50, haus=lambda t: 400, pv=lambda t: 0, ereignisse=None, ein2=None, sco_tot=(), zahl_tot=(), nz=None,
                 nur_nz=False, **st):
        self.now, self.soc, self.haus, self.pv, self.ereignisse = t0, soc, haus, pv, dict(ereignisse or {})
        self.sco_tot = sco_tot  # (von, bis): Web-Zugang nimmt nichts an
        self.zahl_tot = zahl_tot  # (von, bis): nur die Ziel-Einspeisung nimmt nichts an
        self.geaendert, self.stand, self.gemeldet, self.dienste, self.nur_nz = {}, {}, t0, [], nur_nz
        self.zaehler, self.laden, self.ziel, self.netz = 1000.0, 0.0, 20.0, 0.0
        self.NZ = lade("NZ", "fronius_akku_netzziel.yaml", {**EIN2, **(ein2 or {})}, nz)
        self.st = {"input_select.ls": "Aus", "input_select.ein": "Aus", "input_select.modus": "Automatik", "select.steuer": "auto",
                   "select.sco": "auto", "number.netzladen": "unavailable", "input_number.leistung": "2500.0", "input_select.sanft": "Aus",
                   "input_text.sanft": "", "input_text.ls_werte": "", "input_text.ls_monate": "unknown", "input_text.ls_merker": "unknown",
                   "input_text.ein_werte": "", "input_text.nz": "unknown", "input_boolean.halten": "off", **st}
        self.log, self.fehler, self.notiz, self.schreib, self.spur, self.gesichert = [], [], [], [], [], []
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
                    expand=lambda e: [St(state=sim.st[e], last_reported=sim.gemeldet, last_changed=sim.geaendert[e])] if e in sim.st else [],
                    **(extra or {}))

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
        self.dienste.append((self.now, a, ziel, json.dumps(data, sort_keys=True, default=str)))
        if a == "logbook.log":
            self.log.append((self.now, " ".join(str(data["message"]).split())))
        elif a == "notify.x":
            self.notiz.append((self.now, data["message"]))
        elif a == "input_text.set_value":
            v = data["value"] if isinstance(data["value"], str) else json.dumps(data["value"])
            assert len(v) <= (255 if "monate" in ziel else 160), f"Text zu lang: {v}"
            if ziel not in self.st:  # den Helfer gibt es nicht: Home Assistant warnt nur im Protokoll
                return
            self.st[ziel] = v
        elif ziel in ("select.sco", "number.ziel"):
            if any(a0 <= self.now < b0 for a0, b0 in (*self.sco_tot, *(self.zahl_tot if ziel == "number.ziel" else ()))):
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
        elif a == "homeassistant.save_persistent_states":  # B-251
            assert not ziel and not data
            self.gesichert.append((self.now, dict(self.st)))
        else:
            raise AssertionError(f"unbekannt: {a} {ziel}")
        self.ablesen()

    def ablesen(self):
        if not (getattr(self, "soc_weg", False) and self.st.get("sensor.soc") == "unavailable") or getattr(self, "soc_meldet", False):
            self.gemeldet = getattr(self, "soc_fest", None) or self.now
        self.st["sensor.soc"] = str(round(self.soc)) if not getattr(self, "soc_weg", False) else "unavailable"
        if getattr(self, "soc_fehlt", False):
            del self.st["sensor.soc"]
        self.st["sensor.zaehler"] = str(round(self.zaehler)) if not getattr(self, "zaehler_weg", False) else "unavailable"
        self.st["sensor.netz"] = str(round(self.netz, 1))
        self.st["number.ziel"] = str(self.ziel) if self.st["select.sco"] == "manual" else "unavailable"
        if self.st["select.steuer"] != "charge_from_grid":
            self.st["number.netzladen"] = "unavailable"
        elif self.st["number.netzladen"] == "unavailable":
            self.st["number.netzladen"] = "2500.0"
        for k, v in self.st.items():
            if self.stand.get(k) != v:
                self.geaendert[k] = self.now
        self.stand = dict(self.st)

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
                if name in self.laeufe or (name == "ls" and self.nur_nz):
                    continue
                ctx = dict(self.g())
                try:
                    ctx.update({k: self.r(v, ctx) for k, v in b["variables"].items()})
                    bed = [self.r(c["value_template"], ctx) is True for c in b["conditions"]]
                except Exception as e:
                    self.fehler.append((self.now, name, f"{type(e).__name__}: {e}"))
                    continue
                if all(bed):
                    self.laeufe[name] = self.seq(b["actions"], ctx)
                    self.zahl[name] = self.zahl.get(name, 0) + 1
                elif all(bed[:-1]):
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
        vorher = copy.deepcopy({k: v for k, v in self.__dict__.items() if k not in ("spur", "NZ", "ereignisse")})  # die ändern sich hier nicht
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
    if os.environ.get("NZ_ALT"):
        return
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


# B-251 (1.79.0): Steuermodus während der Ladung kurz nicht lesbar (Neustart, Wechselrichter weg) – die Begrenzung geht danach weiter und
# hebt wieder an; Absturz: Danach steht in den Helfern der zuletzt gesicherte Stand (die Sicherung alle 15 min fehlt hier)
def wr_weg(w):
    w.netzl_vor = w.st["number.netzladen"]
    setze(select__steuer="unavailable")(w)


def wr_da(w):
    setze(select__steuer="charge_from_grid", number__netzladen=w.netzl_vor)(w)


def absturz(w):
    for k, v in (w.gesichert[-1][1] if w.gesichert else {"input_text.ls_merker": "unknown", "input_text.ls_monate": "unknown"}).items():
        if k.startswith("input_"):
            w.st[k] = v
    w.ablesen()


def ohne_monate(w):
    """Wie oft gesichert, ohne die neuen Monatsspitzen (B-265)"""
    return len(w.gesichert) - sum(z == "input_text.ls_monate" for _, _, z, _ in w.dienste)


HOCH = dict(soc=20, stunden=3, haus=lambda t: 1700 if t.hour == 18 else 400, **NETZLADEN, **{"input_select.ls": "Aktiv"})
OBEN = lambda w: w.schreib and float(w.st["number.netzladen"]) >= 1500 and w.soc > 40
lauf("Steuermodus 2 min nicht lesbar: hebt danach wieder an", OBEN, ereignisse={um(18, 40): wr_weg, um(18, 42): wr_da}, **HOCH)
lauf("Absturz beim Begrenzen: hebt danach wieder an, einmal gesichert", lambda w: OBEN(w) and ohne_monate(w) == 1,
     ereignisse={um(18, 10): attr(ha_aus=True), um(18, 11): lambda w: (absturz(w), wr_weg(w), setattr(w, "ha_aus", False)), um(18, 13): wr_da}, **HOCH)

# … gesichert, bevor die Leistung sinkt: Ein Absturz dazwischen lässt nie eine gesenkte Leistung ohne Merker zurück
lauf("Beginn der Begrenzung: erst gesichert, dann geschrieben", lambda w: w.schreib and ohne_monate(w) == 1 and json.loads(w.gesichert[0][1]["input_text.ls_merker"])["g"] > 0
     and float(w.gesichert[0][1]["number.netzladen"]) >= json.loads(w.gesichert[0][1]["input_text.ls_merker"])["g"] + 100, **HOCH)

# B-265 (1.79.6): Eine neue Monatsspitze ist gleich gesichert. Der Neustart liegt über 3 min nach der Viertelstunde, sonst rechnete der Takt sie neu aus
def neustart(ab, bis):
    return {ab: attr(ha_aus=True), bis: lambda w: (absturz(w), setattr(w, "ha_aus", False))}


SPITZE = [["2612", "3.4", "071915"]]
lauf("Absturz 4 min nach der neuen Monatsspitze: sie bleibt", lambda w: monate(w) == SPITZE, ereignisse=neustart(um(19, 34), um(19, 35)), **LEER)
lauf("… und die laufende Viertelstunde zählt noch", lambda w: monate(w)[0][2] == "071930" and 3.8 < float(monate(w)[0][1]) <= 3.91, ereignisse=neustart(um(19, 34), um(19, 35)), soc=5,
     haus=lambda t: 3900 if t.hour == 19 and 30 <= t.minute < 45 else kocht(t))
lauf("Neue Monatsspitzen: je einmal gesichert, sonst nie", lambda w: monate(w) == SPITZE and 1 < len(w.gesichert) < 6 and ohne_monate(w) == 0
     and all(x["input_text.ls_monate"] != "unknown" and json.loads(x["input_text.ls_merker"])["t"] == t.timestamp() // 900 * 900 for t, x in w.gesichert), **LEER)
lauf("Helfer der Monatsspitzen fehlt: sichert nicht", lambda w: not w.gesichert and len(w.dienste) > 4, ereignisse={um(18, 1): lambda w: w.st.pop("input_text.ls_monate")}, **LEER)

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

# ---- Kurze Ausfälle des Ladestands (B-238, 1.79.0) ----
# byd_hvs macht bei jeder gescheiterten Abfrage alle Sensoren 20–40 s „nicht verfügbar“, bei seiner Vorgabe (Abfrage alle 600 s) gut 10 min. Unter 15 min bleibt, was läuft, und nichts
# Neues beginnt; danach, ohne den Sensor und bei jedem anderen Grund endet es wie bisher.
S1 = '{"w": -500, "s": "ok", "p": 0, "k": 1, "f": 0, "b": 0, "r": 0}'
S2 = '{"w": -1200, "s": "ok", "p": 0, "k": 2, "f": 0, "b": 0, "r": 0}'


def zeit(m, s=0):
    """m Minuten und s Sekunden nach 18:00"""
    return T0 + timedelta(minutes=m, seconds=s)


def aus(*zeiten, **mehr):
    """Ladestand nicht verfügbar von … bis (Sekunden nach 18:00); mehr: {Zeitpunkt: Funktion}"""
    e = {}
    for a, b in zeiten:
        e[zeit(0, a)] = attr(soc_weg=True)
        if b:
            e[zeit(0, b)] = attr(soc_weg=False)
    return {**e, **mehr.get("dazu", {})}


def runter(w):
    w.ha_aus, w.laeufe = True, {}


def rauf(w):
    """Home Assistant startet: last_changed und last_reported aller Entitäten beginnen neu"""
    w.ha_aus, w.gemeldet = False, w.now
    w.geaendert = {k: w.now for k in w.geaendert}


def nz(w, *felder):
    m = json.loads(w.st["input_text.nz"])
    return [m[f] for f in felder] if len(felder) > 1 else m[felder[0]]


def wann(w):
    """wann „Automatisch“ geschrieben wurde (Minuten nach 18:00)"""
    return [(t - T0).total_seconds() / 60 for t, z, v in w.schreib if v == "auto"]


def werte(w):
    return [v for _, _, v in w.schreib]


KURZ = dict(nur_nz=True, soc=20, stunden=0.6, haus=lambda t: 480, **KAPPEN)
steht = lambda w: werte(w) == ["manual", -500] and len(w.log) == 1 and nz(w, "w", "s", "p", "k") == [-500, "ok", 0, 1]
laeuft = lambda ziel: lambda w: setattr(w, "ziel", float(ziel))
beendet = lambda minute: lambda w: werte(w)[:4] == ["manual", -500, 20, "auto"] and wann(w)[0] == minute

lauf("Kappen, Ausfall 20 s über den Takt: läuft weiter", steht, **KURZ, ereignisse=aus((590, 610)))
lauf("Kappen, Ausfall 40 s über den Takt: läuft weiter", steht, **KURZ, ereignisse=aus((580, 620)))
lauf("Kappen, Ausfall beginnt genau im Takt: läuft weiter", steht, **KURZ, ereignisse=aus((600, 620)))
lauf("Kappen, Ausfall endet genau im Takt: läuft weiter", steht, **KURZ, ereignisse=aus((580, 600)))
lauf("Kappen, fünf Ausfälle: läuft weiter", steht, **KURZ, ereignisse=aus(*[(i * 300 - 20, i * 300 + 20) for i in range(1, 6)]))
lauf("Kappen, Ausfall 9 min: läuft weiter", steht, **KURZ, ereignisse=aus((570, 1110)))
lauf("Kappen, eine Abfrage bei 600 s Abstand gescheitert (615 s): läuft weiter", steht, **KURZ, ereignisse=aus((570, 1185)))
lauf("Kappen, Ausfall 14 min: läuft weiter", steht, **KURZ, ereignisse=aus((570, 1410)))
lauf("Kappen, Ausfall 16 min: endet nach 15 min, beginnt nach der Rückkehr neu", lambda w: beendet(25)(w) and wann(w) == [25.0]
     and w.st["select.sco"] == "manual" and w.schreib[4][0] == zeit(26), **KURZ, ereignisse=aus((570, 1530)))
lauf("Kappen, Ladestand kommt nicht wieder: endet nach 15 min", lambda w: beendet(25)(w) and len(w.schreib) == 4, **KURZ, ereignisse=aus((570, 0)))
# Meldet der Sensor sein „unavailable“ bei jeder Abfrage neu, läuft last_reported weiter: Die 15 min zählen ab last_changed
lauf("Kappen, Ladestand kommt nicht wieder, Sensor meldet sich weiter: endet nach 15 min", lambda w: beendet(25)(w) and len(w.schreib) == 4,
     **KURZ, ereignisse={zeit(0, 5): attr(soc_meldet=True), **aus((570, 0))})
lauf("Kappen, Ladestand-Sensor fehlt ganz: endet sofort", lambda w: beendet(10)(w) and len(w.schreib) == 4, **KURZ,
     ereignisse={zeit(9, 30): attr(soc_fehlt=True)})
lauf("Kappen, Ladestand alt (über 1 h), dann nicht lesbar: endet beim alten Wert und beginnt nicht neu", lambda w: beendet(10)(w)
     and len(w.schreib) == 4, **KURZ, ereignisse=aus((750, 0), dazu={zeit(9, 30): lambda w: setattr(w, "soc_fest", w.now - timedelta(hours=1))}))
lauf("Kappen, Home Assistant startet mitten im Ausfall: läuft weiter", steht, **KURZ,
     ereignisse=aus((570, 990), dazu={zeit(11, 10): runter, zeit(14, 10): rauf}))
lauf("Kappen, nach dem Start 2:30 min ohne Ladestand: läuft weiter", steht, **KURZ,
     ereignisse={zeit(9, 30): runter, zeit(12, 20): lambda w: (rauf(w), setattr(w, "soc_weg", True)), zeit(14, 50): attr(soc_weg=False)})
lauf("Kappen, Start mitten im Ausfall, Ladestand kommt nicht wieder: endet 15 min nach dem Start", lambda w: beendet(30)(w)
     and len(w.schreib) == 4, **KURZ, ereignisse=aus((570, 0), dazu={zeit(11, 10): runter, zeit(14, 10): rauf}))
lauf("Kappen im Halteband (26 %), Ausfall 40 s: Stufe 1 bleibt", lambda w: not w.schreib and not w.log and nz(w, "w", "k") == [-500, 1],
     **{**KURZ, "soc": 26}, **{"input_text.nz": S1, "select.sco": "manual"}, ereignisse=aus((580, 620), dazu={T0: laeuft(-500)}))
lauf("Kappen im Halteband (17 %), Ausfall 40 s: Stufe 2 bleibt", lambda w: not w.schreib and not w.log and nz(w, "w", "k") == [-1200, 2],
     **{**KURZ, "soc": 17, "haus": lambda t: 1200}, **{"input_text.nz": S2, "select.sco": "manual"}, ereignisse=aus((580, 620), dazu={T0: laeuft(-1200)}))
lauf("Kappen, im Ausfall andere Werte eingestellt: Zielwert bleibt, der neue kommt nach der Rückkehr", lambda w: werte(w) == ["manual", -500, -700]
     and w.schreib[2][0] == zeit(17), **KURZ, ereignisse=aus((570, 990), dazu={zeit(11, 30): setze(
         input_text__ls_werte='{"ka":1,"k":[[24,700]],"m":[12]}')}))
lauf("Kappen Stufe 2, im Ausfall auf eine Stufe gekürzt: kein Abbruch", lambda w: werte(w) == [-500], **{**KURZ, "soc": 14, "haus": lambda t: 1200},
     **{"input_text.nz": S2, "select.sco": "manual"}, ereignisse=aus((570, 990), dazu={T0: laeuft(-1200), zeit(11, 30): setze(
         input_text__ls_werte='{"ka":1,"k":[[24,500]],"m":[12]}')}))
lauf("Kappen Stufe 2 beobachten, im Ausfall auf eine Stufe gekürzt: kein Abbruch", lambda w: not w.schreib and nz(w, "k") == 1,
     **{**KURZ, "soc": 14, "input_select.ls": "Nur beobachten"}, ereignisse=aus((570, 990), dazu={zeit(11, 30): setze(
         input_text__ls_werte='{"ka":1,"k":[[24,500]],"m":[12]}')}))

# andere Gründe beenden auch im Ausfall mit dem nächsten Takt
for text, was in (("Stufe „Aus“", dict(input_select__ls="Aus")), ("Stufe „Nur beobachten“", dict(input_select__ls="Nur beobachten")),
                  ("Laden & Halten", dict(input_boolean__halten="on")), ("anderer Akku-Modus", dict(input_select__modus="Entladen")),
                  ("fremder Steuermodus", dict(select__steuer="block_discharging")),
                  ("Kappen in der Karte aus", dict(input_text__ls_werte='{"ka":0,"k":[[24,500]],"m":[12]}')),
                  ("falscher Monat", dict(input_text__ls_werte='{"ka":1,"k":[[24,500]],"m":[11]}'))):
    lauf(f"Kappen, im Ausfall {text}: endet sofort", lambda w: beendet(14)(w) and len(w.schreib) == 4, **KURZ,
         ereignisse=aus((570, 990), dazu={zeit(13, 30): setze(**was)}))
lauf("Kappen, Laden & Halten im Ausfall kurz an: beginnt erst nach der Rückkehr neu", lambda w: beendet(12)(w) and w.schreib[4][0] == zeit(17)
     and nz(w, "w") == -500, **KURZ,
     ereignisse=aus((570, 990), dazu={zeit(11, 30): setze(input_boolean__halten="on"), zeit(12, 30): setze(input_boolean__halten="off")}))
lauf("Kappen, Stufe im Ausfall eingeschaltet: beginnt erst nach der Rückkehr", lambda w: w.schreib[0][0] == zeit(17) and len(w.log) == 1,
     **{**KURZ, "input_select.ls": "Aus"}, ereignisse=aus((570, 990), dazu={zeit(11, 30): setze(input_select__ls="Aktiv")}))
lauf("Kappen, im Ausfall von „Nur beobachten“ auf „Aktiv“: beginnt erst nach der Rückkehr", lambda w: w.schreib[0][0] == zeit(17) and len(w.log) == 2,
     **{**KURZ, "input_select.ls": "Nur beobachten"}, ereignisse=aus((570, 990), dazu={zeit(11, 30): setze(input_select__ls="Aktiv")}))
lauf("Kappen beobachten, drei Ausfälle: nur ein Eintrag", lambda w: not w.schreib and len(w.log) == 1, **{**KURZ, "input_select.ls": "Nur beobachten"},
     ereignisse=aus((580, 620), (880, 920), (1190, 1210)))
lauf("Kappen beobachten, Ladestand beim Einschalten weg: Eintrag erst nach der Rückkehr", lambda w: not w.schreib and [t for t, _ in w.log] == [zeit(6)],
     **{**KURZ, "input_select.ls": "Nur beobachten"}, ereignisse=aus((0, 350)))

# von Hand geändert
paus = lambda w: werte(w) == ["manual", -500] and len(w.log) == 2 and nz(w, "w", "p", "k") == [0, 1, 1]
lauf("Von Hand auf automatisch, danach Ausfall: Pause bleibt", lambda w: paus(w) and w.st["select.sco"] == "auto", **KURZ,
     ereignisse=aus((1000, 1040), dazu={zeit(9, 30): setze(select__sco="auto")}))
lauf("Von Hand auf 50 W, danach Ausfall 9 min: Pause bleibt", lambda w: paus(w) and w.ziel == 50, **KURZ, ereignisse=aus((990, 1530), dazu={
    zeit(9, 30): laeuft(50)}))
lauf("Von Hand auf automatisch während des Ausfalls: wird erkannt und bleibt so", lambda w: paus(w) and w.log[1][0] == zeit(15)
     and w.st["select.sco"] == "auto", **KURZ, ereignisse=aus((570, 1050), dazu={zeit(11, 30): setze(select__sco="auto")}))
lauf("Von Hand geändert, im Ausfall Stufe aus und wieder ein: geht nach der Rückkehr weiter", lambda w: w.schreib[2][0] == zeit(24) and nz(w, "w", "p") == [-500, 0],
     **KURZ, ereignisse=aus((990, 1410), dazu={zeit(9, 30): setze(select__sco="auto"), zeit(18, 30): setze(input_select__ls="Aus"),
                                               zeit(20, 30): setze(input_select__ls="Aktiv")}))

# Setzen noch nicht bestätigt (s = neu) oder Zurückstellen läuft (s = weg)
lauf("Umstellen nicht angenommen, dann Ausfall: beginnt erst nach der Rückkehr", lambda w: werte(w) == ["manual", -500] and w.schreib[0][0] == zeit(17)
     and len(w.log) == 1, **KURZ, sco_tot=[(T0, zeit(12))], ereignisse=aus((570, 990)))
lauf("Zielwert nicht angenommen, dann Ausfall: schreibt den Wert fertig", lambda w: werte(w) == ["manual", -500] and zeit(12) <= w.schreib[1][0] < zeit(14)
     and len(w.log) == 1 and nz(w, "s") == "ok", **KURZ, zahl_tot=[(T0, zeit(12))], ereignisse=aus((570, 990)))
lauf("Zielwert nicht angenommen, Ladestand über 15 min weg: stellt zurück", lambda w: w.st["select.sco"] == "auto" and nz(w, "w", "s") == [0, ""]
     and zeit(25) <= w.schreib[-1][0] <= zeit(27), **KURZ, zahl_tot=[(T0, zeit(40))], ereignisse=aus((570, 0)))
lauf("Zurückstellen nicht angenommen, dann Ausfall: stellt weiter zurück", lambda w: werte(w) == ["manual", -500, 20, "auto"] and zeit(14) <= w.schreib[2][0] < zeit(17)
     and nz(w, "w", "s") == [0, ""], **KURZ, sco_tot=[(zeit(8), zeit(14))], ereignisse=aus((690, 1170), dazu={zeit(9, 30): setze(input_select__ls="Aus")}))
lauf("Zurückstellen nicht angenommen, Grund im Ausfall weg: stellt fertig zurück, beginnt nach der Rückkehr neu",
     lambda w: werte(w) == ["manual", -500, 20, "auto", "manual", -500] and w.schreib[4][0] == zeit(20), **KURZ, sco_tot=[(zeit(8), zeit(14))],
     ereignisse=aus((690, 1170), dazu={zeit(9, 30): setze(input_boolean__halten="on"), zeit(12, 30): setze(input_boolean__halten="off")}))

# Einspeisen (Zeitfenster 18:05 bis 18:30)
FENSTER = '{"a":"18:05","e":"18:30","p":1500,"s":45,"m":[12]}'
KURZ_E = dict(nur_nz=True, soc=70, stunden=0.8, haus=lambda t: 200, **{**EINSP, "input_text.ein_werte": FENSTER})
speist = lambda w: werte(w) == ["manual", 1500, 20, "auto"] and wann(w) == [30.0] and len(w.log) == 2
lauf("Einspeisen, Ausfall 20 s über den Takt: läuft weiter", speist, **KURZ_E, ereignisse=aus((590, 610)))
lauf("Einspeisen, Ausfall 40 s über den Takt: läuft weiter", speist, **KURZ_E, ereignisse=aus((580, 620)))
lauf("Einspeisen, Ausfall 9 min: läuft weiter", speist, **KURZ_E, ereignisse=aus((570, 1110)))
lauf("Einspeisen, Ausfall 14 min: läuft weiter", speist, **KURZ_E, ereignisse=aus((570, 1410)))
lauf("Einspeisen, Ausfall 16 min: endet nach 15 min, beginnt nach der Rückkehr neu", lambda w: wann(w) == [25.0, 30.0] and w.schreib[4][0] == zeit(26),
     **KURZ_E, ereignisse=aus((570, 1530)))
lauf("Einspeisen, Ladestand-Sensor fehlt ganz: endet sofort", lambda w: wann(w) == [10.0] and len(w.schreib) == 4, **KURZ_E,
     ereignisse={zeit(9, 30): attr(soc_fehlt=True)})
lauf("Einspeisen, Zeitfenster endet im Ausfall: endet pünktlich", speist, **KURZ_E, ereignisse=aus((1770, 2190)))
lauf("Einspeisen, Zeitfenster beginnt im Ausfall: beginnt erst nach der Rückkehr", lambda w: werte(w) == ["manual", 1500, 20, "auto"]
     and w.schreib[0][0] == zeit(9), **KURZ_E, ereignisse=aus((270, 510)))
lauf("Einspeisen, Stufe im Ausfall „Aus“: endet sofort", lambda w: wann(w) == [12.0] and len(w.schreib) == 4, **KURZ_E,
     ereignisse=aus((570, 990), dazu={zeit(11, 30): setze(input_select__ein="Aus")}))
lauf("Einspeisen, im Ausfall „Nur beobachten“: endet sofort, Eintrag erst mit Ladestand", lambda w: wann(w) == [12.0] and len(w.schreib) == 4
     and [t for t, _ in w.log[2:]] == [zeit(17)] and "–" not in w.log[2][1], **KURZ_E,
     ereignisse=aus((570, 990), dazu={zeit(11, 30): setze(input_select__ein="Nur beobachten")}))
lauf("Einspeisen beobachten, zwei Ausfälle: nur ein Eintrag", lambda w: not w.schreib and [t for t, _ in w.log] == [zeit(7)],
     **{**KURZ_E, "input_select.ein": "Nur beobachten"}, ereignisse=aus((270, 410), (880, 920)))
lauf("Einspeisen, Vorhersage inzwischen zu klein, Ausfall 40 s: läuft weiter", speist, **KURZ_E, ein2={"forecast_entity": "sensor.morgen"},
     **{"sensor.morgen": "30"}, ereignisse=aus((680, 740), dazu={zeit(8): setze(sensor__morgen="10")}))
lauf("Einspeisen, im Ausfall andere Leistung eingestellt: gilt erst nach der Rückkehr", lambda w: werte(w) == ["manual", 1500, 800, 20, "auto"]
     and w.schreib[2][0] == zeit(17), **KURZ_E, ereignisse=aus((570, 990), dazu={zeit(11, 30): setze(input_text__ein_werte=FENSTER.replace("1500", "800"))}))
lauf("Einspeisen von Hand auf automatisch, danach Ausfall: Pause bleibt", lambda w: werte(w) == ["manual", 1500] and w.st["select.sco"] == "auto",
     **KURZ_E, ereignisse=aus((1000, 1040), dazu={zeit(9, 30): setze(select__sco="auto")}))
# B-248 (1.79.5): Die Pause endet mit dem Zeitfenster oder der Stufe, nicht mit der Vorhersage
VORH = dict(ein2={"forecast_entity": "sensor.morgen"}, **{"sensor.morgen": "30"})
hand_auto = {zeit(9, 30): setze(select__sco="auto")}
ruht = lambda w: werte(w) == ["manual", 1500] and w.st["select.sco"] == "auto" and nz(w, "w", "p") == [0, 0]
for was, wert in (("fällt kurz aus", "unavailable"), ("ist kurz unbekannt", "unknown"), ("sinkt kurz unter die Grenze", "10")):
    lauf(f"Einspeisen von Hand auf automatisch, Vorhersage {was}: Pause bleibt bis zum Ende des Zeitfensters", ruht, **{**KURZ_E, **VORH},
         ereignisse={**hand_auto, zeit(14, 30): setze(sensor__morgen=wert), zeit(16, 30): setze(sensor__morgen="30")})
lauf("Einspeisen von Hand auf automatisch, Vorhersage fällt aus, Stufe neu eingeschaltet: speist wieder ein",
     lambda w: werte(w)[:4] == ["manual", 1500, "manual", 1500] and zeit(18) <= w.schreib[2][0] <= zeit(19), **{**KURZ_E, **VORH},
     ereignisse={**hand_auto, zeit(13, 30): setze(sensor__morgen="unavailable"), zeit(15, 30): setze(input_select__ein="Aus", sensor__morgen="30"),
                 zeit(17, 30): setze(input_select__ein="Aktiv")})
lauf("Kappen von Hand auf automatisch, zu wenig Sonne zum Einspeisen: Pause endet mit der Stufe wie bisher", lambda w: werte(w) == ["manual", -500]
     and nz(w, "w", "p", "k") == [0, 0, 0], **{**KURZ_E, **VORH, **KAPPEN, "soc": 20, "haus": lambda t: 480, "sensor.morgen": "10",
     "input_text.ein_werte": FENSTER.replace("45", "15")}, ereignisse={**hand_auto, zeit(14): lambda w: setattr(w, "soc", 60)})
lauf("Einspeisen, Ziel im Ausfall erreicht: endet nach der Rückkehr und beginnt nicht neu", lambda w: wann(w) == [17.0] and len(w.schreib) == 4
     and nz(w, "f") > 0, **KURZ_E, ereignisse=aus((570, 990), dazu={zeit(12): lambda w: setattr(w, "soc", 44)}))
lauf("Zeitfenster endet im Ausfall, Kappen eingeschaltet: Kappen beginnt erst nach der Rückkehr", lambda w: wann(w) == [30.0]
     and werte(w) == ["manual", -500, 1500, 20, "auto", "manual", -500] and w.schreib[5][0] == zeit(37), **{**KURZ_E, **KAPPEN, "soc": 22,
     "input_text.ein_werte": FENSTER.replace("45", "15")}, ereignisse=aus((1770, 2190)))
lauf("Kappen läuft, Zeitfenster beginnt im Ausfall: Kappen läuft weiter", steht, **{**KURZ, **KURZ_E, **KAPPEN, "soc": 20, "haus": lambda t: 480,
     "input_text.ein_werte": FENSTER}, ereignisse=aus((270, 510)))

# B-265 (1.79.5): Im Eigenverbrauch steht schon ein eigener Zielwert, den die Automation nicht gesetzt hat: nach 10 Minuten einmal melden
FREMD = {"select.sco": "manual"}
WARTET = "wartet: Im Eigenverbrauch steht|is waiting: self-consumption"


def wartet(*minuten, r=1):
    """gemeldet in diesen Minuten nach 18:00, mit Logbuch; sonst nichts geschrieben"""
    return lambda w: ([round((t - T0).total_seconds() / 60) for t, m in w.notiz if re.search(WARTET, m)] == list(minuten) and len(w.notiz) == len(minuten)
                      and [m for _, m in w.log if re.search(WARTET, m)] == [" ".join(m.split()) for _, m in w.notiz] and not w.schreib and nz(w, "w", "r") == [0, r])


text = lambda *teile: lambda w: all(re.search(x, w.notiz[0][1]) for x in teile)
beide = lambda *f: lambda w: all(g(w) for g in f)
lauf("Kappen, fremder Zielwert -300 W: einmal gemeldet", beide(wartet(11), text("Spitzenkappen|Capping", r"\(-300 W\)")), **{**KURZ, **FREMD, "stunden": 3},
     ereignisse={T0 + timedelta(seconds=1): laeuft(-300)})
lauf("Einspeisen, fremder Zielwert: einmal gemeldet", beide(wartet(15), text("Einspeisen|Feed-in", r"\(20 W\)")), **{**KURZ_E, **FREMD})
lauf("Fremder Zielwert, danach auf automatisch: kappt", lambda w: len(w.notiz) == 1 and werte(w) == ["manual", -500] and nz(w, "w", "s", "r") == [-500, "ok", 0],
     **{**KURZ, **FREMD, "stunden": 1}, ereignisse={zeit(20, 30): setze(select__sco="auto")})
lauf("Fremder Zielwert zweimal, dazwischen automatisch: zweimal gemeldet", lambda w: len(w.notiz) == 2 and w.notiz[1][0] == zeit(51),
     **{**KURZ, **FREMD, "stunden": 1.2}, ereignisse={zeit(20, 30): setze(select__sco="auto", input_select__ls="Aus"), zeit(40, 30): setze(select__sco="manual", input_select__ls="Aktiv")})
lauf("Fremder Zielwert, nach 8 min auf automatisch: nichts gemeldet", lambda w: not w.notiz and werte(w) == ["manual", -500], **{**KURZ, **FREMD},
     ereignisse={zeit(8, 30): setze(select__sco="auto")})
lauf("Fremder Zielwert, nichts zu tun (Akku voll genug): nichts gemeldet", wartet(r=0), **{**KURZ, **FREMD, "soc": 70, "stunden": 1})
lauf("Fremder Zielwert, nur beobachten: nichts gemeldet", lambda w: not w.notiz and not w.schreib and nz(w, "r") == 0, **{**KURZ, **FREMD, "input_select.ls": "Nur beobachten"})
lauf("Fremder Zielwert, Laden & Halten läuft: nichts gemeldet", wartet(r=0), **{**KURZ, **FREMD, "input_boolean.halten": "on"})
lauf("Fremder Zielwert, Ladestand fällt 40 s aus: Die Zeit läuft weiter", wartet(11), **{**KURZ, **FREMD}, ereignisse=aus((280, 320)))
lauf("Fremder Zielwert gemeldet, dann Stufe „Aus“: Der Merker wird leer", wartet(11, r=0), **{**KURZ, **FREMD}, ereignisse={zeit(15, 30): setze(input_select__ls="Aus")})
lauf("Fremder Zielwert gemeldet, Akku kurz voll genug: nicht noch einmal", wartet(11), **{**KURZ, **FREMD, "stunden": 1.5},
     ereignisse={zeit(20): lambda w: setattr(w, "soc", 60), zeit(40): lambda w: setattr(w, "soc", 20)})
lauf("Merker eines eigenen Einspeisens verloren, Zielwert 1500 W bleibt stehen: gemeldet", beide(wartet(15), text(r"\(1500 W\)")), **{**KURZ_E, **FREMD},
     ereignisse={T0 + timedelta(seconds=1): laeuft(1500)})


# ---- Netzziel: zufällige Anlagen und Eingriffe ----
def zufall(nr, lagen):
    """Anlage Nr. nr: (Zufallszahlen, Lage des Ladestands, Beginn, Angaben für Welt)"""
    z = random.Random(nr)
    t0 = T0.replace(hour=z.choice([1, 18, 20, 20, 22]), minute=z.choice([0, 20, 50]))
    w0 = z.choice([0, 0, -500, -1200, 1500])
    start = int(t0.replace(hour=20, minute=0).timestamp())
    sco = "manual" if w0 and z.random() < 0.8 else z.choice(["auto", "auto", "auto", "manual"])
    merker = {"w": w0, "s": z.choice(["ok", "ok", "neu", "weg"]) if w0 else "", "p": 0 if w0 else z.choice([0, 0, 1]),
              "k": {-500: 1, -1200: 2}.get(w0, z.choice([0, 1, 2, 3])), "f": z.choice([0, 0, start]), "b": z.choice([0, start]), "r": 0}
    st = {"input_select.ls": z.choice(["Aus", "Nur beobachten", "Aktiv", "Aktiv", "Aktiv"]), "input_select.ein": z.choice(["Aus", "Nur beobachten", "Aktiv", "Aktiv"]),
          "input_text.ls_werte": z.choice([KAPPEN["input_text.ls_werte"]] * 3 + ['{"ka":1,"k":[[30,800]],"m":[12]}', '{"ka":0}', ""]),
          "input_text.ein_werte": z.choice([EINSP["input_text.ein_werte"]] * 3 + ['{"a":"18:10","e":"18:30","p":900,"s":20,"m":[12]}',
                                                                                  '{"a":"22:30","e":"01:30","m":[12]}', ""]),
          "input_select.modus": z.choice(["Automatik"] * 14 + ["Entladen"]), "input_boolean.halten": z.choice(["off"] * 14 + ["on"]),
          "select.steuer": z.choice(["auto"] * 14 + ["unavailable", "block_discharging"]), "select.sco": sco,
          "input_text.nz": json.dumps(merker) if w0 or z.random() < 0.6 else "unknown", "sensor.morgen": z.choice(["30", "30", "10"])}
    lage = z.choice(lagen)
    dann = {t0: {"alt": lambda w: setattr(w, "soc_fest", t0 - timedelta(minutes=58)), "fehlt": attr(soc_fehlt=True),
                 "lange weg": lambda w: (setattr(w, "soc_weg", True), w.ablesen(), w.geaendert.update({"sensor.soc": t0 - timedelta(hours=1)}))
                 }.get(lage, lambda w: None), t0 + timedelta(seconds=1): laeuft(w0 or 20)}
    for _ in range(z.choice([0, 1, 2, 3])):
        dann[t0 + timedelta(seconds=z.randrange(20, 1300))] = z.choice([
            setze(select__sco="auto"), laeuft(50), laeuft(-300), setze(input_select__ls="Aus"), setze(input_select__ls="Aktiv"),
            setze(input_select__ein="Aktiv"), setze(input_boolean__halten="on"), setze(input_boolean__halten="off")]
            + ([runter, rauf] if lage != "lange weg" else []))
    tot = [(t0 + timedelta(seconds=a), t0 + timedelta(seconds=a + 240)) for a in [z.randrange(0, 900)] if z.random() < 0.3]
    haus = z.choice([200, 480, 3000])
    return z, lage, t0, dict(soc=z.choice([8, 13, 17, 20, 22, 26, 46, 70, 70]) + 0.4, haus=lambda t: haus, sco_tot=tot, ereignisse=dann, nur_nz=True,
                             ein2=z.choice([None, {"forecast_entity": "sensor.morgen"}]), **st)


def vergleich(alt, faelle=320):
    """Ladestand lesbar, alt, seit Stunden weg oder gar nicht da: gleiche Dienste, gleiche Reihenfolge, gleiche Werte"""
    def ohne(w):
        """Dienste und Zustände ohne das, was B-265 (1.79.5) dazubringt: die Meldung und ihre Zeit im Merker („r“ ohne eigenen Zielwert)"""
        def r0(v):
            m = json.loads(v) if str(v).startswith("{") else {}
            return json.dumps({**m, "r": 0}, sort_keys=True) if m.get("w") == 0 else v
        L, zuletzt = [], r0(w.anfang)
        for t, a, ziel, data in w.dienste:
            if ziel == "input_text.nz":
                v = json.loads(data)["value"]
                v = r0(v if isinstance(v, str) else json.dumps(v))
                if v == zuletzt:
                    continue
                data = zuletzt = v
            elif re.search(WARTET, json.loads(data).get("message", "")):
                continue
            L.append((t, a, ziel, data))
        return L, {**w.st, "input_text.nz": r0(w.st["input_text.nz"])}, w.fehler
    anders, dienste, fehler, eingriffe = [], 0, 0, 0
    for nr in range(faelle):
        _, lage, t0, kw = zufall(nr, ["da"] * 6 + ["alt", "lange weg", "fehlt"])
        paar = [Welt(t0, nz=datei, **kw) for datei in (alt, None)]
        for w in paar:
            w.anfang = w.st["input_text.nz"]
            for _ in range(150):
                w.schritt()
        a, n = paar
        dienste, fehler, eingriffe = dienste + len(a.dienste), fehler + len(n.fehler), eingriffe + len(a.schreib)
        if ohne(a) != ohne(n):
            anders.append((nr, lage))
    R.append(not anders and not fehler and eingriffe > faelle)
    print(f"{'ok ' if R[-1] else 'FEHLER'} Vergleich mit {os.path.basename(alt)}: {faelle} Fälle, {dienste} Dienste, davon {eingriffe} am "
          f"Wechselrichter, anders: {anders[:10] or 'keiner'}, Abbrüche: {fehler}")


def nichts_neues(faelle=70):
    """Zufällige Ausfälle bis 9 min: Solange der Ladestand fehlt, schaltet nichts auf „manual“, und als Zielwert kommt nur der schon
    gemerkte oder der Parkwert 20 W"""
    falsch, fehler, im_ausfall = [], 0, 0
    for nr in range(1000, 1000 + faelle):
        z, _, t0, kw = zufall(nr, ["da"])
        a = z.randrange(50, 500)
        kw["ereignisse"] = {k: v for k, v in kw["ereignisse"].items() if v is not rauf}  # ein Neustart beginnt die 15 Minuten neu
        w = Welt(t0, **kw)
        von, bis, gemerkt = t0 + timedelta(seconds=a), t0 + timedelta(seconds=a + z.choice([20, 40, 200, 540])), None
        w.ereignisse.update({von: attr(soc_weg=True), bis: attr(soc_weg=False)})
        for _ in range(110):
            if w.now < von:
                m = json.loads(w.st["input_text.nz"]) if w.st["input_text.nz"].startswith("{") else {"w": 0}
                gemerkt = m["w"]
            w.schritt()
        neu = [(ziel, v) for t, ziel, v in w.schreib if von <= t < bis and v not in ("auto", 20)]
        im_ausfall += len([1 for t, _, _ in w.schreib if von <= t < bis])
        fehler += len(w.fehler)
        if any(v != gemerkt for _, v in neu):
            falsch.append((nr, gemerkt, neu))
    R.append(not falsch and not fehler and im_ausfall > 0)
    print(f"{'ok ' if R[-1] else 'FEHLER'} Zufällige kurze Ausfälle: {faelle} Fälle, {im_ausfall} Schreibbefehle im Ausfall, falsch: {falsch[:5] or 'keiner'}, "
          f"Abbrüche: {fehler}")


if os.environ.get("NZ_ALT"):
    vergleich(os.environ["NZ_ALT"])
elif len(sys.argv) == 1 or sys.argv[-1] == "-v":
    nichts_neues()

print(f"\n{sum(R)} von {len(R)} bestanden")
sys.exit(0 if R and all(R) else 1)
