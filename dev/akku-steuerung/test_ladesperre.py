"""Ablauf-Test für blueprints/automation/fronius_akku_ladesperre.yaml (ohne Home Assistant), ab 1.79.0 (B-215).

Geprüft wird vor allem, dass nie eine Sperre ohne Merker stehen bleibt: Bricht der Lauf zwischen „Laden sperren“ und Merker ab
(Neustart, „Automationen neu laden“), kommt der Befehl verspätet an oder ist der Wechselrichter am Ende nicht lesbar, muss das Laden nach
„Laden & Halten“ trotzdem wieder frei sein. Laden & Halten selbst läuft nicht mit (nur sein Schalter), Akku-Steuerung und Wechselrichter
sind nachgebildet; der Kern kommt aus test_laden_halten.py.

Aufruf (im Repository): python3 dev/akku-steuerung/test_ladesperre.py [-v]   (braucht jinja2 und pyyaml)
Englischer oder alter Blueprint: LS=<datei> python3 dev/akku-steuerung/test_ladesperre.py    Nur einige Abläufe: NUR=<Teil des Namens>
"""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HIER, "test_laden_halten.py"), encoding="utf-8") as f:
    kern, marke, _ = f.read().partition("\nT0 = datetime(")  # nur die Nachbildung, nicht die Szenarien
assert marke, "test_laden_halten.py ist anders aufgebaut als erwartet"
__file__ = os.path.join(HIER, "test_laden_halten.py")
exec(compile(kern, __file__, "exec"))

LS = os.environ.get("LS") or os.path.join(HIER, "../../blueprints/automation/fronius_akku_ladesperre.yaml")
D = yaml.load(open(LS, encoding="utf-8"), Loader=L)
FLAG, LMARKER, ZVOR = "input_boolean.akku_halten_ladesperre", "input_boolean.akku_ladesperre_eingriff", "input_number.akku_ziel_vorher"
EIN = dict(hold_entity=HOLD, flag_entity=FLAG, marker_entity=LMARKER, hold_block_marker_entity=MARKER, mode_entity=MODUS, target_entity=ZIEL,
           target_before_entity=ZVOR, storage_mode_entity=STM, power_entity=POWER, power_positive="discharge",
           notify_actions=[{"action": "notify.handy", "data": {"title": "{{ title }}", "message": "{{ message }}", "anlass": "{{ anlass }}"}}])
VORG.clear()
VORG.update(vorgaben(D["blueprint"]["input"]))
VORG["values_entity"] = "input_text.unbenutzt"
make_inputs = lambda *a, **k: EIN
BLOCK = "block_charging"
NUR = os.environ.get("NUR", "")
T0 = datetime(2026, 12, 2, 10, 2, tzinfo=timezone.utc)
at = lambda m, s=0: T0 + timedelta(minutes=m, seconds=s)


class S(Sim):
    def __init__(self, **kw):
        super().__init__(T0, soc=60, ziel=30, **kw)
        for e, v in {FLAG: "off", LMARKER: "off", ZVOR: "0"}.items():
            self.set(e, v, None, init=True)

    def g(self, extra=None):
        def expand(x):
            return [St(last_changed=self.changed[e], entity_id=e) for e in ([x] if isinstance(x, str) else x) if e in self.changed]
        return super().g({"expand": expand, **(extra or {})})

    def set(self, e, v, *a, **k):  # ein Helfer, den es nicht gibt, lässt sich nicht schalten
        if e == LMARKER and self.st.get(e) == "unavailable":
            return
        return super().set(e, v, *a, **k)

    def on_state(self, e, old, new, user, parent):
        super().on_state(e, old, new, user, parent)
        if e == STM:
            self.steuer = getattr(self, "steuer", []) + [(self.now, new)]


def start(t=1, bis=60, vorher=80):  # wie die Karte: erst Ladesperre und „Ziel vorher“, Sekunden später Laden & Halten
    return [(at(t), FLAG, "on", "nutzer"), (at(t), ZVOR, str(vorher), "nutzer"), (at(t, 4), HOLD, "on", "nutzer"), (at(bis), HOLD, "off", "nutzer")]


def lauf(name, minuten, check, **kw):
    if NUR not in name:
        return True
    s = S(**kw)
    for _ in range(minuten * 60):
        s.step()
    ok, text = check(s)
    ok = bool(ok) and not s.errors
    print(("ok   " if ok else "FEHLER ") + f"{name}: {text}")
    if not ok or "-v" in sys.argv:
        print("   Steuermodus:", [(f"{t:%H:%M:%S}", v) for t, v in getattr(s, "steuer", [])], " geschrieben:", [(f"{t:%H:%M:%S}", o) for t, o in s.lh_modbus])
        print("   Meldungen:", [(f"{t:%H:%M:%S}", a, (m or "")[:90]) for t, a, m in s.notes], " Logbuch:", [(f"{t:%H:%M:%S}", m[:60]) for t, m in s.logbuch])
        print("   Ende:", {k: s.st[k] for k in (HOLD, FLAG, LMARKER, STM, ZIEL, ZVOR)}, " Abbrüche:", s.errors)
    return ok


def offen(nr, ok):  # bekannter Fehler, noch nicht behoben: scheitert der Ablauf, ist das erwartet. Besteht er, gehört offen() weg
    if NUR:
        return True
    print(f"   ↑ bekannt offen: {nr}" if not ok else f"FEHLER {nr} ist behoben – offen() entfernen")
    return not ok


frei = lambda s: s.st[STM] != BLOCK and s.st[LMARKER] == "off" and s.st[FLAG] == "off" and s.st[ZIEL] == "80.0" and float(s.st[ZVOR]) == 0
sperrt = lambda s: s.st[STM] == BLOCK and s.st[LMARKER] == "on"
n = lambda s, a: len([1 for _, x, _ in s.notes if x == a])
kurz = lambda s: f"Steuermodus {s.st[STM]}, Merker {s.st[LMARKER]}, Schalter {s.st[FLAG]}, Meldungen {[a for _, a, _ in s.notes]}"
R = []

# 1) ohne Störung: einmal gesperrt, einmal gemeldet, am Ende gelöst und das Ziel zurück
R.append(lauf("sperren und lösen", 70, lambda s: (frei(s) and n(s, "sperre") == 1 and n(s, "ende") == 1 and n(s, "fehler") == 0, kurz(s)), user_events=start()))
R.append(lauf("während des Haltens gesperrt, die Takte tun nichts", 40, lambda s: (sperrt(s) and len(s.lh_modbus) == 1 and n(s, "sperre") == 1, kurz(s)), user_events=start()))

# 2) Der Lauf bricht zwischen „Laden sperren“ und Merker ab (Automationen neu geladen): Am Ende ist trotzdem alles frei
AB = [(at(1, 16), at(1, 17))]  # in der Sekunde, in der der Wechselrichter die Sperre zeigt
for name, bis in (("Ende erst später", 60), ("Ende noch vor dem nächsten Takt", 2)):
    R.append(lauf(f"Abbruch nach dem Sperren, {name}", 70, lambda s: (frei(s), kurz(s)), user_events=start(bis=bis), auto_aus=AB))
# 2b) wie 2, aber Home Assistant ist aus, bis Laden & Halten vorbei ist
R.append(lauf("Abbruch nach dem Sperren, Home Assistant aus bis nach dem Ende", 70, lambda s: (frei(s), kurz(s)), user_events=start(bis=20), ha_aus=[(at(1, 16), at(25))]))
# 2c) Abbruch, bevor der Befehl überhaupt draußen ist: der Takt sperrt
R.append(lauf("Abbruch vor dem Sperren: der Takt sperrt", 40, lambda s: (sperrt(s) and n(s, "sperre") == 1, kurz(s)), user_events=start(), auto_aus=[(at(1, 10), at(1, 12))]))

# 3) Schreiben geht 10 min lang verloren: gewarnt (je Auslöser einmal, nicht im Takt), danach „gesperrt“ gemeldet; am Ende frei
R.append(lauf("Schreiben scheitert 10 min, dann gesperrt", 40, lambda s: (sperrt(s) and n(s, "fehler") == 2 and n(s, "sperre") == 1 and s.notes[-1][1] == "sperre", kurz(s)),
              user_events=start(), modbus_verloren=[(at(0), at(11))]))
R.append(lauf("Schreiben scheitert bis zum Ende: aufgeräumt, keine Sperre", 40, lambda s: (frei(s), kurz(s)), user_events=start(bis=10), modbus_verloren=[(at(0), at(35))]))

# 4) Der Befehl hängt 5 Minuten und kommt dann doch an, als kein Lauf mehr wartet: Merker nachgesetzt, am Ende frei
R.append(lauf("Befehl kommt 5 min später an: Merker nachgesetzt", 40, lambda s: (sperrt(s) and n(s, "sperre") == 1, kurz(s)), user_events=start(), modbus_tot=[(at(1), at(6))]))
R.append(lauf("Befehl kommt 5 min später an, am Ende frei", 70, lambda s: (frei(s) and n(s, "ende") == 1, kurz(s)), user_events=start(), modbus_tot=[(at(1), at(6))]))

# 4b) … und Laden & Halten ist dann schon beendet (während des Wartens oder danach) bzw. der Schalter wieder aus: Es bleibt keine Sperre stehen
aus = lambda s: s.st[STM] == "auto" and s.st[LMARKER] == "off" and s.st[FLAG] == "off"
R.append(lauf("Befehl kommt erst nach dem Ende an: frei", 40, lambda s: (frei(s) and BLOCK in [o for _, o in s.lh_modbus], kurz(s)), user_events=start(bis=3), modbus_tot=[(at(1), at(6))]))
R.append(lauf("Ende noch während des Wartens, Befehl kommt danach an: frei", 40, lambda s: (frei(s) and BLOCK in [o for _, o in s.lh_modbus], kurz(s)), user_events=start(bis=1.5), modbus_tot=[(at(1), at(6))]))
R.append(lauf("Schalter im Halten aus, Befehl kommt danach an: frei", 40, lambda s: (aus(s) and s.st[HOLD] == "on", kurz(s)),
              user_events=start() + [(at(3), FLAG, "off", "nutzer")], modbus_tot=[(at(1), at(6))]))
# 4c) Beim ersten Sperren nicht lesbar, danach gesperrt: Die letzte Meldung stimmt
R.append(lauf("beim Sperren nicht lesbar, dann gesperrt: die Meldung stimmt weiter", 40, lambda s: (sperrt(s) and [a for _, a, _ in s.notes] == ["fehler"] and "kann weiter laden" not in s.notes[0][2] and "can keep charging" not in s.notes[0][2], kurz(s)),
              user_events=start() + [(at(1, 20), STM, "unavailable", None), (at(3), STM, "auto", None)], modbus_verloren=[(at(0), at(2, 50))]))

# 5) Der Wechselrichter ist am Ende nicht lesbar und zeigt danach noch die Sperre: gelöst, sobald er wieder da ist
WEG = [(at(29), STM, "unavailable", None), (at(41), STM, BLOCK, None)]
R.append(lauf("am Ende nicht lesbar: später gelöst", 60, lambda s: (frei(s) and n(s, "ende") == 1 and n(s, "fehler") == 1, kurz(s)),
              user_events=start(bis=30) + WEG, modbus_tot=[(at(29), at(41))]))
# 5b) Ladesperre ausgeschaltet, während er nicht lesbar ist (Halten läuft weiter): gelöst, sobald er wieder da ist
R.append(lauf("Schalter aus, während nicht lesbar: später gelöst", 50, lambda s: (s.st[STM] == "auto" and s.st[LMARKER] == "off" and s.st[HOLD] == "on", kurz(s)),
              user_events=start() + [(at(30), FLAG, "off", "nutzer")] + WEG, modbus_tot=[(at(29), at(41))]))

# 5c) Neu gestartet, während der alte Lauf am Ende noch auf den Wechselrichter wartet: Ziel und Schalter gehören dem neuen Lauf
NEU = [(at(30, 50), FLAG, "on", "nutzer"), (at(30, 50), ZIEL, "30.0", "nutzer"), (at(30, 50), ZVOR, "80", "nutzer"), (at(30, 54), HOLD, "on", "nutzer")]
laeuft = lambda s: (sperrt(s) and s.st[FLAG] == "on" and s.st[ZIEL] == "30.0" and float(s.st[ZVOR]) == 80 and s.notes[-1][1] == "sperre" and not [1 for t, a, _ in s.notes if a == "ende" and t >= at(30, 54)], kurz(s) + f", Ziel {s.st[ZIEL]}")
R.append(lauf("neu gestartet, während nicht lesbar: läuft weiter", 50, laeuft, user_events=start(bis=30) + [(at(30, 5), STM, "unavailable", None), (at(31, 6), STM, BLOCK, None)] + NEU, modbus_tot=[(at(30, 5), at(31, 6))]))
R.append(lauf("neu gestartet, während das Lösen hängt: läuft weiter", 50, laeuft, user_events=start(bis=30) + NEU, modbus_tot=[(at(30, 5), at(31, 40))]))

# 6) „Laden sperren“ stand schon vor dem Start (z. B. von Hand): übernommen, am Ende gelöst
R.append(lauf("Sperre stand schon vor dem Start: übernommen", 70, lambda s: (frei(s) and n(s, "sperre") == 1, kurz(s)), user_events=[(at(0, 10), STM, BLOCK, "nutzer")] + start()))
# 6b) … aber ohne Laden & Halten rührt die Automation sie nicht an
R.append(lauf("Sperre von Hand ohne Laden & Halten: bleibt", 30, lambda s: (s.st[STM] == BLOCK and s.st[LMARKER] == "off" and not s.lh_modbus, kurz(s)),
              user_events=[(at(0, 10), STM, BLOCK, "nutzer")]))

# 7) Schalter aus im Halten: gelöst, Halten läuft weiter; ein anderer Akku-Modus löst ebenso, danach wieder gesperrt
R.append(lauf("Schalter im Halten aus: gelöst", 40, lambda s: (s.st[STM] == "auto" and s.st[LMARKER] == "off" and len(s.logbuch) == 1, kurz(s)),
              user_events=start() + [(at(20), FLAG, "off", "nutzer")]))
R.append(lauf("Laden aus Netz dazwischen: danach wieder gesperrt", 50, lambda s: (sperrt(s), kurz(s)),
              user_events=start() + [(at(20), ZIEL, "70.0", "nutzer"), (at(20, 1), MODUS, "Laden aus Netz", "nutzer"), (at(30), MODUS, "Automatik", "nutzer")]))
# 8) Der Wechselrichter fällt selbst auf „auto“ zurück: neu gesperrt, nur ein Eintrag im Logbuch
R.append(lauf("Rückfall des Wechselrichters: neu gesperrt", 40, lambda s: (sperrt(s) and n(s, "sperre") == 1 and len(s.logbuch) == 1, kurz(s)), user_events=start() + [(at(20), STM, "auto", None)]))
# 9) hält Laden & Halten über die Entladesperre, sperrt die Automation nicht
R.append(lauf("Halten über die Entladesperre: keine Ladesperre", 30, lambda s: (not s.lh_modbus and s.st[LMARKER] == "off", kurz(s)),
              merker="on", user_events=start()))

# 10) Funde von 2.0 (27.12.2026)
# 10a) Alle Versuche gescheitert, Merker aus; der hängende Befehl kommt in den 15 s nach dem Ende an: gelöst und gemeldet
SPAET = start(bis=10) + [(at(10, 5), STM, BLOCK, None)]
R.append(lauf("Befehl kommt in den 15 s nach dem Ende an: frei", 40, lambda s: (frei(s) and n(s, "ende") == 1, kurz(s)), user_events=SPAET, modbus_verloren=[(at(0), at(10, 6))]))
# 10b) … und auch das Lösen geht erst später: der Takt holt es nach
R.append(lauf("Befehl kommt nach dem Ende an, Lösen scheitert zuerst: später frei", 60, lambda s: (frei(s) and n(s, "fehler") >= 1 and n(s, "ende") == 1, kurz(s)), user_events=SPAET, modbus_verloren=[(at(0), at(18))]))
# 10c) Home Assistant startet in diesen 15 s neu: „seit wann“ beginnt neu, also räumt „start“ nichts auf, und der Takt sieht einen fremden Befehl
R.append(offen("B-286", lauf("Befehl kommt nach dem Ende an, Home Assistant startet neu: frei", 40, lambda s: (frei(s), kurz(s)), user_events=start(bis=10) + [(at(10, 5), STM, BLOCK, None)], modbus_verloren=[(at(0), at(10, 6))], ha_aus=[(at(10, 7), at(12))])))
# 10d) Steuermodus am Ende leer oder „none“: nicht lesbar, also nicht gelöst
for leer in ("", "none"):
    R.append(lauf(f"am Ende Steuermodus „{leer}“: später gelöst", 60, lambda s: (frei(s) and n(s, "ende") == 1 and s.steuer[-1][1] == "auto", kurz(s)),
                  user_events=start(bis=30) + [(at(29), STM, leer, None), (at(41), STM, BLOCK, None)], modbus_tot=[(at(29), at(41))]))
# 10e) „Laden aus Netz“ endet, während noch gelöst wird: Die Meldung behauptet nicht, dass gerade geladen wird
R.append(lauf("Netzladen endet während des Lösens: die Meldung stimmt", 40, lambda s: (frei(s) and n(s, "ende") == 1 and not any(x in s.notes[-1][2] for x in ("Gerade", "Right now", "right now")) and "80" in s.notes[-1][2], kurz(s) + " | " + s.notes[-1][2]),
              user_events=start(bis=20) + [(at(20, 9), ZIEL, "100.0", "nutzer"), (at(20, 10), MODUS, "Laden aus Netz", "nutzer"), (at(20, 40), MODUS, "Automatik", "nutzer")], modbus_tot=[(at(20, 1), at(20, 50))]))

# 11) Fund 9: Kurz nach dem Ende startet Laden & Halten neu und sperrt das Entladen (Merker zuerst, der Befehl hängt noch): kein „auto“ hinterher
for sek in range(28, 36):  # der Schalter geht 15 s nach dem Ende aus, 15 s später urteilt die Automation
    EHALT = [(at(20, 17), HOLD, "on", "nutzer"), (at(20, sek), MARKER, "on", None), (at(20, 45), STM, "block_discharging", None)]
    R.append(lauf(f"neues Halten sperrt das Entladen {sek} s nach dem Ende: kein „auto“ danach", 24,
                  lambda s: (s.st[STM] == "block_discharging" and not [1 for t, o in s.lh_modbus if o == "auto" and t >= at(20, sek)], kurz(s)), user_events=start(bis=20) + EHALT))

# 12) Fund 10: Der Merker-Helfer fehlt: nicht sperren, einmal melden (nicht alle 5 min); steht noch eine Sperre da, wird sie am Ende gelöst
OHNE = [(at(0, 1), LMARKER, "unavailable", None)]
R.append(lauf("Merker fehlt: nicht gesperrt, einmal gemeldet", 50, lambda s: (not s.lh_modbus and [a for _, a, _ in s.notes] == ["fehler"] and LMARKER in s.notes[0][2], kurz(s)), user_events=OHNE + start(bis=60)))
R.append(lauf("Merker fehlt, Schalter erst im Halten an: einmal gemeldet", 50, lambda s: (not s.lh_modbus and [a for _, a, _ in s.notes] == ["fehler"], kurz(s)),
              user_events=OHNE + [(at(1), HOLD, "on", "nutzer"), (at(10), FLAG, "on", "nutzer")]))
R.append(lauf("Merker fehlt, Sperre steht schon: am Ende gelöst", 70, lambda s: (s.st[STM] == "auto" and s.st[FLAG] == "off" and s.st[ZIEL] == "80.0", kurz(s)),
              user_events=OHNE + [(at(0, 30), STM, BLOCK, None)] + start(bis=30)))

# 13) B-251 (1.79.0): gesichert wird am Beginn und am Ende, aber nicht alle 5 Minuten, solange der Wechselrichter die Sperre nicht annimmt
wie_oft = lambda s: kurz(s) + f", gesichert {len(s.gesichert)}×"
R.append(lauf("ohne Störung: zweimal gesichert", 70, lambda s: (frei(s) and len(s.gesichert) == 2, wie_oft(s)), user_events=start()))
R.append(lauf("Sperren misslingt 2 h: höchstens viermal gesichert", 140, lambda s: (frei(s) and len(s.gesichert) <= 4, wie_oft(s)), user_events=start(bis=125), modbus_verloren=[(at(0), at(130))]))
R.append(lauf("Sperren klappt erst im Takt, danach Absturz: am Ende frei", 70, lambda s: (frei(s) and [t for t in s.gesichert if at(11) < t < at(20)], wie_oft(s)), user_events=start(), modbus_verloren=[(at(0), at(11))], absturz=[(at(20), at(22))]))
R.append(lauf("Absturz gleich nach dem Sperren: am Ende frei", 70, lambda s: (frei(s), wie_oft(s)), user_events=start(), absturz=[(at(3), at(5))]))

# 14) B-244: Laden & Halten in den 15 s nach dem Ende neu gestartet, diesmal ohne Ladesperre: Der neue Lauf darf sie nicht erben
for sek in (3, 14):
    R.append(offen("B-244", lauf(f"neu gestartet {sek} s nach dem Ende, ohne Ladesperre: lädt aus der Sonne", 60, lambda s: (s.st[STM] == "auto" and s.st[FLAG] == "off" and s.st[HOLD] == "on", kurz(s)),
                                  user_events=start(bis=30) + [(at(30, sek), HOLD, "on", "nutzer")])))
R.append(lauf("neu gestartet 16 s nach dem Ende, ohne Ladesperre: lädt aus der Sonne", 60, lambda s: (s.st[STM] == "auto" and s.st[FLAG] == "off" and s.st[HOLD] == "on", kurz(s)),
              user_events=start(bis=30) + [(at(30, 16), HOLD, "on", "nutzer")]))

print(f"\n{sum(R)}/{len(R)} Abläufe ok")
sys.exit(0 if all(R) else 1)
