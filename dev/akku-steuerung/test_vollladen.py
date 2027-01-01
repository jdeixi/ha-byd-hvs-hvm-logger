"""Ablauf-Test für blueprints/automation/fronius_akku_vollladen.yaml (ohne Home Assistant): Helfer „Akku zuletzt voll“.

Prüft, wann der Wächter einen leeren Helfer „zuletzt voll“ (genau 00:00:00 = noch nicht bekannt) auf „jetzt“ setzt.
Bis Paket 1.25.0 geschah das nur beim Start von Home Assistant: Wer die Automation anlegte und HA nicht neu startete,
bekam nie ein Vollladen (fällig verlangt einen bekannten Zeitpunkt), solange der Akku nicht von selbst voll wurde.

Die Auslöser „takt“ (alle 10 min), „pruefen“ (Auslöser-Vorlage der Prüfzeit, Standard 01:00) und „start“ werden
direkt zu den gewählten Zeiten ausgelöst; Akku-Steuerung und Akku sind nicht nachgebildet (der Ladestand bleibt, wo er
ist).

Aufruf (im Repository): python3 dev/akku-steuerung/test_vollladen.py [-v] [Suchwort]   (braucht jinja2 und pyyaml)
Englischer oder alter Blueprint: VL=<datei> python3 dev/akku-steuerung/test_vollladen.py
"""
import functools
import types
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HIER, "test_laden_halten.py"), encoding="utf-8") as f:
    kern, marke, _ = f.read().partition("\nclass Sim:")  # nur Vorlagen-Umgebung und Hilfen
assert marke, "test_laden_halten.py ist anders aufgebaut als erwartet"
__file__ = os.path.join(HIER, "test_laden_halten.py")
exec(compile(kern, __file__, "exec"))
env.filters["to_json"] = lambda v: json.dumps(v, separators=(",", ":"), ensure_ascii=False)  # ohne Leerzeichen, wie Home Assistant
env.filters["from_json"] = json.loads  # wie Home Assistant: ein Argument, wirft bei ungültigem JSON (B-035)
env.tests["match"] = lambda v, pat, ignorecase=False: re.match(pat, str(v), re.I if ignorecase else 0) is not None
env.filters["regex_search"] = lambda v, pat, ignorecase=False: re.search(pat, str(v), re.I if ignorecase else 0) is not None
env.from_string = functools.lru_cache(None)(env.from_string)

VL = yaml.load(open(os.environ.get("VL") or os.path.join(HIER, "../../blueprints/automation/fronius_akku_vollladen.yaml"),
                    encoding="utf-8"), Loader=L)
EIN = vorgaben(VL["blueprint"]["input"])
EIN["notify_actions"] = [{"action": "notify.handy", "data": {"title": "{{ title }}", "message": "{{ message }}", "anlass": "{{ anlass }}"}}]
BLUE = resolve({k: v for k, v in VL.items() if k != "blueprint"}, EIN)
LAST, STUFE, MODUS, MERKER = EIN["last_entity"], EIN["stage_entity"], EIN["mode_entity"], EIN["marker_entity"]
PRUEF = EIN["check_time"][:5]
SKIP, MEMO, WERTE = EIN["skip_entity"], EIN["memo_entity"], EIN["values_entity"]
TV = BLUE["trigger_variables"]
ANK = next(t for t in BLUE["triggers"] if t.get("id") == "ankuendigen")
PRF = next(t for t in BLUE["triggers"] if t.get("id") == "pruefen")

T0 = datetime(2026, 12, 6, 14, 3, tzinfo=timezone.utc)  # Automation angelegt um 14:03, kein Neustart
LEER = "2026-12-06 00:00:00"                              # neuer Helfer: heute 00:00:00 = „noch nicht bekannt“


def dt_text(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


class Abbruch(Exception):
    """Home Assistant bricht den ganzen Lauf ab (Wert außerhalb der Grenzen eines Zahlen-Helfers, auch mit continue_on_error)."""


class States:  # wie in Home Assistant: states('x.y') und states['x.y']
    def __init__(self, sim):
        self.sim = sim

    def __call__(self, e):
        return self.sim.st.get(e, "unknown")

    def __getitem__(self, e):
        return types.SimpleNamespace(state=self.sim.st[e], last_changed=self.sim.geaendert.get(e, T0 - timedelta(days=1))) if e in self.sim.st else None


class Sim:
    TEXT_MAX = 100  # so lang ist der Helfer „Akku Vollladen Merker“; zu langen Text verwirft Home Assistant

    def __init__(self, t0, last=LEER, stufe="Nur erinnern", soc=40, marker="off", modus="Automatik", memo="", skip=None):
        self.now = t0
        self.st, self.attrs, self.geaendert = {}, {}, {}
        self.notes, self.logs, self.writes, self.missing = [], [], [], []
        for e, v in {STUFE: stufe, EIN["days_entity"]: "14.0", MERKER: marker, EIN["memo_entity"]: memo, MODUS: modus,
                     EIN["target_entity"]: "80.0", EIN["power_entity"]: "2500.0", EIN["duration_entity"]: "2.0",
                     EIN["gentle_entity"]: "Aus", EIN["hold_entity"]: "off", EIN["values_entity"]: "",
                     EIN["soc_entity"]: str(soc), EIN["cell_max_entity"]: "3.32"}.items():
            self.st[e] = v
        self.klemmt = set()  # Helfer, die ihren Wert behalten, was auch geschrieben wird
        self.attrs[EIN["target_entity"]] = {"min": 10, "max": 100}
        self.attrs[EIN["power_entity"]] = {"min": 0, "max": 12800}
        self.attrs[EIN["duration_entity"]] = {"min": 0.5, "max": 12}
        if skip is not None:  # None: Helfer „aussetzen bis“ fehlt (wie vor 1.26.0)
            self.set_dt(SKIP, skip)
        if last is not None:  # None: Helfer fehlt
            self.st[LAST] = last
            if re.match(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d$", last):
                self.attrs[LAST] = {"timestamp": datetime.strptime(last, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp()}

    def set_dt(self, e, text):
        self.st[e] = text
        self.attrs[e] = {"timestamp": datetime.strptime(text, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp()}

    # ---- Vorlagen ----
    def g(self, trig):
        def heute(x):
            x = [int(i) for i in str(x).split(":")] + [0]
            return self.now.replace(hour=x[0], minute=x[1], second=x[2], microsecond=0)
        return dict(states=States(self), is_state=lambda e, v: self.st.get(e) == v,
                    state_attr=lambda e, a: self.attrs.get(e, {}).get(a), now=lambda: self.now, trigger=trig,
                    today_at=heute, as_timestamp=lambda d: d.timestamp(), timedelta=timedelta,
                    expand=lambda e: [types.SimpleNamespace(last_changed=self.geaendert.get(e, T0 - timedelta(days=1)))] if e in self.st else [])

    def ankuendigen_jetzt(self):  # Auslöser-Vorlage der Vorankündigung, wie HA sie jede Minute prüft
        return self.render(ANK["value_template"], {**self.g(None), **TV}) is True

    def pruefen_jetzt(self):  # Auslöser-Vorlage der Prüfzeit (Feineinstellung „u“ vor der Eingabe), wie HA sie prüft
        return self.render(PRF["value_template"], {**self.g(None), **TV}) is True

    def render(self, t, ctx):
        if isinstance(t, str) and ("{{" in t or "{%" in t):
            return native(env.from_string(t).render(**ctx))
        return t

    # ---- Ablauf (ein Lauf bis zum Ende; Werte übernimmt HA hier sofort) ----
    def run(self, tid, **mehr):
        ctx = self.g({"id": tid, "platform": tid, **mehr})
        for k, v in BLUE["variables"].items():
            ctx[k] = self.render(v, ctx)
        try:
            self.seq(BLUE["actions"], ctx)
        except (Stop, Abbruch):
            pass

    def cond(self, c, ctx):
        if c["condition"] == "template":
            return self.render(c["value_template"], ctx) is True
        if c["condition"] == "trigger":
            return ctx["trigger"]["id"] in (c["id"] if isinstance(c["id"], list) else [c["id"]])
        raise AssertionError("Bedingung " + c["condition"])

    def seq(self, seq, ctx):
        for step in seq:
            if "choose" in step:
                for opt in step["choose"]:
                    if all(self.cond(c, ctx) for c in opt["conditions"]):
                        self.seq(opt["sequence"], ctx)
                        break
                else:
                    self.seq(step.get("default") or [], ctx)
            elif "if" in step:
                if all(self.cond(c, ctx) for c in step["if"]):
                    self.seq(step["then"], ctx)
                else:
                    self.seq(step.get("else") or [], ctx)
            elif "variables" in step:
                for k, v in step["variables"].items():
                    ctx[k] = self.render(v, ctx)
            elif "wait_template" in step:
                ctx["wait"] = {"completed": self.warten(step, ctx)}
            elif "stop" in step:
                raise Stop()
            elif "action" in step:
                self.action(step, ctx)
            elif "repeat" in step:
                liste = self.render(step["repeat"]["for_each"], ctx)
                assert isinstance(liste, list), liste
                for x in liste:
                    self.seq(step["repeat"]["sequence"], {**ctx, "repeat": types.SimpleNamespace(item=x)})
            else:
                raise AssertionError("unbekannter Schritt " + str(step))

    def warten(self, step, ctx):  # hier ohne Zeit; „Ende“ (B-164) lässt sie laufen
        return self.render(step["wait_template"], ctx) is True

    def action(self, step, ctx):
        a = step["action"]
        data = {k: self.render(v, ctx) for k, v in (step.get("data") or {}).items()}
        ent = self.render((step.get("target") or {}).get("entity_id"), ctx)
        if ent is not None and ent not in self.st:  # HA: „Referenced entities … are missing“ – nichts geschrieben
            self.missing.append((self.now, a, ent))
            return
        if a == "input_datetime.set_datetime":
            ts = float(data["timestamp"])
            self.attrs[ent] = {"timestamp": ts}
            self.st[ent] = dt_text(ts)
            self.writes.append((self.now, ent))
        elif a == "input_select.select_option":
            self.st[ent] = data["option"]
        elif a == "input_number.set_value":
            v, a = float(data["value"]), self.attrs.get(ent, {})
            if not a.get("min", v) <= v <= a.get("max", v):
                raise Abbruch(f"{ent}: {v}")
            if ent not in self.klemmt and self.st[ent] != "unavailable":
                self.st[ent] = str(v)
        elif a == "input_text.set_value":
            text = data["value"] if isinstance(data["value"], str) else json.dumps(data["value"], separators=(",", ":"), ensure_ascii=False)
            if len(text) <= self.TEXT_MAX:
                self.st[ent] = text
            else:
                self.logs.append((self.now, f"HELFER ZU KURZ: {len(text)} Zeichen"))
        elif a in ("input_boolean.turn_on", "input_boolean.turn_off"):
            self.st[ent] = "on" if a.endswith("_on") else "off"
        elif a == "logbook.log":
            assert data.get("name") and data.get("message")
            self.logs.append((self.now, data["message"]))
        elif a.startswith("notify.") or a == "persistent_notification.create":
            self.notes.append((self.now, data.get("anlass"), " ".join(str(data.get("message")).split())))
        elif a == "homeassistant.save_persistent_states":  # B-251
            assert step.get("continue_on_error") is True and not step.get("target")
            self.platte = {e: v for e, v in self.st.items() if e.startswith("input_")}
        else:
            raise AssertionError("unbekannte Aktion " + a)

    # ---- Zeit: alle 10 min „takt“, zur Prüfzeit „pruefen“ ----
    def bis(self, ende):
        t = self.now.replace(second=0, microsecond=0)
        t += timedelta(minutes=10 - t.minute % 10)
        while t <= ende:
            self.now = t
            self.run("takt")
            if self.pruefen_jetzt():
                self.run("pruefen")
            if self.ankuendigen_jetzt():
                self.run("ankuendigen")
            t += timedelta(minutes=10)
        self.now = ende

    def last(self):
        return self.st.get(LAST)


ERG = []
WAHL = [a for a in sys.argv[1:] if not a.startswith("-")]


def fall(name, fn):
    if WAHL and not any(w.lower() in name.lower() for w in WAHL):
        return
    try:
        ok, msg, sim = fn()
    except Exception as e:  # Vorlagenfehler o. Ä.
        ok, msg, sim = False, f"{type(e).__name__}: {e}", None
    print(f"{'ok ' if ok else 'FEHLER'} {name}: {msg}")
    if sim is not None and (not ok or "-v" in sys.argv):
        print("   zuletzt voll:", sim.last(), " geschrieben:", [f"{t:%d.%m. %H:%M}" for t, e in sim.writes])
        print("   Meldungen:", [(f"{t:%d.%m. %H:%M}", a, m[:90]) for t, a, m in sim.notes])
        print("   Logbuch:", [(f"{t:%d.%m. %H:%M}", m[:90]) for t, m in sim.logs], " fehlende Ziele:", sim.missing[:3])
    ERG.append(bool(ok))


# 1) Leer, kein Neustart: der erste Takt (14:10) setzt „zuletzt voll“, der nächste ändert nichts mehr
def f1():
    s = Sim(T0)
    s.bis(T0 + timedelta(minutes=7))
    erst = s.last()
    s.bis(T0 + timedelta(hours=3))
    return (erst == "2026-12-06 14:10:00" and s.last() == erst and len(s.writes) == 1,
            f"nach dem ersten Takt {erst}, nach 3 h {s.last()}, {len(s.writes)}× geschrieben", s)


fall("leer, kein Neustart – nach dem Takt gesetzt", f1)


# 2) Der eigentliche Fehler: leer, kein Neustart, Akku wird nie von selbst voll → nach 14 Tagen erinnert bzw. lädt er
def f2(stufe):
    def f():
        s = Sim(T0, stufe=stufe)
        s.bis(T0 + timedelta(days=16))
        anlass = "erinnerung" if stufe == "Nur erinnern" else "start"
        n = [t for t, a, m in s.notes if a == anlass]
        soll = datetime(2026, 12, 21, 1, 0, tzinfo=timezone.utc)  # 14 Tage nach 06.12. 14:10 → erste Prüfzeit danach
        ok = bool(n) and n[0] == soll and (stufe == "Nur erinnern" or (s.st[MODUS] == "Laden aus Netz" and s.st[MERKER] == "on"))
        return ok, f"erste Meldung „{anlass}“ {n[0]:%d.%m. %H:%M}" if n else f"keine Meldung „{anlass}“ in 16 Tagen", s
    return f


fall("leer, kein Neustart – nach 14 Tagen erinnert (Nur erinnern)", f2("Nur erinnern"))
fall("leer, kein Neustart – nach 14 Tagen Vollladen (Aktiv)", f2("Aktiv"))


# 3) Leer, Neustart: wie bisher sofort gesetzt
def f3():
    s = Sim(T0)
    s.run("start")
    return s.last() == "2026-12-06 14:03:00", f"zuletzt voll {s.last()}", s


fall("leer, Neustart – sofort gesetzt", f3)


# 4) Schon gesetzt: weder Takt noch Neustart noch Prüfzeit ändern etwas (noch nicht fällig)
def f4():
    s = Sim(T0, last="2026-11-29 13:12:45")
    s.run("start")
    s.bis(T0 + timedelta(days=1))
    return (s.last() == "2026-11-29 13:12:45" and not s.writes and not s.notes,
            f"zuletzt voll {s.last()}, {len(s.writes)}× geschrieben, {len(s.notes)} Meldungen", s)


fall("schon gesetzt – unverändert", f4)


# 5) Helfer fehlt: der Takt schreibt nicht alle 10 min ins Leere
def f5():
    s = Sim(T0, last=None)
    s.bis(T0 + timedelta(days=1))
    return not s.missing and not s.writes, f"{len(s.missing)} Schreibversuche auf den fehlenden Helfer", s


fall("Helfer fehlt – Takt schreibt nicht", f5)


# 6) Helfer kurz nicht lesbar: der Takt überschreibt den echten Zeitpunkt danach nicht mit „jetzt“
def f6():
    s = Sim(T0, last="2026-11-29 13:12:45")
    alt = s.st.pop(LAST), s.attrs.pop(LAST)
    s.st[LAST] = "unavailable"
    s.bis(T0 + timedelta(minutes=30))
    s.st[LAST], s.attrs[LAST] = alt
    s.bis(T0 + timedelta(hours=2))
    return s.last() == "2026-11-29 13:12:45" and not s.writes, f"zuletzt voll {s.last()}, {len(s.writes)}× geschrieben", s


fall("Helfer kurz nicht lesbar – nicht überschrieben", f6)


# 7) Leer, aber ein Vollladen ist gerade zu Ende (Merker an, Akku-Modus wieder Automatik): erst aufräumen, dann zählen
def f7():
    memo = json.dumps({"z": 80, "p": 2500, "d": 2, "t": int(T0.timestamp()) - 3600, "ps": 1500, "ds": 10})
    s = Sim(T0, marker="on", memo=memo)
    s.bis(T0 + timedelta(minutes=7))
    nach1 = (s.st[MERKER], s.last(), [a for t, a, m in s.notes])
    s.bis(T0 + timedelta(minutes=17))
    ok = nach1 == ("off", LEER, ["ende"]) and s.last() == "2026-12-06 14:20:00"
    return ok, f"erster Takt: Merker {nach1[0]}, Meldungen {nach1[2]}, zuletzt voll {nach1[1]}; zweiter Takt: {s.last()}", s


fall("leer bei laufendem Aufräumen – erst Ende, dann gesetzt", f7)


# 8) Angelegt kurz vor Mitternacht: 00:00:00 liest sich wie „leer“ → 00:10 noch einmal gesetzt, dann bleibt es
def f8():
    t0 = datetime(2026, 12, 6, 23, 55, tzinfo=timezone.utc)
    s = Sim(t0)
    s.bis(t0 + timedelta(hours=2))
    zeiten = [f"{t:%H:%M}" for t, e in s.writes]
    return s.last() == "2026-12-07 00:10:00" and zeiten == ["00:00", "00:10"], f"geschrieben {zeiten}, zuletzt voll {s.last()}", s


fall("angelegt vor Mitternacht – ab 00:10 gezählt", f8)

# ---------- „Diese Nacht aussetzen“ (ab 1.38.0 „Nächste Ladung aussetzen“) und Vorankündigung (1.26.0) ----------
FAELLIG = "2026-11-22 13:00:00"  # 14 Tage vor 06.12. 13:00 → zur Prüfzeit 07.12. 01:00 fällig


def meld(s):
    return [(f"{t:%d.%m. %H:%M}", a) for t, a, m in s.notes]


# 9) Aktiv, fällig: Vorankündigung 22:00, Start 01:00 – je einmal
def f9():
    s = Sim(T0, last=FAELLIG, stufe="Aktiv")
    s.bis(T0 + timedelta(hours=12))
    ok = meld(s) == [("06.12. 22:00", "vorschau"), ("07.12. 01:00", "start")] and s.st[MODUS] == "Laden aus Netz"
    v = next((m for t, a, m in s.notes if a == "vorschau"), "")
    return ok and "01:00" in v and bool(re.search("Nächste Ladung aussetzen|Skip next charge", v)), f"Meldungen {meld(s)}; „{v[:80]}…“", s


fall("Vorankündigung 22:00, dann Start 01:00", f9)


# 10) Karte 22:30 „Diese Nacht aussetzen“ (jetzt + 24 h): 01:00 nur Logbuch, Merker unberührt; nächste Nacht Start
def f10():
    s = Sim(T0, last=FAELLIG, stufe="Aktiv")
    s.bis(datetime(2026, 12, 6, 22, 30, tzinfo=timezone.utc))
    s.set_dt(SKIP, "2026-12-07 22:30:00")
    memo0 = s.st[MEMO]
    s.bis(datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc))
    nacht1 = (s.st[MODUS], s.st[MEMO] == memo0, [m for t, m in s.logs])
    s.bis(datetime(2026, 12, 8, 2, 0, tzinfo=timezone.utc))
    ok = (nacht1[0] == "Automatik" and nacht1[1] and len(nacht1[2]) == 1 and re.search("ausgesetzt bis 07.12. 22:30|skipped until 07 Dec 22:30", nacht1[2][0])
          and meld(s) == [("06.12. 22:00", "vorschau"), ("07.12. 22:00", "vorschau"), ("08.12. 01:00", "start")]
          and s.st[MODUS] == "Laden aus Netz")
    return ok, f"1. Nacht: Modus {nacht1[0]}, Merker gleich {nacht1[1]}, Logbuch {nacht1[2]}; Meldungen {meld(s)}", s


fall("ausgesetzt – eine Nacht übersprungen, Merker unberührt", f10)


# 11) „aussetzen bis“ in der Vergangenheit (neuer Helfer: heute 00:00:00) zählt nicht
def f11():
    s = Sim(T0, last=FAELLIG, stufe="Aktiv", skip="2026-12-06 00:00:00")
    s.bis(T0 + timedelta(hours=12))
    return meld(s) == [("06.12. 22:00", "vorschau"), ("07.12. 01:00", "start")], f"Meldungen {meld(s)}", s


fall("aussetzen bis in der Vergangenheit – wie ohne", f11)


# 12) Nur erinnern + ausgesetzt: in dieser Nacht keine Erinnerung (nur Logbuch), in der nächsten schon; nie Vorankündigung
def f12():
    s = Sim(T0, last=FAELLIG, stufe="Nur erinnern", skip="2026-12-07 22:30:00")
    s.bis(datetime(2026, 12, 8, 2, 0, tzinfo=timezone.utc))
    ok = meld(s) == [("08.12. 01:00", "erinnerung")] and len(s.logs) == 1 and re.search("ausgesetzt|skipped", s.logs[0][1])
    return ok, f"Meldungen {meld(s)}, Logbuch {[m for t, m in s.logs]}", s


fall("Nur erinnern + ausgesetzt – eine Nacht ohne Erinnerung", f12)


# 13) Vorankündigung schweigt, wenn zur Prüfzeit nicht gestartet würde
def f13():
    aus = []
    faelle = {
        "noch nicht fällig": dict(last="2026-11-23 02:00:00"),
        "Abstand zum letzten Versuch": dict(memo=json.dumps({"t": int(T0.timestamp()) - 86400})),
        "ausgesetzt": dict(skip="2026-12-07 22:00:00"),
        "Akku-Modus": dict(modus="Entladen"),
        "läuft schon": dict(marker="on", modus="Laden aus Netz"),
    }
    for name, kw in faelle.items():
        s = Sim(T0, **{"last": FAELLIG, "stufe": "Aktiv", **kw})
        s.bis(datetime(2026, 12, 6, 23, 0, tzinfo=timezone.utc))
        if any(a == "vorschau" for t, a, m in s.notes):
            aus.append(name)
    # erst zwischen Vorankündigung und Prüfzeit fällig: trotzdem angekündigt
    s = Sim(T0, last="2026-11-23 00:30:00", stufe="Aktiv")
    s.bis(datetime(2026, 12, 7, 1, 5, tzinfo=timezone.utc))
    ok = not aus and meld(s) == [("06.12. 22:00", "vorschau"), ("07.12. 01:00", "start")]
    return ok, f"fälschlich angekündigt: {aus or 'nie'}; fällig um 00:30: {meld(s)}", s


fall("Vorankündigung nur, wenn wirklich gestartet würde", f13)


# 13b) B-194 (1.79.0): Um 22:00 läuft Laden & Halten (hält bzw. lädt) oder „Laden aus Netz“ von Hand, um 01:00 startet der Wächter: angekündigt, mit
#      Vorbehalt. Lädt es auf 100 % oder hält es dort, kommt keine Ankündigung. Ohne beides: kein Vorbehalt im Text
def f13b():
    def nacht(halten, modus, ziel="60.0", frei=(0, 40), soc=None):
        s = Sim(T0, last=FAELLIG, stufe="Aktiv", modus=modus)
        if soc is not None:
            s.st[EIN["soc_entity"]] = soc
        s.st[EIN["hold_entity"]], s.st[EIN["target_entity"]] = halten, ziel
        s.bis(datetime(2026, 12, 7, *frei, tzinfo=timezone.utc))
        s.st[EIN["hold_entity"]], s.st[MODUS] = "off", "Automatik"
        s.bis(datetime(2026, 12, 7, 1, 5, tzinfo=timezone.utc))
        return s, meld(s), next((m for t, a, m in s.notes if a == "vorschau"), "")
    beide = [("06.12. 22:00", "vorschau"), ("07.12. 01:00", "start")]
    a, b, c, d, n = nacht("on", "Automatik"), nacht("on", "Laden aus Netz"), nacht("off", "Laden aus Netz"), nacht("on", "Laden aus Netz", "100.0"), nacht("off", "Automatik")
    halt, hand = r"kWh, (sofern Laden & Halten bis dahin beendet ist|provided charge & hold has ended by then)\. ", r"kWh, (sofern „Laden aus Netz“ bis dahin|provided “?\"?Charge from grid)"
    v = nacht("on", "Automatik", "100.0", soc="100.0")  # hält bei 100 %, aber „zuletzt voll“ ist lange her (das BMS meldet nichts Neues)
    ok = (a[1] == b[1] == c[1] == n[1] == beide and d[1] == beide[1:] and "vorschau" not in [x for _, x in v[1]] and re.search(halt, a[2]) and re.search(halt, b[2]) and re.search(hand, c[2])
          and not re.search("sofern|provided", n[2]))
    return ok, f"hält {a[1]}, lädt auf 60 {len(b[1])}, von Hand {len(c[1])}, auf 100 {d[1]}; „{a[2][60:190]}…“", a[0]


fall("B-194 Vorankündigung auch bei Laden & Halten", f13b)


# 14) Auslöser-Vorlage: genau eine Minute am Tag, Feineinstellung der Prüfzeit gilt, über Mitternacht zurück, 0 = aus
def f14():
    def minuten(werte="", stunden=None):
        s = Sim(T0)
        s.st[WERTE] = werte
        alt = TV["t_announce"]
        if stunden is not None:
            TV["t_announce"] = stunden
        try:
            out = []
            for i in range(1440):
                s.now = datetime(2026, 12, 6, 0, 0, tzinfo=timezone.utc) + timedelta(minutes=i)
                if s.ankuendigen_jetzt():
                    out.append(f"{s.now:%H:%M}")
            return out
        finally:
            TV["t_announce"] = alt
    erg = {"Standard": minuten(), "Prüfzeit 02:30": minuten('{"u": "02:30"}'),
           "0,5 h vor 00:10": minuten('{"u": "00:10"}', 0.5), "aus": minuten(stunden=0)}
    soll = {"Standard": ["22:00"], "Prüfzeit 02:30": ["23:30"], "0,5 h vor 00:10": ["23:40"], "aus": []}
    return erg == soll, str(erg), None


fall("Vorankündigung – Auslöser-Vorlage", f14)


# 15) B-061 „Tagsüber“: Die Karte schreibt die Prüfzeit 10:30 in die Feineinstellungen (u). Vorankündigung 07:30,
#     Start 10:30, um 01:00 nichts; „Nächste Ladung aussetzen“ um 08:00 (jetzt + 24 h) überspringt genau 10:30
def f15():
    s = Sim(T0, last=FAELLIG, stufe="Aktiv")
    s.st[WERTE] = '{"u": "10:30"}'
    s.bis(datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc))
    tag1 = meld(s)
    v = next((m for t, a, m in s.notes if a == "vorschau"), "")
    ok1 = (tag1 == [("07.12. 07:30", "vorschau"), ("07.12. 10:30", "start")] and s.st[MODUS] == "Laden aus Netz"
           and "10:30" in v and bool(re.search("Nächste Ladung aussetzen|Skip next charge", v)) and not re.search("morgen|tomorrow", v))
    s2 = Sim(T0, last=FAELLIG, stufe="Aktiv")
    s2.st[WERTE] = '{"u": "10:30"}'
    s2.bis(datetime(2026, 12, 7, 8, 0, tzinfo=timezone.utc))
    s2.set_dt(SKIP, "2026-12-08 08:00:00")
    s2.bis(datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc))
    tag = (s2.st[MODUS], [m for t, m in s2.logs])
    s2.bis(datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc))
    ok2 = (tag[0] == "Automatik" and len(tag[1]) == 1 and re.search("ausgesetzt|skipped", tag[1][0])
           and meld(s2) == [("07.12. 07:30", "vorschau"), ("08.12. 07:30", "vorschau"), ("08.12. 10:30", "start")]
           and s2.st[MODUS] == "Laden aus Netz")
    return ok1 and ok2, f"Tag: {tag1}; „{v[-70:]}“; ausgesetzt: 07.12. {tag[0]}, Logbuch {tag[1]}, Meldungen {meld(s2)}", s2


fall("Tagsüber (Prüfzeit 10:30): Vorankündigung 07:30, Start 10:30, aussetzen", f15)


# ---------- B-164 (1.78.0): Ende bei 100 % des Wechselrichters, das BMS kommt später ----------
VOLLTEXT = r"^(Der Akku ist voll \(100(\.0)? %\)|The battery is full \(100(\.0)? %\))"
NICHTTEXT = r"^(Beendet ohne 100 % \(Ladestand|Ended without reaching 100 % \(state of charge) "
# B-229, nachgeholt: „offen“ = nicht bekannt, ob das BMS noch 100 % gemeldet hat; „war“ = war voll, ist es aber nicht mehr
OFFENTEXT = r"^(Beendet bei 98(\.0)? % .*nicht bekannt, ob das BMS|Ended at 98(\.0)? % .*not known whether the BMS)"
OHNETEXT = r"nicht lesbar|(could|can) not be read|cannot be read"  # B-233: Ladestand am Ende nicht lesbar
WARTEXT = r"^(Der Akku war voll\. |The battery was full\. )"
SOC, ZIEL, WATT, DAUER = EIN["soc_entity"], EIN["target_entity"], EIN["power_entity"], EIN["duration_entity"]
E0 = datetime(2026, 12, 7, 5, 37, 39, tzinfo=timezone.utc)  # so endete eine echte Ladung (Ortszeit): BMS 98 %, 19 s später 100 %


class Neustart(Exception):
    pass


class Ende(Sim):
    """Ein Vollladen des Wächters läuft; ab hier zählt jede Sekunde. verlauf: (Sekunde, Entität, Wert[, Benutzer]).

    Wie in HA: Auslöser, die während eines Laufs kommen, warten (mode: queued). „voll“ kommt nach 2 min über 99,5 %, „takt“ alle
    10 min, „modus“ bei jedem Wechsel des Akku-Modus. Die Akku-Steuerung selbst ist nur als Ereignis im Verlauf nachgebildet.
    """

    def __init__(self, soc, verlauf, t0=E0, versuch=datetime(2026, 12, 7, 1, 0, tzinfo=timezone.utc), **kw):
        memo = json.dumps({"z": 80.0, "p": 2500.0, "d": 2.0, "t": int(versuch.timestamp()), "ps": 1500.0, "ds": 10.0})
        super().__init__(t0, **{"last": FAELLIG, "stufe": "Aktiv", "soc": soc, "marker": "on", "modus": "Laden aus Netz", "memo": memo, **kw})
        self.st.update({ZIEL: "100.0", WATT: "1500.0", DAUER: "10.0"})
        self.start, self.verlauf = t0, sorted(verlauf, key=lambda x: x[0])
        self.schlange, self.laeuft, self.laengste, self.seit100, self.frei, self.frei_memo = [], False, 0, None, None, None

    def ausloesen(self, tid, **mehr):
        self.schlange.append((tid, mehr))
        self.laengste = max(self.laengste, len(self.schlange) + self.laeuft)
        while self.schlange and not self.laeuft:
            tid, mehr = self.schlange.pop(0)
            self.laeuft = True
            self.run(tid, **mehr)
            self.laeuft = False

    def setze(self, e, v, nutzer=None):
        alt, self.st[e] = self.st.get(e), v
        if v != alt:
            self.geaendert[e] = self.now
        if e == MODUS and v != alt and v not in ("unavailable", "unknown"):
            self.ausloesen("modus", from_state={"state": alt}, to_state={"state": v, "context": {"user_id": nutzer}})
        if e == MERKER and v == "off":
            self.frei, self.frei_memo = self.now, self.st[MEMO]  # ab hier ist aufgeräumt

    def action(self, step, ctx):
        e = (step.get("target") or {}).get("entity_id")
        alt = self.st.get(e)
        super().action(step, ctx)
        if e in (MODUS, MERKER) and self.st[e] != alt:
            neu, self.st[e] = self.st[e], alt
            self.setze(e, neu)

    def sekunde(self):
        self.now += timedelta(seconds=1)
        while self.verlauf and self.start + timedelta(seconds=self.verlauf[0][0]) <= self.now:
            _, e, v, *nutzer = self.verlauf.pop(0)
            if e == "neustart":
                raise Neustart()
            if e == "start":
                self.ausloesen("start")
            else:
                self.setze(e, v, *nutzer)
        x = self.st[SOC]
        self.seit100 = (self.seit100 or self.now) if x.replace(".", "").isdigit() and float(x) > EIN["full_soc"] else None
        if self.seit100 and (self.now - self.seit100).total_seconds() == 120:
            self.ausloesen("voll")
        if self.now.second == 0:
            for id_, ja in (("takt", self.now.minute % 10 == 0), ("pruefen", self.pruefen_jetzt()), ("ankuendigen", self.ankuendigen_jetzt())):
                if ja:
                    self.ausloesen(id_)

    def warten(self, step, ctx):
        h, m, s = (int(x) for x in step["timeout"].split(":"))
        ende = self.now + timedelta(hours=h, minutes=m, seconds=s)
        while self.render(step["wait_template"], ctx) is not True:
            if self.now >= ende:
                return False
            self.sekunde()
        return True

    def lauf(self, sek):  # bis so viele Sekunden nach dem Anfang
        while (self.now - self.start).total_seconds() < sek:
            try:
                self.sekunde()
            except Neustart:  # der Lauf und die Schlange sind weg, die Helfer bleiben
                self.schlange, self.laeuft, self.seit100 = [], False, None
        return self

    def enden(self):  # Meldungen „ende“: (Sekunden nach dem Anfang, „voll“/„nicht“, Text)
        return [((t - self.start).total_seconds(), "ohne" if re.search(OHNETEXT, m) else "voll" if re.search(VOLLTEXT, m) else "nicht" if re.search(NICHTTEXT, m) else "offen" if re.search(OFFENTEXT, m)
                 else "war" if re.search(WARTEXT, m) else "?", m)
                for t, a, m in self.notes if a == "ende"]

    def wie_vorher(self):  # Werte zurück, Merker aus, im Text-Merker nur noch der Versuch
        return (self.st[ZIEL], self.st[WATT], self.st[DAUER], self.st[MERKER]) == ("80.0", "2500.0", "2.0", "off") and list(json.loads(self.st[MEMO])) == ["t"]


def kurz(s):
    return [(round(t), a) for t, a, m in s.enden()]


AUTO = (1, MODUS, "Automatik")  # nach 1 s stellt die Akku-Steuerung auf „Automatik“ (kein Benutzer)


# 16) BMS kommt später: genau eine Meldung, sobald es 100 % zeigt; Ziel, Leistung, Dauer und Merker gleich, nicht erst dann
def f16():
    aus, ok = {}, True
    for d in (1, 6, 14, 19, 60, 120, 179, 180):
        s = Ende(98, [AUTO, (1 + d, SOC, "100")]).lauf(900)
        erst = datetime.fromtimestamp(s.writes[0][0].timestamp(), timezone.utc) if s.writes else None
        gut = (kurz(s) == [(1 + d, "voll")] and s.frei == E0 + timedelta(seconds=1) and s.wie_vorher()
               and erst == E0 + timedelta(seconds=1 + d) and s.laengste <= 3)
        ok, aus[d] = ok and gut, kurz(s) if gut else (kurz(s), s.frei, erst, s.laengste)
    return ok, f"Verzögerung → Meldung: {aus}", s


fall("B-164 BMS später bei 100 % – wartet, dann „voll“", f16)


# 17) Stufenweise 97 → 98 → 99 → 100 in 150 s: ebenso; ein kurzer Ausfall des Sensors beim Warten stört nicht
def f17():
    s = Ende(97, [AUTO, (50, SOC, "98"), (100, SOC, "99"), (110, SOC, "unavailable"), (150, SOC, "100")]).lauf(900)
    return kurz(s) == [(150, "voll")] and s.wie_vorher(), f"{kurz(s)}", s


fall("B-164 BMS steigt in Schritten, Sensor kurz weg – „voll“", f17)


# 18) BMS bleibt bei 98 bzw. 99 %: nach 3 min die alte Meldung mit dem Stand von dann; „zuletzt voll“ bleibt, neuer Versuch gesperrt
def f18():
    a = Ende(98, [AUTO]).lauf(900)
    b = Ende(98, [AUTO, (90, SOC, "99")]).lauf(900)
    stand = [re.search(r"(?:Ladestand|state of charge) (\S+) %", s.enden()[0][2]).group(1) for s in (a, b)]
    tage = re.search(r"in 3 (Tagen|days)", a.enden()[0][2]) is not None
    a.bis(datetime(2026, 12, 11, 0, 0, tzinfo=timezone.utc))
    starts = [f"{t:%d.%m. %H:%M}" for t, x, m in a.notes if x == "start"]
    ok = (kurz(a) == kurz(b) == [(181, "nicht")] and stand == ["98", "99"] and tage and a.last() == b.last() == FAELLIG
          and starts == ["10.12. 01:00"])
    return ok, f"{kurz(a)} {kurz(b)}, Stand {stand}, zuletzt voll {b.last()}, nächster Start {starts}", b


fall("B-164 nach 3 min noch 98/99 % – „ohne 100 %“, neuer Versuch nach 3 Tagen", f18)


# 19) BMS erst nach 200 s bei 100 %: Meldung wie bisher nach 3 min, „zuletzt voll“ setzt der Auslöser „voll“, keine zweite Meldung
def f19():
    s = Ende(98, [AUTO, (201, SOC, "100")]).lauf(900)
    return kurz(s) == [(181, "nicht")] and s.last() == dt_text((E0 + timedelta(seconds=321)).timestamp()), f"{kurz(s)}, zuletzt voll {s.last()}", s


fall("B-164 100 % erst nach mehr als 3 min – „zuletzt voll“ trotzdem", f19)


# 20) Kein Warten: Benutzer beendet, Ladestand fehlt weit (auch Höchstdauer), Sensor nicht lesbar, BMS schon voll
def f20():
    faelle = {
        "Benutzer bei 98": (Ende(98, [(1, MODUS, "Automatik", "u1")]), "nicht"),
        "Benutzer wählt Entladen bei 98": (Ende(98, [(1, MODUS, "Entladen", "u1")]), "nicht"),
        "Benutzer bei 60": (Ende(60, [(1, MODUS, "Automatik", "u1")]), "nicht"),
        "Steuerung bei 94": (Ende(94, [AUTO]), "nicht"),
        "Benutzer, Sensor nicht lesbar": (Ende("unavailable", [(1, MODUS, "Automatik", "u1")]), "ohne"),
        "BMS schon bei 100": (Ende(98, [(0, SOC, "100"), (1, MODUS, "Automatik")]), "voll"),
        "Benutzer, BMS schon bei 100": (Ende(98, [(0, SOC, "100"), (1, MODUS, "Automatik", "u1")]), "voll"),
    }
    falsch = {n: kurz(s) for n, (s, soll) in faelle.items() if kurz(s.lauf(400)) != [(1, soll)] or not s.wie_vorher()}
    # ab 95 % und bei der Höchstdauer bzw. einer anderen Automation: nur die Meldung kommt später
    s = Ende(95, [AUTO]).lauf(400)
    return not falsch and kurz(s) == [(181, "nicht")], f"falsch: {falsch or 'nichts'}; 95 %: {kurz(s)}", s


fall("B-164 kein Warten bei Abbruch durch Benutzer, unter 95 %, schon voll", f20)


# 21) Der Auslöser „voll“ kommt zuerst (BMS vor dem Wechselrichter) bzw. Zelle über der Abbruchspannung bei 97 %, danach 100 %
def f21():
    a = Ende(98, [(5, SOC, "100")]).lauf(900)
    b = Ende(97, [(21, SOC, "100")])
    b.st[EIN["cell_max_entity"]] = "3.712"
    b.ausloesen("grenze")
    b.lauf(900)
    ok = kurz(a) == [(125, "voll")] and a.wie_vorher() and kurz(b) == [(21, "voll")] and b.wie_vorher() and len(b.logs) == 1
    return ok, f"voll zuerst {kurz(a)}, Abbruch wegen Zelle {kurz(b)}", b


fall("B-164 „voll“ zuerst / Abbruch wegen der Zelle", f21)


# 22) Während des Wartens: Benutzer lädt neu (Ziel 90), dazu Takt – nichts davon wird angefasst, der Wächter beendet das neue Laden nicht
def f22():
    t0 = datetime(2026, 12, 7, 5, 39, 30, tzinfo=timezone.utc)  # 05:40 Takt fällt ins Warten
    s = Ende(98, [AUTO, (10, ZIEL, "90.0"), (11, MODUS, "Laden aus Netz", "u1"), (100, SOC, "100"), (300, MODUS, "Automatik")], t0=t0)
    s.lauf(290)
    mitte = (s.st[MODUS], s.st[ZIEL], s.st[MERKER])
    s.lauf(900)
    ok = kurz(s) == [(100, "voll")] and mitte == ("Laden aus Netz", "90.0", "off") and s.st[ZIEL] == "90.0" and s.laengste <= 4
    return ok, f"{kurz(s)}, nach 290 s {mitte}, längste Schlange {s.laengste}", s


fall("B-164 neues Laden und Takt während des Wartens", f22)


# 23) HA-Neustart im Warten (B-229): aufgeräumt ist schon, die Meldung kommt nach dem Start. Meist setzt „voll“ danach „zuletzt voll“, sonst der
#     nachgeholte Lauf. Neustart vor dem Ende: Beim Start räumt der Wächter auf und wartet ebenso, wenn der Ladestand schon lesbar ist
def f23():
    a = Ende(98, [AUTO, (10, "neustart", ""), (11, SOC, "unavailable"), (60, "start", ""), (75, SOC, "100")]).lauf(900)
    ok = kurz(a) == [(75, "voll")] and a.wie_vorher() and a.last() == dt_text((E0 + timedelta(seconds=195)).timestamp())
    b = Ende(98, [(60, "start", ""), (70, SOC, "100")], modus="Automatik").lauf(900)
    return ok and kurz(b) == [(70, "voll")] and b.wie_vorher(), f"im Warten {kurz(a)}, zuletzt voll {a.last()}; beim Start {kurz(b)}", a


fall("B-164/B-229 Neustart von Home Assistant", f23)


def merker(s):
    return json.loads(s.st[MEMO])


# 23b) B-229: BMS wird nicht voll – die nachgeholte Meldung nennt Ladestand und Zelle vom Ende, auch wenn der Sensor noch fehlt; genau eine,
#      auch nach einem zweiten Neustart; die Sperrzeit gilt weiter
def f23b():
    zelle = EIN["cell_max_entity"]
    aus = []
    for mehr in ([], [(100, "neustart", ""), (150, "start", "")]):
        s = Ende(98, [(0, zelle, "3.512"), AUTO, (5, zelle, "3.41"), (10, "neustart", ""), (11, SOC, "unavailable"), (60, "start", ""), (90, SOC, "98")] + mehr)
        s.lauf(5)
        w = merker(s)
        s.lauf(1500)
        m = [x[2] for x in s.enden()]
        ende = 141 if mehr else 60  # 05:40:00: Der Takt kommt dem zweiten Start zuvor
        aus.append((kurz(s) == [(ende + 180, "offen")] and "98 %" in m[0] and "3.512 V)" in m[0] and s.wie_vorher()
                    and w.get("w") == int((E0 + timedelta(seconds=1)).timestamp()) and s.last() == FAELLIG, kurz(s), m[:1]))
    return all(x[0] for x in aus), f"{[x[1] for x in aus]} „{aus[0][2][0][:70]}…“", s


fall("B-229 Neustart, BMS nicht voll: Meldung mit den Werten vom Ende, genau eine", f23b)


# 23c) B-229: Automationen nur neu geladen (kein Startereignis) – der nächste Takt holt nach. BMS inzwischen voll bzw. schon wieder darunter
def f23c():
    a = Ende(98, [AUTO, (10, "neustart", ""), (100, SOC, "100")]).lauf(200)              # 05:40:00 Takt = nach 141 s, vor den 2 min von „voll“
    b = Ende(98, [AUTO, (10, "neustart", "")]).lauf(900)                                  # bleibt bei 98: Takt, dann 3 min warten
    t0 = datetime(2026, 12, 7, 5, 31, 0, tzinfo=timezone.utc)                             # Takt erst nach 9 min: „voll“ war schon, Anzeige wieder 99
    c = Ende(98, [AUTO, (10, "neustart", ""), (19, SOC, "100"), (300, SOC, "99")], t0=t0).lauf(1500)
    ok = kurz(a) == [(141, "voll")] and a.last() == dt_text((E0 + timedelta(seconds=141)).timestamp()) and a.wie_vorher()
    ok2 = kurz(b) == [(321, "offen")] and b.wie_vorher() and b.last() == FAELLIG
    ok3 = kurz(c) == [(540, "war")] and c.wie_vorher() and not re.search(r"99|98", c.enden()[0][2])
    return bool(ok and ok2 and ok3), f"voll {kurz(a)}, bleibt 98 {kurz(b)}, erst später {kurz(c)}", c


fall("B-229 Automationen neu geladen – der nächste Takt holt nach", f23c)


# 23d) B-229: HA lange aus. Nach 5 h sofort melden (kein Warten mehr), nach 13 h nur noch aufräumen; ein Neustart ohne offene Meldung meldet nichts
def f23d():
    def rest(stunden, soc="60"):
        s = Ende(soc, [(1, "start", "")], marker="off", modus="Automatik")
        s.st.update({ZIEL: "80.0", WATT: "2500.0", DAUER: "2.0",
                     MEMO: json.dumps({"t": int(E0.timestamp()) - 20000 - stunden * 3600, "w": int(E0.timestamp()) - stunden * 3600, "s": 98.0, "c": "3.51"})})
        return s.lauf(1200)
    a, b, c = rest(5), rest(13), rest(5)
    d = Ende("60", [(1, "start", "")], marker="off", modus="Automatik", memo=None)
    d.st.update({ZIEL: "80.0", WATT: "2500.0", DAUER: "2.0", MEMO: json.dumps({"t": int(E0.timestamp()) - 20000})})
    d.lauf(1200)
    ok = kurz(a) == [(1, "offen")] and a.wie_vorher() and kurz(b) == [] and b.wie_vorher() and kurz(d) == []
    # Benutzer lädt inzwischen selbst mit anderem Ziel: Meldung ja, sonst nichts anfassen
    e = Ende("60", [(1, "start", "")], marker="off", modus="Laden aus Netz")
    e.st.update({ZIEL: "90.0", WATT: "3000.0", DAUER: "4.0", MEMO: json.dumps({"t": int(E0.timestamp()) - 20000, "w": int(E0.timestamp()) - 4000, "s": 98.0, "c": "3.51"})})
    e.lauf(1200)
    ok2 = kurz(e) == [(1, "offen")] and (e.st[MODUS], e.st[ZIEL], e.st[WATT], e.st[DAUER]) == ("Laden aus Netz", "90.0", "3000.0", "4.0")
    return ok and ok2, f"nach 5 h {kurz(a)}, nach 13 h {kurz(b)}, ohne offene Meldung {kurz(d)}, neues Laden {kurz(e)}", a


fall("B-229 Home Assistant lange aus / neues Laden inzwischen", f23d)


# 23f) B-229: Solange der Ladestand nach dem Start nicht lesbar ist, wird nicht geurteilt. HA 16 min bzw. 6 h aus, der Sensor kommt später mit 100 % –
#      der nächste Takt meldet „voll“; kurzer Neustart und der Sensor kommt erst nach 4 min; bleibt er weg: keine Meldung, nach 12 h aufgeräumt
def f23f():
    def aus(sek_aus, sensor_nach, wert, bis=1500):
        s = Ende("unavailable", [(1, "start", "")] + ([(1 + sensor_nach, SOC, wert)] if wert else []), marker="off", modus="Automatik")
        s.st.update({ZIEL: "80.0", WATT: "2500.0", DAUER: "2.0",
                     MEMO: json.dumps({"t": int(E0.timestamp()) - 16000 - sek_aus, "w": int(E0.timestamp()) - sek_aus, "s": 98.0, "c": "3.512 V"})})
        return s.lauf(bis)
    a, b, c, d = aus(960, 15, "100"), aus(6 * 3600, 20, "100"), aus(60, 240, "100"), aus(960, 200, "97")
    e = aus(43200 - 900, 0, None, 3000)
    f = Ende(98, [AUTO, (10, SOC, "unavailable")]).lauf(900)  # ohne Neustart: wie bisher nach 3 min, aber mit dem Stand vom Ende
    ok = (kurz(a) == kurz(b) == [(141, "voll")] and kurz(c) == [(241, "voll")] and kurz(d) == [(741, "offen")] and kurz(e) == []
          and all(s.wie_vorher() for s in (a, b, c, d, e, f)) and kurz(f) == [(181, "nicht")] and "98" in f.enden()[0][2])
    return ok, f"16 min aus {kurz(a)}, 6 h {kurz(b)}, Sensor nach 4 min {kurz(c)}, danach 97 % {kurz(d)}, bleibt weg {kurz(e)}, ohne Neustart {kurz(f)}", c


fall("B-229 Ladestand nach dem Start noch nicht lesbar – erst dann urteilen", f23f)


# 23g) B-233 (1.79.0): Neustart noch während des Ladens, die Akku-Steuerung endet gleich danach, und der Ladestand des BMS fehlt noch: warten, nie
#      „Ladestand unavailable“ melden. Er kommt nach 30 s (voll / 98 %), nach 8 min (voll / 97 %: der Takt um 05:50 meldet), nach 25 min, gar nicht;
#      Automationen neu geladen
def f23g():
    def lauf(*verlauf, bis=3000, t0=E0, zelle="unavailable"):
        s = Ende("unavailable", [AUTO, *verlauf], t0=t0)
        s.st[EIN["cell_max_entity"]] = zelle
        s.geaendert[SOC] = t0
        return s.lauf(bis)
    a, b = lauf((31, SOC, "100")), lauf((31, SOC, "98"))
    c, d = lauf((481, SOC, "100")), lauf((481, SOC, "97"))
    e, f = lauf((1500, SOC, "97")), lauf(bis=5000)
    g = lauf((10, "neustart", ""), (60, "start", ""), (90, SOC, "100"))
    h = lauf(zelle="3.612")
    ist = dict(voll30=kurz(a), nicht30=kurz(b), voll480=kurz(c), nicht480=kurz(d), spaet=kurz(e), nie=kurz(f), neustart=kurz(g), zelle=kurz(h))
    soll = dict(voll30=[(31, "voll")], nicht30=[(181, "nicht")], voll480=[(741, "voll")], nicht480=[(921, "ohne")], spaet=[(1941, "ohne")], nie=[(1941, "ohne")],
                neustart=[(90, "voll")], zelle=[(1941, "ohne")])
    alle = (a, b, c, d, e, f, g, h)
    texte = " ".join(x[2] for s in alle for x in s.enden())
    sperre = all(re.search(r"in 3 (Tagen|days)", s.enden()[0][2]) for s in (b, d, e, f)) if ist == soll else False
    ok = (ist == soll and sperre and all(sorted(json.loads(s.frei_memo)) == (["c", "t", "w"] if s is h else ["t", "w"]) for s in alle) and all(s.wie_vorher() for s in alle)
          and not re.search("unavailable|unknown|None|–\\)|  ", texte) and "97 %" in d.enden()[0][2] and "97 %" in e.enden()[0][2])
    return ok, f"{ist}; „{f.enden()[0][2][:110] if f.enden() else ''}…“", d


fall("B-233 Ladestand am Ende nicht lesbar: warten statt „Ladestand unavailable“", f23g)


# 23h) B-233: Home Assistant danach 40 min aus. Beim Start ist der Sensor noch nicht da: nicht gleich „nicht lesbar“ melden, erst wenn er 10 min fehlt
def f23h():
    def rest(*verlauf, alter=2400, bis=2400):
        s = Ende("unavailable", [(1, "start", ""), *verlauf], marker="off", modus="Automatik")
        s.geaendert[SOC] = E0
        s.st.update({ZIEL: "80.0", WATT: "2500.0", DAUER: "2.0", MEMO: json.dumps({"t": int(E0.timestamp()) - 20000 - alter, "w": int(E0.timestamp()) - alter, "c": "–"}, ensure_ascii=False)})  # so schrieb es 1.79.3
        return s.lauf(bis)
    a, b, c, d = rest((40, SOC, "100")), rest((40, SOC, "96")), rest(), rest(alter=13 * 3600)
    ok = kurz(a) == [(141, "voll")] and kurz(b) == [(141, "ohne")] and "96 %" in b.enden()[0][2] and kurz(c) == [(741, "ohne")] and kurz(d) == []
    return ok and all(s.wie_vorher() for s in (a, b, c, d)), f"dann 100 % {kurz(a)}, 96 % {kurz(b)}, bleibt weg {kurz(c)}, 13 h aus {kurz(d)}", b


fall("B-233 Home Assistant danach 40 min aus", f23h)


# 23e) B-229: offene Meldung und zur Prüfzeit neu gestartet (Sperrzeit 0 geht nicht, also „voll“ alt und fällig): Start überschreibt „w“ nicht mit altem Rest
def f23e():
    s = Ende("60", [], marker="off", modus="Automatik", t0=datetime(2026, 12, 7, 0, 59, 30, tzinfo=timezone.utc))
    s.st.update({ZIEL: "80.0", WATT: "2500.0", DAUER: "2.0",
                 MEMO: json.dumps({"t": int(E0.timestamp()) - 6 * 86400, "w": int(E0.timestamp()) - 5 * 86400, "s": 98.0, "c": "3.51"})})
    s.lauf(120)
    ok = s.st[MODUS] == "Laden aus Netz" and s.st[MERKER] == "on" and "w" not in merker(s) and [a for t, a, m in s.notes] == ["start"]
    return ok, f"Modus {s.st[MODUS]}, Merker {sorted(merker(s))}, Meldungen {[a for t, a, m in s.notes]}", s


fall("B-229 neuer Start räumt eine alte offene Meldung weg", f23e)


# 24) Ganze Kette, Nachts und Tagsüber, „alle 1 Tag“: Start zur Prüfzeit, Ende 19 s vor dem BMS, am nächsten Tag zur selben Zeit wieder
def f24():
    aus, ok = {}, True
    for werte, uhr in (("", "01:00"), ('{"u": "10:30"}', "10:30")):
        h, m = int(uhr[:2]), int(uhr[3:])
        p = datetime(2026, 12, 7, h, m, tzinfo=timezone.utc)
        s = Ende(40, [(0, SOC, "40"), (5000, SOC, "98"), (5100, MODUS, "Automatik"), (5119, SOC, "100"), (5400, SOC, "99")],
                 t0=p - timedelta(minutes=1), marker="off", modus="Automatik", memo="")
        s.st.update({ZIEL: "80.0", WATT: "2500.0", DAUER: "2.0", WERTE: werte, EIN["days_entity"]: "1.0"})
        s.lauf(90000)
        m_ = [(f"{t:%d.%m. %H:%M:%S}", a) for t, a, x in s.notes if a in ("start", "ende")]
        ende = p - timedelta(minutes=1) + timedelta(seconds=5119)
        gut = m_ == [(f"07.12. {uhr}:00", "start"), (f"{ende:%d.%m. %H:%M:%S}", "ende"), (f"08.12. {uhr}:00", "start")] and kurz(s) == [(5119, "voll")]
        ok, aus[uhr] = ok and gut, m_
    return ok, f"{aus}", s


fall("B-164 ganze Kette nachts und tagsüber, alle 1 Tag", f24)


# 24b) Die Prüfzeit fällt ins Warten (in der Karte gerade auf 05:39 gestellt): kein zweites Vollladen – weder nach „voll“ noch nach „ohne 100 %“
def f24b():
    aus = []
    for voll in (True, False):
        s = Ende(98, [AUTO] + ([(100, SOC, "100")] if voll else []))
        s.st[WERTE] = '{"u": "05:39"}'
        s.lauf(900)
        aus.append((kurz(s), s.st[MODUS], s.st[MERKER], [a for t, a, m in s.notes if a == "start"], len(s.logs)))
    ok = aus == [([(100, "voll")], "Automatik", "off", [], 0), ([(181, "nicht")], "Automatik", "off", [], 1)]
    return ok, f"{aus}", s


fall("B-164 Prüfzeit während des Wartens – kein zweiter Start", f24b)


# 25) „Voll ab“ auf 95 % gestellt: gewartet wird ab 90 %
def f25():
    alt = EIN["full_soc"], BLUE["variables"]["full_soc"]
    try:
        EIN["full_soc"] = BLUE["variables"]["full_soc"] = 95
        a, b = Ende(90, [AUTO, (31, SOC, "96")]).lauf(400), Ende(89, [AUTO]).lauf(400)
    finally:
        EIN["full_soc"], BLUE["variables"]["full_soc"] = alt
    return [t for t, x, m in a.enden()] == [31] and "96 %" in a.enden()[0][2] and kurz(b) == [(1, "nicht")], f"{a.enden()[0][2][:40]}…, 89 %: {kurz(b)}", b


fall("B-164 „Voll ab“ 95 %", f25)


# 26) Abbruch wegen der Zelle, das BMS wird nicht voll: Die Meldung nennt die Zellspannung vom Abbruch, nicht die 3 min danach
def f26():
    zelle = EIN["cell_max_entity"]
    b = Ende(97, [(20, zelle, "3.62"), (60, zelle, "3.48"), (120, zelle, "3.41")])
    b.st[zelle] = "3.712"
    b.ausloesen("grenze")
    b.lauf(900)
    m = b.enden()[0][2]
    return kurz(b) == [(180, "nicht")] and "3.712 V)" in m and "97 %" in m, f"{kurz(b)} „{m[:80]}…“", b


fall("B-164 Abbruch wegen der Zelle, nicht voll: Zellspannung vom Abbruch", f26)

# 27) 100 % waren schon gemeldet und eingetragen, am Ende ist der Ladestand nicht lesbar: „voll“ ohne leere Klammer (Fund von 2.0, 1.79.0)
def f27():
    s = Ende("unavailable", [AUTO], last=dt_text((E0 - timedelta(seconds=60)).timestamp())).lauf(900)
    m = s.enden()
    return len(m) == 1 and re.match(r"(Der Akku ist voll|The battery is full)\. ", m[0][2]) is not None, f"„{m[0][2][:60] if m else '–'}…“", s


fall("schon voll, Ladestand am Ende nicht lesbar: „voll“ ohne leere Klammer", f27)


# 28) B-251 (1.79.0): Home Assistant stürzt nach der Ende-Meldung ab, in den Helfern steht danach der gesicherte Stand: keine zweite Meldung
def f28():
    s = Ende(97.0, [AUTO]).lauf(400)
    vorher = len(s.enden())
    s.st.update({**s.platte, "input_boolean.akku_halten_sperre_eingriff": "off"})
    s.now += timedelta(seconds=60)
    s.ausloesen("start")
    s.lauf(1300)
    return (vorher, len(s.enden())) == (1, 1) and s.st[MARKER] == "off" and s.st[MODUS] == "Automatik" and s.st[ZIEL] == "80.0", f"Meldungen vor dem Absturz {vorher}, insgesamt {len(s.enden())}", s


fall("B-251 Absturz nach der Ende-Meldung: keine zweite", f28)


# 29) Wie 28, aber der Ladestand fehlt nach dem Ladeende 40 min lang, die Meldung kommt nachgeholt
def f29():
    s = Ende("unavailable", [AUTO, (2400, SOC, "97.0")]).lauf(3900)
    vorher = len(s.enden())
    s.st.update({**s.platte, "input_boolean.akku_halten_sperre_eingriff": "off"})
    s.now += timedelta(seconds=60)
    s.ausloesen("start")
    s.lauf(6400)
    return (vorher, len(s.enden())) == (1, 1) and s.st[MARKER] == "off", f"Meldungen vor dem Absturz {vorher}, insgesamt {len(s.enden())}", s


fall("B-251 Absturz nach der nachgeholten Ende-Meldung: keine zweite", f29)


# ---------- 1.79.4: B-246 (Start misslingt), B-264 (Zurückstellen misslingt, Zelle schon vorher hoch) ----------
P, D, ZELLE, HALTEN = EIN["power_entity"], EIN["duration_entity"], EIN["cell_max_entity"], EIN["hold_entity"]
NICHT, WIEDER, OFFEN = r"nichts gestartet|nothing started", r"sind wieder wie vorher|are back to what they were", r"Noch nicht zurückgestellt|Not restored yet"


def start(**mehr):  # fällig, Prüfzeit; der Akku lädt danach oder nicht
    s = Sim(T0, last=dt_text((T0 - timedelta(days=20)).timestamp()), stufe="Aktiv", **mehr)
    return s


def drei(s):
    return tuple(float(s.st[e]) if s.st[e] != "unavailable" else None for e in (EIN["target_entity"], P, D))


def f30(tu, art):
    def fn():
        s = start()
        tu(s)
        s.run("pruefen")
        m = s.notes[-1][2] if s.notes else "–"
        mem = json.loads(s.st[MEMO] or "{}")
        return drei(s) == (80, 2500, 2) and s.st[MERKER] == "off" and s.st[MODUS] == "Automatik" and re.search(NICHT, m) is not None \
            and re.search(WIEDER, m) is not None and set(mem) == {"t"}, f"{art}: {drei(s)}, „{m[:200]}“, Merker {mem}", s
    return fn


def ziel95(s):
    s.attrs[EIN["target_entity"]]["max"] = 95


fall("B-246 Ziel-Helfer geht nur bis 95 %: Meldung, Werte wie vorher", f30(ziel95, "max 95"))
fall("B-246 Leistung lässt sich nicht einstellen: Ziel und Höchstdauer zurück", f30(lambda s: s.klemmt.add(P), "Leistung klemmt"))
fall("B-246 Höchstdauer lässt sich nicht einstellen: Ziel und Leistung zurück", f30(lambda s: s.klemmt.add(D), "Dauer klemmt"))


# 31) Home Assistant startet mitten im Einstellen neu: Der Merker steht, der Eingriff noch nicht. Der nächste Start stellt zurück
def f31():
    s = start()
    def halb(step, ctx):  # das erste Warten gilt nur der Lesbarkeit
        if "p_soll" in step["wait_template"]:
            raise Stop()
        return Sim.warten(s, step, ctx)
    s.warten = halb
    s.run("pruefen")
    mitten, s.warten = (drei(s), s.st[MERKER]), types.MethodType(Sim.warten, s)
    s.now += timedelta(minutes=2)
    s.st[HALTEN] = "on"
    s.run("takt")
    halten, s.st[HALTEN] = drei(s), "off"
    s.run("start")
    n = len(s.logs)
    s.now += timedelta(minutes=10)
    s.run("takt")
    return mitten == ((100, 1500, 10), "off") and halten == (100, 1500, 10) and drei(s) == (80, 2500, 2) and set(json.loads(s.st[MEMO])) == {"t"} and n == len(s.logs) == 1, \
        f"mitten {mitten}, bei Laden & Halten {halten}, danach {drei(s)}, Logbuch {[m for _, m in s.logs]}", s


fall("B-246 Neustart mitten im Einstellen: danach zurückgestellt, nicht bei Laden & Halten", f31)


def laedt(**mehr):  # läuft schon: über den echten Start, damit der Merker stimmt
    s = start(**mehr)
    s.run("pruefen")
    assert drei(s)[0] == 100 and s.st[MERKER] == "on" and s.st[MODUS] == "Laden aus Netz", drei(s)
    s.notes.clear()
    s.now += timedelta(hours=1)
    return s


def beende(s):
    s.st[MODUS] = "Automatik"
    s.run("modus", to_state=types.SimpleNamespace(context=types.SimpleNamespace(user_id=None)))
    return s.notes[-1][2] if s.notes else "–"


# 32) Leistungs-Helfer geht inzwischen nur bis 2000 W: Statt abzubrechen, stellt der Wächter auf 2000 W
def f32():
    s = laedt()
    s.attrs[P] = {"min": 0, "max": 2000}
    m = beende(s)
    return drei(s) == (80, 2000, 2) and s.st[MERKER] == "off" and set(json.loads(s.st[MEMO])) == {"t"}, f"{drei(s)}, „{m[-90:]}“", s


fall("B-264 alter Wert außerhalb der Grenzen: begrenzt statt abgebrochen", f32)


# 33) Ziel am Ende nicht lesbar: ehrliche Meldung, der Takt holt es nach; bleibt es dabei, nach 12 Stunden aufgeben
def f33():
    s, x = laedt(), None
    s.st[EIN["target_entity"]] = "unavailable"
    m = beende(s)
    mem = json.loads(s.st[MEMO])
    lang = len(s.st[MEMO])
    s.now += timedelta(minutes=10)
    s.run("takt")
    s.st[EIN["target_entity"]] = "100.0"
    s.now += timedelta(minutes=10)
    s.run("takt")
    gut = re.search(OFFEN + r"", m) is not None and re.search(WIEDER, m) is None and "z" in mem and drei(s) == (80, 2500, 2) and set(json.loads(s.st[MEMO])) == {"t"}
    x = laedt()
    x.st[EIN["target_entity"]] = "unavailable"
    beende(x)
    x.bis(x.now + timedelta(hours=13))
    x.st[EIN["target_entity"]] = "100.0"
    x.bis(x.now + timedelta(minutes=30))
    auf = [m for _, m in x.logs if re.match("Achtung: nicht zurück|Warning: not restored", m)]
    return gut and lang <= 100 and len(auf) == 1 and drei(x)[0] == 100 and set(json.loads(x.st[MEMO])) == {"t"}, f"„{m[-150:]}“, {drei(s)}, Merker {lang} Zeichen; nach 12 h: {auf}", s


fall("B-264 Ziel am Ende nicht lesbar: sagt es, holt es nach, gibt nach 12 h auf", f33)


# 34) Inzwischen von Hand verstellt: bleibt; ein Merker von 1.79.3 (ohne „r“) wird ohne Eingriff nicht angefasst
def f34():
    s = laedt()
    s.st[P], s.st[EIN["target_entity"]] = "3000.0", "90.0"
    m = beende(s)
    a = Sim(T0, stufe="Aktiv", last=dt_text((T0 - timedelta(days=1)).timestamp()), memo='{"z":80.0,"p":2500.0,"d":2.0,"t":1,"ps":1500.0,"ds":10.0}')
    a.st[EIN["target_entity"]] = "100.0"
    a.run("takt")
    a.run("start")
    return drei(s) == (90, 3000, 2) and re.search(WIEDER, m) is not None and drei(a) == (100, 2500, 2) and '"z"' in a.st[MEMO], f"{drei(s)}; alter Merker: {drei(a)}", s


fall("B-264 von Hand Verstelltes und alte Merker bleiben", f34)


# 35) Zelle schon vor dem Laden über der Schwelle: eine Minute nach dem Beginn und bei jedem Takt nachsehen
def f35():
    erg = {}
    for name, volt, sanft, hand, tid in [("Endleistung", "3.5", "Aus", None, "begonnen"), ("Takt", "3.5", "Aus", None, "takt"), ("darunter", "3.4", "Aus", None, "begonnen"),
                                        ("sanft", "3.5", "Aktiv", None, "begonnen"), ("von Hand", "3.5", "Aus", "2000.0", "takt"), ("Abbruch", "3.75", "Aktiv", None, "begonnen")]:
        s = laedt()
        s.st[ZELLE], s.st[EIN["gentle_entity"]] = volt, sanft
        if hand:
            s.st[P] = hand
        s.run(tid)
        s.run("takt")
        erg[name] = (float(s.st[P]), s.st[MODUS] == "Automatik", len(s.logs))
    soll = {"Endleistung": (500, False, 1), "Takt": (500, False, 1), "darunter": (1500, False, 0), "sanft": (1500, False, 0), "von Hand": (2000, False, 0), "Abbruch": (2500, True, 1)}
    return {k: v[1:] if k == "Abbruch" else v for k, v in erg.items()} == {k: v[1:] if k == "Abbruch" else v for k, v in soll.items()}, str(erg), s


fall("B-264 Zelle schon vorher zu hoch: Endleistung bzw. Abbruch", f35)


# 36) Mindestwert des Leistungs-Helfers über der Endleistung: nicht alle 10 Minuten dieselbe Zeile
def f36():
    s = start()
    s.attrs[P] = {"min": 1500, "max": 12800}
    s.run("pruefen")
    s.st[ZELLE] = "3.5"
    for _ in range(3):
        s.now += timedelta(minutes=10)
        s.run("takt")
    return s.logs == [] and drei(s)[1] == 1500, f"{drei(s)}, Logbuch {s.logs}", s


fall("B-264 Endleistung unter dem Mindestwert des Helfers: keine Wiederholung", f36)


# 37) Merker beschädigt: Der Lauf bricht nicht ab, der Zellschutz bleibt, das Ende sagt, was zu prüfen ist, und behauptet nicht „voll“
def f37():
    s = laedt()
    s.st[MEMO] = '{"z": 80.0, "p"'
    s.st[ZELLE] = "3.75"
    s.run("grenze")
    zu = s.st[MODUS]
    s.run("modus", to_state=types.SimpleNamespace(context=types.SimpleNamespace(user_id=None)))
    m = s.notes[-1][2] if s.notes else "–"
    return zu == "Automatik" and s.st[MERKER] == "off" and re.search("nicht bekannt|not known", m) is not None and re.search("ist voll|war voll|is full|was full", m) is None \
        and re.search(WIEDER, m) is None, f"„{m}“", s


fall("B-264 Merker beschädigt: beendet trotzdem, ohne falsche Aussagen", f37)


# 38) Zelle am Ende nicht lesbar: Der Merker für die nachgeholte Meldung muss das Muster bestehen (kein „–“ darin)
def f38():
    s = Ende("unavailable", [(0.5, ZELLE, "unavailable"), AUTO]).lauf(200)
    mem = s.st[MEMO]
    return "–" not in mem and '"w"' in mem and '"c"' not in mem, f"Merker {mem}", s


fall("B-264 Zelle am Ende nicht lesbar: Merker bleibt lesbar", f38)


# ---- Funde aus der Gegenprüfung vom 29.12. (vor der Veröffentlichung von 1.79.4) ----
def hoch(s, tid="takt"):  # höchste Zelle hoch, der Wächter senkt
    s.st[ZELLE] = "3.5"
    s.run(tid)
    return float(s.st[P])


# 39) Nach dem Senken von Hand zurück auf genau den Startwert: bleibt, ohne Zeile alle 10 Minuten
def f39(tid):
    def fn():
        s = laedt()
        gesenkt = hoch(s, tid)
        s.st[P] = "1500.0"
        for _ in range(3):
            s.now += timedelta(minutes=10)
            s.run("takt")
        bleibt = float(s.st[P])
        m = beende(s)
        return gesenkt == 500 and bleibt == 1500 and len(s.logs) == 1 and drei(s) == (80, 2500, 2) and re.search(WIEDER, m) is not None, f"gesenkt {gesenkt}, danach {bleibt}, am Ende {drei(s)}, Logbuch {s.logs}", s
    return fn


for tid in ("zelle", "begonnen", "takt"):
    fall(f"Leistung nach dem Senken ({tid}) wieder auf den Startwert: bleibt", f39(tid))


# 40) Offen ist nur die Leistung: Ein neues Ziel von 100 % bleibt, der Merker kennt nur noch, was offen ist
def f40():
    s = laedt()
    s.st[P] = "unavailable"
    m = beende(s)
    mem = json.loads(s.st[MEMO])
    s.st[EIN["target_entity"]] = "100.0"
    for _ in range(3):
        s.now += timedelta(minutes=10)
        s.run("takt")
    ziel = drei(s)[0]
    s.st[P] = "1500.0"
    s.run("takt")
    return re.search(OFFEN, m) is not None and "z" not in mem and "d" not in mem and "p" in mem and ziel == 100 and drei(s) == (100, 2500, 2) and set(json.loads(s.st[MEMO])) == {"t"} and len(s.logs) == 1, \
        f"Merker {mem}, Ziel {ziel}, danach {drei(s)}, Logbuch {s.logs}", s


fall("Nur die Leistung ist offen: ein neues Ziel von 100 % bleibt", f40)


# 41) Zwei offen, einer kommt früher zurück: danach gilt für ihn wieder, was jemand einstellt
def f41():
    s = laedt()
    s.st[P] = s.st[EIN["target_entity"]] = "unavailable"
    beende(s)
    s.st[EIN["target_entity"]] = "100.0"
    s.now += timedelta(minutes=10)
    s.run("takt")
    mitte = drei(s)
    s.st[EIN["target_entity"]] = "100.0"
    s.now += timedelta(minutes=10)
    s.run("takt")
    ziel = drei(s)[0]
    s.st[P] = "1500.0"
    s.run("takt")
    return mitte == (80, None, 2) and ziel == 100 and drei(s) == (100, 2500, 2), f"erst {mitte}, Ziel von Hand {ziel}, danach {drei(s)}", s


fall("Zum Teil nachgeholt: nur der Rest bleibt gemerkt", f41)


# 42) Neustart mitten im Einstellen, danach lange Laden & Halten: nach 12 Stunden nichts mehr verstellen, nur sagen
def f42():
    def halb(step, ctx):
        if "p_soll" in step["wait_template"]:
            raise Stop()
        return Sim.warten(s, step, ctx)
    s = start()
    s.warten = halb
    s.run("pruefen")
    s.warten = types.MethodType(Sim.warten, s)
    s.now += timedelta(days=2)
    s.run("takt")
    laut = [m for _, m in s.logs]
    x = laedt()  # dasselbe, aber alles ist schon von Hand gerichtet: still
    x.st[P] = "unavailable"
    beende(x)
    x.st[P] = "3000.0"
    x.now += timedelta(minutes=10)
    x.run("takt")
    return drei(s) == (100, 1500, 10) and len(laut) == 1 and re.match("Achtung|Warning", laut[0]) is not None and set(json.loads(s.st[MEMO])) == {"t"} \
        and drei(x) == (80, 3000, 2) and x.logs == [] and set(json.loads(x.st[MEMO])) == {"t"}, f"{drei(s)}, {laut}; von Hand gerichtet: {drei(x)}, {x.logs}", s


fall("Nach 12 Stunden nur noch sagen, nichts verstellen", f42)


# 43) Ein Helfer ist zur Prüfzeit nicht lesbar oder fehlt: nicht mit geratenen Werten starten
def f43(e, fehlt):
    def fn():
        s = start()
        if fehlt:
            del s.st[e]
        else:
            s.st[e] = "unavailable"
        vorher = dict(s.st)
        s.run("pruefen")
        m, mem = s.notes[-1][2] if s.notes else "–", json.loads(s.st[MEMO] or "{}")
        gleich = all(s.st.get(x) == vorher.get(x) for x in (EIN["target_entity"], P, D, MODUS, MERKER))
        n = len(s.notes)
        s.now += timedelta(days=1)
        s.run("pruefen")
        return gleich and re.search("nicht lesbar|cannot be read", m) is not None and set(mem) == {"t"} and n == len(s.notes) == 1, f"„{m}“, Merker {mem}, Meldungen {len(s.notes)}", s
    return fn


for e, name in ((EIN["target_entity"], "Ziel"), (P, "Leistung"), (D, "Höchstdauer")):
    fall(f"{name} zur Prüfzeit nicht lesbar: startet nicht", f43(e, False))
    fall(f"Helfer {name} fehlt: startet nicht", f43(e, True))


# 44) Merker-Helfer fehlt oder ist zu kurz: nicht starten
def f44(kurz):
    def fn():
        s = start()
        if kurz:
            s.TEXT_MAX = 40
        else:
            del s.st[MEMO]
        s.run("pruefen")
        m = s.notes[-1][2] if s.notes else "–"
        return drei(s) == (80, 2500, 2) and s.st[MERKER] == "off" and s.st[MODUS] == "Automatik" and re.search("nicht merken|cannot be stored", m) is not None and len(s.notes) == 1, f"„{m}“", s
    return fn


fall("Merker-Helfer fehlt: startet nicht und sagt es", f44(False))
fall("Merker-Helfer zu kurz: startet nicht und sagt es", f44(True))


# 45) Merker im Laden beschädigt, nicht voll geworden: Der Abstand zum nächsten Versuch gilt trotzdem
def f45():
    s = laedt()
    s.st[MEMO] = '{"z": 80.0, "p"'
    beende(s)
    t = json.loads(s.st[MEMO]).get("t", 0)
    s.st.update({EIN["target_entity"]: "80.0", P: "2500.0", D: "2.0"})
    s.now += timedelta(days=1)
    s.run("pruefen")
    zu = s.st[MERKER]
    s.now += timedelta(days=3)
    s.run("pruefen")
    return abs(t - (s.now - timedelta(days=4)).timestamp()) < 5 and zu == "off" and s.st[MERKER] == "on", f"Beginn {t}, am nächsten Tag {zu}, nach 4 Tagen {s.st[MERKER]}", s


fall("Merker im Laden beschädigt: nächster Versuch erst nach dem Abstand", f45)


# 46) Während auf einen lesbaren Helfer gewartet wird, beginnt Laden & Halten, wählt jemand „Entladen“, setzt aus oder schaltet ab: nicht starten
def f46(tu):
    def fn():
        s = start()
        s.st[P] = "unavailable"
        def warten(step, ctx):
            s.st[P] = "2500.0"
            tu(s)
            return Sim.warten(s, step, ctx)
        s.warten = warten
        s.run("pruefen")
        return s.st[MERKER] == "off" and s.st[MODUS] != "Laden aus Netz" and drei(s) == (80, 2500, 2) and s.notes == [], f"{drei(s)}, Modus {s.st[MODUS]}, Meldungen {s.notes}, Logbuch {s.logs}", s
    return fn


for name, tu in (("Laden & Halten beginnt", lambda s: s.st.update({HALTEN: "on"})), ("„Entladen“ gewählt", lambda s: s.st.update({MODUS: "Entladen"})),
                 ("ausgesetzt", lambda s: s.set_dt(SKIP, dt_text((s.now + timedelta(hours=5)).timestamp()))), ("Stufe Aus", lambda s: s.st.update({STUFE: "Aus"}))):
    fall(f"Leistung kurz nicht lesbar, inzwischen {name}: startet nicht", f46(tu))


def f47():  # … und ohne das alles startet es, sobald der Helfer wieder da ist
    s = start()
    s.st[P] = "unavailable"
    def warten(step, ctx):
        if s.st[P] == "unavailable":
            s.st[P] = "2500.0"
        return Sim.warten(s, step, ctx)
    s.warten = warten
    s.run("pruefen")
    return s.st[MERKER] == "on" and drei(s) == (100, 1500, 10) and json.loads(s.st[MEMO])["p"] == 2500, f"{drei(s)}, Merker {s.st[MEMO]}", s


fall("Leistung kurz nicht lesbar: startet danach mit dem echten Wert", f47)


# 48) Merker verloren, aber voll: „zuletzt voll“ wird gemerkt, auch wenn das BMS gleich wieder unter die Schwelle fällt
def f48():
    s = laedt()
    s.st[MEMO] = ""
    s.st[EIN["soc_entity"]] = "100"
    beende(s)
    return abs(s.attrs[LAST]["timestamp"] - s.now.timestamp()) < 5, f"zuletzt voll {s.st[LAST]}", s


fall("Merker verloren, Akku voll: „zuletzt voll“ stimmt", f48)


# 49) B-315 (1.80.4): Der Akku-Modus ist kurz nicht lesbar, während geladen wird. Das ist kein Ende: Ziel, Leistung und Merker bleiben, der Zellschutz auch
def f49(dauer, endet):
    def fn():
        s = Ende(90, [(100, MODUS, "unavailable"), (100 + dauer, MODUS, "Laden aus Netz"), (4000, SOC, "100"), (4010, MODUS, "Automatik")]).lauf(3900)
        da = (s.st[ZIEL], s.st[WATT], s.st[MERKER]) == ("100.0", "1500.0", "on") and not s.enden()
        if endet:  # bleibt er weg, ist es nach 15 min zu Ende (der 10-Minuten-Takt merkt es)
            return s.wie_vorher() and 1000 <= (s.frei - s.start).total_seconds() <= 1600, f"frei um {s.frei}, {kurz(s)}", s
        s.lauf(4600)
        return da and [a for _, a in kurz(s)] == ["voll"] and s.wie_vorher(), f"mittendrin unberührt: {da}, am Ende {kurz(s)}", s
    return fn


for d in (20, 300, 660, 890):
    fall(f"B-315 Akku-Modus {d} s nicht lesbar: lädt weiter bis voll", f49(d, False))
fall("B-315 Akku-Modus 40 min nicht lesbar: gilt nach 15 min als Ende", f49(2400, True))


def f50():
    s = Ende(90, [(4000, SOC, "91")]).lauf(100)
    del s.st[MODUS]  # den Helfer gibt es nicht mehr
    s.lauf(800)
    return s.wie_vorher(), f"{drei(s)}, Merker {s.st[MERKER]}", s


fall("B-315 Helfer „Akku-Modus“ gelöscht: endet im nächsten Takt", f50)

print(f"\n{sum(ERG)}/{len(ERG)} Abläufe ok")
sys.exit(0 if all(ERG) else 1)
