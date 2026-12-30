"""Ablauf-Test für blueprints/automation/fronius_akku_entlade_bremse.yaml (ohne Home Assistant).

Die Entlade-Bremse läuft zusammen mit dem echten Blueprint Laden & Halten, der Akku-Steuerung (vereinfacht) und einem Wechselrichter,
den das Schreiben der Reserve 70 s lang stört. Der Kern der Nachbildung kommt aus test_laden_halten.py. Beide Automationen schreiben
dieselbe Notstromreserve und merken sich je einen Wert von vorher – darum geht es hier (B-239, 1.79.0): Wer räumt wann auf?
Jeder Ablauf läuft zweimal: Auf dasselbe Ereignis reagiert einmal die Bremse zuerst, einmal Laden & Halten.

Wie in Home Assistant: Die obersten Variablen gelten vom Auslösen an (mode: queued), Vorlagen- und Zahlen-Auslöser mit „for“ kennen nur
trigger_variables und lösen erst nach einem „falsch“ aus; nach einem Neustart beginnt last_changed aller Entitäten neu.
Ein Name, den es in einer Vorlage nicht gibt, ist hier ein Fehler. Alle Werte sind erfunden.

Aufruf (im Repository): python3 dev/akku-steuerung/test_entlade_bremse.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Anderer oder englischer Blueprint: EB=<datei>, Laden & Halten: BP=<datei>
Vergleich mit der Fassung davor: EB_ALT=<datei> – solange Laden & Halten nichts zurückzustellen hat, müssen beide dasselbe tun
"""
import functools
import json
import math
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

DATEI = os.environ.get("EB") or os.path.join(HIER, "../../blueprints/automation/fronius_akku_entlade_bremse.yaml")
STUFE, EIN_E, MEMO, FEIN = ("input_select.akku_entlade_bremse", "input_boolean.akku_entlade_bremse_eingriff",
                            "input_text.akku_entlade_bremse_merker", "input_text.akku_entlade_bremse_werte")
ZELLE, NR, JE_MODUL, LEER = "sensor.akku_tiefste_zellspannung", "sensor.zelle_nr", "sensor.zellen_je_modul", "sensor.sprung_unten"
KALIB = "input_boolean.akku_kalibrierhilfe_eingriff"
EINGABEN = dict(cell_min_entity=ZELLE, power_entity=POWER, soc_entity=SOC, cell_min_no_entity=NR, cells_per_module_entity=JE_MODUL, last_empty_entity=LEER,
                backup_entities=[BACKUP], grid_status_entities=[], stage_entity=STUFE, active_entity=EIN_E, memo_entity=MEMO, values_entity=FEIN,
                mode_entity=MODUS, hold_entity=HOLD, hold_before_entity=VORHER, cal_active_entity=KALIB, reserve_entity=RES)

env.undefined = jinja2.StrictUndefined


def runden(v, stellen=0, art="common"):
    """round wie in Home Assistant, auch mit „ceil“ und „floor“ (der Kern kennt nur das übliche Runden)."""
    x, n = float(v), 10 ** stellen
    x = {"ceil": lambda: math.ceil(x * n) / n, "floor": lambda: math.floor(x * n) / n, "common": lambda: round(x, stellen)}[art]()
    return int(x) if stellen == 0 else x


env.filters["round"] = runden


def laden(datei, eingaben=None):
    d = yaml.load(open(datei, encoding="utf-8"), Loader=L)
    return resolve({k: v for k, v in d.items() if k != "blueprint"}, {**vorgaben(d["blueprint"]["input"]), **EINGABEN, **(eingaben or {})})


def zelle(tief=12.0):
    """Tiefste Zelle: beim Entladen unter `tief` % Ladestand 2,98 V, sonst darüber; ohne Last erholt sie sich."""
    return lambda s: 2.98 if s.leistung > 100 and s.soc < tief else 3.10 if s.soc < tief + 3 else 3.25


class E(Sim):
    MERKER_MAX = 60  # so lang ist der Helfer im Paket; zu langen Text verwirft Home Assistant und meldet es nur im Protokoll

    def __init__(self, t0, eb_zuerst=True, eb=None, merker_max=60, stufe="Aktiv", zelle=zelle(), weg=(), ohne_eb=(), leer_vor=3, merker_eb="", eingriff="off", pv=(), last=400, neuladen=(), **kw):
        """eb_zuerst: Die Bremse reagiert vor Laden & Halten auf dasselbe Ereignis; weg: Zeiträume, in denen alle byd-Sensoren nicht lesbar
        sind; ohne_eb: Entitäten der Bremse, die es nicht gibt; leer_vor: Tage seit der letzten Leer-Kalibrierung; pv: (von, bis, W);
        neuladen: Zeitpunkte, zu denen die Automationen neu geladen werden (Läufe und Schlange weg, kein „start“)."""
        self.neuladen, self.MERKER_MAX = set(neuladen), merker_max
        self.eb, self.eb_zuerst, self.zelle, self.weg, self.pv, self.LAST = eb or NEU_EB, eb_zuerst, zelle, list(weg), list(pv), last
        self.elog, self.dienste, self.eq, self.ecur, self.spaeter, self.eprev = [], [], [], None, [], {}
        self.wer, self.dran, self.leistung, self.basis, self.prev, self.gemerkt = "lh", False, 0.0, None, None, (None, None)
        super().__init__(t0, **kw)
        for e, v in {STUFE: stufe, EIN_E: eingriff, MEMO: merker_eb, FEIN: "", KALIB: "off", NR: "15", JE_MODUL: "32", LEER: "12"}.items():
            if e not in ohne_eb:
                self.set(e, v, None, init=True)
        self.attrs[LEER] = {"zeit": (t0 - timedelta(days=leer_vor)).strftime("%Y-%m-%d %H:%M:%S")}
        self.sensoren()

    def g(self, extra=None):  # die Funktionen lesen den Zustand erst beim Aufruf: einmal bauen genügt
        self.basis = self.basis or super().g({"strptime": datetime.strptime})
        return {**self.basis, **(extra or {})}

    # ---- Sensoren ----
    def sensoren(self):
        fehlt = any(a <= self.now < b for a, b in self.weg)
        for e, v in ((SOC, self.st[SOC]), (POWER, f"{self.leistung:g}"), (ZELLE, f"{self.zelle(self):.3f}")):
            self.st[e] = "unavailable" if fehlt else v
            if self.st[e] != getattr(self, "zuletzt", {}).get(e):
                self.changed[e] = self.now
        self.zuletzt = {e: self.st[e] for e in (SOC, POWER, ZELLE)}

    def wechselrichter(self):
        super().wechselrichter()
        self.leistung = float(self.st[POWER])
        for a, b, w in self.pv:
            if a <= self.now < b and self.st[STM] == "auto":
                self.soc, self.leistung = min(100, self.soc + (w + max(0, self.leistung)) / 3600 / 128), -w
                self.update_soc()
        self.sensoren()

    # ---- Auslöser der Bremse ----
    def on_state(self, e, old, new, user, parent):
        super().on_state(e, old, new, user, parent)
        for t in self.eb["triggers"]:
            if t["trigger"] == "state":
                assert not {"to", "from", "not_to"} & set(t), "Zustands-Auslöser anders als erwartet"
                if e in (t["entity_id"] if isinstance(t["entity_id"], list) else [t["entity_id"]]):
                    trig = {"id": t["id"], "entity_id": e, "to_state": St(state=new)}
                    if self.eb_zuerst:
                        self.feuer(trig)
                    else:
                        self.spaeter.append(trig)

    def tv(self):
        ctx = self.g()
        for k, v in self.eb["trigger_variables"].items():
            ctx[k] = self.render(v, ctx) if isinstance(v, str) else v
        return ctx

    def feuer(self, trig):
        ctx = self.g({"trigger": St(**trig)})
        for part in ("trigger_variables", "variables"):
            for k, v in self.eb[part].items():
                try:
                    ctx[k] = self.render(v, ctx) if isinstance(v, str) else v
                except Exception as e:
                    raise RuntimeError(f"Variable {k}: {type(e).__name__}: {e}") from e
        assert not self.eb.get("conditions"), "Bedingungen der Bremse werden hier nicht geprüft"
        if len(self.eq) + (self.ecur is not None) >= self.eb["max"]:  # Home Assistant lässt den Lauf weg, sonst geht alles weiter
            self.errors.append((self.now, "Bremse: mehr Läufe als „max“"))
            return
        self.eq.append(ctx)

    def wahr(self, t):
        if t["trigger"] == "template":
            return self.render(t["value_template"], self.tv()) is True
        if t["trigger"] == "numeric_state":
            v = self.render(t["value_template"], {**self.g(), "state": St(state=self.st[t["entity_id"]], attributes=self.attrs.get(t["entity_id"], {}))})
            return float(v) > t["above"]
        return None

    def pruefen(self):
        for trig in self.spaeter:
            self.feuer(trig)
        self.spaeter = []
        stand = [self.st.get(e) for e in (FEIN, ZELLE, MEMO, SOC, EIN_E, BACKUP, POWER)]  # davon hängen die Vorlagen der Auslöser ab
        if self.gemerkt[0] != stand:  # wie Home Assistant: nur bei einer Änderung neu rechnen
            self.gemerkt = (stand, [self.wahr(t) for t in self.eb["triggers"]])
        for i, t in enumerate(self.eb["triggers"]):
            art, wahr = t["trigger"], self.gemerkt[1][i]
            if art in ("template", "numeric_state"):
                dauer = sum(int(t["for"].get(k, 0)) * n for k, n in (("seconds", 1), ("minutes", 60)))
                if not wahr:
                    self.eprev[i] = None  # scharf
                elif i not in self.eprev:
                    self.eprev[i] = [self.now, True]  # beim Einrichten schon wahr: löst erst nach einem „falsch“ aus
                elif self.eprev[i] is None:
                    self.eprev[i] = [self.now, False]
                p = self.eprev[i]
                if p and not p[1] and (self.now - p[0]).total_seconds() >= dauer:
                    p[1] = True
                    self.feuer({"id": t["id"]})
            elif art == "time_pattern":
                if self.now.second == 0 and self.now.minute % int(str(t["minutes"]).strip("/")) == 0:
                    self.feuer({"id": t["id"]})
            elif art == "homeassistant":
                if self.now in self.neustart:
                    self.feuer({"id": t["id"]})
            else:
                assert art == "state", art

    # ---- Ablauf ----
    def bremse_schritt(self):
        self.dran = True
        try:
            self.pruefen()
        except Exception as e:
            self.errors.append((self.now, f"Bremse, Auslöser: {type(e).__name__}: {e}"))
        while self.ecur is not None or self.eq:
            if self.ecur is None:
                self.ecur = self.seq(self.eb["actions"], self.eq.pop(0))
            self.wer = "eb"
            try:
                next(self.ecur)
                return
            except (StopIteration, Stop):
                self.ecur = None
            except Exception as e:
                self.errors.append((self.now, f"Bremse: {type(e).__name__}: {e}"))
                self.ecur = None
            finally:
                self.wer = "lh"

    def check_triggers(self, prev):  # der Kern prüft hier die Auslöser von Laden & Halten, danach läuft dessen nächster Schritt
        if self.eb_zuerst:
            self.bremse_schritt()
        self.prev = self.prev or prev
        if self.now.second % 5 == 0:  # Zeit und Vorlagen von Laden & Halten nur alle 5 s (schneller, gleiche Wirkung)
            super().check_triggers(self.prev)
            self.prev = None

    def step(self):
        gleich = self.now + timedelta(seconds=1)
        if gleich in self.neustart:
            assert gleich.second % 5 == 0, "Neustart bitte auf volle 5 s legen"
            self.changed = {e: gleich for e in self.changed}
        if gleich in self.neuladen:
            self.queue, self.cur, self.tpl_prev = [], None, {}
            self.eq, self.ecur, self.spaeter, self.eprev, self.gemerkt = [], None, [], {}, (None, None)
        self.dran = False
        super().step()
        if any(a <= self.now < b for a, b in self.ha_aus):
            self.eq, self.ecur, self.spaeter, self.eprev = [], None, [], {}
        elif not self.dran:
            self.bremse_schritt()

    def action(self, step, ctx):
        if self.wer != "eb":
            return super().action(step, ctx)
        a = step["action"]
        ent = self.render((step.get("target") or {}).get("entity_id"), ctx)
        if a == "logbook.log":
            self.elog.append((self.now, " ".join(str(self.render(step["data"]["message"], ctx)).split())))
            return
        if a == "homeassistant.save_persistent_states":  # B-251
            return super().action(step, ctx)
        roh = {k: env.from_string(v).render(**ctx).strip() if isinstance(v, str) else v for k, v in (step.get("data") or {}).items()}
        self.dienste.append((self.now, a, ent, tuple(roh.items())))
        if a == "input_text.set_value":  # Home Assistant schreibt den Text, nicht das Objekt
            assert ent == MEMO and len(roh["value"]) <= 60, f"{ent}: {roh['value']}"
            if ent in self.st and len(roh["value"]) <= self.MERKER_MAX:  # fehlt der Helfer: nur eine Warnung im Protokoll
                self.set(ent, roh["value"], None, parent="eb")
            return
        if ent not in self.st:
            return
        assert (a, ent) in (("number.set_value", RES), ("input_boolean.turn_on", EIN_E), ("input_boolean.turn_off", EIN_E)), f"{a} auf {ent}"
        super().action(step, ctx)


NEU_EB = laden(DATEI)
T0 = datetime(2026, 12, 2, 20, 0, tzinfo=timezone.utc)  # volle Stunde: Die Takte (10 min, Laden & Halten 15 min) liegen auf at(10), at(15) …
U = "nutzer"
R = []


def at(m, s=0):
    return T0 + timedelta(minutes=m, seconds=s)


def merker(s):
    try:
        return json.loads(s.st[MEMO]) if s.st.get(MEMO) else {}
    except ValueError:  # beschädigt
        return {}


def lauf(name, check, minuten=90, merken=(), **kw):
    wort = sys.argv[-1].lower() if len(sys.argv) > 1 and sys.argv[-1] != "-v" else ""
    if wort not in name.lower():
        return
    for zuerst in (True, False):
        s = E(T0, eb_zuerst=zuerst, **{"soc": 12.4, "ziel": 60, "web_dauer": 4, **kw})
        s.spur = {}
        for _ in range(int(minuten * 60)):
            s.step()
            if s.now in merken:
                s.spur[(s.now - T0).total_seconds() / 60] = (s.st[RES], s.st[EIN_E], merker(s), float(s.st.get(VORHER, 0)), s.st[HOLD])
        try:
            ok = bool(check(s)) and not s.errors
        except Exception as e:  # noqa: BLE001
            ok, s.errors = False, s.errors + [(s.now, f"Prüfung: {type(e).__name__}: {e}")]
        R.append(ok)
        print(f"{'ok ' if ok else 'FEHLER'} {name} ({'Bremse' if zuerst else 'Laden & Halten'} zuerst)")
        if not ok or "-v" in sys.argv:
            zeit = lambda t: f"{int((t - T0).total_seconds() // 60)}:{int((t - T0).total_seconds() % 60):02d}"
            print("   Ende: Reserve", s.st[RES], "Eingriff", s.st.get(EIN_E), "Merker", s.st.get(MEMO) or "leer", "Laden & Halten", s.st[HOLD], "gemerkt", s.st.get(VORHER), f"Ladestand {s.soc:.1f}")
            print("   Bremse:", [(zeit(t), a.split(".")[1], e.split(".")[1], *(v for _, v in d)) for t, a, e, d in s.dienste])
            print("   Logbuch:", [(zeit(t), m[:110]) for t, m in s.elog])
            print("   Reserve:", [(zeit(t), v) for t, v in s.web], "abgelehnt:", [(zeit(t), v) for t, v in s.abgelehnt][:6])
            print("   Laden & Halten:", [(zeit(t), (m or "")[:90]) for t, _, m in s.notes])
            print("   Spur:", s.spur, "Fehler:", [(zeit(t), m) for t, m in s.errors][:3])


def ruhe(s, reserve="5"):  # alles aufgeräumt
    return s.st[RES] == reserve and s.st[EIN_E] == "off" and s.st[MEMO] == "" and float(s.st[VORHER]) == 0 and s.st[HOLD] == "off"


def bremst(s):  # Eingriff steht, und die Bremse kennt die richtige Reserve von vorher
    return s.st[EIN_E] == "on" and merker(s)["v"] == 5 and s.st[RES] == str(merker(s)["g"]) and float(s.st[RES]) >= s.soc


def eb_web(s, wert=None):  # Schreiben der Reserve durch die Bremse
    return [t for t, a, _, d in s.dienste if a == "number.set_value" and wert in (None, int(float(dict(d)["value"])))]


def sagt(s, muster):
    return [t for t, m in s.elog if re.search(muster, m)]


def bremst_mal(s):
    return len(sagt(s, "^(bremst|brakes)"))


def halten(ab, bis, aus=None, ziel=None):
    """Laden & Halten von Hand ein (bis Uhrzeit) und vielleicht wieder aus."""
    return [*([(at(ab), ZIEL, f"{ziel:.1f}", U)] if ziel else []), (at(ab), BIS, at(bis), U), (at(ab, 1), HOLD, "on", U), *([(aus, HOLD, "off", U)] if aus else [])]


print("Blueprint:", os.path.basename(DATEI), "+", os.path.basename(BP))
# (h) Die Bremse allein: Ab 12 % sinkt die Zelle unter 3,00 V, die Reserve geht von 5 auf 12. Die Sonne lädt ab Minute 40, bei 15 % löst sie.
lauf("allein: bremst und löst", lambda s: s.spur[30][:2] == ("12", "on") and s.spur[30][2]["v"] == 5 and len(eb_web(s, 12)) == 1 and len(eb_web(s, 5)) == 1
     and at(8) < eb_web(s, 12)[0] < at(11) and at(40) < eb_web(s, 5)[0] < at(60) and ruhe(s) and sagt(s, "bremst|brakes") and sagt(s, "gelöst|released"),
     merken=(at(30),), pv=((at(40), at(80), 1500),), minuten=80)
# Den Merker leert erst der Takt, wenn die Reserve 5 min unverändert steht; genau im Takt umgestellt, löst die Bremse trotzdem nur einmal
lauf("allein: lange gehalten, dann Stufe „Aus“", lambda s: s.spur[30][:2] == ("12", "on") and s.spur[42][:2] == ("5", "off") and s.spur[42][2]["v"] == 5 and ruhe(s) and len(sagt(s, "gelöst|released")) == 1,
     merken=(at(30), at(42)), user_events=[(at(40), STUFE, "Aus", U)], minuten=55)
lauf("allein: byd-Sensoren 40 s weg, Bremse bleibt", lambda s: bremst(s) and len(eb_web(s)) == 1, weg=((at(30), at(30, 40)), (at(39, 50), at(40, 20))), minuten=60)
lauf("allein: nur beobachten: ein Eintrag, schreibt nichts", lambda s: len(sagt(s, "nur beobachtet|observed only")) == 1 and not s.dienste and s.st[RES] == "5", stufe="Nur beobachten", minuten=60)
lauf("allein: Leer-Kalibrierung fällig: lässt leer laufen", lambda s: len(s.elog) == 1 and not s.dienste, leer_vor=20, minuten=60)
lauf("allein: Home Assistant 2 min aus, Bremse bleibt", lambda s: bremst(s) and len(eb_web(s)) == 1, ha_aus=((at(30), at(32)),), minuten=60)

# (a) Bremse hob 5 → 12, Laden & Halten startet, merkt sich 12 und lädt. Beim Laden ausgeschaltet, schreibt es erst nach dem Umschalten des
# Wechselrichters seine 12 zurück – bis 1.78 hatte die Bremse da schon auf 5 aufgeräumt und ihren Merker geleert, und die 12 blieben stehen.
# In diesen Abläufen sinkt die Zelle nur in den ersten 25 Minuten unter die Schwelle: So bleibt am Ende stehen, was aufgeräumt wurde.
EINMAL = dict(zelle=lambda s: zelle()(s) if s.now < at(25) else 3.2)
MERKT = lambda s: s.spur[35][1:4] == ("off", {**s.spur[35][2], "v": 5, "g": 12}, 12.0)  # beim Laden: Beide haben gemerkt
for aus, name in ((at(40, 20), "beim Laden"), (at(39, 40), "20 s vor dem Takt"), (at(40), "genau im Takt"), (at(44, 50), "10 s vor dem Takt von Laden & Halten"), (at(30, 3), "2 s nach dem Einschalten")):
    lauf(f"Laden & Halten {name} ausgeschaltet: Reserve wieder 5", lambda s, aus=aus: (aus < at(35) or MERKT(s)) and ruhe(s) and eb_web(s, 5) and aus < eb_web(s, 5)[0] <= aus + timedelta(minutes=15)
         and len(eb_web(s, 5)) == 1 and sagt(s, "aufgeräumt|cleaned up"), **EINMAL, user_events=halten(30, 300, aus), merken=(at(35),))
lauf("Laden & Halten beim Halten ausgeschaltet: Reserve wieder 5", lambda s: s.spur[60][0] == "14" and s.spur[60][3] == 12 and ruhe(s), **EINMAL, user_events=halten(30, 300, at(61, 10), 14), merken=(at(60),))
lauf("ausgeschaltet, 10 s später wieder ein, dann Ende nach Uhrzeit: Reserve wieder 5", ruhe, **EINMAL, user_events=[*halten(30, 60, at(40, 20)), (at(40, 30), HOLD, "on", U)])
lauf("ausgeschaltet, 60 s später wieder ein, dann ausgeschaltet: Reserve wieder 5", ruhe, **EINMAL, user_events=[*halten(30, 300, at(40, 20)), (at(41, 20), HOLD, "on", U), (at(55), HOLD, "off", U)])
lauf("ausgeschaltet und gleich Stufe der Bremse auf „Aus“: Reserve wieder 5", lambda s: ruhe(s) and s.st[STUFE] == "Aus", **EINMAL, user_events=[*halten(30, 300, at(40, 20)), (at(40, 25), STUFE, "Aus", U)])
lauf("Stromausfall beim Laden: Reserve wieder 5", ruhe, **EINMAL, user_events=[*halten(30, 300), (at(40, 20), BACKUP, "on", None), (at(50), BACKUP, "off", None)], eingaben={"backup_entities": [BACKUP]})
# (b) Ende nach Uhrzeit: Laden & Halten stellt zuerst zurück und schaltet dann aus – die Bremse räumt sofort auf wie bisher
for bis in (45, 50):
    lauf(f"Ende nach Uhrzeit beim Laden (Minute {bis}): räumt gleich auf", lambda s, bis=bis: MERKT(s) and ruhe(s) and at(bis) < eb_web(s, 5)[0] < at(bis + 5), **EINMAL, user_events=halten(30, bis), merken=(at(35),))
lauf("Ende nach Uhrzeit beim Halten: räumt gleich auf", lambda s: ruhe(s) and at(60) < eb_web(s, 5)[0] < at(62), **EINMAL, user_events=halten(30, 60, ziel=14))
# (c) Web-Zugang weg, wenn Laden & Halten zurückschreiben will
for art, ereignisse in (("beim Laden aus", halten(30, 300, at(60, 20))), ("beim Halten aus", halten(30, 300, at(60, 20), 14)), ("Ende nach Uhrzeit beim Halten", halten(30, 60, ziel=14))):
    for dauer in (2, 40):
        lauf(f"{art}, Web-Zugang {dauer} min weg: Reserve wieder 5", ruhe, **EINMAL, user_events=ereignisse, web_tot=((at(60), at(60 + dauer)),), minuten=150)
# Reserve steht schon auf 5 (Ziel 5 %), Laden & Halten hat aber noch 12 gemerkt und kommt erst später zum Schreiben: Der Merker der Bremse
# darf nicht als erledigt gelten
lauf("Ziel 5 %, Web-Zugang beim Ausschalten weg: Merker der Bremse bleibt, Reserve wieder 5", lambda s: s.spur[72][0] == "5" and s.spur[72][3] == 12 and s.spur[72][2] and ruhe(s),
     **EINMAL, user_events=halten(30, 300, at(68), 5), web_tot=((at(67), at(74)),), merken=(at(72),), minuten=120)

# (d) Laden & Halten hält bei 20 %, die Zelle liegt beim Entladen schon unter der Schwelle, der Akku hat noch etwas mehr als 20 %. Beim
# Ausschalten merkte sich die Bremse bis 1.78 die 20 als „vorher“; danach schrieb Laden & Halten 5, und der Eingriff war wirkungslos.
BEI20 = dict(soc=20.9, zelle=zelle(25), minuten=60)
FALSCH = lambda s: [d for _, a, _, d in s.dienste if a == "input_text.set_value" and '"v": 5,' not in dict(d)["value"] and dict(d)["value"]]
lauf("hält bei 20 %, ausgeschaltet: kein Eingriff mit falschem „vorher“, bremst danach", lambda s: not FALSCH(s) and bremst(s) and at(8) < eb_web(s)[0] <= at(10, 5),
     user_events=halten(1, 300, at(8), 20), **BEI20)
lauf("hält bei 20 %, Web-Zugang 2 min weg: bremst danach", lambda s: not FALSCH(s) and bremst(s) and at(15) < eb_web(s)[0] <= at(20, 5), user_events=halten(1, 300, at(8), 20), web_tot=((at(8), at(10, 30)),), **BEI20)
lauf("hält bei 20 %, Ende nach Uhrzeit: bremst danach", lambda s: not FALSCH(s) and bremst(s) and eb_web(s)[0] < at(14), user_events=halten(1, 12, ziel=20), **BEI20)
# Die Zelle sinkt erst nach dem Ausschalten unter die Schwelle: Der Auslöser „tief“ kommt, solange noch gesperrt ist, und nicht wieder – der Takt holt es nach
lauf("Zelle sinkt, während Laden & Halten noch zurückstellt: der Takt bremst danach", lambda s: not FALSCH(s) and bremst(s) and at(15) < eb_web(s)[0] <= at(20, 5), user_events=halten(1, 300, at(8), 20),
     web_tot=((at(8), at(14)),), soc=20.9, zelle=lambda s: 2.98 if s.now > at(10, 30) and s.leistung > 100 else 3.1, minuten=60)
lauf("dasselbe, nur beobachten: Eintrag kommt trotzdem", lambda s: len(sagt(s, "nur beobachtet|observed only")) == 1 and not s.dienste, user_events=halten(1, 300, at(8), 20), stufe="Nur beobachten",
     web_tot=((at(8), at(14)),), soc=20.9, zelle=lambda s: 2.98 if s.now > at(10, 30) and s.leistung > 100 else 3.1, minuten=60)

# (d2) Die Zelle ist auch nach Laden & Halten noch tief: Die Bremse greift wieder ein, bevor aufgeräumt ist. Sie muss sich weiter die 5 merken
# und nicht die eigenen 12 – sonst blieben die nach dem Lösen für immer stehen. Ab Minute 120 lädt die Sonne, die Bremse löst.
TIEF = dict(zelle=lambda s: zelle(12 if s.now < at(30) else 14)(s), pv=((at(120), at(200), 1500),), minuten=200)
NIE12 = lambda s: not FALSCH(s) and any(a > at(31) for a in eb_web(s)) and ruhe(s)
for aus in (at(31), at(33, 20), at(36), at(38, 40)):
    lauf(f"Zelle bleibt tief, beim Laden ausgeschaltet nach {(aus - at(30)).total_seconds():.0f} s: am Ende Reserve 5", NIE12, user_events=halten(30, 300, aus), **TIEF)
for m in (61, 65, 69):
    lauf(f"Zelle bleibt tief, beim Halten ausgeschaltet (Minute {m}): am Ende Reserve 5", NIE12, user_events=halten(30, 300, at(m, 10), 14), **TIEF)
lauf("Zelle bleibt tief, Ende nach Uhrzeit, Web-Zugang dabei 2 min weg: am Ende Reserve 5", NIE12, user_events=halten(30, 60, ziel=14), web_tot=((at(60), at(62)),), **TIEF)
# Das neue Bremsen misslingt (Web-Zugang weg): Der offene Merker von davor bleibt, das Aufräumen holt es nach
lauf("Zelle bleibt tief, das neue Bremsen misslingt: offener Merker bleibt, am Ende Reserve 5", lambda s: sagt(s, "ließ sich nicht|could not be set") and NIE12(s), user_events=halten(30, 300, at(33, 20)),
     web_tot=((at(33, 50), at(38)),), **TIEF)

# (d3) Wettläufe: Die Variablen gelten vom Auslösen an, ein wartender Lauf rechnet mit alten Werten
for s0 in (56, 57, 58, 59):
    lauf(f"bremst um 9:{s0}, der Takt wartet schon: Merker bleibt, löst auf 5", lambda s, s0=s0: at(9, s0) <= eb_web(s)[0] < at(10, 3) and s.spur[30][:2] == ("12", "on") and s.spur[30][2]["v"] == 5
         and len(sagt(s, "bremst|brakes")) == 1 and ruhe(s),
         zelle=lambda s, s0=s0: 2.98 if s.leistung > 100 and s.now >= at(8, s0) and s.now < at(40) else 3.2, merken=(at(30),), pv=((at(40), at(100), 1500),), minuten=100)
for dauer in (4, 12):
    for x in (0, 1, 3, dauer - 1, dauer + 1):
        lauf(f"Laden & Halten startet {x} s nach dem Takt, der gerade aufräumt (Schreiben {dauer} s): Reserve wieder 5", ruhe, web_dauer=dauer,
             **EINMAL, user_events=[*halten(30, 300, at(45)), (at(50, x), HOLD, "on", U), (at(55), HOLD, "off", U)], minuten=100)
for x in (0, 1, 3, 5):
    lauf(f"Laden & Halten startet {x} s nach dem Lösen (Stufe „Aus“): Reserve wieder 5", ruhe, user_events=[(at(30), STUFE, "Aus", U), (at(29), ZIEL, "60.0", U), (at(29), BIS, at(300), U),
         (at(30, x), HOLD, "on", U), (at(55), HOLD, "off", U)], minuten=100)

# (e) Die Automation Laden & Halten ist ausgeschaltet, ihr Merker hängt: Nach 30 Minuten wirkt alles wie ohne ihn
HAENGT = dict(user_events=halten(30, 300, at(38), 14), auto_aus=((at(34), at(900)),))
lauf("Automation Laden & Halten aus: räumt nach 30 min auf", lambda s: s.spur[66][:1] == ("12",) and at(68) <= eb_web(s, 5)[0] <= at(70, 5) and s.st[RES] == "5" and s.spur[150][2]["v"] == 5 and s.st[MEMO] == "" and float(s.st[VORHER]) == 12,
     merken=(at(66), at(150)), minuten=165, **{**HAENGT, "zelle": lambda s: zelle()(s) if s.now < at(25) else 3.2})  # der Merker bleibt, bis Laden & Halten 2 h aus ist
lauf("Automation Laden & Halten aus: bremst danach wieder", lambda s: bremst(s) and len(eb_web(s, 5)) == 1 and len(eb_web(s, 12)) == 2, minuten=80, **HAENGT)
lauf("Automation aus beim Halten bei 20 %: bremst nach 30 min", lambda s: s.st[EIN_E] == "on" and at(38) <= eb_web(s)[0] <= at(40, 5) and float(s.st[RES]) > 20, user_events=halten(1, 300, at(8), 20), auto_aus=((at(7), at(900)),),
     soc=24.5, zelle=zelle(25), minuten=60)

# Seine gemerkte Reserve hängt schon lange, der Nutzer hat 5 eingestellt: Das gilt, nicht die alte 12
lauf("Merker von Laden & Halten hängt seit Tagen: bremst und löst auf die jetzige Reserve", lambda s: s.spur[190][:2] == ("12", "on") and s.spur[190][2]["v"] == 5 and s.st[RES] == "5" and s.st[EIN_E] == "off" and s.st[MEMO] == "",
     vorher=12.0, auto_aus=((T0 - timedelta(hours=1), at(900)),), zelle=lambda s: 3.2 if s.now < at(130) or s.now >= at(195) else zelle(40)(s), last=150, soc=14.4, merken=(at(190),), pv=((at(195), at(260), 1500),), minuten=280)

# (e2) Die angehobene Reserve kommt noch einmal zurück, nachdem schon aufgeräumt schien (1.79.0, zweiter Schritt)
SONNE = lambda a, b: ((at(a), at(b), 1500),)
for dauer in (70, 110):
    lauf(f"Reserve kommt erst nach {dauer} s an: bremst und löst", lambda s: bremst_mal(s) == 1 and not sagt(s, "ließ sich nicht|could not be set") and ruhe(s), web_dauer=dauer, zelle=lambda s: zelle()(s) if s.now < at(40) else 3.2, pv=SONNE(40, 100), minuten=120)
lauf("Reserve kommt erst nach 150 s an, die Bremse hat schon aufgegeben: am Ende 5", lambda s: sagt(s, "ließ sich nicht|could not be set") and ruhe(s), web_dauer=150, **EINMAL, pv=SONNE(60, 120), minuten=150)
lauf("ebenso bei offenem Merker: am Ende 5", ruhe, web_dauer=150, zelle=lambda s: zelle(12 if s.now < at(30) else 14)(s) if s.now < at(60) else 3.2, user_events=halten(30, 300, at(33, 20)), pv=SONNE(120, 200), minuten=230)
lauf("Automationen neu geladen, die Reserve kommt erst nach dem nächsten Takt an: am Ende 5", ruhe, web_dauer=30, neuladen=(at(9, 53),), zelle=lambda s: 2.98 if s.leistung > 100 and at(8, 50) <= s.now < at(40) else 3.2, pv=SONNE(60, 120), minuten=150)
for dauer, aus in ((4, 3), (12, 8), (40, 30)):
    lauf(f"Laden & Halten kurz ein und nach {aus - 1} s wieder aus, während aufgeräumt wird (Schreiben {dauer} s): am Ende 5", ruhe, web_dauer=dauer, **EINMAL,
         user_events=[*halten(30, 300, at(45)), (at(50, 1), HOLD, "on", U), (at(50, aus), HOLD, "off", U)], minuten=150)
    lauf(f"Laden & Halten kurz ein und nach {aus - 1} s wieder aus, während gelöst wird (Schreiben {dauer} s): am Ende 5", ruhe, web_dauer=dauer,
         user_events=[(at(29), ZIEL, "60.0", U), (at(29), BIS, at(300), U), (at(30), STUFE, "Aus", U), (at(30, 1), HOLD, "on", U), (at(30, aus), HOLD, "off", U)], minuten=150)
# Neu gebremst wird bei offenem Merker (12 → 14), in diesen Sekunden startet Laden & Halten und merkt sich noch die 12
for x in (-1, 0, 1, 2, 3, 4, 6):
    lauf(f"Laden & Halten startet {x} s nach dem neuen Bremsen: am Ende 5", ruhe, zelle=lambda s: zelle(12 if s.now < at(30) else 30)(s) if s.now < at(60) else 3.2, pv=SONNE(150, 230), minuten=320,
         user_events=[*halten(30, 300, at(35)), (at(36, 1 + x), HOLD, "on", U), (at(60), HOLD, "off", U)])
lauf("Ein Bremslauf wartet hinter dem Aufräumen, Laden & Halten beginnt inzwischen: am Ende 5", ruhe, zelle=lambda s: 2.98 if s.leistung > 100 and (s.now < at(30) or at(39, 10) <= s.now < at(60)) else 3.2, pv=SONNE(150, 230),
     user_events=[*halten(30, 300, at(38, 20)), (at(40, 40), HOLD, "on", U), (at(60), HOLD, "off", U)], web_tot=((at(38, 50), at(41, 59)),), minuten=320)
# Der wartende Takt kennt nur den Merker des misslungenen Bremsens
WIEDER = dict(zelle=lambda s: zelle(12 if s.now < at(30) else 30)(s) if s.now < at(100) else 3.2, pv=SONNE(120, 200), minuten=280)
for bis in (at(40, 5), at(41, 5)):
    lauf(f"Neues Bremsen misslingt bis {bis:%M:%S}, der Takt wartet dabei: am Ende 5", ruhe, user_events=halten(30, 300, at(38, 5)), web_tot=((at(38, 50), bis),), **WIEDER)
lauf("ohne Laden & Halten: Lösen und neues Bremsen misslingen: am Ende 5", ruhe, zelle=lambda s: 2.98 if s.leistung > 100 and s.now < at(100) else 3.2, pv=((at(30), at(48, 55), 1500), *SONNE(120, 200)), web_tot=((at(40), at(50, 5)),), minuten=280)
# Laden & Halten schreibt erst nach über 30 Minuten zurück
lauf("Ziel 5 %, Web-Zugang 34 min weg: am Ende 5", ruhe, **EINMAL, user_events=halten(30, 300, at(68), 5), web_tot=((at(67), at(101)),), minuten=200)
lauf("Automation Laden & Halten 45 min aus und wieder ein: am Ende 5", ruhe, **EINMAL, user_events=halten(30, 300, at(62), 5), auto_aus=((at(61), at(106)),), minuten=200)
lauf("Web-Zugang 38 min weg, die Zelle ist wieder tief: am Ende 5", ruhe, zelle=lambda s: zelle(12 if s.now < at(30) else 18)(s) if s.now < at(200) else 3.2, user_events=halten(30, 300, at(61, 10), 14),
     web_tot=((at(61), at(99)),), pv=((at(50), at(97), 420), *SONNE(200, 260)), minuten=300)
# Der Nutzer stellt die Reserve im Eingriff selbst um: Sein Wert bleibt, und der Merker ist bald leer. Später darf er auch genau den Wert der Bremse wählen
VONHAND = dict(pv=SONNE(60, 160), zelle=lambda s: zelle()(s) if s.now < at(100) else 3.2)
for wert in ("5", "8", "20"):
    lauf(f"Nutzer stellt im Eingriff auf {wert}: bleibt", lambda s, wert=wert: ruhe(s, wert), user_events=[(at(30), RES, wert, U)], minuten=130, **VONHAND)
lauf("Der Takt leert den erledigten Merker und bremst im selben Lauf", lambda s: [t for t, x in s.elog if re.match("bremst|brakes", x)][0] <= at(10, 10) and s.spur[12][2]["v"] == 5,
     merker_eb='{"v": 5, "g": 20, "t": %d}' % (T0.timestamp() - 3600), zelle=lambda s: 3.2 if s.now < at(9, 30) else zelle()(s), merken=(at(12),), minuten=15)
lauf("Nutzer stellt im Eingriff auf 20 und Stunden später auf 12: bleibt 12", lambda s: s.spur[130][2] == {} and ruhe(s, "12"), user_events=[(at(30), RES, "20", U), (at(200), RES, "12", U)], merken=(at(130),), minuten=300, **VONHAND)

# (e3) B-263 (1.79.6): Bis 1.79.5 bremste sie danach bis zum nächsten Laden nicht mehr. Jetzt gilt der neue Wert als „vorher“, und bei tiefer Zelle
# greift sie nach spätestens 11 Minuten neu ein. Die Zelle bleibt bis Minute 100 tief, ab Minute 120 lädt die Sonne.
UMGESTELLT = dict(pv=SONNE(120, 200), zelle=lambda s: zelle(13)(s) if s.now < at(100) else 3.2, minuten=220)
WIEDER_AN = lambda s, ab, wert: any(ab < t <= ab + timedelta(minutes=11) for t in eb_web(s)) and s.spur[60][:2] == ("12", "on") and s.spur[60][2]["v"] == int(wert)
for wert in ("5", "8"):
    lauf(f"Reserve im Eingriff auf {wert} gestellt: bremst wieder und löst auf {wert}", lambda s, wert=wert: WIEDER_AN(s, at(30), wert) and bremst_mal(s) == 2 and len(sagt(s, "umgestellt|changed")) == 1 and ruhe(s, wert),
         user_events=[(at(30), RES, wert, U)], merken=(at(60),), **UMGESTELLT)
lauf("Reserve zweimal umgestellt: jedes Mal, am Ende gilt der letzte Wert", lambda s: WIEDER_AN(s, at(45), "6") and bremst_mal(s) == 3 and ruhe(s, "6"),
     user_events=[(at(30), RES, "8", U), (at(45), RES, "6", U)], merken=(at(60),), **UMGESTELLT)
lauf("Reserve umgestellt, Home Assistant startet neu: bremst wieder", lambda s: WIEDER_AN(s, at(33), "8") and ruhe(s, "8"), user_events=[(at(30), RES, "8", U)], ha_aus=((at(30, 5), at(33)),), merken=(at(60),), **UMGESTELLT)
lauf("Reserve umgestellt, Web-Zugang dann 15 min weg: bremst danach wieder", lambda s: s.spur[60][:2] == ("11", "on") and s.spur[60][2]["v"] == 8 and at(45) < eb_web(s, 11)[0] <= at(51) and sagt(s, "ließ sich nicht|could not be set") and ruhe(s, "8"),
     user_events=[(at(30), RES, "8", U)], web_tot=((at(30, 30), at(45)),), merken=(at(60),), **UMGESTELLT)
lauf("Reserve umgestellt, bremst wieder, dann Laden & Halten: am Ende 8", lambda s: ruhe(s, "8"), user_events=[(at(30), RES, "8", U), *halten(60, 300, at(80))], **UMGESTELLT)
lauf("Reserve im Eingriff auf 20 gestellt: nichts zu tun, bleibt 20", lambda s: len(eb_web(s)) == 1 and ruhe(s, "20"), user_events=[(at(30), RES, "20", U)], **UMGESTELLT)
lauf("Reserve umgestellt, Zelle nicht mehr tief: bleibt so", lambda s: len(eb_web(s)) == 1 and ruhe(s, "8"), user_events=[(at(30), RES, "8", U)], **{**UMGESTELLT, "zelle": lambda s: zelle(13)(s) if s.now < at(30) else 3.2})
lauf("Reserve umgestellt, gleich danach Stufe „Aus“: bleibt so", lambda s: len(eb_web(s)) == 1 and ruhe(s, "8"), user_events=[(at(30), RES, "8", U), (at(30, 30), STUFE, "Aus", U)], **UMGESTELLT)
lauf("Reserve 40 s falsch gelesen, auch über den Takt: kein zweites Mal", lambda s: len(eb_web(s, 12)) == 1 and s.spur[60][2]["v"] == 5 and ruhe(s), user_events=[(at(39, 40), RES, "5", None), (at(40, 20), RES, "12", None)],
     merken=(at(60),), **UMGESTELLT)
lauf("Reserve 6 min nicht lesbar: Eingriff bleibt, kein zweites Mal", lambda s: len(eb_web(s, 12)) == 1 and s.spur[60][:2] == ("12", "on") and s.spur[60][2]["v"] == 5 and ruhe(s),
     user_events=[(at(36), RES, "unavailable", None), (at(42), RES, "12", None)], merken=(at(60),), **UMGESTELLT)

# (f) Neustart von Home Assistant dazwischen: Laden & Halten holt das Zurückschreiben beim Start nach
for aus in ((at(40, 21), at(42)), (at(40, 40), at(41, 30)), (at(40, 22), at(90))):
    lauf(f"Neustart nach dem Ausschalten, {(aus[1] - aus[0]).total_seconds() / 60:.0f} min aus: Reserve wieder 5", ruhe, **EINMAL, user_events=halten(30, 300, at(40, 20)), ha_aus=(aus,), minuten=120)
lauf("Neustart, dann Web-Zugang noch 10 min weg: Reserve wieder 5", ruhe, **EINMAL, user_events=halten(30, 300, at(60, 20), 14), ha_aus=((at(60, 21), at(62)),), web_tot=((at(60), at(72)),), minuten=120)
lauf("Neustart beim Laden, Ende währenddessen: Reserve wieder 5", ruhe, **EINMAL, user_events=halten(30, 45), ha_aus=((at(44), at(47)),), minuten=90)

# (g) Helfer fehlt oder ist falsch eingetragen: wie bisher (räumt sofort auf)
FEHLT = laden(DATEI, {"hold_before_entity": "input_number.gibt_es_nicht"})
lauf("Helfer fehlt: bremst und löst wie bisher", lambda s: s.spur[30][:2] == ("12", "on") and ruhe(s), eb=FEHLT, merken=(at(30),), pv=((at(40), at(80), 1500),), minuten=80)
lauf("Helfer fehlt: räumt beim Ausschalten sofort auf wie bisher", lambda s: at(40, 20) <= eb_web(s, 5)[0] <= at(40, 22) and s.st[MEMO] == "" and s.st[EIN_E] == "off", eb=FEHLT, user_events=halten(30, 300, at(40, 20)))
lauf("Schalter Laden & Halten gibt es nicht: bremst wie bisher", lambda s: bremst(s), eb=laden(DATEI, {"hold_entity": "input_boolean.gibt_es_nicht"}), vorher=12.0, minuten=60, auto_aus=((T0, at(900)),))


# ---------- Vergleich mit der Fassung davor ----------
# B-253 (1.79.4): Lässt sich der Merker nicht schreiben, greift die Bremse nicht ein und sagt es einmal
OHNE = lambda s: s.st[RES] == "5" and not eb_web(s) and len(sagt(s, "^(Achtung: bremst nicht|Warning: not braking)")) == 1 and not bremst_mal(s)
lauf("Merker-Helfer fehlt: greift nicht ein und sagt es", OHNE, ohne_eb=(MEMO,), minuten=59)
lauf("Merker-Helfer zu kurz: greift nicht ein und sagt es", OHNE, merker_max=20, minuten=59)
lauf("Eingriff-Helfer fehlt: greift nicht ein und sagt es", OHNE, ohne_eb=(EIN_E,), minuten=59)
# Geht der Merker im Eingriff verloren, löst sie trotzdem. Die Reserve von vorher kennt dann niemand: Sie bleibt stehen, und das Logbuch sagt es
for art, text in (("beschädigt", '{"v": 5, "g"'), ("geleert", ""), ("kein JSON", "{kaputt}")):
    lauf(f"Merker im Eingriff {art}: löst und nennt, was von Hand zu tun ist", lambda s: s.spur[30][:2] == ("12", "on") and s.spur[45][1] == "on" and s.st[EIN_E] == "off" and s.st[RES] == "12"
         and s.st[MEMO] == "" and len(sagt(s, "^(gelöst|released)")) == 1 and len(sagt(s, "von Hand einstellen|set it by hand")) == 1,
         user_events=[(at(35), MEMO, text, U)], merken=(at(30), at(45)), pv=((at(50), at(90), 1500),), minuten=90)
# … und Laden & Halten übernimmt: Es stellt am Ende die angehobene Reserve wieder ein, der Hinweis darf nicht fehlen
lauf("Merker im Eingriff verloren, dann Laden & Halten: Hinweis kommt trotzdem", lambda s: len(sagt(s, "(Nach Laden & Halten bitte|After charge & hold, please)")) == 1 and s.st[EIN_E] == "off",
     user_events=[(at(35), MEMO, "", U)] + halten(40, 300, at(80)), minuten=120)
# Die Zelle war schon beim Einrichten tief: Nur der Takt sieht es, und auch er sagt es, einmal je Stunde
lauf("Merker-Helfer fehlt, Zelle schon tief: der Takt sagt es stündlich", lambda s: s.st[RES] == "5" and len(sagt(s, "^(Achtung: bremst nicht|Warning: not braking)")) == 2, ohne_eb=(MEMO,), zelle=lambda s: 2.95, minuten=125)
# Ohne den Helfer „Eingriff“ bleibt der Merker leer: Sonst räumte der Takt eine Reserve weg, die jemand selbst auf diesen Wert stellt
lauf("Eingriff-Helfer fehlt: Merker bleibt leer, eine Reserve von Hand bleibt", lambda s: s.st[MEMO] == "" and s.st[RES] == "12", ohne_eb=(EIN_E,), user_events=[(at(35), RES, "12", U)], minuten=90)
# Beschädigter Merker ohne Eingriff: Der Takt leert ihn („Reserve nachführen“ wartet sonst darauf), danach bremst sie wie sonst
lauf("beschädigter Merker ohne Eingriff: geleert, bremst dann richtig", lambda s: s.spur[11][2] == {} and s.st[MEMO].startswith('{"v": 5, "g": 12,') and bremst(s),
     merker_eb='{"v": 7, "g"', merken=(at(11),), zelle=lambda s: 3.2 if s.now < at(12) else zelle()(s), minuten=30)


def spur(s):
    """Was ankommt: Reserve, Eingriff und Logbuch. Ohne den Merker (den leert seit 1.79.0 erst der Takt) und ohne Doppeltes: Zwei Läufe
    hintereinander schrieben und meldeten in der Fassung davor dasselbe noch einmal."""
    einmal = lambda L: [x for i, x in enumerate(L) if not (i and x[1:] == L[i - 1][1:])]
    return (einmal([x for x in s.dienste if x[2] != MEMO]), [] if os.path.basename(DATEI).endswith("_en.yaml") else einmal(s.elog), einmal(s.web), einmal(s.modbus),
            {k: v for k, v in s.st.items() if k != MEMO})


def zustand(saat, eb):
    """Ein zufälliger Zustand (Laden & Halten hat nichts zurückzustellen, läuft gerade oder ist über 30 min aus) und ein Auslöser; dann 3 min laufen lassen."""
    r = random.Random(saat)
    halten_an = r.random() < 0.12
    reserve = r.choice([5, 5, 7, 12, 14, 20, "unavailable"])
    g_ = r.choice([12, 14, 20])
    vor = r.choice([3600, 5 * 86400])
    s = E(T0 - timedelta(seconds=30), eb=eb, eb_zuerst=r.random() < 0.5, soc=r.choice([5.2, 11.4, 12.0, 14.6, 15.0, 17.2, 20.4, 24.9, 25.0, 28.0, 31.0]), reserve=reserve if reserve != "unavailable" else 5,
          stufe=r.choice(["Aktiv"] * 4 + ["Nur beobachten", "Aus"]), leer_vor=r.choice([3, 3, 13, 14, 40]), last=r.choice([0, 90, 150, 400, 400, 2500]),
          merker_eb=r.choice(["", "", '{"v": 5, "g": %d, "t": %d}' % (g_, T0.timestamp() - vor), '{"v": 7, "g": %d, "t": %d}' % (g_, T0.timestamp() - vor)]),
          eingriff=r.choice(["off", "off", "off", "off", "on"]), zelle=(lambda u: lambda s: u)(r.choice([2.6, 2.95, 2.95, 2.999, 2.999, 3.0, 3.05, 3.2, 0.0])), weg=((T0 - timedelta(seconds=40), at(20)),) if r.random() < 0.1 else (),
          vorher=r.choice([0.0, 0.0, 5.0, 12.0]) if halten_an else r.choice([0.0, 0.0, 12.0]), auto_aus=((T0 - timedelta(hours=1), at(900)),), web_dauer=r.choice([0, 4, 45]),
          web_tot=((T0 - timedelta(hours=1), at(900)),) if r.random() < 0.1 else (), modus=r.choice(["Automatik"] * 10 + ["Laden aus Netz", "Entladen"]), ziel=60)
    if reserve == "unavailable":
        s.wechselrichter = lambda: None
        s.st[RES] = "unavailable"
    s.verloren = s.st[EIN_E] == "on" and s.st[MEMO] == ""  # seit 1.79.4 gewollt anders (B-253)
    s.fremd = s.st[EIN_E] == "on" and merker(s).get("g", s.st[RES]) not in (s.st[RES], int(float(s.st[RES])) if s.st[RES] != "unavailable" else None)  # seit 1.79.6 (B-263)
    if saat >= 5000 and reserve != "unavailable":  # im Eingriff umgestellt (B-263): Merker nennt eine andere Reserve
        s.st[EIN_E], s.st[MEMO] = "on", '{"v": 5, "g": %d, "t": %d}' % (r.choice([x for x in (8, 12, 14, 20) if x != reserve]), T0.timestamp() - vor)
        s.fremd, s.verloren = True, False
    s.st[HOLD] = "on" if halten_an else "off"
    s.changed[HOLD] = T0 - timedelta(seconds=r.choice([10, 7200]) if halten_an or float(s.st[VORHER]) == 0 else r.choice([1810, 7200]))
    s.changed[RES] = T0 - timedelta(seconds=(600, 10, 7200)[saat % 3])  # erst nach einer Minute gilt eine andere Reserve als umgestellt
    s.st[KALIB], s.st[BACKUP] = "on" if r.random() < 0.06 else "off", "on" if r.random() < 0.06 else "off"
    s.st[FEIN] = r.choice(["", "", '{"u": 3.1, "s": 20, "l": 0}', "{kaputt"])
    s.eprev = {i: [T0, True] for i in range(len(s.eb["triggers"]))}  # nur der gewählte Auslöser zählt
    while s.now < T0 - timedelta(seconds=1):
        s.step()
    s.feuer({"id": r.choice(["tief", "tief", "takt", "takt", "einstellung", "start", "leck", "erholt", "notstrom"])})
    for _ in range(180):
        s.step()
    return s


def gewollt_anders(a, b):
    """Die Fassung davor tat beim Warten zweier Läufe alles zweimal, oder der Takt leerte nur den alten Merker und bremste erst 10 min später."""
    x, y = (list(dict.fromkeys(z[1:] for z in spur(s)[0])) for s in (a, b))
    mehr = [z[:2] for z in x[len(y):]]
    if not mehr:
        return x == y and spur(a)[4] == spur(b)[4]
    return x[:len(y)] == y and mehr in ([("number.set_value", RES)], [("number.set_value", RES), ("input_boolean.turn_on", EIN_E)]) and "v" in merker(a)


def reihe(saat, eb):
    """6 h mit wechselnder Last, Sonne und Laden & Halten, das nur nach Uhrzeit endet (dann ist beim Ausschalten nichts mehr zurückzustellen)."""
    r = random.Random(1000 + saat)
    ereignisse, m = [], r.randint(40, 90)
    while m < 330:
        dauer = r.randint(12, 90)
        ereignisse += halten(m, m + dauer, ziel=r.choice([10, 14, 20]))
        m += dauer + r.randint(15, 120)
    for x in r.sample(["Aus", "Nur beobachten"], 1):  # Stufe für 15 min umgestellt
        m = r.randint(5, 330)
        ereignisse += [(at(m, 20), STUFE, x, U), (at(m + 15, 20), STUFE, "Aktiv", U)]
    pv = [(at(a), at(a + r.randint(5, 40)), r.choice([300, 1500])) for a in sorted(r.sample(range(360), 4))]
    s = E(T0, eb=eb, eb_zuerst=saat % 2 == 0, soc=r.uniform(12.2, 17), ziel=60, web_dauer=r.choice([0, 4]), user_events=ereignisse, pv=pv, last=r.choice([400, 900]), zelle=zelle(r.choice([12, 13.5, 16])),
          leer_vor=3)
    for _ in range(6 * 3600):
        s.step()
    return s


if os.environ.get("EB_ALT") and (len(sys.argv) < 2 or sys.argv[-1] == "-v" or sys.argv[-1].lower() in "vergleich mit der fassung davor"):
    ALT_EB = laden(os.environ["EB_ALT"])
    for name, bau, n, mindestens in (("zufällige Zustände", zustand, 1000, 300), ("zufällige Zustände mit umgestellter Reserve", lambda i, eb: zustand(5000 + i, eb), 1000, 300), ("Zeitreihen über 6 h", reihe, 8, 60)):
        gleich, zahl, ungleich, bremsen, gewollt, ohne, fremd = 0, 0, [], 0, 0, 0, 0
        for i in range(n):
            a, b = bau(i, NEU_EB), bau(i, ALT_EB)
            assert not a.errors and not b.errors, (i, a.errors[:2], b.errors[:2])
            if spur(a) == spur(b):
                gleich += 1
            elif getattr(a, "verloren", False):
                ohne += 1
            elif getattr(a, "fremd", False) and gewollt_anders(a, b):  # Reserve im Eingriff umgestellt: bremst neu, sonst gleich
                fremd += 1
            elif gewollt_anders(a, b):
                gewollt += 1
            else:
                ungleich.append(i)
            zahl += len(a.dienste)
            bremsen += sum(x[1] == "input_boolean.turn_on" for x in a.dienste)
        R.append(gleich + gewollt + ohne + fremd == n and gewollt <= n // 30 and zahl >= mindestens and bremsen >= 10)
        print(f"{'ok ' if R[-1] else 'FEHLER'} Vergleich mit der Fassung davor, {name}: {gleich}/{n} gleich{f' ({gewollt} gewollt anders)' if gewollt else ''}{f' ({ohne} mit Eingriff ohne Merker)' if ohne else ''}{f' ({fremd} mit umgestellter Reserve)' if fremd else ''}, {zahl} Dienste, {bremsen}-mal gebremst {ungleich[:10] or ''}")

print(f"\n{sum(R)}/{len(R)} Abläufe ok")
sys.exit(0 if R and all(R) else 1)
