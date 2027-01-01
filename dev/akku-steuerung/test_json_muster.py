#!/usr/bin/env python3
"""B-035: Text-Helfer mit JSON lesen, ohne dass eine Vorlage abbricht – auf jedem Home Assistant ab 2024.10.

Bis Paket 1.31.1 lasen neun Blueprints ihre Feineinstellungen und Merker mit `from_json({})`. Den Ersatzwert kennt
Home Assistant erst ab 2025.7; davor brach jeder Lauf mit einer Feineinstellung ab. Jetzt steht vor `from_json` (ohne
Ersatzwert) ein Muster, das nur Texte durchlässt, die sicher gültiges JSON sind. Alles andere gilt als leer ({}).

Geprüft wird:
  1. In keinem Blueprint (deutsch, englisch) steht noch `from_json(` mit einem Argument.
  2. Jede abgesicherte Stelle benutzt eines von drei Mustern: flach (Feineinstellungen der Karte, Merker der
     Winter-Schonung), eine Stufe verschachtelt (Merker des Wochenberichts: "f" ist ein Objekt) oder mit Listen
     (Einstellungen „Lastspitzen“ in „Spitzen kappen ohne Web-Zugang“: Monate und Stufen; Merker von „Reserve
     nachführen“: "w" ist [Minuten, Ladestand, Stufe]).
  3. Alles, was Karte und Blueprints wirklich schreiben, passt durch und ergibt dasselbe wie json.loads.
  4. Kaputte oder fremde Texte passen nicht (→ {}), statt einen Fehler zu werfen.
  5. Zufallsprobe: Was das Muster durchlässt, ist immer gültiges JSON und ein Objekt.
  6. Die Stellen selbst, mit Jinja gerendert und einem from_json mit genau einem Argument (wie HA vor 2025.7).

  python3 test_json_muster.py          (braucht pyyaml und jinja2)
"""
import json
import random
import re
import sys
from pathlib import Path

import jinja2

HIER = Path(__file__).resolve().parent
BP = HIER.parent.parent / "blueprints" / "automation"
fails = []


def check(name, cond, info=""):
    print(("✓ " if cond else "✗ ") + name + ("" if cond else f"  ({info})"))
    if not cond:
        fails.append(name)


# 1. kein from_json mit Ersatzwert mehr
rest = [(f.name, n + 1) for f in sorted(BP.glob("*.yaml")) for n, z in enumerate(f.read_text(encoding="utf-8").splitlines()) if re.search(r"from_json\(", z)]
check("kein from_json(…) mit Argument in den Blueprints", not rest, rest[:5])

# 2. die abgesicherten Stellen und ihre Muster
STELLE = re.compile(r"\(?(\w+) \| from_json\)? if \1 is match\('([^']+)'\) else \{\}")
stellen = []
for f in sorted(BP.glob("*.yaml")):
    for m in STELLE.finditer(f.read_text(encoding="utf-8")):
        stellen.append((f.name, m.group(0), m.group(2)))
muster = sorted({s[2] for s in stellen}, key=len)
check("84 abgesicherte Stellen in 26 Dateien (Stand 1.80.4)", len(stellen) == 84 and len({s[0] for s in stellen}) == 26, (len(stellen), len({s[0] for s in stellen})))
MIT_LISTE = {"fronius_akku_spitzen_modbus.yaml", "fronius_akku_spitzen_modbus_en.yaml", "akku_reserve_nachfuehren.yaml", "akku_reserve_nachfuehren_en.yaml"}
LISTE = next((m for m in muster if "(?!,)[,[]" in m), "")
muster = [m for m in muster if m != LISTE]
check("genau drei Muster (flach, verschachtelt, mit Listen)", len(muster) == 2 and LISTE, muster)
check("mit Listen nur in „Spitzen kappen ohne Web-Zugang“ und „Reserve nachführen“, je Datei einmal", sorted(s[0] for s in stellen if s[2] == LISTE) == sorted(MIT_LISTE))
FLACH, VERSCH = muster[0], muster[-1]
check("verschachtelt nur im Wochenbericht", {s[0] for s in stellen if s[2] == VERSCH} == {"akku_wochenbericht.yaml", "akku_wochenbericht_en.yaml"})
check("Muster ohne Backslash, Apostroph und Jinja-Klammern", not any(c in FLACH + VERSCH + LISTE for c in ("\\", "'", "{{", "{%", "}}", "%}")))
RF, RV, RL = re.compile(FLACH), re.compile(VERSCH), re.compile(LISTE)

# B-283 (1.79.5): Den Merker eines anderen Blueprints lesen alle nur über das Muster: Ein kaputter Text dort darf hier keinen Lauf abbrechen
fremd = [(f.name, n + 1) for f in sorted(BP.glob("*.yaml")) for n, z in enumerate(f.read_text(encoding="utf-8").splitlines())
         if "from_json" in z and "full_memo_entity" in z and "is match(" not in z]
check("Merker des Vollladens in den anderen Blueprints nur mit Muster gelesen", not fremd, fremd)

# B-313 (1.80.4): ebenso die Merker von Lade-Grenze, Entlade-Bremse, sanftem Netzladen und „Reserve nachführen“ – auch der eigene
offen = {f.name for f in sorted(BP.glob("*.yaml")) for z in f.read_text(encoding="utf-8").splitlines() if "from_json" in z and "is match(" not in z}
check("ohne Muster lesen nur noch Lastspitzen, Netzziel und Zeitplan", {re.sub(r"_en(?=\.yaml)", "", n) for n in offen}
      == {"fronius_akku_lastspitzen.yaml", "fronius_akku_netzziel.yaml", "fronius_akku_zeitplan.yaml"}, offen)

# 3. was wirklich geschrieben wird
# Feineinstellungen, wie die Karte sie schreibt. „feed_in“ (Einspeisen, mit der Liste der Monate) liest der Blueprint
# „Netzziel“ auf eigenem Weg (from_json ohne Ersatzwert hinter startswith, unverändert) – nicht über diese Stellen.
karte = [x["state"] for x in map(json.loads, filter(str.strip, (HIER / "feinwerte_karte.jsonl").read_text(encoding="utf-8").splitlines()))
         if x["k"] != "feed_in"]
js = lambda d: json.dumps(d, separators=(",", ":"), ensure_ascii=False)  # noqa: E731 – so schreiben HA (to_json) und die Karte
merker = [js(d) for d in ({"s": "an", "w": 5000, "t": 1796000000, "g": "halten"}, {"s": "an", "w": 8000.0, "t": 1796000000, "q": 1796000100, "f": 1}, {"s": "beob", "b": 0, "w": 5000, "t": 1796000000},
                          {"s": 2, "p": 1200, "t": 1796000000, "n": 2}, {"s": 1, "p": 833.3, "t": 1796000000, "n": 3}, {"v": 5, "g": 40, "t": 1796000000}, {"v": 5, "g": 43, "a": 40, "t": 1796000000})]
reserve = [js(d) for d in ({"m": "a", "v": 5, "g": 36, "s": 1796229600, "q": 38.0, "i": 0, "lt": 1796349000, "ht": 0, "f": 0, "n": 0, "w": 0},
                           {"m": "b", "v": 5.0, "g": 36, "s": 0, "q": 0, "i": 1, "lt": 0, "ht": 0, "f": 1796229600, "n": 3, "w": [29937160, 36.5, 2]})]
winter = [js(d) for d in ({"s": "fertig", "t": 1796000000}, {"a": 1796000000}, {"a": 1796000000, "s": "beob", "w": "kalib"},
                          {"a": 0, "s": "aus", "w": ""}, {"s": "an", "t": 1796000000, "e": 1796086400, "z": 80.0, "g": 85})]
woche = [js(d) for d in ({"s": 1795996800}, {"s": 1795996800, "f": {"2": 640}, "k": 1},
                         {"s": 1795996800, "f": {"0": 129, "3": 2097151}, "k": 2, "l": 1, "lk": 1234, "c": -56, "n": 1, "nk": 2000, "t": 1796640000},
                         {"s": 1795996800, "f": {}})]
spitzen = [js(d) for d in ({"l": 2000, "la": 1, "ka": 0, "k": [[24, 500], [15, 1200], [10, 1900]], "m": [1, 2, 3, 10, 11, 12], "kd": 1, "s": 20},
                           {"l": 10000, "la": 1, "ka": 0, "k": [], "m": [], "kd": 1, "s": 50}, {"kd": 1}, {"m": [12]})] + reserve + ['{"m": [1, 2] , "k" : [ [24, 500] , [15,1200] ]}']
flach_gut = karte + winter + merker + ["{}", '{"n":1,"t":14,"o":100,"s":1,"e":"2026-12-25 14:00:00"}', '{"u":"00:05","p":300,"w":3.35}', '{"a":1.5e-7,"b":-0,"c":true,"d":false,"e":null}',
                              '{"o": 90}', '{ "o" : 90 , "t" : 5 }', ' {"s":1} ']
for t in flach_gut:
    check(f"flach passt: {t[:60]}", bool(RF.match(t)) and json.loads(t) is not None)
for t in woche + ['{"s":1, "f": {"2": 640}}']:
    check(f"verschachtelt passt: {t[:60]}", bool(RV.match(t)))
for t in flach_gut:
    check(f"verschachtelt passt auch flach: {t[:40]}", bool(RV.match(t)))
for t in flach_gut + spitzen:
    check(f"mit Listen passt: {t[:60]}", bool(RL.match(t)) and json.loads(t) is not None)
for t in ('{"m":[1,]}', '{"m":[,1]}', '{"m":[1 2]}', '{"m":[01]}', '{"k":[[1,2],]}', '{"k":[[1,2]}', '{"k":[[[1]]]}', '{"k":,1]}', '{"m":["1"]}'):
    check(f"mit Listen passt nicht: {t}", not RL.match(t))
check("flach lässt den Wochenbericht-Merker nicht durch (dort steht das verschachtelte Muster)", not RF.match(woche[1]))

# 4. kaputt oder fremd → passt nicht
schlecht = ["", "{", "}", "unknown", "unavailable", '{"a":}', '{"a":1,}', '{,"a":1}', '{"a":1 "b":2}', "{'a': 1}", '{"a":01}',
            '{"a":1.}', '{"a":.5}', '{"a":1e999}', '{"a":99999999999999999999}', '{"a":"x\\"}', '{"a":"x\\q"}', '{"a":"ä"}',
            '{"a":[1,2]}', '{"a":NaN}', '{"a":Infinity}', '{a:1}', '{"a":1}}', '{"a":1}{"b":2}', '{"a":"1}', '{"a":tru}',
            '{"a":{"b":{"c":1}}}', '{"a":1}\n{"b":2}', '{"f":{"2":640}', '{"a"\t:1}']
for t in schlecht:
    check(f"passt nicht (gilt als leer): {t[:40]!r}", not RF.match(t) and not RV.match(t))
for t in [x for x in schlecht if x != '{"a":[1,2]}']:
    check(f"passt auch mit Listen nicht: {t[:40]!r}", not RL.match(t))

# 5. Zufallsprobe: was durchgeht, ist gültiges JSON und ein Objekt
rnd = random.Random(35)
ABC = list('{}[]":,.-+eE0123456789 abtrufnls_\\\'\tä') + ['true', 'false', 'null', '"u"', '"00:05"', '1795996800']
gut_flach = gut_versch = gut_liste = 0
proben = flach_gut + woche + spitzen * 8
for i in range(150000):
    if i % 3 == 0:
        t = "".join(rnd.choice(ABC) for _ in range(rnd.randint(0, 40)))
    else:
        t = list(rnd.choice(proben))
        for _ in range(rnd.randint(1, 4)):
            j = rnd.randrange(len(t) + 1)
            op = rnd.random()
            if op < 0.4 and t:
                del t[min(j, len(t) - 1)]
            elif op < 0.8:
                t.insert(j, rnd.choice(ABC))
            elif t:
                t[min(j, len(t) - 1)] = rnd.choice(ABC)
        t = "".join(t)
    for rx, art in ((RF, "f"), (RV, "v"), (RL, "l")):
        if rx.match(t):
            try:
                ok = isinstance(json.loads(t), dict)
            except ValueError:
                ok = False
            if not ok:
                check(f"Zufallsprobe: Muster lässt ungültiges JSON durch: {t!r}", False)
                break
            if art == "f":
                gut_flach += 1
            elif art == "l":
                gut_liste += 1
            else:
                gut_versch += 1
check("Zufallsprobe (150 000 Texte): alles, was durchgeht, ist gültiges JSON", not [f for f in fails if f.startswith("Zufallsprobe")],
      "siehe oben")
print(f"  durchgelassen: flach {gut_flach}, verschachtelt {gut_versch}, mit Listen {gut_liste}")
check("Zufallsprobe trifft genug gültige Texte", min(gut_flach, gut_versch, gut_liste) > 2000, (gut_flach, gut_versch, gut_liste))


# 6. die Stellen selbst rendern – from_json mit genau einem Argument wie Home Assistant vor 2025.7
def from_json(v):
    return json.loads(v)


env = jinja2.Environment(undefined=jinja2.StrictUndefined)
env.filters["from_json"] = from_json
env.tests["match"] = lambda v, pat, ignorecase=False: re.match(pat, str(v), re.I if ignorecase else 0) is not None
env.tests["mapping"] = lambda v: isinstance(v, dict)
fehler = []
for datei, text, pat in stellen:
    tpl = env.from_string("{% set w = " + text + " %}{{ w | tojson }}")
    var = re.match(r"\(?(\w+)", text).group(1)
    for t in (woche if pat == VERSCH else flach_gut + spitzen if pat == LISTE else flach_gut) + schlecht:
        try:
            r = json.loads(tpl.render({var: t}))
            soll = json.loads(t) if re.match(pat, t) else {}
            if r != soll:
                fehler.append((datei, t, r))
        except Exception as e:  # noqa: BLE001 – genau das darf nicht passieren
            fehler.append((datei, t, repr(e)[:80]))
check(f"alle {len(stellen)} Stellen gerendert (je {len(flach_gut + schlecht)} Texte): kein Fehler, gültig → Inhalt, sonst {{}}", not fehler, fehler[:3])

print(f"\nFEHLER: {len(fails)}" if fails else "\nalle Prüfungen ok")
sys.exit(1 if fails else 0)
