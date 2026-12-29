"""Ablauf-Test für blueprints/automation/fronius_akku_zeitplan.yaml (ohne Home Assistant).

Der Zeitplan läuft zusammen mit dem Blueprint Laden & Halten, der Akku-Steuerung (vereinfacht) und einem Wechselrichter, den
das Schreiben der Reserve 70 s lang stört. Der Kern der Nachbildung kommt aus test_laden_halten.py.

Aufruf (im Repository): python3 dev/akku-steuerung/test_zeitplan.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Englischer Blueprint: ZP=<datei> python3 dev/akku-steuerung/test_zeitplan.py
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

ZP = yaml.load(open(os.environ.get("ZP") or os.path.join(HIER, "../../blueprints/automation/fronius_akku_zeitplan.yaml"), encoding="utf-8"), Loader=L)
STUFE, PLAN, MEMO = "input_select.akku_zeitplan", "input_text.akku_zeitplan_zeiten", "input_text.akku_zeitplan_merker"
FULL, FLAST, FDAYS = "input_select.akku_vollladen", "input_datetime.akku_zuletzt_voll", "input_number.akku_vollladen_tage"
FSKIP = "input_datetime.akku_vollladen_aussetzen"
EIN = dict(reserve_entity=RES, soc_entity=SOC, stage_entity=STUFE, plan_entity=PLAN, memo_entity=MEMO, hold_entity=HOLD, until_entity=BIS,
           before_entity=VORHER, target_entity=ZIEL, mode_entity=MODUS, full_stage_entity=FULL, full_last_entity=FLAST,
           full_days_entity=FDAYS, full_check_time="01:00:00", full_skip_entity=FSKIP)
VORG.update(vorgaben(ZP["blueprint"]["input"]))
BLUE2 = resolve({k: v for k, v in ZP.items() if k != "blueprint"}, EIN)

env.filters["to_json"] = json.dumps
env.filters["from_json"] = json.loads  # wie Home Assistant: ein Argument, wirft bei ungültigem JSON (B-035)
env.filters["regex_search"] = lambda v, pat: re.search(pat, str(v)) is not None
env.tests["match"] = lambda v, pat: re.match(pat, str(v)) is not None
env.from_string = functools.lru_cache(None)(env.from_string)


class S(Sim):
    def __init__(self, t0, plan, stufe="Aktiv", full="Aktiv", voll_vor=3 * 86400, aus=(), skip=None, **kw):
        self.log, self.q2, self.cur2, self.aus, self.prev, self.spur = [], [], None, aus, None, {}
        self.zahl = self.gesperrt = 0
        super().__init__(t0, **kw)
        for e, v in {STUFE: stufe, PLAN: plan, MEMO: "", FULL: full, FDAYS: "14.0"}.items():
            self.set(e, v, None, init=True)
        self.set_dt(FLAST, t0 - timedelta(seconds=voll_vor), init=True)
        if skip is not None:  # „Vollladen aussetzen bis“, Sekunden ab t0
            self.set_dt(FSKIP, t0 + timedelta(seconds=skip), init=True)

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
        super().wechselrichter()
        self.st[RES] = wert if wert in ("unavailable", "unknown") else self.st[RES]

    def action(self, step, ctx):
        a = step["action"]
        if a in ("logbook.log", "input_text.set_value"):
            data = {k: self.render(v, ctx) for k, v in step["data"].items()}
            if a == "logbook.log":
                self.log.append((self.now, " ".join(str(data["message"]).split())))
                return
            wert = data["value"] if isinstance(data["value"], str) else json.dumps(data["value"])
            assert len(wert) <= 120, "Merker zu lang"
            self.set(step["target"]["entity_id"], wert, None, parent="zp")
            return
        super().action(step, ctx)

    def step(self):
        super().step()
        offline = any(a <= self.now < b for a, b in self.aus)
        if self.now.second == 0 and not offline:
            ctx = self.g({"trigger": {"id": "takt"}})
            for k, v in BLUE2["variables"].items():  # wie HA: der Reihe nach, spätere sehen die früheren
                ctx[k] = self.render(v, ctx)
            # Bedingungen der Automation (1.26.0: Takt nur, wenn es etwas zu tun gibt); gesperrte Läufe ohne Wirkung
            # durchspielen – hätten sie etwas geändert, ist das ein Fehler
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
                self.errors.append((self.now, f"Zeitplan: {type(e).__name__}: {e}"))
                self.cur2 = None

    def leerlauf(self, ctx):
        import copy, types
        weg = {k: v for k, v in self.__dict__.items() if isinstance(v, types.GeneratorType)}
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

    def seq2(self, seq, ctx):  # wie seq(), dazu einzelne Bedingungen als Schritt
        for step in seq:
            if "condition" in step:
                if not self.cond(step, ctx):
                    raise Stop()
            else:
                yield from self.seq([step], ctx)


T0 = datetime(2026, 12, 2, 22, 50, tzinfo=timezone.utc)  # Mittwoch
U = "nutzer"
NACHT = "23:00-05:00 60 1234567"
R = []


def um(h, m=0, s=0):
    """Uhrzeit in der Nacht ab T0 (23 = am selben Abend)."""
    d = T0.replace(hour=h, minute=m, second=s)
    return d if h >= 22 else d + timedelta(days=1)


def ruhe(s, ziel=80):
    return s.st[HOLD] == "off" and s.st[RES] == "5" and float(s.st[ZIEL]) == ziel and s.st[STM] == "auto" and float(s.st[VORHER]) == 0


def lauf(name, check, plan=NACHT, stunden=7, t0=T0, merken=(), **kw):
    if len(sys.argv) > 1 and sys.argv[-1] != "-v" and sys.argv[-1].lower() not in name.lower():
        return
    s = S(t0, plan, ziel=80, **kw)
    for _ in range(int(stunden * 3600)):
        s.step()
        if s.now in merken:
            s.spur[s.now.strftime("%H:%M")] = (s.st[HOLD], s.st[RES], round(s.soc), float(s.st[ZIEL]), s.st[MODUS])
    ok = bool(check(s)) and not s.errors
    R.append(ok)
    print(f"{'ok ' if ok else 'FEHLER'} {name}: " + (" | ".join(f"{t:%H:%M} {m}" for t, m in s.log) or "kein Eintrag"))
    if os.environ.get("ZAEHL"):
        print(f"   Läufe {s.zahl}, gesperrt {s.gesperrt}")
    if not ok or "-v" in sys.argv:
        print("   Spur:", s.spur, "Merker:", s.st[MEMO], "Abbrüche:", s.errors[:2])
        print("   Ende:", {k: s.st[k] for k in (HOLD, MODUS, STM, RES, VORHER, ZIEL)}, f"SOC {s.soc:.1f}, Spitze {s.peak:.1f}")
        print("   Laden & Halten:", [(f"{t:%H:%M:%S}", a, (m or "")[:80]) for t, a, m in s.notes])


def starts(s):
    return [t for t, m in s.log if re.match("startet|starts", m)]


def aus(s):
    return [t for t, m in s.log if re.match("setzt aus|skips", m)]


print("Blueprint:", os.path.basename(os.environ.get("ZP") or "fronius_akku_zeitplan.yaml"))
E = (um(4, 58),)
lauf("lädt, hält, gibt frei", lambda s: len(starts(s)) == 1 and s.spur["04:58"][:3] == ("on", "60", 60) and s.peak < 60.3 and ruhe(s), soc=35, merken=E)
lauf("Ladestand über dem Ziel", lambda s: s.spur["04:58"][1] == "60" and s.peak <= 75 and ruhe(s), soc=75, merken=E)
lauf("nur halten", lambda s: s.spur["04:58"][:3] == ("on", "42", 42) and s.peak <= 42.9 and ruhe(s), plan="23:00-05:00 - 1234567", soc=42.9, merken=E)
lauf("nur halten unter 10 %", lambda s: aus(s) and ruhe(s), plan="23:00-05:00 - 1234567", soc=8)
lauf("Vorrang: Laden aus Netz von Hand", lambda s: aus(s) and not starts(s) and float(s.st[ZIEL]) == 80, soc=35, modus="Laden aus Netz")
lauf("Vorrang: Laden & Halten von Hand", lambda s: aus(s) and not starts(s) and s.spur["01:58"][:2] == ("on", "80") and ruhe(s), soc=70, merken=(um(1, 58),),
     user_events=[(um(22, 51), BIS, um(2), U), (um(22, 51, 2), HOLD, "on", U)])
lauf("Laden & Halten von Hand endet am Beginn", lambda s: len(starts(s)) == 1 and s.spur["04:58"][:2] == ("on", "60") and ruhe(s), soc=70, merken=E,
     user_events=[(um(22, 51), BIS, um(23), U), (um(22, 51, 2), HOLD, "on", U)])
lauf("Vorrang: Vollladen fällig", lambda s: aus(s) and not starts(s) and ruhe(s), soc=35, voll_vor=15 * 86400)
lauf("Vollladen wird erst um 00:30 fällig", lambda s: aus(s) and not starts(s), soc=35, voll_vor=14 * 86400 - 6000)
lauf("Vollladen fällig, Zeitfenster nach der Prüfung", lambda s: len(starts(s)) == 1 and ruhe(s), plan="02:00-05:00 60 1234567", soc=35, voll_vor=15 * 86400)
lauf("Vollladen fällig, diese Nacht ausgesetzt", lambda s: len(starts(s)) == 1 and ruhe(s), soc=35, voll_vor=15 * 86400, skip=86400)
lauf("Vollladen ausgesetzt, aber nur bis vor der Prüfzeit", lambda s: aus(s) and not starts(s), soc=35, voll_vor=15 * 86400, skip=600)
lauf("Vollladen nur erinnern", lambda s: len(starts(s)) == 1 and ruhe(s), soc=35, voll_vor=15 * 86400, full="Nur erinnern")
lauf("von Hand beendet: kein zweiter Start", lambda s: len(starts(s)) == 1 and s.spur["04:58"][0] == "off" and ruhe(s), soc=35, merken=E, user_events=[(um(1), HOLD, "off", U)])
lauf("von Hand beendet beim Laden", lambda s: len(starts(s)) == 1 and s.peak < 50 and ruhe(s), soc=35, user_events=[(um(23, 20), HOLD, "off", U)])
lauf("Ziel von Hand geändert bleibt", lambda s: ruhe(s, 90), soc=35, user_events=[(um(3), ZIEL, "90.0", U), (um(3, 0, 30), HOLD, "off", U)])
lauf("Modul nachrüsten stellt das Ziel auch zurück", lambda s: ruhe(s), soc=35, user_events=[(um(1), HOLD, "off", U), (um(1, 0, 15), ZIEL, "60", None)])
lauf("zwei Zeitfenster hintereinander", lambda s: len(starts(s)) == 2 and s.spur["00:58"][:2] == ("on", "60") and s.spur["04:58"][0] == "on" and ruhe(s),
     plan="23:00-01:00 60 1234567; 01:00-05:00 - 1234567", soc=50, merken=(um(0, 58), *E))
lauf("Stufe Aus im Halten", lambda s: s.spur["02:10"][:2] == ("off", "5") and ruhe(s), soc=50, merken=(um(2, 10),), user_events=[(um(2), STUFE, "Aus", U)])
lauf("von Hand verlängert: Stufe Aus beendet es nicht", lambda s: s.spur["04:58"][:2] == ("on", "60"), soc=50, merken=E,
     user_events=[(um(1), BIS, um(12), U), (um(2), STUFE, "Aus", U)])
lauf("Zeitfenster gelöscht beim Laden", lambda s: s.spur["23:30"][0] == "off" and s.peak < 50 and ruhe(s), soc=35, merken=(um(23, 30),), user_events=[(um(23, 15), PLAN, "", U)])
lauf("nur beobachten", lambda s: not starts(s) and len(s.log) == 1 and not s.web and ruhe(s), soc=35, stufe="Nur beobachten")
lauf("beobachten, dann Aktiv im Zeitfenster", lambda s: len(starts(s)) == 1 and ruhe(s), soc=35, stufe="Nur beobachten", user_events=[(um(0, 30), STUFE, "Aktiv", U)])
lauf("Home Assistant startet erst um 23:20", lambda s: starts(s) == [um(23, 20)] and ruhe(s), soc=35, aus=[(um(22, 55), um(23, 20))])
lauf("Neustart im Halten: Helfer kurz unbekannt", lambda s: len(starts(s)) == 1 and s.spur["04:58"][:2] == ("on", "60") and ruhe(s), soc=50, merken=E,
     user_events=[(um(2), PLAN, "unknown", None), (um(2, 3), PLAN, NACHT, None)])
lauf("Notstromreserve erst um 23:10 lesbar", lambda s: starts(s) == [um(23, 10)] and ruhe(s), soc=35, user_events=[(um(22, 52), RES, "unavailable", None), (um(23, 9, 30), RES, "5", None)])
lauf("Wochentag gilt für den Beginn (Mittwoch)", lambda s: len(starts(s)) == 1, plan="23:00-05:00 60 3", soc=50, stunden=31)
lauf("Donnerstag ab 00:20 im Fenster von Mittwoch", lambda s: len(starts(s)) == 1, plan="23:00-05:00 60 3", soc=50, t0=um(0, 20), stunden=5)
lauf("Donnerstag ab 00:20, Fenster nur donnerstags", lambda s: not s.log, plan="23:00-05:00 60 4", soc=50, t0=um(0, 20), stunden=5)
lauf("weniger als 15 Minuten übrig", lambda s: aus(s) and not starts(s), plan="22:00-23:00 60 1234567", soc=35, stunden=1)
lauf("abgeschaltet und kaputter Text", lambda s: not s.log and ruhe(s), plan="23:00-05:00 60 1234567 aus; 25:00-05:00 60 1; quatsch;; 23:00 60", soc=35)
lauf("überlappende Zeitfenster", lambda s: len(starts(s)) == 1 and s.spur["04:58"][:2] == ("on", "60") and ruhe(s), plan=NACHT + "; 00:00-02:00 80 1234567", soc=50, merken=E)
lauf("zwei Nächte", lambda s: len(starts(s)) == 2 and ruhe(s), soc=50, stunden=31)
# 1.61.2: zur Prüfzeit endet das Zeitfenster, das Vollladen stellt das Ziel auf 100 und lädt – danach stellt es das gemerkte Ziel zurück
VOLL = [(um(1, 0, 2), ZIEL, "100", None), (um(1, 0, 3), MODUS, "Laden aus Netz", None), (um(2, 5), MODUS, "Automatik", None)]
lauf("Vollladen beginnt am Ende des Zeitfensters (Ziel 90)", lambda s: s.spur["01:58"][3:] == (100, "Laden aus Netz") and ruhe(s), plan="23:00-01:00 90 1234567",
     soc=35, full="Aus", merken=(um(1, 58),), user_events=VOLL + [(um(2, 5, 1), ZIEL, "90", None)])
lauf("ebenso mit Ziel 100, das nächste Zeitfenster setzt aus", lambda s: s.spur["01:58"][3:] == (100, "Laden aus Netz") and len(starts(s)) == 1 and aus(s) == [um(1, 30)] and ruhe(s),
     plan="23:00-01:00 100 1234567; 01:30-05:00 60 1234567", soc=35, full="Aus", merken=(um(1, 58),), user_events=VOLL)
# B-236 (1.79.0): Ein Lauf „nur diesmal sperren“ endet genau zum Beginn des Zeitfensters, und der Wechselrichter ist gerade stumm: Die Entladesperre
# lässt sich nicht lösen (Merker bleibt an). Laden & Halten lehnte den Start ab, das Zeitfenster fiel aus – jetzt wartet der Zeitplan.
EINMAL = [(um(22, 50, 30), ZIEL, "100.0", U), (um(22, 51), BIS, um(23), U), (um(22, 51, 1), WERTE, json.dumps({"e": um(23).strftime("%Y-%m-%d %H:%M:%S")}), U),
          (um(22, 51, 2), HOLD, "on", U)]
lauf("Entladesperre hängt am Beginn noch: startet danach", lambda s: len(starts(s)) == 1 and um(23, 10) <= starts(s)[0] <= um(23, 20) and s.spur["22:55"][0] == "on"
     and s.spur["04:58"][:2] == ("on", "60") and ruhe(s, 100) and s.st[MARKER] == "off", soc=100, werte="", merken=(um(22, 55), *E), user_events=EINMAL,
     modbus_tot=[(um(22, 59, 55), um(23, 10))])
lauf("Entladesperre löst sich im ganzen Zeitfenster nicht: kein Start", lambda s: not starts(s) and s.st[HOLD] == "off", plan="23:00-00:30 60 1234567", soc=100, werte="",
     user_events=EINMAL, modbus_tot=[(um(22, 59, 55), um(5))], stunden=3)
lauf("Merker-Helfer gibt es nicht (Helfer noch nicht angelegt): wie bisher", lambda s: len(starts(s)) == 1 and ruhe(s), soc=35, ohne=(MARKER,))
FM = "input_text.akku_vollladen_merker"
# B-283: Der Merker des Vollladens ist beschädigt (von Hand oder von einer fremden Automation geändert): Der Zeitplan läuft wie mit leerem Merker
for art, text in (("abgeschnitten", '{"z": 80.0, "p"'), ("kein JSON", "{kaputt}"), ("Liste", '{"t":[1]}')):
    lauf(f"Merker des Vollladens {art}: hält und endet wie sonst", lambda s: len(starts(s)) == 1 and s.spur["04:58"][:2] == ("on", "60") and ruhe(s),
         soc=35, merken=(um(4, 58),), user_events=[(um(22, 52), FM, text, U)])
    lauf(f"Merker des Vollladens im Zeitfenster {art}: endet wie sonst", lambda s: len(starts(s)) == 1 and s.spur["04:58"][:2] == ("on", "60") and ruhe(s),
         soc=35, merken=(um(4, 58),), user_events=[(um(1, 30), FM, text, U)])
print(f"\n{sum(R)}/{len(R)} Abläufe ok")
sys.exit(0 if all(R) else 1)
