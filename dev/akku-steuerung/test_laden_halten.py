"""Ablauf-Test für blueprints/automation/fronius_akku_laden_halten.yaml (ohne Home Assistant).

Führt Laden & Halten in einer kleinen Nachbildung aus (Sekunden-Schritte, Modus „queued“) – zusammen mit einer
vereinfachten Akku-Steuerung und einem Wechselrichter, der das Verhalten vom 01./02.12.2026 zeigt:

- Die Akku-Steuerung schreibt nach jedem Wechsel des Akku-Modus den Speicher-Steuermodus über Modbus (1 s später),
  nach „auto“ 3 s später das Skript „Raten zurücksetzen“ (auch Modbus); bei „Laden aus Netz“ und erreichtem Ziel
  stellt sie den Akku-Modus auf „Automatik“.
- Das Schreiben der Notstromreserve (Web-Zugang) stört Modbus für STOER Sekunden: Modbus-Schreibbefehle in dieser
  Zeit hängen bis zum Ende der Störung (02.12.: „auto“ hing 70 s; 01.12.: Schreibfehler, Akku lud bis 100 %).
- Ladestand: charge_from_grid +2,5 kW, discharge_to_grid −2,5 kW, sonst Hauslast 400 W bis zur Reserve; 128 Wh je %.
- Ab 1.33.0 (Halten über die Entladesperre, Modbus): Der Wechselrichter merkt sich getrennt von der Auswahl, ob das
  Entladen wirklich gesperrt ist (`sperre`). „Raten zurücksetzen“ (3 s nach „auto“ durch die Akku-Steuerung bzw. die
  Lade-Bremse) hebt eine zu früh gesetzte Sperre auf, die Auswahl zeigt dann weiter „block_discharging“. Dazu: Rückfall
  nach einer Zeit (Auswahl folgt oder nicht), Nachbau der Lade-Bremse, verlorene Modbus-Schreibbefehle.
- Wie in Home Assistant (geprüft am 07.12.2026 in 2024.11.3 und 2026.12.0): Die obersten Variablen und Bedingungen
  werden beim Auslösen gerechnet, nicht erst, wenn ein wartender Lauf (mode: queued) an die Reihe kommt. Variablen aus
  einem inneren Block (choose/if/repeat) gelten außen nicht.
- Ab 1.38.0 (B-038, Sim(direkt=True)): Hält Laden & Halten über die Entladesperre, schreibt die Akku-Steuerung am Ziel
  gleich „block_discharging“ und stellt erst danach den Akku-Modus auf „Automatik“ (kein „auto“, kein Raten-Reset); den
  Wechsel auf „Automatik“ schreibt sie dann nicht als „auto“, solange Schalter und Merker an sind. Gibt sie nach 60 s auf
  (3 Versuche), geht es wie bisher über „auto“. Die echte Akku-Steuerung prüft test_blueprint.py.

Aufruf (im Repository): python3 dev/akku-steuerung/test_laden_halten.py [-v]   (braucht jinja2 und pyyaml)
Alter Blueprint zum Vergleich: BP=<datei> <venv>/python dev/akku-steuerung/test_laden_halten.py
Neue Abläufe auch am alten Blueprint laufen lassen (sie müssen dort durchfallen): ALT_PRUEFEN=1
"""
import ast
import functools
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import jinja2
import yaml

BP = os.environ.get("BP") or os.path.join(os.path.dirname(__file__), "../../blueprints/automation/fronius_akku_laden_halten.yaml")
STOER = 70  # Sekunden Modbus-Störung nach dem Schreiben der Reserve


class L(yaml.SafeLoader):
    pass


L.add_constructor("!input", lambda l, n: {"__input__": l.construct_scalar(n)})
D = yaml.load(open(BP, encoding="utf-8"), Loader=L)
VORG = {}  # Vorgaben aller geladenen Blueprints (Laden & Halten, im Zeitplan-Test dazu der Zeitplan)
NEU = "storage_mode_entity" in D["blueprint"]["input"]["wechselrichter"]["input"]
env = jinja2.Environment(extensions=["jinja2.ext.loopcontrols"])
env.from_string = functools.lru_cache(None)(env.from_string)  # jede Vorlage nur einmal übersetzen
SIM = None


def flt(v, d="__x"):
    try:
        return float(v)
    except (TypeError, ValueError):
        if d == "__x":
            raise
        return d


def rnd(v, p=0, method="common", default="__x"):
    try:
        x = float(v)
    except (TypeError, ValueError):
        if default == "__x":
            raise ValueError(f"round got invalid input '{v}' but no default was specified")
        return default
    return round(x, int(p)) if int(p) else int(round(x))


def is_number(v):
    try:
        float(v)
        return not isinstance(v, bool)
    except (TypeError, ValueError):
        return False


env.filters["float"] = flt
env.filters["int"] = lambda v, d=0: int(flt(v, d))
env.filters["round"] = rnd
env.filters["is_number"] = is_number
env.tests["is_number"] = is_number
env.filters["timestamp_custom"] = lambda ts, fmt="%Y-%m-%d %H:%M:%S", local=True: datetime.fromtimestamp(float(ts), timezone.utc).strftime(fmt)
env.filters["states"] = lambda e: SIM.st.get(e, "unknown")

def from_json(v):
    """wie Home Assistant vor 2025.7: ohne Ersatzwert, wirft bei ungültigem JSON (B-035) – ein Ersatzwert als
    zweites Argument fällt hier wie dort als TypeError auf"""
    return json.loads(v)


env.filters["from_json"] = from_json
env.filters["to_json"] = lambda v: json.dumps(v, separators=(",", ":"), ensure_ascii=False)  # kompakt wie Home Assistant (orjson)
env.tests["match"] = lambda v, pat: re.match(pat, str(v)) is not None

HOLD, BIS, VORHER, MODUS, ZIEL, SOC, RES, STM = ("input_boolean.halten", "input_datetime.bis", "input_number.vorher",
                                                  "input_select.akku_modus", "input_number.ziel", "sensor.soc", "number.reserve",
                                                  "select.steuermodus")
# ab 1.33.0: Merker „hält über die Entladesperre“, Schalter der Ladesperre, Merker der Lade-Bremse, Akku-Leistung, Notstrom
MARKER, LADESPERRE, BREMSE, POWER, BACKUP = ("input_boolean.akku_halten_sperre_eingriff", "input_boolean.akku_halten_ladesperre",
                                             "input_boolean.akku_bremse_eingriff", "sensor.byd_power", "binary_sensor.backup")
WERTE = "input_text.akku_halten_werte"
OPTIONEN = ["auto", "charge_from_grid", "discharge_to_grid", "block_discharging", "block_charging", "pv_charge_limit"]


def make_inputs(storage, standard_meldung=False, eingaben=None):
    """standard_meldung: Eingabe „Meldung“ weglassen – dann gilt die Vorgabe des Blueprints (Meldung in der Seitenleiste).
    eingaben: einzelne Eingaben anders setzen (z. B. reserve_max)."""
    d = dict(hold_entity=HOLD, until_entity=BIS, before_entity=VORHER, mode_entity=MODUS, target_entity=ZIEL, soc_entity=SOC,
             backup_entities=[], grid_status_entities=[], reserve_entity=RES, storage_mode_entity=storage, grid_charge=True, max_days=3,
             notify_actions=[{"action": "notify.handy", "data": {"title": "{{ title }}", "message": "{{ message }}", "anlass": "{{ anlass }}"}}])
    if standard_meldung:
        del d["notify_actions"]
    d.update(eingaben or {})
    return d


def vorgaben(node):
    """Vorgaben aller Eingaben (nested) – fehlt eine Eingabe, nimmt HA die Vorgabe"""
    out = {}
    for k, v in (node or {}).items():
        if isinstance(v, dict) and "input" in v:
            out.update(vorgaben(v["input"]))
        elif isinstance(v, dict) and "default" in v:
            out[k] = v["default"]
    return out


def resolve(x, inputs):
    if isinstance(x, dict) and "__input__" in x:
        n = x["__input__"]
        return inputs[n] if n in inputs else VORG[n]
    if isinstance(x, dict):
        return {k: resolve(v, inputs) for k, v in x.items()}
    if isinstance(x, list):
        return [resolve(v, inputs) for v in x]
    return x


VORG.update(vorgaben(D["blueprint"]["input"]))


def native(r):
    try:
        v = ast.literal_eval(r.strip())
        return v if not isinstance(v, (set,)) else r
    except Exception:
        s = r.strip()
        return {"True": True, "False": False, "None": None}.get(s, r)


def St(**kw):
    return SimpleNamespace(**kw)


class Stop(Exception):
    pass


SOLL = {"Automatik": "auto", "Laden aus Netz": "charge_from_grid", "Entladen": "discharge_to_grid"}


class DienstFehlt(Exception):
    """Die Aktion gibt es nicht (ServiceNotFound): Home Assistant bricht den Lauf ab, auch mit continue_on_error."""


class Sim:
    LAST = 400  # Hauslast in W

    entladen_endet = False  # True: wie in der Akku-Steuerung endet „Entladen“, sobald der Ladestand nicht über dem Ziel liegt

    def __init__(self, t0, soc, reserve=5, ziel=50, storage=STM, modus="Automatik", user_events=(), modbus_tot=(), lehnt_ab=None,
                 standard_meldung=False, eingaben=None, werte=None, web_tot=(), neustart=(), modbus_verloren=(), rueckfall=None,
                 bremse=(), ohne=(), optionen=None, ladesperre="off", vorher=0.0, merker="off", ha_aus=(), anzeige=None, direkt=False,
                 auto_aus=(), stand=(), spaet=(), web_dauer=0, absturz=()):
        """lehnt_ab: Wechselrichter nimmt eine Notstromreserve ab diesem Wert nicht an (Wert bleibt, wie er war).
        eingaben: Eingaben der Automation anders setzen; werte: Inhalt des Text-Helfers der Feineinstellungen;
        web_tot: Zeiträume, in denen das Schreiben der Reserve nicht ankommt (Web-Zugang weg);
        neustart: Zeitpunkte, zu denen Home Assistant neu startet (Auslöser „start“).
        modbus_verloren: Zeiträume, in denen ein Schreiben des Steuermodus durch Laden & Halten verloren geht (Fehler);
        rueckfall: (Zeitpunkt, folgt) – der Wechselrichter hebt die Sperre von selbst auf, die Auswahl folgt (True) oder
        zeigt weiter „block_discharging“ (False); bremse: Zeiträume, in denen die Lade-Bremse eingreift;
        ohne: Entitäten, die es nicht gibt; optionen: Optionen der Auswahl; ladesperre/vorher/merker: Anfangszustände;
        ha_aus: Zeiträume, in denen Home Assistant nicht läuft (keine Auslöser, laufende Läufe weg; am Ende „start“);
        anzeige: Die Auswahl zeigt nach einem Schreiben durch Laden & Halten etwas anderes an ({option: anzeige}).
        direkt: Akku-Steuerung ab 1.38.0 – am Ziel direkt auf „block_discharging“, wenn Laden & Halten über die Sperre hält;
        auto_aus: Zeiträume, in denen nur diese Automation nicht läuft (ausgeschaltet oder „Automationen neu laden“, kein „start“);
        stand: (Zeitpunkt, Ladestand) – der Ladestand springt (Sonne, Eigenverbrauch über Stunden, Kalibrierung);
        spaet: (Zeitpunkt, Option) – ein hängen gebliebener Befehl der Akku-Steuerung kommt erst jetzt im Wechselrichter an;
        web_dauer: Sekunden, bis eine geschriebene Notstromreserve in der Entität steht (Web-Zugang).
        absturz: wie ha_aus, aber Home Assistant stürzt ab (B-251): Danach stehen in den Helfern die zuletzt gesicherten Werte – der Anfang
        oder das letzte homeassistant.save_persistent_states (die Sicherung alle 15 min fehlt hier: der ungünstigste Fall)."""
        global SIM
        SIM = self
        self.BLUE = resolve({k: v for k, v in D.items() if k != "blueprint"}, make_inputs(storage, standard_meldung, eingaben))
        self.web_tot, self.neustart = list(web_tot), list(neustart)
        self.lehnt_ab, self.abgelehnt, self.seite = lehnt_ab, [], []  # seite: Meldungen in der Seitenleiste (zeit, kennung, text)
        self.now, self.soc = t0, soc
        self.user_events, self.modbus_tot = list(user_events), list(modbus_tot)
        self.st, self.attrs, self.changed, self.ctx = {}, {}, {}, {}
        self.werte_log = []  # (zeit, text) – Schreiben der Feineinstellungen durch Laden & Halten (B-206)
        self.ids, self.this_ctx, self.this_seit = 0, {"id": "start", "parent_id": None, "user_id": None}, t0 - timedelta(hours=1)
        self.modbus_verloren, self.rueckfall, self.bremse = list(modbus_verloren), rueckfall, list(bremse)
        self.absturz, self.gesichert, self.platte = list(absturz), [], None
        self.ha_aus, self.anzeige = list(ha_aus) + self.absturz, dict(anzeige or {})
        self.auto_aus, self.stand, self.spaet, self.web_dauer, self.web_offen = list(auto_aus), list(stand), list(spaet), web_dauer, []
        self.direkt, self.direkt_seit = direkt, None
        self.neustart += [b for _, b in self.ha_aus]
        self.out = 100  # Entlade-Rate OutWRte in %: fronius_modbus schreibt sie mit jedem Steuermodus, der Rückfall lässt sie stehen
        self.skripte = []  # eigene Aktionen nach „auto“
        self.sperre, self.lh_modbus, self.logbuch, self.fehlversuche = False, [], [], []  # lh_modbus: (zeit, option) – Schreiben durch Laden & Halten
        for e, v in {HOLD: "off", VORHER: str(float(vorher)), MODUS: modus, ZIEL: str(float(ziel)), RES: str(reserve), STM: SOLL[modus],
                     "number.netz_laden": "2500", MARKER: merker, LADESPERRE: ladesperre, BREMSE: "off", POWER: "0", BACKUP: "off"}.items():
            if e not in ohne:
                self.set(e, v, None, init=True)
        self.attrs[STM] = {"options": list(optionen or OPTIONEN)}
        self.set_dt(BIS, t0 - timedelta(hours=8), init=True)
        if werte is not None:
            self.st[VORG.get("values_entity", "input_text.akku_halten_werte")] = werte
        self.update_soc()
        self.queue, self.cur = [], None
        self.notes, self.errors, self.web, self.modbus = [], [], [], []  # web: (zeit, wert); modbus: (soll_zeit, ist_zeit, was)
        self.pending = []  # [fällig, was, wert]
        self.stoer_bis = t0 - timedelta(seconds=1)
        self.peak = soc
        self.tpl_prev = {}

    def sichern(self):  # Home Assistant schreibt den Stand aller Helfer auf die Platte
        self.platte = {e: (v, dict(self.attrs.get(e, {}))) for e, v in self.st.items() if e.startswith("input_")}

    def nach_absturz(self):  # Neustart nach einem Absturz: der gesicherte Stand
        for e, (v, attrs) in self.platte.items():
            self.st[e] = v
            if attrs:
                self.attrs[e] = attrs

    def seit_neu(self):  # nach jedem Neustart: „seit wann“ und Auslöser beginnen bei allen Entitäten neu, der Wert bleibt (B-267)
        for e in self.changed:
            self.changed[e], self.ctx[e] = self.now, St(id=self.neue_id(), user_id=None, parent_id=None)

    # ---- Zustände ----
    def neue_id(self):
        self.ids += 1
        return f"k{self.ids}"

    def set(self, e, v, user, init=False, parent=None, cid=None):
        old, davor = self.st.get(e), (self.ctx.get(e), self.changed.get(e))
        self.st[e] = str(v)
        if init or old != str(v):
            self.changed[e] = self.now
            self.ctx[e] = St(id=cid or self.neue_id(), user_id=user, parent_id=parent)
        if not init and old != str(v):
            self.on_state(e, old, str(v), davor)

    def set_dt(self, e, dt, init=False, user=None, parent=None, cid=None):
        self.attrs[e] = {"timestamp": dt.timestamp()}
        self.set(e, dt.strftime("%Y-%m-%d %H:%M:%S"), user, init=init, parent=parent, cid=cid)

    def update_soc(self):
        self.st[SOC] = f"{self.soc:.1f}"

    def sensor(self, sonst):  # Ladestand, wie ihn die Akku-Steuerung liest: states(soc_entity) | float(sonst)
        try:
            return float(self.st[SOC])
        except ValueError:
            return float(sonst)

    def g(self, extra=None):
        sim = self

        def gueltig(e):  # wie Home Assistant: states('') bzw. is_state('', …) bricht die Vorlage ab
            if not isinstance(e, str) or "." not in e:
                raise ValueError(f"Invalid entity ID '{e}'")
            return e

        class States:
            def __call__(self, e):
                return sim.st.get(gueltig(e), "unknown")

            def __getitem__(self, e):
                return St(state=sim.st[e], last_changed=sim.changed.get(e, sim.now), context=sim.ctx.get(e)) if gueltig(e) in sim.st else None

        g = dict(states=States(), is_state=lambda e, v: self.st.get(gueltig(e)) == v, state_attr=lambda e, a: self.attrs.get(gueltig(e), {}).get(a),
                 now=lambda: self.now, timedelta=timedelta, none=None, as_timestamp=lambda d: d.timestamp())
        if extra:
            g.update(extra)
        return g

    def render(self, t, ctx):
        if isinstance(t, str) and ("{{" in t or "{%" in t):
            return native(env.from_string(t).render(**ctx))
        return t

    # ---- Auslöser ----
    def on_state(self, e, old, new, davor):
        to = St(state=new, name=e, last_changed=self.now, context=self.ctx[e])
        for t in self.BLUE["triggers"]:
            if t["trigger"] != "state":
                continue
            ids = t["entity_id"] if isinstance(t["entity_id"], list) else [t["entity_id"]]
            if e not in ids:
                continue
            if "from" in t and old != t["from"]:
                continue
            if "to" in t and new != t["to"]:
                continue
            if new in (t.get("not_to") or []):
                continue
            self.fire({"id": t["id"], "entity_id": e, "from_state": St(state=old, context=davor[0], last_changed=davor[1]), "to_state": to})
        # Nachbildung Akku-Steuerung: Moduswechsel → Steuermodus über Modbus setzen. Ab 1.38.0 (direkt): Steht schon die Sperre
        # für Laden & Halten, nach „Automatik“ nicht „auto“ schreiben.
        if e == MODUS:
            if not (self.direkt and new == "Automatik" and self.st.get(STM) == "block_discharging" and self.st.get(HOLD) == "on"
                    and self.st.get(MARKER) == "on"):
                self.pending.append([self.now + timedelta(seconds=1), "steuermodus", SOLL[new]])

    def fire(self, trig):
        """Wie HA: oberste Variablen und Bedingungen beim Auslösen – ein wartender Lauf (queued) sieht später diese Werte."""
        ctx = self.base_ctx(trig)
        if all(self.cond(c, ctx) for c in self.BLUE.get("conditions") or []):
            # Kontext wie in Home Assistant: Jeder Lauf hat einen eigenen (`_lauf`), die Automation (`this`) zeigt den zuletzt ausgelösten.
            # Er gilt 5 s: Endet ein Lauf später, bekommt sie dabei einen neuen.
            to = trig.get("to_state")
            ctx["_lauf"], ctx["_eltern"] = self.neue_id(), to.context.id if to is not None else None
            self.this_ctx = {"id": ctx["_lauf"], "parent_id": ctx["_eltern"], "user_id": None}
            self.this_seit = self.now
            self.queue.append((trig, ctx))

    def trig_ctx(self):
        """Vorlagen-Auslöser kennen nur trigger_variables (nicht die Variablen der Automation)."""
        ctx = self.g({})
        for k, v in self.BLUE.get("trigger_variables", {}).items():
            ctx[k] = self.render(v, ctx) if isinstance(v, str) else v
        return ctx

    def check_triggers(self, prev):
        for i, t in enumerate(self.BLUE["triggers"]):
            if t["trigger"] == "template":
                v = self.render(t["value_template"], self.trig_ctx()) is True
                dauer = sum(int((t.get("for") or {}).get(k, 0)) * n for k, n in (("seconds", 1), ("minutes", 60), ("hours", 3600)))
                if not v:
                    self.tpl_prev[i] = None  # falsch: scharf
                elif i not in self.tpl_prev:
                    # wie Home Assistant (template/trigger.py, „Arm at setup if the template is already false“): Ist die
                    # Vorlage beim Einrichten (Start bzw. nach einem Neustart) schon wahr, löst sie erst nach einem „falsch“ aus
                    self.tpl_prev[i] = [self.now, True]
                elif self.tpl_prev[i] is None:
                    self.tpl_prev[i] = [self.now, False]  # wahr seit, schon ausgelöst
                p = self.tpl_prev.get(i)
                if p and not p[1] and (self.now - p[0]).total_seconds() >= dauer:
                    p[1] = True
                    self.fire({"id": t["id"]})
            elif t["trigger"] == "time":
                ts = self.attrs.get(BIS, {}).get("timestamp")
                if ts and prev.timestamp() < ts <= self.now.timestamp():
                    self.fire({"id": t["id"]})
            elif t["trigger"] == "time_pattern":
                m = int(str(t["minutes"]).strip("/"))
                if self.now.second == 0 and self.now.minute % m == 0:
                    self.fire({"id": t["id"]})
            elif t["trigger"] == "homeassistant" and self.now in self.neustart:
                self.fire({"id": t["id"]})

    def base_ctx(self, trig):
        ctx = self.g({"trigger": trig, "this": {"context": dict(self.this_ctx), "attributes": {"current": len(self.queue) + (self.cur is not None)}}})
        for part in ("trigger_variables", "variables"):
            for k, v in self.BLUE.get(part, {}).items():
                ctx[k] = self.render(v, ctx) if isinstance(v, str) else v
        return ctx

    # ---- Ablauf ----
    def run(self, trig, ctx):
        try:
            yield from self.seq(self.BLUE["actions"], ctx)
        except Stop:
            return

    def cond(self, c, ctx):
        k = c["condition"]
        if k == "template":
            return self.render(c["value_template"], ctx) is True
        if k == "trigger":
            return ctx["trigger"]["id"] in (c["id"] if isinstance(c["id"], list) else [c["id"]])
        raise AssertionError("Bedingung " + k)

    def seq(self, seq, ctx):
        for step in seq:
            if "choose" in step:
                for opt in step["choose"]:
                    if all(self.cond(c, ctx) for c in opt["conditions"]):
                        yield from self.seq(opt["sequence"], dict(ctx))
                        break
                else:
                    if step.get("default"):
                        yield from self.seq(step["default"], dict(ctx))
            elif "if" in step:
                if all(self.cond(c, ctx) for c in step["if"]):
                    yield from self.seq(step["then"], dict(ctx))
                elif step.get("else"):
                    yield from self.seq(step["else"], dict(ctx))
            elif "repeat" in step:
                r, i = step["repeat"], 0
                while True:
                    i += 1
                    assert i <= 50, "repeat ohne Ende"
                    innen = dict(ctx, repeat=St(index=i, first=i == 1))
                    yield from self.seq(r["sequence"], innen)
                    if "until" in r and all(self.cond(c, innen) for c in r["until"]):
                        break
                    if "count" in r and i >= int(self.render(r["count"], ctx)):
                        break
            elif "variables" in step:
                for k, t in step["variables"].items():
                    ctx[k] = self.render(t, ctx)
            elif "delay" in step:
                for _ in range(int(float(self.render(step["delay"]["seconds"], ctx)))):
                    yield 1
            elif "wait_template" in step:
                for _ in range(self.dauer(step["timeout"], ctx)):
                    if self.render(step["wait_template"], ctx) is True:
                        break
                    yield 1
            elif "stop" in step:
                raise Stop()
            elif "parallel" in step:  # wie HA: alle Zweige laufen zu Ende, erst danach kommt der erste Fehler (B-310)
                offen, fehler = [self.seq([z], dict(ctx)) for z in step["parallel"]], None
                while offen:
                    weiter = []
                    for z in offen:
                        try:
                            if next(z, None) is not None:
                                weiter.append(z)
                        except Exception as x:  # noqa: BLE001
                            fehler = fehler or x
                    offen = weiter
                    if offen:
                        yield 1
                if fehler:
                    raise fehler
            elif "action" in step:
                if step.get("continue_on_error"):
                    try:
                        self.action(step, ctx)
                    except (AssertionError, DienstFehlt):
                        raise
                    except Exception as e:  # wie HA: Fehler der Aktion ins Protokoll, der Lauf geht weiter
                        self.fehlversuche.append((self.now, f"{type(e).__name__}: {e}"))
                else:
                    self.action(step, ctx)
            else:
                raise AssertionError("unbekannter Schritt " + str(step))

    def dauer(self, t, ctx):
        """Wartezeit in Sekunden: „00:02:00“, {minutes: 2} oder eine Vorlage, die Sekunden ergibt."""
        if isinstance(t, dict):
            return int(sum(float(self.render(t.get(k, 0), ctx)) * n for k, n in (("hours", 3600), ("minutes", 60), ("seconds", 1))))
        t = str(self.render(t, ctx))
        return int(sum(int(x) * n for x, n in zip(t.split(":"), (3600, 60, 1)))) if ":" in t else int(float(t))

    def action(self, step, ctx):
        a = step["action"]
        data = {k: self.render(v, ctx) for k, v in (step.get("data") or {}).items()}
        ent = self.render((step.get("target") or {}).get("entity_id"), ctx)
        cid, eltern = ctx.get("_lauf"), ctx.get("_eltern")  # wie in Home Assistant: Was ein Lauf ändert, verweist auf seinen Auslöser (B-277)
        if a == "number.set_value" and ent == RES and (
                (self.lehnt_ab is not None and float(data["value"]) >= self.lehnt_ab) or any(x <= self.now < y for x, y in self.web_tot)):
            self.abgelehnt.append((self.now, int(float(data["value"]))))  # Wechselrichter lehnt ab bzw. Web-Zugang weg: nichts ändert sich
        elif a == "number.set_value" and ent == RES:  # Web-Zugang: stört Modbus
            self.web.append((self.now, int(float(data["value"]))))
            self.stoer_bis = self.now + timedelta(seconds=STOER)
            if self.web_dauer:
                self.web_offen.append((self.now + timedelta(seconds=self.web_dauer), ent, int(float(data["value"])), cid))
            else:
                self.set(ent, int(float(data["value"])), None, parent="lh", cid=cid)
        elif a in ("input_select.select_option", "input_number.set_value"):
            self.set(ent, data.get("option", data.get("value")), None, parent=eltern, cid=cid)
        elif a in ("input_boolean.turn_off", "input_boolean.turn_on"):
            self.set(ent, "on" if a.endswith("on") else "off", None, parent=eltern, cid=cid)
        elif a == "input_datetime.set_datetime":
            self.set_dt(ent, datetime.fromtimestamp(float(data["timestamp"]), timezone.utc), parent="lh", cid=cid)
        elif a == "select.select_option":  # Steuermodus über Modbus, geschrieben von Laden & Halten (ab 1.33.0)
            assert ent == STM, f"select.select_option auf {ent!r}"
            self.lh_modbus.append((self.now, data["option"]))
            if data["option"] not in self.attrs[STM]["options"]:
                raise ValueError(f"Option {data['option']} is not valid")
            if any(x <= self.now < y for x, y in self.modbus_verloren):
                raise TimeoutError("Modbus: keine Antwort")  # Schreibfehler: der Befehl kommt nie an
            self.pending.append([self.now, "steuermodus", data["option"], "lh"])
        elif a == "input_text.set_value":  # B-206: Der Start nimmt „e“ aus den Feineinstellungen
            assert ent == WERTE and ent in self.st, f"input_text.set_value auf {ent!r}"
            roh = env.from_string(step["data"]["value"]).render(**ctx).strip()  # Home Assistant schreibt den Text, nicht das Objekt (ResultWrapper)
            assert len(roh) <= 120, "Feineinstellungen zu lang"
            self.werte_log.append((self.now, roh))
            self.set(ent, roh, None, parent="lh", cid=cid)
        elif a.startswith("script."):  # eigene Aktionen nach „auto“ (B-310)
            if a == "script.fehlt":
                raise DienstFehlt(f"Action {a} not found")
            if a == "script.kaputt":
                raise RuntimeError("Skript gescheitert")
            self.skripte.append(self.now)
        elif a == "logbook.log":
            self.logbuch.append((self.now, " ".join(str(data.get("message")).split())))
        elif a.startswith("notify.") or a == "persistent_notification.create":
            self.notes.append((self.now, data.get("anlass"), data.get("message")))
            if a == "persistent_notification.create":
                self.seite.append((self.now, data.get("notification_id"), data.get("message")))
        elif a == "homeassistant.save_persistent_states":  # B-251
            assert step.get("continue_on_error") is True and not step.get("target")
            self.sichern()
            self.gesichert.append(self.now)
            self.halb = getattr(self, "halb", 0) + (self.st[HOLD] == "off" and self.st[MODUS] == "Laden aus Netz")
        else:
            raise AssertionError("unbekannte Aktion " + a)

    # ---- Wechselrichter und Akku-Steuerung ----
    def wechselrichter(self):
        for x in [x for x in self.web_offen if x[0] <= self.now]:
            self.web_offen.remove(x)
            self.set(x[1], x[2], None, parent="lh", cid=x[3])
        for t, v in self.stand:
            if self.now == t:
                self.soc = v
        for t, o in self.spaet:
            if self.now == t:
                self.pending.append([self.now, "steuermodus", o])
        tot = any(a <= self.now < b for a, b in self.modbus_tot)
        for p in [p for p in self.pending if p[0] <= self.now]:
            if tot or self.now < self.stoer_bis:
                continue  # hängt (Störung nach Reserve-Schreiben bzw. Wechselrichter nicht erreichbar)
            self.pending.remove(p)
            wer = p[3] if len(p) > 3 else "steuerung"
            self.modbus.append((p[0], self.now, f"{p[1]}={p[2]}" + ("" if wer == "steuerung" else f" ({wer})")))
            if p[1] == "steuermodus":
                self.set(STM, self.anzeige.get(p[2], p[2]) if wer == "lh" else p[2], None, parent=wer)
                self.sperre = p[2] == "block_discharging"
                self.out = 0 if p[2] in ("block_discharging", "charge_from_grid") else 100
                if p[2] == "auto" and wer != "lh":  # Akku-Steuerung und Lade-Bremse setzen 3 s nach „auto“ die Raten zurück
                    self.pending.append([self.now + timedelta(seconds=3), "reset", "raten", wer])
            elif p[1] == "reset":
                self.sperre = False  # Raten wieder 100 %: hebt eine schon gesetzte Sperre auf, die Auswahl bleibt, wie sie ist
                self.out = 100
            elif p[1] == "merker":
                self.set(p[2], p[3 + 1], None, parent=wer)
        # Rückfall des Wechselrichters: Sperre weg; die Auswahl folgt oder zeigt weiter die Sperre
        if self.rueckfall and self.now == self.rueckfall[0] and self.sperre:
            self.sperre = False
            if self.rueckfall[1]:
                self.set(STM, "auto", None, parent="wechselrichter")
        # Nachbau Lade-Bremse: pv_charge_limit und Merker an; am Ende auto, 3 s später Raten zurück, dann Merker aus
        for a, b in self.bremse:
            if self.now == a:
                self.pending.append([self.now, "steuermodus", "pv_charge_limit", "lb"])
                self.set(BREMSE, "on", None, parent="lb")
            if self.now == b:
                self.pending.append([self.now, "steuermodus", "auto", "lb"])
                self.pending.append([self.now + timedelta(seconds=4), "merker", BREMSE, "lb", "off"])
        # Ziel der Akku-Steuerung; ab 1.38.0 (direkt) erst die Sperre für Laden & Halten, dann „Automatik“ (höchstens 60 s warten)
        if self.st[MODUS] == "Laden aus Netz" and self.sensor(0) >= float(self.st[ZIEL]):
            halten = self.st.get(HOLD) == "on" and self.st.get(MARKER) == "on"
            if (self.direkt and self.direkt_seit is None and halten and self.st.get(BREMSE) != "on" and self.st[STM] not in ("unavailable", "unknown")
                    and "block_discharging" in self.attrs[STM]["options"]):
                self.direkt_seit = self.now
                self.pending.append([self.now + timedelta(seconds=1), "steuermodus", "block_discharging"])
            elif (self.direkt_seit is None or self.st[STM] == "block_discharging" or not halten
                  or self.now - self.direkt_seit >= timedelta(seconds=60)):
                self.direkt_seit = None
                self.set(MODUS, "Automatik", None, parent="steuerung")
        if self.entladen_endet and self.st[MODUS] == "Entladen" and self.sensor(100) <= float(self.st[ZIEL]):
            self.set(MODUS, "Automatik", None, parent="steuerung")
        mode = self.st[STM]
        res = self.res_zuletzt = float(self.st[RES]) if is_number(self.st[RES]) else self.res_zuletzt  # nicht lesbar: er behält seine Reserve
        if mode == "charge_from_grid":
            self.soc = min(100, self.soc + 2500 / 3600 / 128)
        elif mode == "discharge_to_grid":
            self.soc = max(res, self.soc - 2500 / 3600 / 128)
        elif self.soc > res and not self.sperre:
            self.soc = max(res, self.soc - self.LAST / 3600 / 128)
        # Akku-Leistung wie sensor.byd_power: + = Entladen
        self.st[POWER] = "-2500" if mode == "charge_from_grid" else "2500" if mode == "discharge_to_grid" else f"{self.LAST:g}" if self.soc > res and not self.sperre else "0"
        self.tief = min(getattr(self, "tief", self.soc), self.soc)
        self.peak = max(self.peak, self.soc)
        self.update_soc()

    def step(self):
        prev = self.now
        if self.platte is None:
            self.sichern()
        self.now += timedelta(seconds=1)
        self.wechselrichter()
        for t, e, v, u in [x for x in self.user_events if x[0] == self.now]:
            u, parent = u if isinstance(u, tuple) else (u, None)  # (None, "knopf"): von einer anderen Automation geschaltet
            if parent == "@davor":  # … die auf den Wechsel davor reagiert hat (B-277)
                parent = self.ctx[e].id
            if e == BIS:
                self.set_dt(e, v, user=u)
            else:
                if e == STM:  # von Hand am Wechselrichter umgestellt
                    self.sperre = v == "block_discharging"
                self.set(e, v, u, parent=parent)
        if any(a <= self.now < b for a, b in self.ha_aus):  # Home Assistant läuft nicht
            self.queue, self.cur, self.tpl_prev = [], None, {}
            if any(self.now == b - timedelta(seconds=1) for _, b in self.absturz):
                self.nach_absturz()
            if self.now + timedelta(seconds=1) in self.neustart:
                self.seit_neu()
            return
        if self.now + timedelta(seconds=1) in self.neustart:  # Neustart ohne Pause
            self.seit_neu()
        if any(a <= self.now < b for a, b in self.auto_aus):  # nur diese Automation läuft nicht
            self.queue, self.cur, self.tpl_prev = [], None, {}
            return
        self.check_triggers(prev)
        while True:
            if self.cur is None:
                if not self.queue:
                    return
                assert len(self.queue) <= 10, "mehr als max: 10 Läufe in der Schlange"
                self.cur = self.run(*self.queue.pop(0))
            try:
                next(self.cur)
                return
            except StopIteration:
                self.cur = None
            except Exception as e:
                self.errors.append((self.now, f"{type(e).__name__}: {e}"))
                self.cur = None
            if self.now - self.this_seit > timedelta(seconds=5):
                self.this_ctx = {"id": self.neue_id(), "parent_id": None, "user_id": None}


T0 = datetime(2026, 12, 2, 15, 30, tzinfo=timezone.utc)
U = "nutzer"


def at(m, s=0):
    return T0 + timedelta(minutes=m, seconds=s)


def kollision(s):
    """Modbus-Schreibbefehle, die wegen der Reserve-Störung > 5 s hingen."""
    return [(a, b, w) for a, b, w in s.modbus if (b - a).total_seconds() > 5]


NUR = os.environ.get("NUR")  # nur Abläufe, deren Name diesen Text enthält (zum schnellen Wiederholen)


def simulate(name, minutes, check, erwartet_alt=True, vor=None, **kw):
    if NUR and NUR not in name:
        return True
    sim = Sim(T0, **kw)
    if vor:
        vor(sim)
    for _ in range(minutes * 60):
        sim.step()
    ok, msg = check(sim)
    sperre_gewollt = (kw.get("eingaben") or {}).get("hold_block") or '"s": 1' in (kw.get("werte") or "") or kw.get("merker") == "on" \
        or any(e == WERTE for _, e, _, _ in kw.get("user_events") or ())
    if sim.lh_modbus and not sperre_gewollt:
        ok, msg = False, msg + " – SCHREIBT IN DIE AUSWAHL, obwohl „Halten über Entladesperre“ aus ist"
    print(f"{'ok ' if ok else 'FEHLER'} {name}: {msg}")
    if not ok or "-v" in sys.argv:
        print("   Reserve (Web):", [(f"{t:%H:%M:%S}", v) for t, v in sim.web])
        print("   Modbus:", [(f"{a:%H:%M:%S}", f"{b:%H:%M:%S}", w) for a, b, w in sim.modbus])
        print("   Meldungen:", [(f"{t:%H:%M:%S}", a, (m or "")[:90]) for t, a, m in sim.notes])
        print("   Abgelehnt:", [(f"{t:%H:%M:%S}", v) for t, v in sim.abgelehnt], " Seitenleiste:", [(f"{t:%H:%M:%S}", k) for t, k, m in sim.seite])
        print("   Abbrüche:", sim.errors, " Ende:", {k: sim.st[k] for k in (HOLD, MODUS, STM, RES, VORHER)}, f"SOC {sim.soc:.2f}")
        if sim.lh_modbus or sim.st.get(MARKER) == "on":
            print("   Steuermodus durch Laden & Halten:", [(f"{t:%H:%M:%S}", o) for t, o in sim.lh_modbus], " Merker:", sim.st.get(MARKER),
                  " Sperre wirkt:", sim.sperre, " Fehlversuche:", len(sim.fehlversuche), f" tiefster Stand {sim.tief:.2f}")
            print("   Logbuch:", [(f"{t:%H:%M:%S}", m[:70]) for t, m in sim.logbuch])
    return ok


def start_halten(minuten_bis=45, t=at(1)):
    return [(t - timedelta(seconds=2), BIS, T0 + timedelta(minutes=minuten_bis), U), (t, HOLD, "on", U)]


print(f"Blueprint: {os.path.basename(BP)} ({'mit' if NEU else 'ohne'} Eingabe Speicher-Steuermodus), Störung {STOER} s")
R = []


def nach_auto(s):
    """Sekunden zwischen „auto“ im Wechselrichter und dem Schreiben der Halte-Reserve."""
    auto = [b for a, b, w in s.modbus if w == "steuermodus=auto"]
    halte = [t for t, v in s.web if v > 5]
    return (halte[0] - auto[0]).total_seconds() if auto and halte else None


# 1) Laden bis Ziel, dann halten – wie Test C am 02.12.2026
def c1(s):
    d = nach_auto(s)
    k = kollision(s)
    ok = (not k and not s.errors and s.st[RES] == "50" and s.peak < 50.2 and d is not None and d >= 15 and s.st[STM] == "auto"
          and [n for n in s.notes if n[1] == "halten"])
    return ok, f"Reserve {s.st[RES]} % {d:.0f} s nach auto, Spitze {s.peak:.2f} %, hängende Modbus-Befehle {len(k)}" if d is not None else f"kein auto/keine Reserve, hängend {k}"
R.append(simulate("Laden bis Ziel und halten", 30, c1, soc=46, user_events=start_halten()))

# 2) ohne Eingabe Speicher-Steuermodus: feste 20 s, trotzdem keine Kollision
def c2(s):
    k = kollision(s)
    return (not k and not s.errors and s.st[RES] == "50" and s.peak < 50.2), f"Reserve {s.st[RES]} %, Spitze {s.peak:.2f} %, hängend {len(k)}"
R.append(simulate("ohne Eingabe Steuermodus", 30, c2, soc=46, storage="", user_events=start_halten()))

# 3) Wechselrichter per Modbus nicht erreichbar (auto kommt erst nach 5 min) → nach 3 min trotzdem halten
def c3(s):
    halte = [t for t, v in s.web if v > 5]
    ende = [t for t, a, m in s.notes if a == "halten"]
    return (not s.errors and s.st[RES] == "50" and bool(halte)), f"Reserve {s.st[RES]} % um {halte[0]:%H:%M:%S}" if halte else "nie gehalten"
probe = Sim(T0, soc=46, user_events=start_halten())
for _ in range(1800):
    probe.step()
    if probe.st[MODUS] == "Automatik" and probe.now > at(2):
        break
TZ = probe.now
R.append(simulate("Steuermodus hängt 5 min", 30, c3, soc=46, user_events=start_halten(), modbus_tot=[(TZ, TZ + timedelta(minutes=5))]))

# 4) Schalter während der Wartezeit aus → Reserve bleibt bzw. wieder 5 %, Schalter aus
def c4(s):
    return (not s.errors and s.st[RES] == "5" and s.st[HOLD] == "off" and s.st[MODUS] == "Automatik" and float(s.st[VORHER]) == 0), \
        f"Reserve {s.st[RES]} %, Schalter {s.st[HOLD]}, gemerkt {s.st[VORHER]}"
R.append(simulate("aus während der Wartezeit", 30, c4, soc=46, user_events=start_halten() + [(TZ + timedelta(seconds=8), HOLD, "off", U)]))

# 5) „Halten bis“ läuft ab, während noch geladen wird → Automatik, Reserve zurück erst nach auto
def c5(s):
    k = kollision(s)
    return (not k and not s.errors and s.st[RES] == "5" and s.st[HOLD] == "off" and s.st[STM] == "auto"), \
        f"Reserve {s.st[RES]} %, Steuermodus {s.st[STM]}, hängend {len(k)}"
R.append(simulate("Zeit abgelaufen beim Laden", 20, c5, soc=40, ziel=60, user_events=start_halten(minuten_bis=12)))

# 6) Schalter aus beim Laden → wie 5
R.append(simulate("aus beim Laden", 20, c5, soc=40, ziel=60, user_events=start_halten() + [(at(6), HOLD, "off", U)]))

# 6b) „Jetzt beenden“ am Handy bzw. eine andere Automation schaltet beim Laden aus (ab 1.74.0, B-187): das Laden endet gleich,
#     die Reserve geht zurück, eine Meldung – nicht erst mit dem 15-Minuten-Takt
def c6b(s):
    k, laden = kollision(s), (s.changed[MODUS] - at(6)).total_seconds()
    e = [m for t, a, m in s.notes if a == "ende"]
    ok = not k and not s.errors and s.st[RES] == "5" and s.st[HOLD] == "off" and s.st[STM] == "auto" and s.st[MODUS] == "Automatik" and laden <= 3 and len(e) == 1
    return ok, f"Laden endet nach {laden:.0f} s, Reserve {s.st[RES]} %, Meldungen „beendet“ {len(e)}"
if "umgestellt" in open(BP, encoding="utf-8").read():
    R.append(simulate("aus beim Laden durch eine andere Automation (Knopf)", 14, c6b, soc=40, ziel=60, user_events=start_halten() + [(at(6), HOLD, "off", (None, "knopf"))]))

# 7) beim Laden „Entladen“ gewählt (Auslöser „geladen“ gilt nur ab „Laden aus Netz“) → Reserve zurück erst nach discharge_to_grid
def c7(s):
    k = kollision(s)
    return (not k and not s.errors and s.st[RES] == "5" and s.st[HOLD] == "off" and s.st[STM] == "discharge_to_grid"), \
        f"Reserve {s.st[RES]} %, Steuermodus {s.st[STM]}, hängend {len(k)}"
R.append(simulate("Entladen beim Laden", 20, c7, soc=40, ziel=60, user_events=start_halten() + [(at(6), MODUS, "Entladen", U)]))

# 8) Start bei „Entladen“ und Ladestand über dem Ziel → Automatik, dann halten
def c8(s):
    k = kollision(s)
    return (not k and not s.errors and s.st[RES] == "50" and s.st[STM] == "auto"), f"Reserve {s.st[RES]} %, Steuermodus {s.st[STM]}, hängend {len(k)}"
R.append(simulate("Start bei Entladen", 10, c8, soc=60, modus="Entladen", user_events=start_halten()))

# 9) Ladestand über dem Ziel, Automatik → sofort halten (ohne Wartezeit, wie bisher)
def c9(s):
    t = [t for t, v in s.web if v > 5]
    return (not s.errors and s.st[RES] == "50" and t and t[0] <= at(1, 2)), f"Reserve {s.st[RES]} % um {t[0]:%H:%M:%S}" if t else "nie"
R.append(simulate("sofort halten", 5, c9, soc=60, user_events=start_halten()))

# 10) im Halten ausschalten (Automatik) → Reserve sofort zurück
def c10(s):
    t = [t for t, v in s.web if v == 5]
    return (not s.errors and s.st[RES] == "5" and t and t[0] <= at(3, 2)), f"Reserve zurück um {t[0]:%H:%M:%S}" if t else "nie"
R.append(simulate("im Halten aus", 5, c10, soc=60, user_events=start_halten() + [(at(3), HOLD, "off", U)]))

# ---- ab 1.30.0: Obergrenze für die Notstromreserve („Höchste Notstromreserve“, Vorgabe 95 %) ----
# Ein GEN24 nimmt höchstens 95 % an und lehnt mehr ganz ab (12/2026): lehnt_ab=96.
HINWEIS = ("Möglicherweise nimmt der Wechselrichter", "The inverter may not accept")
OBEN = ("„Höchste Notstromreserve“ wieder auf 95 % stellen", "“Highest backup reserve” back to 95 %")
NOCH = ("entlädt sich noch bis", "will still discharge to")
hat = lambda m, teile: any(h in (m or "") for h in teile)
hat_hinweis = lambda m: hat(m, HINWEIS)
NEU_130 = "reserve_max" in open(BP, encoding="utf-8").read()
fehler = lambda s: [m for t, a, m in s.notes if a == "fehler"]
gehalten = lambda s: [m for t, a, m in s.notes if a == "halten"]

# 11) Laden bis 100 %, dann halten: geschrieben werden 95 %, nichts wird abgelehnt, keine Fehlermeldung. Die Meldungen
#     sagen es (Start: „bei 95 %“, Halten: „entlädt sich noch bis 95 %“). Danach sinkt der Akku (bis 95 %).
def c11(s):
    st = [m for t, a, m in s.notes if a == "start"]
    h = gehalten(s)
    ok = (not s.errors and not s.abgelehnt and not fehler(s) and s.st[RES] == "95" and s.peak >= 99.9 and 95 <= s.soc < 99.5
          and len(st) == 1 and re.match(r"(Lädt aus dem Netz bis 100 %|Charging from the grid to 100 %)", st[0]) and "95 %" in st[0]
          and len(h) == 1 and re.match(r"(Hält 95 %|Holding 95 %)", h[0]) and hat(h[0], NOCH))
    return ok, f"Reserve {s.st[RES]} %, abgelehnt {[v for _, v in s.abgelehnt]}, Spitze {s.peak:.1f} %, Ende {s.soc:.1f} %, Meldung „{(h[0] if h else '')[:110]}…“"
if NEU_130:
    R.append(simulate("Ziel 100 %: lädt bis 100 %, hält 95 %", 30, c11, soc=97, ziel=100, lehnt_ab=96, user_events=start_halten(minuten_bis=240)))

# 12) Akku schon voll, sofort halten bei Ziel 100 % → 95 % (Zweig Start), ohne Fehler
def c12(s):
    h = gehalten(s)
    ok = (not s.errors and not s.abgelehnt and not fehler(s) and s.st[RES] == "95" and s.st[HOLD] == "on" and len(h) == 1
          and re.match(r"(Hält 95 %|Holding 95 %)", h[0]) and hat(h[0], NOCH) and "100 %" in h[0])
    return ok, f"Reserve {s.st[RES]} %, Meldung „{(h[0] if h else '')[:150]}…“"
if NEU_130:
    R.append(simulate("Akku voll, sofort halten: 95 %", 5, c12, soc=100, ziel=100, lehnt_ab=96, user_events=start_halten(t=at(0, 5))))

# 12b) „nur halten“ (ohne Netzladen) bei 97 % und Ziel 100 % → 95 %; bei 93 % → 93 % und kein Wort von der Obergrenze
def c12b(s):
    h = gehalten(s)
    return (not s.errors and not s.abgelehnt and not fehler(s) and s.st[RES] == "95" and len(h) == 1 and hat(h[0], NOCH)), \
        f"Reserve {s.st[RES]} %, Meldung „{(h[0] if h else '')[:110]}…“"
def c12c(s):
    h = gehalten(s)
    return (not s.errors and not fehler(s) and s.st[RES] == "93" and len(h) == 1 and not hat(h[0], NOCH)
            and ("entlädt sich bis dahin nicht weiter" in h[0] or "is not discharged any further" in h[0])), \
        f"Reserve {s.st[RES]} %, Meldung „{(h[0] if h else '')[:110]}…“"
if NEU_130:
    R.append(simulate("nur halten bei 97 %: 95 %", 5, c12b, soc=97.4, ziel=100, lehnt_ab=96, eingaben={"grid_charge": False}, user_events=start_halten()))
    R.append(simulate("nur halten bei 93 %: 93 %, ohne Hinweis", 5, c12c, soc=93.4, ziel=100, lehnt_ab=96, eingaben={"grid_charge": False}, user_events=start_halten()))

# 13) Schreiben scheitert bei 50 % (Web-Zugang) → Meldung wie bisher, ohne den Hinweis
def c13(s):
    f = fehler(s)
    alt = "Der Akku wird gerade NICHT gehalten – Wechselrichter bzw. Web-Zugang von fronius_modbus prüfen."
    en = "The battery is NOT being held right now – check the inverter or the web access of fronius_modbus."
    return (not s.errors and len(f) == 1 and not hat_hinweis(f[0]) and (alt in f[0] or en in f[0])), f"Meldung „{(f[0] if f else '')[:150]}…“"
R.append(simulate("Schreiben scheitert bei 50 % (kein Hinweis)", 5, c13, soc=60, lehnt_ab=0, user_events=start_halten()))

# 14) Obergrenze in der Automation auf 100 % angehoben, der Wechselrichter lehnt 100 % ab → „Achtung“ mit dem Hinweis,
#     die „Höchste Notstromreserve“ niedriger zu stellen; Reserve bleibt 5 %. Sobald der Ladestand unter 100 % fällt,
#     holt der Takt das Halten mit 99 % nach.
def c14(s):
    f = fehler(s)
    ok = (not s.errors and f and s.abgelehnt and s.abgelehnt[0][1] == 100 and hat_hinweis(f[0]) and hat(f[0], OBEN) and "100 %" in f[0]
          and re.match(r"(Achtung|Warning)", f[0]) and gehalten(s) and s.st[RES] == "99")
    return ok, f"abgelehnt {[v for _, v in s.abgelehnt]}, Meldung „{(f[0] if f else '')[:190]}…“, danach Reserve {s.st[RES]} %"
if NEU_130:
    R.append(simulate("Obergrenze 100 %, Wechselrichter lehnt 100 % ab", 60, c14, soc=97, ziel=100, lehnt_ab=100, eingaben={"reserve_max": 100},
                      user_events=start_halten(minuten_bis=120)))

# 15) Vorgabe der Meldung (Seitenleiste): Fehler in eigener Meldung, damit „Hält …“/„Beendet …“ sie nicht ersetzt
def c15(s):
    ids = [k for t, k, m in s.seite]
    f = [m for t, k, m in s.seite if k == "akku_laden_halten_fehler"]
    ok = (not s.errors and ids[:1] == ["akku_laden_halten"] and "akku_laden_halten_fehler" in ids and set(ids) == {"akku_laden_halten", "akku_laden_halten_fehler"}
          and all(re.match(r"(Achtung|Warning)", m) for m in f) and ids[-1] == "akku_laden_halten")
    return ok, f"Kennungen {ids}"
if NEU_130:
    R.append(simulate("Vorgabe: Fehler als eigene Meldung", 60, c15, soc=97, ziel=100, lehnt_ab=100, standard_meldung=True, eingaben={"reserve_max": 100},
                      user_events=start_halten(minuten_bis=120)))

# 16) Feineinstellung der Karte geht vor der Eingabe: o=90 → hält 90 %; außerhalb des Bereichs gilt der Grenzwert (30 → 50)
def c16(n):
    def c(s):
        return (not s.errors and not fehler(s) and s.st[RES] == str(n) and len(gehalten(s)) == 1), f"Reserve {s.st[RES]} % (erwartet {n})"
    return c
if NEU_130:
    R.append(simulate("Feineinstellung 90 %: hält 90 %", 5, c16(90), soc=100, ziel=100, werte='{"o": 90}', user_events=start_halten(t=at(0, 5))))
    R.append(simulate("Feineinstellung 30 % gilt als 50 %", 5, c16(50), soc=70, ziel=60, werte='{"o": 30}', user_events=start_halten()))
    R.append(simulate("Feineinstellung 100 % vor Eingabe 95 %", 5, c16(100), soc=100, ziel=100, werte='{"n": 1, "o": "100"}', user_events=start_halten(t=at(0, 5))))

# 17) Unsinn im Text-Helfer → es gilt die Eingabe (95 %)
if NEU_130:
    for w in ('{"o": "abc"}', '{"o": true}', '{"o": null}', "kaputt", '[1, 2]', ""):
        R.append(simulate(f"Feineinstellung unbrauchbar ({w or 'leer'}): Eingabe gilt", 5, c16(95), soc=100, ziel=100, werte=w, user_events=start_halten(t=at(0, 5))))

# 18) Schreiben kommt erst nicht an (Web-Zugang weg) → „Achtung“; nach einem Neustart von Home Assistant wird das Halten
#     nachgeholt – mit 95 %, obwohl der Ladestand noch darüber liegt. Bei 95 % kein Hinweis auf die Obergrenze
#     (95 % nimmt der GEN24 an; gescheitert ist der Web-Zugang).
def c18(s):
    f, h = fehler(s), gehalten(s)
    ok = (not s.errors and len(f) == 1 and re.match(r"(Achtung|Warning)", f[0]) and not hat_hinweis(f[0]) and s.st[RES] == "95" and len(h) == 1
          and re.match(r"(Nachgeholt: Hält 95 %|Caught up: Holding 95 %)", h[0]) and hat(h[0], NOCH) and [v for _, v in s.abgelehnt] == [95])
    return ok, f"abgelehnt {[v for _, v in s.abgelehnt]}, Reserve {s.st[RES]} %, Meldung „{(h[0] if h else '')[:110]}…“"
if NEU_130:
    R.append(simulate("Neustart: Halten mit 95 % nachgeholt", 12, c18, soc=100, ziel=100, web_tot=[(at(0), at(4))], neustart=[at(7, 30)],
                      user_events=start_halten(minuten_bis=240, t=at(0, 5))))
    R.append(simulate("Takt: Halten mit 95 % nachgeholt", 20, c18, soc=100, ziel=100, web_tot=[(at(0), at(4))],
                      user_events=start_halten(minuten_bis=240, t=at(0, 5))))


# ---- ab 1.33.0: Halten über die Entladesperre (Speicher-Steuermodus „block_discharging“ über Modbus) ----
# Erwartet wird überall: Die Notstromreserve wird nie geschrieben, „Reserve vorher“ bleibt 0, und am Ende ist der Merker
# aus und die Sperre wirklich weg (bzw. im Halten: an und wirksam).
NEU_134 = "hold_block" in open(BP, encoding="utf-8").read() or bool(os.environ.get("ALT_PRUEFEN"))
MB = {"hold_block": True, "backup_entities": [BACKUP]}
BLOCK = "block_discharging"
GESPERRT = ("Entladen gesperrt", "discharging blocked")
NIE_RESERVE = lambda s: not s.web and not s.abgelehnt and float(s.st[VORHER]) == 0 and s.st[RES] == "5"
schrieb = lambda s, o=None: [t for t, x in s.lh_modbus if o is None or x == o]
im_wr = lambda s, o, wer="lh": [b for a, b, w in s.modbus if w == f"steuermodus={o}" + ("" if wer == "steuerung" else f" ({wer})")]
ende_msg = lambda s: [m for t, a, m in s.notes if a == "ende"]
haelt = lambda s: s.st[HOLD] == "on" and s.st[MARKER] == "on" and s.st[STM] == BLOCK and s.sperre
frei = lambda s: s.st[HOLD] == "off" and s.st[MARKER] == "off" and s.st[STM] != BLOCK and not s.sperre


# M1) Laden bis zum Ziel, dann sperren – erst nach „auto“ der Akku-Steuerung und ihrem Raten-Reset (≥ 15 s danach)
def m1(s):
    auto, b = im_wr(s, "auto", "steuerung"), im_wr(s, BLOCK)
    d = (b[0] - auto[0]).total_seconds() if auto and b else None
    st = [m for t, a, m in s.notes if a == "start"]
    ok = (not s.errors and NIE_RESERVE(s) and haelt(s) and len(schrieb(s)) == 1 and d is not None and d >= 15 and s.soc >= 49.9 and not fehler(s)
          and len(st) == 1 and hat(st[0], ("sperrt dann das Entladen", "then blocks discharging")) and len(gehalten(s)) == 1 and hat(gehalten(s)[0], GESPERRT))
    return ok, f"Sperre {d:.0f} s nach auto, Ladestand am Ende {s.soc:.2f} %, Reserve nie geschrieben: {NIE_RESERVE(s)}" if d is not None else f"keine Sperre; Reserve {s.web}"
if NEU_134:
    R.append(simulate("Sperre: laden bis Ziel, dann sperren", 30, m1, soc=46, eingaben=MB, user_events=start_halten()))
    R.append(simulate("Sperre: Einstellung der Karte (s=1) statt Eingabe", 30, m1, soc=46, eingaben={"backup_entities": [BACKUP]}, werte='{"s": 1}',
                      user_events=start_halten()))

# M2) Akku voll, sofort halten bei 100 %: kein Kappen, kein Wort von 95 %, der Ladestand bleibt
def m2(s):
    h, b = gehalten(s), schrieb(s, BLOCK)
    ok = (not s.errors and NIE_RESERVE(s) and haelt(s) and len(b) == 1 and b[0] <= at(0, 7) and s.soc >= 99.9 and len(h) == 1
          and re.match(r"(Hält 100 %|Holding 100 %)", h[0]) and hat(h[0], GESPERRT) and "95" not in h[0] and not fehler(s))
    return ok, f"gesperrt um {b[0]:%H:%M:%S}, Ladestand nach 30 min {s.soc:.2f} %, Meldung „{h[0][:70]}…“" if b and h else "keine Sperre"
if NEU_134:
    R.append(simulate("Sperre: sofort halten bei 100 %", 30, m2, soc=100, ziel=100, eingaben=MB, user_events=start_halten(minuten_bis=240, t=at(0, 5))))

# M3) Die Sperre fällt nach einer Stunde von selbst (Rückfallzeit ohne Erneuern): Der Abgleich setzt sie innerhalb von
#     5 Minuten neu. Meldung nur zur vollen/halben Stunde, ins Logbuch immer.
def m3(meldung):
    def c(s):
        b = schrieb(s, BLOCK)
        neu = [m for m in gehalten(s) if hat(m, ("war nicht mehr gesetzt", "was no longer set"))]
        log = [m for t, m in s.logbuch if hat(m, ("neu gesetzt", "set again"))]
        ok = (not s.errors and NIE_RESERVE(s) and haelt(s) and len(b) == 2 and (b[1] - s.rueckfall[0]).total_seconds() <= 300
              and s.tief >= 59.6 and len(neu) == (1 if meldung else 0) and len(log) == 1 and not fehler(s))
        return ok, f"neu gesperrt {(b[1] - s.rueckfall[0]).total_seconds():.0f} s nach dem Rückfall, tiefster Stand {s.tief:.2f} %, Meldungen {len(neu)}, Logbuch {len(log)}" if len(b) > 1 else "nicht neu gesperrt"
    return c
if NEU_134:
    R.append(simulate("Sperre: fällt nach 58 min, neu gesetzt (mit Meldung)", 90, m3(True), soc=60, eingaben=MB, rueckfall=(at(58), True),
                      user_events=start_halten(minuten_bis=240)))
    R.append(simulate("Sperre: fällt nach 61 min, neu gesetzt (nur Logbuch)", 90, m3(False), soc=60, eingaben=MB, rueckfall=(at(61), True),
                      user_events=start_halten(minuten_bis=240)))

# M3c) Rückfall, aber die Auswahl zeigt weiter die Sperre: Nach 5 min Entladen schreibt die Automation neu und warnt
def m3c(s):
    f, b = fehler(s), schrieb(s, BLOCK)
    ok = (not s.errors and NIE_RESERVE(s) and haelt(s) and len(b) == 2 and len(f) == 1 and hat(f[0], ("entlädt seit 5 Minuten", "has been discharging for 5 minutes"))
          and 300 <= (b[1] - s.rueckfall[0]).total_seconds() <= 310 and s.tief >= 59.5)
    return ok, f"neu geschrieben {(b[1] - s.rueckfall[0]).total_seconds():.0f} s nach dem Rückfall, tiefster Stand {s.tief:.2f} %, Warnungen {len(f)}" if len(b) > 1 else "nicht neu geschrieben"
if NEU_134:
    R.append(simulate("Sperre: wirkt nicht mehr, Auswahl zeigt sie weiter", 90, m3c, soc=60, eingaben=MB, rueckfall=(at(61), False),
                      user_events=start_halten(minuten_bis=240)))

# M4) Ende durch Uhrzeit, durch den Schalter und durch eine andere Automation (Knopf in der Meldung, Zeitplan):
#     „auto“ mit Kontrolle, Merker aus, Meldung
def m4(bis_spaetestens):
    def c(s):
        a, e = im_wr(s, "auto"), ende_msg(s)
        ok = (not s.errors and NIE_RESERVE(s) and frei(s) and s.st[STM] == "auto" and len(a) == 1 and a[0] <= bis_spaetestens and len(e) == 1
              and hat(e[0], ("Entladesperre gelöst", "Discharge block released")) and not fehler(s) and schrieb(s) == schrieb(s, BLOCK)[:1] + schrieb(s, "auto"))
        return ok, f"auto um {a[0]:%H:%M:%S}, Meldung „{e[0][:60]}…“" if a and e else f"kein auto; Steuermodus {s.st[STM]}, Merker {s.st.get(MARKER)}"
    return c
if NEU_134:
    R.append(simulate("Sperre: Ende durch die Uhrzeit", 30, m4(at(20, 3)), soc=60, eingaben=MB, user_events=start_halten(minuten_bis=20)))
    R.append(simulate("Sperre: Ende durch den Schalter", 30, m4(at(12, 3)), soc=60, eingaben=MB, user_events=start_halten() + [(at(12), HOLD, "off", U)]))
    R.append(simulate("Sperre: Ende durch eine andere Automation (Knopf)", 30, m4(at(12, 3)), soc=60, eingaben=MB,
                      user_events=start_halten() + [(at(12), HOLD, "off", (None, "knopf"))]))

# M5) Das Lösen scheitert 8 Minuten lang (Modbus antwortet nicht): Fehlermeldung, der Merker bleibt an, neuer Versuch
#     alle 5 Minuten; danach gelöst und gemeldet
def m5(s):
    f, e, a = fehler(s), ende_msg(s), im_wr(s, "auto")
    ok = (not s.errors and NIE_RESERVE(s) and frei(s) and s.st[STM] == "auto" and 1 <= len(f) <= 3 and all(hat(m, ("steht noch auf", "is still on")) for m in f)
          and len(a) == 1 and at(28) <= a[0] <= at(30, 5) and len(e) == 1 and hat(e[0], ("nachträglich gelöst", "released afterwards"))
          and len(schrieb(s, "auto")) >= 11)
    return ok, f"{len(schrieb(s, 'auto'))} Versuche, Fehlermeldungen {len(f)}, gelöst um {a[0]:%H:%M:%S}" if a else f"nie gelöst; Merker {s.st.get(MARKER)}, Meldungen {len(f)}"
if NEU_134:
    R.append(simulate("Sperre: Lösen scheitert 8 min", 40, m5, soc=60, eingaben=MB, modbus_verloren=[(at(19, 30), at(28))], user_events=start_halten(minuten_bis=20)))

# M6) Stromausfall: Die Sperre geht sofort weg – nicht erst nach den 30 s des alten Auslösers
def m6(s):
    a, e = im_wr(s, "auto"), ende_msg(s)
    d = (a[0] - at(10)).total_seconds() if a else None
    ok = (not s.errors and NIE_RESERVE(s) and frei(s) and d is not None and d <= 3 and len(e) == 1 and hat(e[0], ("Stromausfall erkannt", "power outage detected"))
          and len(s.notes) == 2)
    return ok, f"auto {d:.0f} s nach dem Ausfall" if d is not None else "Sperre nicht gelöst"
if NEU_134:
    R.append(simulate("Sperre: Stromausfall im Halten", 20, m6, soc=60, eingaben=MB, user_events=start_halten() + [(at(10), BACKUP, "on", None)]))

# M6b) Stromausfall, während der Lauf nach dem Laden auf die Akku-Steuerung wartet (ihr „auto“ hängt): Der wartende Lauf
#      gibt sofort auf, der Ausfall-Lauf räumt auf – es wird nie gesperrt. Ab 1.74.0 (B-183) sagt die Meldung erst „beendet“, wenn der
#      Wechselrichter nicht mehr „Laden aus Netz“ zeigt; bis dahin warnt sie genau einmal, und der Merker bleibt für eine späte Sperre an.
def m6b(s):
    d = (s.changed[HOLD] - (TZ + timedelta(seconds=40))).total_seconds() if s.st[HOLD] == "off" else None
    warn, ende = fehler(s), [t for t, a, m in s.notes if a == "ende"]
    ok = (not s.errors and NIE_RESERVE(s) and frei(s) and s.st[STM] == "auto" and not schrieb(s, BLOCK) and d is not None and 0 <= d <= 3
          and len(ende) == 1 and ende[0] >= s.changed[STM] and len(warn) == 1 and "charge_from_grid" in warn[0])
    return ok, f"Schalter aus {d:.0f} s nach dem Ausfall, nie gesperrt, Warnungen {len(warn)}, „auto“ {s.changed[STM]:%H:%M:%S}, beendet {', '.join(f'{t:%H:%M:%S}' for t in ende)}" if d is not None else f"nicht beendet; Schalter {s.st[HOLD]}"
if NEU_134:
    R.append(simulate("Sperre: Stromausfall während der Wartezeit", 30, m6b, soc=46, eingaben=MB, modbus_tot=[(TZ, TZ + timedelta(minutes=5))],
                      user_events=start_halten() + [(TZ + timedelta(seconds=40), BACKUP, "on", None)]))

# M6c) ohne eingetragene Sensoren: Start- und Halte-Meldung warnen deutlich
def m6c(s):
    h = gehalten(s)
    ok = not s.errors and haelt(s) and len(h) == 1 and hat(h[0], ("keine Sensoren für den Stromausfall", "no sensors for a power outage")) and re.search(r"ACHTUNG|WARNING", h[0])
    return ok, f"Meldung „…{h[0][-150:]}“" if h else "keine Meldung"
if NEU_134:
    R.append(simulate("Sperre: ohne Ausfall-Sensoren deutliche Warnung", 5, m6c, soc=60, eingaben={"hold_block": True}, user_events=start_halten()))

# M7) Home Assistant fällt mitten im Halten aus und kommt wieder: Sperre noch da → nichts; Sperre inzwischen weg → neu
#     setzen; Zeit inzwischen abgelaufen → lösen
def m7a(s):
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and len(schrieb(s)) == 1 and len(s.notes) == 1), f"Schreibbefehle {len(schrieb(s))}, Meldungen {len(s.notes)}"
def m7b(s):  # „seit wann“ des Akku-Modus beginnt mit dem Neustart neu, darum erst der nächste 5-Minuten-Takt (B-267)
    b = schrieb(s, BLOCK)
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and len(b) == 2 and at(20) <= b[1] <= at(25, 2)), f"neu gesperrt um {b[1]:%H:%M:%S}" if len(b) > 1 else "nicht neu gesperrt"
def m7c(s):
    a, e = im_wr(s, "auto"), ende_msg(s)
    ok = (not s.errors and NIE_RESERVE(s) and frei(s) and a and at(40) <= a[0] <= at(40, 3) and len(e) == 1
          and hat(e[0], ("Zeit während eines Neustarts abgelaufen", "time ran out during a restart")))
    return ok, f"gelöst um {a[0]:%H:%M:%S}" if a else "nicht gelöst"
if NEU_134:
    R.append(simulate("Sperre: Neustart im Halten, Sperre steht", 30, m7a, soc=60, eingaben=MB, ha_aus=[(at(10), at(20))], user_events=start_halten(minuten_bis=240)))
    R.append(simulate("Sperre: Neustart im Halten, Sperre weg", 30, m7b, soc=60, eingaben=MB, ha_aus=[(at(10), at(20))], rueckfall=(at(15), True),
                      user_events=start_halten(minuten_bis=240)))
    R.append(simulate("Sperre: Zeit läuft ab, während Home Assistant steht", 50, m7c, soc=60, eingaben=MB, ha_aus=[(at(10), at(40))], user_events=start_halten(minuten_bis=30)))

# M8) „Entladen“ von Hand im Halten: beendet den Lauf; den Steuermodus schreibt die Akku-Steuerung, nicht Laden & Halten
def m8(s):
    e = ende_msg(s)
    ok = (not s.errors and NIE_RESERVE(s) and s.st[HOLD] == "off" and s.st[MARKER] == "off" and s.st[STM] == "discharge_to_grid" and not schrieb(s, "auto")
          and len(e) == 1 and hat(e[0], ("„Entladen“ gewählt", "“Discharge” selected")) and [t for t, a, m in s.notes if a == "ende"][0] <= at(10, 5))
    return ok, f"Steuermodus {s.st[STM]}, Merker {s.st[MARKER]}, Meldung „{e[0][:60]}…“" if e else f"nicht beendet; Schalter {s.st[HOLD]}"
if NEU_134:
    R.append(simulate("Sperre: Entladen von Hand", 15, m8, soc=60, eingaben=MB, user_events=start_halten() + [(at(10), MODUS, "Entladen", U)]))

# M9) Ziel im Halten angehoben: lädt nach und sperrt wieder. Ziel gesenkt: nichts (die Sperre hält den Stand, der da ist)
def m9(s):
    b = schrieb(s, BLOCK)
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and len(b) == 2 and 69.9 <= s.soc <= 70.3 and not fehler(s)), f"{len(b)}-mal gesperrt, Ladestand {s.soc:.2f} %"
def m9b(s):
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and len(schrieb(s)) == 1 and len(s.notes) == 1 and s.soc >= 59.9), f"Schreibbefehle {len(schrieb(s))}, Ladestand {s.soc:.2f} %"
if NEU_134:
    R.append(simulate("Sperre: Ziel im Halten angehoben", 60, m9, soc=60, eingaben=MB, user_events=start_halten(minuten_bis=240) + [(at(10), ZIEL, "70.0", U)]))
    R.append(simulate("Sperre: Ziel im Halten gesenkt", 30, m9b, soc=60, eingaben=MB, user_events=start_halten(minuten_bis=240) + [(at(10), ZIEL, "40.0", U)]))

# M10) Die Lade-Bremse greift 10 Minuten ein (pv_charge_limit): Laden & Halten wartet (Logbuch), kein Hin und Her;
#      nach ihrem Ende sperrt der Abgleich wieder
def m10(s):
    b = schrieb(s, BLOCK)
    waehrend = [t for t in schrieb(s) if at(10) <= t <= at(20, 5)]
    log = [m for t, m in s.logbuch if hat(m, ("Lade-Bremse", "charge brake"))]
    ok = (not s.errors and NIE_RESERVE(s) and haelt(s) and len(b) == 2 and not waehrend and at(20, 5) < b[1] <= at(25, 2) and log and not fehler(s))
    return ok, f"während der Bremse {len(waehrend)} Schreibbefehle, danach gesperrt um {b[1]:%H:%M:%S}, Logbuch {len(log)}" if len(b) > 1 else f"nicht wieder gesperrt ({len(b)})"
if NEU_134:
    R.append(simulate("Sperre: Lade-Bremse hat Vorrang", 40, m10, soc=60, eingaben=MB, bremse=[(at(10), at(20))], user_events=start_halten(minuten_bis=240)))

# M11) Schalter „Ladesperre“ beim Start an → der Lauf hält wie bisher über die Notstromreserve
def m11(s):
    return (not s.errors and not schrieb(s) and s.st[MARKER] == "off" and s.st[RES] == "50" and float(s.st[VORHER]) == 5 and len(gehalten(s)) == 1
            and hat(gehalten(s)[0], ("(Notstromreserve)", "(backup reserve)"))), f"Reserve {s.st[RES]} %, Schreibbefehle in die Auswahl {len(schrieb(s))}"
if NEU_134:
    R.append(simulate("Sperre gewählt, aber Ladesperre an: Notstromreserve", 5, m11, soc=60, eingaben=MB, ladesperre="on", user_events=start_halten()))

# M12) Start nicht möglich: Steuermodus nicht eingetragen / nicht lesbar / Option fehlt / Merker-Helfer fehlt /
#      Ende nicht in der Zukunft → „nicht gestartet“, Schalter aus, nichts geschrieben
def m12(teil):
    def c(s):
        f = fehler(s)
        ok = (not s.errors and NIE_RESERVE(s) and not schrieb(s) and s.st[HOLD] == "off" and s.st.get(MARKER, "off") == "off" and len(f) == 1 and hat(f[0], teil)
              and len(s.notes) == 1 and s.st[MODUS] == "Automatik")
        return ok, f"Meldung „{f[0][:110]}“" if f else f"keine Fehlermeldung; Schalter {s.st[HOLD]}, Meldungen {[a for _, a, _ in s.notes]}"
    return c
if NEU_134:
    R.append(simulate("Sperre: Steuermodus nicht eingetragen", 5, m12(("nicht eingetragen", "is not set")), soc=46, storage="", eingaben=MB, user_events=start_halten()))
    R.append(simulate("Sperre: Steuermodus nicht lesbar", 5, m12(("nicht lesbar", "cannot be read")), soc=46, eingaben=MB,
                      user_events=[(at(0, 30), STM, "unavailable", None)] + start_halten()))
    R.append(simulate("Sperre: Option fehlt", 5, m12(("kennt die Option", "does not know the option")), soc=46, eingaben=MB,
                      optionen=["auto", "charge_from_grid", "discharge_to_grid"], user_events=start_halten()))
    R.append(simulate("Sperre: Merker-Helfer fehlt", 5, m12(("fehlt", "is missing")), soc=46, eingaben=MB, ohne=(MARKER,), user_events=start_halten()))
    R.append(simulate("Sperre: Ende nicht in der Zukunft", 5, m12(("liegt nicht in der Zukunft", "is not in the future")), soc=46, eingaben=MB,
                      user_events=start_halten(minuten_bis=3)))

# M13) Einstellung mitten im Halten umgestellt: gilt erst ab dem nächsten Start – ein Lauf bleibt bei seiner Methode
def m13a(s):
    return (not s.errors and NIE_RESERVE(s) and frei(s) and len(im_wr(s, "auto")) == 1 and len(ende_msg(s)) == 1), \
        f"zu Ende über die Sperre: {frei(s)}, Reserve nie geschrieben: {NIE_RESERVE(s)}"
def m13b(s):
    return (not s.errors and not schrieb(s) and s.st[MARKER] == "off" and [v for _, v in s.web] == [50, 5] and s.st[HOLD] == "off" and float(s.st[VORHER]) == 0), \
        f"Reserve {[v for _, v in s.web]}, Schreibbefehle in die Auswahl {len(schrieb(s))}"
if NEU_134:
    R.append(simulate("Sperre: Einstellung im Halten ausgeschaltet", 30, m13a, soc=60, werte='{"s": 1}', eingaben={"backup_entities": [BACKUP]},
                      user_events=start_halten(minuten_bis=20) + [(at(8), WERTE, '{"s": 0}', U)]))
    R.append(simulate("Notstromreserve: Einstellung im Halten eingeschaltet", 30, m13b, soc=60, werte='{"s": 0}', eingaben={"backup_entities": [BACKUP]},
                      user_events=start_halten(minuten_bis=20) + [(at(8), WERTE, '{"s": 1}', U)]))

# M14) Die Auswahl zeigt nach dem Schreiben etwas Drittes: 5 Versuche, Fehlermeldung „NICHT gehalten“, der Merker bleibt
def m14(s):
    f = fehler(s)
    ok = (not s.errors and NIE_RESERVE(s) and s.st[HOLD] == "on" and s.st[MARKER] == "on" and len(schrieb(s, BLOCK)) >= 5 and f
          and hat(f[0], ("ließ sich nicht auf", "could not be set to")) and "charge_and_discharge_limit" in f[0] and not gehalten(s))
    return ok, f"{len(schrieb(s, BLOCK))} Versuche, Meldung „{f[0][:120]}…“" if f else "keine Fehlermeldung"
if NEU_134:
    R.append(simulate("Sperre: Auswahl zeigt etwas anderes", 4, m14, soc=60, eingaben=MB, anzeige={BLOCK: "charge_and_discharge_limit"},
                      user_events=start_halten(minuten_bis=240)))

# M15) Jemand stellt den Steuermodus im Halten von außen auf „auto“: Der Abgleich sperrt wieder
def m15(s):
    b = schrieb(s, BLOCK)
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and len(b) == 2 and at(15) <= b[1] <= at(15, 2) and s.tief >= 59.7), \
        f"neu gesperrt um {b[1]:%H:%M:%S}, tiefster Stand {s.tief:.2f} %" if len(b) > 1 else "nicht neu gesperrt"
if NEU_134:
    R.append(simulate("Sperre: von außen auf auto gestellt", 30, m15, soc=60, eingaben=MB, user_events=start_halten(minuten_bis=240) + [(at(12), STM, "auto", None)]))

# Merker an, aber der neue Lauf soll über die Reserve halten: ab 1.78.0 löst sein Start die alte Sperre zuerst
NEU_206B = any(x in " ".join(open(BP, encoding="utf-8").read().split()) for x in ("Die Entladesperre vom letzten Lauf ist noch nicht", "The discharge block of the last run is not released"))
# M17) Aufräumen der einen Methode steht noch aus, Start mit der anderen: Der Lauf bleibt bei der Methode, die aufzuräumen ist
def m17a(s):  # Reserve steht noch auf 50 % (vorher 5 %), Einstellung „Sperre“ an → weiter über die Reserve, am Ende wieder 5 %
    return (not s.errors and not schrieb(s) and s.st[MARKER] == "off" and s.st[RES] == "5" and float(s.st[VORHER]) == 0 and s.st[HOLD] == "off"), \
        f"Reserve am Ende {s.st[RES]} %, Schreibbefehle in die Auswahl {len(schrieb(s))}"
def m17b(s):  # Merker noch an, Sperre im Wechselrichter, und das Lösen scheitert gerade (Modbus antwortet 4 min nicht); Einstellung aus
    h = gehalten(s)  # → ab 1.78.0 löst der neue Start zuerst (die Versuche laufen weiter) und hält dann über die Reserve; bis 1.77.0 blieb die Sperre
    if not NEU_206B:
        return (not s.errors and NIE_RESERVE(s) and frei(s) and s.st[STM] == "auto" and len(im_wr(s, "auto")) == 1 and len(h) == 1 and hat(h[0], GESPERRT)), \
            f"am Ende gelöst: {frei(s)}, Reserve nie geschrieben: {NIE_RESERVE(s)}, Meldung „{(h[0] if h else '')[:60]}…“"
    return (not s.errors and not schrieb(s, BLOCK) and frei(s) and s.st[STM] == "auto" and [v for _, v in s.web] == [50, 5] and len(h) == 1 and not hat(h[0], GESPERRT)), \
        f"am Ende gelöst: {frei(s)}, Reserve {[v for _, v in s.web]}, Meldung „{(h[0] if h else '')[:60]}…“"
def m17c(s):  # Merker noch an, Sperre im Wechselrichter, Modbus geht: erst aufräumen, dann der neue Lauf über die Notstromreserve
    return (not s.errors and s.st[MARKER] == "off" and not s.sperre and [o for _, o in s.lh_modbus] == ["auto"] and [v for _, v in s.web] == [50, 5]
            and s.st[HOLD] == "off"), f"Auswahl {[o for _, o in s.lh_modbus]}, Reserve {[v for _, v in s.web]}"
if NEU_134:
    R.append(simulate("Reserve noch aufzuräumen, Start mit Sperre", 30, m17a, soc=60, reserve=50, vorher=5, eingaben=MB, user_events=start_halten(minuten_bis=20)))
    R.append(simulate("Sperre noch aufzuräumen (Modbus hängt), Start mit Reserve", 30, m17b, soc=60, merker="on", eingaben={"backup_entities": [BACKUP]},
                      modbus_verloren=[(at(0), at(4))], user_events=[(at(0, 20), STM, BLOCK, None)] + start_halten(minuten_bis=20)))
    R.append(simulate("Sperre noch aufzuräumen, Start mit Reserve", 30, m17c, soc=60, merker="on", eingaben={"backup_entities": [BACKUP]},
                      user_events=[(at(0, 20), STM, BLOCK, None)] + start_halten(minuten_bis=20)))

# M18) Aufräumen ohne neuen Start: Merker an, Schalter aus, Sperre steht noch (z. B. nach einem Absturz) → der
#      5-Minuten-Takt löst sie
def m18(s):
    a, e = im_wr(s, "auto"), ende_msg(s)
    return (not s.errors and NIE_RESERVE(s) and frei(s) and a and a[0] <= at(5, 3) and len(e) == 1 and hat(e[0], ("nachträglich gelöst", "released afterwards"))), \
        f"gelöst um {a[0]:%H:%M:%S}" if a else "nicht gelöst"
if NEU_134:
    R.append(simulate("Sperre: liegengeblieben, der Takt räumt auf", 10, m18, soc=60, merker="on", eingaben=MB, user_events=[(at(0, 20), STM, BLOCK, None)]))

# M19) Schalter aus während der Wartezeit nach dem Laden bzw. Zeit läuft beim Laden ab: nie gesperrt, Merker aus. Steht der
#      Steuermodus dabei schon auf „auto“, schreibt die Automation höchstens einmal „auto“ nach (räumt eine stehen gebliebene Rate auf)
def m19(s):
    w = [o for _, o in s.lh_modbus]
    return (not s.errors and NIE_RESERVE(s) and w in ([], ["auto"]) and s.out == 100 and s.st[HOLD] == "off" and s.st[MARKER] == "off" and s.st[STM] == "auto" and s.st[MODUS] == "Automatik"), \
        f"Steuermodus {s.st[STM]}, Merker {s.st[MARKER]}, Schreibbefehle {w}"
if NEU_134:
    R.append(simulate("Sperre: aus während der Wartezeit", 30, m19, soc=46, eingaben=MB, user_events=start_halten() + [(TZ + timedelta(seconds=8), HOLD, "off", U)]))
    R.append(simulate("Sperre: Zeit abgelaufen beim Laden", 20, m19, soc=40, ziel=60, eingaben=MB, user_events=start_halten(minuten_bis=12)))
    R.append(simulate("Sperre: aus beim Laden", 20, m19, soc=40, ziel=60, eingaben=MB, user_events=start_halten() + [(at(6), HOLD, "off", U)]))

# M20) Start bei „Entladen“: erst Automatik, dann – nach der Akku-Steuerung – sperren
def m20(s):
    auto, b = im_wr(s, "auto", "steuerung"), im_wr(s, BLOCK)
    d = (b[0] - auto[0]).total_seconds() if auto and b else None
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and d is not None and d >= 15 and len(schrieb(s)) == 1), f"Sperre {d:.0f} s nach auto" if d is not None else "keine Sperre"
if NEU_134:
    R.append(simulate("Sperre: Start bei Entladen", 10, m20, soc=60, modus="Entladen", eingaben=MB, user_events=start_halten()))

# M21) aus und sofort wieder an: erst lösen, dann neu sperren – am Ende wird gehalten
def m21(s):
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and schrieb(s) and [o for _, o in s.lh_modbus] == [BLOCK, "auto", BLOCK]), f"Schreibbefehle {[o for _, o in s.lh_modbus]}"
if NEU_134:
    R.append(simulate("Sperre: aus und gleich wieder an", 20, m21, soc=60, eingaben=MB,
                      user_events=start_halten(minuten_bis=240) + [(at(10), HOLD, "off", U), (at(10, 2), HOLD, "on", U)]))

# M23) Der Wechselrichter fällt kurz vor dem Ende selbst auf „auto“ zurück, die Entlade-Rate steht noch auf 0 %: Am Ende
#      schreibt die Automation einmal „auto“ nach (fronius_modbus stellt dann die Rate zurück) – sonst bliebe sie stehen
def m23(s):
    w = [o for _, o in s.lh_modbus]
    ok = not s.errors and NIE_RESERVE(s) and frei(s) and w == [BLOCK, "auto"] and s.out == 100 and len(ende_msg(s)) == 1 and not fehler(s)
    return ok, f"Schreibbefehle {w}, Entlade-Rate am Ende {s.out} %, Meldungen Ende {len(ende_msg(s))}"
if NEU_134:
    R.append(simulate("Sperre: Rückfall kurz vor dem Ende, Rate aufgeräumt", 30, m23, soc=60, eingaben=MB, rueckfall=(at(17), True),
                      user_events=start_halten(minuten_bis=20)))

# M24) Die Kalibrierhilfe begrenzt beim Start gerade das Entladen (discharge_limit): Die Sperre wird trotzdem gesetzt und am
#      Ende gelöst. Die Kalibrierhilfe löst ihren Merker dann selbst, ohne zu schreiben (Steuermodus ≠ ihrer Option).
def m24(s):
    w = [o for _, o in s.lh_modbus]
    b = schrieb(s, BLOCK)
    return (not s.errors and NIE_RESERVE(s) and frei(s) and w == [BLOCK, "auto"] and s.out == 100 and b[0] <= at(1, 10)), f"Schreibbefehle {w}, gesperrt um {b[0]:%H:%M:%S}" if b else "keine Sperre"
if NEU_134:
    R.append(simulate("Sperre: Start, während die Kalibrierhilfe begrenzt", 30, m24, soc=60, eingaben=MB,
                      user_events=[(at(0, 20), STM, "discharge_limit", None)] + start_halten(minuten_bis=20)))

# M25) Zwischen dem Aktualisieren der Blueprints und „Helfer anlegen“ fehlt der neue Merker-Helfer: Der Weg über die
#      Notstromreserve läuft genau wie vorher (dieselben Prüfungen wie in 1 und 10)
if NEU_134:
    R.append(simulate("ohne Merker-Helfer: Laden bis Ziel und halten", 30, c1, soc=46, ohne=[MARKER], user_events=start_halten()))
    R.append(simulate("ohne Merker-Helfer: im Halten aus", 5, c10, soc=60, ohne=[MARKER], user_events=start_halten() + [(at(3), HOLD, "off", U)]))

# M22) Ohne die neue Einstellung bleibt der 5-Minuten-Takt still (kein Lauf, kein „ausgelöst“ im Logbuch)
if NEU_134:
    probe = Sim(T0, soc=60, user_events=start_halten(minuten_bis=240))
    laeufe = 0
    for _ in range(40 * 60):
        vor = len(probe.queue) + (probe.cur is not None)
        probe.step()
    takt = [t for t in probe.BLUE["triggers"] if t.get("id") in ("abgleich", "entlaedt", "ausfall_sofort", "entladen")]
    still = all(not all(probe.cond(c, probe.base_ctx({"id": t["id"]})) for c in probe.BLUE["conditions"]) for t in takt)
    print(f"{'ok ' if still and len(takt) == 4 else 'FEHLER'} Sperre aus: die vier neuen Auslöser starten keinen Lauf ({len(takt)} geprüft)")
    R.append(still and len(takt) == 4)

# ---- ab 1.38.0 (B-038): Akku-Steuerung sperrt am Ziel direkt (Sim(direkt=True)) – Laden & Halten selbst unverändert ----
# D1) Laden bis zum Ziel: Die Sperre kommt von der Akku-Steuerung, nie „auto“ dazwischen, kein Raten-Reset, der Akku entlädt nach
#     dem Ziel keine Sekunde; Laden & Halten meldet „Hält …“ wie bisher (sein eigenes Schreiben ändert nichts mehr)
def d1(s):
    b_st, a_st = im_wr(s, BLOCK, "steuerung"), im_wr(s, "auto", "steuerung")
    h = gehalten(s)
    ok = (not s.errors and NIE_RESERVE(s) and haelt(s) and b_st and not a_st and not fehler(s) and len(h) == 1 and hat(h[0], GESPERRT)
          and s.soc >= s.peak - 1e-9 and s.soc >= 49.9 and not [p for p in s.pending if p[1] == "reset"])
    return ok, (f"gesperrt von der Akku-Steuerung um {b_st[0]:%H:%M:%S}, auto der Akku-Steuerung {len(a_st)}×, Ladestand {s.soc:.3f} % "
                f"(Spitze {s.peak:.3f} %), Meldung „{h[0][:40]}…“" if b_st and h else f"keine Sperre der Akku-Steuerung; Modbus {s.modbus}")
if NEU_134:
    R.append(simulate("Akku-Steuerung 1.38.0: laden bis Ziel, direkt sperren", 30, d1, soc=46, eingaben=MB, direkt=True, user_events=start_halten()))
    # zum Vergleich der alte Weg: Der Akku entlädt nach dem Ziel kurz (das soll D1 nicht mehr)
    alt = Sim(T0, soc=46, eingaben=MB, user_events=start_halten())
    for _ in range(30 * 60):
        alt.step()
    print(f"   (bisher: nach dem Ziel {(alt.peak - alt.soc) * 128:.1f} Wh entladen, Sperre {(im_wr(alt, BLOCK)[0] - im_wr(alt, 'auto', 'steuerung')[0]).total_seconds():.0f} s nach auto)")

# D2) Ziel im Halten angehoben: noch einmal laden, am neuen Ziel wieder direkt gesperrt
def d2(s):
    b_st, a_st = im_wr(s, BLOCK, "steuerung"), im_wr(s, "auto", "steuerung")
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and len(b_st) == 2 and not a_st and s.soc >= 59.9 and not fehler(s)), \
        f"Sperren der Akku-Steuerung {len(b_st)}×, auto {len(a_st)}×, Ladestand {s.soc:.2f} %"
if NEU_134:
    R.append(simulate("Akku-Steuerung 1.38.0: Ziel im Halten angehoben", 70, d2, soc=46, eingaben=dict(MB, grid_charge=True), direkt=True,
                      user_events=start_halten(minuten_bis=240) + [(at(25), ZIEL, "60", U)]))

# D3) Stromausfall genau beim Ziel: Die Sperre ist sofort weg – Laden & Halten löst sie, oder (Ausfall vor dem Schreiben) die
#     Akku-Steuerung schreibt nach „Automatik“ selbst „auto“, weil Laden & Halten nicht mehr hält
TZD = None
if NEU_134:
    probe = Sim(T0, soc=46, eingaben=MB, direkt=True, user_events=start_halten())
    for _ in range(30 * 60):
        probe.step()
        if probe.st[STM] == BLOCK:
            TZD = probe.now
            break
def d3(s):
    # das erste „auto“ nach der Sperre zählt; ab 1.79.0 (B-217) schreibt Laden & Halten zur Sicherheit rund 10 s später noch einmal „auto“
    b = im_wr(s, BLOCK) + im_wr(s, BLOCK, "steuerung")
    a = [t for t in sorted(im_wr(s, "auto") + im_wr(s, "auto", "steuerung")) if t >= max(b + [TZD])]
    return (not s.errors and NIE_RESERVE(s) and frei(s) and s.st[STM] == "auto" and s.out == 100 and a and (a[0] - TZD).total_seconds() <= 5), \
        f"gelöst {(a[0] - TZD).total_seconds():.0f} s nach der Sperre" if a else f"nicht gelöst; Steuermodus {s.st[STM]}, Merker {s.st.get(MARKER)}"
if NEU_134:
    for d in (-1, 0, 1, 2):
        R.append(simulate(f"Akku-Steuerung 1.38.0: Stromausfall {d:+d} s am Ziel", 30, d3, soc=46, eingaben=MB, direkt=True,
                          user_events=start_halten() + [(TZD + timedelta(seconds=d), BACKUP, "on", None)]))

# D4) Laden & Halten wird genau beim Ziel ausgeschaltet: am Ende frei (auto), nichts bleibt gesperrt
def d4(s):
    return (not s.errors and NIE_RESERVE(s) and frei(s) and s.st[STM] == "auto" and s.out == 100), \
        f"Steuermodus {s.st[STM]}, Merker {s.st.get(MARKER)}, Rate {s.out} %"
if NEU_134:
    for d in (-1, 0, 1, 2, 30):
        R.append(simulate(f"Akku-Steuerung 1.38.0: Schalter aus {d:+d} s am Ziel", 30, d4, soc=46, eingaben=MB, direkt=True,
                          user_events=start_halten() + [(TZD + timedelta(seconds=d), HOLD, "off", U)]))

# D5) Merker der Lade-Bremse beim Ziel an: kein direktes Sperren; Laden & Halten wartet wie bisher und sperrt danach
#     (nur der Merker: die nachgebaute Lade-Bremse schriebe pv_charge_limit, und das Ziel käme nie)
def d5(s):
    b_st = im_wr(s, BLOCK, "steuerung")
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and not b_st and schrieb(s, BLOCK)), f"Sperre der Akku-Steuerung {len(b_st)}×, von Laden & Halten {len(schrieb(s, BLOCK))}×"
if NEU_134:
    R.append(simulate("Akku-Steuerung 1.38.0: Lade-Bremse beim Ziel", 40, d5, soc=46, eingaben=MB, direkt=True,
                      user_events=start_halten() + [(TZD - timedelta(seconds=5), BREMSE, "on", None), (TZD + timedelta(minutes=1), BREMSE, "off", None)]))

# D6) Modbus hängt am Ziel 5 min: Die Akku-Steuerung gibt nach 60 s auf (Akku-Modus „Automatik“), danach wie bisher – am Ende hält
#     Laden & Halten, ohne Fehler
def d6(s):
    return (not s.errors and NIE_RESERVE(s) and haelt(s)), f"Steuermodus {s.st[STM]}, Sperre wirkt {s.sperre}, Fehler {len(fehler(s))}"
if NEU_134:
    R.append(simulate("Akku-Steuerung 1.38.0: Modbus hängt am Ziel 5 min", 40, d6, soc=46, eingaben=MB, direkt=True,
                      modbus_tot=[(TZD - timedelta(seconds=1), TZD + timedelta(minutes=5))], user_events=start_halten()))

# ---- B-206: Entladesperre nur für diesen Lauf (Schlüssel „e“ in den Feineinstellungen = Zustand von „Halten bis“) ----
NEU_206 = "halten_e" in open(BP, encoding="utf-8").read()
AUSFALL = {"backup_entities": [BACKUP]}  # hold_block bleibt aus: Die Sperre kommt nur über „e“
BIS_TXT = lambda m: (T0 + timedelta(minutes=m)).strftime("%Y-%m-%d %H:%M:%S")


def start_einmal(minuten_bis=45, t=at(1), e=None, **rest):
    """wie die Karte: „Halten bis“, dann „e“ (mit den übrigen Feineinstellungen), dann der Schalter – alles in derselben Sekunde"""
    return [(t, BIS, T0 + timedelta(minutes=minuten_bis), U), (t, WERTE, json.dumps(dict(rest, e=e or BIS_TXT(minuten_bis)), separators=(",", ":")), U),
            (t, HOLD, "on", U)]


# E1) Ziel 100 %, „ja“: lädt bis 100, sperrt dann, hält 100 (nicht 95); „e“ ist beim Start verbraucht, die Reserve nie geschrieben
def e1(s):
    st, h = [m for t, a, m in s.notes if a == "start"], gehalten(s)
    ok = (not s.errors and NIE_RESERVE(s) and haelt(s) and not fehler(s) and s.st[WERTE] == "{}" and s.werte_log == [(at(1), "{}")] and s.soc >= 99.9
          and len(st) == 1 and hat(st[0], ("sperrt dann das Entladen", "then blocks discharging")) and len(h) == 1 and hat(h[0], GESPERRT) and "100 %" in h[0])
    return ok, f"Ladestand {s.soc:.2f} %, Feineinstellungen {s.st[WERTE]!r} um {[f'{t:%H:%M:%S}' for t, _ in s.werte_log]}, Meldung „{(h[0] if h else '')[:60]}…“"
if NEU_206:
    for d in (False, True):
        R.append(simulate(f"Einmal-Sperre: laden bis 100 % und dort halten{' (direkt)' if d else ''}", 60, e1, soc=97, ziel=100, lehnt_ab=96, werte="", direkt=d,
                          eingaben=AUSFALL, user_events=start_einmal(240)))

# E2) Akku schon voll: sofort gesperrt; am Ende gelöst, ohne „e“
def e2(s):
    w = [o for _, o in s.lh_modbus]
    return (not s.errors and NIE_RESERVE(s) and frei(s) and w == [BLOCK, "auto"] and schrieb(s, BLOCK)[0] <= at(1, 2) and s.st[WERTE] == "{}"
            and s.tief >= 99.8 - 400 / 128 / 6 and s.out == 100), f"Schreibbefehle {w}, tiefster Stand {s.tief:.2f} %"
if NEU_206:
    R.append(simulate("Einmal-Sperre: Akku voll, sofort halten, Ende", 30, e2, soc=100, ziel=100, lehnt_ab=96, werte="", eingaben=AUSFALL, user_events=start_einmal(20)))

# E3) „e“ gilt nicht → Weg über die Notstromreserve mit 95 (bzw. „o“); verbraucht ist es trotzdem, die übrigen Werte bleiben
def e3(reserve, werte):
    def c(s):
        return (not s.errors and not s.lh_modbus and s.st[MARKER] == "off" and s.st[RES] == str(reserve) and s.st[WERTE] == werte), \
            f"Reserve {s.st[RES]} % (erwartet {reserve}), Feineinstellungen {s.st[WERTE]!r}"
    return c
if NEU_206:
    R.append(simulate("Einmal-Sperre: andere Zeit gilt nicht", 5, e3(95, '{"n":1}'), soc=100, ziel=100, werte="", eingaben=AUSFALL, user_events=start_einmal(e=BIS_TXT(60), n=1)))
    R.append(simulate("Einmal-Sperre: Ziel nicht über der Obergrenze", 5, e3(95, "{}"), soc=97, ziel=95, werte="", eingaben=AUSFALL, user_events=start_einmal()))
    R.append(simulate("Einmal-Sperre: Obergrenze 100 %", 5, e3(100, '{"o":100}'), soc=100, ziel=100, werte="", eingaben=AUSFALL, user_events=start_einmal(t=at(0, 5), o=100)))
    R.append(simulate("Einmal-Sperre: Ladesperre an", 5, e3(95, "{}"), soc=100, ziel=100, werte="", ladesperre="on", eingaben=AUSFALL, user_events=start_einmal()))
    R.append(simulate("Einmal-Sperre: Reserve noch zurückzustellen", 5, e3(95, "{}"), soc=100, ziel=100, werte="", reserve=50, vorher=5, eingaben=AUSFALL, user_events=start_einmal()))
    R.append(simulate("Einmal-Sperre: Unsinn im Text", 5, e3(95, '{"e":"' + BIS_TXT(45)), soc=100, ziel=100, werte='{"e":"' + BIS_TXT(45), eingaben=AUSFALL, user_events=start_halten()))

# E4) Obergrenze 90 („o“), Ziel 93: gesperrt; „o“ und „n“ bleiben stehen
def e4(s):
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and s.st[WERTE] == '{"n":0,"o":90}'), f"Merker {s.st[MARKER]}, Feineinstellungen {s.st[WERTE]!r}"
if NEU_206:
    R.append(simulate("Einmal-Sperre: Obergrenze 90 %, Ziel 93 %", 5, e4, soc=93.4, ziel=93, werte="", eingaben=AUSFALL, user_events=start_einmal(n=0, o=90)))

# E5) Nur für einen Lauf: nach dem Ende ein zweiter Start mit demselben „Halten bis“ (wie ein Zeitplan) → Notstromreserve
def e5(s):
    return (not s.errors and [o for _, o in s.lh_modbus] == [BLOCK, "auto"] and s.st[MARKER] == "off" and s.st[RES] == "95" and s.st[HOLD] == "on"), \
        f"Schreibbefehle {[o for _, o in s.lh_modbus]}, Reserve {s.st[RES]} %"
if NEU_206:
    R.append(simulate("Einmal-Sperre: zweiter Lauf mit demselben Ende", 20, e5, soc=100, ziel=100, werte="", eingaben=AUSFALL,
                      user_events=start_einmal(240) + [(at(5), HOLD, "off", U), (at(10), HOLD, "on", None)]))

# E6) gleich wieder ausgeschaltet bzw. „Halten bis“ zu nah: verbraucht, nichts bleibt gesperrt
def e6(s):
    return (not s.errors and NIE_RESERVE(s) and frei(s) and s.out == 100 and s.st[WERTE] == "{}"), f"Schalter {s.st[HOLD]}, Steuermodus {s.st[STM]}, Feineinstellungen {s.st[WERTE]!r}"
if NEU_206:
    R.append(simulate("Einmal-Sperre: sofort wieder aus", 5, e6, soc=100, ziel=100, werte="", eingaben=AUSFALL, user_events=start_einmal() + [(at(1), HOLD, "off", U)]))
    R.append(simulate("Einmal-Sperre: Ende zu nah", 5, e6, soc=100, ziel=100, werte="", eingaben=AUSFALL, user_events=start_einmal(4)))

# E7) Neustart beim Laden und im Halten: Der Merker entscheidet, „e“ ist längst weg
def e7(s):
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and s.st[WERTE] == "{}" and s.soc >= 99.5), f"Ladestand {s.soc:.2f} %, Merker {s.st[MARKER]}, Sperre wirkt {s.sperre}"
if NEU_206:
    R.append(simulate("Einmal-Sperre: Neustart beim Laden", 60, e7, soc=95, ziel=100, werte="", eingaben=AUSFALL, ha_aus=[(at(4), at(6))], user_events=start_einmal(240)))
    R.append(simulate("Einmal-Sperre: Neustart im Halten", 30, e7, soc=100, ziel=100, werte="", eingaben=AUSFALL, ha_aus=[(at(10), at(14))], user_events=start_einmal(240)))

# E8) Der Start wartet in der Schlange (das Ende davor löst noch, Modbus hängt): In der Zeit geändert „t“ bleibt erhalten, die Wahl gilt
def e8(s):
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and s.st[WERTE] == '{"t":5}' and s.werte_log[-1][0] > at(10, 6)), \
        f"verbraucht {[f'{t:%H:%M:%S}' for t, _ in s.werte_log]}, Feineinstellungen {s.st[WERTE]!r}"
if NEU_206:
    R.append(simulate("Einmal-Sperre: Start wartet, Feineinstellung inzwischen geändert", 30, e8, soc=100, ziel=100, werte="", eingaben=AUSFALL,
                      modbus_verloren=[(at(9), at(10, 40))], user_events=start_einmal(240) + [(at(10), HOLD, "off", U)] + start_einmal(240, t=at(10, 2))
                      + [(at(10, 6), WERTE, json.dumps({"e": BIS_TXT(240), "t": 5}, separators=(",", ":")), U)]))

# E9) Merker-Helfer fehlt: startet nicht, sagt warum; „e“ verbraucht
def e9(s):
    f = fehler(s)
    return (not s.errors and s.st[HOLD] == "off" and len(f) == 1 and MARKER in f[0] and s.st[WERTE] == "{}" and not s.web), f"Meldung „{(f[0] if f else '')[:80]}…“"
if NEU_206:
    R.append(simulate("Einmal-Sperre: Merker-Helfer fehlt", 5, e9, soc=100, ziel=100, werte="", ohne=[MARKER], eingaben=AUSFALL, user_events=start_einmal()))

# E10) Stromausfall, Lade-Bremse und ein von anderer Stelle zurückgestelltes Ziel (Vollladen endet) – wie mit dem Dauer-Schalter
def e10a(s):
    a = im_wr(s, "auto")
    return (not s.errors and NIE_RESERVE(s) and frei(s) and a and a[0] <= at(10, 3)), f"gelöst um {a[0]:%H:%M:%S}" if a else "nicht gelöst"
def e10b(s):
    b = schrieb(s, BLOCK)
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and len(b) == 2), f"gesperrt um {[f'{t:%H:%M:%S}' for t in b]}, tiefster Stand {s.tief:.2f} %"
def e10c(s):
    return (not s.errors and NIE_RESERVE(s) and haelt(s) and s.soc >= 99.9 and s.st[MODUS] == "Automatik"), f"Ladestand {s.soc:.2f} %, Ziel {s.st[ZIEL]}"
if NEU_206:
    R.append(simulate("Einmal-Sperre: Stromausfall", 15, e10a, soc=100, ziel=100, werte="", eingaben=AUSFALL, user_events=start_einmal(240) + [(at(10), BACKUP, "on", None)]))
    R.append(simulate("Einmal-Sperre: Lade-Bremse greift ein", 30, e10b, soc=100, ziel=100, werte="", eingaben=AUSFALL, bremse=[(at(10), at(16))], user_events=start_einmal(240)))
    R.append(simulate("Einmal-Sperre: Ziel wieder auf 80 % gestellt", 30, e10c, soc=100, ziel=100, werte="", eingaben=AUSFALL,
                      user_events=start_einmal(240) + [(at(10), ZIEL, "80.0", None)]))

# E11) Am Ende lässt sich die Sperre nicht lösen (Wechselrichter weg, Merker bleibt an), und vor dem nächsten Versuch startet der Zeitplan über die
#      Notstromreserve: Der Start löst die alte Sperre zuerst; nie wird sie noch einmal gesetzt. Geht es nicht, startet er nicht und sagt es.
def zeitplan(t, ziel="60", bis=240):
    return [(t, ZIEL, ziel, None), (t, BIS, T0 + timedelta(minutes=bis), None), (t, HOLD, "on", None)]
def e11a(s):
    return (not s.errors and len(schrieb(s, BLOCK)) == 1 and s.st[MARKER] == "off" and s.st[STM] == "auto" and s.out == 100 and s.st[RES] == "60" and s.st[HOLD] == "on"), \
        f"gesperrt {len(schrieb(s, BLOCK))}×, Steuermodus {s.st[STM]}, Merker {s.st[MARKER]}, Reserve {s.st[RES]} %, Schalter {s.st[HOLD]}"
def e11b(s):
    f = [x for x in fehler(s) if hat(x, ("vom letzten Lauf ist noch nicht gelöst", "of the last run is not released yet", "nicht lesbar", "cannot be read"))]
    return (not s.errors and len(schrieb(s, BLOCK)) == 1 and NIE_RESERVE(s) and frei(s) and s.st[STM] == "auto" and s.out == 100 and len(f) == 1), \
        f"gesperrt {len(schrieb(s, BLOCK))}×, Steuermodus {s.st[STM]}, Merker {s.st[MARKER]}, Schalter {s.st[HOLD]}, Meldung „{(f[0] if f else str(fehler(s)))[:110]}…“"
if NEU_206B:
    for art in ("modbus_verloren", "modbus_tot"):
        wie = "Schreiben geht verloren" if art == "modbus_verloren" else "nicht verfügbar"
        R.append(simulate(f"Einmal-Sperre: Lösen scheitert ({wie}), dann Zeitplan über die Reserve", 60, e11a, soc=100, ziel=100, werte="", eingaben=AUSFALL,
                          **{art: [(at(18), at(23, 30))]}, user_events=start_einmal(20) + zeitplan(at(24))))
        R.append(simulate(f"Einmal-Sperre: Lösen scheitert auch beim nächsten Start ({wie})", 60, e11b, soc=100, ziel=100, werte="", eingaben=AUSFALL,
                          **{art: [(at(18), at(33))]}, user_events=start_einmal(20) + zeitplan(at(24))))
    # wie Zeitplan, Winter-Schonung und Ausgleichs-Halten schreiben: Ziel und Ende kurz vor dem Schalter (beide lösen selbst schon einen Lauf aus)
    R.append(simulate("Einmal-Sperre: Lösen scheitert, Zeitplan schreibt Ziel und Ende vorher", 60, e11a, soc=100, ziel=100, werte="", eingaben=AUSFALL,
                      modbus_verloren=[(at(18), at(25))], user_events=start_einmal(20) + zeitplan(at(23, 58))[:2] + zeitplan(at(24))[2:]))
    # der Dauer-Schalter bleibt, wie er war: Merker an und „s“ an → der neue Lauf hält weiter über die Entladesperre
    R.append(simulate("Entladesperre dauerhaft: Lösen scheitert, dann Zeitplan", 60, lambda s: (not s.errors and NIE_RESERVE(s) and haelt(s), f"Steuermodus {s.st[STM]}, Merker {s.st[MARKER]}"),
                      soc=100, ziel=100, eingaben=MB, modbus_verloren=[(at(18), at(23, 30))], user_events=start_halten(minuten_bis=20) + zeitplan(at(24))))

# ---- ab 1.79.0: B-214 (Reserve im Halten nachholen), B-216 (verpasstes Ende), B-217 (späte Sperre), B-237 („e“ gleich nach dem Ende) ----
NEU_179 = "B-214" in open(BP, encoding="utf-8").read() or "missed, caught up" in open(BP, encoding="utf-8").read() or bool(os.environ.get("ALT_PRUEFEN"))
hoch_runter = lambda s: [v for _, v in s.web]
ZU_HOCH, NICHT = ("so lange zu hoch gehalten", "held too high until then"), ("gerade NICHT gehalten", "NOT being held right now")
NACHGEHOLT = r"(Nachgeholt: Hält|Caught up: Holding|Nachgezogen: Hält|Raised: Holding) %d %%"
nachgeholt = lambda s, n: len([m for m in gehalten(s) if re.match(NACHGEHOLT % n, m or "")])

# F1) Ziel im Halten gesenkt, das Schreiben geht verloren (Web-Zugang kurz weg): Der nächste Takt holt es nach, einmal gemeldet
def f1(s):
    return (not s.errors and s.st[RES] == "60" and hoch_runter(s) == [80, 60] and len(fehler(s)) == 1 and nachgeholt(s, 60) == 1
            and hat(fehler(s)[0], ZU_HOCH) and not hat(fehler(s)[0], NICHT)), \
        f"Reserve {s.st[RES]} %, geschrieben {hoch_runter(s)}, Fehler {len(fehler(s))}, nachgeholt {nachgeholt(s, 60)}"
# F2) Ziel im Halten angehoben, geladen, und das Schreiben danach geht verloren: nachgeholt, nie über den Ladestand
def f2(s):
    return (not s.errors and hoch_runter(s) == [50, 59] and s.st[RES] == "59" and len(fehler(s)) == 1 and nachgeholt(s, 59) == 1 and s.soc >= 59
            and hat(fehler(s)[0], NICHT) and not hat(fehler(s)[0], ZU_HOCH)), \
        f"geschrieben {hoch_runter(s)}, Fehler {len(fehler(s))}, Ladestand {s.soc:.1f} %"
# F3) Ladestand sinkt im Halten über Stunden unter die Reserve (Eigenverbrauch): Die Reserve sinkt nicht mit
def f3(s):
    return (not s.errors and hoch_runter(s) == [60] and len(gehalten(s)) == 1), f"geschrieben {hoch_runter(s)}, Meldungen {len(gehalten(s))}"
# F4) Laden vor dem Ziel beendet, danach lädt die Sonne: Das Halten zieht bis zum Ziel nach (ab 10 Punkten oder nahe am Ziel), nie über den Ladestand;
#     „nur halten“ (ohne Netzladen) bleibt beim Stand vom Beginn
def f4(s):
    return (not s.errors and hoch_runter(s) == [52, 62, 65, 70] and s.st[RES] == "70" and len(gehalten(s)) == 4 and re.match("(Nachgezogen|Raised): ", gehalten(s)[-1])), \
        f"geschrieben {hoch_runter(s)}, Meldungen {len(gehalten(s))}"
# F4c) Der Sensor zeigt 3 Punkte mehr als der Wechselrichter, und der lädt unter seiner Reserve aus dem Netz nach: Das darf sich nicht hochschaukeln
def f4c(s):
    return (not s.errors and hoch_runter(s) == [50] and len(gehalten(s)) == 1 and s.soc < 51), f"geschrieben {hoch_runter(s)}, Ladestand {s.soc:.1f} %"
def versatz(n):
    def vor(s):
        def u():
            if s.st[STM] == "auto" and s.soc < float(s.st[RES]):
                s.soc = min(float(s.st[RES]), s.soc + 2500 / 3600 / 128)
            s.st[SOC] = f"{min(100, s.soc + n):.1f}"
        s.update_soc = u
        u()
    return vor
def f4b(s):
    return (not s.errors and hoch_runter(s) == [39] and len(gehalten(s)) == 1), f"geschrieben {hoch_runter(s)}"
# F5) Der Takt fällt mitten in das Schreiben: ein Schreiben, eine Meldung
def f5(s):
    return (not s.errors and hoch_runter(s) == [80, 60] and len(gehalten(s)) == 2 and not nachgeholt(s, 60)), f"geschrieben {hoch_runter(s)}, Meldungen {len(gehalten(s))}"
def f5b(s):
    return (not s.errors and hoch_runter(s) == [50] and len(gehalten(s)) == 1), f"geschrieben {hoch_runter(s)}, Meldungen {len(gehalten(s))}"
# F6) Ziel oder Ladestand gerade nicht lesbar: nichts schreiben
def f6(n):
    return lambda s: (not s.errors and hoch_runter(s) == n, f"geschrieben {hoch_runter(s)}")
# F6b) „nur halten“, das erste Anheben ging verloren, und beim Takt ist der Ladestand nicht lesbar: warten, nicht das Ziel als Reserve schreiben
def f6b(s):
    return (not s.errors and hoch_runter(s) == [38] and len(fehler(s)) == 1 and nachgeholt(s, 38) == 1), f"geschrieben {hoch_runter(s)}"
def weg(von, bis_):
    def vor(s):
        f = s.update_soc
        def u():
            f()
            if von <= s.now < bis_:
                s.st[SOC] = "unavailable"
        s.update_soc = u
    return vor
# F7) „nur halten“, Ziel angehoben, Schreiben verloren: kein Versprechen, das nicht gehalten wird
def f7(s):
    f = fehler(s)
    return (not s.errors and hoch_runter(s) == [50] and len(f) == 1 and ("Ziel noch einmal ändern" in f[0] or "change the target once more" in f[0])
            and "15 Min" not in f[0] and "15 min" not in f[0]), f"geschrieben {hoch_runter(s)}, Meldung „…{(f[0] if f else '')[-90:]}“"
if NEU_179:
    H = lambda bis=240, t=at(1): start_halten(minuten_bis=bis, t=t)
    R.append(simulate("Ziel gesenkt, Schreiben verloren: nachgeholt", 40, f1, soc=85, ziel=80, web_tot=[(at(5), at(9))], user_events=H() + [(at(5), ZIEL, "60.0", U)]))
    R.append(simulate("Ziel angehoben, Schreiben nach dem Laden verloren: nachgeholt", 40, f2, soc=58, ziel=50, web_tot=[(at(5), at(16))],
                      user_events=H() + [(at(5), ZIEL, "60.0", U)]))
    R.append(simulate("Ladestand sinkt unter die Reserve: kein Nachziehen", 235, f3, soc=62, ziel=60, user_events=H(),
                      stand=[(at(60 * i + 40), 60 - i) for i in range(4)]))
    R.append(simulate("Laden vor dem Ziel beendet, Sonne lädt weiter: Halten zieht nach", 120, f4, soc=50, ziel=70,
                      user_events=H() + [(at(8), MODUS, "Automatik", U)], stand=[(at(25), 54.5), (at(40), 61.4), (at(55), 62.6), (at(70), 66.0), (at(85), 75.0)]))
    R.append(simulate("Sensor zeigt 3 Punkte mehr als der Wechselrichter: kein Hochschaukeln", 235, f4c, soc=45, ziel=90, vor=versatz(3),
                      user_events=H() + [(at(8), MODUS, "Automatik", U)]))
    R.append(simulate("nur halten, Sonne lädt weiter: bleibt beim Stand", 120, f4b, soc=40, ziel=70, eingaben={"grid_charge": False},
                      user_events=H(), stand=[(at(25), 54.5), (at(70), 75.0)]))
    R.append(simulate("Takt mitten im Schreiben (Ziel gesenkt)", 40, f5, soc=85, ziel=80, web_dauer=8, user_events=H() + [(at(14, 57), ZIEL, "60.0", U)]))
    R.append(simulate("Takt mitten im Warten nach dem Laden", 40, f5b, soc=49, ziel=50, web_dauer=8, user_events=H(t=at(9)) + [(at(14, 45), MODUS, "Automatik", U)],
                      stand=[(at(14, 30), 50.4)]))
    R.append(simulate("Ziel nicht lesbar: nichts schreiben", 40, f6([60]), soc=62, ziel=60, user_events=H() + [(at(5), ZIEL, "unavailable", None)]))
    R.append(simulate("nur halten, erstes Anheben verloren, Ladestand beim Takt nicht lesbar: später richtig", 60, f6b, soc=40, ziel=80, eingaben={"grid_charge": False},
                      vor=weg(at(14), at(17)), web_tot=[(at(0), at(5))], user_events=H()))
    R.append(simulate("nur halten, Ziel angehoben, Schreiben verloren: ehrliche Meldung", 40, f7, soc=85, ziel=50, eingaben={"grid_charge": False},
                      web_tot=[(at(5), at(9))], user_events=H() + [(at(5), ZIEL, "80.0", U)]))

# F8) B-243 (1.80.0): „nur halten“ beginnt auf der Höhe der bisherigen Reserve, danach lädt die Sonne: Es bleibt bei diesem Stand. Gemerkt wird das
#     mit einer Nachkommastelle im Helfer „Reserve vorher“. Kam das Anheben dagegen nicht an, wird es weiter nachgeholt (B-214).
if "vorher_neu" in open(BP, encoding="utf-8").read() or os.environ.get("ALT_PRUEFEN"):
    OHNE_NETZ = {"grid_charge": False}
    def f8(web, vorher, meldungen=1, ende=None):
        def c(s):
            f = s.st[RES] == str(ende if ende is not None else web[-1])
            return (not s.errors and hoch_runter(s) == web and f and float(s.st[VORHER]) == vorher and len(gehalten(s)) == meldungen
                    and not any(re.search(r"\d[.,]4 %", m or "") for _, _, m in s.notes)), \
                f"geschrieben {hoch_runter(s)}, Reserve {s.st[RES]} %, vorher {s.st[VORHER]}, Meldungen {len(gehalten(s))}"
        return c
    SONNE = [(at(12), 52.6), (at(25), 55.5), (at(55), 70.0)]
    R.append(simulate("nur halten auf der Höhe der Reserve, Sonne lädt: bleibt", 90, f8([50], 50.4), soc=50.4, reserve=50, ziel=80, eingaben=OHNE_NETZ, user_events=H(), stand=SONNE))
    R.append(simulate("nur halten unter der Reserve, Sonne lädt: bleibt", 90, f8([48], 50.4), soc=48.3, reserve=50, ziel=80, eingaben=OHNE_NETZ, user_events=H(), stand=SONNE))
    R.append(simulate("… danach Ende: wieder 50 %, Helfer auf 0", 90, f8([50, 50], 0), soc=50.4, reserve=50, ziel=80, eingaben=OHNE_NETZ, user_events=H(60), stand=SONNE))
    R.append(simulate("… Home Assistant startet dazwischen neu: bleibt", 90, f8([50], 50.4), soc=50.4, reserve=50, ziel=80, eingaben=OHNE_NETZ, user_events=H(), stand=SONNE, neustart=[at(40)]))
    R.append(simulate("nur halten auf der Höhe der Reserve, Ziel angehoben: neuer Stand", 90, f8([50, 55], 50, 2), soc=50.4, reserve=50, ziel=80, eingaben=OHNE_NETZ,
                      user_events=H() + [(at(30), ZIEL, "90.0", U)], stand=SONNE))
    R.append(simulate("… und dieses Anheben geht verloren: nachgeholt (Haus nahm inzwischen 1 Punkt)", 90, f8([50, 54], 50, 2), soc=50.4, reserve=50, ziel=80, eingaben=OHNE_NETZ,
                      user_events=H() + [(at(30, 10), ZIEL, "90.0", U)], stand=SONNE[:2], web_tot=[(at(30, 5), at(34))]))
    R.append(simulate("nur halten über der Reserve, Anheben verloren: nachgeholt (Haus nahm inzwischen 1 Punkt)", 90, f8([59], 20), soc=60.4, reserve=20, ziel=80, eingaben=OHNE_NETZ,
                      user_events=H(), web_tot=[(at(0), at(5))]))
    R.append(simulate("nur halten unter der Reserve, Schreiben verloren: später nachgeholt", 90, f8([52], 50), soc=48.3, reserve=50, ziel=80, eingaben=OHNE_NETZ,
                      user_events=H(), web_tot=[(at(0), at(5))], stand=[(at(12), 52.6), (at(25), 55.5)]))
    R.append(simulate("Ziel auf der Höhe der Reserve: nichts zu merken", 90, f8([50], 50), soc=50.4, reserve=50, ziel=50, eingaben=OHNE_NETZ, user_events=H(), stand=SONNE))

# G1) Der Zeit-Auslöser fällt aus (Automation gerade aus oder „Automationen neu laden“): Der 15-Minuten-Takt beendet
def zurueck_auf(s, n=5):
    return [t for t, v in s.web if v == n]
def g1(spaetestens, laden=False):
    def c(s):
        e, z = ende_msg(s), zurueck_auf(s)
        return (not s.errors and s.st[RES] == "5" and s.st[HOLD] == "off" and float(s.st[VORHER]) == 0 and s.st[MODUS] == "Automatik" and s.st[STM] == "auto"
                and len(z) == 1 and z[0] <= spaetestens and len(e) == 1 and hat(e[0], ("Zeit abgelaufen, nachgeholt", "missed, caught up"))), \
            f"Reserve {s.st[RES]} % um {[f'{t:%H:%M:%S}' for t in z]}, Schalter {s.st[HOLD]}, Meldung „{(e[0] if e else '')[:80]}“ ({len(e)})"
    return c
# G2) Ende genau zur Viertelstunde bzw. kurz davor mit Wartezeit: ein Schreiben, eine Meldung
def g2(s):
    e = ende_msg(s)
    return (not s.errors and s.st[RES] == "5" and s.st[HOLD] == "off" and len(zurueck_auf(s)) == 1 and len(e) == 1 and not hat(e[0], ("nachgeholt", "caught up"))), \
        f"geschrieben {hoch_runter(s)}, Meldungen „beendet“ {len(e)}: „{(e[0] if e else '')[:60]}“"
# G3) Ende geht, das Zurückschreiben scheitert: eine Fehlermeldung, danach nachgeholt – nicht zweimal dieselbe Warnung
def g3(s):
    return (not s.errors and s.st[RES] == "5" and len(fehler(s)) == 1 and len(ende_msg(s)) == 1), f"Fehler {len(fehler(s))}, beendet {len(ende_msg(s))}, Reserve {s.st[RES]} %"
# G4) verpasstes Ende, und auch das nachgeholte Zurückschreiben scheitert: eine Warnung, später nachgeholt
def g4(s):
    f, e = fehler(s), ende_msg(s)
    return (not s.errors and s.st[RES] == "5" and s.st[HOLD] == "off" and len(f) == 1 and len(e) == 1), f"Fehler {len(f)}, beendet {len(e)}, Reserve {s.st[RES]} %, Schalter {s.st[HOLD]}"
if NEU_179:
    AUS30 = [(at(29, 50), at(30, 10))]
    R.append(simulate("Ende verpasst (neu geladen): der Takt beendet", 60, g1(at(45, 5)), soc=62, ziel=60, auto_aus=AUS30, user_events=H(30)))
    R.append(simulate("Ende verpasst beim Laden: der Takt beendet auch das Laden", 60, g1(at(47)), soc=40, ziel=80, auto_aus=AUS30, user_events=H(30)))
    R.append(simulate("Ende genau zur Viertelstunde: einmal", 60, g2, soc=62, ziel=60, web_dauer=8, user_events=H(30)))
    R.append(simulate("Ende beim Laden kurz vor der Viertelstunde: einmal", 60, g2, soc=40, ziel=80, web_dauer=8, user_events=H(29)))
    R.append(simulate("Ende zur Viertelstunde, Zurückschreiben scheitert: eine Warnung", 60, g3, soc=62, ziel=60, web_tot=[(at(29), at(34))], user_events=H(30)))
    R.append(simulate("Ende um 14, Zurückschreiben scheitert: eine Warnung", 60, g3, soc=62, ziel=60, web_tot=[(at(28), at(34))], user_events=H(29)))
    R.append(simulate("Ende verpasst, Zurückschreiben scheitert: eine Warnung", 90, g4, soc=62, ziel=60, auto_aus=AUS30, web_tot=[(at(44), at(49))], user_events=H(30)))

# G6) Das Zurückschreiben scheitert, der Takt holt es nach und wartet noch – da startet der Nutzer neu: Der neue Start bleibt an
def g6(s):
    return (not s.errors and s.st[HOLD] == "on" and s.st[RES] == "60" and float(s.st[VORHER]) == 5 and not ende_msg(s) and len(fehler(s)) == 1 and len(gehalten(s)) == 2), \
        f"Schalter {s.st[HOLD]}, Reserve {s.st[RES]} %, vorher {s.st[VORHER]}, beendet {len(ende_msg(s))}, Fehler {len(fehler(s))}, hält {len(gehalten(s))}"
# G7) Kurz vor der Viertelstunde ausgeschaltet: einmal zurückgestellt, einmal gemeldet
def g7(s):
    return (not s.errors and s.st[HOLD] == "off" and s.st[RES] == "5" and float(s.st[VORHER]) == 0 and len(zurueck_auf(s)) == 1 and len(ende_msg(s)) == 1), \
        f"zurückgestellt um {[f'{t:%H:%M:%S}' for t in zurueck_auf(s)]}, Meldungen {len(ende_msg(s))}"
if NEU_179:
    R.append(simulate("Zurückschreiben scheitert, neuer Start während des Nachholens: bleibt an", 60, g6, soc=62, ziel=60, web_tot=[(at(28), at(32, 30))],
                      user_events=H(29) + [(at(31, 58), BIS, at(200), U), (at(32), HOLD, "on", U)]))
    R.append(simulate("aus beim Laden kurz vor der Viertelstunde: einmal", 40, g7, soc=40, ziel=80, web_dauer=5, user_events=H() + [(at(14, 50), HOLD, "off", U)]))
    R.append(simulate("aus im Halten kurz vor der Viertelstunde: einmal", 40, g7, soc=85, ziel=80, web_dauer=8, user_events=H() + [(at(14, 57), HOLD, "off", U)]))

# G5) wie G1 über die Entladesperre: löst ohnehin der 5-Minuten-Takt
def g5(s):
    return (not s.errors and NIE_RESERVE(s) and frei(s) and len(ende_msg(s)) == 1), f"Schalter {s.st[HOLD]}, Steuermodus {s.st[STM]}, Meldungen {len(ende_msg(s))}"
if NEU_179:
    R.append(simulate("Entladesperre: Ende verpasst, der Takt löst", 60, g5, soc=62, ziel=60, eingaben=MB, auto_aus=AUS30, user_events=H(30)))

# S1) Ende beim Laden, der Befehl „Entladen sperren“ der Akku-Steuerung hängt und kommt erst nach ihrem „auto“ an (B-217)
def s1(s):
    return (not s.errors and NIE_RESERVE(s) and frei(s) and s.out == 100 and len(ende_msg(s)) == 1 and not fehler(s)), \
        f"Steuermodus {s.st[STM]}, Merker {s.st[MARKER]}, Schalter {s.st[HOLD]}, geschrieben {[(f'{t:%H:%M:%S}', o) for t, o in s.lh_modbus]}"
if NEU_179:
    # 12 s: Sie kommt genau während des zweiten „auto“ an. Der Merker bleibt dann an, und der 5-Minuten-Takt löst (eine Warnung, dann gelöst)
    for n, pruef in ((3, s1), (8, s1), (12, lambda s: (not s.errors and NIE_RESERVE(s) and frei(s) and s.out == 100 and len(fehler(s)) <= 1, s1(s)[1]))):
        R.append(simulate(f"Entladesperre: späte Sperre {n} s nach „auto“", 40, pruef, soc=40, ziel=80, eingaben=MB, modbus_tot=[(at(20), at(20, 15))],
                          spaet=[(at(20, 15 + n), BLOCK)], user_events=H(20)))

# J1) Ende über die Reserve, wenige Sekunden später Start mit „nur diesmal sperren“: Der Start wartet, bis die Reserve zurück ist, und sperrt dann
def j1(s):
    return (not s.errors and haelt(s) and hoch_runter(s) == [95, 5] and s.st[RES] == "5" and float(s.st[VORHER]) == 0 and "e" not in json.loads(s.st[WERTE] or "{}")), \
        f"Steuermodus {s.st[STM]}, Reserve {s.st[RES]} %, geschrieben {hoch_runter(s)}, gesperrt um {[f'{t:%H:%M:%S}' for t in schrieb(s, BLOCK)]}"
# J3) Beim Laden aus und gleich neu mit „nur diesmal sperren“: Die Reserve war nie angehoben, es gibt nichts zurückzustellen
def j3(s):
    return (not s.errors and haelt(s) and not hoch_runter(s) and s.st[RES] == "5" and float(s.st[VORHER]) == 0), \
        f"Steuermodus {s.st[STM]}, Reserve {s.st[RES]} %, geschrieben {hoch_runter(s)}, vorher {s.st[VORHER]}"
# J2) wie J1, aber das Zurückstellen scheitert: weiter über die Reserve – sie ist noch zurückzustellen
def j2(s):
    return (not s.errors and s.st[HOLD] == "on" and s.st[MARKER] == "off" and not s.lh_modbus and s.st[RES] == "95" and float(s.st[VORHER]) == 5), \
        f"Steuermodus {s.st[STM]}, Reserve {s.st[RES]} %, vorher {s.st[VORHER]}"
if NEU_179 and NEU_206:
    WEG = [(at(8), HOLD, "off", U)]
    R.append(simulate("Einmal-Sperre gleich nach einem Ende über die Reserve", 30, j1, soc=100, ziel=100, werte="", web_dauer=8,
                      user_events=start_halten(240) + WEG + start_einmal(240, t=at(8, 3))))
    for n in (3, 10, 20):
        R.append(simulate(f"beim Laden aus, {n} s später Start mit Einmal-Sperre", 70, j3, soc=85, ziel=100, werte="", web_dauer=5,
                          user_events=start_halten(240) + [(at(4), HOLD, "off", U)] + start_einmal(200, t=at(4, n))))
    R.append(simulate("Einmal-Sperre, Zurückstellen scheitert: weiter über die Reserve", 14, j2, soc=100, ziel=100, werte="", web_dauer=8, web_tot=[(at(7), at(11))],
                      user_events=start_halten(240) + WEG + start_einmal(240, t=at(8, 3))))

def zeitweise(e, von, bis, attr=False):  # Entität ist in dieser Zeit nicht verfügbar, danach wieder wie zuvor
    def vor(s):
        f, alt = s.update_soc, {}
        def u():
            f()
            if von <= s.now < bis and not alt:
                alt.update(st=s.st[e], at=dict(s.attrs.get(e, {})))
                if attr:
                    s.attrs[e] = {}
                s.set(e, "unavailable", None)
            elif s.now >= bis and alt.get("st"):
                if attr:
                    s.attrs[e] = alt["at"]
                s.set(e, alt.pop("st"), None)
        s.update_soc = u
    return vor
bis_weg = lambda von, bis: zeitweise(BIS, von, bis, True)
reserve_weg = lambda von, bis: zeitweise(RES, von, bis)

# ---- ab 1.79.0: B-238 (Ladestand kurz nicht lesbar, weil byd_hvs eine Abfrage verpasst hat) ----
NEU_238 = "soc_noetig" in open(BP, encoding="utf-8").read() or bool(os.environ.get("ALT_PRUEFEN"))
NUR_HALTEN = {"grid_charge": False}
kurz = lambda m, s=0, dauer=40: weg(at(m, s) - timedelta(seconds=10), at(m, s) + timedelta(seconds=dauer - 10))  # beginnt 10 s vor dem Ereignis
netz = lambda s: [b for a, b, w in s.modbus if w.startswith("steuermodus=charge_from_grid")]
UNLESBAR = ("Der Ladestand ist nicht lesbar", "The state of charge cannot be read", "The state of charge is not readable")
unlesbar = lambda s: [m for m in fehler(s) if hat(m, UNLESBAR)]
# K1) Einschalten im Ausfall: erst laden, dann das Ziel halten (vorher: Ziel sofort als Reserve, ohne Laden)
def k1(s):
    return (not s.errors and len(netz(s)) == 1 and hoch_runter(s) == [60] and s.web[0][0] > netz(s)[0] + timedelta(minutes=5) and s.soc >= 59.9 and not fehler(s)), \
        f"geladen ab {[f'{t:%H:%M:%S}' for t in netz(s)]}, geschrieben {hoch_runter(s)}, Ladestand {s.soc:.1f} %"
# K2) nie über den Ladestand anheben
def k2(n, laden=0):
    return lambda s: (not s.errors and hoch_runter(s) == n and len(netz(s)) == laden and not fehler(s), f"geschrieben {hoch_runter(s)}, Netzladen {len(netz(s))}×, Fehler {len(fehler(s))}")
# K5) Das Netzladen läuft schon: Es geht ohne Unterbrechung weiter
def k5(s):
    return (not s.errors and hoch_runter(s) == [60] and not netz(s) and s.soc >= 59.9
            and [w for b, _, w in s.modbus if w == "steuermodus=auto" and b > at(25)] == [w for _, _, w in s.modbus if w == "steuermodus=auto"]), \
        f"Modbus {[(f'{b:%H:%M:%S}', w) for b, _, w in s.modbus]}, geschrieben {hoch_runter(s)}"
# K6) bleibt nicht lesbar: nicht starten, einmal melden, nichts verstellen
def k6(s):
    zeit = [f"{t:%H:%M:%S}" for t, a, m in s.notes]
    return (not s.errors and s.st[HOLD] == "off" and not hoch_runter(s) and not s.lh_modbus and float(s.st[VORHER]) == 0 and len(unlesbar(s)) == 1 and len(s.notes) == 1), \
        f"Schalter {s.st[HOLD]}, geschrieben {hoch_runter(s)}, Meldung um {zeit}"
def k6m(s):
    return k6(s)[0] and s.st[MODUS] == "Laden aus Netz", k6(s)[1] + f", Akku-Modus {s.st[MODUS]}"
# K7) Laden beendet, Ladestand bleibt weg: nichts anheben, melden, der 15-Minuten-Takt holt es nach
def k7(s):
    return (not s.errors and len(unlesbar(s)) == 1 and len(hoch_runter(s)) == 1 and 50 <= hoch_runter(s)[0] <= 53 and nachgeholt(s, hoch_runter(s)[0]) == 1), \
        f"geschrieben {[(f'{t:%H:%M:%S}', v) for t, v in s.web]}, Meldungen {len(s.notes)}"
# K8) Ziel angehoben, Ladestand bleibt weg: Reserve bleibt, einmal gemeldet
def k8(n):
    return lambda s: (not s.errors and hoch_runter(s) == n and len(unlesbar(s)) == 1 and s.st[HOLD] == "on" and s.st[MODUS] == "Automatik", f"geschrieben {hoch_runter(s)}, Meldungen {len(s.notes)}")
# K9) Entladesperre: im Ausfall eingeschaltet lädt sie erst; ohne Netzladen sperrt sie sofort, ohne „Hält 0 %“
def k9(s):
    return (not s.errors and NIE_RESERVE(s) and len(netz(s)) == 1 and len(schrieb(s, BLOCK)) == 1 and schrieb(s, BLOCK)[0] > netz(s)[0] + timedelta(minutes=5) and haelt(s) and s.soc >= 59.9), \
        f"geladen ab {[f'{t:%H:%M:%S}' for t in netz(s)]}, gesperrt {[f'{t:%H:%M:%S}' for t in schrieb(s, BLOCK)]}, Ladestand {s.soc:.1f} %"
def k9b(s):
    return (not s.errors and NIE_RESERVE(s) and not netz(s) and len(schrieb(s, BLOCK)) == 1 and (schrieb(s, BLOCK)[0] - at(1)).total_seconds() < 10
            and not any(" 0 %" in (m or "") for _, _, m in s.notes)), f"gesperrt {[f'{t:%H:%M:%S}' for t in schrieb(s, BLOCK)]}, Meldung „{(s.notes[0][2] if s.notes else '')[:60]}…“"
# K10) Während des Wartens ausgeschaltet, Stromausfall oder anderer Akku-Modus: sofort, nichts angehoben
def k10(s):
    return (not s.errors and not hoch_runter(s) and s.st[HOLD] == "off" and float(s.st[VORHER]) == 0 and not s.lh_modbus and not netz(s)), \
        f"Schalter {s.st[HOLD]}, geschrieben {hoch_runter(s)}, Meldungen {[(f'{t:%H:%M:%S}', a) for t, a, _ in s.notes]}"
def k10e(s):  # „Entladen“ nach dem Laden beendet das Halten nicht (wie bisher), angehoben wird aber nichts
    return (not s.errors and not hoch_runter(s) and not fehler(s) and s.st[RES] == "5" and s.st[MODUS] == "Entladen"), f"Schalter {s.st[HOLD]}, geschrieben {hoch_runter(s)}, Akku-Modus {s.st[MODUS]}"
if NEU_179 and NEU_238:
    HB = lambda **kw: dict(MB, **kw)
    for d in (20, 40, 150):
        R.append(simulate(f"Ladestand {d} s weg beim Einschalten: lädt, hält dann", 80, k1, soc=40, ziel=60, vor=kurz(1, dauer=d), user_events=H()))
    R.append(simulate("Ladestand weg beim Einschalten, nur halten: hält den Ladestand", 40, k2([39]), soc=40, ziel=80, eingaben=NUR_HALTEN, vor=kurz(1), user_events=H()))
    R.append(simulate("Ladestand weg beim Einschalten, Netzladen läuft schon", 60, k5, soc=50, ziel=60, modus="Laden aus Netz", vor=kurz(1), user_events=H()))
    R.append(simulate("Ladestand weg am Ende des Ladens: hält den erreichten Stand", 60, k2([52], 1), soc=50, ziel=80, vor=kurz(8), user_events=H() + [(at(8), MODUS, "Automatik", U)]))
    R.append(simulate("Ladestand weg, Ziel im Halten angehoben: lädt nach", 60, k2([60, 70], 1), soc=62, ziel=60, vor=kurz(5), user_events=H() + [(at(5), ZIEL, "70.0", U)]))
    R.append(simulate("Ladestand weg, Ziel gesenkt: senkt sofort", 6, k2([60, 50]), soc=62, ziel=60, vor=weg(at(4), at(30)), user_events=H() + [(at(5), ZIEL, "50.0", U)]))
    R.append(simulate("Ladestand weg, Ziel gesenkt, liegt aber über der Reserve", 30, k2([40, 40]), soc=40.5, ziel=80, eingaben=NUR_HALTEN, vor=kurz(5), user_events=H() + [(at(5), ZIEL, "70.0", U)]))
    for m in (9, 13):  # vor und nach 10 Minuten gleich
        R.append(simulate(f"Ladestand bleibt {m} min weg beim Einschalten: startet nicht", 40, k6, soc=40, ziel=60, vor=weg(at(0), at(m)), user_events=H()))
        R.append(simulate(f"Ladestand schon {m} min weg, dann eingeschaltet: startet nicht", 40, k6, soc=40, ziel=60, vor=weg(at(0), at(40)), user_events=H(t=at(m))))
    R.append(simulate("Ladestand bleibt weg beim Einschalten, laufendes Netzladen bleibt", 8, k6m, soc=40, ziel=60, modus="Laden aus Netz", vor=weg(at(0), at(13)), user_events=H()))
    R.append(simulate("Entladesperre: Ladestand bleibt weg beim Einschalten: startet nicht", 40, k6, soc=40, ziel=60, eingaben=MB, vor=weg(at(0), at(13)), user_events=H()))
    R.append(simulate("Ladestand bleibt weg am Ende des Ladens: Takt holt nach", 50, k7, soc=50, ziel=80, vor=weg(at(7, 50), at(20)), user_events=H() + [(at(8), MODUS, "Automatik", U)]))
    R.append(simulate("Ladestand bleibt weg, Ziel angehoben: Meldung, Reserve bleibt", 14, k8([60]), soc=62, ziel=60, vor=weg(at(4), at(40)), user_events=H() + [(at(5), ZIEL, "70.0", U)]))
    R.append(simulate("Entladesperre: Ladestand weg beim Einschalten: lädt, sperrt dann", 80, k9, soc=40, ziel=60, eingaben=MB, vor=kurz(1), user_events=H()))
    R.append(simulate("Entladesperre: Ladestand weg, Ziel angehoben: lädt nach", 60, lambda s: (not s.errors and NIE_RESERVE(s) and len(netz(s)) == 1 and haelt(s) and s.soc >= 69.9, f"Netzladen {len(netz(s))}×, Ladestand {s.soc:.1f} %"),
                      soc=62, ziel=60, eingaben=MB, vor=kurz(5), user_events=H() + [(at(5), ZIEL, "70.0", U)]))
    R.append(simulate("Entladesperre ohne Netzladen: sperrt sofort", 20, k9b, soc=40, ziel=60, eingaben=HB(grid_charge=False), vor=kurz(1), user_events=H()))
    R.append(simulate("Warten auf den Ladestand, dabei ausgeschaltet", 30, lambda s: (k10(s)[0] and not s.notes, k10(s)[1]), soc=40, ziel=60, vor=weg(at(0), at(4)), user_events=H() + [(at(2), HOLD, "off", U)]))
    R.append(simulate("Warten auf den Ladestand, dabei Stromausfall", 30, k10, soc=40, ziel=60, eingaben=AUSFALL, vor=weg(at(0), at(4)), user_events=H() + [(at(2), BACKUP, "on", None)]))
    R.append(simulate("Warten nach dem Laden, dabei „Entladen“ gewählt", 30, k10e, soc=50, ziel=80, vor=weg(at(7, 50), at(10)),
                      user_events=H() + [(at(8), MODUS, "Automatik", U), (at(9), MODUS, "Entladen", U)]))

# ---- B-238, zweiter Teil: Während der Start auf den Ladestand wartet (0:50 bis 1:40, Start bei 1:00), passiert noch etwas ----
def zuletzt(s, reserve, modus="Automatik", halten="on", texte=None, gut=lambda s: True):
    """Endzustand; texte: so viele Meldungen insgesamt"""
    ist = (s.st[RES], s.st[MODUS], s.st[HOLD])
    return (not s.errors and ist == (str(reserve), modus, halten) and (texte is None or len(s.notes) == texte) and not kollision(s) and gut(s)), \
        f"Reserve/Modus/Schalter {ist}, geschrieben {hoch_runter(s)}, Meldungen {[a for _, a, _ in s.notes]}"
ENTL = ("Inzwischen wurde „Entladen“ gewählt", "“Discharge” was selected", "“Discharge” has been selected")
ABBR = ("Der Start wurde unterbrochen", "The start was interrupted")
BLEIBT = ("Es bleibt bei 50 % Notstromreserve", "The backup reserve stays at 50 %")
letzte = lambda s, was: bool(s.notes) and hat(s.notes[-1][2], was)
if NEU_179 and NEU_238:
    LUECKE = weg(at(0, 50), at(1, 40))
    W = lambda name, minuten, check, soc=50, **kw: R.append(simulate("Warten beim Einschalten: " + name, minuten, check, soc=soc, vor=kw.pop("vor", LUECKE), **kw))
    W("neues Ziel gilt", 60, lambda s: zuletzt(s, 60, texte=2, gut=lambda s: len(netz(s)) == 1 and s.soc >= 59.8), ziel=40, user_events=H() + [(at(1, 20), ZIEL, "60.0", U)])
    W("neues Ziel, nur halten: hält nur einmal", 20, lambda s: zuletzt(s, 49, texte=1), ziel=40, eingaben=NUR_HALTEN, user_events=H() + [(at(1, 20), ZIEL, "60.0", U)])
    for name, ein in (("Reserve", None), ("Entladesperre", MB)):
        for von in ("Automatik", "Laden aus Netz"):
            W(f"„Entladen“ gewählt gilt ({name}, vorher {von})", 20, lambda s: zuletzt(s, 5, "Entladen", "off", 1, lambda s: letzte(s, ENTL) and not netz(s) and not s.lh_modbus and s.st[MARKER] == "off"),
              ziel=80, modus=von, eingaben=ein, user_events=H() + [(at(1, 20), MODUS, "Entladen", U)])
        W(f"„Halten bis“ auf jetzt gestellt ({name})", 20, lambda s: zuletzt(s, 5, halten="off", texte=1, gut=lambda s: not s.web and not netz(s) and not s.lh_modbus and s.notes[0][1] == "ende" and s.notes[0][0] < at(2)),
          ziel=80, eingaben=ein, user_events=H() + [(at(1, 20), BIS, at(1, 20), (None, "zeitplan"))])
        for was, kw in (("Automationen neu geladen", {"auto_aus": [(at(2), at(2, 5))]}), ("Home Assistant neu gestartet", {"ha_aus": [(at(2), at(3))]})):
            W(f"{was}: gemeldet statt „läuft“ ({name})", 20, lambda s: zuletzt(s, 5, halten="off", texte=1, gut=lambda s: letzte(s, ABBR) and float(s.st[VORHER]) == 0 and s.st[MARKER] == "off"),
              ziel=80, eingaben=ein, vor=weg(at(0, 50), at(3)), user_events=H(), **kw)
    # Das Netzladen, das schon lief, endet beim Warten: nicht noch einmal laden; erst Modbus, 20 s später der Web-Zugang
    W("Laden endet am Ziel", 12, lambda s: zuletzt(s, 59, texte=1, gut=lambda s: len(hoch_runter(s)) == 1 and not netz(s)), soc=58.6, ziel=60, modus="Laden aus Netz",
      vor=weg(at(0, 50), at(3, 20)), user_events=H() + [(at(3, 20), MODUS, "Automatik", None)])
    for name, ein, ziel in (("von Hand vor dem Ziel", None, 80), ("bei „nur halten“", NUR_HALTEN, 80)):
        W(f"Laden endet {name}", 20, lambda s: zuletzt(s, 50, texte=1, gut=lambda s: len(hoch_runter(s)) == 1 and not netz(s)),
          ziel=ziel, modus="Laden aus Netz", eingaben=ein, user_events=H() + [(at(1, 39), MODUS, "Automatik", U)])
    W("Laden endet von Hand (Entladesperre)", 20, lambda s: zuletzt(s, 5, texte=1, gut=lambda s: haelt(s) and not netz(s)), ziel=80, modus="Laden aus Netz", eingaben=MB, user_events=H() + [(at(1, 39), MODUS, "Automatik", U)])
    W("„Entladen“ lief, endet beim Warten: erst Modbus, dann die Reserve", 20, lambda s: zuletzt(s, 49, texte=1), ziel=80, modus="Entladen", eingaben=NUR_HALTEN, user_events=H() + [(at(1, 38), MODUS, "Automatik", U)])
    W("„Halten bis“ in 6 min, Ausfall 100 s: startet noch", 5, lambda s: zuletzt(s, 5, "Laden aus Netz", texte=1), soc=40, ziel=60, vor=weg(at(0, 50), at(2, 30)), user_events=H(7))
    # Meldungen, wenn der Ladestand über 3 min wegbleibt: Es steht nur da, was auch passiert
    R.append(simulate("Nachladen endet, Ladestand bleibt weg: sagt, dass die Reserve bleibt", 40, lambda s: (hoch_runter(s) == [50] and len(unlesbar(s)) == 1 and letzte(s, BLEIBT), f"geschrieben {hoch_runter(s)}, „{s.notes[-1][2][:110]}…“"),
                      soc=50.6, ziel=50, vor=weg(at(7, 50), at(13)), user_events=H() + [(at(2), ZIEL, "90.0", U), (at(8), MODUS, "Automatik", U)]))
    R.append(simulate("Laden endet, Reserve steht schon auf dem Ziel: kein Warten, keine Warnung", 20, lambda s: (hoch_runter(s) == [60, 60] and not fehler(s) and not any("-1 %" in (m or "") for _, _, m in s.notes), f"geschrieben {hoch_runter(s)}, Meldungen {[a for _, a, _ in s.notes]}"),
                      soc=62, ziel=60, vor=weg(at(7, 50), at(15)), user_events=H() + [(at(4), MODUS, "Laden aus Netz", U), (at(8), MODUS, "Automatik", U)]))
    R.append(simulate("Ziel viermal geändert im langen Ausfall: eine Meldung", 20, lambda s: (hoch_runter(s) == [60] and len(unlesbar(s)) == 1, f"Meldungen {len(s.notes)}"),
                      soc=62, ziel=60, vor=weg(at(4), at(34)), user_events=H() + [(at(5, 5 * i), ZIEL, str(65.0 + 5 * i), U) for i in range(4)]))
    R.append(simulate("Ziel geändert, „Halten bis“ kommt beim Warten: endet pünktlich, ohne Warnung", 15, lambda s: (hoch_runter(s) == [60, 5] and s.web[-1][0] <= at(10, 2) and not fehler(s) and "-1 %" not in s.notes[-1][2], f"{[(f'{t:%H:%M:%S}', v) for t, v in s.web]}, „{s.notes[-1][2]}“"),
                      soc=62, ziel=60, vor=weg(at(4), at(34)), user_events=H(10) + [(at(8, 30), ZIEL, "70.0", U)]))
    R.append(simulate("Ziel von 95 auf 100 % im Ausfall: lädt nach", 40, lambda s: (s.soc >= 98 and len(netz(s)) == 1 and not any("-1 %" in (m or "") for _, _, m in s.notes), f"Netzladen {len(netz(s))}×, Ladestand {s.soc:.1f} %"),
                      soc=96, ziel=95, lehnt_ab=96, vor=weg(at(4, 50), at(5, 30)), user_events=H() + [(at(5), ZIEL, "100.0", U)]))
# ---- B-271 (1.79.1): Es hält und lädt nach, wird aus- und gleich wieder eingeschaltet, und der neue Start scheitert ----
# Der Lauf „ausgeschaltet“ hört auf, weil der neue Start übernimmt (B-085). Startet der nicht, muss er die alte Reserve selbst zurückstellen.
NEU_271 = "fehlrest" in open(BP, encoding="utf-8").read() or bool(os.environ.get("ALT_PRUEFEN"))
NICHT = ("nicht gestartet", "not started")
ZUKUNFT = ("liegt nicht in der Zukunft", "is not in the future")
WIEDER5 = ("Notstromreserve wieder 5 %", "ackup reserve back to 5 %")
def b271(grund, wieder=True, bis=(21, 0), n=1, modus="Automatik"):
    """Der letzte Start scheitert aus „grund“; bis dahin steht die Reserve wieder auf 5 %, n Meldungen seit dem Ausschalten"""
    def f(s):
        neu = [m for t, a, m in s.notes if t > at(16)]
        zurueck = [t for t, v in s.web if t > at(16) and v == 5]
        return (not s.errors and not kollision(s) and s.st[HOLD] == "off" and s.st[RES] == "5" and float(s.st[VORHER]) == 0 and s.st[MODUS] == modus
                and len(zurueck) == 1 and zurueck[0] <= at(*bis) and len(neu) == n and hat(neu[-1], grund) and (not wieder or hat(neu[-1], WIEDER5))), \
            f"Schalter {s.st[HOLD]}, Reserve {s.st[RES]}, zurück um {[f'{t:%H:%M:%S}' for t in zurueck]}, Meldungen {[(m or '')[:170] for m in neu]}"
    return f
if NEU_179 and NEU_238 and NEU_271:
    # hält 60 %, Ziel auf 95 % angehoben, lädt nach; 16:00 aus, 16:10 wieder ein
    NACH = lambda t=16, s=10, bis=120: H(bis) + [(at(5), ZIEL, "95.0", U), (at(t), HOLD, "off", U), (at(t, s), HOLD, "on", U)]
    X = lambda name, check, ev, minuten=29, **kw: R.append(simulate("Neuer Start scheitert: " + name, minuten, check, **{"soc": 62, "ziel": 60, "user_events": ev, **kw}))
    X("Ladestand bleibt weg", b271(UNLESBAR), NACH(), vor=weg(at(16, 5), at(40)))
    # In den letzten 5 s des Aufräumens eingeschaltet: Bis 1.79.0 blieb die Reserve dann bis zum nächsten 15-Minuten-Takt oben
    X("Ladestand bleibt weg, erst nach 18 s wieder ein", b271(UNLESBAR), NACH(s=18), vor=weg(at(16, 5), at(40)))
    X("„Halten bis“ zu nah, erst nach 18 s wieder ein", b271(ZUKUNFT, bis=(17, 30)), NACH(s=18) + [(at(16, 5), BIS, at(18), U)])
    X("„Halten bis“ zu nah", b271(ZUKUNFT, bis=(17, 30)), NACH() + [(at(16, 5), BIS, at(18), U)])
    X("„Halten bis“ vorbei", b271(ZUKUNFT, bis=(17, 30)), NACH() + [(at(16, 5), BIS, at(12), U)])
    X("Ladestand bleibt weg, der 15-Minuten-Takt fällt in das Warten", b271(UNLESBAR, bis=(33, 0)), NACH(28), minuten=44, vor=weg(at(28, 5), at(44)))
    X("Ladestand bleibt weg, langsamer Web-Zugang", b271(UNLESBAR), NACH(), vor=weg(at(16, 5), at(40)), web_dauer=20)
    # Schaltet jemand gleich danach wieder ein, gilt der neue Start (dass ein Umstellen so kurz nach der Reserve hängt, ist bei jedem Ende so)
    X("noch einmal eingeschaltet, sobald der Ladestand da ist: startet", lambda s: (not s.errors and s.st[HOLD] == "on" and float(s.st[VORHER]) == 5 and s.st[MODUS] == "Laden aus Netz" and not any(hat(m, ("nicht lesbar (6",)) for _, _, m in s.notes),
      f"Schalter {s.st[HOLD]}, vorher {s.st[VORHER]}, Reserve {s.st[RES]}, Modus {s.st[MODUS]}"), NACH() + [(at(19, 50), HOLD, "on", U)], vor=weg(at(16, 5), at(19, 45)), minuten=24)
    X("während des Zurückstellens noch einmal eingeschaltet", lambda s: (not s.errors and s.st[HOLD] == "on" and float(s.st[VORHER]) == 5 and s.st[MODUS] == "Laden aus Netz" and not any(hat(m, ("nicht lesbar (6",)) for _, _, m in s.notes),
      f"Schalter {s.st[HOLD]}, vorher {s.st[VORHER]}, Reserve {s.st[RES]}, Modus {s.st[MODUS]}"), NACH() + [(at(20, 15), HOLD, "on", U)], vor=weg(at(16, 5), at(20, 10)), minuten=26, web_dauer=60)
    X("beim Warten „Laden aus Netz“ gewählt: das Laden bleibt", b271(UNLESBAR, modus="Laden aus Netz"), NACH() + [(at(18), MODUS, "Laden aus Netz", U)], vor=weg(at(16, 5), at(40)))
    X("Reserve lässt sich nicht schreiben: Meldung sagt es, der Takt holt es nach", lambda s: (not s.errors and s.st[HOLD] == "off" and s.st[RES] == "5" and float(s.st[VORHER]) == 0
      and any(hat(m, UNLESBAR) and hat(m, ("steht noch auf 60 % statt 5 %", "is still 60 % instead of 5 %", "still at 60 % instead of 5 %")) for _, _, m in s.notes), f"Reserve {s.st[RES]}, Meldungen {[(m or '')[:200] for _, _, m in s.notes[1:]]}"),
      NACH(), minuten=34, vor=weg(at(16, 5), at(40)), web_tot=[(at(17), at(28))])
# ---- B-277 (1.80.0): Der gescheiterte Start schaltet selbst aus. Misslang dabei das Zurückstellen, warnte der Lauf danach („ausgeschaltet“) noch einmal
#      dasselbe, mit der Entladesperre ebenso – der Kontext der Automation war nach 5 s schon weg. Versucht wird es weiter, gewarnt nur einmal.
if "aus_vom_start" in open(BP, encoding="utf-8").read() or os.environ.get("ALT_PRUEFEN"):
    NACHTRAEGLICH = ("nachträglich", "afterwards", "belated", "later", "subsequently")
    def b277(warnung, spaetestens, modus="Automatik"):
        def f(s):
            neu = [(a, m or "") for t, a, m in s.notes if t > at(16)]
            zu = [m for a, m in neu if a == "fehler"]
            zurueck = [t for t, v in s.web if t > at(16) and v == 5] or [t for t, o in s.lh_modbus if o == "auto" and t > at(16)]
            return (not s.errors and s.st[HOLD] == "off" and s.st[RES] == "5" and float(s.st[VORHER]) == 0 and s.st[MARKER] == "off" and s.st[STM] == SOLL[modus] and s.st[MODUS] == modus
                    and zurueck[-1] <= at(spaetestens) and len(zu) == 1 and hat(zu[0], warnung) and len(neu) == 2 and neu[1][0] == "ende" and hat(neu[1][1], NACHTRAEGLICH)), \
                f"Schalter {s.st[HOLD]}, Reserve {s.st[RES]}, Modus {s.st[MODUS]}, Meldungen {[(a, m[:110]) for a, m in neu]}"
        return f
    def rest_sperre(s):
        s.st[STM], s.sperre = "block_discharging", True
    AB = lambda m, sek: [(at(m, sek) - timedelta(seconds=2), BIS, T0 + timedelta(minutes=200), U), (at(m, sek), HOLD, "on", U)]
    NOCH = ("ist noch nicht gelöst", "not been released yet", "not released yet")
    if NEU_179 and NEU_238 and NEU_271:
        Y = lambda name, check, ev, **kw: R.append(simulate("Start gescheitert, Aufräumen misslingt: " + name, 44, check, **{"soc": 62, "ziel": 60, "user_events": ev, **kw}))
        Y("„Halten bis“ zu nah, eine Warnung", b277(ZUKUNFT, 31), NACH() + [(at(16, 5), BIS, at(18), U)], web_tot=[(at(16, 15), at(28))])
        Y("Ladestand weg, eine Warnung", b277(UNLESBAR, 31), NACH(), vor=weg(at(16, 5), at(40)), web_tot=[(at(17), at(28))])
        Y("der zweite Versuch gleich danach klappt", b277(UNLESBAR, 23), NACH(), vor=weg(at(16, 5), at(40)), web_tot=[(at(17), at(21, 10))])
        Y("beim Warten gewähltes „Laden aus Netz“ bleibt", b277(UNLESBAR, 31, "Laden aus Netz"), NACH() + [(at(18), MODUS, "Laden aus Netz", U)], vor=weg(at(16, 5), at(40)), web_tot=[(at(17), at(28))])
        Y("Rest der Entladesperre, eine Warnung", b277(NOCH, 31), AB(17, 0), merker="on", vor=rest_sperre, modbus_verloren=[(at(0), at(29))])
        Y("Rest der Entladesperre, Start wartet hinter dem Takt", b277(NOCH, 31), AB(20, 5), merker="on", vor=rest_sperre, modbus_verloren=[(at(0), at(29))])
        # Eine andere Automation, die auf das Einschalten reagiert, schaltet gleich wieder aus, während der Start noch schreibt: Es wird sofort zurückgestellt
        Y("eine andere Automation schaltet gleich wieder aus", lambda s: (not s.errors and s.st[HOLD] == "off" and s.st[RES] == "5" and float(s.st[VORHER]) == 0 and hoch_runter(s) == [60, 5]
          and s.web[-1][0] <= at(2), f"Schalter {s.st[HOLD]}, geschrieben {[(f'{t:%H:%M:%S}', v) for t, v in s.web]}, Meldungen {[(m or '')[:80] for _, _, m in s.notes]}"),
          H(120) + [(at(1, 5), HOLD, "off", (None, "@davor"))], web_dauer=20)
        Y("… und beim Laden: das Laden endet mit", lambda s: (not s.errors and s.st[HOLD] == "off" and s.st[RES] == "5" and float(s.st[VORHER]) == 0 and s.st[MODUS] == "Automatik",
          f"Schalter {s.st[HOLD]}, Modus {s.st[MODUS]}, vorher {s.st[VORHER]}, Meldungen {[(m or '')[:80] for _, _, m in s.notes]}"),
          H(120) + [(at(1, 5), HOLD, "off", (None, "@davor"))], soc=30, web_dauer=20)
if NEU_179 or os.environ.get("ALT_PRUEFEN"):  # Funde von 2.0 (27.12.2026)
    R.append(simulate("„Halten bis“ kurz nicht verfügbar: hält weiter", 20, lambda s: (s.st[HOLD] == "on" and hoch_runter(s) == [60] and len(s.notes) == 1, f"Schalter {s.st[HOLD]}, geschrieben {hoch_runter(s)}, Meldungen {len(s.notes)}"),
                      soc=62, ziel=60, vor=bis_weg(at(5), at(5, 20)), user_events=H()))
    # Schreiben verloren: Die Meldung sagt nur dann „neuer Versuch“, wenn der Takt es wirklich nachholt
    VERSUCH = ("Neuer Versuch alle 15 Minuten", "every 15 minutes")
    def verloren(nochmal, oben, holt):
        def f(s):
            m = fehler(s)
            zu_hoch = hat(m[0], ("zu hoch gehalten", "held too high")) if m else None
            return (len(m) == 1 and hat(m[0], VERSUCH) != nochmal and zu_hoch == oben and int(s.st[RES]) == holt), f"Reserve am Ende {s.st[RES]}, „{m[0][:150] if m else '–'}…“"
        return f
    for name, z0, z1, kw, e in (("um 1 Punkt gesenkt", 60, 59, {}, verloren(True, True, 60)), ("um 10 Punkte gesenkt", 60, 50, {}, verloren(False, True, 50)),
                                ("unter die Dauerreserve gesenkt", 80, 70, {"reserve": 80}, verloren(False, True, 70))):
        R.append(simulate(f"Ziel {name}, Schreiben verloren: die Meldung stimmt", 40, e, soc=85, ziel=z0, web_tot=[(at(4, 50), at(10))], user_events=H() + [(at(5), ZIEL, str(float(z1)), U)], **kw))
    R.append(simulate("nur halten, Ziel angehoben, Reserve danach nicht lesbar: „Ziel noch einmal ändern“", 14, lambda s: (len(fehler(s)) == 1 and not hat(fehler(s)[0], VERSUCH), f"„{fehler(s)[0][:200] if fehler(s) else '–'}“"),
                      soc=70, ziel=60, eingaben=NUR_HALTEN, web_tot=[(at(4, 50), at(12))], vor=reserve_weg(at(5, 1), at(12)), user_events=H() + [(at(5), ZIEL, "70.0", U)]))

# ---- B-251 (1.79.0): Home Assistant stürzt ab, gesichert ist nur, was die Automation selbst sichern ließ ----
if "save_persistent_states" in open(BP, encoding="utf-8").read() or os.environ.get("ALT_PRUEFEN"):
    aus = lambda s: s.st[HOLD] == "off" and float(s.st[VORHER]) == 0 and s.st[MARKER] == "off" and s.st[RES] == "5" and not s.sperre and s.st[STM] == "auto" and not s.errors
    for name, ein in (("Reserve", None), ("Entladesperre", MB)):
        stand = lambda s: f"Schalter {s.st[HOLD]}, vorher {s.st[VORHER]}, Merker {s.st[MARKER]}, Reserve {s.st[RES]}, Steuermodus {s.st[STM]}, gesichert {len(s.gesichert)}×"
        gehalten = lambda s: s.st[HOLD] == "on" and (s.st[RES] == "50" or s.sperre)
        for wann, minute in (("gleich nach dem Beginn", 3), ("nach 10 min", 11)):
            ab = [(at(minute), at(minute + 2))]
            R.append(simulate(f"Absturz {wann}: hält weiter ({name})", 30, lambda s: (gehalten(s), stand(s)), soc=80, ziel=50, eingaben=ein, user_events=start_halten(), absturz=ab))
            R.append(simulate(f"Absturz {wann}: stellt zur Endzeit zurück ({name})", 60, lambda s: (aus(s) and len(s.gesichert) == 2, stand(s)), soc=80, ziel=50, eingaben=ein, user_events=start_halten(), absturz=ab))
        R.append(simulate(f"Absturz nach dem Ausschalten von Hand: bleibt aus ({name})", 60, lambda s: (aus(s) and len(s.gesichert) == 3, stand(s)), soc=80, ziel=50, eingaben=ein,
                          user_events=start_halten(120) + [(at(20), HOLD, "off", U)], absturz=[(at(24), at(26))]))
        # … und schon in den Sekunden dazwischen: ausgeschaltet, am Wechselrichter noch nicht zurückgestellt
        R.append(simulate(f"Absturz gleich nach dem Ausschalten, noch nicht zurückgestellt: bleibt aus ({name})", 60, lambda s: (aus(s), stand(s)), soc=80, ziel=50, eingaben=ein, web_dauer=40,
                          user_events=start_halten(600) + [(at(20), HOLD, "off", U)], absturz=[(at(20, 3) if ein else at(20, 20), at(22))]))
        # Beim Laden ausgeschaltet: „Halten aus, Modus noch Laden aus Netz“ wäre auch nur ein halber Stand – nach einem Absturz lüde es weiter
        R.append(simulate(f"beim Laden ausgeschaltet: kein halber Stand gesichert ({name})", 30, lambda s: (aus(s) and s.st[MODUS] == "Automatik" and not s.halb and len(s.gesichert) > 1 and at(8) <= s.gesichert[-2] <= at(8, 2), stand(s)), soc=20, ziel=50, eingaben=ein,
                          user_events=start_halten(120) + [(at(8), HOLD, "off", U)]))
        # Wird erst geladen, ist der Stand vor „Laden aus Netz“ nur halb: Das Sichern übernimmt die Akku-Steuerung (hier nicht nachgebildet)
        R.append(simulate(f"erst laden: davor kein halber Stand gesichert ({name})", 5, lambda s: (s.st[MODUS] == "Laden aus Netz" and not s.gesichert, stand(s)), soc=20, ziel=50, eingaben=ein, user_events=start_halten(120)))
        R.append(simulate(f"ohne Absturz: zweimal gesichert, nie im Takt ({name})", 170, lambda s: (aus(s) and len(s.gesichert) == 2, stand(s)), soc=80, ziel=50, eingaben=ein, user_events=start_halten(150)))
    # Zeit während eines Neustarts abgelaufen, die Reserve erst 10 s nach dem Start lesbar: gleich zurückgestellt, nicht erst im 15-Minuten-Takt
    R.append(simulate("Zeit im Neustart abgelaufen, Reserve erst 10 s später da: gleich zurück", 24, lambda s: (aus(s), stand(s) + f" {[m[:60] for _, _, m in s.notes][-1:]}"), soc=80, ziel=50, user_events=start_halten(18),
                      ha_aus=[(at(16), at(20))], web_tot=[(at(16), at(20, 10))], vor=reserve_weg(at(16), at(20, 10))))

# B-310 (1.80.4): Die eigenen Aktionen nach „auto“ scheitern oder ihr Skript gibt es nicht mehr. Das Halten endet trotzdem einmal und mit Meldung;
# bis 1.80.3 brach der Lauf vor Merker und Schalter ab, und alle 5 min begann das von vorn.
EIGEN = lambda n, **k: {**MB, "auto_actions": [{"action": f"script.{n}", **k}]}
STAND = lambda s: f"Schalter {s.st[HOLD]}, Merker {s.st[MARKER]}, geschrieben {[o for _, o in s.lh_modbus]}, Meldungen {[a for _, a, _ in s.notes]}, Skript {len(s.skripte)}×, Abbrüche {len(s.errors)}"


def m310(name, modbus, meldung, skript_nach=3):
    def c(s):
        geht = name == "geht"
        return (frei(s) and NIE_RESERVE(s) and [o for _, o in s.lh_modbus] == modbus and [a for _, a, _ in s.notes][-1:] == [meldung] and [a for _, a, _ in s.notes].count(meldung) == 1
                and len(s.errors) == (not geht) and len(s.skripte) == geht and (not geht or (s.skripte[0] - s.lh_modbus[-1][0]).total_seconds() >= skript_nach)), STAND(s)
    return c


if NEU_206B:
    for name, art in (("geht", {}), ("fehlt", {}), ("fehlt", {"continue_on_error": True}), ("kaputt", {})):
        wie = f"Skript {name}{' (continue_on_error)' if art else ''}"
        kw = dict(soc=100, ziel=100, eingaben=EIGEN(name, **art))
        R.append(simulate(f"B-310 {wie}: Zeit abgelaufen", 45, m310(name, [BLOCK, "auto"], "ende"), user_events=start_halten(minuten_bis=20), **kw))
        # Der Wechselrichter fiel gerade selbst auf „auto“ zurück: einmal nachschreiben, dann die eigenen Aktionen
        R.append(simulate(f"B-310 {wie}: „auto“ nachgeschrieben", 30, m310(name, [BLOCK, "auto"], "ende"),
                          user_events=start_halten(minuten_bis=60) + [(at(10), HOLD, "off", U), (at(10), STM, "auto", None)], **kw))
    # Eingestellt ist die Notstromreserve, im Wechselrichter steht noch eine alte Sperre: Der Start löst sie zuerst. Fehlt das Skript, bricht dieser
    # Start ab, der 15-Minuten-Takt schaltet aus und meldet; der nächste Start klappt. Bis 1.80.3 scheiterte auch jeder weitere
    BIS_DA = lambda s: s.set_dt(BIS, at(240), init=True)  # schon eingestellt: Sonst räumt der Wechsel von „Halten bis“ die alte Sperre vorher weg
    RESTE = dict(soc=60, merker="on", vor=BIS_DA)
    NUR_RES = lambda n: {"backup_entities": [BACKUP], "auto_actions": [{"action": f"script.{n}"}]}

    def start310(s):
        n = [(a, m) for _, a, m in s.notes]
        return (not s.skripte and len(s.errors) == 1 and n and n[0][0] == "fehler" and hat(n[0][1], ("eigene Aktion ist gescheitert", "one of your own actions failed")) and len(n) == 2
                and [o for _, o in s.lh_modbus] == ["auto"] and [v for _, v in s.web] == [50] and s.st[HOLD] == "on" and s.st[MARKER] == "off"), STAND(s) + f", Reserve {s.web}"
    R.append(simulate("B-310 Skript fehlt, alte Sperre beim Start: meldet, der nächste Start hält", 40, start310, eingaben=NUR_RES("fehlt"),
                      user_events=[(at(0, 20), STM, BLOCK, None), (at(1), HOLD, "on", U), (at(25), HOLD, "on", U)], **RESTE))
    R.append(simulate("B-310 Skript geht, alte Sperre beim Start: gelöst, hält über die Reserve", 15, lambda s: (
        not s.errors and len(s.skripte) == 1 and [o for _, o in s.lh_modbus] == ["auto"] and [v for _, v in s.web] == [50] and s.st[HOLD] == "on", STAND(s)),
        eingaben=NUR_RES("geht"), user_events=[(at(0, 20), STM, BLOCK, None), (at(1), HOLD, "on", U)], **RESTE))

print(f"\n{sum(1 for r in R if r)}/{len(R)} Szenarien ok")
sys.exit(0 if all(R) else 1)
