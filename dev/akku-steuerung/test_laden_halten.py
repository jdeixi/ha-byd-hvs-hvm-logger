"""Ablauf-Test für blueprints/automation/fronius_akku_laden_halten.yaml (ohne Home Assistant).

Führt Laden & Halten in einer kleinen Nachbildung aus (Sekunden-Schritte, Modus „queued“) – zusammen mit einer
vereinfachten Akku-Steuerung und einem Wechselrichter, der das Verhalten vom 01./02.12.2026 zeigt:

- Die Akku-Steuerung schreibt nach jedem Wechsel des Akku-Modus den Speicher-Steuermodus über Modbus (1 s später),
  nach „auto“ 3 s später das Skript „Raten zurücksetzen“ (auch Modbus); bei „Laden aus Netz“ und erreichtem Ziel
  stellt sie den Akku-Modus auf „Automatik“.
- Das Schreiben der Notstromreserve (Web-Zugang) stört Modbus für STOER Sekunden: Modbus-Schreibbefehle in dieser
  Zeit hängen bis zum Ende der Störung (02.12.: „auto“ hing 70 s; 01.12.: Schreibfehler, Akku lud bis 100 %).
- Ladestand: charge_from_grid +2,5 kW, discharge_to_grid −2,5 kW, sonst Hauslast 400 W bis zur Reserve; 128 Wh je %.

Aufruf (im Repository): python3 dev/akku-steuerung/test_laden_halten.py [-v]   (braucht jinja2 und pyyaml)
Alter Blueprint zum Vergleich: BP=<datei> <venv>/python dev/akku-steuerung/test_laden_halten.py
"""
import ast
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

def from_json(v, default="__x"):
    """wie in HA: from_json(default) liefert bei ungültigem JSON den Ersatzwert"""
    import json
    try:
        return json.loads(v)
    except (TypeError, ValueError):
        if default == "__x":
            raise
        return default


env.filters["from_json"] = from_json
env.tests["match"] = lambda v, pat: re.match(pat, str(v)) is not None

HOLD, BIS, VORHER, MODUS, ZIEL, SOC, RES, STM = ("input_boolean.halten", "input_datetime.bis", "input_number.vorher",
                                                  "input_select.akku_modus", "input_number.ziel", "sensor.soc", "number.reserve",
                                                  "select.steuermodus")


def make_inputs(storage):
    return dict(hold_entity=HOLD, until_entity=BIS, before_entity=VORHER, mode_entity=MODUS, target_entity=ZIEL, soc_entity=SOC,
                backup_entities=[], grid_status_entities=[], reserve_entity=RES, storage_mode_entity=storage, grid_charge=True, max_days=3,
                notify_actions=[{"action": "notify.handy", "data": {"title": "{{ title }}", "message": "{{ message }}", "anlass": "{{ anlass }}"}}])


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


class Sim:
    def __init__(self, t0, soc, reserve=5, ziel=50, storage=STM, modus="Automatik", user_events=(), modbus_tot=()):
        global SIM
        SIM = self
        self.BLUE = resolve({k: v for k, v in D.items() if k != "blueprint"}, make_inputs(storage))
        self.now, self.soc = t0, soc
        self.user_events, self.modbus_tot = list(user_events), list(modbus_tot)
        self.st, self.attrs, self.changed, self.ctx = {}, {}, {}, {}
        for e, v in {HOLD: "off", VORHER: "0.0", MODUS: modus, ZIEL: str(float(ziel)), RES: str(reserve), STM: SOLL[modus],
                     "number.netz_laden": "2500"}.items():
            self.set(e, v, None, init=True)
        self.set_dt(BIS, t0 - timedelta(hours=8), init=True)
        self.update_soc()
        self.queue, self.cur = [], None
        self.notes, self.errors, self.web, self.modbus = [], [], [], []  # web: (zeit, wert); modbus: (soll_zeit, ist_zeit, was)
        self.pending = []  # [fällig, was, wert]
        self.stoer_bis = t0 - timedelta(seconds=1)
        self.peak = soc
        self.tpl_prev = {}

    # ---- Zustände ----
    def set(self, e, v, user, init=False, parent=None):
        old = self.st.get(e)
        self.st[e] = str(v)
        if init or old != str(v):
            self.changed[e] = self.now
            self.ctx[e] = (user, parent)
        if not init and old != str(v):
            self.on_state(e, old, str(v), user, parent)

    def set_dt(self, e, dt, init=False, user=None, parent=None):
        self.attrs[e] = {"timestamp": dt.timestamp()}
        self.set(e, dt.strftime("%Y-%m-%d %H:%M:%S"), user, init=init, parent=parent)

    def update_soc(self):
        self.st[SOC] = f"{self.soc:.1f}"

    def g(self, extra=None):
        sim = self

        class States:
            def __call__(self, e):
                return sim.st.get(e, "unknown")

        g = dict(states=States(), is_state=lambda e, v: self.st.get(e) == v, state_attr=lambda e, a: self.attrs.get(e, {}).get(a),
                 now=lambda: self.now, timedelta=timedelta, none=None)
        if extra:
            g.update(extra)
        return g

    def render(self, t, ctx):
        if isinstance(t, str) and ("{{" in t or "{%" in t):
            return native(env.from_string(t).render(**ctx))
        return t

    # ---- Auslöser ----
    def on_state(self, e, old, new, user, parent):
        to = St(state=new, name=e, context=St(user_id=user, parent_id=parent))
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
            self.queue.append({"id": t["id"], "entity_id": e, "from_state": St(state=old), "to_state": to})
        # Nachbildung Akku-Steuerung: Moduswechsel → Steuermodus über Modbus setzen
        if e == MODUS:
            self.pending.append([self.now + timedelta(seconds=1), "steuermodus", SOLL[new]])

    def check_triggers(self, prev):
        for i, t in enumerate(self.BLUE["triggers"]):
            if t["trigger"] == "template":
                v = self.render(t["value_template"], self.base_ctx({})) is True
                if v and not self.tpl_prev.get(i):
                    self.queue.append({"id": t["id"]})
                self.tpl_prev[i] = v
            elif t["trigger"] == "time":
                ts = self.attrs.get(BIS, {}).get("timestamp")
                if ts and prev.timestamp() < ts <= self.now.timestamp():
                    self.queue.append({"id": t["id"]})
            elif t["trigger"] == "time_pattern":
                m = int(str(t["minutes"]).strip("/"))
                if self.now.second == 0 and self.now.minute % m == 0:
                    self.queue.append({"id": t["id"]})

    def base_ctx(self, trig):
        ctx = self.g({"trigger": trig})
        for part in ("trigger_variables", "variables"):
            for k, v in self.BLUE.get(part, {}).items():
                ctx[k] = self.render(v, ctx) if isinstance(v, str) else v
        return ctx

    # ---- Ablauf ----
    def run(self, trig):
        ctx = self.base_ctx(trig)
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
            elif "variables" in step:
                for k, t in step["variables"].items():
                    ctx[k] = self.render(t, ctx)
            elif "delay" in step:
                for _ in range(int(float(self.render(step["delay"]["seconds"], ctx)))):
                    yield 1
            elif "wait_template" in step:
                h, m, s = (int(x) for x in step["timeout"].split(":"))
                for _ in range(h * 3600 + m * 60 + s):
                    if self.render(step["wait_template"], ctx) is True:
                        break
                    yield 1
            elif "stop" in step:
                raise Stop()
            elif "action" in step:
                self.action(step, ctx)
            else:
                raise AssertionError("unbekannter Schritt " + str(step))

    def action(self, step, ctx):
        a = step["action"]
        data = {k: self.render(v, ctx) for k, v in (step.get("data") or {}).items()}
        ent = self.render((step.get("target") or {}).get("entity_id"), ctx)
        if a == "number.set_value" and ent == RES:  # Web-Zugang: stört Modbus
            self.web.append((self.now, int(float(data["value"]))))
            self.stoer_bis = self.now + timedelta(seconds=STOER)
            self.set(ent, int(float(data["value"])), None, parent="lh")
        elif a in ("input_select.select_option", "input_number.set_value"):
            self.set(ent, data.get("option", data.get("value")), None, parent="lh")
        elif a in ("input_boolean.turn_off", "input_boolean.turn_on"):
            self.set(ent, "on" if a.endswith("on") else "off", None, parent="lh")
        elif a == "input_datetime.set_datetime":
            self.set_dt(ent, datetime.fromtimestamp(float(data["timestamp"]), timezone.utc), parent="lh")
        elif a.startswith("notify.") or a == "persistent_notification.create":
            self.notes.append((self.now, data.get("anlass"), data.get("message")))
        else:
            raise AssertionError("unbekannte Aktion " + a)

    # ---- Wechselrichter und Akku-Steuerung ----
    def wechselrichter(self):
        tot = any(a <= self.now < b for a, b in self.modbus_tot)
        for p in [p for p in self.pending if p[0] <= self.now]:
            if tot or self.now < self.stoer_bis:
                continue  # hängt (Störung nach Reserve-Schreiben bzw. Wechselrichter nicht erreichbar)
            self.pending.remove(p)
            self.modbus.append((p[0], self.now, f"{p[1]}={p[2]}"))
            if p[1] == "steuermodus":
                self.set(STM, p[2], None, parent="steuerung")
                if p[2] == "auto":
                    self.pending.append([self.now + timedelta(seconds=3), "reset", "raten"])
        # Ziel der Akku-Steuerung
        if self.st[MODUS] == "Laden aus Netz" and self.soc >= float(self.st[ZIEL]):
            self.set(MODUS, "Automatik", None, parent="steuerung")
        mode = self.st[STM]
        res = float(self.st[RES])
        if mode == "charge_from_grid":
            self.soc = min(100, self.soc + 2500 / 3600 / 128)
        elif mode == "discharge_to_grid":
            self.soc = max(res, self.soc - 2500 / 3600 / 128)
        elif self.soc > res:
            self.soc = max(res, self.soc - 400 / 3600 / 128)
        self.peak = max(self.peak, self.soc)
        self.update_soc()

    def step(self):
        prev = self.now
        self.now += timedelta(seconds=1)
        self.wechselrichter()
        for t, e, v, u in [x for x in self.user_events if x[0] == self.now]:
            if e == BIS:
                self.set_dt(e, v, user=u)
            else:
                self.set(e, v, u)
        self.check_triggers(prev)
        while True:
            if self.cur is None:
                if not self.queue:
                    return
                assert len(self.queue) <= 10, "mehr als max: 10 Läufe in der Schlange"
                self.cur = self.run(self.queue.pop(0))
            try:
                next(self.cur)
                return
            except StopIteration:
                self.cur = None
            except Exception as e:
                self.errors.append((self.now, f"{type(e).__name__}: {e}"))
                self.cur = None


T0 = datetime(2026, 12, 2, 15, 30, tzinfo=timezone.utc)
U = "nutzer"


def at(m, s=0):
    return T0 + timedelta(minutes=m, seconds=s)


def kollision(s):
    """Modbus-Schreibbefehle, die wegen der Reserve-Störung > 5 s hingen."""
    return [(a, b, w) for a, b, w in s.modbus if (b - a).total_seconds() > 5]


def simulate(name, minutes, check, erwartet_alt=True, **kw):
    sim = Sim(T0, **kw)
    for _ in range(minutes * 60):
        sim.step()
    ok, msg = check(sim)
    print(f"{'ok ' if ok else 'FEHLER'} {name}: {msg}")
    if not ok or "-v" in sys.argv:
        print("   Reserve (Web):", [(f"{t:%H:%M:%S}", v) for t, v in sim.web])
        print("   Modbus:", [(f"{a:%H:%M:%S}", f"{b:%H:%M:%S}", w) for a, b, w in sim.modbus])
        print("   Meldungen:", [(f"{t:%H:%M:%S}", a, (m or "")[:90]) for t, a, m in sim.notes])
        print("   Abbrüche:", sim.errors, " Ende:", {k: sim.st[k] for k in (HOLD, MODUS, STM, RES, VORHER)}, f"SOC {sim.soc:.2f}")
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

print(f"\n{sum(1 for r in R if r)}/{len(R)} Szenarien ok")
sys.exit(0 if all(R) else 1)
