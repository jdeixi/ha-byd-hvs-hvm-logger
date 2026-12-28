"""Ablauf-Test für blueprints/automation/akku_knoepfe.yaml (ohne Home Assistant): Knöpfe in Push-Meldungen.

Prüft die festen Regeln: nur Knöpfe dieses Pakets, nur eingetragene Personen (Benutzer aus dem Kontext des Ereignisses),
„Heute nicht“ nur vor der angekündigten Prüfzeit, „Jetzt beenden“ höchstens 12 h nach der Meldung und nur, solange Laden
& Halten läuft – und dass nie etwas gestartet wird. Dazu, dass die Vorankündigung des Vollladen-Wächters und die
Meldungen von Laden & Halten die passenden Knöpfe tragen.

Aufruf (im Repository): python3 dev/akku-steuerung/test_knoepfe.py [-v]   (braucht jinja2 und pyyaml)
Englischer Blueprint: KN=<datei> python3 dev/akku-steuerung/test_knoepfe.py
"""
import functools
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HIER, "test_laden_halten.py"), encoding="utf-8") as f:
    kern, marke, _ = f.read().partition("\nclass Sim:")
assert marke, "test_laden_halten.py ist anders aufgebaut als erwartet"
__file__ = os.path.join(HIER, "test_laden_halten.py")
exec(compile(kern, __file__, "exec"))
env.filters["timestamp_custom"] = lambda ts, fmt="%Y-%m-%d %H:%M:%S", local=True: datetime.fromtimestamp(float(ts), timezone.utc).strftime(fmt)
env.from_string = functools.lru_cache(None)(env.from_string)

KN = yaml.load(open(os.environ.get("KN") or os.path.join(HIER, "../../blueprints/automation/akku_knoepfe.yaml"), encoding="utf-8"), Loader=L)
EIN = vorgaben(KN["blueprint"]["input"])
EIN["people"] = ["person.ich"]
BLUE = resolve({k: v for k, v in KN.items() if k != "blueprint"}, EIN)
HOLD, SKIP = EIN["hold_entity"], EIN["skip_entity"]
ICH, ANDERE = "u-ich", "u-andere"
T0 = datetime(2026, 12, 15, 22, 0, tzinfo=timezone.utc)
PRUEF = int(datetime(2026, 12, 16, 1, 0, tzinfo=timezone.utc).timestamp())


class Sim:
    def __init__(self, now=T0, hold="on", skip_ts=0):
        self.now = now
        self.st = {HOLD: hold, SKIP: "x", "person.ich": "home", "person.andere": "home"}
        self.attrs = {SKIP: {"timestamp": skip_ts}, "person.ich": {"user_id": ICH}, "person.andere": {"user_id": ANDERE}}
        self.calls, self.logs = [], []

    def render(self, t, ctx):
        if isinstance(t, str) and ("{{" in t or "{%" in t):
            return native(env.from_string(t).render(**ctx))
        return t

    def drueck(self, aktion, user=ICH):
        trig = {"id": "0", "platform": "event", "event": St(data={"action": aktion}, context=St(user_id=user))}
        ctx = dict(states=lambda e: self.st.get(e, "unknown"), is_state=lambda e, v: self.st.get(e) == v,
                   state_attr=lambda e, a: self.attrs.get(e, {}).get(a), now=lambda: self.now, trigger=trig)
        for k, v in BLUE["variables"].items():
            ctx[k] = self.render(v, ctx)
        if not all(self.render(c["value_template"], ctx) is True for c in BLUE["conditions"]):
            return False
        self.seq(BLUE["actions"], ctx)
        return True

    def seq(self, seq, ctx):
        for step in seq:
            if "choose" in step:
                for opt in step["choose"]:
                    if all(self.render(c["value_template"], ctx) is True for c in opt["conditions"]):
                        self.seq(opt["sequence"], ctx)
                        break
            elif "if" in step:
                if all(self.render(c["value_template"], ctx) is True for c in step["if"]):
                    self.seq(step["then"], ctx)
            elif "action" in step:
                a, data = step["action"], {k: self.render(v, ctx) for k, v in (step.get("data") or {}).items()}
                ent = (step.get("target") or {}).get("entity_id")
                self.calls.append((a, ent, data))
                assert a in ("input_datetime.set_datetime", "input_boolean.turn_off", "logbook.log", "homeassistant.save_persistent_states"), "startet etwas? " + a
                if a == "input_datetime.set_datetime":
                    self.attrs[ent] = {"timestamp": float(data["timestamp"])}
                elif a == "input_boolean.turn_off":
                    self.st[ent] = "off"
                elif a == "logbook.log":
                    self.logs.append(data["message"])
            else:
                raise AssertionError("unbekannter Schritt " + str(step))


ERG = []


def fall(name, ok, msg):
    print(f"{'ok ' if ok else 'FEHLER'} {name}: {msg}")
    ERG.append(bool(ok))


V = f"AKKU_VOLL_AUSSETZEN_{PRUEF}"
H = f"AKKU_HALTEN_BEENDEN_{int(T0.timestamp())}"

s = Sim()
fall("Heute nicht – setzt genau die Prüfzeit aus", s.drueck(V) and s.attrs[SKIP]["timestamp"] == PRUEF + 60 and s.logs,
     f"aussetzen bis {datetime.fromtimestamp(s.attrs[SKIP]['timestamp'], timezone.utc):%d.%m. %H:%M}, Logbuch {s.logs}")
s = Sim(skip_ts=PRUEF + 86400)
fall("Heute nicht – längere Aussetzung bleibt", s.drueck(V) and s.attrs[SKIP]["timestamp"] == PRUEF + 86400, f"{s.calls[:1]}")
s = Sim(now=T0.replace(day=16, hour=1, minute=5))
fall("Heute nicht – nach der Prüfzeit wirkungslos", not s.drueck(V) and not s.calls, f"{s.calls}")
s = Sim(now=T0.replace(day=15, hour=9))
fall("Heute nicht – Prüfzeit mehr als 12 h entfernt", not s.drueck(V), f"{s.calls}")
s = Sim()
fall("andere Person – nichts", not s.drueck(V, ANDERE) and not s.drueck(H, ANDERE) and not s.calls, f"{s.calls}")
s = Sim()
fall("ohne Benutzer (von außen) – nichts", not s.drueck(V, None) and not s.drueck(H, None), f"{s.calls}")
s = Sim()
fall("fremde und kaputte Knöpfe – nichts", not any(s.drueck(a) for a in ("URI", "OPEN_123", "AKKU_VOLL_AUSSETZEN_", "AKKU_HALTEN_BEENDEN_x1",
                                                                           "AKKU_LADEN_STARTEN_1", "xAKKU_HALTEN_BEENDEN_1")), f"{s.calls}")
s = Sim(now=T0.replace(hour=23))
fall("Jetzt beenden – schaltet Laden & Halten aus", s.drueck(H) and s.st[HOLD] == "off", f"{s.calls[:1]}")
s = Sim(now=T0.replace(day=16, hour=10, minute=1))
fall("Jetzt beenden – nach 12 h wirkungslos", not s.drueck(H) and s.st[HOLD] == "on", f"{s.calls}")
s = Sim(hold="off")
fall("Jetzt beenden – läuft nicht, nichts zu tun", not s.drueck(H) and not s.calls, f"{s.calls}")
EIN0 = BLUE["variables"]["people"]
BLUE["variables"]["people"] = []
s = Sim()
fall("ohne eingetragene Person wirkt kein Knopf", not s.drueck(V) and not s.drueck(H), f"{s.calls}")
BLUE["variables"]["people"] = EIN0

# ---- Knöpfe in den Meldungen der anderen Blueprints ----
VL = yaml.load(open(os.path.join(HIER, "../../blueprints/automation/" + ("fronius_akku_vollladen_en.yaml" if os.environ.get("KN") else "fronius_akku_vollladen.yaml")), encoding="utf-8"), Loader=L)
LH = yaml.load(open(os.path.join(HIER, "../../blueprints/automation/" + ("fronius_akku_laden_halten_en.yaml" if os.environ.get("KN") else "fronius_akku_laden_halten.yaml")), encoding="utf-8"), Loader=L)


def finde(x, key, val):
    if isinstance(x, dict):
        if x.get(key) == val:
            yield x
        for v in x.values():
            yield from finde(v, key, val)
    elif isinstance(x, list):
        for v in x:
            yield from finde(v, key, val)


vor = next(finde(VL["actions"], "anlass", "vorschau"))
url = "/a/steuerung?aks=full"
k = native(env.from_string(vor["knoepfe"]).render(pruef_ts=PRUEF, knoepfe=[{"action": "URI", "title": "x", "uri": url}]))
fall("Vorankündigung trägt „Heute nicht“ mit der Prüfzeit", isinstance(k, list) and k[0]["action"] == V and k[1]["uri"] == url, f"{k}")
k = native(env.from_string(LH["variables"]["knoepfe"]).render(now=lambda: T0, url=""))
fall("Laden & Halten trägt „Jetzt beenden“ mit der Zeit der Meldung", k == [{"action": H, "title": k[0]["title"]}], f"{k}")
ende = [x for x in finde(LH["actions"], "anlass", "{{ 'ende' if ok else 'fehler' }}")] + [x for x in finde(LH["actions"], "anlass", "fehler")]
fall("Meldungen zum Ende ohne Knöpfe", ende and all(x.get("knoepfe") == [] for x in ende), f"{len(ende)} Stellen")

# ---- Link in den Meldungen: ?aks= steht vor einem „#“ der Adresse (ab 1.30.0) ----
EN = "_en" if os.environ.get("KN") else ""
WB = yaml.load(open(os.path.join(HIER, f"../../blueprints/automation/akku_wochenbericht{EN}.yaml"), encoding="utf-8"), Loader=L)
for name, bp, a in (("Laden & Halten", LH, "hold"), ("Vollladen", VL, "full"), ("Wochenbericht", WB, "rev")):
    t = bp["variables"]["url"]
    got = {u: env.from_string(t).render(dashboard_url=u) for u in ("", "/akku/steuerung", "/akku/x?edit=1", "/akku/pv#steuerung", "/akku/pv?edit=1#steuerung")}
    want = {"": "", "/akku/steuerung": f"/akku/steuerung?aks={a}", "/akku/x?edit=1": f"/akku/x?edit=1&aks={a}",
            "/akku/pv#steuerung": f"/akku/pv?aks={a}#steuerung", "/akku/pv?edit=1#steuerung": f"/akku/pv?edit=1&aks={a}#steuerung"}
    fall(f"Link {name}: ?aks={a} vor „#“", got == want, f"{got}")

print(f"\n{sum(ERG)}/{len(ERG)} Prüfungen ok")
sys.exit(0 if all(ERG) else 1)
