"""Ablauf-Test für fronius_akku_lade_grenze.yaml (ohne Home Assistant), vor allem für kurze Ausfälle der Sensoren (B-238, 1.79.0).

Die Automation läuft in Sekunden-Schritten gegen eine einfache Anlage: PV, Haus, Akku und ein Wechselrichter mit Steuermodus und
PV-Ladebegrenzung (beim Wählen auf dem Maximum, nur in „PV-Ladebegrenzung“ und „Entladen sperren“ lesbar). Akku-Steuerung, Laden &
Halten und Lade-Bremse sind nur so weit nachgebaut, wie sie am Wechselrichter schreiben. Werte sind erfunden.

- Sensoren mit last_changed: Bei einem Ausfall sind sie „unavailable“; ein Neustart von Home Assistant setzt last_changed neu.
- Wie in Home Assistant: oberste Variablen und Bedingungen beim Auslösen, mode: single, Variablen aus inneren Blöcken gelten außen
  nicht, ein Fehler in einer Vorlage beendet den Lauf (hier: der Ablauf gilt als nicht bestanden).
- „Fund 1“ bis „Fund 4“ sind die vier Fälle aus B-238: Ladestand fehlt, dasselbe im Halten über die Entladesperre, Anzahl Türme fehlt bei
  „Grenze je Turm“, „lädt nicht mehr“ stimmt nicht. „Hart“: Gründe, die auch im Ausfall sofort wirken.
- „neu“ heißt: Der Ablauf muss mit der Fassung davor (v1.78.1) durchfallen, das wird mitgeprüft.
- Vergleich mit der Fassung davor ohne kurze Ausfälle: gleiche Dienste, Merker und Texte zur gleichen Sekunde. Gewollte
  Unterschiede: „lädt nicht mehr“ löst nur noch, wenn der Akku auch jetzt nicht lädt, und zwei Texte nennen nicht mehr Laden & Halten
  als Grund für ein gesperrtes Entladen (es kann auch etwas anderes gesperrt haben).

Aufruf (im Repository): python3 dev/akku-steuerung/test_lade_grenze.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Anderer Blueprint (englisch, alte Fassung): LG=<datei> …   Fassung davor aus einer Datei statt aus Git: ALT=<datei> …
"""
import functools
import itertools
import json
import os
import random
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HIER, "test_laden_halten.py"), encoding="utf-8") as f:
    kern, marke, _ = f.read().partition("\nclass Sim:")  # nur Vorlagen-Umgebung und Hilfen
assert marke, "test_laden_halten.py ist anders aufgebaut als erwartet"
__file__ = os.path.join(HIER, "test_laden_halten.py")
exec(compile(kern, __file__, "exec"))
env.undefined = jinja2.StrictUndefined  # eine Variable, die es (noch) nicht gibt, ist ein Fehler
env.filters["states"] = lambda e: WELT.states(e)

BP = os.environ.get("LG") or os.path.join(HIER, "../../blueprints/automation/fronius_akku_lade_grenze.yaml")
V = "-v" in sys.argv
SUCHE = next((a.lower() for a in sys.argv[1:] if a != "-v"), "")
SOC, POWER, TUERME = "sensor.soc", "sensor.leistung", "sensor.tuerme"
ALLE = (SOC, POWER, TUERME)
STUFE, WERTE, MERKER, MODUS = "input_select.grenze", "input_text.grenze_werte", "input_text.grenze_merker", "input_select.modus"
BREMSE, BREMSE_STUFE, BREMSE_W = "input_boolean.bremse", "input_select.bremse", "input_number.bremse"
WR, ZAHL, BACKUP, NETZ = "select.steuer", "number.pv_grenze", "binary_sensor.backup", "sensor.netzstatus"
EIN = dict(soc_entity=SOC, power_entity=POWER, towers_entity=TUERME, cap_mode_entity=STUFE, cap_values_entity=WERTE, cap_memo_entity=MERKER,
           mode_entity=MODUS, brake_active_entity=BREMSE, brake_mode_entity=BREMSE_STUFE, brake_limit_entity=BREMSE_W,
           storage_mode_entity=WR, pv_limit_entity=ZAHL, backup_entities=[BACKUP], grid_status_entities=[NETZ],
           release_actions=[{"action": "script.raten"}],
           notify_actions=[{"action": "notify.x", "data": {"title": "{{ title }}", "message": "{{ message }}"}}])
T0 = datetime(2026, 6, 7, 12, 0, tzinfo=timezone.utc)
WELT = None


def lade(text):
    d = yaml.load(text, Loader=L)
    return resolve({k: v for k, v in d.items() if k != "blueprint"}, {**vorgaben(d["blueprint"]["input"]), **EIN})


def wert(text):
    """Ergebnis einer Vorlage wie in Home Assistant: ohne Rand, Zahlen, Listen und Wahrheitswerte als solche"""
    s = text.strip()
    try:
        v = ast.literal_eval(s)
        return s if isinstance(v, (str, set)) else v
    except (ValueError, SyntaxError, MemoryError):
        return s


class Welt:
    """pv/soc: Zahl oder Funktion Sekunde → Wert; ereignisse: {Sekunde: Funktion(welt)}; ausfall: (von, bis, Sensoren), Ende offen;
    fehlt: Entitäten, die es nicht gibt; lange_weg: Sensoren, die schon seit einer Stunde nichts liefern; neustart: (aus, an)."""

    def __init__(self, bp, pv=9500, haus=500, soc=85, wr="auto", zahl=None, merker="", stufe="Aktiv", werte="", tuerme=1, modus="Automatik",
                 ereignisse=None, ausfall=(), fehlt=(), lange_weg=(), neustart=(), kw=False, wr_fehl=0, zahl_fehl=0, zahl_max=12800, st=None):
        self.bp, self.t = bp, 0
        self.pv, self.haus, self.soc, self.tuerme = pv, haus, soc, tuerme
        self.ereignisse, self.ausfall = dict(ereignisse or {}), [(a, b, set(s), *x) for a, b, s, *x in ausfall]
        self.fehlt, self.lange_weg, self.neustart, self.kw = set(fehlt), set(lange_weg), list(neustart), kw
        self.wr_fehl, self.zahl_fehl, self.max, self.ha_aus = wr_fehl, zahl_fehl, zahl_max, False
        self.z, self.offen, self.fuer, self.ausgeloest = {}, [], [], []  # offen: (fällig, Funktion), fuer: Auslöser mit „for“
        self.dienste, self.log, self.fehler, self.notiz, self.merker = [], [], [], [], []
        self.lauf, self.lauf_ab = None, 0
        for e, v in {STUFE: stufe, WERTE: werte, MERKER: merker, MODUS: modus, BREMSE: "off", BREMSE_STUFE: "Aus", BREMSE_W: "0.0", WR: wr,
                     ZAHL: "unavailable", BACKUP: "off", NETZ: "on_grid", **(st or {})}.items():
            self.setze(e, v, still=True)
        if wr in ("pv_charge_limit", "block_discharging"):
            self.setze(ZAHL, str(float(zahl if zahl is not None else zahl_max)), still=True)
        self.states = Zustaende(self)
        self.glob = dict(states=self.states, now=lambda: self.jetzt, is_state=lambda e, v: (self.zustand(e) or St(state=None)).state == v,
                         state_attr=lambda e, a: self.attr(e, a), none=None)
        self.fuehler(start=True)
        self.start_dienste = 0

    @property
    def jetzt(self):
        return T0 + timedelta(seconds=self.t)

    # ---- Zustände ----
    def zustand(self, e):
        assert isinstance(e, str) and "." in e, f"Invalid entity ID '{e}'"
        if e in self.fehlt:
            return None
        return self.z[e]  # eine Entität, die der Nachbau nicht kennt, ist ein Fehler

    def attr(self, e, a):
        if self.zustand(e) is None or self.z[e].state == "unavailable" and a == "max":
            return None
        return {(ZAHL, "max"): self.max, (POWER, "unit_of_measurement"): "kW" if self.kw else "W"}.get((e, a))

    def setze(self, e, v, still=False):
        v, alt = str(v), self.z.get(e)
        if alt and alt.state == v:
            alt.last_reported = self.jetzt
            return
        self.z[e] = St(state=v, last_changed=self.jetzt, last_reported=self.jetzt)
        if e == MERKER:
            self.merker.append((self.t, v))
        if still or self.ha_aus:
            return
        for tr in self.bp["triggers"]:
            if tr["trigger"] == "state" and e in (tr["entity_id"] if isinstance(tr["entity_id"], list) else [tr["entity_id"]]):
                if tr.get("to") in (None, v):
                    if tr.get("for"):
                        self.fuer.append((self.t + tr["for"]["seconds"], e, self.z[e].last_changed, tr["id"]))
                    else:
                        self.ausgeloest.append(tr["id"])

    def laden_w(self):
        """Was der Akku gerade wirklich nimmt (negativ: er entlädt)"""
        wr, plus = self.z[WR].state, (self.pv(self.t) if callable(self.pv) else self.pv) - self.haus
        if wr == "charge_from_grid":
            return 2500
        if wr in ("pv_charge_limit", "block_discharging") and plus > 0 and is_number(self.z[ZAHL].state):
            plus = min(plus, float(self.z[ZAHL].state))
        return 0 if wr == "block_discharging" and plus < 0 else plus

    def fuehler(self, start=False):
        w = -self.laden_w()
        soc = self.soc(self.t) if callable(self.soc) else self.soc
        for e, v in ((SOC, soc), (POWER, round(w / 1000, 3) if self.kw else round(w)), (TUERME, self.tuerme)):
            if e in self.fehlt:
                continue
            weg = "unavailable" if e in self.lange_weg else next(
                ((x or ["unavailable"])[0] for a, b, s, *x in self.ausfall if a <= self.t < b and e in s), None)
            self.setze(e, weg or v, still=start)
            if start and e in self.lange_weg:
                self.z[e].last_changed = self.jetzt - timedelta(hours=1)

    # ---- Wechselrichter ----
    def steuermodus(self, option):
        self.setze(WR, option)
        self.setze(ZAHL, str(float(self.max)) if option in ("pv_charge_limit", "block_discharging") else "unavailable")

    # ---- Ablauf ----
    def r(self, x, ctx):
        if isinstance(x, dict):
            return {k: self.r(v, ctx) for k, v in x.items()}
        if isinstance(x, list):
            return [self.r(v, ctx) for v in x]
        return wert(self.roh(x, ctx)) if isinstance(x, str) and ("{{" in x or "{%" in x) else x

    def roh(self, x, ctx):
        global WELT
        WELT = self
        return env.from_string(str(x)).render(**ctx).strip()

    def wahr(self, bedingungen, ctx):
        assert all(c["condition"] == "template" for c in bedingungen)
        return all(self.r(c["value_template"], ctx) is True for c in bedingungen)

    def seq(self, schritte, ctx):
        for s in schritte or []:
            if "variables" in s:
                for k, v in s["variables"].items():
                    ctx[k] = self.r(v, ctx)
            elif "if" in s:
                yield from self.seq(s["then"] if self.wahr(s["if"], ctx) else s.get("else"), dict(ctx))
            elif "choose" in s:
                yield from self.seq(next((c["sequence"] for c in s["choose"] if self.wahr(c["conditions"], ctx)), s.get("default")), dict(ctx))
            elif "repeat" in s:
                for i in itertools.count(1):
                    innen = {**ctx, "repeat": St(index=i)}
                    yield from self.seq(s["repeat"]["sequence"], innen)
                    if self.wahr(s["repeat"]["until"], innen):
                        break
            elif "delay" in s:
                for _ in range(int(self.r(s["delay"]["seconds"], ctx))):
                    yield
            elif "wait_template" in s:
                h, m, sek = map(int, s["timeout"].split(":"))
                assert s["continue_on_timeout"] is True
                for _ in range(h * 3600 + m * 60 + sek):
                    if self.r(s["wait_template"], ctx) is True:
                        break
                    yield
            elif "condition" in s:
                if not self.wahr([s], ctx):
                    raise Stop()
            elif "stop" in s:
                raise Stop()
            elif "action" in s:
                self.aktion(s["action"], (s.get("target") or {}).get("entity_id"), s.get("data") or {}, ctx)
            else:
                raise AssertionError(f"unbekannter Schritt {s}")

    def aktion(self, a, ziel, data, ctx):
        if a == "logbook.log":
            self.log.append((self.t, " ".join(self.roh(data["message"], ctx).split())))
        elif a == "notify.x":
            self.notiz.append((self.t, self.roh(data["message"], ctx)))
        elif a == "script.raten":
            self.dienste.append((self.t, "raten", None, self.lauf_ab))
        elif a == "input_text.set_value":
            v = self.roh(data["value"], ctx)
            assert ziel == MERKER and len(v) <= 100 and (v == "" or isinstance(json.loads(v), dict)), f"Merker: {v}"
            self.setze(ziel, v)
        elif a == "select.select_option":
            v = self.r(data["option"], ctx)
            assert ziel == WR and v in OPTIONEN, v
            self.dienste.append((self.t, "modus", v, self.lauf_ab))
            if self.wr_fehl > 0:
                self.wr_fehl -= 1
            else:
                self.offen.append((self.t + 2, lambda: self.steuermodus(v)))
        elif a == "number.set_value":
            v = float(self.r(data["value"], ctx))
            assert ziel == ZAHL and 100 <= v <= self.max, f"PV-Ladebegrenzung {v}"
            da = self.z[ZAHL].state != "unavailable"  # sonst lässt Home Assistant die Zahl aus (ohne Fehler)
            self.dienste.append((self.t, "zahl" if da else "zahl ins Leere", v, self.lauf_ab))
            if not da:
                pass
            elif self.zahl_fehl > 0:
                self.zahl_fehl -= 1
            else:
                self.offen.append((self.t + 1, lambda: self.setze(ZAHL, v) if self.z[ZAHL].state != "unavailable" else None))
        elif a == "homeassistant.save_persistent_states":  # B-251
            assert not ziel and not data
            self.gesichert = getattr(self, "gesichert", []) + [(self.t, self.z[MERKER].state)]
        else:
            raise AssertionError(f"unbekannt: {a} {ziel}")

    def ausloesen(self, kennung):
        if self.lauf:  # mode: single
            return
        try:
            ctx = {**self.glob, "trigger": St(id=kennung)}
            for k, v in self.bp["variables"].items():
                ctx[k] = self.r(v, ctx)
            if self.wahr(self.bp["conditions"], ctx):
                self.lauf, self.lauf_ab = self.seq(self.bp["actions"], ctx), self.t
        except Exception as e:
            self.fehler.append((self.t, f"{type(e).__name__}: {e}"))

    def weiter(self):
        try:
            if self.lauf:
                next(self.lauf)
        except (StopIteration, Stop):
            self.lauf = None
        except Exception as e:
            self.fehler.append((self.t, f"{type(e).__name__}: {e}"))
            self.lauf = None

    def schritt(self):
        self.t += 1
        for a, b in self.neustart:
            if self.t == a:
                self.ha_aus, self.lauf, self.fuer = True, None, []
            elif self.t == b:
                self.ha_aus = False
                for z in self.z.values():
                    z.last_changed = z.last_reported = self.jetzt
        for f in [f for wann, f in self.offen if wann <= self.t]:
            f()
        self.offen = [x for x in self.offen if x[0] > self.t]
        if self.t in self.ereignisse:
            self.ereignisse.pop(self.t)(self)
        self.fuehler()
        faellig = [x for x in self.fuer if x[0] <= self.t]
        self.fuer = [x for x in self.fuer if x[0] > self.t]
        kennungen, self.ausgeloest = self.ausgeloest, []
        if self.ha_aus:
            return
        kennungen += [k for _, e, seit, k in faellig if self.z[e].last_changed == seit]
        for tr in self.bp["triggers"]:
            if tr["trigger"] == "time_pattern" and int(tr["seconds"]) == self.t % 60:
                kennungen.append(tr["id"])
            elif tr["trigger"] == "homeassistant" and any(b == self.t for _, b in self.neustart):
                kennungen.append(tr["id"])
            else:
                assert tr["trigger"] in ("time_pattern", "homeassistant", "state"), tr
        for k in kennungen:
            self.ausloesen(k)
        self.weiter()

    # ---- Auswertung ----
    def d(self, ab=0, bis=10**9):
        """Schreiben am Wechselrichter: (Sekunde, was, Wert)"""
        return [x[:3] for x in self.dienste if ab <= x[0] < bis]

    def was(self, ab=0, bis=10**9):
        return [x[1:] for x in self.d(ab, bis)]

    def m(self):
        s = self.z[MERKER].state
        return json.loads(s) if s.startswith("{") else {}

    def steht(self, w=5000, wr="pv_charge_limit"):
        return self.z[WR].state == wr and is_number(self.z[ZAHL].state) and float(self.z[ZAHL].state) == w

    def bild(self):
        """alles, was die Automation getan hat"""
        return dict(dienste=self.d(), log=self.log, merker=self.merker, notiz=self.notiz, fehler=self.fehler)


class Zustaende:
    def __init__(self, w):
        self.w = w

    def __call__(self, e):
        z = self.w.zustand(e)
        return z.state if z else "unknown"

    def __getitem__(self, e):
        return self.w.zustand(e)


def alte_fassung():
    if os.environ.get("ALT"):
        return open(os.environ["ALT"], encoding="utf-8").read()
    name = "fronius_akku_lade_grenze" + ("_en" if "_en" in os.path.basename(BP) else "") + ".yaml"
    return subprocess.run(["git", "show", f"v1.78.1:blueprints/automation/{name}"], cwd=HIER, capture_output=True, text=True, check=True).stdout


NEU, ALT_TEXT = lade(open(BP, encoding="utf-8").read()), alte_fassung()
ALT = lade(ALT_TEXT)
# für den Vergleich: die alte Fassung mit den gewollten Unterschieden
STELLE = "m_q > 0 and jetzt - m_q >= 120 -%}"
assert ALT_TEXT.count(STELLE) == 1
ALT_GLEICH = ALT_TEXT.replace(STELLE, "m_q > 0 and jetzt - m_q >= 120 and laden < 50 -%}")
for alt, neu in ((("while charge & hold blocks discharging", "while discharging is blocked"), ("– charge & hold keeps blocking discharging", "– discharging stays blocked"))
                 if "_en" in os.path.basename(BP) else
                 (("während Laden & Halten das Entladen sperrt", "während das Entladen gesperrt ist"), ("– Laden & Halten sperrt weiter das Entladen", "– das Entladen bleibt gesperrt"))):
    ALT_GLEICH, n = re.subn(r"\s+".join(map(re.escape, alt.split())), neu, ALT_GLEICH)  # im englischen Blueprint stehen Umbrüche dazwischen
    assert n == 1, (n, alt)
ALT_GLEICH = lade(ALT_GLEICH)
R = []


def welt(bp, dauer=400, **kw):
    w = Welt(bp, **kw)
    for _ in range(dauer):
        w.schritt()
    return w


def zeige(ok, name, w=None, mehr=""):
    R.append(ok)
    if ok and not V:
        return
    print(f"{'ok    ' if ok else 'FEHLER'} {name}{' – ' + mehr if mehr else ''}")
    if w and (V or not ok):
        print("       geschrieben:", w.d()[:12], "| Merker:", w.z[MERKER].state)
        print("       Logbuch:", " | ".join(f"{t} {m}" for t, m in w.log[:6]) or "–", "| Abbrüche:" if w.fehler else "", w.fehler[:2] or "")


def fall(name, check, neu=False, **kw):
    """neu: muss mit der Fassung davor durchfallen"""
    if SUCHE not in name.lower():
        return
    def gut(w):
        return not w.fehler and not any("-1 %" in m for _, m in w.log) and bool(check(w))
    w = welt(NEU, **kw)
    zeige(gut(w), name, w)
    if neu:
        a = welt(ALT, **kw)
        zeige(not a.fehler and not check(a), name + " (Fassung davor fällt durch)", a)


def wie_ohne(name, neu=False, ab=0, mindestens=1, **kw):
    """Der Ausfall ändert nichts: gleiche Dienste zur gleichen Sekunde wie derselbe Ablauf ohne Ausfall"""
    ohne = welt(NEU, **{**kw, "ausfall": ()})
    fall(name, lambda w: not ohne.fehler and w.d(ab) == ohne.d(ab) and len(ohne.d(ab)) >= mindestens, neu=neu, **kw)


# ---- Ausgangslagen und Eingriffe ----
def merk(**kw):
    return json.dumps(kw, separators=(",", ":"))


STEHT = dict(wr="pv_charge_limit", zahl=5000, merker=merk(s="an", w=5000, t=1))
HALTEN = dict(wr="block_discharging", zahl=5000, merker=merk(s="an", w=5000, t=1, g="halten"))
JE_TURM = '{"p":3000,"t":1}'
TURM = dict(wr="pv_charge_limit", zahl=6000, merker=merk(s="an", w=6000, t=1), werte=JE_TURM, tuerme=2)
TURM_IMMER = {**TURM, "werte": '{"p":3000,"t":1,"a":1}'}
TURM_HALTEN = {**TURM_IMMER, "wr": "block_discharging", "merker": merk(s="an", w=6000, t=1, g="halten")}


def st(e, v):
    return lambda w: w.setze(e, v)


def modus(neu, steuer):  # Akku-Steuerung: erst der Helfer, eine Sekunde später der Wechselrichter
    return lambda w: (w.setze(MODUS, neu), w.offen.append((w.t + 1, lambda: w.steuermodus(steuer))))


def halten(w):
    w.steuermodus("block_discharging")


def halten_ende(w):
    w.steuermodus("auto")


def bremse_an(w):
    w.setze(BREMSE_STUFE, "Aktiv"), w.setze(BREMSE_W, "1800.0"), w.setze(BREMSE, "on"), w.setze(ZAHL, "1800.0")


def bremse_aus(w):  # gibt an die Lade-Grenze zurück: Begrenzung aus deren Merker
    w.setze(ZAHL, str(float(w.m().get("w", w.max)))), w.setze(BREMSE_W, "0.0"), w.setze(BREMSE, "off")


def nichts(w, ab=0, log=True):
    return w.d(ab) == [] and (not log or [x for x in w.log if x[0] >= ab] == [])


GELOEST = [("zahl", 12800.0), ("modus", "auto"), ("raten", None)]
BEGRENZT = [("modus", "pv_charge_limit"), ("zahl", 5000.0)]
wolke = lambda a, b: (lambda t: 0 if a <= t < b else 9500)

# ---- ohne Ausfall: die Grenze tut, was sie soll ----
fall("Begrenzt bei 85 %", lambda w: w.was() == BEGRENZT and w.steht() and w.m()["w"] == 5000 and len(w.log) == 1)
fall("Begrenzt bei 78 % nicht", lambda w: nichts(w), soc=78)
fall("Löst unter 77 %", lambda w: w.was() == GELOEST and "77" in w.log[0][1] and w.m() == {}, soc=lambda t: 78 if t < 100 else 76, **STEHT)
fall("Löst nach 2 min ohne Laden", lambda w: w.was() == GELOEST and 220 <= w.d()[0][0] <= 255, pv=wolke(100, 999), **STEHT)
fall("Je Turm: 2 x 3 kW", lambda w: w.steht(6000) and w.m()["w"] == 6000, werte=JE_TURM, tuerme=2)

# ---- Fund 1: Ladestand (und alle anderen Sensoren) kurz weg, die eigene Grenze steht ----
for soc in (85, 78):
    for von, dauer in ((100, 20), (100, 40), (105, 1), (45, 60), (100, 540), (100, 615), (100, 899)):
        fall(f"Fund 1: Ausfall {dauer} s ab {von} bei {soc} %: nichts geschrieben", lambda w: nichts(w) and w.steht() and w.m() == json.loads(STEHT["merker"]),
             neu=True, soc=soc, ausfall=[(von, von + dauer, ALLE)], dauer=von + dauer + 120, **STEHT)
    fall(f"Fund 1: Ausfall 20 s zwischen zwei Takten bei {soc} %: nichts geschrieben", lambda w: nichts(w), soc=soc, ausfall=[(80, 100, ALLE)], **STEHT)
    fall(f"Fund 1: nur der Ladestand fehlt 40 s bei {soc} %", lambda w: nichts(w) and w.steht(), neu=True, soc=soc, ausfall=[(100, 140, [SOC])], **STEHT)
    fall(f"Fund 1: eigene Grenze ohne Merker, 40 s bei {soc} %: bleibt, Merker wird nachgetragen",
         lambda w: nichts(w) and w.steht() and w.m()["w"] == 5000, neu=True, soc=soc, ausfall=[(1, 41, ALLE)], **{**STEHT, "merker": ""})
fall("Fund 1: Ausfall gleich nach dem Begrenzen", lambda w: w.was() == BEGRENZT and w.steht(), neu=True, ausfall=[(30, 70, ALLE)])
fall("Fund 1: immer wieder 30 s weg", lambda w: nichts(w) and w.steht(), neu=True, soc=78, dauer=1500,
     ausfall=[(a, a + 30, ALLE) for a in range(100, 1400, 70)], **STEHT)
fall("Fund 1: „immer“, 40 s", lambda w: nichts(w) and w.steht(), soc=30, werte='{"a":1}', ausfall=[(100, 140, ALLE)], **STEHT)
fall("Fund 1: Ladestand fällt im Ausfall unter 77 %: löst danach",
     lambda w: w.was() == GELOEST and 140 <= w.d()[0][0] <= 170 and "77" in w.log[0][1], neu=True, soc=lambda t: 78 if t < 100 else 76,
     ausfall=[(100, 140, ALLE)], **STEHT)
fall("Fund 1: 16 min weg: löst nach 15 min, begrenzt nach der Rückkehr neu",
     lambda w: w.was(0, 1060) == GELOEST and 1000 <= w.d()[0][0] <= 1030 and "77" not in w.log[0][1] and w.was(1060) == BEGRENZT and w.steht(), neu=True,
     ausfall=[(100, 1060, ALLE)], dauer=1200, **STEHT)
fall("Fund 1: bleibt weg: löst einmal nach 15 min", lambda w: w.was() == GELOEST and 1000 <= w.d()[0][0] <= 1030 and len(w.log) == 1, neu=True,
     ausfall=[(100, 9999, ALLE)], dauer=1500, **STEHT)
fall("Fund 1: schon lange weg: löst im nächsten Takt wie bisher", lambda w: w.was() == GELOEST and w.d()[0][0] == 15, lange_weg=[SOC], **STEHT)
fall("Fund 1: Ladestand gibt es nicht: löst im nächsten Takt wie bisher", lambda w: w.was() == GELOEST and w.d()[0][0] == 15, fehlt=[SOC], **STEHT)
fall("Fund 1: Ladestand gibt es nicht: begrenzt nie", lambda w: nichts(w), fehlt=[SOC])

# neu begrenzt wird ohne Ladestand nicht (Leistung hier aus einer anderen Quelle)
fall("Ohne Ladestand nicht neu begrenzen", lambda w: w.d()[0][0] >= 200 and w.was() == BEGRENZT, ausfall=[(1, 200, [SOC])])
fall("Ohne Ladestand nicht neu begrenzen, Wechselrichter fiel selbst auf „auto“ zurück (Merker steht noch)",
     lambda w: w.d()[0][0] >= 200 and w.was() == BEGRENZT and w.steht(), ausfall=[(100, 200, [SOC])], ereignisse={110: halten_ende}, **STEHT)

# Neustart von Home Assistant mitten im Ausfall: Die Sensoren kommen bis zu 2:30 min später, last_changed beginnt neu
for soc in (85, 78):
    fall(f"Neustart im Ausfall bei {soc} %, Sensoren kommen nach 2:30 min: nichts geschrieben", lambda w: nichts(w) and w.steht(), neu=True, soc=soc,
         ausfall=[(100, 330, ALLE)], neustart=[(120, 180)], dauer=600, **STEHT)
fall("Neustart im Ausfall, Sensoren bleiben weg: löst 15 min nach dem Neustart", lambda w: w.was() == GELOEST and 1080 <= w.d()[0][0] <= 1110, neu=True,
     ausfall=[(100, 9999, ALLE)], neustart=[(120, 180)], dauer=1300, **STEHT)
fall("Neustart ohne Grenze, Sensoren kommen später: begrenzt erst dann", lambda w: w.was() == BEGRENZT and w.d()[0][0] >= 330, soc=85,
     ausfall=[(1, 330, ALLE)], neustart=[(5, 40)], dauer=600)

# ---- Fund 2: Laden & Halten sperrt das Entladen, die Grenze steht in der PV-Ladebegrenzung ----
for soc, dauer in itertools.product((85, 78), (20, 40, 540)):
    fall(f"Fund 2: Halten, Ausfall {dauer} s bei {soc} %", lambda w: nichts(w) and w.steht(5000, "block_discharging"), neu=True, soc=soc,
         ausfall=[(100, 100 + dauer, ALLE)], dauer=dauer + 220, **HALTEN)
fall("Fund 2: Halten, 16 min weg: nach 15 min auf das Maximum, danach wieder begrenzt",
     lambda w: w.was() == [("zahl", 12800.0), ("zahl", 5000.0)] and 1000 <= w.d()[0][0] <= 1030 and w.d()[1][0] >= 1060, neu=True,
     ausfall=[(100, 1060, ALLE)], dauer=1200, **HALTEN)
fall("Fund 2: Halten, Neustart im Ausfall", lambda w: nichts(w) and w.steht(5000, "block_discharging"), neu=True, ausfall=[(100, 330, ALLE)],
     neustart=[(120, 180)], dauer=500, **HALTEN)
wie_ohne("Fund 2: Halten beginnt im Ausfall: die Grenze wird wieder gesetzt wie sonst", neu=True, ausfall=[(100, 300, ALLE)],
         ereignisse={150: halten}, **STEHT)
fall("Fund 2: Halten ohne eigene Grenze, Ladestand kurz weg: begrenzt erst danach", lambda w: w.was() == [("zahl", 5000.0)] and w.d()[0][0] >= 140,
     ausfall=[(1, 140, ALLE)], **{**HALTEN, "merker": "", "zahl": None})
fall("Fund 2: Halten endet im Ausfall: begrenzt nach der Rückkehr neu", lambda w: w.was() == BEGRENZT and w.d()[0][0] >= 200 and w.steht(), neu=True,
     ausfall=[(100, 200, ALLE)], ereignisse={150: halten_ende}, **HALTEN)

# ---- Fund 3: Grenze je Turm, Anzahl kurz weg ----
for name, lage, wr in (("„immer“", TURM_IMMER, "pv_charge_limit"), ("Halten", TURM_HALTEN, "block_discharging")):
    for dauer in (20, 40, 540):
        fall(f"Fund 3: je Turm, {name}, Ausfall {dauer} s", lambda w: nichts(w) and w.steht(6000, wr) and w.m()["w"] == 6000, neu=True,
             ausfall=[(100, 100 + dauer, ALLE)], dauer=dauer + 220, **lage)
fall("Fund 3: je Turm, Ladestand vom Wechselrichter, 40 s", lambda w: nichts(w) and w.steht(6000), neu=True, ausfall=[(100, 140, [POWER, TUERME])], **TURM)
fall("Fund 3: je Turm, alle Sensoren 40 s", lambda w: nichts(w) and w.steht(6000), neu=True, ausfall=[(100, 140, ALLE)], **TURM)
fall("Fund 3: je Turm, Neustart im Ausfall", lambda w: nichts(w) and w.steht(6000), neu=True, ausfall=[(100, 330, ALLE)], neustart=[(120, 180)],
     dauer=500, **TURM_IMMER)
fall("Fund 3: je Turm, Anzahl 16 min weg: nach 15 min ein Turm wie bisher, danach zurück",
     lambda w: w.was() == [("zahl", 3000.0), ("zahl", 6000.0)] and 1000 <= w.d()[0][0] <= 1030 and w.d()[1][0] >= 1060, neu=True,
     ausfall=[(100, 1060, [TUERME])], dauer=1200, **TURM_IMMER)
fall("Fund 3: je Turm, Anzahl gibt es nicht: ein Turm wie bisher", lambda w: w.was() == [("modus", "pv_charge_limit"), ("zahl", 3000.0)],
     werte=JE_TURM, fehlt=[TUERME])
fall("Fund 3: Anzahl kurz weg, keine eigene Grenze: begrenzt erst danach und richtig",
     lambda w: w.was() == [("modus", "pv_charge_limit"), ("zahl", 6000.0)] and w.d()[0][0] >= 140, neu=True, werte=JE_TURM, tuerme=2,
     ausfall=[(1, 140, [TUERME])])
fall("Fund 3: Anzahl kurz weg, Merker noch von der Beobachtung: zählt nicht als eigene Grenze",
     lambda w: w.was() == [("modus", "pv_charge_limit"), ("zahl", 6000.0)] and w.d()[0][0] >= 140, neu=True, werte=JE_TURM, tuerme=2,
     merker=merk(s="beob", b=1, w=4000, t=1), ausfall=[(1, 140, [TUERME])])
fall("Fund 3: Anzahl kurz weg, Halten ohne eigene Grenze: begrenzt erst danach und richtig",
     lambda w: w.was() == [("zahl", 6000.0)] and w.d()[0][0] >= 140, neu=True, ausfall=[(1, 140, [TUERME])], **{**TURM_HALTEN, "merker": "", "zahl": None})
fall("Fund 3: Anzahl kurz weg, eigene Grenze ohne Merker: nichts nachstellen, Merker erst danach",
     lambda w: nichts(w) and w.steht(6000) and w.m()["w"] == 6000 and w.merker[1][0] >= 140, neu=True, ausfall=[(1, 140, [TUERME])],
     **{**TURM, "merker": ""})
fall("Fund 3: Anzahl weg, während der Merker noch über dem Maximum der Zahl steht", lambda w: w.steht(10000) and [x for x in w.was() if x[0] == "zahl"] == [("zahl", 10000.0)],
     werte='{"p":4000,"t":1,"a":1}', tuerme=3, zahl_max=10000, pv=15000, ausfall=[(20, 100, [TUERME])])
fall("Fund 3: Karte schaltet „je Turm“ im Ausfall aus: gilt sofort", lambda w: w.was() == [("zahl", 3000.0)] and w.d()[0][0] == 120, neu=True,
     ausfall=[(100, 200, ALLE)], ereignisse={120: st(WERTE, '{"p":3000,"a":1}')}, **TURM_IMMER)
fall("Fund 3: ein Turm, „je Turm“ aus, 40 s", lambda w: nichts(w) and w.steht(), werte='{"a":1}', ausfall=[(100, 140, ALLE)], **STEHT)

# Gegenprüfung 27.12.: Nur eine Grenze, die wirklich steht, gilt im Ausfall weiter – eine fremde Begrenzung bei 30 % löst sofort wie ohne Ausfall
def von_hand(zahl):
    def f(w):
        w.steuermodus("pv_charge_limit")
        w.setze(ZAHL, zahl)
    return f


for zahl in ("12800.0", "2000.0"):
    fall(f"30 %, im Ausfall von Hand PV-Ladebegrenzung {zahl}: löst wie bisher, begrenzt nicht",
         lambda w: w.z[WR].state == "auto" and w.d()[0][1:] == ("zahl", 12800) and all(x[2] != 5000 for x in w.d()), dauer=200, soc=30, ausfall=[(100, 300, ALLE)], ereignisse={120: von_hand(zahl)})
fall("Halten: Grenze steht, kleinere Grenze im Ausfall gewählt: sie gilt", lambda w: w.steht(3000, "block_discharging") and all(x[2] != 12800 for x in w.d()), neu=True, dauer=300,
     ausfall=[(100, 200, ALLE)], ereignisse={110: st(WERTE, '{"p":3000}')}, **HALTEN)
fall("Grenze steht, 30 s „nicht verfügbar“, dann 40 s „unbekannt“: nichts geschrieben", nichts, neu=True,
     ausfall=[(100, 130, ALLE), (130, 170, ALLE, "unknown")], **STEHT)
# Beobachtung: kein „würde lösen“ und „würde begrenzen“ wegen eines kurzen Ausfalls
SIEHT = dict(stufe="Nur beobachten", merker=merk(s="beob", b=1, w=6000, t=1), werte=JE_TURM, tuerme=2)
SIEHT_NICHT = {**SIEHT, "merker": merk(s="beob", b=0, w=6000, t=1), "pv": 5000}
fall("Beobachtung je Turm, 40 s alles weg: kein Eintrag", lambda w: nichts(w) and w.m()["b"] == 1, neu=True, ausfall=[(100, 140, ALLE)], **SIEHT)
fall("Beobachtung je Turm, Anzahl 40 s weg: kein „würde begrenzen“", lambda w: nichts(w) and w.m()["b"] == 0, neu=True, ausfall=[(100, 140, [TUERME])],
     **SIEHT_NICHT)
fall("Beobachtung ohne „je Turm“, 40 s alles weg: kein Eintrag", lambda w: nichts(w) and w.m()["b"] == 1, neu=True, ausfall=[(100, 140, ALLE)],
     **{**SIEHT, "werte": "", "merker": merk(s="beob", b=1, w=5000, t=1)})
fall("Beobachtung bei 30 %, nur der Ladestand 40 s weg: kein „würde begrenzen“", lambda w: nichts(w) and w.m().get("b", 0) == 0, neu=False,
     ausfall=[(100, 140, [SOC])], **{**SIEHT, "soc": 30, "merker": "", "werte": ""})
fall("Beobachtung: 16 min weg: ein Eintrag nach 15 min, einer nach der Rückkehr", lambda w: [1000 <= t <= 1030 or 1060 <= t <= 1090 for t, _ in w.log] == [True, True]
     and not w.d(), neu=True, ausfall=[(100, 1060, ALLE)], dauer=1200, **SIEHT)
fall("Beobachtung: Stromausfall im Ausfall gilt sofort", lambda w: [t for t, _ in w.log] == [135] and w.m()["b"] == 0, neu=True, dauer=180,
     ausfall=[(100, 9999, ALLE)], ereignisse={120: st(BACKUP, "on")}, **SIEHT)
fall("Beobachtung: Stufe erst im Ausfall gewählt: löst, danach ein Eintrag „würde begrenzen“",
     lambda w: w.was() == GELOEST and w.d()[0][0] == 120 and len(w.log) == 2 and w.log[1][0] >= 200 and w.m()["b"] == 1,
     neu=True, ausfall=[(100, 200, ALLE)], ereignisse={120: st(STUFE, "Nur beobachten")}, **TURM)

# ---- Fund 4: „lädt nicht mehr“ ----
fall("Fund 4: der Ausfall verdeckt, dass der Akku wieder lädt", lambda w: nichts(w) and w.steht() and "q" not in w.m(), neu=True, pv=wolke(100, 192),
     werte='{"a":1}', ausfall=[(190, 230, ALLE)], **STEHT)
fall("Fund 4: ebenso, Ladestand vom Wechselrichter", lambda w: nichts(w) and w.steht() and "q" not in w.m(), neu=True, pv=wolke(100, 192),
     ausfall=[(190, 230, [POWER, TUERME])], **STEHT)
fall("Fund 4: ohne Ausfall, lädt beim Prüfen schon wieder", lambda w: nichts(w) and w.steht() and "q" not in w.m(), neu=True, pv=wolke(100, 222), **STEHT)
fall("Fund 4: Leerlauf beginnt im Ausfall: zählt ab der Rückkehr", lambda w: w.was() == GELOEST and 285 <= w.d()[0][0] <= 300, neu=True, pv=wolke(110, 999),
     ausfall=[(100, 160, ALLE)], **STEHT)
fall("Fund 4: Leerlauf geht über den Ausfall hinweg weiter: löst nach der Rückkehr", lambda w: w.was() == GELOEST and w.d()[0][0] == 255, neu=True,
     pv=wolke(100, 999), ausfall=[(200, 240, ALLE)], **STEHT)
fall("Fund 4: Leistung 14 min weg: nichts geschrieben", lambda w: nichts(w) and w.steht() and "q" not in w.m(), neu=True, ausfall=[(100, 940, [POWER])],
     dauer=1060, **STEHT)
fall("Fund 4: Leistung bleibt weg: gilt nach 15 min als 0 W, löst 2 min später", lambda w: w.was() == GELOEST and 1120 <= w.d()[0][0] <= 1155, neu=True,
     ausfall=[(100, 9999, [POWER])], dauer=1300, **STEHT)
fall("Fund 4: Leistung gibt es nicht: löst nach 2 min wie bisher", lambda w: w.was() == GELOEST and w.d()[0][0] == 135, fehlt=[POWER], **STEHT)
fall("Fund 4: Leistung in kW", lambda w: nichts(w) and w.steht(), neu=True, kw=True, pv=wolke(100, 192), ausfall=[(190, 230, ALLE)], **STEHT)

# ---- Harte Gründe wirken auch im Ausfall sofort: gleiche Dienste zur gleichen Sekunde wie ohne Ausfall ----
for lage_name, lage in (("Grenze steht", STEHT), ("Halten", HALTEN), ("je Turm", TURM)):
    for name, tun in (("Stufe „Aus“", st(STUFE, "Aus")), ("Stufe „Nur beobachten“", st(STUFE, "Nur beobachten")), ("Backup-Modus", st(BACKUP, "on")),
                      ("Netzstatus", st(NETZ, "off_grid_operating"))):
        for wann in (102, 120, 400):  # vor dem ersten Takt im Ausfall, danach, nach langer Zeit
            wie_ohne(f"Hart, {lage_name}: {name} bei {wann}", neu=wann != 102, ausfall=[(100, 640, ALLE)], ereignisse={wann: tun}, dauer=560, **lage)
fall("Hart: Laden aus Netz im Ausfall: Merker leer, nichts geschrieben", lambda w: w.d() == [] and w.m() == {} and w.z[WR].state == "charge_from_grid",
     neu=True, ausfall=[(100, 640, ALLE)], ereignisse={120: modus("Laden aus Netz", "charge_from_grid")}, **STEHT)
wie_ohne("Hart: anderer Akku-Modus im Halten: Begrenzung sofort auf das Maximum", neu=True, ausfall=[(100, 640, ALLE)],
         ereignisse={120: st(MODUS, "Entladen")}, **HALTEN)
fall("Hart: Laden aus Netz und zurück im Ausfall: begrenzt erst mit Ladestand", lambda w: w.was() == BEGRENZT and w.d()[0][0] >= 400, neu=True,
     ausfall=[(100, 400, ALLE)], ereignisse={120: modus("Laden aus Netz", "charge_from_grid"), 200: modus("Automatik", "auto")}, dauer=500, **STEHT)
for lage_name, lage, w_soll in (("Grenze steht", STEHT, 5000), ("je Turm", TURM, 6000)):
    fall(f"Hart, {lage_name}: Lade-Bremse greift im Ausfall und löst im Ausfall: nichts geschrieben, Grenze steht danach",
         lambda w: nichts(w) and w.steht(w_soll), neu=True, ausfall=[(100, 640, ALLE)], ereignisse={120: bremse_an, 300: bremse_aus}, dauer=760, **lage)
    fall(f"Hart, {lage_name}: Lade-Bremse greift im Ausfall und bleibt", lambda w: nichts(w) and w.steht(1800), neu=True, ausfall=[(100, 640, ALLE)],
         ereignisse={120: bremse_an}, dauer=1000, **lage)

# ---- Schreibfehler beim Lösen nach 15 min: einmal melden, später klappt es ----
fall("Lösen nach 15 min mit Schreibfehlern: eine Meldung, dann gelöst", lambda w: len(w.notiz) == 1 and w.d()[0][0] >= 1000 and w.z[WR].state == "auto" and w.m() == {},
     neu=True, ausfall=[(100, 9999, ALLE)], wr_fehl=4, dauer=1300, **STEHT)

# ---- Zufall: Bei einem kurzen Ausfall aller Sensoren schreibt kein Lauf, der im Ausfall beginnt ----
def zufall_ausfall(nr, bp):
    z = random.Random(nr)
    stufen = [z.choice([0, 300, 2500, 4500, 6500, 9500]) for _ in range(60)]
    je = z.random() < 0.5
    lage = z.choice([STEHT, HALTEN, {}] if not je else [TURM, TURM_HALTEN, dict(werte=JE_TURM, tuerme=2)])
    ausf, a = [], z.randrange(20, 120)
    while a < 1100:
        b = a + z.choice([20, 40, 40, 150, 540, 840])
        ausf.append((a, b, ALLE))
        a = b + z.randrange(20, 200)
    w = welt(bp, dauer=1200, pv=lambda t: stufen[t // 30], soc=z.choice([78, 85, lambda t: 78 + (t // 100) % 4]), ausfall=ausf, **lage)
    return w, [x for x in w.dienste if any(a <= x[3] < b for a, b, _ in ausf)]


if not SUCHE or SUCHE in "zufall":
    alt_schreibt = 0
    for nr in range(60):
        w, schlecht = zufall_ausfall(nr, NEU)
        zeige(not schlecht and not w.fehler, f"Zufall {nr}: kein Schreiben aus einem Lauf im Ausfall", w, str(schlecht[:3]) if schlecht else "")
        if nr < 15:
            alt_schreibt += bool(zufall_ausfall(nr, ALT)[1])
    zeige(alt_schreibt >= 8, "Zufall: die Fassung davor schreibt im Ausfall", mehr=f"{alt_schreibt} von 15")


# ---- Vergleich mit der Fassung davor: ohne kurze Ausfälle alles gleich ----
def anders(a, b, nur_dienste=False):
    x, y = a.bild(), b.bild()
    if nur_dienste:  # Texte ohne Ladestand sind anders („–“ statt -1), ihre Zeitpunkte gleich
        x["log"], y["log"] = [t for t, _ in x["log"]], [t for t, _ in y["log"]]
    return [k for k in x if x[k] != y[k]] + (["Fehler"] if a.fehler or b.fehler else [])


def zufall_kw(z, reihe):
    """zufällige Anlage; reihe: mit Verlauf und Ereignissen, sonst nur ein Zustand"""
    p, je = z.choice([None, 1500, 3000, 5000, 8000]), z.choice([0, 0, 1, 1, "x"])
    werte = {k: v for k, v in dict(p=p, s=z.choice([None, 60, 80, 80, 95]), a=z.choice([None, 0, 0, 1]), t=je).items() if v is not None}
    grenze = z.choice([5000, 3000, 6000, 12800, 10000])
    kw = dict(soc=z.choice([0, 30, 76, 76.9, 77, 78, 79.9, 80, 85, 92, 95, 100]), pv=z.choice([0, 400, 540, 560, 2900, 4500, 5500, 5650, 9500]), haus=500,
              wr=z.choice(["auto", "auto", "pv_charge_limit", "pv_charge_limit", "block_discharging", "charge_from_grid", "unavailable"]),
              zahl=grenze, stufe=z.choice(["Aktiv", "Aktiv", "Aktiv", "Nur beobachten", "Aus", "unavailable"]),
              werte=z.choice(["", "unknown", json.dumps(werte), json.dumps(werte), json.dumps(werte)]), tuerme=z.choice([1, 2, 2, 3, 4, 0, 7]),
              modus=z.choice(["Automatik"] * 4 + ["Laden aus Netz"]), kw=z.random() < 0.3, wr_fehl=z.choice([0, 0, 0, 2, 3]), zahl_fehl=z.choice([0, 0, 0, 1, 3]),
              zahl_max=z.choice([12800, 12800, 10000]),
              st={BACKUP: z.choice(["off"] * 6 + ["on"]), NETZ: z.choice(["on_grid"] * 6 + ["off_grid"]), BREMSE: z.choice(["off"] * 5 + ["on"]),
                  BREMSE_STUFE: z.choice(["Aus", "Aktiv"]), BREMSE_W: z.choice(["0.0", "0.0", "0.0", "1800.0"])})
    kw["zahl"] = min(kw["zahl"], kw["zahl_max"])
    ts = int(T0.timestamp())
    m = dict(w=z.choice([5000, grenze]), t=1)
    kw["merker"] = z.choice(["", "unknown", merk(s="an", **m), merk(s="an", **m), merk(s="an", **m, q=ts - z.choice([10, 100, 105, 106, 119, 500])),
                             merk(s="an", **m, g="halten"), merk(s="an", **m, f=ts - z.choice([60, 5000])), merk(s="beob", b=z.choice([0, 1]), **m),
                             merk(f=ts - 60)])
    if not reihe:
        return kw
    verlauf = [z.choice([0, 0, 500, 3500, 5000, 6500, 9500, 14000]) for _ in range(60)]
    raster = z.choice([25, 40, 90])
    kw["pv"] = lambda t: verlauf[t // raster]
    stand = [z.choice([75, 76, 77, 78, 79, 80, 81, 85]) for _ in range(20)]
    kw["soc"] = lambda t: stand[t // 120]
    def zeitweise(e, an, aus):  # Störung an oder aus
        return lambda w: w.setze(e, z.choice([an, aus, aus]))
    tun = [lambda w: w.setze(STUFE, z.choice(["Aktiv", "Aktiv", "Nur beobachten", "Aus"])), lambda w: w.setze(WERTE, json.dumps({**werte, "p": z.choice([2000, 4000, 5000])})),
           halten, halten_ende, lambda w: w.steuermodus("pv_charge_limit"), modus("Laden aus Netz", "charge_from_grid"), modus("Automatik", "auto"),
           bremse_an, bremse_aus, zeitweise(BACKUP, "on", "off"), zeitweise(NETZ, "off_grid", "on_grid"),
           lambda w: setattr(w, "tuerme", z.choice([1, 2, 3, 4, 0])), lambda w: setattr(w, "wr_fehl", z.choice([1, 3, 6]))]
    kw["ereignisse"] = {z.randrange(5, 1000): z.choice(tun) for _ in range(z.randrange(3, 12))}
    kw["neustart"] = z.choice([[], [], [(300, 340)]])
    return kw


def vergleich(name, anzahl, reihe, lange=False):
    if SUCHE and SUCHE not in "vergleich":
        return
    schlecht, tat, dienste, nimm = [], 0, 0, 0
    for nr in range(anzahl):
        w = []
        for bp in (ALT_GLEICH, NEU):
            z = random.Random(f"{name}{nr}")
            kw = zufall_kw(z, reihe)
            if lange:  # länger als 15 min weg oder nicht vorhanden: wie bisher (nur die Texte sagen es richtig)
                weg = z.sample(ALLE, z.randrange(1, 4))
                kw["fehlt" if z.random() < 0.5 or kw.get("neustart") else "lange_weg"] = weg
            w.append(welt(bp, dauer=1000 if reihe else 60, **kw))
        diff = anders(*w, nur_dienste=lange)
        tat += bool(w[1].dienste or w[1].log)
        dienste += len(w[1].dienste)
        if diff:
            schlecht.append((nr, diff, w[0].d()[:4], w[1].d()[:4], w[0].log[:2], w[1].log[:2], w[1].fehler[:1]))
    zeige(not schlecht, f"Vergleich {name}: {anzahl} gleich", mehr=str(schlecht[:2]) if schlecht else f"{tat} mit Wirkung, {dienste} Dienste")
    zeige(tat > anzahl / 5, f"Vergleich {name}: genug Fälle mit Wirkung", mehr=str(tat))


# ---- B-251 (1.79.0): gesichert am Beginn und am Ende; Absturz: Danach steht im Merker der zuletzt gesicherte Stand ----
def absturz(w):
    w.setze(MERKER, getattr(w, "gesichert", [(0, "")])[-1][1])


SICHER = lambda w: getattr(w, "gesichert", [])
fall("B-251 Halten sperrt das Entladen, Absturz, dann Stufe Aus: Grenze zurück", lambda w: w.steht(12800, "block_discharging") and len(SICHER(w)) == 2, dauer=500, pv=6000,
     ereignisse={5: halten, 200: absturz, 260: st(STUFE, "Aus")})
fall("B-251 Halten sperrt das Entladen, die Zahl kommt nie an: nur einmal gesichert", lambda w: len(SICHER(w)) == 1, dauer=1500, pv=6000, zahl_fehl=10 ** 6, ereignisse={5: halten})
fall("B-251 begrenzt, Absturz, dann Stufe Aus: gelöst, nur Beginn und Ende gesichert", lambda w: w.z[WR].state == "auto" and [m != "" for _, m in SICHER(w)] == [True, False], dauer=900,
     ereignisse={300: absturz, 600: st(STUFE, "Aus")})
fall("B-251 löst von selbst (Ladestand): das Ende ist nicht zu sichern", lambda w: w.z[WR].state == "auto" and len(SICHER(w)) == 1, dauer=900, soc=lambda s: 85 if s < 300 else 60)

# ---- B-313 (1.80.4): Merker oder Einstellungen beschädigt. Bis 1.80.3 brach jeder Lauf ab: keine Grenze mehr, und eine gesetzte blieb stehen ----
KAPUTT = ('{"s":"an","w":50', '{"s":"an","w":5000,}', "{")
for text in KAPUTT:
    M = {**STEHT, "merker": text}
    leer = lambda w: w.z[MERKER].state == ""
    fall(f"B-313 Merker {text!r}: Grenze bleibt, Merker neu", lambda w: nichts(w, log=False) and w.steht() and w.z[MERKER].state not in KAPUTT and w.m().get("w") == 5000, **M)
    fall(f"B-313 Merker {text!r}, 70 %: gelöst", lambda w: w.was() == GELOEST and leer(w), soc=70, **M)
    for stufe in ("Aus", "Nur beobachten"):
        fall(f"B-313 Merker {text!r}, Stufe {stufe}: gelöst, Merker leer", lambda w: w.was()[:3] == GELOEST and w.z[WR].state == "auto" and "an" not in w.z[MERKER].state, stufe=stufe, soc=60, **M)
        fall(f"B-313 Merker {text!r}, Stufe {stufe}, nichts begrenzt: nur der Merker ändert sich", lambda w, s=stufe: nichts(w, log=False) and (leer(w) if s == "Aus" else w.m().get("s") == "beob"), stufe=stufe, soc=60, merker=text)
    fall(f"B-313 Merker {text!r}, Lade-Bremse greift ein, Stufe Aus: Begrenzung der Bremse bleibt", lambda w: w.steht(1800) and not w.d(), stufe="Aus", ereignisse={5: bremse_an}, **M)
fall("B-313 Einstellungen beschädigt: Grenze aus den Eingaben", lambda w: w.was() == BEGRENZT and w.steht(), werte='{"p":3000,"t"')

vergleich("Zustände", 1200, False)
vergleich("Zustände, Sensoren lange weg oder nicht vorhanden", 600, False, lange=True)
vergleich("Zeitreihen", 80, True)
vergleich("Zeitreihen, Sensoren lange weg oder nicht vorhanden", 40, True, lange=True)

print(f"\n{sum(R)} von {len(R)} bestanden" + (f", {len(R) - sum(R)} FEHLER" if not all(R) else ""))
sys.exit(0 if R and all(R) else 1)
