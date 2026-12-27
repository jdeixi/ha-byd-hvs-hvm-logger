"""Ablauf-Test für fronius_akku_spitzen_modbus.yaml (ohne Home Assistant), ab 1.79.0 (B-172).

Die Automation läuft in Sekunden-Schritten gegen eine einfache Anlage: Haus, Akku, Netz und ein Wechselrichter mit Steuermodus und
Entladebegrenzung. Die Zahl gibt es nur in „discharge_limit“; beim Wählen steht sie auf dem Maximum. Akku-Steuerung, Laden & Halten,
Lade-Bremse und Kalibrierhilfe sind so weit nachgebaut, wie sie am Wechselrichter schreiben und ihre Merker setzen. Werte sind erfunden.

- Jeder eigene Befehl kann verspätet (jeder für sich, auch einer nach dem anderen überholt) oder gar nicht ankommen. Der Nachbau merkt sich,
  von wem der Steuermodus gerade ist: Steht eine eigene Sperre oder Begrenzung ohne eigenen Merker da, ist der Ablauf nicht bestanden.
- Regeln, die in JEDEM Ablauf gelten (siehe `regeln`): Sperren, Begrenzen und Regeln nur bei „Aktiv“, eingeschaltet, Akku-Modus „Automatik“ und ohne
  andere Funktion; nie eine Zahl unter 500 W; höchstens ein Zahlenschritt je Minute; nie „auto“, wenn der Steuermodus einem anderen gehört;
  Merker höchstens 120 Zeichen und nur mit den vereinbarten Schlüsseln; Logbuch-Texte passen zu AKS_REV in der Karte;
  höchstens eine Meldung in 30 min je Eingriff.
  Zahlenschritt = ein neuer Wert. Ein weiterer Versuch mit demselben Wert und das Maximum beim Lösen (direkt vor „auto“) zählen nicht.
- Wie in Home Assistant: oberste Variablen und Bedingungen beim Auslösen, mode: queued mit max, Variablen (auch „wait“) aus inneren Blöcken
  gelten außen nicht, ein Fehler in einer Vorlage oder in einem Dienst ohne continue_on_error beendet den Lauf (hier: nicht bestanden).

Aufruf (im Repository): python3 dev/akku-steuerung/test_spitzen_modbus.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Andere Fassung (englisch, alt): SP=<datei> …     Beispiele aller Logbuch-Texte ausgeben: --texte
Mehr Zufallsabläufe: ZUFALL=<Anzahl> ZUFALL_AB=<erster Startwert> … Zufall
Liegt die Datei nicht im Repository: im Ordner des Repositorys oder darüber aufrufen, oder REPO=<ordner> setzen.
"""
import json
import os
import random
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = next((r for r in (os.environ.get("REPO"), os.path.join(HIER, "../.."), ".", "pakete/ha-byd-hvs-hvm-logger")
             if r and os.path.exists(os.path.join(r, "dev/akku-steuerung/test_laden_halten.py"))), None)
assert REPO, "Repository nicht gefunden (REPO=<ordner> setzen)"
REPO = os.path.abspath(REPO)
with open(os.path.join(REPO, "dev/akku-steuerung/test_laden_halten.py"), encoding="utf-8") as f:
    kern, marke, _ = f.read().partition("\nclass Sim:")  # nur Vorlagen-Umgebung und Hilfen
assert marke, "test_laden_halten.py ist anders aufgebaut als erwartet"
__file__ = os.path.join(REPO, "dev/akku-steuerung/test_laden_halten.py")
exec(compile(kern, __file__, "exec"))


def runden(v, p=0, method="common", default="__x"):  # wie Home Assistant, mit „ceil“ und „floor“
    try:
        x = float(v)
    except (TypeError, ValueError):
        if default == "__x":
            raise ValueError(f"round got invalid input '{v}' but no default was specified")
        return default
    n = 10 ** int(p)
    x = {"common": lambda: round(x, int(p)), "ceil": lambda: math.ceil(x * n) / n, "floor": lambda: math.floor(x * n) / n}[method]()
    return x if int(p) else int(x)


import math  # noqa: E402

env.undefined = jinja2.StrictUndefined  # eine Variable, die es (noch) nicht gibt, ist ein Fehler
env.filters["round"] = runden
env.filters["states"] = lambda e: WELT.states(e)
env.filters["regex_findall"] = lambda v, find="", ignorecase=False: re.findall(find, str(v))
env.tests["search"] = lambda v, pat, ignorecase=False: re.search(pat, str(v)) is not None

BP = next(p for p in (os.environ.get("SP"), os.path.join(REPO, "blueprints/automation/fronius_akku_spitzen_modbus.yaml"),
                      os.path.join(HIER, "fronius_akku_spitzen_modbus.yaml")) if p and os.path.exists(p))
V, TEXTE = "-v" in sys.argv, "--texte" in sys.argv
SUCHE = next((a.lower() for a in sys.argv[1:] if not a.startswith("-")), "")
STUFE, WERTE, MONATE, MERKER = "input_select.stufe", "input_text.werte", "input_text.monate", "input_text.merker"
MODUS, HOLD, HMARK, BREMSE, KALIB = "input_select.modus", "input_boolean.halten", "input_boolean.halten_sperre", "input_boolean.bremse", "input_boolean.kalib"
NETZZIEL, HAND = "input_text.netzziel", "input_datetime.hand"
SOC, NETZ, POWER = "sensor.soc", "sensor.netz", "sensor.akku"
WR, ZAHL, BACKUP, STATUS = "select.steuer", "number.entladen", "binary_sensor.backup", "sensor.netzstatus"
ALLE = (SOC, POWER)  # byd_hvs macht alle seine Sensoren zugleich „nicht verfügbar“
AUTO, BLOCK, LIMIT, PV, LADEN, ENTLADEN = "auto", "block_discharging", "discharge_limit", "pv_charge_limit", "charge_from_grid", "discharge_to_grid"
OPT = [AUTO, BLOCK, LIMIT, PV, LADEN, ENTLADEN, "block_charging"]
STEUER = {"Automatik": AUTO, "Laden aus Netz": LADEN, "Entladen": ENTLADEN}
ABW = {"Automatik": [LADEN, ENTLADEN], "Laden aus Netz": [AUTO, ENTLADEN, BLOCK], "Entladen": [AUTO, LADEN, BLOCK]}
EIN = dict(grid_power_entity=NETZ, soc_entity=SOC, power_entity=POWER, storage_mode_entity=WR, discharge_limit_entity=ZAHL, stage_entity=STUFE,
           values_entity=WERTE, months_entity=MONATE, memo_entity=MERKER, mode_entity=MODUS, hold_entity=HOLD, hold_block_marker_entity=HMARK,
           brake_active_entity=BREMSE, cal_active_entity=KALIB, grid_target_memo_entity=NETZZIEL, manual_entity=HAND, backup_entities=[BACKUP],
           grid_status_entities=[STATUS], release_actions=[{"action": "script.raten"}],
           notify_actions=[{"action": "notify.x", "data": {"title": "{{ title }}", "message": "{{ message }}"}}])
T0 = datetime(2026, 12, 2, 17, 0, tzinfo=timezone.utc)
AN = '{"l":2000,"la":0,"ka":0,"k":[[24,500],[15,1200],[10,1900]],"m":[1,2,3,10,11,12],"kd":1,"s":20}'  # wie die Karte
AUS = AN.replace('"kd":1', '"kd":0')
WELT = None

# Einordnung der Logbuch-Texte: aus der Karte gelesen, damit sie nie auseinanderlaufen
karte = open(os.path.join(REPO, "dist/akku-steuerung-card.js"), encoding="utf-8").read()
rev = karte[karte.index("const AKS_REV = {"):]
WARN, WOULD, DID = (re.compile(re.search(p, rev)[1], fl) for p, fl in ((r"warn: /(.+?)/i,", re.I), (r"would: /(.+?)/i,", re.I), (r"peaks: /(.+?)/,", 0)))


def art(m):
    return "warn" if WARN.search(m) else "would" if WOULD.search(m) else "did" if DID.search(m) else ""


def lade(text):
    d = yaml.load(text, Loader=L)
    return resolve({k: v for k, v in d.items() if k != "blueprint"}, {**vorgaben(d["blueprint"]["input"]), **EIN})


def wert(s):
    """Ergebnis einer Vorlage wie in Home Assistant: ohne Rand, Zahlen, Listen und Wahrheitswerte als solche"""
    s = s.strip()
    if s in ("True", "False"):
        return s == "True"
    if not s or s[0] not in "-+0123456789[({'\"N":
        return s
    try:
        v = ast.literal_eval(s)
        if isinstance(v, (int, float)) and not re.match(r"^[+-]?(?!0\d)\d*(?:\.\d*)?$", s):
            return s  # „1e+16“ bleibt in Home Assistant ein Text (_IS_NUMERIC in helpers/template)
        return s if isinstance(v, (str, set)) else v
    except (ValueError, SyntaxError, MemoryError):
        return s


class Zustaende:
    def __init__(self, w):
        self.w = w

    def __call__(self, e):
        z = self.w.zustand(e)
        return z.state if z else "unknown"

    def __getitem__(self, e):
        return self.w.zustand(e)


class Welt:
    """bedarf, soc: Zahl oder Funktion Sekunde → Wert (bedarf = was das Haus über die Sonne hinaus braucht, in W).
    ereignisse: [(Sekunde, Funktion(welt))]; ausfall: [(von, bis, Sensoren)]; fehlt: Entitäten, die es nicht gibt; neustart, absturz: [(aus, an)] –
    nach einem Absturz stehen in den Helfern die zuletzt gesicherten Werte (alle 15 min oder mit homeassistant.save_persistent_states);
    verzug: Sekunden, bis ein eigener Befehl ankommt – Zahl oder Funktion (nr, was, wert) → Sekunden, None (kommt nie an) oder "fehler"
    (der Dienst meldet einen Fehler); seit: Entität → wie viele Sekunden sie beim Start schon so steht (sonst eine Stunde)."""

    def __init__(self, bp, bedarf=400, soc=15, stufe="Aktiv", werte=AN, monate="", merker="", wr=AUTO, zahl=None, modus="Automatik", ereignisse=(),
                 ausfall=(), fehlt=(), neustart=(), kw=False, zahl_max=12800, verzug=1, optionen=OPT, seit=None, st=None, t0=T0, hand=0, besitzer=None,
                 kalib_will=False, zahl_da=True, absturz=(), halt_warte=20, nach=1):
        self.bp, self.t, self.t0, self.v = bp, 0, t0, 0
        self.bedarf, self.soc, self.kw, self.max, self.optionen, self.verzug = bedarf, soc, kw, zahl_max, optionen, verzug
        self.ereignisse, self.ausfall, self.fehlt = sorted(ereignisse, key=lambda x: x[0]), [(a, b, set(s), *x) for a, b, s, *x in ausfall], set(fehlt)
        self.neustart, self.hand, self.ha_aus, self.zahl_da = list(neustart), hand, False, zahl_da
        self.z, self.offen, self.fuer, self.warte, self.lauf, self.notstrom_war = {}, [], [], [], None, False
        self.gesichert_um = []
        self.befehle, self.log, self.notiz, self.fehler, self.verstoss, self.merker, self.verlauf, self.raten = [], [], [], [], [], [], [], []
        self.laeufe, self.ankunft = [], []
        self.absturz, self.halt_warte, self.nach = list(absturz), halt_warte, nach  # nach: so lange brauchen die Befehle der anderen
        self.echt, self.echt_w, self.wr_weg = wr, zahl if zahl is not None else zahl_max, False
        self.verloren = {}  # wessen Merker ein Absturz gelöscht hat: {Besitzer: Sekunde}
        self.besitzer = besitzer or ("wir" if wr in (BLOCK, LIMIT) and merker else "fremd" if wr != AUTO else "")
        self.st_jobs, self.lh_jobs, self.bremse_will, self.bremse_zaeh, self.kalib_will = [], [], False, False, kalib_will
        self.auf = [self.a_steuerung(), self.a_halten(), self.a_bremse(), self.a_kalib()]
        alt = self.jetzt - timedelta(hours=1)
        for e, v in {STUFE: stufe, WERTE: werte, MONATE: monate, MERKER: merker, MODUS: modus, HOLD: "off", HMARK: "off", BREMSE: "off", KALIB: "off",
                     NETZZIEL: "", HAND: "2026-01-01 00:00:00", WR: wr, ZAHL: "unavailable", BACKUP: "off", STATUS: "on_grid",
                     SOC: "0", NETZ: "0", POWER: "0", **(st or {})}.items():
            if e not in self.fehlt:
                self.z[e] = St(state=str(v), last_changed=alt - timedelta(seconds=0) if e not in (seit or {}) else self.jetzt - timedelta(seconds=seit[e]),
                               last_reported=self.jetzt)
        self.sichern()
        self.states = Zustaende(self)
        self.glob = dict(states=self.states, now=lambda: self.jetzt, is_state=lambda e, v: (self.zustand(e) or St(state=None)).state == v,
                         state_attr=self.attr, none=None, timedelta=timedelta)
        self.ha_aus = True  # erste Werte ohne Auslöser
        self.zeige_wr(), self.fuehler()
        for e in (SOC, NETZ, POWER, ZAHL):
            if e in self.z:
                self.z[e].last_changed = alt
        self.ha_aus = False

    @property
    def jetzt(self):
        return self.t0 + timedelta(seconds=self.t)

    def sichern(self):
        self.gesichert = {e: z.state for e, z in self.z.items() if e.startswith("input_")}

    # ---- Zustände ----
    def zustand(self, e):
        if not isinstance(e, str) or "." not in e:
            raise ValueError(f"Invalid entity ID '{e}'")
        if e in self.fehlt:
            return None
        return self.z[e]  # eine Entität, die der Nachbau nicht kennt, ist ein Fehler

    def ist(self, e):
        return self.z[e].state if e in self.z else "unknown"

    def attr(self, e, a):
        z = self.zustand(e)
        if z is None or z.state == "unavailable":
            return None
        return {(ZAHL, "max"): self.max, (NETZ, "unit_of_measurement"): "kW" if self.kw else "W", (POWER, "unit_of_measurement"): "kW" if self.kw else "W",
                (WR, "options"): self.optionen, (HAND, "timestamp"): self.hand}.get((e, a))

    def setze(self, e, v):
        if e in self.fehlt:
            return
        v, alt = str(v), self.z[e]
        if alt.state == v:
            alt.last_reported = self.jetzt
            return
        self.v += 1
        self.z[e] = St(state=v, last_changed=self.jetzt, last_reported=self.jetzt)
        if e == MERKER:
            self.merker.append((self.t, v))
        if e == WR:
            self.verlauf.append((self.t, v, self.besitzer))
        if self.ha_aus:
            return
        for tr in self.bp["triggers"]:
            if tr["trigger"] == "state" and e in (tr["entity_id"] if isinstance(tr["entity_id"], list) else [tr["entity_id"]]):
                assert "to" in tr and tr["to"] is None and "from" not in tr
                if tr.get("for"):
                    self.fuer.append((self.t + tr["for"]["seconds"], e, self.z[e].last_changed, tr["id"]))
                else:
                    self.ausloesen(tr["id"])
            elif tr["trigger"] == "template" and e in (BACKUP, STATUS):
                ja = self.r(tr["value_template"], {**self.glob, **self.bp["trigger_variables"]}) is True
                if ja and not self.notstrom_war:
                    self.ausloesen(tr["id"])
                self.notstrom_war = ja

    # ---- Anlage ----
    def bedarf_jetzt(self):
        return self.bedarf(self.t) if callable(self.bedarf) else self.bedarf

    def akku_w(self):
        b = self.bedarf_jetzt()
        if self.echt == LADEN:
            return -2500
        if self.echt == ENTLADEN:
            return 2500
        if self.echt == BLOCK:
            return min(b, 0)
        return min(b, self.echt_w) if self.echt == LIMIT else b

    def fuehler(self):
        p = self.akku_w()
        soc, netz = self.soc(self.t) if callable(self.soc) else self.soc, self.bedarf_jetzt() - p
        for e, v in ((SOC, soc), (NETZ, netz / 1000 if self.kw else netz), (POWER, p / 1000 if self.kw else p)):
            if e in self.fehlt:
                continue
            self.setze(e, next(((x or ["unavailable"])[0] for a, b, s, *x in self.ausfall if a <= self.t < b and e in s), v))

    def zeige_wr(self):
        self.setze(WR, "unavailable" if self.wr_weg else self.echt)
        self.setze(ZAHL, str(float(self.echt_w)) if self.echt == LIMIT and not self.wr_weg and self.zahl_da else "unavailable")

    def stelle(self, option, wer):  # der Befehl ist im Wechselrichter angekommen
        if option == LIMIT and self.echt != LIMIT:
            self.echt_w = self.max
        if not (wer == "wir" and option == self.echt and self.besitzer not in ("", "wir")):  # stellt nichts um: gehört weiter dem anderen
            self.besitzer = wer
        self.echt = option
        self.verlauf.append((self.t, option, wer))
        self.zeige_wr(), self.fuehler()

    def eigener(self, was, v):  # ein Befehl dieser Automation kommt an
        self.ankunft.append((self.t, was, v))
        self.stelle(v, "wir") if was == "modus" else self.stelle_zahl(v)

    def stelle_zahl(self, w):
        if self.echt == LIMIT:
            self.echt_w = w
            self.zeige_wr(), self.fuehler()

    def sende(self, wer, option, nach=None):
        self.offen.append((self.t + (nach or self.nach), lambda: self.stelle(option, wer)))

    # ---- die anderen Funktionen (nur, was am Wechselrichter und an ihren Merkern passiert) ----
    def an(self, e):
        return self.ist(e) == "on"

    def notstrom(self):
        return self.an(BACKUP) or self.ist(STATUS) in ("off_grid", "off_grid_operating")

    def seit(self, e):
        return (self.jetzt - self.z[e].last_changed).total_seconds()

    def versuche(self, wer, option, n, noch=lambda: True):
        for i in range(1, n + 1):
            if not noch():
                return
            self.sende(wer, option)
            for _ in range(10):
                yield
                if self.ist(WR) == option:
                    return
            for _ in range(i * 10 if i < n else 0):
                yield

    def a_steuerung(self):  # nach einem Moduswechsel immer schreiben, alle 5 Minuten prüfen (rf_abw), im Handbetrieb nichts korrigieren
        while True:
            if not self.st_jobs:
                yield
                continue
            job, modus = self.st_jobs.pop(0), self.ist(MODUS)
            haelt = lambda: self.an(HOLD) and self.an(HMARK)
            if job == "pruefung" and (self.seit(MODUS) <= 120 or self.hand > self.jetzt.timestamp() or self.ist(WR) not in ABW.get(modus, [])):
                continue
            if modus not in STEUER or (modus == "Automatik" and haelt() and self.ist(WR) == BLOCK):
                continue
            yield from self.versuche("steuerung", STEUER[modus], 5, lambda: not (STEUER[modus] == AUTO and self.ist(WR) == BLOCK and haelt()))

    def a_halten(self):  # über die Entladesperre: Merker zuerst, 20 s später sperren (auch, wenn schon gesperrt ist), alle 5 Minuten Abgleich
        while True:
            if not self.lh_jobs:
                yield
                continue
            job = self.lh_jobs.pop(0)
            darf = lambda: self.an(HOLD) and self.an(HMARK) and self.ist(MODUS) == "Automatik" and not self.an(BREMSE) and not self.notstrom()
            if job == "start" and self.an(HOLD):
                self.setze(HMARK, "on")
                for _ in range(self.halt_warte):
                    if self.an(HOLD):
                        yield
                if darf():
                    yield from self.versuche("halten", BLOCK, 5, darf)
            elif self.an(HMARK) and (not self.an(HOLD) or self.notstrom()):
                self.setze(HOLD, "off")
                if self.ist(WR) == BLOCK:
                    yield from self.versuche("halten", AUTO, 5, lambda: self.ist(WR) == BLOCK)
                elif self.ist(WR) == AUTO and self.ist(MODUS) == "Automatik":
                    self.sende("halten", AUTO)
                yield
                if self.ist(WR) not in (BLOCK, "unavailable"):
                    self.setze(HMARK, "off")
            elif job == "abgleich" and darf() and self.seit(MODUS) > 120 and self.ist(WR) not in (BLOCK, LADEN, ENTLADEN, "unavailable"):
                yield from self.versuche("halten", BLOCK, 5, darf)

    def a_bremse(self):  # stellt um, dann erst ihr Merker; steht etwas anderes da, setzt sie sich zurück und bremst – wenn nötig – neu
        while True:
            yield
            if self.t % 30 or self.ist(WR) == "unavailable":
                continue
            if self.an(BREMSE) and self.ist(WR) != PV:
                self.setze(BREMSE, "off")
                self.bremse_will = self.bremse_will and self.bremse_zaeh
            elif self.an(BREMSE) and not self.bremse_will:
                self.sende("bremse", AUTO)
                for _ in range(4):
                    yield
                self.setze(BREMSE, "off")
            elif self.bremse_will and not self.an(BREMSE) and self.ist(MODUS) == "Automatik":
                self.sende("bremse", PV)
                yield
                self.setze(BREMSE, "on")

    def a_kalib(self):  # beginnt nur aus „auto“; löst nur, wenn der Steuermodus noch auf der Begrenzung steht
        while True:
            yield
            if self.t % 60 or self.ist(WR) == "unavailable":
                continue
            stoert = self.ist(MODUS) != "Automatik" or self.an(BREMSE) or self.an(HOLD)
            if not self.an(KALIB) and self.kalib_will and self.ist(WR) == AUTO and not stoert:
                self.sende("kalib", LIMIT)
                yield
                yield
                self.offen.append((self.t + 1, lambda: self.stelle_zahl(300)))
                self.setze(KALIB, "on")
            elif self.an(KALIB) and (not self.kalib_will or stoert or self.ist(WR) != LIMIT):
                if self.ist(WR) == LIMIT:
                    self.sende("kalib", AUTO)
                    yield
                    yield
                self.setze(KALIB, "off")

    # ---- Ablauf der Automation ----
    def roh(self, x, ctx):
        global WELT
        WELT = self
        return env.from_string(str(x)).render(**ctx).strip()

    def r(self, x, ctx):
        if isinstance(x, dict):
            return {k: self.r(v, ctx) for k, v in x.items()}
        if isinstance(x, list):
            return [self.r(v, ctx) for v in x]
        return wert(self.roh(x, ctx)) if isinstance(x, str) and ("{{" in x or "{%" in x) else x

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
                for i in range(1, 20):
                    innen = {**ctx, "repeat": St(index=i)}
                    yield from self.seq(s["repeat"]["sequence"], innen)
                    if self.wahr(s["repeat"]["until"], innen):
                        break
                else:
                    raise AssertionError("repeat ohne Ende")
            elif "delay" in s:
                for _ in range(int(self.r(s["delay"]["seconds"], ctx))):
                    yield
            elif "wait_template" in s:
                z = str(self.r(s["timeout"], ctx))
                dauer = sum(int(x) * n for x, n in zip(z.split(":"), (3600, 60, 1))) if ":" in z else int(z)
                assert s["continue_on_timeout"] is True
                gesehen, da = None, False
                for i in range(dauer + 1):
                    if gesehen != self.v:  # neu rechnen nur, wenn sich etwas geändert hat
                        gesehen, da = self.v, self.r(s["wait_template"], ctx) is True
                    if da or i == dauer:
                        break
                    yield
                ctx["wait"] = St(completed=da)
            elif "action" in s:
                self.aktion(s, s["action"], (s.get("target") or {}).get("entity_id"), s.get("data") or {}, ctx)
            else:
                raise AssertionError(f"unbekannter Schritt {s}")

    def pruefe_frei(self, was):
        """Sperren, Begrenzen und Regeln nur, wenn genau jetzt alles stimmt"""
        w = self.ist(WERTE)
        grund = [n for n, x in (("Stufe " + self.ist(STUFE), self.ist(STUFE) != "Aktiv"), ("kd aus", '"kd":1' not in w.replace(" ", "")),
                                ("Akku-Modus", self.ist(MODUS) != "Automatik"), ("Halten", self.an(HOLD) or self.an(HMARK)), ("Bremse", self.an(BREMSE)),
                                ("Kalibrierhilfe", self.an(KALIB)), ("Stromausfall", self.notstrom()), ("ohne Merker", '"an"' not in self.ist(MERKER)),
                                ("fremder Steuermodus", self.ist(WR) not in (AUTO, BLOCK, LIMIT))) if x]
        if grund:
            self.verstoss.append((self.t, f"{was} geschrieben trotz: {', '.join(grund)}"))

    def aktion(self, s, a, ziel, data, ctx):
        ziel = self.r(ziel, ctx)
        if a == "logbook.log":
            m = self.roh(data["message"], ctx)
            assert data["name"] in ("Akku Spitzen ohne Web", "Battery peaks without web") and data["entity_id"] == STUFE, data
            self.log.append((self.t, m))
        elif a == "notify.x":
            self.notiz.append((self.t, self.roh(data["title"], ctx), " ".join(self.roh(data["message"], ctx).split())))
        elif a == "script.raten":
            self.raten.append(self.t)
            if self.echt != AUTO or self.an(HMARK):
                self.verstoss.append((self.t, "Zusatz-Aktionen, obwohl nicht mehr „auto“ steht"))
        elif a == "input_text.set_value":
            v = self.roh(data["value"], ctx)
            assert ziel == MERKER and ziel not in self.fehlt, "Merker gibt es nicht"
            self.pruefe_merker(v)
            self.setze(ziel, v)
        elif a == "homeassistant.save_persistent_states":
            assert s.get("continue_on_error") is True and not ziel
            self.sichern()
            self.gesichert_um.append(self.t)
        elif a in ("select.select_option", "number.set_value"):
            if not s.get("continue_on_error"):
                self.verstoss.append((self.t, f"{a} ohne continue_on_error"))
            was, v = ("modus", self.r(data["option"], ctx)) if a.startswith("select") else ("zahl", float(self.r(data["value"], ctx)))
            assert ziel == (WR if was == "modus" else ZAHL), ziel
            self.befehle.append((self.t, was, v))
            if self.wr_weg:
                self.verstoss.append((self.t, "geschrieben, obwohl der Wechselrichter nicht erreichbar ist"))
            if was == "modus" and v == AUTO:
                if self.ist(WR) not in (BLOCK, LIMIT) or (self.besitzer != "wir" and self.besitzer not in self.verloren) or self.andere():
                    self.verstoss.append((self.t, f"„auto“ geschrieben, aber der Steuermodus „{self.ist(WR)}“ ist von: {self.besitzer}"))
                if self.an(HMARK) and self.ist(MODUS) == "Automatik" and self.seit(HMARK) < 600 and not self.notstrom():
                    self.verstoss.append((self.t, "„auto“ geschrieben, obwohl Laden & Halten gerade sperrt"))
                if self.ist(MODUS) in (  # ein eigenes „auto“ könnte den Befehl der Akku-Steuerung überholen
                        "Laden aus Netz", "Entladen") and self.seit(MODUS) < 60 and not self.notstrom():
                    self.verstoss.append((self.t, "„auto“ geschrieben, gleich nachdem der Akku-Modus umgestellt wurde"))
            elif was == "modus":
                self.pruefe_frei(v)
            if was == "zahl" and v < 500:
                self.verstoss.append((self.t, f"Zahl {v}"))
            if was == "zahl" and v != min(12800, self.max):
                self.pruefe_frei(f"Zahl {v}")
            if (was == "modus" and v not in self.optionen) or (was == "zahl" and (self.ist(ZAHL) == "unavailable" or v > self.max)):
                return  # Home Assistant lehnt ab bzw. lässt die Entität aus; der Lauf geht weiter (continue_on_error)
            d = self.verzug(len(self.befehle) - 1, was, v) if callable(self.verzug) else self.verzug
            if d is not None and d != "fehler":
                self.offen.append((self.t + d, lambda: self.eigener(was, v)))
        else:
            raise AssertionError(f"unbekannt: {a} {ziel}")

    def pruefe_merker(self, v):
        m = json.loads(v) if v else {"s": "an", "m": "r"}
        ok = (len(v) <= 120 and set(m) <= {"s", "m", "w", "t", "u", "f"} and m["s"] in ("an", "beob") and m["m"] in ("r", "k")
              and all(isinstance(m.get(k, 0), int) for k in "wtuf") and (m["m"] == "r" or m.get("w", 0) >= 500))
        if not ok:
            self.verstoss.append((self.t, f"Merker {v}"))

    def ausloesen(self, kennung):
        try:
            ctx = {**self.glob, "trigger": St(id=kennung)}
            for k, v in self.bp["variables"].items():
                ctx[k] = self.r(v, ctx)
            if self.wahr(self.bp["conditions"], ctx) and len(self.warte) + (self.lauf is not None) < self.bp["max"]:
                self.warte.append(ctx)
                self.laeufe.append((self.t, kennung))
        except Exception as e:
            self.fehler.append((self.t, f"{type(e).__name__}: {e}"))

    def weiter(self):
        while True:
            if self.lauf is None:
                if not self.warte:
                    return
                self.lauf = self.seq(self.bp["actions"], self.warte.pop(0))
            try:
                next(self.lauf)
                return
            except StopIteration:
                self.lauf = None
            except Exception as e:
                self.fehler.append((self.t, f"{type(e).__name__}: {e}"))
                self.lauf = None

    def schritt(self):
        self.t += 1
        if self.t % 900 == 0 and not self.ha_aus:
            self.sichern()
        for a, b in self.neustart + self.absturz:
            if self.t == a:
                if (a, b) in self.neustart:
                    self.sichern()  # beim Beenden
                self.ha_aus, self.lauf, self.warte, self.fuer = True, None, [], []
            elif self.t == b:
                if (a, b) in self.absturz:
                    self.verloren.update({wer: b for x, wer in ((HMARK, "halten"), (KALIB, "kalib"), (BREMSE, "bremse")) if self.an(x) and self.gesichert.get(x) != "on"})
                    for x, v in self.gesichert.items():
                        self.setze(x, v)
                self.ha_aus = False
                for z in self.z.values():
                    z.last_changed = z.last_reported = self.jetzt
                self.ausloesen("start")
        if self.offen:
            faellig = [f for wann, f in self.offen if wann <= self.t]
            self.offen = [x for x in self.offen if x[0] > self.t]
            for f in faellig:
                f()
        while self.ereignisse and self.ereignisse[0][0] <= self.t:
            self.ereignisse.pop(0)[1](self)
        if self.t % 5 == 0 or self.ausfall:
            self.fuehler()
        if self.ha_aus:
            return
        if self.fuer:
            faellig = [x for x in self.fuer if x[0] <= self.t]
            self.fuer = [x for x in self.fuer if x[0] > self.t]
            for _, e, seit, k in faellig:
                if self.z[e].last_changed == seit:
                    self.ausloesen(k)
        s = (self.t0.second + self.t) % 60
        if s == 20:
            self.ausloesen("takt")
        if s == 0 and self.jetzt.minute % 5 == 0:
            self.st_jobs.append("pruefung"), self.lh_jobs.append("abgleich")
        for g in self.auf:
            next(g)
        self.weiter()
        # Nie eine eigene Sperre oder Begrenzung ohne eigenen Merker – niemand löste sie mehr
        if self.besitzer == "wir" and self.echt in (BLOCK, LIMIT) and not self.andere() and '"an"' not in self.ist(MERKER) and not self.verwaist:
            self.verwaist = True
            self.verstoss.append((self.t, f"eigene Einstellung „{self.echt}“ ohne Merker"))

    verwaist = False

    def andere(self):  # Mit ihrem Merker haben Laden & Halten (Sperre) und Kalibrierhilfe (Begrenzung) die Einstellung übernommen: sie lösen sie auch
        return (self.echt == BLOCK and self.an(HMARK)) or (self.echt == LIMIT and self.an(KALIB))

    # ---- Auswertung ----
    def b(self, ab=0, bis=10**9):
        """eigene Befehle: (was, Wert)"""
        return [(w, v) for t, w, v in self.befehle if ab <= t < bis]

    def m(self):
        s = self.ist(MERKER)
        return json.loads(s) if s.startswith("{") else {}

    def regeln(self):
        out = list(self.verstoss)
        # Nach Absturz oder Neustart darf ein Schritt oder eine Meldung früher kommen: Der gesicherte Merker kann älter sein, und „start“ meldet noch einmal
        neu = lambda a, b: any(a < an <= b for _, an in self.neustart + self.absturz)
        letzter = None
        for i, (t, was, v) in enumerate(self.befehle):
            if was != "zahl":
                continue
            danach = [(w, x) for u, w, x in self.befehle[i + 1:] if u - t <= 60]  # Lösen: volle Leistung, dann „auto“ – oder nichts mehr, weil inzwischen ein anderer übernommen hat
            loesen = v == min(12800, self.max) and (not danach or ("modus", AUTO) in danach[:3])
            if loesen:
                continue
            if letzter and v != letzter[1] and t - letzter[0] < 59 and not neu(letzter[0], t):
                out.append((t, f"zwei Zahlenschritte in {t - letzter[0]} s: {letzter[1]} → {v}"))
            if not letzter or v != letzter[1]:
                letzter = (t, v)
        beob = [a for a in self.log if self.ist(STUFE) == "Nur beobachten" and art(a[1]) == "did"]
        out += [(t, "falsch eingeordnet: " + m) for t, m in beob if len(self.stufen) == 1]
        zeiten = [t for t, *m in self.notiz if not re.search("Spitzen werden nicht gekappt|Peaks are not", str(m))]  # die kommt bei jedem Einschalten der Stufe
        leer = [t for t, v in self.merker if v == ""]  # Eingriff zu Ende: Der nächste darf wieder melden
        out += [(b, f"zwei Meldungen in {b - a} s") for a, b in zip(zeiten, zeiten[1:]) if b - a < 1740 and not any(a <= t <= b for t in leer) and not neu(a, b)]
        for t, m in self.log:
            LOGS.setdefault(muster(m), m)
            soll = "warn" if m.startswith(("Achtung", "Warning")) else "would" if m.startswith(("würde", "would")) else "" if m.startswith(("gelöst (", "released (")) else "did"
            if art(m) != soll or (soll == "did" and not m.startswith(("begrenzt das Entladen", "limits discharging"))) or (
                    soll == "would" and not m.startswith(("würde das Entladen begrenzen", "would limit discharging"))) or "None" in m or "  " in m or "\n" in m:
                out.append((t, f"Logbuch-Text passt nicht zur Karte ({art(m) or 'nichts'}): {m}"))
        return out

    stufen = (1,)

    def frei(self):
        """nichts mehr eingestellt und nichts gemerkt"""
        return self.echt == AUTO and self.ist(MERKER) == ""

    def ruhe(self):
        return self.echt == BLOCK and self.besitzer == "wir" and self.m().get("s") == "an" and self.m().get("m") == "r"

    def spitze(self, w):
        return self.echt == LIMIT and self.echt_w == w and self.m().get("m") == "k" and self.m().get("w") == w


LOGS = {}
muster = lambda m: re.sub(r"\d+([.,]\d+)?|–", "#", m)
NEU = lade(open(BP, encoding="utf-8").read())
R, FEHL = [], []


def welt(dauer=300, bp=None, **kw):
    w = Welt(bp or NEU, **kw)
    for _ in range(dauer):
        w.schritt()
    return w


def zeige(ok, name, w=None, mehr=""):
    R.append(ok)
    if not ok:
        FEHL.append(name)
    if ok and not V:
        return
    print(f"{'ok    ' if ok else 'FEHLER'} {name}{' – ' + mehr if mehr else ''}")
    if w and (V or not ok):
        print("       eigene Befehle:", w.befehle[:14], "| Merker:", w.ist(MERKER), "| Steuermodus:", w.echt, w.echt_w, "von", w.besitzer)
        print("       Verlauf:", w.verlauf[:14])
        print("       Logbuch:", " | ".join(f"{t} {m}" for t, m in w.log[:8]) or "–", "| Abbrüche:" if w.fehler else "", w.fehler[:2] or "")


def fall(name, check, **kw):
    if SUCHE not in name.lower():
        return None
    w = welt(**kw)
    schlecht = w.regeln()
    try:
        gut = bool(check(w))
    except (IndexError, KeyError, StopIteration) as e:
        gut, schlecht = False, schlecht + [f"{type(e).__name__}"]
    zeige(gut and not schlecht and not w.fehler, name, w, str(schlecht[:2]) if schlecht else "")
    return w


# ---- Ausgangslagen und Eingriffe ----
def merk(**kw):
    return json.dumps(kw, separators=(",", ":"))


TS = int(T0.timestamp())
RUHE = dict(wr=BLOCK, merker=merk(s="an", m="r", t=TS - 3000))
SPITZE = dict(wr=LIMIT, zahl=1500, bedarf=3200, merker=merk(s="an", m="k", w=1500, t=TS - 3000))
AB = 20  # erster Takt


def st(e, v):
    return lambda w: w.setze(e, v)


def modus(neu):
    return lambda w: (w.setze(MODUS, neu), w.st_jobs.append("modus"))


def halten_an(w):  # Laden & Halten über die Entladesperre
    w.setze(HOLD, "on"), w.lh_jobs.append("start")


def halten_aus(w):
    w.setze(HOLD, "off"), w.lh_jobs.append("aus")


def bremse(zaeh=False):
    return lambda w: (setattr(w, "bremse_will", True), setattr(w, "bremse_zaeh", zaeh))


def bremse_aus(w):
    w.bremse_will = False


def kalib(an):
    return lambda w: setattr(w, "kalib_will", an)


def hand(sek):
    def f(w):
        w.hand = w.jetzt.timestamp() + sek
        w.setze(HAND, (w.jetzt + timedelta(seconds=sek)).strftime("%Y-%m-%d %H:%M:%S"))
    return f


def wr_weg(weg):
    def f(w):
        w.wr_weg = weg
        w.zeige_wr()
    return f


def von_aussen(option, wer="hand"):
    return lambda w: w.stelle(option, wer)


def stufig(*paare):
    """(ab Sekunde, Wert), …"""
    return lambda t: [v for a, v in paare if a <= t][-1]


B1, L1, A1 = ("modus", BLOCK), ("modus", LIMIT), ("modus", AUTO)
Z = lambda v: ("zahl", float(v))
nichts = lambda w: not w.befehle

# ==== 0. Bauweise ====
if not SUCHE:
    text = open(BP, encoding="utf-8").read()
    roh = yaml.load(text, Loader=L)
    zeige("from_json(" not in text and text.count("from_json if") == 2, "Bauweise: from_json nur ohne Ersatzwert und hinter einem Muster")

    def schritte(x):
        if isinstance(x, dict):
            if "action" in x and not isinstance(x["action"], dict):
                yield x
            for v in x.values():
                yield from schritte(v)
        elif isinstance(x, list):
            for v in x:
                yield from schritte(v)

    alle = [s for s in schritte(roh["actions"]) if s["action"] in ("select.select_option", "number.set_value")]
    zeige(len(alle) == 5 and all(s.get("continue_on_error") is True for s in alle), "Bauweise: jeder Befehl an den Wechselrichter mit continue_on_error", mehr=str(len(alle)))
    ohne = [x for x in re.findall(r"\{\{(.*?)\}\}", text, re.S) if re.search(r"\sif\s", x) and not re.search(r"\selse\s", x)]
    zeige(not ohne, "Bauweise: jedes Inline-if hat ein else", mehr=str(ohne[:1]) if ohne else "")
    zeige(roh["blueprint"]["homeassistant"]["min_version"] == "2024.10.0" and roh["mode"] == "queued" and roh["max"] == 3, "Bauweise: min_version, queued, max 3")
    eing = {k: v for g in roh["blueprint"]["input"].values() for k, v in g["input"].items()}
    zeige(set(EIN) <= set(eing) and [k for k, v in eing.items() if "default" not in v] == ["grid_power_entity", "storage_mode_entity", "discharge_limit_entity"],
          "Bauweise: Eingaben, drei ohne Vorgabe", mehr=str([k for k, v in eing.items() if "default" not in v]))

    # Das Muster darf bei kaputtem Text nicht endlos rechnen (Home Assistant stünde so lange still)
    mu = max(re.findall(r"from_json if t is match\('(.*?)'\) else", text), key=len)
    ab = time.process_time()
    for x in ('{"k":[' + "[1 ],  " * 22 + "x", '{"m":[' + "1 ,  " * 40 + "x", '{"k":[ ' + "[ 1 , 2 ] , " * 18 + "x", '{"k":[[1' + " " * 200 + "x", '{ ' * 100, '{"a" : 1 , ' * 20 + "x", '{"m":[1' + " ]" * 60):
        assert re.match(mu, x) is None
    dauer = time.process_time() - ab
    zeige(dauer < 0.3, "Bauweise: Muster ist auch bei kaputtem Text schnell", mehr=f"{dauer:.2f} s")

# ==== 1. Beginn, Ende, Einstellungen ====
fall("Beginn: 19 % → gesperrt, Merker vor dem Befehl", lambda w: w.befehle == [(AB, *B1)] and w.ruhe() and w.merker[0][0] == AB and w.m() == dict(s="an", m="r", t=TS + AB)
     and len(w.log) == 1 and "20 %" in w.log[0][1] and "19 %" in w.log[0][1], soc=19)
fall("Beginn: genau 20 % nicht", nichts, soc=20)
fall("Beginn: 19,9 %", lambda w: w.b() == [B1], soc=19.9)
fall("Beginn: Vorrat 30 %", lambda w: w.b() == [B1], soc=29, werte=AN.replace('"s":20', '"s":30'))
fall("Vorrat 80 % gilt als 50 %, 3 % als 10 %", lambda w: w.b() == [B1], soc=49, werte=AN.replace('"s":20', '"s":80'))
fall("Vorrat 3 % gilt als 10 %", lambda w: w.b() == [B1], soc=9.5, werte=AN.replace('"s":20', '"s":3'))
fall("Vorrat 3 % gilt als 10 %: bei 10 % nicht", nichts, soc=10, werte=AN.replace('"s":20', '"s":3'))
fall("Ohne „s“ gilt 20 %", lambda w: w.b() == [B1], soc=19, werte='{"kd":1}')
fall("Ohne „s“ gilt 20 %: bei 21 % nicht", nichts, soc=21, werte='{"kd":1}')
fall("Ende: 22,9 % bleibt gesperrt", lambda w: nichts(w) and w.ruhe(), soc=22.9, dauer=700, **RUHE)
fall("Ende: 23 % löst im nächsten Takt", lambda w: w.b() == [A1] and w.frei() and w.befehle[0][0] == 140 and len(w.raten) == 1 and len(w.log) == 1 and "23 %" in w.log[0][1],
     soc=stufig((0, 22), (100, 23)), **RUHE)
fall("Ende in der Spitze: erst die Zahl auf das Maximum, dann „auto“", lambda w: w.b() == [Z(12800), A1] and w.befehle[1][0] - w.befehle[0][0] == 2 and w.frei(), soc=23, **SPITZE)
fall("Ende in der Spitze: Maximum der Zahl 10000", lambda w: w.b() == [Z(10000), A1] and w.frei(), soc=23, zahl_max=10000, **SPITZE)
fall("Nach dem Lösen frühestens nach 5 min wieder", lambda w: w.b() == [A1, B1] and w.befehle[1][0] - w.befehle[0][0] >= 300, soc=stufig((0, 23), (60, 15)), dauer=700, **RUHE)
for name, werte in (("kd = 0", AUS), ("ohne kd", '{"l":2000,"s":20}'), ("leer", ""), ("unknown", "unknown"), ("abgeschnitten", AN[:-1]), ("abgeschnitten nach kd", '{"kd":1,"l":'),
                    ("kein JSON", "{kd:1}"), ("Liste", '[1,2]'), ("kd als Text", AN.replace('"kd":1', '"kd":"1"')), ("ka = 1", AN.replace('"ka":0', '"ka":1')),
                    ("Monat nicht dabei", AN.replace('"m":[1,2,3,10,11,12]', '"m":[1,2]')), ("keine Monate", AN.replace('"m":[1,2,3,10,11,12]', '"m":[]'))):
    fall(f"Einstellungen {name}: beginnt nicht", lambda w: nichts(w) and not w.log, werte=werte)
    fall(f"Einstellungen {name}: löst eine laufende Sperre", lambda w: w.b() == [A1] and w.frei() and w.befehle[0][0] <= 61, ereignisse=[(60, st(WERTE, werte))], **RUHE)
fall("Einstellungen: m ist keine Liste → Vorgabe (Oktober bis März)", lambda w: w.b() == [B1], werte=AN.replace("[1,2,3,10,11,12]", "7"))
fall("Einstellungen: m ist keine Liste → Vorgabe, im Mai nicht", nichts, werte=AN.replace("[1,2,3,10,11,12]", "7"), t0=datetime(2026, 5, 5, 17, 0, tzinfo=timezone.utc))
fall("Einstellungen: l ist ein Text → 2000 W", lambda w: w.spitze(1500), werte=AN.replace('"l":2000', '"l":"x"'), bedarf=3200, wr=BLOCK, merker=RUHE["merker"])
fall("Einstellungen mit Leerzeichen", lambda w: w.b() == [B1], werte='{ "kd" : 1 , "s" : 20 , "m" : [ 1, 12 ] }')
fall("Stufe „Aus“: beginnt nicht", nichts, stufe="Aus")
for name, kw in (("Akku-Modus erst seit 90 s „Automatik“", dict(seit={MODUS: 100})), ("Laden & Halten erst seit 200 s aus", dict(seit={HOLD: 200})),
                 ("Steuermodus erst seit 30 s „auto“", dict(seit={WR: 30})), ("Merker erst seit 100 s leer", dict(seit={MERKER: 100}))):
    fall(f"Beginn wartet: {name}", lambda w: nichts(w), dauer=25, **kw)
    fall(f"Beginn wartet: {name}, dann beginnt er", lambda w: w.b() == [B1], dauer=300, **kw)
for name, kw in (("Akku-Modus „Laden aus Netz“", dict(modus="Laden aus Netz")), ("Laden & Halten an", dict(st={HOLD: "on"})), ("Sperr-Merker an", dict(st={HMARK: "on"}, fehlt=())),
                 ("Lade-Bremse", dict(st={BREMSE: "on"}, wr=PV, ereignisse=[(1, bremse(True))])), ("Kalibrierhilfe", dict(st={KALIB: "on"}, wr=LIMIT, kalib_will=True)), ("Netzziel gesetzt", dict(st={NETZZIEL: '{"w":-500,"s":"ok"}'})),
                 ("Backup-Modus", dict(st={BACKUP: "on"})), ("Netzstatus", dict(st={STATUS: "off_grid"})), ("Handbetrieb", dict(hand=TS + 9999)),
                 ("fremde Entladesperre", dict(wr=BLOCK)), ("im Mai", dict(t0=datetime(2026, 5, 5, 17, 0, tzinfo=timezone.utc))), ("fremde Begrenzung", dict(wr=LIMIT)), ("PV-Ladebegrenzung", dict(wr=PV))):
    dauer = 200 if name == "Sperr-Merker an" else 700
    fall(f"Beginnt nicht: {name}", lambda w: nichts(w) and not w.log and w.ist(MERKER) == "", dauer=dauer, **kw)
fall("Netzziel mit w = 0 stört nicht", lambda w: w.b() == [B1], st={NETZZIEL: '{"w":0,"s":"","p":0,"k":0,"f":0,"b":0,"r":0}'})
fall("Fehlen die Helfer der anderen, geht es trotzdem", lambda w: w.b() == [B1], fehlt=[NETZZIEL, HAND, KALIB, HMARK, BREMSE, MONATE])

for name, kw in (("Ladestand 50 %", dict(soc=50)), ("im Mai", dict(t0=datetime(2026, 5, 5, 17, 0, tzinfo=timezone.utc))), ("kd = 0", dict(werte=AUS)), ("Laden & Halten", dict(st={HOLD: "on"})),
                 ("Akku-Modus „Entladen“", dict(modus="Entladen", wr=ENTLADEN)), ("Stufe „Aus“", dict(stufe="Aus"))):
    fall(f"Kein Lauf im Takt, solange nichts zu tun ist: {name}", lambda w: not w.laeufe, dauer=700, **kw)
fall("Ruhe: nur alle 5 min ein Lauf", lambda w: len(w.laeufe) == 4 and w.ruhe(), dauer=1200, **RUHE)

# ==== 2. Spitze ====
K = dict(wr=BLOCK, merker=RUHE["merker"])
fall("Spitze: 3200 W bei Grenze 2000 → 1500 W, erst nach 40 s", lambda w: w.b() == [L1, Z(1500)] and w.befehle[0][0] == 60 and w.spitze(1500) and "1,5 kW" in w.log[0][1].replace("1.5", "1,5"),
     bedarf=3200, dauer=130, **K)
fall("Spitze: 30 s Wasserkocher wird nicht gekappt", lambda w: nichts(w) and w.ruhe(), bedarf=stufig((0, 500), (15, 3200), (45, 500)), **K)
fall("Spitze: beginnt aus „frei“ über die Sperre", lambda w: w.b() == [B1, L1, Z(1500)] and w.spitze(1500), bedarf=3200, dauer=200)
fall("Spitze: genau an der Grenze nicht", nichts, bedarf=2000, **K)
fall("Spitze: 1 W darüber → 500 W", lambda w: w.spitze(500), bedarf=2001, **K)
fall("Spitze: höher im nächsten Takt", lambda w: w.b() == [Z(3000)] and w.befehle[0][0] == 80 and w.spitze(3000), **{**SPITZE, "bedarf": stufig((0, 3200), (70, 4600))})
fall("Spitze: bleibt, wenn der Akku liefert (kein Pendeln)", lambda w: nichts(w) and w.spitze(1500), dauer=1200, **SPITZE)
fall("Spitze: tiefer erst nach 2 min", lambda w: w.b() == [Z(500)] and 180 <= w.befehle[0][0] - 20 <= 200 and w.spitze(500), **{**SPITZE, "bedarf": stufig((0, 3200), (70, 2300))}, dauer=400)
fall("Spitze: 1 min tiefer, dann wieder: nichts", lambda w: nichts(w) and "u" not in w.m(), **{**SPITZE, "bedarf": stufig((0, 3200), (70, 2300), (130, 3200))}, dauer=400)
fall("Spitze vorbei: nach 2 min direkt gesperrt", lambda w: w.b() == [B1] and w.befehle[0][0] == 200 and w.ruhe() and len(w.log) == 1, **{**SPITZE, "bedarf": stufig((0, 3200), (70, 800))}, dauer=400)
fall("Spitze: höchstens das Maximum der Zahl (steht nach dem Wählen schon dort)", lambda w: w.b() == [L1] and w.spitze(2600), bedarf=9000, zahl_max=2600, dauer=500, **K)
fall("Spitze: Sensoren in kW", lambda w: w.b() == [L1, Z(1500)] and w.spitze(1500), bedarf=3200, kw=True, **K)
fall("Spitze: nach dem ersten Wert frühestens 1 min später höher", lambda w: w.b() == [L1, Z(1500), Z(3000)] and w.befehle[2][0] - w.befehle[1][0] >= 59, bedarf=stufig((0, 3200), (62, 4600)), **K)
fall("Spitze: Zahl von außen verstellt: nachgestellt", lambda w: w.b() == [Z(1500)] and w.spitze(1500), ereignisse=[(70, lambda w: w.stelle_zahl(9000))], **SPITZE)
fall("Spitze am Tag: Sonne lädt, kein Entladen nötig", lambda w: nichts(w) and w.ruhe(), bedarf=-3000, dauer=700, **K)
fall("Monatsspitze 3,1 kW über der Obergrenze: 3200 W → 500 W", lambda w: w.spitze(500), bedarf=3200, monate="2611:4.2:030715 2612:3.1:011815", **K)
fall("Monatsspitze unter der Obergrenze zählt nicht", lambda w: w.spitze(1500), bedarf=3200, monate="2612:1.1:011815", **K)
fall("Monatsspitze nur vom Vormonat zählt nicht", lambda w: w.spitze(1500), bedarf=3200, monate="2611:4.2:030715", **K)
for name, m in (("kaputt", "2612:abc 2612:9"), ("unknown", "unknown"), ("leer", ""), ("mit zwei Punkten", "2612:1.2.3:011815"), ("unmöglich hoch", "2612:140.5:011815"), ("nicht verfügbar", "unavailable")):
    fall(f"Monatsspitze {name}: Obergrenze gilt", lambda w: w.spitze(1500), bedarf=3200, monate=m, **K)
NACHT = datetime(2026, 11, 30, 23, 58, tzinfo=timezone.utc)
fall("Monatswechsel: die alte Monatsspitze gilt nicht mehr", lambda w: not w.b(0, 120) and w.b(120) == [L1, Z(1500)], bedarf=3200, monate="2611:4.2:030715", t0=NACHT, dauer=400, **K)
fall("Monatswechsel in einen Monat ohne Haken: löst", lambda w: w.b() == [A1] and 120 <= w.befehle[0][0] <= 440 and w.frei(), werte=AN.replace("[1,2,3,10,11,12]", "[11]"), t0=NACHT, dauer=600, **K)

# ==== 3. und 4. Sensoren kurz und lange weg, Neustart ====
for lage, kw, steht in (("Ruhe", RUHE, lambda w: w.ruhe()), ("Spitze", SPITZE, lambda w: w.spitze(1500))):
    for name, e in (("Ladestand", [SOC]), ("Akku-Leistung", [POWER]), ("Netzleistung", [NETZ]), ("alle BYD-Sensoren", ALLE), ("alle", (SOC, NETZ, POWER))):
        for von, dauer in ((100, 30), (75, 40), (100, 840)):
            fall(f"{lage}: {name} {dauer} s weg: bleibt", lambda w: nichts(w) and steht(w), ausfall=[(von, von + dauer, e)], dauer=von + dauer + 130, **kw)
    for name, e in (("Ladestand", SOC), ("Netzleistung", NETZ)):
        fall(f"{lage}: {name} 16 min weg: löst nach 15 min, einmal im Logbuch", lambda w: w.b(0, 1060) == ([A1] if lage == "Ruhe" else [Z(12800), A1]) and 1000 <= w.befehle[0][0] <= 1160
             and len([1 for _, m in w.log if art(m) == ""]) == 1, ausfall=[(100, 9999, [e])], dauer=1300, **kw)
        fall(f"{lage}: {name} gibt es nicht: löst", lambda w: w.b()[-1] == A1 and w.befehle[0][0] <= 300 and w.frei(), fehlt=[e], dauer=500, **kw)
fall("Ruhe: Akku-Leistung 16 min weg: bleibt gesperrt", lambda w: nichts(w) and w.ruhe(), ausfall=[(100, 9999, [POWER])], dauer=1300, **RUHE)
fall("Ruhe: Akku-Leistung kurz weg, Spitze beginnt: gekappt über die Netzleistung", lambda w: w.b() == [L1, Z(1500)] and w.spitze(1500), bedarf=stufig((0, 500), (110, 3200)), ausfall=[(100, 400, [POWER])],
     dauer=400, **K)
fall("Ruhe: Akku-Leistung schon 15 min weg: keine neue Spitze", lambda w: nichts(w) and w.ruhe(), bedarf=stufig((0, 500), (1100, 3200)), ausfall=[(100, 9999, [POWER])], dauer=1500, **K)
fall("Spitze: Akku-Leistung 16 min weg: nach 15 min gesperrt, keine neue Spitze", lambda w: w.b() == [B1] and 1000 <= w.befehle[0][0] <= 1060 and w.ruhe(), ausfall=[(100, 9999, [POWER])], dauer=1500, **SPITZE)
fall("Ruhe: Ladestand kurz weg, Spitze beginnt: wird gekappt", lambda w: w.b() == [L1, Z(1500)] and w.spitze(1500), bedarf=stufig((0, 500), (110, 3200)), ausfall=[(100, 400, [SOC])], dauer=400, **K)
fall("Frei: Ladestand kurz weg: beginnt erst danach", lambda w: w.b() == [B1] and w.befehle[0][0] >= 200, ausfall=[(1, 200, [SOC])])
fall("Frei: Netzleistung weg: beginnt nicht", nichts, ausfall=[(1, 9999, [NETZ])])
fall("Ladestand eingefroren (über 1 h alt): löst", lambda w: w.b() == [A1] and w.frei(), ereignisse=[(30, lambda w: setattr(w, "fuehler", lambda: None)), (31, lambda w: setattr(w.z[SOC], "last_reported", T0 - timedelta(hours=2)))], dauer=400, **RUHE)
fall("Spitze steigt, während die Akku-Leistung kurz fehlt: hält, danach höher", lambda w: not w.b(0, 200) and w.b() == [Z(3000)], **{**SPITZE, "bedarf": stufig((0, 3200), (110, 4600))}, ausfall=[(100, 200, [POWER])], dauer=400)
for lage, kw, steht in (("Ruhe", RUHE, lambda w: w.ruhe()), ("Spitze", SPITZE, lambda w: w.spitze(1500))):
    fall(f"{lage}: Neustart von Home Assistant, Sensoren kommen 2:30 min später: bleibt", lambda w: nichts(w) and steht(w), neustart=[(60, 120)], ausfall=[(60, 270, (SOC, NETZ, POWER))], dauer=600, **kw)
    fall(f"{lage}: Neustart, inzwischen Stufe „Aus“: löst gleich", lambda w: w.b()[-1] == A1 and w.befehle[0][0] == 120 and w.frei(), neustart=[(60, 120)], ereignisse=[(90, st(STUFE, "Aus"))], dauer=300, **kw)
    fall(f"{lage}: Wechselrichter 5 min weg: nichts geschrieben, Merker bleibt", lambda w: nichts(w) and steht(w), ereignisse=[(50, wr_weg(True)), (350, wr_weg(False))], dauer=500, **kw)
    fall(f"{lage}: Wechselrichter weg, inzwischen Stufe „Aus“: löst, sobald er da ist", lambda w: w.befehle[0][0] >= 350 and w.b()[-1] == A1 and w.frei(),
         ereignisse=[(50, wr_weg(True)), (100, st(STUFE, "Aus")), (350, wr_weg(False))], dauer=600, **kw)
fall("Neustart zwischen Merker und Befehl: wird nachgeholt", lambda w: w.ruhe(), verzug=lambda nr, was, v: None if nr == 0 else 1, neustart=[(21, 60)], dauer=700, soc=15)
fall("Neustart in der Spitze zwischen Merker und Befehl: Sperre ist nicht verwaist", lambda w: w.ruhe() or w.spitze(1500), wr=BLOCK, bedarf=3200, merker=merk(s="an", m="k", w=1500, t=TS), besitzer="wir",
     neustart=[(2, 60)], dauer=900)
for e, name in ((STUFE, "Stufe"), (WERTE, "Einstellungen"), (MODUS, "Akku-Modus")):
    fall(f"Helfer {name} kurz nicht verfügbar: bleibt", lambda w: nichts(w) and w.ruhe(), ereignisse=[(70, st(e, "unavailable")), (200, st(e, {STUFE: "Aktiv", WERTE: AN, MODUS: "Automatik"}[e]))], dauer=400, **RUHE)
    fall(f"Helfer {name} bleibt weg: löst", lambda w: w.b() == [A1] and w.frei(), ereignisse=[(70, st(e, "unavailable"))], dauer=1200, **RUHE)

# Absturz: Die Helfer kommen aus der letzten Sicherung. Die eigene Sperre darf nie ohne Merker dastehen, eine fremde nie als eigene gelten.
for ab in (21, 22, 25, 60, 300, 890):
    fall(f"Absturz {ab - 20} s nach dem Beginn: Sperre gehört weiter dieser Automation", lambda w: w.ruhe() and not w.notiz, absturz=[(ab, ab + 60)], dauer=ab + 700)
    fall(f"Absturz {ab - 20} s nach dem Beginn, danach ist der Vorrat voll: löst", lambda w: w.b()[-1] == A1 and w.frei(), absturz=[(ab, ab + 60)], soc=stufig((0, 15), (ab + 5, 90)), dauer=ab + 700)
    fall(f"Absturz {ab - 20} s nach dem Beginn, danach Stufe „Aus“: löst", lambda w: w.b()[-1] == A1 and w.frei(), absturz=[(ab, ab + 60)], ereignisse=[(ab + 100, st(STUFE, "Aus"))], dauer=ab + 700)
for ab in (61, 63, 100, 400):
    fall(f"Absturz in der Spitze ({ab} s), der gesicherte Merker sagt noch Ruhe: regelt weiter", lambda w: w.spitze(1500) and not w.notiz, bedarf=3200, absturz=[(ab, ab + 60)], dauer=ab + 500, **K)
    fall(f"Absturz in der Spitze ({ab} s), danach ist der Vorrat voll: löst", lambda w: w.b()[-1] == A1 and w.frei(), bedarf=3200, absturz=[(ab, ab + 60)], soc=stufig((0, 15), (ab + 5, 90)), dauer=ab + 700, **K)
fall("Absturz nach dem Lösen, danach sperrt jemand von Hand: bleibt stehen", lambda w: w.b() == [A1] and w.echt == BLOCK and w.besitzer == "hand", soc=24, absturz=[(400, 460)], ereignisse=[(430, von_aussen(BLOCK))], dauer=1200, **RUHE)
fall("Gesichert wird nur am Beginn und am Ende", lambda w: len(w.gesichert_um) == 2 and w.frei(), bedarf=stufig((0, 500), (100, 3200), (400, 500)), soc=stufig((0, 15), (900, 24)), dauer=1400)
fall("Gesichert wird vor dem ersten Befehl", lambda w: w.gesichert_um == [AB] and w.befehle[0][0] == AB)
fall("Nur beobachten: nichts gesichert", lambda w: not w.gesichert_um, stufe="Nur beobachten", dauer=700)
fall("Sperre ohne Merker nach einem Neustart: einmal gesagt, nichts geschrieben", lambda w: nichts(w) and len(w.notiz) == 1 and BLOCK in w.notiz[0][2] and w.echt == BLOCK, wr=BLOCK, neustart=[(60, 120)], dauer=900)
fall("Sperre ohne Merker, Stufe wird „Aktiv“: gesagt", lambda w: nichts(w) and len(w.notiz) == 1 and LIMIT in w.notiz[0][2], wr=LIMIT, stufe="Aus", ereignisse=[(30, st(STUFE, "Aktiv"))], dauer=300)
for name, kw in (("Laden & Halten hält", dict(st={HOLD: "on", HMARK: "on"}, wr=BLOCK)), ("Kalibrierhilfe läuft", dict(st={KALIB: "on"}, wr=LIMIT, kalib_will=True)), ("Laden aus Netz", dict(modus="Laden aus Netz", wr=LADEN))):
    fall(f"Neustart, {name}: keine Meldung", lambda w: nichts(w) and not w.notiz, neustart=[(60, 120)], dauer=400, **kw)

# ==== 5. Rangfolge: ein anderer übernimmt (ohne Verspätung) ====
# Lösen aus der Spitze und Laden & Halten fast zugleich: Es sperrt ohne Vorlauf, der Steuermodus zeigt noch die eigene Begrenzung
for g_name, tun in (("Stufe „Aus“", st(STUFE, "Aus")), ("kd = 0", st(WERTE, AUS)), ("Handbetrieb", hand(9999)), ("Ladestand 24 %", lambda w: setattr(w, "soc", 24))):
    for d in (1, 3, 5, 8):
        schlecht = []
        for abstand in range(-3, 13):
            if SUCHE not in f"zugleich: {g_name} und laden & halten, befehle brauchen {d} s".lower():
                break
            ab = 80 if g_name.startswith("Lade") else 70
            w = welt(dauer=400, verzug=d, nach=d, halt_warte=0, ereignisse=[(65, tun), (ab + abstand, halten_an)], **SPITZE)
            bl = [i for i, x in enumerate(w.verlauf) if x[1:] == (BLOCK, "halten")]
            if w.regeln() or w.fehler or w.echt != BLOCK or not bl or any(x[1] == AUTO for x in w.verlauf[bl[0]:]):
                schlecht.append((abstand, w.befehle, w.verlauf[-6:], w.regeln()[:1]))
        else:
            zeige(not schlecht, f"Zugleich: {g_name} und Laden & Halten, Befehle brauchen {d} s: Entladesperre bleibt", mehr=str(schlecht[:1]) if schlecht else "")
for lage, kw in (("Ruhe", RUHE), ("Spitze", SPITZE)):
    fall(f"{lage}: Laden & Halten über die Entladesperre: übernimmt, nichts geschrieben", lambda w: nichts(w) and w.echt == BLOCK and w.besitzer in ("halten", "wir") and w.an(HMARK) and w.ist(MERKER) == "" and len(w.log) == 1,
         ereignisse=[(70, halten_an)], dauer=400, **kw)
    fall(f"{lage}: … und endet: Laden & Halten löst selbst", lambda w: nichts(w) and w.frei(), ereignisse=[(70, halten_an), (400, halten_aus)], dauer=500, **kw)
    fall(f"{lage}: Laden & Halten nach 10 s wieder aus", lambda w: w.b(0, 120) == [] and (w.echt == AUTO or w.m().get("s") == "an"), ereignisse=[(70, halten_an), (80, halten_aus)], dauer=600, **kw)
    fall(f"{lage}: Laden & Halten über die Reserve: löst nach 5 min", lambda w: w.b()[-1] == A1 and 370 <= w.befehle[0][0] <= 440 and w.frei(), ereignisse=[(70, st(HOLD, "on"))], dauer=600, **kw)
    for m, s in (("Laden aus Netz", LADEN), ("Entladen", ENTLADEN)):
        fall(f"{lage}: „{m}“: nichts geschrieben, Merker leer", lambda w: nichts(w) and w.echt == s and w.ist(MERKER) == "" and len(w.log) == 1, ereignisse=[(70, modus(m))], dauer=400, **kw)
    fall(f"{lage}: Lade-Bremse: nichts geschrieben, Merker leer", lambda w: nichts(w) and w.echt == PV and w.ist(MERKER) == "", ereignisse=[(70, bremse())], dauer=400, **kw)
    fall(f"{lage}: Handbetrieb: löst sofort", lambda w: w.b()[-1] == A1 and w.befehle[0][0] == 70 and w.frei(), ereignisse=[(70, hand(3600))], dauer=400, **kw)
    fall(f"{lage}: Steuermodus von außen „auto“: Merker leer, 5 min Pause, dann neu", lambda w: w.echt != AUTO and w.befehle[0][0] - w.merker[0][0] >= 300 and w.merker[0][1] == "" and len(w.log) >= 2,
         ereignisse=[(70, von_aussen(AUTO))], dauer=700, **kw)
    for name, s in (("Laden sperren (Ladesperre)", "block_charging"), ("PV-Laden begrenzen (Lade-Grenze)", PV)):
        fall(f"{lage}: Steuermodus von außen auf {name}: gehört einem anderen", lambda w: nichts(w) and w.echt == s and w.ist(MERKER) == "", ereignisse=[(70, von_aussen(s))], **kw)
fall("Kalibrierhilfe beginnt unter der Sperre nicht", lambda w: nichts(w) and w.ruhe() and not w.an(KALIB), kalib_will=True, dauer=400, **RUHE)
fall("Kalibrierhilfe läuft schon: wartet, bis sie fertig ist", lambda w: w.b() == [B1] and w.befehle[0][0] > 360, wr=LIMIT, st={KALIB: "on"}, kalib_will=True, ereignisse=[(300, kalib(False))], dauer=700)
fall("Entladesperre von Hand, bevor sie beginnt: bleibt stehen", lambda w: nichts(w) and w.echt == BLOCK, wr=BLOCK, ereignisse=[(100, st(STUFE, "Aus"))], dauer=400)

fall("Lade-Bremse greift ein, ihr Befehl braucht 25 s: kein eigenes „auto“ dazwischen", lambda w: nichts(w) and w.echt == PV and w.an(BREMSE) and w.ist(MERKER) == "", verzug=10, nach=25, ereignisse=[(50, bremse())], dauer=400, **RUHE)
fall("Kalibrierhilfe meldet sich mitten im Lösen: kein „auto“ mehr", lambda w: w.b() == [Z(12800)] and w.frei(), ereignisse=[(70, st(STUFE, "Aus")), (71, st(KALIB, "on"))], dauer=500, **SPITZE)
for l in ("1e16", "1e20", "9999999999999999", "-5"):
    fall(f"Obergrenze {l}: beginnt trotzdem", lambda w: w.b()[:1] == [B1], werte=AN.replace('"l":2000', f'"l":{l}'))
    fall(f"Obergrenze {l}: Stufe „Aus“ löst", lambda w: w.b()[-1] == A1 and w.frei(), werte=AN.replace('"l":2000', f'"l":{l}'), ereignisse=[(100, st(STUFE, "Aus"))], dauer=400, **RUHE)

# ==== 6. Schreiben scheitert ====
def verloren(bis, ab=0):  # Befehle in dieser Zeit kommen nie an
    return lambda nr, was, v: None if ab <= WELT.t < bis else 1


fall("Lösen: erster Versuch geht verloren, dann beginnt Laden & Halten: kein zweites „auto“", lambda w: w.b() == [A1] and w.echt == BLOCK and w.an(HMARK) and w.ist(MERKER) == "", soc=24, verzug=verloren(24),
     ereignisse=[(25, halten_an)], dauer=400, **RUHE)
fall("Lösen: erster Versuch geht verloren, dann „Laden aus Netz“: kein zweites „auto“", lambda w: w.b() == [A1] and w.echt == LADEN and w.ist(MERKER) == "", soc=24, verzug=verloren(24),
     ereignisse=[(25, st(MODUS, "Laden aus Netz")), (45, modus("Laden aus Netz"))], dauer=400, **RUHE)

fall("Sperren scheitert: 3 Versuche je Takt, eine Meldung", lambda w: w.echt == AUTO and len(w.notiz) == 1 and len(w.b(0, 80)) == 3 and w.m().get("m") == "r" and len(w.log) == 1, verzug=None, dauer=1500)
fall("Sperren scheitert: nach 30 min die nächste Meldung", lambda w: len(w.notiz) == 2 and w.notiz[1][0] - w.notiz[0][0] >= 1800, verzug=None, dauer=2400)
fall("Sperren scheitert 5 min, dann klappt es", lambda w: w.ruhe() and len(w.notiz) == 1 and art(w.log[-1][1]) == "did", verzug=verloren(300), dauer=600)
fall("Sperren scheitert, danach Stufe „Aus“: Merker leer", lambda w: w.frei() and len(w.log) == 2, verzug=None, ereignisse=[(200, st(STUFE, "Aus"))], dauer=600)
fall("Begrenzen scheitert: bleibt gesperrt, gemeldet", lambda w: w.echt == BLOCK and w.m()["s"] == "an" and len(w.notiz) == 1 and set(w.b()) == {L1}, bedarf=3200, verzug=None, dauer=500, **K)
fall("Zahl lässt sich nicht setzen: zurück auf Sperren und melden", lambda w: w.b(0, 140) == [L1, Z(1500), Z(1500), Z(1500), B1] and w.echt == BLOCK and len(w.notiz) == 1, bedarf=3200,
     verzug=lambda nr, was, v: None if was == "zahl" else 1, dauer=140, **K)
fall("Zahl lässt sich nicht setzen: 30 min lang keine neue Spitze, dann wieder", lambda w: w.b(140, 1860) == [] and w.b(1860)[:1] == [L1] and len(w.notiz) == 2, bedarf=3200,
     verzug=lambda nr, was, v: None if was == "zahl" else 1, dauer=2150, **K)
fall("Zahl lässt sich nicht setzen: höchstens alle 30 min eine Meldung", lambda w: len(w.notiz) == 1 and w.m().get("s") == "an", bedarf=3200, verzug=lambda nr, was, v: None if was == "zahl" else 1, dauer=1500, **K)
fall("Zahl wird nicht verfügbar: zurück auf Sperren", lambda w: w.b(0, 200)[-1] == B1 and len(w.notiz) == 1, bedarf=3200, zahl_da=False, dauer=300, **K)
fall("Lösen scheitert: Merker bleibt, eine Meldung, später gelöst", lambda w: w.frei() and len(w.notiz) == 1 and len(w.b(0, 80)) == 3, soc=24, verzug=verloren(400), dauer=700, **RUHE)
for name, tun in (("Netzstatus", st(STATUS, "off_grid")), ("Handbetrieb", hand(9999)), ("Monat zu Ende", st(WERTE, AN.replace("[1,2,3,10,11,12]", "[1]")))):
    fall(f"Lösen scheitert 90 s lang ({name}): danach jede Minute ein Versuch", lambda w: w.echt == AUTO and w.befehle[-1][0] <= 205, verzug=lambda nr, was, v: None if WELT.t < 190 else 1, ereignisse=[(100, tun)], dauer=280, **RUHE)
fall("Dienst meldet einen Fehler: der Lauf geht weiter", lambda w: w.ruhe(), verzug=lambda nr, was, v: "fehler" if nr < 2 else 1)
for fehlt_opt in (BLOCK, LIMIT):
    fall(f"Option {fehlt_opt} fehlt: beginnt nicht, einmal gemeldet", lambda w: nichts(w) and len(w.notiz) == 1 and fehlt_opt in w.notiz[0][2], optionen=[o for o in OPT if o != fehlt_opt], stufe="Aus",
         ereignisse=[(30, st(STUFE, "Aktiv"))], dauer=700)
fall("Merker-Helfer fehlt: beginnt nicht, einmal gemeldet", lambda w: nichts(w) and len(w.notiz) == 1 and MERKER in w.notiz[0][2], fehlt=[MERKER], stufe="Aus", ereignisse=[(30, st(STUFE, "Aktiv"))], dauer=700)
fall("Merker-Helfer leer angelegt (unknown): beginnt", lambda w: w.b() == [B1], merker="unknown", besitzer="fremd")
fall("Rückfall des Wechselrichters in der Ruhe: gemeldet, nach 5 min neu", lambda w: w.b() == [B1] and w.befehle[0][0] >= 370 and "auto" in w.log[0][1], ereignisse=[(70, von_aussen(AUTO, "wechselrichter"))], dauer=700, **RUHE)

# ==== 7. Stufe Aus, Stromausfall, Nur beobachten ====
for lage, kw in (("Ruhe", RUHE), ("Spitze", SPITZE)):
    for name, e, v in (("Stufe „Aus“", STUFE, "Aus"), ("Stufe „Nur beobachten“", STUFE, "Nur beobachten"), ("Backup-Modus", BACKUP, "on"), ("Netzstatus", STATUS, "off_grid_operating")):
        fall(f"{lage}: {name}: löst sofort", lambda w: w.b() == ([A1] if lage == "Ruhe" else [Z(12800), A1]) and w.befehle[0][0] == 70 and w.echt == AUTO and '"an"' not in w.ist(MERKER), ereignisse=[(70, st(e, v))], **kw)
fall("Stufe „Aus“ während der 40 s Warten: sofort gelöst, keine Spitze", lambda w: w.b() == [A1] and w.befehle[0][0] == 35, bedarf=3200, ereignisse=[(35, st(STUFE, "Aus"))], **K)
fall("Laden & Halten während der 40 s Warten: nichts geschrieben", lambda w: nichts(w), bedarf=3200, ereignisse=[(35, halten_an)], **K)
SIEHT = dict(stufe="Nur beobachten")
fall("Nur beobachten: schreibt nur Merker und Logbuch", lambda w: nichts(w) and w.m()["s"] == "beob" and w.m()["m"] == "r" and [art(m) for _, m in w.log] == ["would"], dauer=900, **SIEHT)
fall("Nur beobachten: Spitze mit Zahl, dann vorbei", lambda w: nichts(w) and [art(m) for _, m in w.log] == ["would"] * 3 and "1,5 kW" in w.log[1][1].replace("1.5", "1,5") and w.m()["m"] == "r",
     bedarf=stufig((0, 500), (70, 3200), (400, 500)), dauer=700, **SIEHT)
fall("Nur beobachten: Ende still", lambda w: nichts(w) and w.ist(MERKER) == "" and len(w.log) == 1, soc=stufig((0, 15), (200, 23)), dauer=700, **SIEHT)
fall("Nur beobachten → „Aktiv“: beginnt gleich", lambda w: w.b() == [B1] and w.befehle[0][0] == 200, ereignisse=[(190, st(STUFE, "Aktiv"))], dauer=300, **SIEHT)
fall("Nur beobachten: Stromausfall, Laden aus Netz: Merker leer, nichts geschrieben", lambda w: nichts(w) and w.ist(MERKER) == "", ereignisse=[(100, modus("Laden aus Netz")), (110, st(BACKUP, "on"))], dauer=400, **SIEHT)
fall("Nur beobachten: Sensoren 40 s weg: bleibt", lambda w: nichts(w) and len(w.log) == 1 and w.m()["s"] == "beob", ausfall=[(100, 140, (SOC, NETZ, POWER))], dauer=400, **SIEHT)
fall("Nur beobachten: fremde Entladesperre bleibt", lambda w: nichts(w) and w.echt == BLOCK, wr=BLOCK, dauer=400, **SIEHT)


# ==== Der eigene Befehl kommt erst an, wenn schon ein anderer übernommen hat ====
def dezember_ende(w):  # Monat zu Ende: ab jetzt ist der Januar nicht ausgewählt
    w.setze(WERTE, AN.replace("[1,2,3,10,11,12]", "[1]"))


def halten_sofort(w):  # so sperrt Laden & Halten beim einfachen Start
    w.halt_warte = 0
    halten_an(w)


UEBER = {"Laden & Halten (sperrt sofort)": (halten_sofort, lambda w: w.echt == BLOCK and w.an(HMARK) and w.ist(MERKER) == "", halten_aus),
         "Laden & Halten (Entladesperre)": (halten_an, lambda w: w.echt == BLOCK and w.an(HMARK) and w.ist(MERKER) == "", halten_aus),
         "Laden & Halten (Reserve)": (st(HOLD, "on"), lambda w: w.frei(), st(HOLD, "off")),
         "Laden aus Netz": (modus("Laden aus Netz"), lambda w: w.echt == LADEN and w.ist(MERKER) == "", modus("Automatik")),
         "Entladen": (modus("Entladen"), lambda w: w.echt == ENTLADEN and w.ist(MERKER) == "", modus("Automatik")),
         "Laden aus Netz im Handbetrieb": (lambda w: (hand(9999)(w), modus("Laden aus Netz")(w)), lambda w: w.echt in (LADEN, AUTO) and w.ist(MERKER) == "", lambda w: (hand(0)(w), modus("Automatik")(w))),
         "Lade-Bremse": (bremse(), lambda w: w.echt == PV or w.m().get("s") == "an", bremse_aus),
         "Lade-Bremse, bremst gleich wieder": (bremse(True), lambda w: w.echt == PV and w.ist(MERKER) == "", bremse_aus),
         "Kalibrierhilfe": (kalib(True), lambda w: w.an(KALIB) and w.echt == LIMIT and w.besitzer == "kalib" or w.m().get("s") == "an", kalib(False)),
         "Stufe „Aus“": (st(STUFE, "Aus"), lambda w: w.frei(), None), "Stufe „Nur beobachten“": (st(STUFE, "Nur beobachten"), lambda w: w.echt == AUTO and '"an"' not in w.ist(MERKER), None),
         "kd = 0": (st(WERTE, AUS), lambda w: w.frei(), None), "Monat zu Ende": (dezember_ende, lambda w: w.frei(), None),
         "Stromausfall (Backup-Modus)": (st(BACKUP, "on"), lambda w: w.frei(), None), "Stromausfall (Netzstatus)": (st(STATUS, "off_grid"), lambda w: w.frei(), None),
         "Handbetrieb": (hand(9999), lambda w: w.frei(), None)}
# (Lage, wann geht der Befehl hinaus, welcher) – die Spitze beginnt nach 40 s Warten, die Ruhe nach der Spitze zwei Minuten nach ihrem Ende
WEGE = {"Sperren am Beginn": (dict(), 20), "Begrenzen am Beginn der Spitze": (dict(bedarf=3200, **K), 60), "Zahl in der Spitze": (dict(SPITZE, bedarf=stufig((0, 3200), (10, 4600))), 20),
        "Sperren nach der Spitze": (dict(SPITZE, bedarf=stufig((0, 3200), (15, 500))), 140)}
KAM_SPAETER = {u: 0 for u in UEBER}
for u_name, (tun, danach, ende) in UEBER.items():
    for w_name, (kw, ab) in WEGE.items():
        for spaet in (4, 12, 20):
            for nach in sorted({1, spaet - 2}):
                t_ab, kalibriert = ab, u_name == "Kalibrierhilfe"
                if kalibriert:  # Sie beginnt nur zur vollen Minute und nur aus „auto“: Zwei Versuche gehen verloren, der dritte (Sekunde 50) kommt danach an
                    if w_name != "Sperren am Beginn" or nach > 1 or spaet < 12:
                        continue
                    t_ab = 50
                # alle Befehle bis zur Übernahme kommen um „spaet“ Sekunden zu spät, die danach schnell (sie überholen also)
                name = f"Zu spät: {w_name}, {spaet} s, {u_name} nach {nach} s"
                if SUCHE not in name.lower():
                    continue
                w = Welt(NEU, verzug=lambda nr, was, v, g=t_ab + nach, s=spaet, k=kalibriert: None if k and nr < 2 else s if WELT.t <= g else 1, ereignisse=[(t_ab + nach, tun)], **kw)
                for _ in range(t_ab + 780):
                    w.schritt()
                traf, zwischen = any(t <= t_ab + nach for t, _, _ in w.befehle), bool(danach(w))
                # ab wann hat der andere umgestellt? (Lade-Bremse und Kalibrierhilfe erst zu ihrem Takt)
                ab_wann = {"Lade": -(-(t_ab + nach) // 30) * 30, "Kali": 60}.get(u_name[:4] if "Bremse" in u_name or kalibriert else "", t_ab + nach)
                KAM_SPAETER[u_name] += any(t > ab_wann and v != AUTO and t <= t_ab + nach + spaet for t, _, v in w.ankunft)
                (ende or (lambda w: None))(w)
                w.setze(STUFE, "Aus")
                for _ in range(700):
                    w.schritt()
                schlecht = w.regeln()
                zeige(traf and zwischen and w.frei() and not schlecht and not w.fehler, name, w,
                      str(schlecht[:2]) if schlecht else "" if traf and zwischen else "Befehl nicht getroffen" if not traf else "Lage nach der Übernahme stimmt nicht")
if not SUCHE:
    zeige(all(KAM_SPAETER.values()), "Zu spät: bei jeder Übernahme kam ein eigener Befehl wirklich erst danach an", mehr=str(KAM_SPAETER))
# Pflichtfall: „Laden aus Netz“ beginnt, das eigene „discharge_limit“ kommt danach an – der Akku lüde sonst nicht
fall("Pflichtfall: eigenes „discharge_limit“ kommt nach „Laden aus Netz“ an: „auto“, danach lädt er", lambda w: (LIMIT, "wir") in [x[1:] for x in w.verlauf] and A1 in w.b() and w.echt == LADEN and w.ist(MERKER) == "",
     verzug=lambda nr, was, v: 15 if v == LIMIT else 1, ereignisse=[(62, modus("Laden aus Netz"))], bedarf=3200, dauer=700, **K)
fall("Eigenes „discharge_limit“ kommt nach „Laden aus Netz“ mit Laden & Halten an: lädt nach wenigen Minuten", lambda w: w.echt == LADEN and w.ist(MERKER) == "", verzug=lambda nr, was, v: 20 if v == LIMIT else 1,
     ereignisse=[(62, lambda w: (w.setze(HOLD, "on"), w.setze(HMARK, "on"), modus("Laden aus Netz")(w)))], bedarf=3200, dauer=620, **K)
fall("Eigene Sperre kommt nach „Laden aus Netz“ an, Handbetrieb: wird selbst gelöst", lambda w: A1 in w.b() and w.echt != BLOCK and w.ist(MERKER) == "", verzug=lambda nr, was, v: 15 if v == BLOCK else 1,
     ereignisse=[(22, lambda w: (hand(9999)(w), modus("Laden aus Netz")(w)))], dauer=700)
fall("Eigenes „auto“ kommt spät an: danach ist alles frei", lambda w: w.frei(), verzug=18, soc=24, dauer=500, **SPITZE)
fall("Alle Befehle 20 s zu spät: Spitze wird gekappt und endet", lambda w: w.ruhe() and Z(1500) in w.b(), bedarf=stufig((0, 500), (100, 3200), (500, 500)), verzug=20, dauer=1000, **K)


# ==== Zufall ====
def fremde_sperre(w):  # jemand sperrt von Hand, während diese Automation nichts eingestellt hat: Das bleibt stehen
    if w.echt == AUTO and w.ist(MERKER) == "" and not w.offen:
        w.stelle(BLOCK, "hand")


def zufall(nr):
    z = random.Random(nr)
    n = 2100  # 35 Minuten, davon die letzten 13 zum Ausklingen
    ruhig = n - 780
    stufen = [z.choice([-1500, 300, 600, 900, 1900, 2100, 2600, 3300, 4700, 7200]) for _ in range(40)]
    raster = z.choice([35, 90, 240])
    stand = [z.choice([12, 15, 18, 19.5, 19.9, 21, 22.9, 23, 26]) for _ in range(12)] if z.random() < 0.5 else [z.choice([12, 16, 19])] * 12
    aktiv = z.random() < 0.85
    spaet, weg = z.choice([1, 8, 20]), z.choice([0, 0, 0.1, 0.4])
    lage = z.choice([{}, {}, RUHE, dict(SPITZE)]) if aktiv else {}
    lage = {k: v for k, v in lage.items() if k != "bedarf"}
    zurueck = {STUFE: ["Aktiv", "Aktiv", "Nur beobachten", "Aus"], WERTE: [AN, AN, AUS, "", AN[:-3], AN.replace('"l":2000', '"l":900'), AN.replace('"s":20', '"s":35')]}
    tun = [lambda w: w.setze(STUFE, z.choice(zurueck[STUFE])), lambda w: w.setze(WERTE, z.choice(zurueck[WERTE])),
           modus("Laden aus Netz"), modus("Entladen"), modus("Automatik"), modus("Automatik"), halten_an, halten_aus, halten_aus, st(HOLD, "on"), bremse(), bremse(True), bremse_aus, bremse_aus,
           kalib(True), kalib(False), st(BACKUP, "on"), st(BACKUP, "off"), st(STATUS, "off_grid"), st(STATUS, "on_grid"), hand(200), hand(0),
           wr_weg(True), wr_weg(False), wr_weg(False), von_aussen(AUTO), fremde_sperre, st(NETZZIEL, '{"w":-500}'), st(NETZZIEL, "")]
    ereignisse = [(z.randrange(5, ruhig), z.choice(tun)) for _ in range(z.randrange(1, 9))]
    ausfall = [(a, a + z.choice([20, 40, 300, 700]), z.choice([ALLE, (SOC,), (NETZ,), (POWER,), (SOC, NETZ, POWER)])) for a in (z.randrange(5, ruhig) for _ in range(z.randrange(0, 3)))]
    kw = dict(bedarf=lambda t: stufen[t // raster % 40], soc=lambda t: stand[t // 180], stufe="Aktiv" if aktiv else z.choice(["Nur beobachten", "Aus"]), ereignisse=ereignisse, ausfall=ausfall,
              verzug=lambda nr, was, v: None if WELT.t < ruhig and z.random() < weg else z.randrange(1, spaet + 1), kw=z.random() < 0.2, zahl_max=z.choice([12800, 12800, 10240, 3300]),
              monate=z.choice(["", "", "2612:2.7:011815"]), **{z.choice(["neustart", "absturz"]): z.choice([[], [], [], [(a := z.randrange(100, ruhig - 100), a + z.choice([5, 60]))]])}, halt_warte=z.choice([0, 20]),
              t0=T0 + timedelta(seconds=z.randrange(300)), kalib_will=z.random() < 0.15, **lage)
    if "merker" in lage:
        kw["merker"] = lage["merker"]
    w = Welt(NEU, **kw)
    for _ in range(ruhig):
        w.schritt()
    # Ausklingen: Der Wechselrichter ist wieder da, alle Befehle kommen an. Ein Teil endet mit „Aus“, ein Teil mit einer Übernahme.
    schluss = z.choice(["aus", "kd", "halten", "laden", "strom", "beob"])
    w.wr_weg = False
    w.zeige_wr()
    w.ausfall = []
    if schluss in ("aus", "kd", "beob"):
        w.setze(*{"aus": (STUFE, "Aus"), "kd": (WERTE, AUS), "beob": (STUFE, "Nur beobachten")}[schluss])
    elif schluss == "strom":
        w.setze(BACKUP, "on")
    if schluss != "strom":
        w.setze(BACKUP, "off"), w.setze(STATUS, "on_grid")
    w.bremse_will = w.kalib_will = False
    hand(0)(w)
    if schluss == "halten":
        if w.ist(MODUS) != "Automatik":
            modus("Automatik")(w)
        if not w.an(HMARK):
            halten_an(w)
        w.setze(HOLD, "on")
    else:
        halten_aus(w)
        if w.ist(MODUS) != ("Laden aus Netz" if schluss == "laden" else "Automatik"):
            modus("Laden aus Netz" if schluss == "laden" else "Automatik")(w)
    for _ in range(n - ruhig):
        w.schritt()
    w.stufen = (1, 2)
    gut = {"halten": w.echt == BLOCK and w.an(HMARK), "laden": w.echt == LADEN}.get(schluss, w.echt == AUTO or w.besitzer == "hand" or w.besitzer in w.verloren)  # B-251: Die anderen können ihren Merker beim Absturz verlieren, ihre Einstellung bleibt dann stehen
    if w.absturz and w.besitzer not in ("wir", "") and not any(t >= w.absturz[0][1] for t, _, _ in w.befehle):
        gut = True  # nach dem Absturz haben nur noch die anderen etwas gestellt
    gut = gut and '"an"' not in w.ist(MERKER)
    if not aktiv and not any(m.startswith('{"s":"an"') for _, m in w.merker):
        gut = gut and not w.befehle
    return w, gut, schluss


if not SUCHE or SUCHE in "zufall":
    beginn, tat = time.time(), dict(sperren=0, begrenzen=0, loesen=0, uebernahme=0, spaet=0)
    zahl, ab = int(os.environ.get("ZUFALL", 320)), int(os.environ.get("ZUFALL_AB", 0))
    for nr in range(ab, ab + zahl):
        w, gut, schluss = zufall(nr)
        schlecht = w.regeln()
        zeige(gut and not schlecht and not w.fehler, f"Zufall {nr} (Ende: {schluss})", w, str(schlecht[:2]) if schlecht else "")
        b = w.b()
        tat["sperren"] += B1 in b
        tat["begrenzen"] += L1 in b
        tat["loesen"] += A1 in b
        tat["uebernahme"] += any(x[2] not in ("wir", "") for x in w.verlauf)
        tat["spaet"] += any(a[2] not in ("wir", "") and b_[2] == "wir" and b_[1] != AUTO for a, b_ in zip(w.verlauf, w.verlauf[1:]))
    if zahl >= 300:
        zeige(tat["sperren"] > 150 and tat["begrenzen"] > 80 and tat["loesen"] > 100 and tat["uebernahme"] > 80 and tat["spaet"] > 5, "Zufall: genug Abläufe mit Wirkung", mehr=str(tat))
    if V:
        print(f"       Zufall: {time.time() - beginn:.0f} s, {tat}")

if TEXTE:
    print("\nLogbuch-Texte (je Muster ein Beispiel aus den Abläufen):")
    for m in sorted(LOGS.values(), key=lambda m: (art(m), m)):
        print(f"  [{art(m) or '–':5}] {m}")
print(f"\n{sum(R)}/{len(R)} Abläufe ok" if all(R) else f"\nnicht bestanden: {'; '.join(FEHL[:12])}\n{sum(R)}/{len(R)} Abläufe ok")
sys.exit(0 if R and all(R) else 1)
