#!/usr/bin/env python3
"""BYD-BMS-Ereignislog (Battery-Box Premium HVS/HVM) in eine SQLite-Datenbank – Teil des Pakets „HA BYD HVS/HVM Logger“.

Quelle: der Export „BMS-Log“ (bmslog.xls) des BYD-Loggers (andere Exporte mit demselben Aufbau gehen auch). Die
Datei ist eigentlich Text mit Tabulatoren: Zeit (UTC, Uhr des BMS) · Code · Ereignis · 23 Datenbytes (hex). Jede Zeile wird einmal gespeichert;
doppelt eingelesene Exporte schaden nicht (eindeutig über Zeit, Code und Datenbytes).

Aufruf (läuft auf dem Rechner oder in Home Assistant über shell_command; nur Python-Standardbibliothek):
  byd_bmslog.py import bmslog.xls [weitere.xls …]   Export(e) einlesen
  byd_bmslog.py info                                   Überblick: Zeitraum, Ereignisarten, letzte Kalibrierungen
  byd_bmslog.py ha                                     JSON für einen command_line-Sensor in Home Assistant
Optionen:
  --db DATEI     Datenbank (Standard /config/byd_bmslog.db, sonst ./byd_bmslog.db)
  --tz ZONE      Zeitzone für die Ortszeit (Standard: aus /config/.storage/core.config, sonst Europe/Berlin)

Entschlüsselt werden nur Felder, deren Aufbau an echten Daten geprüft ist: bei den „Schnappschuss“-Ereignissen
(Laden/Entladen Start/Stopp, Timing, Kalibrierungen, Vorladung, Fehler) SOC, SoH bzw. Ziel-SOC, Akku- und
Ausgangsspannung, Strom (− = Laden), höchste/tiefste Zelle (mV) und Temperaturen; bei „DateTime Calibration“ die neue
BMS-Uhrzeit. Alle anderen Bytes bleiben als Rohdaten erhalten.
"""
import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python < 3.9
    ZoneInfo = None

SCHEMA_VERSION = 1
# Ereignisse mit Schnappschuss ab Byte 8: [8] Status, [9] SOC, [10] SoH (bei Kalibrierungen: Ziel-SOC),
# [11-12] Akkuspannung 0,1 V, [13-14] Ausgangsspannung 0,1 V, [15-16] Strom 0,1 A (vorzeichenbehaftet),
# [17-18] höchste Zelle mV, [19-20] tiefste Zelle mV, [21] höchste Temperatur °C, [22] tiefste Temperatur °C
SNAPSHOT = {2, 3, 4, 5, 6, 7, 9, 10, 13, 14, 16, 19, 20}
CALIBRATION = {9, 10, 16}  # Byte 10 = Ziel-SOC statt SoH
FAULT_WORDS = ("fault", "error", "alarm", "protect")
NAMES_DE = {  # nur zur Anzeige; gespeichert wird der Originaltext
    "SOC calibration fine": "SOC-Feinkalibrierung",
    "Start end SOC calbration": "SOC-Kalibrierung am Ende (Start)",
    "SOC calibration stop": "SOC-Kalibrierung beendet",
}


def default_db():
    return "/config/byd_bmslog.db" if os.path.isdir("/config/.storage") else os.path.abspath("byd_bmslog.db")


def ha_timezone():
    for p in ("/config/.storage/core.config",):
        try:
            return json.load(open(p, encoding="utf-8"))["data"]["time_zone"]
        except (OSError, ValueError, KeyError):
            pass
    return None


def connect(path):
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS events (
          id INTEGER PRIMARY KEY,
          ts_utc TEXT NOT NULL,          -- 'JJJJ-MM-TT hh:mm:ss' in UTC (Uhr des BMS)
          ts_local TEXT,                 -- dieselbe Zeit in Ortszeit
          code INTEGER NOT NULL,
          event TEXT NOT NULL,
          raw TEXT NOT NULL,             -- 23 Datenbytes hex, mit Leerzeichen
          soc INTEGER, soc_target INTEGER, soh INTEGER,
          u_bat REAL, u_out REAL, i_a REAL,
          u_max_mv INTEGER, u_min_mv INTEGER, t_max INTEGER, t_min INTEGER,
          info TEXT,
          source TEXT, imported_at TEXT,
          UNIQUE (ts_utc, code, raw)
        );
        CREATE INDEX IF NOT EXISTS events_code_ts ON events (code, ts_utc);
        CREATE INDEX IF NOT EXISTS events_ts ON events (ts_utc);
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
    """)
    db.execute("INSERT OR IGNORE INTO meta VALUES ('schema', ?)", (str(SCHEMA_VERSION),))
    return db


def le16(b, i, signed=False):
    v = b[i] | (b[i + 1] << 8)
    return v - 65536 if signed and v >= 32768 else v


def decode(code, b):
    """Felder aus den 23 Datenbytes – nur was geprüft ist, sonst leer."""
    out = {}
    if len(b) < 23:
        return out
    if code in SNAPSHOT:
        umax, umin, tmax, tmin, ubat = le16(b, 17), le16(b, 19), b[21], b[22], le16(b, 11) / 10
        # Plausibilität: sonst lieber nichts entschlüsseln
        if 2000 <= umin <= umax <= 3800 and -20 <= tmin <= tmax <= 70 and 50 <= ubat <= 1000 and b[9] <= 100:
            out.update(soc=b[9], u_bat=ubat, i_a=le16(b, 15, True) / 10, u_max_mv=umax, u_min_mv=umin, t_max=tmax, t_min=tmin)
            uout = le16(b, 13) / 10
            out["u_out"] = uout if uout >= 50 else None
            if code in CALIBRATION:
                out["soc_target"] = b[10]
                out["info"] = f"SOC {b[9]} → {b[10]} %"
            elif b[10] <= 100:
                out["soh"] = b[10]
    elif code == 111 and b[0] <= 99 and 1 <= b[1] <= 12 and 1 <= b[2] <= 31 and b[3] <= 23 and b[4] <= 59 and b[5] <= 59:
        out["info"] = f"Uhr gestellt auf 20{b[0]:02d}-{b[1]:02d}-{b[2]:02d} {b[3]:02d}:{b[4]:02d}:{b[5]:02d}"
    return out


def read_export(path):
    """Zeilen (ts_utc, code, event, raw, bytes) aus einem bmslog.xls-Export (Text mit Tabulatoren)."""
    with open(path, "rb") as fh:
        head = fh.read(8)
    if head.startswith(b"\xd0\xcf\x11\xe0") or head.startswith(b"PK"):
        raise SystemExit(f"{path}: echte Excel-Datei – bitte in Excel/LibreOffice als „Text (Tabulator-getrennt)“ speichern")
    rows, bad = [], 0
    for ln in open(path, encoding="latin-1"):
        f = ln.rstrip("\r\n").split("\t")
        if len(f) < 4 or not f[0][:4].isdigit():
            continue
        try:
            ts = datetime.strptime(f[0].strip(), "%Y-%m-%d %H:%M:%S")
            code = int(f[1])
            b = [int(x, 16) for x in f[3].split()]
        except ValueError:
            bad += 1
            continue
        raw = " ".join(f"{x:02X}" for x in b)
        rows.append((ts.strftime("%Y-%m-%d %H:%M:%S"), code, f[2].strip(), raw, b))
    return rows, bad


def cmd_import(args, db, tz):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    total_new = 0
    for path in args.files:
        rows, bad = read_export(path)
        new = 0
        for ts, code, event, raw, b in rows:
            d = decode(code, b)
            loc = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).astimezone(tz).strftime("%Y-%m-%d %H:%M:%S")
            cur = db.execute(
                """INSERT OR IGNORE INTO events (ts_utc, ts_local, code, event, raw, soc, soc_target, soh, u_bat, u_out, i_a,
                   u_max_mv, u_min_mv, t_max, t_min, info, source, imported_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (ts, loc, code, event, raw, d.get("soc"), d.get("soc_target"), d.get("soh"), d.get("u_bat"), d.get("u_out"),
                 d.get("i_a"), d.get("u_max_mv"), d.get("u_min_mv"), d.get("t_max"), d.get("t_min"), d.get("info"),
                 "export:" + os.path.basename(path), now))
            new += cur.rowcount
        db.commit()
        total_new += new
        print(f"{path}: {len(rows)} Zeilen gelesen, {new} neu, {len(rows) - new} schon vorhanden" + (f", {bad} unlesbar" if bad else ""))
    return total_new


def summary(db, tz):
    one = lambda q, *p: db.execute(q, p).fetchone()  # noqa: E731
    n, t0, t1 = one("SELECT COUNT(*), MIN(ts_local), MAX(ts_local) FROM events")
    cal = db.execute("SELECT ts_local, soc, soc_target, u_min_mv, i_a FROM events WHERE code = 9 ORDER BY ts_utc DESC LIMIT 5").fetchall()
    now_utc = datetime.now(timezone.utc)
    since = lambda d: (now_utc - timedelta(days=d)).strftime("%Y-%m-%d %H:%M:%S")  # noqa: E731
    faults = db.execute("SELECT ts_local, event FROM events WHERE " + " OR ".join("lower(event) LIKE ?" for _ in FAULT_WORDS)
                        + " ORDER BY ts_utc DESC LIMIT 1", [f"%{w}%" for w in FAULT_WORDS]).fetchone()
    return {
        "anzahl": n, "von": t0, "bis": t1,
        "letzte_kalibrierung": cal[0][0] if cal else None,
        "letzte_kalibrierung_soc": f"{cal[0][1]} → {cal[0][2]} %" if cal else None,
        "letzte_kalibrierung_umin_mv": cal[0][3] if cal else None,
        "kalibrierungen": [dict(zip(("zeit", "soc", "ziel", "umin_mv", "strom_a"), c)) for c in cal],
        "kalibrierungen_30_tage": one("SELECT COUNT(*) FROM events WHERE code = 9 AND ts_utc >= ?", since(30))[0],
        "ereignisse_24h": one("SELECT COUNT(*) FROM events WHERE ts_utc >= ?", since(1))[0],
        "letzter_fehler": f"{faults[0]} {faults[1]}" if faults else None,
        "zeitzone": str(tz),
    }


def cmd_info(db, tz):
    s = summary(db, tz)
    print(f"{s['anzahl']} Ereignisse von {s['von']} bis {s['bis']} (Ortszeit {s['zeitzone']})")
    for code, event, cnt, last in db.execute("SELECT code, event, COUNT(*), MAX(ts_local) FROM events GROUP BY code, event ORDER BY COUNT(*) DESC"):
        print(f"  {code:>4}  {NAMES_DE.get(event, event):36s} {cnt:6d}   zuletzt {last}")
    print("Letzte SOC-Feinkalibrierungen:")
    for c in s["kalibrierungen"]:
        print(f"  {c['zeit']}  SOC {c['soc']} → {c['ziel']} %  tiefste Zelle {c['umin_mv']} mV  Strom {c['strom_a']} A")
    if s["letzter_fehler"]:
        print("Letzter Fehler:", s["letzter_fehler"])


def main():
    ap = argparse.ArgumentParser(description="BYD-BMS-Ereignislog in SQLite (Export bmslog.xls einlesen, auswerten)")
    ap.add_argument("cmd", choices=["import", "info", "ha"])
    ap.add_argument("files", nargs="*", help="bmslog.xls-Export(e) für import")
    ap.add_argument("--db", default=default_db())
    ap.add_argument("--tz", default=None)
    args = ap.parse_args()
    tzname = args.tz or ha_timezone() or "Europe/Berlin"
    if ZoneInfo is None:
        raise SystemExit("Python 3.9 oder neuer nötig (zoneinfo)")
    tz = ZoneInfo(tzname)
    db = connect(args.db)
    if args.cmd == "import":
        if not args.files:
            raise SystemExit("import: mindestens eine Datei angeben")
        cmd_import(args, db, tz)
    elif args.cmd == "info":
        cmd_info(db, tz)
    else:  # ha: eine Zeile JSON für command_line-Sensor (Zustand = letzte Kalibrierung, Rest als Attribute)
        s = summary(db, tz)
        s["kalibrierungen"] = s["kalibrierungen"][:3]
        json.dump(s, sys.stdout, ensure_ascii=False)
        print()


if __name__ == "__main__":
    main()
