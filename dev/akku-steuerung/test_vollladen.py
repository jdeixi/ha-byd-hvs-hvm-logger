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
env.filters["to_json"] = json.dumps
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


class Sim:
    def __init__(self, t0, last=LEER, stufe="Nur erinnern", soc=40, marker="off", modus="Automatik", memo="", skip=None):
        self.now = t0
        self.st, self.attrs = {}, {}
        self.notes, self.logs, self.writes, self.missing = [], [], [], []
        for e, v in {STUFE: stufe, EIN["days_entity"]: "14.0", MERKER: marker, EIN["memo_entity"]: memo, MODUS: modus,
                     EIN["target_entity"]: "80.0", EIN["power_entity"]: "2500.0", EIN["duration_entity"]: "2.0",
                     EIN["gentle_entity"]: "Aus", EIN["hold_entity"]: "off", EIN["values_entity"]: "",
                     EIN["soc_entity"]: str(soc), EIN["cell_max_entity"]: "3.32"}.items():
            self.st[e] = v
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
        return dict(states=lambda e: self.st.get(e, "unknown"), is_state=lambda e, v: self.st.get(e) == v,
                    state_attr=lambda e, a: self.attrs.get(e, {}).get(a), now=lambda: self.now, trigger=trig,
                    today_at=heute, as_timestamp=lambda d: d.timestamp(), timedelta=timedelta)

    def ankuendigen_jetzt(self):  # Auslöser-Vorlage der Vorankündigung, wie HA sie jede Minute prüft
        return self.render(ANK["value_template"], {**self.g(None), **TV}) is True

    def pruefen_jetzt(self):  # Auslöser-Vorlage der Prüfzeit (Feineinstellung „u“ vor der Eingabe), wie HA sie prüft
        return self.render(PRF["value_template"], {**self.g(None), **TV}) is True

    def render(self, t, ctx):
        if isinstance(t, str) and ("{{" in t or "{%" in t):
            return native(env.from_string(t).render(**ctx))
        return t

    # ---- Ablauf (ein Lauf bis zum Ende; Werte übernimmt HA hier sofort) ----
    def run(self, tid):
        ctx = self.g({"id": tid, "platform": tid})
        for k, v in BLUE["variables"].items():
            ctx[k] = self.render(v, ctx)
        try:
            self.seq(BLUE["actions"], ctx)
        except Stop:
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
                ctx["wait"] = {"completed": self.render(step["wait_template"], ctx) is True}
            elif "stop" in step:
                raise Stop()
            elif "action" in step:
                self.action(step, ctx)
            else:
                raise AssertionError("unbekannter Schritt " + str(step))

    def action(self, step, ctx):
        a = step["action"]
        data = {k: self.render(v, ctx) for k, v in (step.get("data") or {}).items()}
        ent = (step.get("target") or {}).get("entity_id")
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
            self.st[ent] = str(float(data["value"]))
        elif a == "input_text.set_value":
            self.st[ent] = data["value"] if isinstance(data["value"], str) else json.dumps(data["value"])
        elif a in ("input_boolean.turn_on", "input_boolean.turn_off"):
            self.st[ent] = "on" if a.endswith("_on") else "off"
        elif a == "logbook.log":
            assert data.get("name") and data.get("message")
            self.logs.append((self.now, data["message"]))
        elif a.startswith("notify.") or a == "persistent_notification.create":
            self.notes.append((self.now, data.get("anlass"), " ".join(str(data.get("message")).split())))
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


print(f"\n{sum(ERG)}/{len(ERG)} Abläufe ok")
sys.exit(0 if all(ERG) else 1)
