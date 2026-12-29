"""Ablauf-Test für blueprints/automation/fronius_akku_winter_schonung.yaml (ohne Home Assistant).

Die Winter-Schonung läuft zusammen mit dem Blueprint Laden & Halten, der Akku-Steuerung (vereinfacht) und einem Wechselrichter,
den das Schreiben der Reserve 70 s lang stört. Der Kern der Nachbildung kommt aus test_laden_halten.py. Die tiefste Zelle
folgt dem Ladestand (unter 6 % tief, sonst 3,20 V), wenn ein Ablauf nichts anderes vorgibt.

Geprüft wird auch, dass die Winter-Schonung nur ihre festen Helfer schreibt: nie die Notstromreserve, nie den Akku-Modus.

Aufruf (im Repository): python3 dev/akku-steuerung/test_winter_schonung.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Englischer Blueprint: WS=<datei> python3 dev/akku-steuerung/test_winter_schonung.py
"""
import functools
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HIER, "test_laden_halten.py"), encoding="utf-8") as f:
    kern, marke, _ = f.read().partition("\nT0 = datetime(")  # nur die Nachbildung, nicht die Szenarien
assert marke, "test_laden_halten.py ist anders aufgebaut als erwartet"
__file__ = os.path.join(HIER, "test_laden_halten.py")
exec(compile(kern, __file__, "exec"))

WS = yaml.load(open(os.environ.get("WS") or os.path.join(HIER, "../../blueprints/automation/fronius_akku_winter_schonung.yaml"), encoding="utf-8"), Loader=L)
STUFE, MEMO, WERTE = "input_select.akku_winter_schonung", "input_text.akku_winter_schonung_merker", "input_text.akku_winter_schonung_werte"
ZELLE, KAL, NOT = "sensor.akku_tiefste_zellspannung", "input_boolean.kal", "binary_sensor.notstrom"
FULL, FLAST, FDAYS = "input_select.akku_vollladen", "input_datetime.akku_zuletzt_voll", "input_number.akku_vollladen_tage"
FWERTE, FSKIP = "input_text.akku_vollladen_werte", "input_datetime.akku_vollladen_aussetzen"
EIN = dict(cell_min_entity=ZELLE, soc_entity=SOC, backup_entities=[NOT], grid_status_entities=[], stage_entity=STUFE, memo_entity=MEMO,
           values_entity=WERTE, hold_entity=HOLD, until_entity=BIS, before_entity=VORHER, target_entity=ZIEL, mode_entity=MODUS,
           cal_active_entity=KAL, reserve_entity=RES, full_stage_entity=FULL, full_last_entity=FLAST, full_days_entity=FDAYS,
           full_values_entity=FWERTE, full_check_time="01:00:00", full_skip_entity=FSKIP)
VORG.update(vorgaben(WS["blueprint"]["input"]))
BLUE2 = resolve({k: v for k, v in WS.items() if k != "blueprint"}, EIN)
# was die Winter-Schonung schreiben darf (Aktion, Entität)
ERLAUBT = {("input_text.set_value", MEMO), ("input_number.set_value", ZIEL), ("input_datetime.set_datetime", BIS),
           ("input_boolean.turn_on", HOLD), ("logbook.log", None)}

env.filters["to_json"] = lambda v: json.dumps(v, separators=(",", ":"))
env.filters["from_json"] = json.loads  # wie Home Assistant: ein Argument, wirft bei ungültigem JSON (B-035)
env.filters["regex_search"] = lambda v, pat: re.search(pat, str(v)) is not None
env.filters["timestamp_custom"] = lambda ts, fmt="%Y-%m-%d %H:%M:%S", local=True: datetime.fromtimestamp(float(ts), timezone.utc).strftime(fmt)
env.tests["match"] = lambda v, pat: re.match(pat, str(v)) is not None
env.from_string = functools.lru_cache(None)(env.from_string)


def zelle_std(s):
    return 2.96 if s.soc < 6 else 3.2


class S(Sim):
    def __init__(self, t0, stufe="Aktiv", full="Aktiv", voll_vor=3 * 86400, aus=(), memo="", werte="", zelle=zelle_std, kal="off", notstrom="off", skip=None, sprung=None, entladen_endet=False, **kw):
        """sprung: (Zeitpunkt, Ladestand) – PV hat den Akku beim Halten geladen."""
        self.sprung, self.entladen_endet = sprung, entladen_endet
        self.log, self.q2, self.cur2, self.aus, self.prev, self.spur = [], [], None, aus, None, {}
        self.zahl = self.gesperrt = 0
        self.wer, self.fremd, self.zelle, self.e4 = None, [], zelle, []
        super().__init__(t0, **kw)
        for e, v in {STUFE: stufe, MEMO: memo, WERTE: werte, FULL: full, FDAYS: "14.0", FWERTE: "", KAL: kal, NOT: notstrom}.items():
            self.set(e, v, None, init=True)
        self.set_dt(FLAST, t0 - timedelta(seconds=voll_vor), init=True)
        self.set_dt(FSKIP, t0 + timedelta(seconds=skip) if skip is not None else t0 - timedelta(days=30), init=True)
        self.set(ZELLE, f"{zelle(self):.3f}", None, init=True)

    def g(self, extra=None):
        def heute(s):
            x = [int(i) for i in str(s).split(":")] + [0]
            return self.now.replace(hour=x[0], minute=x[1], second=x[2], microsecond=0)
        return super().g({"today_at": heute, "as_timestamp": lambda d: d.timestamp(),
                          "expand": lambda e: [St(last_changed=self.changed[e])] if e in self.changed else [], **(extra or {})})

    def check_triggers(self, prev):  # Auslöser von Laden & Halten nur alle 5 s prüfen (schneller, gleiche Wirkung)
        self.prev = self.prev or prev
        if self.now.second % 5 == 0:
            super().check_triggers(self.prev)
            self.prev = None

    def wechselrichter(self):  # Reserve gerade nicht lesbar: der Wechselrichter arbeitet mit dem letzten Wert weiter
        wert = self.st[RES]
        if wert in ("unavailable", "unknown"):
            self.st[RES] = "5"
        if self.sprung and self.now == self.sprung[0]:
            self.soc = self.sprung[1]
        super().wechselrichter()
        self.st[RES] = wert if wert in ("unavailable", "unknown") else self.st[RES]
        u = self.zelle(self)
        neu = u if isinstance(u, str) else f"{u:.3f}"
        if self.st.get(ZELLE) != neu:
            self.st[ZELLE] = neu

    def action(self, step, ctx):
        a = step["action"]
        if self.wer == "e4":
            ent = self.render((step.get("target") or {}).get("entity_id"), ctx)
            if (a, ent) not in ERLAUBT and a != "homeassistant.save_persistent_states":  # B-251: sichert nur
                self.fremd.append((self.now, a, ent))
            self.e4.append((self.now, a, ent))
        if a in ("logbook.log", "input_text.set_value"):
            data = {k: self.render(v, ctx) for k, v in step["data"].items()}
            if a == "logbook.log":
                self.log.append((self.now, " ".join(str(data["message"]).split())))
                return
            wert = data["value"] if isinstance(data["value"], str) else json.dumps(data["value"], separators=(",", ":"))
            assert len(wert) <= 120, "Merker zu lang"
            self.set(step["target"]["entity_id"], wert, None, parent="ws")
            return
        super().action(step, ctx)

    def step(self):
        super().step()
        offline = any(a <= self.now < b for a, b in self.aus)
        if self.now.second == 0 and self.now.minute % 5 == 0 and not offline:
            ctx = self.g({"trigger": {"id": "takt"}})
            for k, v in BLUE2["variables"].items():  # wie HA: der Reihe nach, spätere sehen die früheren
                ctx[k] = self.render(v, ctx)
            if all(self.cond(c, ctx) for c in BLUE2.get("conditions") or []):
                self.q2.append(ctx)
                self.zahl += 1
            else:
                self.gesperrt += 1
                self.leerlauf(ctx)
        while self.cur2 is not None or self.q2:
            if self.cur2 is None:
                self.cur2 = self.seq2(BLUE2["actions"], self.q2.pop(0))
            try:
                next(self.cur2)
                return
            except (StopIteration, Stop):
                self.cur2 = None
            except Exception as e:
                self.errors.append((self.now, f"Winter-Schonung: {type(e).__name__}: {e}"))
                self.cur2 = None

    def leerlauf(self, ctx):  # gesperrter Lauf: durchspielen – hätte er etwas geändert, ist das ein Fehler
        import copy, types
        weg = {k: v for k, v in self.__dict__.items() if isinstance(v, types.GeneratorType) or callable(v)}
        for k in weg:
            setattr(self, k, None)
        vorher = copy.deepcopy(self.__dict__)
        try:
            n = 0
            for _ in self.seq2(BLUE2["actions"], dict(ctx)):
                n += 1
                if n > 50:
                    raise AssertionError("wartet")
            geaendert = []
        except Stop:
            geaendert = []
        except Exception as e:
            geaendert = [f"{type(e).__name__}: {e}"]
        geaendert += [k for k in ("st", "log") if getattr(self, k) != vorher[k]]
        self.__dict__.update(vorher)
        self.__dict__.update(weg)
        if geaendert:
            self.errors.append((self.now, f"Bedingung hat einen Lauf mit Wirkung gesperrt ({', '.join(geaendert)})"))

    def seq2(self, seq, ctx):  # wie seq(), dazu einzelne Bedingungen als Schritt; Aktionen als „e4“ markiert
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


T0 = datetime(2026, 12, 5, 0, 0, tzinfo=timezone.utc)
U = "nutzer"
R = []


def h(x, m=0, s=0):
    return T0 + timedelta(hours=x, minutes=m, seconds=s)


def ruhe(s, ziel=80, res="5"):
    return s.st[HOLD] == "off" and s.st[RES] == res and float(s.st[ZIEL]) == ziel and s.st[STM] == "auto" and float(s.st[VORHER]) == 0


def lauf(name, check, stunden=12, merken=(), soc=4, **kw):
    if len(sys.argv) > 1 and sys.argv[-1] != "-v" and sys.argv[-1].lower() not in name.lower():
        return
    s = S(T0, soc=soc, ziel=80, **kw)
    for _ in range(int(stunden * 3600)):
        s.step()
        if s.now in merken:
            s.spur[f"{(s.now - T0).total_seconds() / 3600:g}"] = (s.st[HOLD], s.st[RES], round(s.soc), float(s.st[ZIEL]), s.st[MODUS])
    try:
        ok = bool(check(s)) and not s.errors and not s.fremd
    except Exception as e:  # noqa: BLE001 – Prüfung selbst gescheitert
        ok, s.errors = False, s.errors + [(s.now, f"Prüfung: {type(e).__name__}: {e}")]
    R.append(ok)
    print(f"{'ok ' if ok else 'FEHLER'} {name}: " + (" | ".join(f"{(t - T0).total_seconds() / 3600:.2f} h {m[:110]}" for t, m in s.log) or "kein Eintrag"))
    if os.environ.get("ZAEHL"):
        print(f"   Läufe {s.zahl}, gesperrt {s.gesperrt}")
    if not ok or "-v" in sys.argv:
        print("   Spur:", s.spur, "Merker:", s.st[MEMO], "Abbrüche:", s.errors[:2], "fremd:", s.fremd[:3])
        print("   Ende:", {k: s.st[k] for k in (HOLD, MODUS, STM, RES, VORHER, ZIEL)}, f"SOC {s.soc:.1f}, Spitze {s.peak:.1f}")
        print("   Laden & Halten:", [(f"{(t - T0).total_seconds() / 3600:.2f}", a, (m or "")[:80]) for t, a, m in s.notes])


def starts(s):
    return [t for t, m in s.log if re.match("startet|starts", m)]


def aus(s):
    return [t for t, m in s.log if re.match("setzt aus|skips", m)]


def ende(s):
    return [t for t, m in s.log if re.match(r"beendet( ·|$)|ended( ·|$)", m)]


def schreibt(s):  # was die Winter-Schonung außer dem Logbuch geschrieben hat
    return [(a, e) for _, a, e in s.e4 if a != "logbook.log"]


print("Blueprint:", os.path.basename(os.environ.get("WS") or "fronius_akku_winter_schonung.yaml"))
A = (h(8), h(30, 20))
lauf("lädt nach 6 h auf 10 %, hält 24 h, Ziel zurück",
     lambda s: starts(s) == [h(6, 5)] and s.spur["8"][:3] == ("on", "10", 10) and s.peak < 10.3 and s.spur["30.3333"][0] == "off"
     and len(ende(s)) == 1 and ruhe(s), stunden=31, merken=A)
lauf("nur beobachten: ein Eintrag, nur der eigene Merker", lambda s: not starts(s) and len(s.log) == 1 and re.search("nur beobachtet|observed only", s.log[0][1])
     and {e for _, e in schreibt(s)} == {MEMO} and ruhe(s), stufe="Nur beobachten", stunden=20)
lauf("Aus: schreibt gar nichts", lambda s: not s.log and not s.e4 and ruhe(s), stufe="Aus", stunden=12)
lauf("Aus mit alter Zählung: nur den eigenen Merker leeren", lambda s: not s.log and schreibt(s) == [("input_text.set_value", MEMO)] and s.st[MEMO] == "",
     stufe="Aus", memo=json.dumps({"a": int(h(-20).timestamp())}), stunden=1)
lauf("Ladestand über 5 %: nichts", lambda s: not s.log and not s.e4, soc=8, reserve=8, zelle=lambda s: 2.95, stunden=12)
lauf("Zelle erholt sich vorher: keine Ladung", lambda s: not s.log and s.st[MEMO] == "" and ruhe(s),
     zelle=lambda s: 2.96 if s.now < h(4) else 3.05, stunden=12)
lauf("Zelle knapp über der Schwelle (Rückfall): zählt weiter", lambda s: starts(s) == [h(6, 5)],
     zelle=lambda s: 2.99 if s.now < h(3) else 3.01 if s.now < h(4) else 2.99, stunden=7)
lauf("Sensor kurz ungültig: zählt weiter", lambda s: starts(s) == [h(6, 5)],
     zelle=lambda s: "unavailable" if h(2) <= s.now < h(2, 30) else 2.96, stunden=7)
lauf("Home Assistant 1 h aus: Zählung läuft weiter", lambda s: starts(s) == [h(6, 5)], aus=[(h(3), h(4))], stunden=7)
lauf("Vorrang: Laden & Halten von Hand (nur halten)", lambda s: len(aus(s)) == 1 and not starts(s) and float(s.st[ZIEL]) == 4 and s.st[HOLD] == "on",
     user_events=[(h(0, 30), ZIEL, "4.0", U), (h(1), BIS, h(20), U), (h(1, 0, 2), HOLD, "on", U)], stunden=10)
lauf("Vorrang: Akku-Modus Entladen", lambda s: len(aus(s)) == 1 and not starts(s) and float(s.st[ZIEL]) == 80, modus="Entladen", stunden=8)
lauf("Vorrang: Vollladen in den nächsten 24 h fällig", lambda s: len(aus(s)) == 1 and not starts(s), voll_vor=15 * 86400 - 600, stunden=8)
lauf("Vollladen fällig, aber ausgesetzt", lambda s: starts(s) == [h(6, 5)], voll_vor=15 * 86400 - 600, skip=26 * 3600, stunden=7)
lauf("Vorrang: Kalibrierhilfe greift ein", lambda s: len(aus(s)) == 1 and not starts(s), kal="on", stunden=8)
lauf("Vorrang: Stromausfall", lambda s: len(aus(s)) == 1 and not starts(s), notstrom="on", stunden=8)
lauf("Grund fällt weg: startet dann", lambda s: len(aus(s)) == 1 and starts(s) == [h(7)], kal="on",
     user_events=[(h(6, 58), KAL, "off", None)], stunden=8)
lauf("von Hand beendet: erst nach neuer Zählung wieder", lambda s: len(starts(s)) == 2 and starts(s)[1] - ende(s)[0] >= timedelta(hours=6),
     user_events=[(h(8), HOLD, "off", U)], stunden=18)
lauf("Laden & Halten verweigert den Start: kein zweiter Versuch gleich danach",
     lambda s: starts(s) == [h(6, 5)] and any(a == "fehler" for _, a, _ in s.notes) and len(ende(s)) == 1 and float(s.st[ZIEL]) == 80,
     user_events=[(h(6, 5, 1), RES, "unavailable", None), (h(6, 7), RES, "5", None)], stunden=12)
lauf("Stufe Aus im Halten: beendet, Ziel zurück, Merker leer", lambda s: s.spur["9"][:2] == ("off", "5") and ruhe(s) and s.st[MEMO] == "",
     user_events=[(h(8), STUFE, "Aus", U)], merken=(h(9),), stunden=10)
lauf("von Hand verlängert: Stufe Aus beendet es nicht", lambda s: s.spur["12"][:2] == ("on", "10"),
     user_events=[(h(7), BIS, h(40), U), (h(8), STUFE, "Aus", U)], merken=(h(12),), stunden=12)
lauf("Ziel von Hand geändert bleibt", lambda s: float(s.st[ZIEL]) == 50 and s.st[HOLD] == "off",
     user_events=[(h(8), ZIEL, "50.0", U), (h(9), HOLD, "off", U)], stunden=10)
lauf("Reserve vorher angehoben (z. B. Entlade-Bremse): zurück auf ihren Wert", lambda s: starts(s) == [h(6, 5)] and ruhe(s, res="8"),
     reserve=8, stunden=31)
lauf("Feinwerte der Karte: 2 h, Ziel 15 %, 3 h halten", lambda s: starts(s) == [h(2, 5)] and "15 %" in s.log[0][1] and s.spur["3"][1] == "15" and ruhe(s),
     werte=json.dumps({"h": 2, "z": 15, "d": 3}), merken=(h(3),), stunden=8)
lauf("beobachten, dann Aktiv: startet", lambda s: starts(s) == [h(7)] and len(s.log) == 2, stufe="Nur beobachten",
     user_events=[(h(6, 58), STUFE, "Aktiv", U)], stunden=8)
lauf("zwei Tage: höchstens eine Ladung je Zählung", lambda s: len(starts(s)) == 2 and starts(s)[1] - starts(s)[0] > timedelta(hours=30), stunden=48)
# 1.61.3: Genau am Ende des Haltens beginnt das Vollladen: Es merkt sich das Ziel der Winter-Schonung, lädt auf 100 % und stellt das
# gemerkte Ziel danach wieder ein. Erst dann stellt die Winter-Schonung das alte zurück.
VOLL = [(h(5, 5, 2), ZIEL, "100", None), (h(5, 5, 3), MODUS, "Laden aus Netz", None), (h(6, 12), MODUS, "Automatik", None), (h(6, 12, 1), ZIEL, "10", None)]
KURZ = json.dumps({"h": 2, "z": 10, "d": 3})
lauf("Vollladen beginnt am Ende des Haltens: danach Ziel wieder wie vorher", lambda s: starts(s) == [h(2, 5)] and s.spur["5"][0] == "on"
     and s.spur["6"][3:] == (100, "Laden aus Netz") and ende(s) == [h(6, 15)] and ruhe(s), werte=KURZ, full="Aus", merken=(h(5), h(6)), user_events=VOLL, stunden=7)
lauf("ebenso, Stufe währenddessen auf Aus", lambda s: s.spur["6"][3:] == (100, "Laden aus Netz") and ende(s) == [h(6, 15)] and ruhe(s) and s.st[MEMO] == "",
     werte=KURZ, full="Aus", merken=(h(6),), user_events=VOLL + [(h(5, 30), STUFE, "Aus", U)], stunden=7)
# 1.61.5: Beim Halten hat PV auf 60 % geladen. Von Hand beendet und gleich „Entladen“: läuft bis zum Ziel des Haltens (10), erst dann
# kommt das alte Ziel (80) zurück – vorher endete das Entladen beim nächsten 5-Minuten-Takt.
lauf("von Hand aus, gleich danach „Entladen“: entlädt bis zum Ziel, erst dann zurück",
     lambda s: s.spur["5"][0] == "off" and 47 < s.spur["5"][2] < 53 and s.spur["5"][3:] == (10, "Entladen") and len(ende(s)) == 1 and h(7) < ende(s)[0] < h(7, 20)
     and ruhe(s) and s.soc < 10.1, werte=KURZ, sprung=(h(4), 60), entladen_endet=True, merken=(h(5),),
     user_events=[(h(4, 31), HOLD, "off", U), (h(4, 31, 20), MODUS, "Entladen", U)], stunden=8)
# 1.76.0: „Laden auf“ in ganzen Prozent (bis 1.75 auf 5 gerundet)
lauf("Karte: laden auf 13 %: hält 13", lambda s: starts(s) == [h(2, 5)] and s.spur["4"][:2] == ("on", "13") and s.spur["4"][3] == 13 and ruhe(s),
     werte=json.dumps({"h": 2, "z": 13, "d": 3}), full="Aus", merken=(h(4),), stunden=7)
# B-236 (1.79.0): Die Entladesperre des letzten Laufs ist noch nicht gelöst (Wechselrichter stumm): warten statt vergeblich starten
lauf("Entladesperre hängt noch: startet erst danach", lambda s: len(starts(s)) == 1 and h(6, 30) <= starts(s)[0] <= h(6, 45) and s.spur["8"][:2] == ("on", "10")
     and s.st[MARKER] == "off", user_events=[(h(5, 50), STM, "block_discharging", (None, "x")), (h(5, 50), MARKER, "on", (None, "x"))],
     modbus_tot=[(h(5, 49), h(6, 30))], merken=(h(8),), stunden=9)
FM = "input_text.akku_vollladen_merker"
# B-283: Der Merker des Vollladens ist beschädigt: Die Winter-Schonung läuft wie mit leerem Merker
for art, text in (("abgeschnitten", '{"z": 80.0, "p"'), ("kein JSON", "{kaputt}")):
    lauf(f"Merker des Vollladens {art}: startet und hält wie sonst", lambda s: starts(s) == [h(2, 5)] and s.spur["4"][:2] == ("on", "13") and ruhe(s),
         werte=json.dumps({"h": 2, "z": 13, "d": 3}), full="Aus", merken=(h(4),), stunden=7, user_events=[(h(0, 1), FM, text, U)])
print(f"\n{sum(R)}/{len(R)} Abläufe ok")
sys.exit(0 if all(R) else 1)
