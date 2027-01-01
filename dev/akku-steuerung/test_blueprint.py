"""Ablauf-Test für blueprints/automation/fronius_akku_steuerung.yaml (ohne Home Assistant).

Führt die Automation in einer kleinen Nachbildung aus: Zustände, Auslöser (Zustand, Vorlage, Uhrzeit, alle 5 min,
Start), Modus „queued“, Wartezeiten und Pausen in Sekunden-Schritten. Der Wechselrichter übernimmt einen Steuermodus
sofort – außer in Fehler-Fenstern: dann wirft das Setzen einen Fehler („Writing to the inverter failed:
ModbusConnectionError“, wie am 01.12.2026 um 22:25) oder die Entität ist „unavailable“. Der Ladestand folgt grob dem
Steuermodus (Laden aus Netz +2,5 kW, sonst Hauslast 400 W).

Aufruf (im Repository): python3 dev/akku-steuerung/test_blueprint.py   (braucht jinja2 und pyyaml)
"""
import ast
import functools
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import jinja2
import yaml

BP = os.environ.get("BP") or os.path.join(os.path.dirname(__file__), "../../blueprints/automation/fronius_akku_steuerung.yaml")


class L(yaml.SafeLoader):
    pass


L.add_constructor("!input", lambda l, n: {"__input__": l.construct_scalar(n)})
D = yaml.load(open(BP, encoding="utf-8"), Loader=L)
env = jinja2.Environment(extensions=["jinja2.ext.loopcontrols"])
env.from_string = functools.lru_cache(None)(env.from_string)  # jede Vorlage nur einmal übersetzen


def flt(v, d="__x"):
    try:
        return float(v)
    except (TypeError, ValueError):
        if d == "__x":
            raise
        return d


env.filters["float"] = flt
env.filters["int"] = lambda v, d=0: int(flt(v, d))
def rnd(v, p=0, method="common", default="__x"):  # wie HA (forgiving_round): ohne default Fehler bei Nicht-Zahl
    try:
        x = float(v)
    except (TypeError, ValueError):
        if default == "__x":
            raise ValueError(f"round got invalid input '{v}' but no default was specified")
        return default
    return round(x, int(p)) if int(p) else int(round(x))


env.filters["round"] = rnd
env.tests["search"] = lambda v, pat: re.search(pat, str(v)) is not None
env.filters["timestamp_custom"] = lambda v, fmt="%Y-%m-%d %H:%M:%S", local=True, default="__x": (
    datetime.fromtimestamp(float(v), timezone.utc).strftime(fmt) if isinstance(v, (int, float)) else default)

ZONE = timezone.utc  # Ortszeit der Nachbildung; die Abläufe zur Zeitumstellung setzen Europe/Vienna (B-311)
env.filters["as_datetime"] = lambda v: datetime.fromtimestamp(float(v), timezone.utc)  # wie HA: Zahl = Zeitstempel in UTC
env.filters["as_local"] = lambda v: v.astimezone(ZONE)

ADMIN, GAST = "admin-id", "gast-id"
# Handbetrieb (B-118): HAND="" prüft den Blueprint mit leerer Eingabe (dann laufen die Handbetrieb-Szenarien ohne Wirkung)
HAND = os.environ.get("HAND", "input_datetime.akku_hand")
INPUTS = dict(manual_entity=HAND, mode_entity="input_select.akku_modus", power_entity="input_number.akku_ladeleistung", target_entity="input_number.akku_ziel",
              duration_entity="input_number.akku_dauer", end_entity="input_datetime.akku_ende", soc_entity="sensor.soc",
              storage_mode_entity="select.steuermodus", grid_charge_entity="number.netz_laden", grid_discharge_entity="number.netz_entladen",
              option_auto="auto", option_charge="charge_from_grid", option_discharge="discharge_to_grid",
              hold_entity="input_boolean.akku_laden_halten", block_marker_entity="input_boolean.akku_halten_sperre_eingriff",
              brake_active_entity="input_boolean.akku_bremse_eingriff", option_block="block_discharging",
              peak_memo_entity="input_text.akku_spitzen_modbus_merker",
              auto_actions=[{"action": "script.reset_charging"}], allowed_users=ADMIN,
              notify_actions=[{"action": "notify.handy", "data": {"title": "{{ title }}", "message": "{{ message }}", "anlass": "{{ anlass }}"}}])


def resolve(x):
    if isinstance(x, dict) and "__input__" in x:
        return INPUTS[x["__input__"]]
    if isinstance(x, dict):
        return {k: resolve(v) for k, v in x.items()}
    if isinstance(x, list):
        return [resolve(v) for v in x]
    return x


BLUE = resolve({k: v for k, v in D.items() if k != "blueprint"})


def native(r):
    r = r.strip()
    try:
        return ast.literal_eval(r)
    except Exception:
        return {"True": True, "False": False, "None": None, "true": True, "false": False}.get(r, r)


def sekunden(t):
    """Zeitraum wie Home Assistant (cv.positive_time_period): Zahl = Sekunden, Text „HH:MM“ bzw. „HH:MM:SS“, Wörterbuch
    {hours, minutes, seconds}. Eine Vorlage (timeout: "{{ … }}", ab 1.47.0) ist vorher schon gerendert."""
    if isinstance(t, dict):
        return int(float(t.get("hours", 0)) * 3600 + float(t.get("minutes", 0)) * 60 + float(t.get("seconds", 0)))
    if isinstance(t, str) and ":" in t:
        x = [float(v) for v in t.split(":")] + [0]
        return int(x[0] * 3600 + x[1] * 60 + x[2])
    return int(float(t))


class St(SimpleNamespace):
    pass


class Sim:
    def __init__(self, t0, soc=10.0, fail=(), unavail=(), extern=(), user_events=(), drop_template=(), gone=(), halten=None, hand=None, sichern_dauer=0,
                 optionen=("auto", "charge_from_grid", "discharge_to_grid", "block_discharging", "block_charging", "pv_charge_limit")):
        """halten: Zustände der Helfer von Laden & Halten (Schalter, Merker, Lade-Bremse) – ohne: die Helfer gibt es nicht.
        optionen: Optionen des Speicher-Steuermodus. sichern_dauer: so viele Sekunden braucht homeassistant.save_persistent_states."""
        self.now = t0
        self.soc = soc
        self.fail, self.unavail, self.extern, self.user_events, self.drop_template = list(fail), list(unavail), list(extern), list(user_events), list(drop_template)
        # gone: ganze Integration weg (wie fronius_modbus deaktiviert, Test D 02.12.2026) – Steuermodus, Netz-Laden und
        # Ladestand gibt es nicht („unknown“), Schreiben läuft ins Leere (HA meldet keinen Fehler)
        self.gone = list(gone)
        self.st, self.attrs, self.changed, self.ctx = {}, {}, {}, {}
        # Kontext wie in Home Assistant: Jeder Lauf hat einen eigenen, die Automation (`this`) zeigt den zuletzt ausgelösten; er gilt 5 s
        self.ids, self.lauf_id, self.this_id, self.this_seit = 0, None, "start", t0 - timedelta(hours=1)
        self.automationen = []  # Kontexte anderer Automationen, die gerade laufen
        for e, v in {"input_select.akku_modus": "Automatik", "input_number.akku_ladeleistung": "2500", "input_number.akku_ziel": "25",
                     "input_number.akku_dauer": "6", "input_datetime.akku_ende": "2026-11-30 01:00:00", "select.steuermodus": "auto",
                     "number.netz_laden": "0", "number.netz_entladen": "0"}.items():
            self.set(e, v, None, init=True)
        for e, v in (halten or {}).items():
            self.set(e, v, None, init=True)
        self.attrs["select.steuermodus"] = {"options": list(optionen)}
        self.attrs["input_datetime.akku_ende"] = {"timestamp": (t0 - timedelta(days=2)).timestamp()}
        if hand is not None:  # Handbetrieb bis t0 + hand Minuten (Helfer „Akku Handbetrieb bis“)
            hb = t0 + timedelta(minutes=hand)
            self.attrs["input_datetime.akku_hand"] = {"timestamp": hb.timestamp()}
            self.st["input_datetime.akku_hand"], self.changed["input_datetime.akku_hand"] = hb.strftime("%Y-%m-%d %H:%M:%S"), t0
        self.update_soc()
        self.queue, self.cur, self.sichern_dauer = [], None, sichern_dauer
        self.notes, self.logs, self.writes, self.errors, self.scripts, self.gesichert = [], [], [], [], [], []
        self.ablauf = []  # Wechsel des Akku-Modus, jeder Aufruf der Automation und jede wartende Sekunde, in der Reihenfolge
        self.tpl_prev = {i: False for i in range(len(self.tpl_triggers()))}
        self.peak = soc

    # ---- Zustände ----
    def neue_id(self):
        self.ids += 1
        return f"k{self.ids}"

    def set(self, e, v, user, init=False):
        old = self.st.get(e)
        if e == "input_select.akku_modus" and not init and old != str(v):
            self.ablauf.append((self.now, f"Modus {v}"))
        self.st[e] = str(v)
        if init or old != str(v):
            self.changed[e] = self.now
            self.ctx[e] = St(user_id=user, parent_id=None, id=(self.lauf_id if user is None else None) or self.neue_id())
        if not init and old != str(v):
            self.on_state(e, old, str(v), user)

    def obj(self, e):
        if e not in self.st:
            return None
        return St(entity_id=e, state=self.st[e], name=e, last_changed=self.changed[e], attributes=self.attrs.get(e, {}),
                  context=self.ctx.get(e) or St(user_id=None, parent_id=None, id=None))

    def is_gone(self):
        return any(a <= self.now < b for a, b in getattr(self, "gone", []))

    def update_soc(self):
        self.st["sensor.soc"] = "unknown" if self.is_gone() else f"{self.soc:.1f}"

    def g(self, extra=None):
        sim = self

        class States:
            def __call__(self, e):
                return sim.st.get(e, "unknown")

            def __getitem__(self, e):
                return sim.obj(e)

            def __getattr__(self, dom):
                if dom == "automation":  # die eigene und die, die gerade laufen (B-276)
                    return [St(context=St(id=i, user_id=None, parent_id=None)) for i in [sim.this_id, *sim.automationen]]
                if dom == "person":
                    return [St(name="Admin", attributes={"user_id": ADMIN}), St(name="Gast", attributes={"user_id": GAST})]
                return []

        g = dict(states=States(), is_state=lambda e, v: self.st.get(e) == v, state_attr=lambda e, a: self.attrs.get(e, {}).get(a),
                 now=lambda: self.now.astimezone(ZONE), timedelta=timedelta, none=None)
        if extra:
            g.update(extra)
        return g

    def render(self, t, ctx):
        if isinstance(t, str) and ("{{" in t or "{%" in t):
            return native(env.from_string(t).render(**ctx))
        return t

    # ---- Auslöser ----
    def tpl_triggers(self):
        return [t for t in BLUE["triggers"] if t["trigger"] == "template"]

    def on_state(self, e, old, new, user):
        trg = SimpleNamespace(entity_id=e, from_state=St(state=old), to_state=St(state=new, name=e, last_changed=self.now, context=self.ctx[e]))
        for t in BLUE["triggers"]:
            if t["trigger"] != "state":
                continue
            ids = t["entity_id"] if isinstance(t["entity_id"], list) else [t["entity_id"]]
            if e in ids:
                self.ausloesen({"id": t["id"], "entity_id": e, "from_state": trg.from_state, "to_state": trg.to_state})

    def ausloesen(self, trig):
        """Oberste Bedingungen beim Auslösen prüfen, `this` festhalten, dann in die Schlange."""
        trig = dict(trig, _this={"context": {"id": self.this_id}})
        ctx = self.base_ctx(trig)
        if not all(self.cond(c, ctx) for c in BLUE.get("conditions") or []):
            return
        trig["_lauf"] = self.this_id = self.neue_id()
        self.this_seit = self.now
        self.queue.append(trig)

    def check_triggers(self, prev_now):
        ctx = self.g()  # Vorlagen-Auslöser kennen nur trigger_variables
        for k, v in BLUE.get("trigger_variables", {}).items():
            ctx[k] = self.render(v, ctx)
        for i, t in enumerate(self.tpl_triggers()):
            v = self.render(t["value_template"], ctx) is True
            if v and not self.tpl_prev[i] and not any(a <= self.now < b for a, b in self.drop_template):
                self.ausloesen({"id": t["id"]})
            self.tpl_prev[i] = v
        ts = self.attrs.get("input_datetime.akku_ende", {}).get("timestamp")
        if ts and prev_now.timestamp() < ts <= self.now.timestamp():
            self.ausloesen({"id": "ende"})
        if self.now.second == 0 and self.now.minute % 5 == 0:
            self.ausloesen({"id": "pruefung"})

    def base_ctx(self, trig):
        ctx = self.g({"trigger": trig, "this": trig.get("_this")})
        for k, v in BLUE["variables"].items():
            ctx[k] = self.render(v, ctx) if isinstance(v, str) else v
        return ctx

    # ---- Ablauf ----
    def run(self, trig):
        ctx = self.base_ctx(trig)
        yield from self.seq(BLUE["actions"], ctx)

    def cond(self, c, ctx):
        k = c["condition"]
        if k == "template":
            return self.render(c["value_template"], ctx) is True
        if k == "trigger":
            return ctx["trigger"]["id"] in (c["id"] if isinstance(c["id"], list) else [c["id"]])
        if k == "state":
            return self.st.get(c["entity_id"]) in (c["state"] if isinstance(c["state"], list) else [c["state"]])
        if k == "not":
            return not any(self.cond(x, ctx) for x in c["conditions"])
        if k == "or":
            return any(self.cond(x, ctx) for x in c["conditions"])
        raise AssertionError("Bedingung " + k)

    def seq(self, seq, ctx):
        for step in seq:
            if "choose" in step:
                for opt in step["choose"]:
                    if all(self.cond(c, ctx) for c in opt["conditions"]):
                        yield from self.seq(opt["sequence"], ctx)
                        break
                else:
                    if step.get("default"):
                        yield from self.seq(step["default"], ctx)
            elif "if" in step:
                if all(self.cond(c, ctx) for c in step["if"]):
                    yield from self.seq(step["then"], ctx)
                elif step.get("else"):
                    yield from self.seq(step["else"], ctx)
            elif "repeat" in step:
                i = 0
                while True:
                    i += 1
                    ctx["repeat"] = {"index": i}
                    yield from self.seq(step["repeat"]["sequence"], ctx)
                    if all(self.cond(c, ctx) for c in step["repeat"]["until"]):
                        break
                    assert i < 50, "Endlosschleife"
            elif "variables" in step:
                for k, t in step["variables"].items():
                    ctx[k] = self.render(t, ctx)
            elif "delay" in step:
                s = int(float(self.render(step["delay"]["seconds"], ctx)))
                for _ in range(s):
                    yield 1
            elif "wait_template" in step:
                for _ in range(sekunden(self.render(step["timeout"], ctx))):
                    if self.render(step["wait_template"], ctx) is True:
                        break
                    yield 1
            elif "parallel" in step:
                self.ablauf.append((self.now, "parallel"))  # kostet in Home Assistant schon genug, um das Rennen mit der Lade-Bremse zu verlieren (B-269)
                # alle Zweige zugleich, jeder mit eigenen Variablen; weiter geht es, wenn alle fertig sind
                offen = [self.seq([z], dict(ctx)) for z in step["parallel"]]
                while offen:
                    offen = [z for z in offen if next(z, None) is not None]
                    if offen:
                        yield 1
            elif "sequence" in step:
                yield from self.seq(step["sequence"], ctx)
            elif "action" in step:
                try:
                    self.action(step, ctx)
                except RuntimeError as e:
                    if not step.get("continue_on_error"):
                        self.errors.append((self.now, str(e)))
                        return
                if step["action"] == "homeassistant.save_persistent_states":
                    for _ in range(self.sichern_dauer):  # langsamer Datenträger
                        yield 1
            else:
                raise AssertionError("unbekannter Schritt " + str(step))

    def broken(self):
        return any(a <= self.now < b for a, b in self.fail + self.unavail)

    def action(self, step, ctx):
        a = step["action"]
        data = {k: self.render(v, ctx) for k, v in (step.get("data") or {}).items()}
        ent = self.render((step.get("target") or {}).get("entity_id"), ctx)
        if a != "input_select.select_option":
            self.ablauf.append((self.now, f"{a} {data['option']}" if a == "select.select_option" else a))
        if self.is_gone() and (a.startswith("select.") or (a == "number.set_value" and ent.startswith("number.netz"))):
            return  # Entität gibt es gerade nicht – HA führt nichts aus
        if a == "select.select_option":
            if self.broken():
                raise RuntimeError("Writing to the inverter failed: ModbusConnectionError")
            self.writes.append((self.now, data["option"]))
            self.set(ent, data["option"], None)
        elif a == "number.set_value":
            if ent.startswith("number.netz") and self.broken():
                raise RuntimeError("Writing to the inverter failed: ModbusConnectionError")
            self.set(ent, data["value"], None)
        elif a == "input_select.select_option" or a == "input_number.set_value":
            self.set(ent, data.get("option", data.get("value")), None)
        elif a in ("input_boolean.turn_on", "input_boolean.turn_off"):
            self.set(ent, "on" if a.endswith("_on") else "off", None)
        elif a == "input_datetime.set_datetime":
            # wie Home Assistant: Der Helfer behält nur Datum und Uhrzeit. Im Herbst gilt 02:00 bis 03:00 immer als das erste Mal
            ts = datetime.fromtimestamp(float(data["timestamp"]), ZONE).replace(fold=0).timestamp()
            self.attrs[ent] = {"timestamp": ts}
            self.set(ent, datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), None)
        elif a == "logbook.log":
            assert data.get("name") and data.get("message")
            self.logs.append((self.now, data["message"]))
        elif a.startswith("notify.") or a == "persistent_notification.create":
            self.notes.append((self.now, data.get("anlass"), data.get("message")))
        elif a.startswith("script."):
            if self.broken():
                raise RuntimeError("Modbus Error: Not connected")
            self.scripts.append(self.now)
        elif a == "homeassistant.save_persistent_states":  # B-251
            assert step.get("continue_on_error") is True and not step.get("target")
            self.gesichert.append((self.now, self.st.get("input_select.akku_modus")))
        else:
            raise AssertionError("unbekannte Aktion " + a)

    def physik(self):
        mode = self.st["select.steuermodus"]
        if mode in ("unavailable", "unknown"):
            mode = self._held  # der Wechselrichter arbeitet weiter, HA sieht ihn nur nicht
        if mode == "charge_from_grid":
            n = self.st["number.netz_laden"]
            self.soc = min(100, self.soc + float(self._held_n if n == "unknown" else n) / 3600 / 128)
        elif mode == "auto":
            self.soc = max(5, self.soc - 400 / 3600 / 128)
        self.peak = max(self.peak, self.soc)
        self.update_soc()

    def step(self):
        prev = self.now
        self.now += timedelta(seconds=1)
        self.physik()
        # Wechselrichter-Entität nicht verfügbar? (danach meldet sie wieder ihren letzten echten Zustand)
        un = any(a <= self.now < b for a, b in self.unavail)
        if un and self.st["select.steuermodus"] != "unavailable":
            self._held = self.st["select.steuermodus"]
            self.set("select.steuermodus", "unavailable", None)
        elif not un and self.st["select.steuermodus"] == "unavailable":
            self.set("select.steuermodus", self._held, None)
        weg = self.is_gone()
        if weg and self.st["select.steuermodus"] != "unknown":
            self._held, self._held_n = self.st["select.steuermodus"], self.st["number.netz_laden"]
            self.set("select.steuermodus", "unknown", None)
            self.set("number.netz_laden", "unknown", None)
        elif not weg and self.st["select.steuermodus"] == "unknown":
            self.set("select.steuermodus", self._held, None)
            self.set("number.netz_laden", self._held_n, None)
        for t, e, v, u in [x for x in self.extern if x[0] == self.now]:
            self.set(e, v, u)
        for t, e, v, u in [x for x in self.user_events if x[0] == self.now]:
            self.set(e, v, u)
        self.check_triggers(prev)
        # Modus „queued“: ein Lauf nach dem anderen
        while True:
            if self.cur is None:
                if not self.queue:
                    return
                assert len(self.queue) <= 10, "mehr als max: 10 Läufe in der Schlange"
                trig = self.queue.pop(0)
                self.cur, self.cur_id = self.run(trig), trig.get("_lauf")
            self.lauf_id = self.cur_id  # nur, solange der Lauf selbst etwas tut
            try:
                next(self.cur)
                self.lauf_id = None
                return  # Lauf wartet 1 s
            except StopIteration:
                self.cur = None
            except Exception as e:  # z. B. Vorlagenfehler: HA bricht den Lauf ab
                self.errors.append((self.now, f"{type(e).__name__}: {e}"))
                self.cur = None
            self.lauf_id = None
            if self.now - self.this_seit > timedelta(seconds=5):
                self.this_id = self.neue_id()


T0 = datetime(2026, 12, 1, 21, 30, tzinfo=timezone.utc)


def at(m, s=0):
    return T0 + timedelta(minutes=m, seconds=s)


def simulate(name, minutes, check, **kw):
    sim = Sim(T0, **kw)
    sim.queue.append({"id": "start"})
    for _ in range(minutes * 60):
        sim.step()
    ok, msg = check(sim)
    w = [f"{t:%H:%M:%S} {o}" for t, o in sim.writes]
    print(f"{'ok ' if ok else 'FEHLER'} {name}: {msg}")
    if not ok or "-v" in sys.argv:
        print("   Schreibvorgänge:", w)
        print("   Meldungen:", [(f"{t:%H:%M:%S}", a, m) for t, a, m in sim.notes])
        print("   Abbrüche:", sim.errors, " Skript:", [f"{t:%H:%M:%S}" for t in sim.scripts])
    return ok


START = [(at(1), "input_select.akku_modus", "Laden aus Netz", ADMIN)]
ZIEL_T = None


def ziel_zeit(sim):
    for t, o in sim.writes:
        if o == "charge_from_grid":
            return t
    return None


def fehlerfrei(sim):
    return not [n for n in sim.notes if n[1] in ("fehler", "korrektur")] and not sim.errors


results = []
# 1) Normaler Ablauf: 10 % → Ziel 25 %, danach Automatik
results.append(simulate("normal", 60, lambda s: (s.st["select.steuermodus"] == "auto" and s.st["input_select.akku_modus"] == "Automatik"
                                                and s.peak < 25.6 and fehlerfrei(s) and len(s.scripts) == 1 and s.st["number.netz_laden"] == "2500",
                                                f"Spitze {s.peak:.1f} %, Steuermodus {s.st['select.steuermodus']}, Skript {len(s.scripts)}×"), user_events=START))

# Zeitpunkt, zu dem 25 % erreicht werden (aus Lauf 1): 10 → 25 % mit 2,5 kW ≈ 15 × 128 Wh / 2500 W ≈ 46 min
probe = Sim(T0, user_events=START)
probe.queue.append({"id": "start"})
for _ in range(3600):
    probe.step()
    if probe.st["input_select.akku_modus"] == "Automatik" and probe.now > at(2):
        break
TZ = probe.now
print(f"   (Ziel erreicht um {TZ:%H:%M:%S})")

# 2) Wie am 01.12.: genau beim Zurückstellen bricht Modbus kurz weg (5 s)
results.append(simulate("Aussetzer 5 s beim Zurückstellen", 90, lambda s: (s.st["select.steuermodus"] == "auto" and s.peak < 25.6 and fehlerfrei(s) and len(s.scripts) == 1,
                                                f"Spitze {s.peak:.1f} %, Versuche auf auto: {sum(1 for t, o in s.writes if o == 'auto')}"),
                        user_events=START, fail=[(TZ - timedelta(seconds=1), TZ + timedelta(seconds=5))]))

# 3) Längerer Ausfall (8 min): Warnung, dann Korrektur durch die Prüfung
def c3(s):
    f = [n for n in s.notes if n[1] == "fehler"]
    k = [n for n in s.notes if n[1] == "korrektur"]
    fix = [t for t, o in s.writes if o == "auto"]
    return (s.st["select.steuermodus"] == "auto" and len(f) >= 1 and len(k) == 1 and fix and fix[0] <= TZ + timedelta(minutes=13) and len(s.scripts) == 1,
            f"{len(f)} Warnung(en), Korrektur um {fix[0]:%H:%M:%S}, Spitze {s.peak:.1f} %" if fix else "nie auf auto")
results.append(simulate("Ausfall 8 min beim Zurückstellen", 90, c3, user_events=START, fail=[(TZ - timedelta(seconds=1), TZ + timedelta(minutes=8))]))

# 4) Entität 10 min „unavailable“, kommt mit charge_from_grid zurück
results.append(simulate("Wechselrichter 10 min nicht verfügbar", 90, lambda s: (s.st["select.steuermodus"] == "auto" and [n for n in s.notes if n[1] == "korrektur"],
                                                f"Ende {s.st['select.steuermodus']}, Spitze {s.peak:.1f} %"),
                        user_events=START, unavail=[(TZ - timedelta(seconds=1), TZ + timedelta(minutes=10))]))

# 5) Hängt ohne erkennbaren Anlass (Automatik, Steuermodus springt auf charge_from_grid) → spätestens nach 5 min zurück
def c5(s):
    fix = [t for t, o in s.writes if o == "auto" and t > at(17)]
    return (bool(fix) and fix[0] - at(17) <= timedelta(minutes=5, seconds=15) and s.st["select.steuermodus"] == "auto",
            f"zurück nach {(fix[0] - at(17)).seconds} s" if fix else "nie zurück")
results.append(simulate("extern hängengeblieben", 40, c5, soc=50, extern=[(at(17), "select.steuermodus", "charge_from_grid", None)]))

# 6) andere Steuermodi (Ladesperre, Lade-Bremse, Kalibrierhilfe) bleiben unberührt
results.append(simulate("andere Modi unberührt", 60, lambda s: (not s.writes and s.st["select.steuermodus"] == "discharge_limit", f"{len(s.writes)} Schreibvorgänge"),
                        soc=50, extern=[(at(3), "select.steuermodus", "block_charging", None), (at(20), "select.steuermodus", "pv_charge_limit", None),
                                        (at(35), "select.steuermodus", "discharge_limit", None)]))

# 7) Start-Fehler: Laden aus Netz lässt sich 6 min nicht setzen → Warnung, danach setzt die Prüfung charge_from_grid
def c7(s):
    f = [n for n in s.notes if n[1] == "fehler"]
    k = [n for n in s.notes if n[1] == "korrektur"]
    return (len(f) >= 1 and len(k) == 1 and s.st["number.netz_laden"] == "2500" and s.st["select.steuermodus"] == "auto" and s.peak >= 24.9,
            f"{len(f)} Warnung(en), Korrektur {k[0][0]:%H:%M:%S}" if k else "keine Korrektur")
results.append(simulate("Start lässt sich 6 min nicht setzen", 100, c7, user_events=START, fail=[(at(1), at(7))]))

# 8) Sperre: Gast stellt „Laden aus Netz“ → zurück auf Automatik, nie charge_from_grid
results.append(simulate("Sperre (Gast)", 20, lambda s: (not [o for t, o in s.writes if o == "charge_from_grid"] and s.st["input_select.akku_modus"] == "Automatik"
                                                       and [n for n in s.notes if n[1] == "sperre"], f"Schreibvorgänge {[o for t, o in s.writes]}"),
                        user_events=[(at(1), "input_select.akku_modus", "Laden aus Netz", GAST)]))

# 9) Höchstdauer: 0,5 h bei Ziel 100 %
results.append(simulate("Höchstdauer", 50, lambda s: (s.st["select.steuermodus"] == "auto" and [n for n in s.notes if n[1] == "ende" and ("Höchstdauer" in n[2] or "Maximum duration" in n[2])] and fehlerfrei(s),
                                                     f"Ende {s.st['select.steuermodus']}, Ladestand {s.soc:.1f} %"),
                        user_events=[(at(0, 30), "input_number.akku_dauer", "0.5", ADMIN), (at(0, 40), "input_number.akku_ziel", "100", ADMIN)] + START))

# 10) Ziel-Auslöser verpasst (z. B. Neustart im falschen Moment) → die Prüfung beendet trotzdem
def c10(s):
    e = [n for n in s.notes if n[1] == "ende"]
    return (s.st["select.steuermodus"] == "auto" and e and ("Ziel" in e[0][2] or "Target" in e[0][2]) and s.peak < 28, f"Spitze {s.peak:.1f} %, Meldung {e[0][2] if e else '–'}")
results.append(simulate("Ziel-Auslöser verpasst", 90, c10, user_events=START, drop_template=[(at(2), at(90))]))

# 11) Neustart mit hängendem Modus (wie heute früh): Automatik + charge_from_grid → sofort korrigiert
def c11(s):
    fix = [t for t, o in s.writes if o == "auto"]
    return (bool(fix) and fix[0] < T0 + timedelta(seconds=30) and [n for n in s.notes if n[1] == "korrektur"], f"zurück um {fix[0]:%H:%M:%S}" if fix else "nie")
sim11 = dict(soc=98)
s11 = Sim(T0, **sim11)
s11.st["select.steuermodus"] = "charge_from_grid"
s11.changed["input_select.akku_modus"] = T0 - timedelta(hours=8)
s11.queue.append({"id": "start"})
for _ in range(600):
    s11.step()
ok, msg = c11(s11)
print(f"{'ok ' if ok else 'FEHLER'} Neustart mit hängendem Modus: {msg}")
results.append(ok)

# 12) Prüfung direkt nach einem Wechsel greift nicht ein (Akku-Modus seit < 2 min)
results.append(simulate("Prüfung kurz nach Wechsel", 10, lambda s: (not [n for n in s.notes if n[1] in ("korrektur", "fehler")], f"Meldungen {s.notes}"),
                        user_events=[(at(4, 50), "input_select.akku_modus", "Laden aus Netz", ADMIN)]))

# 13) Wie Test D am 02.12.2026: fronius_modbus ganz weg (Ladestand unbekannt), genau dann läuft die Höchstdauer ab.
#     Erwartet: Lauf bricht nicht ab, Meldung „beendet“ trotzdem, Warnung, nach der Rückkehr Korrektur.
def c13(s):
    e = [n for n in s.notes if n[1] == "ende"]
    f = [n for n in s.notes if n[1] == "fehler"]
    k = [n for n in s.notes if n[1] == "korrektur"]
    ok = (not s.errors and e and ("Höchstdauer" in e[0][2] or "Maximum duration" in e[0][2]) and f and len(k) == 1 and s.st["select.steuermodus"] == "auto"
          and s.st["input_select.akku_modus"] == "Automatik" and len(s.scripts) == 1)
    return ok, f"Abbrüche {len(s.errors)}, Ende-Meldung „{e[0][2] if e else '–'}“, {len(f)} Warnung(en), Korrektur {len(k)}×"
results.append(simulate("Integration weg beim Ablauf der Höchstdauer", 50, c13,
                        user_events=[(at(0, 30), "input_number.akku_dauer", "0.5", ADMIN), (at(0, 40), "input_number.akku_ziel", "100", ADMIN)] + START,
                        gone=[(at(30, 30), at(34, 30))]))

# 14) Vorgabe der Meldung (Seitenleiste, ab 1.30.0): Fehler in eigener Meldung, damit „beendet“/„korrigiert“ sie nicht ersetzt
def vorgabe_meldung(node):
    for k, v in (node or {}).items():
        if k == "notify_actions":
            return v["default"]
        if isinstance(v, dict) and "input" in v:
            r = vorgabe_meldung(v["input"])
            if r:
                return r
    return None
kennung = vorgabe_meldung(D["blueprint"]["input"])[0]["data"]["notification_id"]
if "{{" in kennung:
    ids = {a: env.from_string(kennung).render(**({"anlass": a} if a else {})) for a in ("ende", "sperre", "korrektur", "fehler", "")}
    ok = ids == {"ende": "akku_steuerung", "sperre": "akku_steuerung", "korrektur": "akku_steuerung", "fehler": "akku_steuerung_fehler", "": "akku_steuerung"}
    print(f"{'ok ' if ok else 'FEHLER'} Vorgabe: Fehler als eigene Meldung: {ids}")
    results.append(ok)

# ---- ab 1.38.0 (B-038): Laden & Halten hält über die Entladesperre → am Ende von „Laden aus Netz“ direkt auf „Entladen sperren“ ----
HOLD, MERKER, BREMSE = "input_boolean.akku_laden_halten", "input_boolean.akku_halten_sperre_eingriff", "input_boolean.akku_bremse_eingriff"
HAELT = {HOLD: "on", MERKER: "on", BREMSE: "off"}


def folge(s):
    """Schreibvorgänge am Steuermodus (ohne Wiederholungen derselben Option)."""
    f = []
    for t, o in s.writes:
        if not f or f[-1] != o:
            f.append(o)
    return f


def gesperrt_direkt(s):
    e = [n for n in s.notes if n[1] == "ende"]
    lb = [m for t, m in s.logs if "direkt" in m or "directly" in m]
    ok = (folge(s) == ["charge_from_grid", "block_discharging"] and not s.scripts and s.st["select.steuermodus"] == "block_discharging"
          and s.st["input_select.akku_modus"] == "Automatik" and fehlerfrei(s) and e and ("gesperrt" in e[0][2] or "blocked" in e[0][2]) and lb)
    return ok, f"Folge {folge(s)}, Skript {len(s.scripts)}×, Spitze {s.peak:.1f} %, Meldung „{e[0][2] if e else '–'}“"


results.append(simulate("Laden & Halten: am Ziel direkt auf Entladen sperren", 60, gesperrt_direkt, user_events=START, halten=HAELT))


def ziel_bis_sperre(s):
    """Sekunden zwischen dem Ziel (Akku-Modus wird „Automatik“) und dem Schreiben der Sperre – und ob dazwischen „auto“ stand."""
    t_b = [t for t, o in s.writes if o == "block_discharging"]
    return t_b[0] if t_b else None


s15 = Sim(T0, user_events=START, halten=HAELT)
s15.queue.append({"id": "start"})
stm, auto_dazwischen, t_auto = [], False, None
for _ in range(3600):
    s15.step()
    stm.append(s15.st["select.steuermodus"])
    if s15.st["input_select.akku_modus"] == "Automatik" and s15.now > at(2) and t_auto is None:
        t_auto = s15.now
ok = ("auto" not in stm[stm.index("charge_from_grid"):] and t_auto is not None and ziel_bis_sperre(s15) is not None
      and ziel_bis_sperre(s15) <= t_auto)
print(f"{'ok ' if ok else 'FEHLER'} Laden & Halten: Sperre steht vor „Automatik“, nie „auto“ dazwischen: Sperre {ziel_bis_sperre(s15):%H:%M:%S}, Automatik {t_auto:%H:%M:%S}")
results.append(ok)


def alter_weg(name, **kw):
    def c(s):
        return (folge(s) == ["charge_from_grid", "auto"] and len(s.scripts) == 1 and s.st["select.steuermodus"] == "auto" and fehlerfrei(s)
                and not [m for t, m in s.logs if "direkt" in m or "directly" in m], f"Folge {folge(s)}, Skript {len(s.scripts)}×")
    results.append(simulate(name, 60, c, user_events=START, **kw))


alter_weg("Laden & Halten über Notstromreserve (Merker aus): wie bisher über auto", halten={HOLD: "on", MERKER: "off", BREMSE: "off"})
alter_weg("Schalter Laden & Halten aus, Merker an: wie bisher", halten={HOLD: "off", MERKER: "on", BREMSE: "off"})
alter_weg("Lade-Bremse greift ein: wie bisher über auto", halten={HOLD: "on", MERKER: "on", BREMSE: "on"})
alter_weg("Steuermodus ohne Option block_discharging: wie bisher", halten=HAELT, optionen=("auto", "charge_from_grid", "discharge_to_grid"))
alter_weg("ohne Bremse-Helfer, Merker aus: wie bisher", halten={HOLD: "on", MERKER: "off"})

# Modbus-Aussetzer 5 s genau am Ziel: erster Versuch scheitert, der zweite setzt die Sperre; nie „auto“
def c_a5(s):
    return (folge(s) == ["charge_from_grid", "block_discharging"] and not s.scripts and s.st["input_select.akku_modus"] == "Automatik"
            and not s.errors and not [n for n in s.notes if n[1] in ("fehler", "korrektur")] and s.peak < 26,
            f"Folge {folge(s)}, Skript {len(s.scripts)}×, Spitze {s.peak:.1f} %")
TZ15 = None
probe = Sim(T0, user_events=START, halten=HAELT)
probe.queue.append({"id": "start"})
for _ in range(3600):
    probe.step()
    if probe.st["select.steuermodus"] == "block_discharging":
        TZ15 = probe.now
        break
results.append(simulate("Laden & Halten: Aussetzer 5 s am Ziel", 60, c_a5, user_events=START, halten=HAELT,
                        fail=[(TZ15 - timedelta(seconds=1), TZ15 + timedelta(seconds=5))]))

# Ausfall 8 min am Ziel: drei Versuche scheitern → wie bisher über „auto“ (Warnung, dann Korrektur); Akku-Modus sofort „Automatik“,
# der Steuermodus bleibt nicht auf charge_from_grid
def c_a8(s):
    k = [n for n in s.notes if n[1] == "korrektur"]
    lb = [m for t, m in s.logs if "nicht direkt" in m or "could not be set directly" in m]
    t_a = [t for t, o in s.writes if o == "auto"]
    return (s.st["select.steuermodus"] == "auto" and s.st["input_select.akku_modus"] == "Automatik" and len(k) == 1 and len(s.scripts) == 1 and lb
            and t_a and t_a[0] <= TZ15 + timedelta(minutes=13) and not s.errors,
            f"Ende {s.st['select.steuermodus']}, Korrektur {len(k)}×, auto um {t_a[0]:%H:%M:%S}" if t_a else "nie auto")
results.append(simulate("Laden & Halten: Ausfall 8 min am Ziel", 90, c_a8, user_events=START, halten=HAELT,
                        fail=[(TZ15 - timedelta(seconds=1), TZ15 + timedelta(minutes=8))]))

# Laden & Halten endet, während der erste Versuch scheitert → kein zweiter Versuch, wie bisher über „auto“
def c_aus(s):
    e = [n for n in s.notes if n[1] == "ende"]
    return (folge(s) == ["charge_from_grid", "auto"] and len(s.scripts) == 1 and s.st["select.steuermodus"] == "auto" and not s.errors
            and e and [t for t, o in s.writes if o == "auto"][0] <= TZ15 + timedelta(seconds=40)
            and timedelta(0) <= e[0][0] - [t for t, o in s.writes if o == "auto"][0] <= timedelta(seconds=5),  # ab 1.74.0 erst der Wechselrichter, dann die Meldung
            f"Folge {folge(s)}, Skript {len(s.scripts)}×, Ende-Meldung {e[0][0]:%H:%M:%S}, auto {[t for t, o in s.writes if o == 'auto'][0]:%H:%M:%S}")
results.append(simulate("Laden & Halten endet während des Sperrens", 60, c_aus, user_events=START, halten=HAELT,
                        fail=[(TZ15 - timedelta(seconds=1), TZ15 + timedelta(seconds=10))],
                        extern=[(TZ15 + timedelta(seconds=3), HOLD, "off", None), (TZ15 + timedelta(seconds=4), MERKER, "off", None)]))

# Abgleich nach dem Wechsel auf „Automatik“: Sperre steht. Hält Laden & Halten noch → nicht anfassen; sonst wie bisher „auto“
for name, merker, soll in (("hält noch: Sperre bleibt", "on", "block_discharging"), ("hält nicht mehr: auto", "off", "auto")):
    s = Sim(T0, soc=60, halten={HOLD: "on", MERKER: merker, BREMSE: "off"})
    s.st["select.steuermodus"] = "block_discharging"
    s.queue.append({"id": "modus", "entity_id": "input_select.akku_modus", "from_state": St(state="Laden aus Netz"),
                    "to_state": St(state="Automatik", name="input_select.akku_modus", context=St(user_id=None))})
    for _ in range(120):
        s.step()
    ok = s.st["select.steuermodus"] == soll and len(s.scripts) == (0 if soll != "auto" else 1) and not s.errors
    print(f"{'ok ' if ok else 'FEHLER'} Abgleich nach „Automatik“, Laden & Halten {name}: {s.st['select.steuermodus']}, Skript {len(s.scripts)}×")
    results.append(ok)

# Prüfung alle 5 min und Neustart lassen die Sperre von Laden & Halten stehen
s = Sim(T0, soc=60, halten=HAELT)
s.st["select.steuermodus"] = "block_discharging"
s.changed["input_select.akku_modus"] = T0 - timedelta(hours=2)
s.queue.append({"id": "start"})
for _ in range(1800):
    s.step()
ok = not s.writes and s.st["select.steuermodus"] == "block_discharging" and not s.notes
print(f"{'ok ' if ok else 'FEHLER'} Prüfung und Neustart lassen die Sperre stehen: {len(s.writes)} Schreibvorgänge")
results.append(ok)

# ===== Handbetrieb (B-118, Paket 1.56.0) =====
AN = bool(HAND)  # mit HAND="" muss alles wie ohne Handbetrieb laufen
hand_logs = lambda s: [m for t, m in s.logs if "Handbetrieb" in m or "Manual mode" in m]

# H1) extern hängengeblieben wie 5), aber Handbetrieb bis +60 min: nichts zurückgestellt, Logbuch höchstens alle 30 min
def c_h1(s):
    fix = [t for t, o in s.writes if o == "auto" and t > at(17)]
    if not AN:
        return (bool(fix) and fix[0] - at(17) <= timedelta(minutes=5, seconds=15), "ohne Eingabe: korrigiert wie sonst")
    L = hand_logs(s)
    return (not s.writes and s.st["select.steuermodus"] == "charge_from_grid" and not [n for n in s.notes if n[1] == "korrektur"] and 1 <= len(L) <= 2
            and ("nicht zurückgestellt" in L[0] or "not reset" in L[0]), f"{len(s.writes)} Schreibvorgänge, Logbuch {len(L)}×: {L[0][:90] if L else '–'}")
results.append(simulate("Handbetrieb: extern gesetzt, nicht zurückgestellt", 45, c_h1, soc=50, hand=60,
                        extern=[(at(17), "select.steuermodus", "charge_from_grid", None)]))

# H2) Handbetrieb endet um +25 min: die nächste Prüfung stellt zurück
def c_h2(s):
    fix = [t for t, o in s.writes if o == "auto"]
    return (bool(fix) and (fix[0] >= at(25) if AN else True) and fix[0] <= at(30, 15) and s.st["select.steuermodus"] == "auto"
            and len([n for n in s.notes if n[1] == "korrektur"]) == 1, f"zurück um {fix[0]:%H:%M:%S}" if fix else "nie zurück")
results.append(simulate("Handbetrieb abgelaufen: Prüfung korrigiert wieder", 45, c_h2, soc=50, hand=25,
                        extern=[(at(17), "select.steuermodus", "charge_from_grid", None)]))

# H3) im Handbetrieb gilt ein Moduswechsel über den Akku-Modus weiter, und das Ziel beendet ihn (wie 1)
results.append(simulate("Handbetrieb: Laden aus Netz startet und endet am Ziel", 60,
                        lambda s: (s.st["select.steuermodus"] == "auto" and s.st["input_select.akku_modus"] == "Automatik" and s.peak < 25.6
                                   and [o for t, o in s.writes][:1] == ["charge_from_grid"] and fehlerfrei(s),
                                   f"Folge {[o for t, o in s.writes]}, Spitze {s.peak:.1f} %"), user_events=START, hand=120))

# H4) Leistung: läuft „Laden aus Netz“ und steht die Netz-Ladeleistung von außen auf 0 W, schreibt die Prüfung sie sonst neu
for name, hb in (("ohne Handbetrieb: neu geschrieben", None), ("Handbetrieb: bleibt 0 W", 120)):
    s = Sim(T0, soc=10, user_events=START, extern=[(at(10), "number.netz_laden", "0", None)], hand=hb)
    s.queue.append({"id": "start"})
    for _ in range(20 * 60):
        s.step()
    soll = "0" if hb and AN else "2500"
    ok = s.st["number.netz_laden"] == soll and s.st["select.steuermodus"] == "charge_from_grid" and not s.errors
    print(f"{'ok ' if ok else 'FEHLER'} Leistung {name}: {s.st['number.netz_laden']} W, Meldungen {[n[1] for n in s.notes]}")
    results.append(ok)

# B-251 (1.79.0): Jeder Wechsel des Akku-Modus wird gesichert, beim Beginn eines Modus bevor der Wechselrichter umgestellt wird – mit „Ende“;
# die Prüfung sichert nie. Beendet die Akku-Steuerung das Laden selbst, sichert schon dieser Lauf (nicht erst der nächste, der auf die Meldung wartet).
# B-269 (1.79.1): Nach dem Wechsel auf „Automatik“ kommt „auto“ vor allem anderen, gleich danach das Sichern. Lade-Bremse
# und Lade-Grenze begrenzen beim selben Wechsel, ein späteres „auto“ höbe das wieder auf.
if "save_persistent_states" in open(BP, encoding="utf-8").read():
    SICHERN, AUTO = "homeassistant.save_persistent_states", "select.select_option auto"

    def ende_folge(s, erwartet, auto=True):
        """gesichert: Akku-Modus bei jedem Sichern; auto: nach „Automatik“ gleich „auto“, das Sichern höchstens 1 s nach dem Wechsel."""
        i = [k for k, (t, x) in enumerate(s.ablauf) if x == "Modus Automatik"][-1]
        t0, danach = s.ablauf[i][0], s.ablauf[i + 1:]
        erst = danach[0][1] if danach else "nichts"
        sich = [t for t, x in danach if x == SICHERN]
        ok = ([m for _, m in s.gesichert] == erwartet and (not auto or erst == AUTO) and sich and sich[0] - t0 <= timedelta(seconds=1)
              and s.gesichert[0][0] <= s.writes[0][0] and s.ablauf.index((s.gesichert[0][0], SICHERN)) < [x for _, x in s.ablauf].index("select.select_option charge_from_grid"))
        return ok, f"gesichert {[(f'{t:%H:%M:%S}', m) for t, m in s.gesichert]}, nach „Automatik“ zuerst {erst}"

    def c_sichern(s):
        ok, txt = ende_folge(s, ["Laden aus Netz", "Automatik", "Automatik"])
        return ok and s.ende_da and fehlerfrei(s), txt
    s = Sim(T0, soc=10, user_events=START)
    s.queue.append({"id": "start"})
    s.ende_da = False
    for _ in range(100 * 60):
        s.step()
        if len(s.gesichert) == 1 and not s.ende_da:  # beim ersten Sichern steht das neue „Ende“ schon da
            s.ende_da = any(a.get("timestamp", 0) > s.now.timestamp() + 600 for e, a in s.attrs.items() if e.startswith("input_datetime."))
    ok, txt = c_sichern(s)
    print(f"{'ok ' if ok else 'FEHLER'} Ziel erreicht: jeder Moduswechsel gesichert, „auto“ zuerst, die Prüfung sichert nie: {txt}")
    results.append(ok)
    ENDE = lambda wer: [(at(20), "input_select.akku_modus", "Automatik", wer)]
    results.append(simulate("von Hand beendet: „auto“ zuerst, einmal gesichert", 60, lambda s: ende_folge(s, ["Laden aus Netz", "Automatik"]), soc=10, user_events=START + ENDE(ADMIN)))
    results.append(simulate("von einer Automation beendet: „auto“ zuerst, einmal gesichert", 60, lambda s: ende_folge(s, ["Laden aus Netz", "Automatik"]), soc=10, user_events=START, extern=ENDE(None)))
    # Das Sichern dauert, und die Lade-Bremse (oder Lade-Grenze, Ladesperre) stellt währenddessen schon um: kein zweites „auto“ (Fund Tab 2.0, 28.12.)
    def einmal_auto(modus):
        def f(s):
            danach = [o for t, o in s.writes if t >= at(20)]
            return danach == ["auto"] and s.st["select.steuermodus"] == modus and fehlerfrei(s), f"geschrieben {danach}, am Ende {s.st['select.steuermodus']}, Meldungen {[a for _, a, _ in s.notes]}"
        return f
    for modus in ("pv_charge_limit", "block_charging"):
        for wer, wie in (("von Hand", {"user_events": START + ENDE(ADMIN)}), ("von einer Automation", {"user_events": START, "extern": ENDE(None)})):
            extern = wie.pop("extern", []) + [(at(20, 1), "select.steuermodus", modus, None)]
            results.append(simulate(f"{wer} beendet, Sichern dauert 3 s, inzwischen {modus}: nur ein „auto“", 60, einmal_auto(modus), soc=10, sichern_dauer=3, extern=extern, **wie))
    # … aber: Kam „auto“ nicht an und steht noch der alte Modus, wird es wiederholt
    results.append(simulate("Sichern dauert 3 s, der erste Befehl ging verloren: „auto“ noch einmal", 60, lambda s: (s.st["select.steuermodus"] == "auto" and len([o for t, o in s.writes if t >= at(20) and o == "auto"]) >= 1, f"{[(f'{t:%H:%M:%S}', o) for t, o in s.writes]}"),
                            soc=10, sichern_dauer=3, user_events=START + ENDE(ADMIN), fail=[(at(19, 58), at(20, 5))]))
    # „auto“ kommt erst in der Pause zwischen zwei Versuchen an, gleich danach begrenzt die Lade-Bremse: auch dann kein zweites „auto“
    results.append(simulate("„auto“ kommt 13 s später an, dann pv_charge_limit: kein zweites „auto“", 60,
                            lambda s: ([o for t, o in s.writes if t >= at(20)] == [] and s.st["select.steuermodus"] == "pv_charge_limit" and fehlerfrei(s), f"{[(f'{t:%H:%M:%S}', o) for t, o in s.writes]}, am Ende {s.st['select.steuermodus']}"),
                            soc=10, user_events=START + ENDE(ADMIN), fail=[(at(19, 58), at(20, 5))], extern=[(at(20, 13), "select.steuermodus", "auto", None), (at(20, 14), "select.steuermodus", "pv_charge_limit", None)]))
    # Nichts zu schreiben (Laden & Halten hält über die Entladesperre) oder nicht erreichbar: trotzdem gleich gesichert
    results.append(simulate("Entladesperre bleibt stehen: trotzdem gesichert, kein „auto“", 60, lambda s: (lambda e: (e[0] and "auto" not in folge(s), e[1]))(ende_folge(s, ["Laden aus Netz", "Automatik", "Automatik"], auto=False)), user_events=START, halten=HAELT))
    results.append(simulate("Wechselrichter beim Ende von Hand 40 s gestört: sofort gesichert, danach „auto“", 60, lambda s: (lambda e: (e[0] and s.st["select.steuermodus"] == "auto", e[1]))(ende_folge(s, ["Laden aus Netz", "Automatik"])), soc=10, user_events=START + ENDE(ADMIN), fail=[(at(20) - timedelta(seconds=1), at(20, 40))]))
    results.append(simulate("Wechselrichter am Ziel 12 s nicht verfügbar: sofort gesichert, danach „auto“", 60, lambda s: (lambda e: (e[0] and s.st["select.steuermodus"] == "auto", e[1]))(ende_folge(s, ["Laden aus Netz", "Automatik", "Automatik"], auto=False)), user_events=START, unavail=[(TZ15 - timedelta(seconds=1), TZ15 + timedelta(seconds=12))]))

# ---- B-276 (1.80.0): „Entladen“ endet am Ziel, und eine andere Automation (Lade-Grenze, Spitzen kappen, Kalibrierhilfe) begrenzt, bevor der Lauf für den
#      Moduswechsel drankommt: kein zweites „auto“, das die Begrenzung aufhebt. Nur, wenn es nachweislich jemand gestellt hat. Fällt der Wechselrichter von
#      selbst auf einen anderen Modus, bleibt es bei „auto“.
def entladen_endet(name, herkunft, nach_auto, modus="pv_charge_limit"):
    s = Sim(T0, soc=30, user_events=[(at(1), "input_select.akku_modus", "Entladen", ADMIN)])
    ende = None
    for _ in range(10 * 60):
        if s.now == at(5):
            s.soc = 24.0  # Ziel 25 % erreicht (das Entladen selbst bildet dieser Test nicht nach)
        s.step()
        if ende is None and s.now > at(2) and s.st["input_select.akku_modus"] == "Automatik":
            ende = s.now
        if ende is not None and s.now == ende + timedelta(seconds=2):
            s.set("select.steuermodus", modus, ADMIN if herkunft == "nutzer" else None)
            c = s.ctx["select.steuermodus"]
            c.id = s.neue_id()
            if herkunft == "folge":  # reagiert auf den Moduswechsel und ist schon fertig
                c.parent_id = s.ctx["input_select.akku_modus"].id
            if herkunft == "takt":  # Zeit-Auslöser, läuft noch
                s.automationen.append(c.id)
        if ende is not None and s.now > ende + timedelta(seconds=90):
            break
    danach = [o for t, o in s.writes if ende is not None and t >= ende]
    soll = ["auto"] + (["auto"] if nach_auto else [])
    ok = danach == soll and s.st["select.steuermodus"] == ("auto" if nach_auto else modus) and not s.errors
    print(f"{'ok ' if ok else 'FEHLER'} {name}: geschrieben {danach}, am Ende {s.st['select.steuermodus']}, Abbrüche {s.errors}")
    results.append(ok)
if "states.automation" in open(BP, encoding="utf-8").read() or os.environ.get("ALT_PRUEFEN"):
    entladen_endet("„Entladen“ endet, Lade-Grenze reagiert auf den Wechsel: bleibt", "folge", False)
    entladen_endet("„Entladen“ endet, eine Automation mit Zeit-Auslöser begrenzt: bleibt", "takt", False, "discharge_limit")
    entladen_endet("„Entladen“ endet, jemand sperrt das Laden von Hand: bleibt", "nutzer", False, "block_charging")
    entladen_endet("„Entladen“ endet, der Wechselrichter fällt von selbst auf einen anderen Modus: wieder „auto“", "selbst", True, "block_charging")

# H5) Neustart mit hängendem Modus wie 11), aber im Handbetrieb: nichts geschrieben
s = Sim(T0, soc=60, hand=30)
s.st["select.steuermodus"] = "charge_from_grid"
s.changed["input_select.akku_modus"] = T0 - timedelta(hours=2)
s.queue.append({"id": "start"})
for _ in range(60):
    s.step()
ok = (not s.writes and s.st["select.steuermodus"] == "charge_from_grid" and len(hand_logs(s)) == 1) if AN else s.st["select.steuermodus"] == "auto"
print(f"{'ok ' if ok else 'FEHLER'} Handbetrieb: Neustart stellt nicht zurück: {len(s.writes)} Schreibvorgänge, Logbuch {hand_logs(s)[:1]}")
results.append(ok)

# B-261 (1.79.5): Eine Entladesperre, die niemand mehr kennt, meldet die Prüfung nach gut 6 Stunden einmal – gelöst wird sie nie
SPERRE_AB = [(at(3), "select.steuermodus", "block_discharging", None)]
FREI = {"input_boolean.akku_laden_halten": "off", "input_boolean.akku_halten_sperre_eingriff": "off", "input_boolean.akku_bremse_eingriff": "off"}
SPITZE = "input_text.akku_spitzen_modbus_merker"


def vergessen(*minuten):
    """gemeldet genau in diesen Minuten nach dem Beginn, sonst nichts – und nichts geschrieben"""
    def f(s):
        wann = [round((t - T0).total_seconds() / 60) for t, a, m in s.notes if a == "fehler" and re.search("Entladen ist seit 6 Stunden gesperrt|blocked for 6 hours", m)]
        ok = wann == list(minuten) and len(s.notes) == len(s.logs) == len(minuten) and not s.writes and not s.errors
        return ok, f"gemeldet nach {wann} min, geschrieben {len(s.writes)}, Steuermodus {s.st['select.steuermodus']}"
    return f


for name, minuten, erwartet, kw in (
        ("niemand kennt sie: einmal gemeldet", 800, [365], dict(halten=FREI)),
        ("ohne die Helfer von Laden & Halten: einmal gemeldet", 500, [365], {}),
        ("nach 5 h 50 min wieder frei: nichts", 500, [], dict(halten=FREI, extern=SPERRE_AB + [(at(353), "select.steuermodus", "auto", None)])),
        ("Laden & Halten hält: nichts", 500, [], dict(halten={**FREI, "input_boolean.akku_laden_halten": "on", "input_boolean.akku_halten_sperre_eingriff": "on"})),
        ("Laden & Halten löst noch (nur der Merker an): nichts", 500, [], dict(halten={**FREI, "input_boolean.akku_halten_sperre_eingriff": "on"})),
        ("Merker von Laden & Halten nicht lesbar: nichts", 500, [], dict(halten={**FREI, "input_boolean.akku_halten_sperre_eingriff": "unavailable"})),
        ("Spitzenkappen sperrt: nichts", 500, [], dict(halten={**FREI, SPITZE: '{"s": "an", "m": "r", "w": 0, "t": 1}'})),
        ("Spitzenkappen beobachtet nur: gemeldet", 500, [365], dict(halten={**FREI, SPITZE: '{"s":"beob","m":"r","w":0,"t":1}'})),
        ("Handbetrieb: nichts", 500, [], dict(halten=FREI, hand=600)),
        ("Wechselrichter nach 5 h kurz weg: zählt neu", 800, [665], dict(halten=FREI, unavail=[(at(302), at(304))])),
        ("Laden sperren statt Entladen sperren: nichts", 500, [], dict(halten=FREI, extern=[(at(3), "select.steuermodus", "block_charging", None)]))):
    if not HAND and "hand" in kw:
        continue
    results.append(simulate(f"Entladesperre, {name}", minuten, vergessen(*erwartet), soc=50, **{"extern": SPERRE_AB, **kw}))

# B-311 (1.80.4): Höchstdauer über die Zeitumstellung. Sie stimmt auf die Minute; nur ein Ende in der doppelten Stunde im Herbst (beim zweiten Mal) gilt als 03:00
def umstellung(tag, modus, laenge):
    global ZONE
    ZONE, schlecht, zahl = ZoneInfo("Europe/Vienna"), [], 0
    for ab in range(-90, 211, 30):  # Minuten um 00:00 UTC; umgestellt wird um 01:00 UTC
        for dauer in laenge:
            s = Sim(tag + timedelta(minutes=ab, seconds=-5), soc=10 if modus == "Laden aus Netz" else 90)
            s.st.update({"input_number.akku_dauer": str(dauer), "input_number.akku_ziel": "95" if modus == "Laden aus Netz" else "5"})
            for _ in range(5):
                s.step()
            s.set("input_select.akku_modus", modus, ADMIN)
            an, soll = s.now, s.now + timedelta(hours=dauer)
            while s.st["input_select.akku_modus"] == modus and s.now < soll + timedelta(hours=2):
                s.step()
            lokal = soll.astimezone(ZONE)
            if lokal.fold:
                soll += timedelta(minutes=60 - lokal.minute)
            zahl += 1
            if s.errors or not 0 <= (s.now - soll).total_seconds() <= 40:
                schlecht.append(f"ab {an.astimezone(ZONE):%H:%M%z} {dauer} h: {(s.now - an).total_seconds() / 3600:.2f} h {s.errors[:1]}")
    ZONE = timezone.utc
    print(f"{'ok ' if not schlecht else 'FEHLER'} Zeitumstellung {tag:%d.%m.}, {modus}: {zahl - len(schlecht)} von {zahl} enden richtig {schlecht[:3] or ''}")
    results.append(not schlecht)


if HAND:  # einmal genügt
    umstellung(datetime(2026, 3, 29, tzinfo=timezone.utc), "Laden aus Netz", (0.5, 1, 2))
    umstellung(datetime(2026, 10, 25, tzinfo=timezone.utc), "Laden aus Netz", (0.5, 1, 1.25, 2))
    umstellung(datetime(2026, 10, 25, tzinfo=timezone.utc), "Entladen", (1,))

print(f"\n{sum(1 for r in results if r)}/{len(results)} Szenarien ok")
sys.exit(0 if all(results) else 1)
