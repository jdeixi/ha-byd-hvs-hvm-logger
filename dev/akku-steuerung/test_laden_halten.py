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


class Sim:
    def __init__(self, t0, soc, reserve=5, ziel=50, storage=STM, modus="Automatik", user_events=(), modbus_tot=(), lehnt_ab=None,
                 standard_meldung=False, eingaben=None, werte=None, web_tot=(), neustart=()):
        """lehnt_ab: Wechselrichter nimmt eine Notstromreserve ab diesem Wert nicht an (Wert bleibt, wie er war).
        eingaben: Eingaben der Automation anders setzen; werte: Inhalt des Text-Helfers der Feineinstellungen;
        web_tot: Zeiträume, in denen das Schreiben der Reserve nicht ankommt (Web-Zugang weg);
        neustart: Zeitpunkte, zu denen Home Assistant neu startet (Auslöser „start“)."""
        global SIM
        SIM = self
        self.BLUE = resolve({k: v for k, v in D.items() if k != "blueprint"}, make_inputs(storage, standard_meldung, eingaben))
        self.web_tot, self.neustart = list(web_tot), list(neustart)
        self.lehnt_ab, self.abgelehnt, self.seite = lehnt_ab, [], []  # seite: Meldungen in der Seitenleiste (zeit, kennung, text)
        self.now, self.soc = t0, soc
        self.user_events, self.modbus_tot = list(user_events), list(modbus_tot)
        self.st, self.attrs, self.changed, self.ctx = {}, {}, {}, {}
        for e, v in {HOLD: "off", VORHER: "0.0", MODUS: modus, ZIEL: str(float(ziel)), RES: str(reserve), STM: SOLL[modus],
                     "number.netz_laden": "2500"}.items():
            self.set(e, v, None, init=True)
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
            elif t["trigger"] == "homeassistant" and self.now in self.neustart:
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
        if a == "number.set_value" and ent == RES and (
                (self.lehnt_ab is not None and float(data["value"]) >= self.lehnt_ab) or any(x <= self.now < y for x, y in self.web_tot)):
            self.abgelehnt.append((self.now, int(float(data["value"]))))  # Wechselrichter lehnt ab bzw. Web-Zugang weg: nichts ändert sich
        elif a == "number.set_value" and ent == RES:  # Web-Zugang: stört Modbus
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
            if a == "persistent_notification.create":
                self.seite.append((self.now, data.get("notification_id"), data.get("message")))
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
        print("   Abgelehnt:", [(f"{t:%H:%M:%S}", v) for t, v in sim.abgelehnt], " Seitenleiste:", [(f"{t:%H:%M:%S}", k) for t, k, m in sim.seite])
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

print(f"\n{sum(1 for r in R if r)}/{len(R)} Szenarien ok")
sys.exit(0 if all(R) else 1)
