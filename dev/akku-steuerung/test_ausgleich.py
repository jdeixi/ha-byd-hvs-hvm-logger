"""Ablauf-Test für blueprints/automation/fronius_akku_ausgleich.yaml („Ausgleichs-Halten“, ohne Home Assistant).

Läuft zusammen mit dem echten Blueprint Laden & Halten des Pakets, der Akku-Steuerung (vereinfacht) und einem
Wechselrichter, den das Schreiben der Reserve 70 s lang stört – der Kern kommt aus test_laden_halten.py.
Zellen nachgebildet (keine echten Werte): „hinkend“ – beim Laden eng beisammen, unter 74,5 % weit auseinander (40 mV),
im Fenster gleicht das BMS 5 mV je Stunde aus; „gesund“ – immer 8 mV.

Geprüft wird auch, dass die Automation nur ihre festen Helfer schreibt: nie die Notstromreserve, nie den Akku-Modus –
und dass ihr Merker nie länger als 255 Zeichen wird (Höchstlänge des Helfers).

Aufruf (im Repository): python3 dev/akku-steuerung/test_ausgleich.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Englischer Blueprint: AG=<datei> python3 dev/akku-steuerung/test_ausgleich.py
Schneller in Teilen nebeneinander: TEIL=1/4 … TEIL=4/4 (jeder vierte Ablauf)
Nur die Abläufe zu kurzen Sensor-Ausfällen (B-238, 1.79.0): Suchwort „Ausfall bei der Prüfung“; dazu AG_ALT=<Blueprint davor> – dann laufen
beide Fassungen ohne Ausfall gegeneinander und müssen dasselbe tun
"""
import functools
import json
import os
import random
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HIER, "test_laden_halten.py"), encoding="utf-8") as f:
    kern, marke, _ = f.read().partition("\nT0 = datetime(")  # nur die Nachbildung, nicht die Szenarien
assert marke, "test_laden_halten.py ist anders aufgebaut als erwartet"
__file__ = os.path.join(HIER, "test_laden_halten.py")
exec(compile(kern, __file__, "exec"))

AG = yaml.load(open(os.environ.get("AG") or os.path.join(HIER, "../../blueprints/automation/fronius_akku_ausgleich.yaml"), encoding="utf-8"), Loader=L)
STUFE, MEMO = "input_select.akku_ausgleich", "input_text.akku_ausgleich_merker"
UMIN, UMAX, SPREAD = "sensor.akku_tiefste_zellspannung", "sensor.akku_hochste_zellspannung", "sensor.akku_zellen_spreizung"
KAL, NOT = "input_boolean.kal", "binary_sensor.notstrom"
FULL, FLAST, FDAYS = "input_select.akku_vollladen", "input_datetime.akku_zuletzt_voll", "input_number.akku_vollladen_tage"
FWERTE, FSKIP = "input_text.akku_vollladen_werte", "input_datetime.akku_vollladen_aussetzen"
FEIN = "input_text.akku_ausgleich_werte"  # Feineinstellungen der Karte: f = Fenster, a = Ziel selbst suchen
LERN, KALZEIT = "input_text.akku_ausgleich_gelernt", "sensor.kalibriert"
EIN = dict(cell_min_entity=UMIN, cell_max_entity=UMAX, spread_entity=SPREAD, soc_entity=SOC, backup_entities=[NOT],
           grid_status_entities=[], stage_entity=STUFE, memo_entity=MEMO, values_entity=FEIN, learn_entity=LERN, cal_last_entity=KALZEIT, hold_entity=HOLD, until_entity=BIS,
           before_entity=VORHER, target_entity=ZIEL, mode_entity=MODUS, block_marker_entity=MARKER, cal_active_entity=KAL,
           reserve_entity=RES, full_stage_entity=FULL, full_last_entity=FLAST, full_days_entity=FDAYS,
           full_values_entity=FWERTE, full_check_time="01:00:00", full_skip_entity=FSKIP)
EIN = {**vorgaben(AG["blueprint"]["input"]), **EIN}  # eigene Vorgaben, nicht in VORG (gleiche Namen wie bei Laden & Halten)
OHNE = {k: v for k, v in AG.items() if k != "blueprint"}
BLUE2 = resolve(OHNE, EIN)
START = [t["at"] for t in BLUE2["triggers"] if t["id"] == "start"][0]
ERLAUBT = {("input_text.set_value", MEMO), ("input_text.set_value", LERN), ("input_number.set_value", ZIEL), ("input_datetime.set_datetime", BIS),
           ("input_boolean.turn_on", HOLD), ("input_boolean.turn_off", HOLD), ("input_select.select_option", STUFE),
           ("logbook.log", None)}

env.filters["to_json"] = lambda v: json.dumps(v, separators=(",", ":"))
env.filters["from_json"] = json.loads
env.filters["regex_search"] = lambda v, pat: re.search(pat, str(v)) is not None
env.filters["timestamp_custom"] = lambda ts, fmt="%Y-%m-%d %H:%M:%S", local=True: datetime.fromtimestamp(float(ts), timezone.utc).strftime(fmt)
env.filters["states"] = lambda e: SIM.st.get(e, "unknown")
env.tests["match"] = lambda v, pat: re.match(pat, str(v)) is not None
env.from_string = functools.lru_cache(None)(env.from_string)


class Zellen:
    """hinkend: unter 74,5 % 40 mV, im Fenster 5 mV/h weniger (ab dem ersten Mal ≤ 72,5 % von über 75 % kommend); gesund: 8 mV."""
    def __init__(self, art="hinkend", tief=3.24, aus_mv=5.0, extra=None):
        self.art, self.tief, self.aus_mv, self.extra, self.seit, self.oben = art, tief, aus_mv, extra, None, False

    def __call__(self, s):
        if self.extra:
            x = self.extra(s)
            if x is not None:
                return x
        if self.art == "gesund":
            return 3.28, 3.288, 8
        self.oben = self.oben or s.soc > 75
        if self.oben and s.soc <= 72.5 and self.seit is None:
            self.seit = s.now
        if s.st.get(MODUS) == "Laden aus Netz" or s.soc > 74.5:
            mv = 10.0
            umin = 3.30 if s.soc > 60 else 3.25
        else:
            ab = 0 if self.seit is None else (s.now - self.seit).total_seconds() / 3600 * self.aus_mv
            mv, umin = max(10.0, 40.0 - ab), self.tief
        return umin, umin + mv / 1000, mv


def module(s, unter=lambda soc: max(3.0, (73.6 - soc) * 8), n=5, schwach=1, tuerme=1):
    """Modul-Sensoren: je 32 Zellen. Das schwache Modul (im letzten Turm) liegt beim Entladen `unter(Ladestand)` mV unter den anderen –
    Vorgabe: ab 71,7 % 15 mV; beim Laden liegen alle beisammen."""
    d = 3.0 if s.st.get(MODUS) == "Laden aus Netz" else unter(s.soc)
    return {(t, m): [3290 - (d if (t, m) == (tuerme, schwach) else 0) + (z % 3 - 1) for z in range(32)]
            for t in range(1, tuerme + 1) for m in range(1, n + 1)}


class S(Sim):
    entladen_endet = True

    def __init__(self, t0, ag_aus=(), last=400, stufe="Aktiv", full="Aktiv", voll_vor=3 * 86400, aus=(), memo="", zellen=None, kal="off",
                 notstrom="off", skip=None, ohne_lh=False, fein="", eingaben=None, wechsel=None, mod=None, alter=None, abfrage=0, pv=(), in_kw=False, ohne_leistung=False, zuck=None, alles=False, still=None, ganz=None, steht=None, lern="", kal_ts=None, soc_weg=(), **kw):
        self.spur_memo = ""  # alle Stände des Merkers
        self.LAST = last  # Hauslast in W
        self.ag_aus = ag_aus  # Zeiträume, in denen nur die Automation Ausgleichs-Halten ausgeschaltet ist
        self.soc_weg = soc_weg  # Zeiträume, in denen der Ladestand nicht lesbar ist
        self.mod, self.alter = mod, alter or (lambda s: 30)  # Modul-Sensoren (Funktion → {(Turm, Modul): cell_voltages}), Alter der Meldung in s
        self.abfrage, self.probe = abfrage, (None, None)  # abfrage: byd_hvs liest nur alle so viele Sekunden (Werte bleiben dazwischen stehen)
        self.pv, self.in_kw, self.ohne_leistung = pv, in_kw, ohne_leistung  # pv: (von, bis, W) – die Sonne lädt; in_kw: Leistungs-Sensor in kW
        self.ganz, self.steht, self.soc_da = ganz, steht, (None, t0)  # ganz: Ladestand in ganzen Prozent (Funktion von Ladestand und Zeit); steht: (ab, bis, meldet) – die Anzeige bleibt stehen
        self.steht_wert = None
        self.still = still  # (Zeit, Turm oder 0 = alle): ab dann melden die Module nur noch dieselben Werte (last_updated bleibt stehen)
        self.zuck, self.alles, self.tt, self.fest_bis = zuck, alles, 100, None  # zuck: angezeigte Leistung statt der echten; alles: abfrage gilt auch für Ladestand und Leistung; tt: tiefster Ladestand seit oben
        self.kal_ts = kal_ts
        self.blue = resolve(OHNE, {**EIN, **eingaben}) if eingaben else BLUE2  # eingaben: in der Automation anders eingestellt
        self.wechsel = wechsel and (wechsel[0], resolve(OHNE, {**EIN, **wechsel[1]}))  # ab dann andere Eingaben (Automation im Durchgang geändert)
        self.ohne_lh = ohne_lh  # die Automation „Laden & Halten“ fehlt: niemand lädt, hält oder beendet
        self.log, self.q2, self.cur2, self.aus, self.prev, self.spur = [], [], None, aus, None, {}
        self.zahl = 0
        self.wer, self.fremd, self.e4, self.lang, self.tief_fenster = None, [], [], 0, 999.0
        self.zellen = zellen or Zellen()
        super().__init__(t0, **kw)
        for e, v in {STUFE: stufe, MEMO: memo, FULL: full, FDAYS: "14.0", FWERTE: "", FEIN: fein, LERN: lern, KAL: kal, NOT: notstrom}.items():
            self.set(e, v, None, init=True)
        self.st[KALZEIT] = "unknown" if self.kal_ts is None else (t0 + timedelta(seconds=self.kal_ts)).isoformat()
        self.set_dt(FLAST, t0 - timedelta(seconds=voll_vor), init=True)
        self.set_dt(FSKIP, t0 + timedelta(seconds=skip) if skip is not None else t0 - timedelta(days=30), init=True)
        self.zellen_setzen()

    def zellen_setzen(self):
        umin, umax, mv = self.zellen(self)
        neustart = any(self.now == b for _, b in self.aus)  # Neustart von HA: last_changed beginnt neu
        for e, v in ((UMIN, umin), (UMAX, umax), (SPREAD, mv)):
            if v is None:  # die Entität gibt es nicht
                self.st.pop(e, None)
                self.changed.pop(e, None)
                continue
            neu = v if isinstance(v, str) else f"{v:.3f}" if e != SPREAD else f"{v:.0f}"
            if self.st.get(e) != neu or neustart:
                self.st[e], self.changed[e] = neu, self.now

    def g(self, extra=None):
        def heute(s):
            x = [int(i) for i in str(s).split(":")] + [0]
            return self.now.replace(hour=x[0], minute=x[1], second=x[2], microsecond=0)

        def zeit(d, sonst="__x"):  # wie Home Assistant: Datum oder Text mit Datum, sonst der Ersatzwert
            try:
                return (datetime.fromisoformat(d) if isinstance(d, str) else d).timestamp()
            except (TypeError, ValueError, AttributeError):
                if sonst == "__x":
                    raise
                return sonst

        def aufklappen(e):
            if isinstance(e, list):
                return [x for y in e for x in aufklappen(y)]
            if "_tower_" in e:
                t, m = re.fullmatch(r"sensor\.byd_tower_(\d+)_module_(\d+)", e).groups()
                gemeldet = self.now - timedelta(seconds=self.alter(self))
                if self.abfrage:
                    gemeldet = T0 + timedelta(seconds=(self.now - T0).total_seconds() // self.abfrage * self.abfrage)
                    if self.probe[0] != gemeldet:
                        self.probe = (gemeldet, self.mod(self))
                w = (self.probe[1] if self.abfrage else self.mod(self) if self.mod else {}) or {}
                if (int(t), int(m)) not in w:
                    return []
                cv = w[int(t), int(m)]
                return [St(state="unavailable" if cv is None else "3.29", attributes={} if cv is None else {"cell_voltages": cv},
                           last_reported=gemeldet, last_updated=gemeldet if not self.still or self.still[1] not in (0, int(t)) else min(gemeldet, self.still[0]))]
            if e == SOC:
                still = self.steht and self.steht[0] <= self.now < self.steht[1] and not self.steht[2]
                return [St(last_changed=self.soc_da[1], last_reported=self.steht[0] if still else self.now - timedelta(seconds=30))]
            return [St(state=self.st[e], last_changed=self.changed[e])] if e in self.changed else []

        return super().g({"today_at": heute, "as_timestamp": zeit, "dict": dict, "expand": aufklappen, **(extra or {})})

    def update_soc(self):
        vor = self.st.get(SOC)
        super().update_soc()
        if self.ganz:
            self.st[SOC] = str(self.ganz(self.soc, self.now))
        if self.steht and self.steht[0] <= self.now < self.steht[1]:
            self.steht_wert = self.steht_wert or vor
            self.st[SOC] = self.steht_wert
        if any(a <= self.now < b for a, b in self.soc_weg):
            self.st[SOC] = "unavailable"

    def check_triggers(self, prev):
        self.prev = self.prev or prev
        if self.now.second % 5 == 0:
            super().check_triggers(self.prev)
            self.prev = None

    def fire(self, trig):  # Auslöser von Laden & Halten
        if not self.ohne_lh:
            super().fire(trig)

    def wechselrichter(self):
        vor = self.soc
        super().wechselrichter()
        for a, b, w in self.pv:
            if a <= self.now < b and self.st[STM] == "auto":
                self.soc = min(100, vor + w / 3600 / 128)
                self.st[POWER] = str(-w)
                self.update_soc()
        self.tt = 100 if self.soc >= 79.4 else min(self.tt, self.soc)  # 79,4: Zeigt der Sensor gerundet 80, endet das Laden schon bei echten 79,5 %
        if self.zuck and self.zuck(self) is not None:
            self.st[POWER] = str(self.zuck(self))
        if self.alles:
            k = (self.now - T0).total_seconds() // self.abfrage
            if self.fest_bis is None or self.fest_bis[0] != k:
                self.fest_bis = (k, self.st[POWER], self.st[SOC])
            self.st[POWER], self.st[SOC] = self.fest_bis[1:]
        if self.st[SOC] != self.soc_da[0] or any(self.now == b for _, b in self.aus):  # Neustart von HA: last_changed beginnt neu
            self.soc_da = (self.st[SOC], self.now)
        if self.in_kw:
            self.attrs[POWER] = {"unit_of_measurement": "kW"}
            self.st[POWER] = str(float(self.st[POWER]) / 1000)
        if self.ohne_leistung:
            self.st[POWER] = "unavailable"
        self.zellen_setzen()
        if '"s":"fenster"' in self.st.get(MEMO, ""):
            self.tief_fenster = min(self.tief_fenster, self.soc)

    def action(self, step, ctx):
        a = step["action"]
        if self.wer == "e4":
            ent = self.render((step.get("target") or {}).get("entity_id"), ctx)
            if (a, ent) not in ERLAUBT and a != "homeassistant.save_persistent_states":  # B-251: sichert nur
                self.fremd.append((self.now, a, ent))
            self.e4.append((self.now, a, ent))
        if a in ("logbook.log", "input_text.set_value", "input_select.select_option"):
            data = {k: self.render(v, ctx) for k, v in step["data"].items()}
            if a == "logbook.log":
                self.log.append((self.now, " ".join(str(data["message"]).split())))
                return
            if a == "input_select.select_option":
                self.set(step["target"]["entity_id"], data["option"], None, parent="ag")
                return
            wert = data["value"] if isinstance(data["value"], str) else json.dumps(data["value"], separators=(",", ":"))
            self.lang = max(self.lang, len(wert))
            assert len(wert) <= 255, "Merker zu lang"
            self.spur_memo += wert.replace(" ", "") + "\n"
            self.set(step["target"]["entity_id"], wert, None, parent="ag")
            return
        super().action(step, ctx)

    def ausloesen(self, trig):
        if any(a <= self.now < b for a, b in self.ag_aus):
            return
        if self.wechsel and self.now >= self.wechsel[0]:
            self.blue, self.wechsel = self.wechsel[1], None
        ctx = self.g({"trigger": trig})
        for k, v in self.blue["variables"].items():
            ctx[k] = self.render(v, ctx)
        if all(self.cond(c, ctx) for c in self.blue.get("conditions") or []):
            self.q2.append(ctx)
            self.zahl += 1

    def step(self):
        super().step()
        offline = any(a <= self.now < b for a, b in self.aus)
        if self.now.second == 0 and not offline:
            if self.now.strftime("%H:%M:%S") == START:
                self.ausloesen({"id": "start"})
            self.ausloesen({"id": "takt"})
        if offline:
            self.q2, self.cur2 = [], None
            return
        while self.cur2 is not None or self.q2:
            if self.cur2 is None:
                self.cur2 = self.seq2(self.blue["actions"], self.q2.pop(0))
            try:
                next(self.cur2)
                return
            except (StopIteration, Stop):
                self.cur2 = None
            except Exception as e:
                self.errors.append((self.now, f"Ausgleich: {type(e).__name__}: {e}"))
                self.cur2 = None

    def seq2(self, seq, ctx):
        for step in seq:
            if "condition" in step:
                if not self.cond(step, ctx):
                    raise Stop()
            else:
                self.wer = "e4"
                try:
                    yield from self.seq([step], ctx)
                finally:
                    self.wer = None


T0 = datetime(2026, 12, 5, 16, 0, tzinfo=timezone.utc)
U = "nutzer"
R, LANG = [], []


def h(x, m=0, s=0):
    return T0 + timedelta(hours=x, minutes=m, seconds=s)


TEIL, NR = [int(x) for x in os.environ.get("TEIL", "1/1").split("/")], []


def lauf(name, check, stunden=22, merken=(), soc=40, **kw):
    if len(sys.argv) > 1 and sys.argv[-1] != "-v" and sys.argv[-1].lower() not in name.lower():
        return
    NR.append(name)
    if len(NR) % TEIL[1] != TEIL[0] % TEIL[1]:
        return
    s = S(T0, soc=soc, **{"ziel": 50, **kw})
    for _ in range(int(stunden * 3600)):
        s.step()
        if s.now in merken:
            s.spur[f"{(s.now - T0).total_seconds() / 3600:g}"] = (s.st[HOLD], s.st[RES], round(s.soc, 1), float(s.st[ZIEL]), s.st[MODUS])
    try:
        ok = bool(check(s)) and not s.errors and not s.fremd
    except Exception as e:  # noqa: BLE001
        ok, s.errors = False, s.errors + [(s.now, f"Prüfung: {type(e).__name__}: {e}")]
    R.append(ok)
    LANG.append(s.lang)
    print(f"{'ok ' if ok else 'FEHLER'} {name}: " + (" | ".join(f"{(t - T0).total_seconds() / 3600:.2f} h {m if os.environ.get('VOLL') else m[:90]}" for t, m in s.log) or "kein Eintrag"))
    if not ok or "-v" in sys.argv:
        print("   Spur:", s.spur, "Merker:", s.st[MEMO], "(längster", s.lang, "Zeichen) Fehler:", s.errors[:2], "fremd:", s.fremd[:3])
        print("   Ende:", {k: s.st[k] for k in (HOLD, MODUS, STM, RES, VORHER, ZIEL, STUFE)}, f"SOC {s.soc:.1f}, Spitze {s.peak:.1f}")
        print("   Laden & Halten:", [(f"{(t - T0).total_seconds() / 3600:.2f}", a, (m or "")[:70]) for t, a, m in s.notes][-8:])


EN = os.path.basename(os.environ.get("AG") or "").endswith("_en.yaml")
# Logbuch-Muster: deutsch, für den englischen Blueprint übersetzt
EN_MUSTER = {
    "startet": "starts", "hält oben": "holds at the top", "im Fenster": "in the window", "Fenster passt": "window fits",
    "endet: ausgeglichen": "ends: balanced", "beendet": "ended", "endet: Fenster verfehlt": "ends: window missed",
    "würde starten": "would start", "würde": "would", "setzt heute aus: Ladestand": "skips today: state of charge",
    "setzt heute aus: Vollladen": "skips today: full charge", "setzt heute aus: die Kalibrierhilfe": "skips today: the calibration aid",
    "setzt heute aus: Laden & Halten hält über die Entladesperre": "skips today: charge & hold holds via the discharge block",
    "setzt heute aus: Laden & Halten lädt nicht": "skips today: charge & hold does not charge",
    "setzt heute aus: Laden & Halten": "skips today: charge & hold",
    "bricht ab: eine Zelle über 3.65": "aborts: a cell above 3.65",
    "bricht ab: tiefste Zelle im Halten unter 3.20": "aborts: lowest cell below 3.20 V while holding",
    "bricht ab: Laden & Halten hält über die Entladesperre": "aborts: charge & hold holds via the discharge block",
    "bricht ab: Stromausfall": "aborts: power outage", "bricht ab: Akku-Modus": "aborts: battery mode",
    "bricht ab": "aborts", "hält sich heraus: Ziel": "stays out: target", "hält sich heraus: „Halten bis“": "stays out: “Hold until”",
    "endet: Stufe": "ends: stage", "bricht ab: nach 6 Stunden": "aborts: after 6 hours",
    "Laden & Halten hat 10 min": "charge & hold has not ended 10 min",
    "Fenster gefunden": "window found", "endet: kein Fenster gefunden": "ends: no window found", "Lädt aus dem Netz": "Lädt aus dem Netz",
    "Zellwerte der Module seit 15 min": "cell values of the modules unreadable for 15 min", "Suche ausgeschaltet": "search switched off",
    "würde hier anhalten": "would stop here", "hätte bis 65 %": "would have found no window", "würde hier": "would stop", "hätte bis": "would have found",
    "hätte nicht suchen können": "would not have been able to search",
}


def tx(muster):
    return EN_MUSTER[muster] if EN else muster


def wann(s, muster):
    return [t for t, m in s.log if re.match(tx(muster), m)]


def wann_text(s, muster):
    return " ".join(m for _, m in s.log if re.match(tx(muster), m))


def schreibt(s):
    return [(a, e) for _, a, e in s.e4 if a != "logbook.log"]


def ruhe(s, ziel=50.0, res="5"):
    return s.st[HOLD] == "off" and s.st[RES] == res and float(s.st[ZIEL]) == ziel and s.st[STM] == "auto"


def zurueck(s):  # ein Durchgang ist vorbei: Ziel wie vorher, Stufe „Nur beobachten“, Merker „fertig“
    return ruhe(s) and s.st[STUFE] == "Nur beobachten" and json.loads(s.st[MEMO]).get("s") == "fertig" and len(wann(s, "beendet")) == 1


print("Blueprint:", os.path.basename(os.environ.get("AG") or "fronius_akku_ausgleich.yaml"))
M = (h(3), h(6), h(9))
lauf("hinkend: lädt bis 80, senkt auf 70, gleicht aus, beendet, Ziel und Stufe zurück",
     lambda s: wann(s, "startet") == [h(1)] and wann(s, "hält oben") and wann(s, "im Fenster") and wann(s, "Fenster passt")
     and wann(s, "endet: ausgeglichen") and s.spur["3"][0] == "on" and s.spur["6"][1] == "70" and 69.4 < s.tief_fenster < 70.6
     and s.peak < 81 and zurueck(s), merken=M)
# B-283: Der Merker des Vollladens ist beschädigt (von Hand oder von einer fremden Automation geändert): läuft wie mit leerem Merker
lauf("Merker des Vollladens beschädigt: gleicht aus und beendet wie sonst",
     lambda s: wann(s, "startet") == [h(1)] and wann(s, "Fenster passt") and wann(s, "endet: ausgeglichen") and zurueck(s),
     user_events=[(h(0, 1), "input_text.akku_vollladen_merker", '{"z": 80.0, "p"', U)])
lauf("gesund: Fenster verfehlt, endet 20 min nach dem Fenster", lambda s: wann(s, "endet: Fenster verfehlt") and zurueck(s)
     and wann(s, "endet: Fenster verfehlt")[0] - wann(s, "im Fenster")[0] <= timedelta(minutes=21), zellen=Zellen("gesund"))
lauf("nur beobachten: ein Eintrag „würde starten“, nur der eigene Merker",
     lambda s: len(s.log) == 1 and re.search(tx("würde starten"), s.log[0][1]) and {e for _, e in schreibt(s)} == {MEMO} and ruhe(s),
     stufe="Nur beobachten", stunden=4)
lauf("Aus: schreibt gar nichts", lambda s: not s.log and not s.e4 and ruhe(s), stufe="Aus", stunden=4)
lauf("Aus mit altem Merker: nur den eigenen Merker leeren", lambda s: not s.log and schreibt(s) == [("input_text.set_value", MEMO)]
     and s.st[MEMO] == "", stufe="Aus", memo=json.dumps({"s": "fertig", "t": 1}), stunden=1)
lauf("Ladestand 50 %: setzt aus", lambda s: wann(s, "setzt heute aus: Ladestand") and not wann(s, "startet") and ruhe(s), soc=50, reserve=5, stunden=4)
lauf("Vollladen fällig: setzt aus", lambda s: wann(s, "setzt heute aus: Vollladen") and not wann(s, "startet"), voll_vor=14 * 86400 - 3 * 3600, stunden=3)
lauf("Kalibrierhilfe greift ein: setzt aus", lambda s: wann(s, "setzt heute aus: die Kalibrierhilfe") and not wann(s, "startet"), kal="on", stunden=3)
lauf("Laden & Halten läuft schon: setzt aus, ändert nichts", lambda s: wann(s, "setzt heute aus: Laden & Halten") and float(s.st[ZIEL]) == 60,
     user_events=[(h(0, 30), ZIEL, "60.0", U), (h(0, 31), BIS, h(30), U), (h(0, 32), HOLD, "on", U)], stunden=3)
lauf("Zelle über 3,65 V beim Laden: bricht ab, Ziel zurück", lambda s: wann(s, "bricht ab: eine Zelle über 3.65") and zurueck(s),
     zellen=Zellen(extra=lambda s: (3.30, 3.66, 360) if h(2) <= s.now < h(2, 3) else None), stunden=5)
lauf("Fenster: tiefste Zelle unter 3,20 V: bricht ab", lambda s: wann(s, "bricht ab: tiefste Zelle im Halten unter 3.20") and zurueck(s),
     zellen=Zellen(extra=lambda s: (3.19, 3.22, 30) if s.now >= h(7) else None), stunden=9)
lauf("Entladesperre-Merker geht an: bricht ab", lambda s: wann(s, "bricht ab: Laden & Halten hält über die Entladesperre") and len(wann(s, "beendet")) == 1,
     user_events=[(h(4), MARKER, "on", None)], stunden=6)
lauf("Stromausfall im Fenster: bricht ab", lambda s: wann(s, "bricht ab: Stromausfall") and len(wann(s, "beendet")) == 1,
     user_events=[(h(7), NOT, "on", None)], stunden=9)
lauf("Akku-Modus „Entladen“ von Hand im Fenster: bricht ab", lambda s: wann(s, "bricht ab: Akku-Modus") and len(wann(s, "beendet")) == 1,
     user_events=[(h(7), MODUS, "Entladen", U)], stunden=9)
lauf("Ziel von Hand geändert: hält sich heraus, stellt nichts zurück",
     lambda s: wann(s, "hält sich heraus: Ziel") and float(s.st[ZIEL]) == 60 and s.st[HOLD] == "on" and not wann(s, "beendet")
     and s.st[STUFE] == "Aktiv", user_events=[(h(6, 30), ZIEL, "60.0", U)], stunden=9)
lauf("„Halten bis“ von Hand verlängert: hält sich heraus", lambda s: wann(s, "hält sich heraus: „Halten bis“") and s.st[HOLD] == "on",
     user_events=[(h(5), BIS, h(40), U)], stunden=24)
lauf("Laden & Halten von Hand aus: beendet, Ziel zurück", lambda s: zurueck(s) and wann(s, "beendet")[0] < h(3),
     user_events=[(h(2), HOLD, "off", U)], stunden=4)
lauf("Stufe auf Aus im Halten: endet, Ziel zurück, Merker leer",
     lambda s: wann(s, "endet: Stufe") and ruhe(s) and s.st[STUFE] == "Aus" and s.st[MEMO] == "", user_events=[(h(6), STUFE, "Aus", U)], stunden=8)
lauf("Home Assistant 1 h aus im Fenster: macht weiter", lambda s: wann(s, "endet: ausgeglichen") and zurueck(s), aus=[(h(7), h(8))])
lauf("oben nie erreicht (Wechselrichter lädt nicht): bricht nach 6 h ab", lambda s: wann(s, "bricht ab: nach 6 Stunden") and zurueck(s),
     modbus_tot=[(h(1), h(12))], stunden=9)
lauf("Endzeit vor dem Ausgleich: Laden & Halten endet, Ziel zurück", lambda s: not wann(s, "endet: ausgeglichen") and zurueck(s)
     and s.spur["20"][0] == "off", zellen=Zellen(aus_mv=1.0), merken=(h(20),), stunden=21)
lauf("zwei Tage: nur ein Durchgang, danach nur beobachtet", lambda s: len(wann(s, "startet")) == 1 and wann(s, "würde")
     and wann(s, "würde")[0] > h(24), stunden=26)
lauf("Karte: Halten über Entladesperre eingestellt: setzt aus, schaltet nichts",
     lambda s: wann(s, "setzt heute aus: Laden & Halten hält über die Entladesperre") and not wann(s, "startet")
     and {e for _, e in schreibt(s)} == {MEMO}, werte='{"s": 1}', stunden=3)
lauf("Karte: nicht aus dem Netz laden eingestellt: setzt aus", lambda s: wann(s, "setzt heute aus: Laden & Halten lädt nicht")
     and not wann(s, "startet") and {e for _, e in schreibt(s)} == {MEMO}, werte='{"n": 0}', stunden=3)
lauf("Karte: Notstromreserve und Netzladen eingestellt: startet", lambda s: wann(s, "startet") == [h(1)], werte='{"s": 0, "n": 1}', stunden=2)
lauf("Automation „Laden & Halten“ fehlt: bricht nach 6 h ab, schaltet 10 min danach selbst aus, Ziel zurück",
     lambda s: wann(s, "bricht ab: nach 6 Stunden") and wann(s, "Laden & Halten hat 10 min")
     and wann(s, "Laden & Halten hat 10 min")[0] - wann(s, "bricht ab")[0] <= timedelta(minutes=11)
     and s.st[HOLD] == "off" and float(s.st[ZIEL]) == 50 and s.st[STUFE] == "Nur beobachten" and len(wann(s, "beendet")) == 1,
     ohne_lh=True, stunden=9)
# 1.61.3: Genau am Ende des Haltens (12:00) beginnt das Vollladen: Es merkt sich das Ziel von hier (70), lädt auf 100 % und stellt 70
# danach wieder ein. Erst dann kommen das alte Ziel und die Stufe zurück.
VOLL = [(h(20, 0, 2), ZIEL, "100", None), (h(20, 0, 3), MODUS, "Laden aus Netz", None), (h(20, 40), MODUS, "Automatik", None), (h(20, 40, 1), ZIEL, "70", None)]
lauf("Vollladen beginnt am Ende des Haltens: danach Ziel und Stufe zurück", lambda s: s.spur["19.5"][0] == "on" and s.spur["20.5"][:1] == ("off",)
     and s.spur["20.5"][3:] == (100, "Laden aus Netz") and wann(s, "beendet") == [h(20, 41)] and zurueck(s),
     zellen=Zellen(aus_mv=1.0), full="Aus", merken=(h(19, 30), h(20, 30)), user_events=VOLL, stunden=21)
lauf("von Hand aus, gleich danach von Hand „Laden aus Netz“: lädt bis zum Ziel, erst dann zurück",
     lambda s: s.spur["2.25"][0] == "off" and s.spur["2.25"][3:] == (80, "Laden aus Netz") and s.peak > 79 and zurueck(s),
     merken=(h(2, 15),), user_events=[(h(2), HOLD, "off", U), (h(2, 0, 20), MODUS, "Laden aus Netz", U)], stunden=5)
# 1.61.5: „Entladen“ von Hand bricht den Durchgang ab und läuft bis zum Ziel des Haltens (70). Erst danach kommen das alte Ziel (80) und
# die Stufe zurück – vorher endete das Entladen nach einer Minute, weil 80 über dem Ladestand liegt.
lauf("„Entladen“ von Hand beim Senken: entlädt bis 70, erst dann Ziel und Stufe zurück",
     lambda s: wann(s, "bricht ab: Akku-Modus") == [h(4, 1)] and s.spur["4.2"][0] == "off" and 71 < s.spur["4.2"][2] < 76 and s.spur["4.2"][3:] == (70, "Entladen")
     and 69.5 < s.spur["4.5"][2] < 70.1 and len(wann(s, "beendet")) == 1 and wann(s, "beendet")[0] > h(4, 15) and ruhe(s, 80) and s.st[STUFE] == "Nur beobachten",
     ziel=80, merken=(h(4, 12), h(4, 30)), user_events=[(h(4, 0, 20), MODUS, "Entladen", U)], stunden=6)
lauf("ebenso, Ziel beim Entladen selbst auf 60 geändert: räumt gleich auf, entlädt bis 60",
     lambda s: len(wann(s, "beendet")) == 1 and wann(s, "beendet")[0] < h(4, 8) and s.spur["4.2"][3:] == (60, "Entladen") and s.st[STUFE] == "Nur beobachten"
     and ruhe(s, 60) and s.soc < 60.1, ziel=80, merken=(h(4, 12),), user_events=[(h(4, 0, 20), MODUS, "Entladen", U), (h(4, 3, 20), ZIEL, "60.0", U)], stunden=6)
# 1.76.0: Fenster in ganzen Prozent (Vorgabe 70), in der Karte einstellbar (f); „hält oben … Ziel x %“ sagt, was gilt
def fenster(x, hoch=False):  # hoch: über der Stufe der Modellzellen (74,5 %) – dort endet der Durchgang zu Recht mit „Fenster verfehlt“
    return lambda s: re.search(rf"(Ziel|target) {x} %", s.log[1][1]) and wann(s, "im Fenster") and abs(s.tief_fenster - x) < 0.7 \
        and (wann(s, "endet: Fenster verfehlt") if hoch else s.spur["6"][1] == str(x))


lauf("Karte: Fenster 74 %: senkt auf 74", fenster(74), fein='{"f": 74}', merken=M, stunden=9)
lauf("Karte: Fenster 71 % als Text: senkt auf 71", fenster(71), fein='{"f": "71"}', merken=M, stunden=9)
lauf("Karte: Fenster 90 %: mindestens 5 unter dem oberen Ziel", fenster(75, True), fein='{"f": 90}', merken=M, stunden=9)
lauf("Karte: Helfer nicht lesbar: Vorgabe 70", fenster(70), fein="kaputt {", merken=M, stunden=9)
lauf("Karte: Helfer fehlt: Vorgabe 70", fenster(70), eingaben={"values_entity": "input_text.gibt_es_nicht"}, merken=M, stunden=9)
lauf("in der Automation steht 72: senkt auf 72, nicht auf 70", fenster(72), eingaben={"window": 72}, merken=M, stunden=9)
lauf("… und die Karte geht vor", fenster(73), eingaben={"window": 72}, fein='{"f": 73}', merken=M, stunden=9)
lauf("Automation: oben 83, Fenster 79: krumme Werte, mindestens 5 darunter", lambda s: fenster(78, True)(s) and 82 < s.peak < 84,
     eingaben={"top": 83, "window": 79}, merken=M, stunden=9)
# Oberes Ziel beim Laden geändert (oder neuer Blueprint, der es nicht mehr auf 5 rundet): Es gilt, bis wohin dieser Durchgang lädt
lauf("oberes Ziel beim Laden von 75 auf 77: hält bei 75 oben und senkt", lambda s: wann(s, "hält oben") and "(75 %)" in s.log[1][1] and wann(s, "Fenster passt") and not wann(s, "bricht ab"),
     eingaben={"top": 75}, wechsel=(h(2), {"top": 77}), merken=M, stunden=9)
lauf("Karte vor dem Senken geändert: gilt noch in diesem Durchgang", fenster(74), user_events=[(h(2), FEIN, '{"f": 74}', U)], merken=M, stunden=9)
# Mitten im Senken höher gestellt: Ohne das gemerkte Ziel gälte das Fenster schon bei 75,5 % als erreicht
lauf("Karte beim Senken auf 75: dieser Durchgang bleibt bei 70", lambda s: fenster(70)(s) and re.search(r"\(70 %\)", s.log[2][1]) and s.log[2][0] > h(5, 15)
     and wann(s, "Fenster passt"), user_events=[(h(3, 30), FEIN, '{"f": 75}', U)], merken=M, stunden=9)
lauf("Karte beim Senken auf 60: kommt trotzdem ins Fenster", lambda s: fenster(70)(s) and wann(s, "Fenster passt"),
     user_events=[(h(3, 30), FEIN, '{"f": 60}', U)], merken=M, stunden=9)
lauf("Karte im Fenster geändert: hält weiter, kein „von Hand geändert“", lambda s: fenster(70)(s) and not wann(s, "hält sich heraus: Ziel")
     and s.st[RES] == "70" and s.st[HOLD] == "on", user_events=[(h(7), FEIN, '{"f": 60}', U)], merken=M, stunden=9)
# 1.77.0 (experimentell): Ziel selbst suchen. Modellmodul 1 liegt ab 71,7 % 15 mV unter den anderen → nach 3 min hält es bei 71 %
AN = '{"a": 1}'


def suche(s, ziel, *muster, geladen=1):  # gefunden, dort gehalten, nie aus dem Netz nachgeladen
    return all(wann(s, m) for m in muster) and s.spur["9"][:2] == ("on", str(ziel)) and s.spur["9"][3] == ziel and abs(s.tief_fenster - ziel) < 0.7 \
        and sum(1 for _, _, m in s.notes if m and re.match(tx("Lädt aus dem Netz"), m)) == geladen


def fest(s, ziel, grund="Zellwerte der Module seit 15 min"):  # Rückfall aufs feste Ziel
    return wann(s, grund) and wann(s, "im Fenster") and s.spur["9"][:2] == ("on", str(ziel)) and s.spur["9"][3] == ziel


NACHHOLEN = any(x in open(BP, encoding="utf-8").read() for x in ("nachzuholen: >-",))  # Laden & Halten ab 1.79.0
Q = dict(merken=(h(9),), stunden=9.5, zellen=Zellen(aus_mv=1.0))
G = lambda **k: json.dumps({"o": 80, **{a: v for i, z in enumerate(k["z"]) for a, v in (("abc"[i], z), ("abc"[i] + "t", int(T0.timestamp()) - k.get("vor", 86400) - i * 86400))}, **k.get("mehr", {})}, separators=(",", ":"))
lauf("Suche (Karte): hält bei 71, sobald Modul 1 3 min 15 mV tiefer liegt, merkt sich 71", lambda s: suche(s, 71, "Fenster gefunden", "im Fenster", "Fenster passt")
     and json.loads(s.st[LERN])["a"] == 71 and json.loads(s.st[LERN])["o"] == 80 and re.search(r"(Modul|module) 1 ", s.log[2][1]), fein=AN, mod=module, **Q)
lauf("Suche (Eingabe der Automation): dasselbe, ganzer Durchgang bis zum Ende", lambda s: wann(s, "Fenster gefunden") and wann(s, "endet: ausgeglichen") and zurueck(s),
     eingaben={"search": True}, mod=module)
lauf("Eingabe an, Schalter der Karte aus: festes Ziel 70", lambda s: fenster(70)(s) and not wann(s, "Fenster gefunden") and not s.st[LERN], eingaben={"search": True}, fein='{"a": 0}',
     mod=module, merken=M, stunden=9)
lauf("Suche: Abstand schon oben groß genug: zählt erst ab 79 %, hält höchstens bei 75", lambda s: suche(s, 75, "Fenster gefunden", "im Fenster", "Fenster passt") and wann(s, "Fenster gefunden")[0] >= h(3, 34), fein=AN,
     mod=lambda s: module(s, lambda x: 30), merken=(h(9),), stunden=9.5, zellen=Zellen(extra=lambda s: (3.26, 3.3, 40)))
lauf("Suche: nie ein Abstand: endet bei 65, Ziel und Stufe zurück", lambda s: wann(s, "endet: kein Fenster gefunden") and not wann(s, "im Fenster") and zurueck(s) and not s.st[LERN]
     and s.soc > 50, fein=AN, mod=lambda s: module(s, lambda x: 9), stunden=12)
lauf("Suche: Abstand erst bei 65,9: hält bei 65", lambda s: suche(s, 65, "Fenster gefunden", "im Fenster"), fein=AN, mod=lambda s: module(s, lambda x: 25 if x < 65.9 else 9),
     merken=(h(9),), stunden=9.5, zellen=Zellen(aus_mv=1.0))
lauf("Suche: nur 2 min Abstand, dann wieder weniger: sucht weiter, hält erst bei 71", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN,
     mod=lambda s: module(s, lambda x: 25 if 75.0 < x < 75.12 else max(3.0, (73.6 - x) * 8)), **Q)
lauf("Suche: kleinerer Abstand und kürzer (10 mV, 2 min) aus der Automation", lambda s: suche(s, 72, "Fenster gefunden"), eingaben={"search": True, "search_mv": 10, "search_minutes": 2}, mod=module, **Q)
lauf("Suche: untere Grenze 70: endet dort", lambda s: wann(s, "endet: kein Fenster gefunden") and "70 %" in s.log[2][1] and zurueck(s), eingaben={"search": True, "search_low": 72, "top": 75},
     mod=lambda s: module(s, lambda x: 9), stunden=9)
lauf("Suche: zwei Türme, Modul 3 im zweiten Turm hinkt", lambda s: suche(s, 71, "Fenster gefunden") and "T2.M3" in s.log[2][1], fein=AN, mod=lambda s: module(s, schwach=3, tuerme=2), **Q)
MUELL = {"kein Modul-Sensor": lambda s: {}, "nicht verfügbar": lambda s: {**module(s), (1, 3): None}, "None zwischen den Werten": lambda s: {**module(s), (1, 2): [3290, None] * 16},
         "Text": lambda s: {**module(s), (1, 2): "3290"}, "Texte in der Liste": lambda s: {**module(s), (1, 2): ["3290"] * 32}, "leere Liste": lambda s: {**module(s), (1, 2): []},
         "Wörterbuch": lambda s: {**module(s), (1, 2): {"a": 3290}}, "Zahl statt Liste": lambda s: {**module(s), (1, 2): 3290}, "in Volt": lambda s: {k: [x / 1000 for x in v] for k, v in module(s).items()},
         "nur ein Modul": lambda s: module(s, n=1), "Nullen": lambda s: {**module(s), (1, 1): [0] * 32}}
for name, m in MUELL.items():
    lauf(f"Suche, Zellwerte: {name}: nach 15 min festes Ziel 70", lambda s: fest(s, 70) and not wann(s, "Fenster gefunden") and not s.st[LERN], fein=AN, mod=m, **Q)
lauf("Suche, Zellwerte seit 20 min nicht gemeldet: festes Ziel 70", lambda s: fest(s, 70), fein=AN, mod=module, alter=lambda s: 1200, **Q)
lauf("Suche: Zellwerte fallen bei 72 % aus: festes Ziel höchstens beim Ladestand", lambda s: fest(s, 67), fein='{"a": 1, "f": 74}',
     mod=lambda s: None if s.soc < 69 and s.st.get(MODUS) != "Laden aus Netz" and s.now > h(3) else module(s, lambda x: 9), merken=(h(9),), stunden=9.5, zellen=Zellen(aus_mv=1.0))
lauf("Suche: Zellwerte 4 min weg: sucht weiter", lambda s: suche(s, 71, "Fenster gefunden") and not wann(s, "Zellwerte der Module seit 15 min"), fein=AN,
     mod=lambda s: None if h(4) <= s.now < h(4, 4) else module(s), **Q)
lauf("Suche, Ersatz: mittlerer der drei gemerkten Werte", lambda s: fest(s, 73), fein=AN, lern=G(z=[75, 73, 69]), **Q)
lauf("Suche, Ersatz: bei zweien der höhere", lambda s: fest(s, 74), fein=AN, lern=G(z=[72, 74]), **Q)
lauf("Suche, Ersatz: gemerkt für ein anderes oberes Ziel: festes Ziel 70", lambda s: fest(s, 70), fein=AN, lern=G(z=[75, 73, 69], mehr={"o": 85}), **Q)
lauf("Suche, Ersatz: älter als 60 Tage: festes Ziel 70", lambda s: fest(s, 70), fein=AN, lern=G(z=[75, 73, 69], vor=61 * 86400), **Q)
lauf("Suche, Ersatz: BMS seither kalibriert: festes Ziel 70", lambda s: fest(s, 70), fein=AN, lern=G(z=[75, 73, 69]), kal_ts=-3600, **Q)
lauf("Suche, Ersatz: Gemerktes nicht lesbar: festes Ziel 70", lambda s: fest(s, 70), fein=AN, lern="{kaputt", **Q)
lauf("Suche merkt sich höchstens drei, neueste zuerst", lambda s: [json.loads(s.st[LERN]).get(k) for k in "abc"] == [71, 75, 73] and suche(s, 71, "Fenster passt") and "75, 73, 69" in s.log[2][1], fein=AN,
     lern=G(z=[75, 73, 69]), mod=module, **Q)
lauf("Suche: Helfer zum Merken fehlt: hält trotzdem", lambda s: suche(s, 71, "Fenster passt"), fein=AN, eingaben={"learn_entity": "input_text.gibt_es_nicht"}, mod=module, **Q)
lauf("Suche: Helfer-Felder geleert, Präfix mit Schreibfehler: läuft weiter", lambda s: suche(s, 71, "Fenster passt"), fein=AN,
     eingaben={"learn_entity": "", "cal_last_entity": "", "prefix": " sensor.BYD_ "}, mod=module, **Q)
lauf("Suche beim Suchen ausgeschaltet: festes Ziel 70", lambda s: fest(s, 70, "Suche ausgeschaltet"), fein=AN, mod=module, user_events=[(h(3, 30), FEIN, "", U)], **Q)
lauf("Suche beim Senken eingeschaltet: dieser Durchgang bleibt bei 70", lambda s: fenster(70)(s) and not wann(s, "Fenster gefunden"), mod=module, user_events=[(h(3, 30), FEIN, AN, U)], merken=M, stunden=9)
lauf("Suche: Ziel von Hand geändert: hält sich heraus", lambda s: wann(s, "hält sich heraus: Ziel") and not wann(s, "Fenster gefunden") and s.st[STUFE] == "Aktiv" and float(s.st[ZIEL]) == 60, fein=AN,
     mod=module, user_events=[(h(4), ZIEL, "60.0", U)], stunden=8)
lauf("Suche: Stromausfall: bricht ab, Ziel zurück", lambda s: wann(s, "bricht ab: Stromausfall") and zurueck(s), fein=AN, mod=module, user_events=[(h(4), NOT, "on", None)], stunden=6)
lauf("Suche: Home Assistant 30 min aus: sucht danach weiter", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=module, aus=((h(4), h(4, 30)),), **Q)
# byd_hvs fragt ab Werk nur alle 10 min ab: ein einzelner Messwert reicht nie, es braucht danach einen zweiten
AUSREISSER = lambda s: module(s, lambda x: 25 if h(4, 9) <= s.now < h(4, 19) else max(3.0, (73.6 - x) * 8))
lauf("Suche, Abfrage nur alle 10 min: findet, höchstens 1 % tiefer, nie „nicht lesbar“", lambda s: (suche(s, 71, "Fenster gefunden", "im Fenster") or suche(s, 70, "Fenster gefunden", "im Fenster"))
     and not wann(s, "Zellwerte der Module seit 15 min") and '"v":1' not in s.spur_memo, fein=AN, mod=module, abfrage=600, **Q)
for w in (2500, 3000):  # so fällt der Ladestand je Abfrage um 3,3 bzw. 3,9 % – das ist keine Lücke in den Takten (B-221)
    lauf(f"Suche, alles nur alle 10 min gelesen, Hauslast {w} W: findet über 65 %", lambda s: any(suche(s, z, "Fenster gefunden", "im Fenster") for z in range(66, 72)),
         fein=AN, mod=module, abfrage=600, alles=True, last=w, **Q)
lauf("Suche, Abfrage nur alle 10 min, ein Ausreißer: sucht weiter", lambda s: '"u":1' in s.spur_memo and wann(s, "Fenster gefunden")[0] > h(4, 40) and (suche(s, 71, "im Fenster") or suche(s, 70, "im Fenster")),
     fein=AN, mod=AUSREISSER, abfrage=600, **Q)
lauf("Suche, Abfrage alle 5 min, ein Ausreißer: sucht weiter", lambda s: wann(s, "Fenster gefunden")[0] > h(4, 40), fein=AN,
     mod=lambda s: module(s, lambda x: 25 if h(4, 9) <= s.now < h(4, 14) else max(3.0, (73.6 - x) * 8)), abfrage=300, **Q)
# Die Sonne lädt zwischendurch (76 → 78 %): Dabei und danach liegt der Abstand anders, bis der Akku wieder so tief ist wie davor
SONNE = ((h(4, 30), h(5, 30), 300),)


def NACH(s):  # über dem tiefsten Stand seit oben 30 mV, sonst wie beim Entladen
    return module(s, lambda x: 30 if x > s.tt + 0.6 else max(3.0, (73.6 - x) * 8))


lauf("Suche: Sonne lädt zwischendurch: zählt dabei und danach nicht, hält erst bei 71", lambda s: suche(s, 71, "Fenster gefunden", "im Fenster") and min(float(x) for x in re.findall(r'"l":(7[\d.]+)', s.spur_memo)) < 72, fein=AN,
     mod=NACH, pv=SONNE, **Q)
lauf("Suche: dasselbe, Leistungs-Sensor in kW", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=NACH, pv=SONNE, in_kw=True, **Q)
lauf("Suche: dasselbe ohne Leistungs-Sensor: der Ladestand allein reicht", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=NACH, pv=SONNE, ohne_leistung=True, **Q)
# Das Laden sieht niemand oder nur ungenau: Der tiefste Ladestand läuft trotzdem mit
lauf("Suche: Sonne lädt, Zellwerte so lange weg: hält erst bei 71", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=lambda s: None if h(4, 30) <= s.now < h(4, 38) else NACH(s),
     pv=((h(4, 30), h(4, 37), 3000),), **Q)
lauf("Suche: Sonne lädt, Ladestand so lange nicht lesbar: hält erst bei 71", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=NACH, pv=((h(4, 30), h(4, 37), 3000),), soc_weg=((h(4, 30), h(4, 38)),), **Q)
lauf("Suche: Sonne lädt, Home Assistant so lange aus: hält erst bei 71", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=NACH, pv=((h(4, 30), h(5), 600),), aus=((h(4, 29), h(5, 2)),), **Q)
lauf("Suche: Sonne lädt kräftig (3 kW, 5 min): hält erst bei 71", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=NACH, pv=((h(4, 30), h(4, 35), 3000),), **Q)
lauf("Suche: Sonne lädt sehr kräftig (5 kW, 3 min): hält erst bei 71", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=NACH, pv=((h(4, 30), h(4, 33), 5000),), **Q)
lauf("Suche: Sonne lädt, alles nur alle 10 min abgefragt: hält erst bei 71 oder 70", lambda s: suche(s, 71, "Fenster gefunden") or suche(s, 70, "Fenster gefunden"), fein=AN, mod=NACH, abfrage=600, alles=True,
     pv=((h(4, 30, 30), h(4, 38), 2500),), **Q)
lauf("Suche: Sonne lädt zweimal kurz hintereinander: hält erst bei 71", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=NACH, pv=((h(4, 30), h(4, 40), 1000), (h(4, 58), h(5, 10), 1000)), **Q)
lauf("Suche: Zellwerte stehen still, während der Abstand reicht: nach 30 + 15 min festes Ziel 70", lambda s: fest(s, 70) and h(5, 38) <= wann(s, "Zellwerte der Module seit 15 min")[0] < h(5, 55), fein=AN,
     mod=lambda s: module(s, lambda x: 25 if s.now >= h(5) else 3), still=(h(5), 0), **Q)
# Steht auch der Ladestand, läge ein höheres Ziel über dem echten Stand: Die Reserve bleibt an der unteren Grenze (sonst lüde der Wechselrichter aus dem Netz)
bleibt = lambda s: s.spur["9"][1] == "65" and s.spur["9"][3] == 65 and not wann(s, "Fenster gefunden") and not wann(s, "Zellwerte der Module seit 15 min")
lauf("Suche: Zellwerte und Ladestand stehen still: Reserve bleibt bei 65", bleibt, fein=AN, lern=G(z=[75, 74]), mod=lambda s: module(s, lambda x: 3), still=(h(5), 0), steht=(h(5), h(23), True), **Q)
lauf("Suche: Zellwerte und Ladestand melden sich nicht mehr: Reserve bleibt bei 65", bleibt, fein=AN, lern=G(z=[75, 74]), mod=lambda s: module(s, lambda x: 3), alter=lambda s: max(30, (s.now - h(5)).total_seconds()),
     steht=(h(5), h(23), False), **Q)
lauf("Suche: Ladestand steht 90 min, Abstand reicht: hält erst, wenn er wieder läuft, nie darüber", lambda s: h(6, 45) <= wann(s, "Fenster gefunden")[0] < h(6, 55) and int(s.spur["9"][1]) <= 70, fein=AN,
     mod=module, steht=(h(5, 15), h(6, 45), True), **Q)
lauf("Suche ausgeschaltet, während der Ladestand steht: Ziel bleibt bei 65, bis er wieder läuft", lambda s: s.spur["6"][1] == "65" and h(6, 30) <= wann(s, "Suche ausgeschaltet")[0] < h(6, 45) and int(s.spur["9"][1]) <= 70, eingaben={"search": True},
     wechsel=(h(5, 45), {"search": False}), mod=lambda s: module(s, lambda x: 3), steht=(h(5), h(6, 30), True), merken=(h(6), h(9)), stunden=9.5, zellen=Zellen(aus_mv=1.0))
# Die Anzeige bleibt nur kurz stehen (unter 30 min), der Abstand wird in dieser Zeit groß genug: hält erst, wenn sie wieder fällt – auch wenn
# der Sensor dabei kurz ausfällt oder Home Assistant neu startet (last_changed beginnt dann neu, der alte Wert sähe frisch aus)
erst_dann = lambda s, t: wann(s, "Fenster gefunden") and t <= wann(s, "Fenster gefunden")[0] < t + timedelta(minutes=12) and int(s.spur["9"][3]) <= s.tief_fenster + 0.1
lauf("Suche: Ladestand steht 25 min, Abstand reicht: hält erst, wenn er wieder fällt", lambda s: erst_dann(s, h(6)), fein=AN, mod=module, steht=(h(5, 35), h(6), True), **Q)
lauf("Suche: Ladestand steht 50 min und fällt dabei kurz aus: hält erst, wenn er wieder fällt", lambda s: erst_dann(s, h(6, 20)), fein=AN, mod=module, steht=(h(5, 30), h(6, 20), True), soc_weg=((h(5, 50), h(5, 52)),), **Q)
lauf("Suche: Ladestand steht 50 min, Neustart von Home Assistant vor dem Abstand: hält erst, wenn er wieder fällt", lambda s: erst_dann(s, h(6, 20)), fein=AN, mod=module, steht=(h(5, 30), h(6, 20), True),
     aus=((h(5, 45), h(5, 48)),), **Q)
lauf("Suche: Ladestand steht 50 min, Neustart, während die 3 min laufen: hält erst, wenn er wieder fällt", lambda s: erst_dann(s, h(6, 20)), fein=AN, mod=module, steht=(h(5, 30), h(6, 20), True),
     aus=((h(5, 54, 30), h(6, 1)),), **Q)
lauf("Suche: Zellwerte fallen aus, während der Ladestand 25 min steht: festes Ziel erst, wenn er wieder fällt", lambda s: h(5, 25) <= wann(s, "Zellwerte der Module seit 15 min")[0] < h(5, 40) and int(s.spur["9"][1]) <= 73, fein=AN,
     lern=G(z=[75, 74]), mod=lambda s: None if s.now >= h(5) else module(s, lambda x: 3), steht=(h(5), h(5, 25), True), **Q)
# Ladestand nur in ganzen Prozent (Vorgabe von byd_hvs): dieselben Abläufe. Gehalten wird erst beim nächsten vollen Prozent
for art, name, ziel in ((lambda x, t: int(x), "abgeschnitten", 70), (lambda x, t: round(x), "gerundet", 71)):
    # Wolken: viele kurze Ladephasen, die Anzeige kippt dabei an jeder Stufe hin und her – das kostet höchstens eine Stufe
    for saat in range(3):
        r, t, w = random.Random(saat), h(4), []
        while t < h(9):
            d = timedelta(seconds=r.choice([60, 90, 120, 180, 240]))
            w, t = w + ([(t, t + d, 400)] if r.random() < 0.35 else []), t + d
        lauf(f"Suche, ganze Prozent {name}: Wolken {saat + 1}: hält bei {ziel} bis {ziel + 1}", lambda s, z=ziel: z <= int(s.spur["9.8"][3]) <= z + 1 and wann(s, "Fenster gefunden"), fein=AN, mod=module,
             ganz=art, pv=tuple(w), merken=(h(9, 48),), stunden=10, zellen=Zellen(aus_mv=1.0))
    # Regelschwingen: 1 min „lädt“ (100 W), kurz bevor die Anzeige fällt – die 3 Minuten beginnen dadurch nicht von vorn
    lauf(f"Suche, ganze Prozent {name}: einzelne Ladetakte kosten keine Stufe", lambda s, z=ziel: z <= int(s.spur["9"][3]) <= z + 1 and wann(s, "Fenster gefunden"), fein=AN, mod=module, ganz=art,
         zuck=lambda s, a=0.5 if ziel == 71 else 0.0: -100 if 0.06 < (s.soc - a) % 1 < 0.13 else None, **Q)
    lauf(f"Suche, ganze Prozent {name}: Zwischenladen um 1,8 % ohne Leistungssensor: hält erst unter dem alten Tiefststand", lambda s, z=ziel: int(s.spur["9"][3]) in (z, z + 1) and wann(s, "Fenster gefunden"), fein=AN, mod=NACH,
         ganz=art, ohne_leistung=True, pv=((h(5, 26) if ziel == 70 else h(5, 36), h(5, 49) if ziel == 70 else h(5, 59), 600),), **Q)
    lauf(f"Suche, ganze Prozent {name}: hält bei {ziel}", lambda s, z=ziel: suche(s, z, "Fenster gefunden", "im Fenster"), fein=AN, mod=module, ganz=art, **Q)
    for i in range(6):
        for w, d in ((300, 40), (2500, 8)):
            lauf(f"Suche, ganze Prozent {name}: Sonne lädt {w} W ab 4:{15 + i * 6:02d}: nicht zu früh", lambda s: int(s.spur["9"][3]) in (70, 71, 72) and wann(s, "Fenster gefunden"), fein=AN, mod=NACH, ganz=art,
                 pv=((h(4, 15 + i * 6), h(4, 15 + i * 6) + timedelta(minutes=d), w),), **Q)
lauf("Suche, ganze Prozent, Anzeige flackert an jeder Grenze um 1 %: findet trotzdem", lambda s: int(s.spur["9"][3]) in (70, 71) and wann(s, "Fenster gefunden"), fein=AN, mod=module, ganz=lambda x, t: int(x + 0.15 * (t.minute % 2)), **Q)
lauf("Suche: ein Takt mit Abstand, dann 7 min schwaches Laden: zählt danach neu", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, pv=((h(4, 31), h(4, 38), 70),),
     mod=lambda s: module(s, lambda x: 25 if h(4, 29, 30) <= s.now < h(4, 39, 30) else max(3.0, (73.6 - x) * 8)), **Q)
lauf("Suche, zwei Türme: Turm 2 bleibt mit einem Ausreißer stehen: kein Fund, festes Ziel 70", lambda s: fest(s, 70) and not wann(s, "Fenster gefunden"), fein=AN,
     mod=lambda s: module(s, lambda x: 25 if s.now >= h(4, 20) else 3, tuerme=2), still=(h(4, 20), 2), **Q)
lauf("Suche, zwei Türme: Turm 1 steht still, Turm 2 läuft: festes Ziel 70 statt „kein Fenster“", lambda s: fest(s, 70), fein=AN, mod=lambda s: module(s, lambda x: 3, tuerme=2), still=(h(4, 20), 1), **Q)
lauf("Suche: Leistung zuckt alle 3 min kurz ins Laden: findet trotzdem", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=module, zuck=lambda s: -80 if s.now.minute % 3 == 0 and s.now.second < 5 else None, **Q)
UNTEN = lambda s: module(s, lambda x: 25 if x < 65.55 else 9)
lauf("Suche: an der unteren Grenze zuckt die Leistung ins Laden, während die 3 min laufen: hält bei 65", lambda s: "65 %" in wann_text(s, "Fenster gefunden") and not wann(s, "endet: kein Fenster gefunden"),
     fein=AN, mod=UNTEN, zuck=lambda s: -60 if '"u":1' in s.st[MEMO].replace(" ", "") and s.now.minute % 2 == 0 else None, stunden=9.5, zellen=Zellen(aus_mv=1.0))
lauf("Suche: lädt an der unteren Grenze: endet erst danach mit „kein Fenster“", lambda s: h(8, 30) <= wann(s, "endet: kein Fenster gefunden")[0] < h(8, 33), fein=AN, mod=lambda s: module(s, lambda x: 9),
     zuck=lambda s: -60 if h(7) <= s.now < h(8, 30) else None, stunden=9.5)
lauf("Suche: war oben, während Home Assistant aus war: hält tiefer, nie zu früh", lambda s: re.search(r"\b72 %", wann_text(s, "Fenster gefunden")) and wann(s, "Fenster gefunden")[0] > h(7), fein=AN, stunden=12, zellen=Zellen(aus_mv=1.0),
     mod=lambda s: module(s, lambda x: max(3.0, ((78 if s.now > h(6, 10) else 72) - x) * 8)), pv=((h(5, 50), h(6, 15), 2700),), aus=((h(5, 50), h(7, 0)),))
lauf("Suche: Sonne lädt mitten in den 3 min: zählt neu", lambda s: suche(s, 71, "Fenster gefunden") and wann(s, "Fenster gefunden")[0] > h(6, 15), fein=AN, mod=module, pv=((h(5, 53), h(6, 8), 300),), **Q)
lauf("Suche: Sonne lädt zweimal, dazwischen tiefer: der tiefere Stand gilt", lambda s: suche(s, 71, "Fenster gefunden"), fein=AN, mod=NACH,
     pv=((h(4), h(4, 20), 300), (h(5, 20), h(5, 50), 300)), **Q)
# Lädt die Sonne wieder bis oben, beginnt die Suche von vorn: der tiefere Stand davor zählt nicht mehr
lauf("Suche: Sonne lädt wieder bis oben: sucht von dort neu, hält bei 75", lambda s: re.search(r"\b75 %", wann_text(s, "Fenster gefunden")) and '"l":0' in s.spur_memo, fein=AN,
     mod=lambda s: module(s, lambda x: max(3.0, ((78 if s.now > h(5, 45) else 73) - x) * 8)), pv=((h(5, 20), h(5, 45), 2700),), **Q)
# Durchsicht vom 25.12.: Ausfälle und Änderungen mitten in der Suche
WEG = (h(7, 20), h(7, 45))  # rund 67 %
WEGMOD = lambda s: None if WEG[0] <= s.now < WEG[1] else module(s, lambda x: 25 if x < 66.4 else 9)
lauf("Suche: Ladestand und Zellwerte 25 min weg: Reserve bleibt bei 65, sucht danach weiter", lambda s: not wann(s, "Zellwerte der Module seit 15 min") and s.spur["7.7"][1] == "65"
     and s.spur["7.7"][3] == 65 and wann(s, "Fenster gefunden") and int(s.spur["9"][3]) <= 66, fein=AN, lern=G(z=[75, 74]), mod=WEGMOD, soc_weg=(WEG,), merken=(h(7, 42), h(9)), stunden=9.5, zellen=Zellen(aus_mv=1.0))
lauf("Suche: Ladestand kommt wieder, Zellwerte nicht: festes Ziel höchstens beim Ladestand", lambda s: wann(s, "Zellwerte der Module seit 15 min")[0] >= WEG[1] and s.spur["7.7"][1] == "65" and int(s.spur["9"][1]) <= 67
     and sum(1 for _, _, m in s.notes if m and re.match(tx("Lädt aus dem Netz"), m)) == 1, fein=AN, lern=G(z=[75, 74]), mod=lambda s: None if s.now >= WEG[0] else module(s, lambda x: 9), soc_weg=(WEG,),
     merken=(h(7, 42), h(9)), stunden=9.5, zellen=Zellen(aus_mv=1.0))
lauf("Suche: Reserve kommt beim Fund nicht an: meldet kein Fenster, merkt sich nichts", lambda s: wann(s, "Fenster gefunden") and not wann(s, "im Fenster") and not s.st[LERN]
     and s.st[RES] == ("68" if NACHHOLEN else "65"), fein=AN, mod=module, web_tot=((h(5), h(7)),), **Q)
# B-214 (1.79.0): Laden & Halten holt das Anheben nach – geht der Web-Zugang nach wenigen Minuten wieder, wird im Fenster gehalten
if NACHHOLEN:
    lauf("Suche: Reserve kommt erst 10 min nach dem Fund an: hält im Fenster", lambda s: wann(s, "im Fenster") and int(s.st[RES]) in (70, 71) and any(x in (m or "") for x in ("Nachgezogen: ", "Raised: ") for _, _, m in s.notes),
         fein=AN, mod=module, web_tot=((h(5), h(6, 5)),), **Q)
lauf("Suche: untere Grenze im Durchgang auf 70 gestellt: gilt erst beim nächsten, lädt nicht nach", lambda s: suche(s, 66, "Fenster gefunden", "im Fenster"), eingaben={"search": True},
     wechsel=(h(4), {"search": True, "search_low": 70}), mod=lambda s: module(s, lambda x: 25 if x < 66.9 else 9), **Q)
lauf("Suche: untere Grenze im Durchgang auf 60 gestellt: endet trotzdem bei 65", lambda s: wann(s, "endet: kein Fenster gefunden") and "65 %" in s.log[2][1] and zurueck(s), eingaben={"search": True},
     wechsel=(h(4), {"search": True, "search_low": 60}), mod=lambda s: module(s, lambda x: 9), stunden=12)
lauf("Suche nach dem Fund ausgeschaltet: die älteren gemerkten Ziele bleiben", lambda s: [json.loads(s.st[LERN]).get(k) for k in "abc"] == [71, 75, 73] and wann(s, "Fenster passt"), fein=AN,
     lern=G(z=[75, 73, 69]), mod=module, user_events=[(h(6, 8), FEIN, "", U)], **Q)
# 1.78.0 (B-221, B-223): Lücken in den Takten, stehende Anzeige und einzelne falsche Werte des Ladestands
EINMAL_NETZ = lambda s: sum(1 for _, _, m in s.notes if m and re.match(tx("Lädt aus dem Netz"), m)) == 1
FALSCH = lambda wert, ab, min_=1: (lambda x, t: wert if ab <= t < ab + timedelta(minutes=min_) else round(x, 1))
WEG74 = lambda s: {} if s.tt < 74 else module(s, lambda x: 3)  # Zellwerte ab 74 % (5:08) nicht lesbar: nach 15 min steht das feste Ziel an
for wert, dauer in ((0.0, 1), (40.0, 3), (40.0, 12)):
    lauf(f"Suche: Ladestand meldet {dauer} min lang {wert:.0f} %, während das feste Ziel ansteht: hält bei 70, lädt nicht nach", lambda s: fest(s, 70) and EINMAL_NETZ(s) and s.tief_fenster > 69.3, fein=AN, mod=WEG74,
         ganz=FALSCH(wert, h(5, 18, 30), dauer), **Q)
    lauf(f"Suche: Ladestand meldet {dauer} min lang {wert:.0f} %: sucht weiter, hält bei 71", lambda s: suche(s, 71, "Fenster gefunden", "Fenster passt"), fein=AN, mod=module, ganz=FALSCH(wert, h(4, 30, 30), dauer), **Q)
    lauf(f"ohne Suche: Ladestand meldet beim Senken {dauer} min lang {wert:.0f} %: im Fenster erst bei 70", lambda s: fenster(70)(s) and wann(s, "im Fenster")[0] > h(6) and wann(s, "Fenster passt"),
         ganz=FALSCH(wert, h(4, 30, 30), dauer), merken=M, stunden=9)
lauf("Suche: BMS stellt den Ladestand auf 55 und bleibt dort: endet nach 15 min mit „kein Fenster“", lambda s: h(5, 14) <= wann(s, "endet: kein Fenster gefunden")[0] <= h(5, 18) and s.st[STUFE] == "Nur beobachten", fein=AN,
     mod=lambda s: module(s, lambda x: 9), ganz=lambda x, t: 55.0 if t >= h(5) else round(x, 1), stunden=9)
for wert, dauer in ((0.0, 1), (40.0, 1), (40.0, 2)):
    lauf(f"Suche: die Sonne lädt, der Ladestand meldet {dauer} min lang {wert:.0f} %: sucht weiter, hält bei 71", lambda s: suche(s, 71, "Fenster gefunden", "Fenster passt"), fein=AN, mod=NACH, pv=((h(4, 25), h(4, 40), 400),),
         ganz=FALSCH(wert, h(4, 30, 30), dauer), **Q)
# … die Anzeige steht nach einer Pause höchstens 4 % unter dem gemerkten Tiefststand: Auch dann ist nicht bekannt, wo der Akku wirklich ist
STEHT = lambda hh, ab: (lambda x, t: max(round(x, 1), hh) if t > ab else round(x, 1))
AB755 = lambda s: module(s, lambda x: 20 if x <= 75.5 else 3)
for halt, bis in ((72.0, h(8)), (74.0, h(8)), (73.0, h(6, 30))):
    lauf(f"Suche: nur die Automation aus bis {(bis - T0).total_seconds() / 3600:.1f} h, die Anzeige steht seither bei {halt:.0f}: Reserve bleibt bei 65", bleibt, fein=AN, mod=AB755, ag_aus=((h(4, 41), bis),), ganz=STEHT(halt, h(4, 41)), **Q)
lauf("Suche: ebenso, und die Suche wird in der Pause ausgeschaltet: Reserve bleibt bei 65", lambda s: s.spur["9"][1] == "65" and not wann(s, "Suche ausgeschaltet"), fein=AN, mod=lambda s: module(s, lambda x: 3),
     ag_aus=((h(4, 41), h(8)),), ganz=STEHT(73.0, h(4, 41)), user_events=[(h(7), FEIN, "", U)], **Q)
lauf("Suche: nur die Automation 40 min aus, die Anzeige läuft weiter: hält beim nächsten Fallen", lambda s: h(5, 21) <= wann(s, "Fenster gefunden")[0] < h(5, 40) and s.st[STUFE] == "Aktiv" and EINMAL_NETZ(s), fein=AN, mod=AB755,
     ag_aus=((h(4, 41), h(5, 21)),), **Q)
lauf("Suche: Automation 3 h aus, während der Abstand reicht, danach steht die Anzeige 3 % zu hoch: Reserve bleibt bei 65", lambda s: bleibt(s) and '"u":1' in s.spur_memo, fein=AN, mod=lambda s: module(s, lambda x: 20 if x <= 75.5 else 3),
     aus=((h(4, 41), h(8)),), ganz=lambda x, t: max(round(x, 1), 68.1) if t > h(5) else round(x, 1), **Q)
lauf("Suche: dasselbe, die Anzeige läuft danach weiter: hält beim nächsten Fallen", lambda s: h(7) <= wann(s, "Fenster gefunden")[0] < h(7, 15) and int(s.spur["9"][3]) in (67, 68), fein=AN, mod=lambda s: module(s, lambda x: 20 if x <= 75.5 else 3),
     aus=((h(4, 41), h(7)),), **Q)
lauf("Suche: oberes Ziel im Durchgang auf 76, Anzeige steht, Suche ausgeschaltet: Reserve bleibt bei 65", lambda s: s.spur["9"][1] == "65" and s.spur["9"][3] == 65 and not wann(s, "Suche ausgeschaltet"), fein=AN,
     mod=lambda s: module(s, lambda x: 3), wechsel=(h(4, 38), {"top": 76}), ganz=lambda x, t: max(round(x, 1), 75.5) if t > h(4, 30) else round(x, 1), user_events=[(h(7, 5), FEIN, "", U)], **Q)
lauf("Suche: oberes Ziel im Durchgang unter die untere Grenze gestellt: endet trotzdem dort", lambda s: wann(s, "endet: kein Fenster gefunden") and zurueck(s), fein=AN, mod=lambda s: module(s, lambda x: 9),
     wechsel=(h(4), {"top": 60}), stunden=9)
lauf("Suche, alle 10 min abgefragt, 0 % für eine Abfrage: hält bei 71 bis 69", lambda s: wann(s, "Fenster gefunden") and int(s.spur["9"][3]) in (69, 70, 71) and EINMAL_NETZ(s), fein=AN, mod=module, abfrage=600, alles=True,
     ganz=FALSCH(0.0, h(4, 30), 10), **Q)
B = dict(stufe="Nur beobachten", fein=AN, soc=100, stunden=13)
nichts = lambda s: all(e[2] in (MEMO, None, STUFE) for e in s.e4) and s.st[HOLD] == "off" and float(s.st[ZIEL]) == 50 and not s.st[LERN]
lauf("beobachtet: entlädt von selbst durch den Bereich: „würde hier anhalten“, einmal, schaltet nichts", lambda s: len(wann(s, "würde hier anhalten")) == 1
     and re.search(r"71 %.*(Modul|module) 1 .*100 %", " ".join(m for _, m in s.log)) and nichts(s), mod=module, **B)
lauf("beobachtet: nichts gefunden: „hätte bis 65 %“", lambda s: len(wann(s, "hätte bis 65 %")) == 1 and nichts(s), mod=lambda s: module(s, lambda x: 9), **B)
lauf("beobachtet: Zellwerte fehlen: sagt das", lambda s: len(wann(s, "hätte nicht suchen können")) == 1 and nichts(s), **B)
lauf("beobachtet: kein Fund und „nicht lesbar“ zählen im Rückblick nicht als Eingriff", lambda s: len(wann(s, "hätte bis 65 %")) == 1 and not re.search("nur beobachtet|observed only", wann_text(s, "hätte bis 65 %")),
     mod=lambda s: module(s, lambda x: 9), **B)
lauf("beobachtet: Home Assistant aus, während der Akku durch den Bereich entlädt: kein Fund von weiter unten", lambda s: not wann(s, "würde hier anhalten") and len(wann(s, "hätte bis 65 %")) == 1 and nichts(s),
     mod=lambda s: module(s, lambda x: 30 if x < 60 else 3), aus=((h(1), h(12, 30)),), **{**B, "stunden": 14})
lauf("beobachtet: Suche ausgeschaltet und unten wieder an: Merker vergisst „war oben“, kein falscher Eintrag", lambda s: '"o":0' in s.spur_memo and not wann(s, "würde hier") and not wann(s, "hätte bis"),
     mod=module, user_events=[(h(2), FEIN, "", U), (h(12, 40), FEIN, AN, U)], **{**B, "stunden": 14})
lauf("beobachtet, Abfrage nur alle 10 min, ein Ausreißer: kein Eintrag bei 75", lambda s: len(wann(s, "würde hier anhalten")) == 1 and re.search(r"\b7[01] %", wann_text(s, "würde hier anhalten")) and nichts(s),
     mod=lambda s: module(s, lambda x: 25 if 74.6 < x < 75.6 and not s.__dict__.setdefault("einmal", 0) and not s.__dict__.update(einmal=1) else max(3.0, (73.6 - x) * 8)), abfrage=600, **B)
lauf("beobachtet: Sonne lädt zwischendurch: kein Eintrag dabei, einer bei 71", lambda s: len(wann(s, "würde hier anhalten")) == 1 and re.search(r"\b71 %", wann_text(s, "würde hier anhalten")) and nichts(s),
     mod=NACH, pv=((h(7, 40), h(8, 30), 400),), **{**B, "stunden": 14})
lauf("beobachtet: Sonne lädt, Home Assistant so lange aus: ein Eintrag, bei 71", lambda s: len(wann(s, "würde hier anhalten")) == 1 and re.search(r"\b71 %", wann_text(s, "würde hier anhalten")) and nichts(s),
     mod=NACH, pv=((h(7, 40), h(8, 10), 800),), aus=((h(7, 39), h(8, 12)),), **{**B, "stunden": 14})
lauf("beobachtet: an der unteren Grenze zuckt die Leistung ins Laden: Eintrag bei 65, kein „kein Fenster“", lambda s: re.search(r"\b65 %", wann_text(s, "würde hier anhalten")) and not wann(s, "hätte bis 65 %") and nichts(s),
     mod=lambda s: module(s, lambda x: 25 if x < 65.12 else 9), zuck=lambda s: -60 if '"u":1' in s.st[MEMO].replace(" ", "") and s.now.minute % 2 == 0 else None, **{**B, "stunden": 14})
lauf("beobachtet: Akku lädt, während der Abstand schon lange reicht und die Anzeige fällt: Eintrag erst danach", lambda s: len(wann(s, "würde hier anhalten")) == 1 and h(9, 40) <= wann(s, "würde hier anhalten")[0] < h(9, 55) and nichts(s),
     mod=module, zuck=lambda s: -100 if h(9, 7) <= s.now < h(9, 40) else None, **B)
lauf("beobachtet: Ladestand meldet 1 min lang 0 %: ein Eintrag bei 71, kein „kein Fenster“", lambda s: len(wann(s, "würde hier anhalten")) == 1 and re.search(r"\b71 %", wann_text(s, "würde hier anhalten")) and not wann(s, "hätte bis 65 %") and nichts(s),
     mod=module, ganz=FALSCH(0.0, h(8, 0, 30)), **B)
lauf("beobachtet, Suche aus: sagt nichts", lambda s: not wann(s, "würde hier") and not wann(s, "hätte bis") and nichts(s), mod=module, **{**B, "fein": ""})
lauf("beobachtet: war nie am oberen Ziel: sagt nichts", lambda s: not wann(s, "würde hier") and not wann(s, "hätte bis") and nichts(s), mod=module, **{**B, "soc": 78})
# B-238 (1.79.0): Zelle und Spreizung sind bei der Prüfung des Fensters kurz nicht lesbar (byd_hvs meldet nach einer gescheiterten Abfrage 20–40 s
# lang nichts). Die Abläufe beginnen im Fenster: seit 15:55, gehalten bei 70 %, geprüft wird 20 min danach (PRUEF)
SEIT, PRUEF = h(0, -5), h(0, 15)


def ausfall(name, check, zellen, stunden=0.95, events=(), pruef_min=20, soc=70, **kw):
    memo = json.dumps({"s": "fenster", "t": int(h(-6).timestamp()), "e": int(h(20).timestamp()), "z": 50, "g": 70, "f": int(SEIT.timestamp())}, separators=(",", ":"))
    lauf("Ausfall bei der Prüfung: " + name, check, stunden=stunden, soc=soc, memo=memo, zellen=Zellen(extra=zellen), eingaben={"check_minutes": pruef_min},
         user_events=[(h(0, 0, 2), ZIEL, "70.0", U), (h(0, 0, 3), BIS, h(20), U), (h(0, 0, 4), HOLD, "on", U), *events], **kw)


def weg(*zeiten, was=(1, 1, 1), sonst=(3.24, 3.28, 40), wert="unavailable"):
    """In diesen Zeiten sind Zelle, höchste Zelle und Spreizung nicht lesbar (was: welche davon; wert None: gibt es nicht)."""
    return lambda s: tuple(wert if w and any(a <= s.now < b for a, b in zeiten) else x for w, x in zip(was, sonst))


def passt(um):  # hält weiter, geprüft um diese Zeit
    return lambda s: wann(s, "Fenster passt") == [um] and len(s.log) == 1 and s.st[HOLD] == "on" and s.st[RES] == "70" and s.st[STUFE] == "Aktiv" and json.loads(s.st[MEMO])["c"] == 1


def verfehlt(um, lesbar=None):  # endet um diese Zeit; lesbar: Der Grund nennt die Grenzen (True) oder „nicht lesbar“ (False)
    return lambda s: wann(s, "endet: Fenster verfehlt") == [um] and not wann(s, "Fenster passt") and zurueck(s) and lesbar in (None, bool(re.search(r"3[.,]21", s.log[0][1])))


def sek(t, s):
    return t + timedelta(seconds=s)


ausfall("ohne Ausfall: geprüft nach 20 min", passt(PRUEF), weg())
ausfall("20 s genau im Takt: prüft eine Minute später", passt(h(0, 16)), weg((sek(PRUEF, -10), sek(PRUEF, 10))))
ausfall("40 s, beginnt mit dem Takt: prüft eine Minute später", passt(h(0, 16)), weg((PRUEF, sek(PRUEF, 40))))
ausfall("40 s zwischen den Takten: merkt nichts", passt(PRUEF), weg((sek(PRUEF, -50), sek(PRUEF, -10))))
ausfall("zweimal 40 s hintereinander: prüft danach", passt(h(0, 17)), weg((sek(PRUEF, -20), sek(PRUEF, 20)), (sek(PRUEF, 40), sek(PRUEF, 80))))
ausfall("9 min: prüft danach", passt(h(0, 24)), weg((sek(PRUEF, -10), sek(PRUEF, 530))))
ausfall("9 min, beginnt 5 min vorher: prüft danach", passt(h(0, 19)), weg((sek(PRUEF, -310), sek(PRUEF, 230))))
# byd_hvs fragt ab Werk alle 600 s ab: Nach einer gescheiterten Abfrage fehlen die Werte etwas länger als 10 Minuten
ausfall("eine Abfrage bei 600 s Abstand gescheitert (612 s weg): prüft danach", passt(h(0, 26)), weg((sek(PRUEF, -10), sek(PRUEF, 602))))
ausfall("14 min: prüft danach", passt(h(0, 29)), weg((sek(PRUEF, -10), sek(PRUEF, 830))))
ausfall("16 min: verfehlt nach 15 min, sagt „nicht lesbar“", verfehlt(h(0, 30), False), weg((sek(PRUEF, -10), sek(PRUEF, 950))))
ausfall("schon 14:30 min weg: verfehlt eine Minute später", verfehlt(h(0, 16)), weg((h(0, 0, 30), h(9))))
ausfall("schon 54 min weg: verfehlt sofort wie bisher", verfehlt(h(0, 55)), weg((h(0, 0, 30), h(9))), pruef_min=60, stunden=0.97)
ausfall("die Entitäten gibt es nicht: verfehlt sofort wie bisher", verfehlt(PRUEF), weg((h(0, 0, 30), h(9)), wert=None))
ausfall("„unknown“ statt „unavailable“: prüft danach", passt(h(0, 16)), weg((sek(PRUEF, -10), sek(PRUEF, 10)), wert="unknown"))
ausfall("nur die Spreizung fehlt: prüft danach", passt(h(0, 18)), weg((sek(PRUEF, -10), sek(PRUEF, 150)), was=(0, 0, 1)))
ausfall("nur die Zelle fehlt: prüft danach", passt(h(0, 18)), weg((sek(PRUEF, -10), sek(PRUEF, 150)), was=(1, 0, 0)))
ausfall("Spreizung fehlt, Zelle schon zu tief: wartet, dann verfehlt", verfehlt(h(0, 18), True), weg((sek(PRUEF, -10), sek(PRUEF, 150)), was=(0, 0, 1), sonst=(3.205, 3.245, 40)))
ausfall("Spreizung gibt es nicht, Zelle passt: verfehlt sofort", verfehlt(PRUEF), weg((h(0, 0, 30), h(9)), was=(0, 0, 1), wert=None))
ausfall("danach zu niedrig: verfehlt mit den Werten", verfehlt(h(0, 16), True), weg((sek(PRUEF, -10), sek(PRUEF, 10)), sonst=(3.24, 3.25, 10)))
ausfall("Prüfung nach 5 min eingestellt", passt(h(0, 4)), weg((h(0, 0, 30), h(0, 3, 30))), pruef_min=5)
ausfall("Prüfung nach 60 min eingestellt", passt(h(0, 57)), weg((h(0, 54, 30), h(0, 56, 30))), pruef_min=60, stunden=1.2)
ausfall("Neustart von Home Assistant mitten im Ausfall: prüft danach", passt(h(0, 20)), weg((sek(PRUEF, -30), sek(PRUEF, 270))), aus=[(sek(PRUEF, 20), sek(PRUEF, 120))])
ausfall("Home Assistant 20 min aus, Sensoren erst 2:30 min danach da: prüft dann", passt(h(0, 33)), weg((sek(PRUEF, -30), h(0, 32, 30))), aus=[(sek(PRUEF, -20), h(0, 30))])
LANGE = weg((sek(PRUEF, -10), sek(PRUEF, 530)))
ausfall("Stufe „Aus“ dabei: endet sofort", lambda s: wann(s, "endet: Stufe") == [h(0, 17)] and ruhe(s), LANGE, events=[(h(0, 16, 20), STUFE, "Aus", U)])
ausfall("Stromausfall dabei: bricht sofort ab", lambda s: wann(s, "bricht ab: Stromausfall") == [h(0, 17)] and zurueck(s), LANGE, events=[(h(0, 16, 20), NOT, "on", None)])
ausfall("Akku-Modus dabei gewechselt: bricht sofort ab", lambda s: wann(s, "bricht ab: Akku-Modus") == [h(0, 17)], LANGE, soc=72,
        events=[(h(0, 16, 20), MODUS, "Entladen", U)])
ausfall("Laden & Halten dabei von Hand aus: beendet", lambda s: zurueck(s) and len(s.log) == 1 and s.log[0][0] <= h(0, 18), LANGE, events=[(h(0, 16, 20), HOLD, "off", U)])


def vergleich(saat, stunden=3):
    """Alle Sensoren lesbar: Die Fassung davor (AG_ALT) und diese tun in jeder Minute dasselbe (Werte wandern um die Schwellen)."""
    r, w = random.Random(saat), []
    umin, mv = r.choice([3.19, 3.205, 3.212, 3.24]), r.choice([8.0, 19.0, 26.0, 40.0])
    for _ in range(int(stunden * 60) + 1):
        umin, mv = min(3.3, max(3.15, umin + r.gauss(0, 0.003))), max(2.0, mv + r.gauss(0, 2))
        w.append((round(umin, 3), round(umin + mv / 1000, 3), round(mv)))
    spuren = []
    for blau in (OHNE, ALT):
        memo = json.dumps({"s": "fenster", "t": int(h(-3).timestamp()), "e": int(h(20).timestamp()), "z": 50, "g": 70, "f": int(SEIT.timestamp())}, separators=(",", ":"))
        s = S(T0, soc=70, ziel=50, memo=memo, zellen=Zellen(extra=lambda s: w[int((s.now - T0).total_seconds() // 60)]),
              user_events=[(h(0, 0, 2), ZIEL, "70.0", U), (h(0, 0, 3), BIS, h(20), U), (h(0, 0, 4), HOLD, "on", U)])
        s.blue = resolve(blau, EIN)
        for _ in range(int(stunden * 3600) - 1):
            s.step()
        assert not s.errors and not s.fremd, (s.errors[:2], s.fremd[:2])
        spuren.append((s.e4, s.spur_memo, s.web, [n[:2] for n in s.notes], s.st, [] if EN else s.log))
    return spuren[0] == spuren[1], len(spuren[0][0])


# B-315 (1.80.4): Ziel oder „Halten bis“ kurz nicht lesbar ist kein Eingriff von Hand
ZIEL_WEG = lambda ab, bis, wert="80.0": [(ab, ZIEL, "unavailable", None), (bis, ZIEL, wert, None)]


def bis_weg(ab, bis):  # das Ende steht dann in keinem Attribut
    def f(s):
        if s.now == ab:
            s.bis_war, s.attrs[BIS] = s.attrs[BIS], {}
        if s.now == bis:
            s.attrs[BIS] = s.bis_war
    return f


gut = lambda s: len(wann(s, "startet")) == 1 and not wann(s, "hält sich heraus: Ziel") and not wann(s, "hält sich heraus: „Halten bis“") and wann(s, "endet: ausgeglichen") and zurueck(s)
lauf("B-315 Ziel im Fenster 3 min nicht lesbar: hält weiter, am Ende Ziel zurück", gut, user_events=ZIEL_WEG(h(6, 30, 20), h(6, 33, 20), "70.0"))
lauf("B-315 „Halten bis“ 40 s nicht lesbar: hält weiter, am Ende Ziel zurück", gut, zellen=Zellen(extra=bis_weg(h(6, 29, 40), h(6, 30, 20))))
lauf("B-315 Ziel nicht lesbar, in der Zeit von Hand aus: Ziel zurück, sobald es da ist", lambda s: zurueck(s) and h(7, 10) <= wann(s, "beendet")[0] <= h(7, 20),
     user_events=ZIEL_WEG(h(7, 0, 20), h(7, 10, 20), "70.0") + [(h(7, 2), HOLD, "off", U)], stunden=9)
lauf("B-315 Ziel nicht lesbar, Zelle zu hoch: bricht trotzdem ab", lambda s: wann(s, "bricht ab: eine Zelle über 3.65") and wann(s, "bricht ab")[0] <= h(7, 6) and zurueck(s),
     user_events=ZIEL_WEG(h(7, 0, 20), h(7, 10, 20), "70.0"), zellen=Zellen(extra=lambda s: (3.30, 3.70, 400) if h(7, 4) <= s.now < h(7, 6) else None), stunden=9)
# … und eine Zelle über 3,8 V gilt als zu hoch, nicht als Messfehler (erst ab 4,0 V)
for v in (3.66, 3.80, 3.85, 3.99):
    lauf(f"B-315 Zelle auf {v:.2f} V beim Laden: bricht ab", lambda s, v=v: wann(s, "bricht ab: eine Zelle über 3.65") and wann(s, "bricht ab")[0] <= h(2, 2) and f"{v:.3f}" in wann_text(s, "bricht ab") and zurueck(s),
         zellen=Zellen(extra=lambda s, v=v: (3.30, v, 360) if h(2) <= s.now < h(2, 3) else None), stunden=5)
lauf("B-315 Messfehler 4,20 V: läuft weiter", lambda s: not wann(s, "bricht ab") and wann(s, "endet: ausgeglichen") and zurueck(s),
     zellen=Zellen(extra=lambda s: (3.30, 4.20, 900) if h(2) <= s.now < h(2, 3) else None))

if os.environ.get("AG_ALT") and (len(sys.argv) < 2 or sys.argv[-1] == "-v" or sys.argv[-1].lower() in "ausfall bei der prüfung: vergleich"):
    ALT = {k: v for k, v in yaml.load(open(os.environ["AG_ALT"], encoding="utf-8"), Loader=L).items() if k != "blueprint"}
    erg = [vergleich(i) for i in range(12)]
    R.append(all(x for x, _ in erg) and sum(n for _, n in erg) > 30)
    print(f"{'ok ' if R[-1] else 'FEHLER'} Ausfall bei der Prüfung: Vergleich ohne Ausfall mit {os.path.basename(os.environ['AG_ALT'])}: "
          f"{sum(x for x, _ in erg)}/{len(erg)} Läufe gleich, {sum(n for _, n in erg)} Dienste")
print(f"\n{sum(R)}/{len(R)} Abläufe ok, längster Merker {max(LANG or [0])} Zeichen")
sys.exit(0 if all(R) else 1)
