#!/usr/bin/env python3
"""BYD-Logger-Tageslogs → Langzeitstatistik von Home Assistant.

Liest die Tageslogs des „BYD-Logger mit Ladeleistungsbegrenzung“ (YYYYMMDD_BYD_BMS1.log, bei mehreren
Türmen auch _BMS2.log/_BMS3.log), rechnet daraus Stundenwerte (Mittel/Min/Max) für die drei Zell-Kennzahlen
des Pakets und schreibt sie per recorder/import_statistics in die Langzeitstatistik der Sensoren:

  sensor.akku_zellen_spreizung             höchste − tiefste Zelle (mV)
  sensor.akku_schwachste_zelle_abweichung  tiefste Zelle − Median (mV)
  sensor.akku_tiefste_zellspannung         tiefste Zelle (V)

Bei mehreren Türmen werden die Zeilen der BMS-Logs zeitlich zusammengeführt (±15 s) und alle Zellen
gemeinsam ausgewertet – genau wie die Template-Sensoren des Pakets.

Sicherheit:
  * Ohne --apply wird nichts geschrieben (Probelauf mit Übersicht).
  * Importiert werden nur Stunden VOR dem Anlegen des Sensors (Eintrag in der Entitäten-Registry, auf die
    volle Stunde abgerundet). Was HA selbst aufgezeichnet hat, wird nie angefasst.
  * Stunden, für die es schon einen Statistikwert gibt (z. B. von einem früheren Import), werden
    übersprungen – außer mit --overwrite (dann werden nur diese alten Importwerte ersetzt).
  * Sommer-/Winterzeit: Die doppelte Stunde beim Zurückstellen (Log-Uhr springt von 02:59 auf 02:00)
    wird richtig auf zwei UTC-Stunden verteilt.

Voraussetzungen: Python 3.9+ (nur Standardbibliothek; unter Windows ggf. „pip install tzdata“),
Home Assistant mit den drei Sensoren (state_class measurement), seit mindestens einer vollen Stunde in Betrieb,
und ein langlebiges Zugriffstoken (Profil → Sicherheit), das in einer Datei oder der Umgebungsvariable
HA_TOKEN liegt – nie auf der Kommandozeile.

Beispiele:
  python3 byd_log_import.py --logs "C:\\BYD-Logger\\Log" --url http://homeassistant.local:8123 --token-file ha_token.txt
  python3 byd_log_import.py --logs ... --url ... --token-file ... --apply
  python3 byd_log_import.py --logs ... --offline --export stunden.json      (nur rechnen, ohne HA)
"""
import argparse
import base64
import json
import os
import re
import socket
import ssl
import struct
import sys
import urllib.parse
from datetime import date, datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python < 3.9
    sys.exit("Python 3.9 oder neuer nötig (zoneinfo).")

VERSION = "1.1.3"
KEYS = ("spread", "weak", "lowest")
LABEL = {"spread": "Spreizung (mV)", "weak": "schwächste Zelle (mV)", "lowest": "tiefste Zelle (V)"}
DEFAULT_IDS = {"spread": "sensor.akku_zellen_spreizung", "weak": "sensor.akku_schwachste_zelle_abweichung",
               "lowest": "sensor.akku_tiefste_zellspannung"}
LOG_RE = re.compile(r"^(\d{8})_BYD_BMS(\d)\.log$", re.I)


# ----------------------------------------------------------------------------------------------------------
# Logs lesen
# ----------------------------------------------------------------------------------------------------------
def find_logs(folder, bms_wanted, d_from, d_to):
    """{datum: {bms: pfad}} für YYYYMMDD_BYD_BMS<n>.log (nicht _SEC/_BATT)."""
    days = {}
    for fn in os.listdir(folder):
        m = LOG_RE.match(fn)
        if not m:
            continue
        d = datetime.strptime(m.group(1), "%Y%m%d").date()
        if (d_from and d < d_from) or (d_to and d > d_to):
            continue
        n = int(m.group(2))
        if bms_wanted and n not in bms_wanted:
            continue
        days.setdefault(d, {})[n] = os.path.join(folder, fn)
    return days


class LocalClock:
    """Ortszeit aus dem Log → UTC. Springt die Uhr zurück (Ende der Sommerzeit), gehören die doppelten Zeiten
    zur zweiten (Winterzeit-)Stunde."""

    def __init__(self, tz):
        self.tz, self.prev, self.in_fold = tz, None, False

    def utc(self, naive):
        tz = self.tz
        amb = naive.replace(tzinfo=tz, fold=0).utcoffset() != naive.replace(tzinfo=tz, fold=1).utcoffset()
        if self.prev is not None and naive < self.prev - timedelta(minutes=1):
            self.in_fold = True
        if not amb:
            self.in_fold = False
        self.prev = naive
        return naive.replace(tzinfo=tz, fold=1 if (amb and self.in_fold) else 0).astimezone(timezone.utc)


def read_bms_log(path, tz):
    """Liefert [(utc_datetime, [zellspannungen V], extra)] einer BMS-Logdatei.
    extra = {soc, p, u, tmin, tmax, mods} (Ladestand, Leistung W + = Entladen, Spannung, Temperaturen, Module).

    Spalten werden über die Kopfzeile gefunden („date … Um_Av1…N … Ucell1 … UcellN“), damit HVS (32 Zellen/Modul)
    und HVM (16 Zellen/Modul) mit beliebig vielen Modulen gehen."""
    rows, cols, span, clock, xc, mods = [], None, None, LocalClock(tz), {}, 0
    with open(path, encoding="latin-1") as fh:
        for ln in fh:
            if "," in ln:  # Dezimalkomma (deutsches Windows) wie Punkt lesen – so wie die Karte Daten-Import (ab 1.1.1)
                ln = ln.replace(",", ".")
            f = ln.rstrip("\r\n").split("\t")
            if f[0] == "date":
                idx = [(int(c[5:]), i) for i, c in enumerate(f) if re.fullmatch(r"Ucell\d+", c)]
                cols = [i for _, i in sorted(idx)]
                # Zellspalten meist am Stück → schneller über einen Ausschnitt
                span = (cols[0], cols[-1] + 1) if cols and cols == list(range(cols[0], cols[-1] + 1)) else None
                xc = {k: f.index(n) for k, n in (("soc", "SOC"), ("p", "P"), ("u", "U"), ("tmin", "tmin"), ("tmax", "tmax")) if n in f}
                mods = sum(1 for c in f if re.fullmatch(r"Um_Av\d+", c))
                continue
            if cols is None or not ln[:2].isdigit():
                continue
            try:
                naive = datetime.strptime(f[0], "%Y-%m-%d %H:%M:%S")
                cells = list(map(float, f[span[0]:span[1]])) if span else [float(f[i]) for i in cols]
            except (ValueError, IndexError):
                continue
            if not cells or min(cells) < 2.0 or max(cells) > 4.0:  # Lesefehler / leere Zeile
                continue
            ex = {"mods": mods}
            for k, i in xc.items():
                try:
                    ex[k] = float(f[i])
                except (ValueError, IndexError):
                    ex[k] = None
            rows.append((clock.utc(naive), cells, ex))
    return rows


def read_sec_log(path, tz):
    """Ausgleich und Link-Spannung aus _SEC.log: [(utc_datetime, [16-Bit-Worte BAL0…], Ulink in V oder None)]; leer, wenn
    die Datei fehlt."""
    out, clock = [], LocalClock(tz)
    if not os.path.exists(path):
        return out
    with open(path, encoding="latin-1") as fh:
        for ln in fh:
            f = ln.rstrip("\r\n").split("\t")
            if not ln[:2].isdigit():
                continue
            try:
                naive = datetime.strptime(f[0], "%Y-%m-%d %H:%M:%S")
                words = [int(x) for x in f[4:] if x.strip() != ""]
            except ValueError:
                continue
            try:
                ulink = float(f[1].replace(",", "."))
            except (ValueError, IndexError):
                ulink = None
            out.append((clock.utc(naive), words, ulink))
    return out


def soc_mean(socs, mods):
    """Ladestand des ganzen Akkus aus dem Ladestand je Turm, gewichtet nach Modulzahl (ab 1.1.1); None, wenn ein Turm
    keinen Wert hat. In Zehntelprozent gerechnet, ,5 zur geraden Zahl – gleich wie die Karte Daten-Import (diSocMean)."""
    if not socs or len(socs) != len(mods) or any(s is None for s in socs):
        return None
    return round(sum(int(round(s * 10)) * m for s, m in zip(socs, mods)) / sum(mods)) / 10


def merge_towers(per_bms, tol=15):
    """Zeilen mehrerer BMS zeitlich zusammenführen: zu jeder Zeile von BMS a die nächste der anderen (±tol s).
    Bei mehreren Türmen trägt ex zusätzlich "tw": die Werte (ex) jedes Turms der Reihe nach."""
    keys = sorted(per_bms)
    if len(keys) == 1:
        return per_bms[keys[0]]
    base, others = per_bms[keys[0]], [per_bms[k] for k in keys[1:]]
    ptr = [0] * len(others)
    out = []
    for t, cells, ex in base:
        allc, ok, tw = list(cells), True, [ex]
        for j, rows in enumerate(others):
            p = ptr[j]
            while p + 1 < len(rows) and abs((rows[p + 1][0] - t).total_seconds()) <= abs((rows[p][0] - t).total_seconds()):
                p += 1
            ptr[j] = p
            if not rows or abs((rows[p][0] - t).total_seconds()) > tol:
                ok = False
                break
            allc.extend(rows[p][1])
            tw.append(rows[p][2])
        if ok:
            out.append((t, allc, {**ex, "tw": tw}))
    return out


def hourly(days, tz, min_samples, until=None, log=print):
    """Stundenwerte je Kennzahl: {key: {start_utc: {mean,min,max}}}."""
    acc = {}
    bms_all = sorted({n for d in days.values() for n in d})
    for d in sorted(days):
        files = days[d]
        if set(files) != set(bms_all):
            log(f"  {d}: Log für BMS {sorted(set(bms_all) - set(files))} fehlt – Tag übersprungen")
            continue
        per = {n: read_bms_log(p, tz) for n, p in files.items()}
        rows = merge_towers(per)
        for t, cells, _ in rows:
            h = t.replace(minute=0, second=0, microsecond=0)
            if until and h >= until:
                continue
            s = sorted(cells)
            n = len(s)
            med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
            vals = ((s[-1] - s[0]) * 1000, (s[0] - med) * 1000, s[0])
            a = acc.get(h)
            if a is None:
                acc[h] = [1] + [x for v in vals for x in (v, v, v)]
            else:
                a[0] += 1
                for k, v in enumerate(vals):
                    a[1 + 3 * k] += v
                    a[2 + 3 * k] = min(a[2 + 3 * k], v)
                    a[3 + 3 * k] = max(a[3 + 3 * k], v)
    res = {k: {} for k in KEYS}
    skipped = 0
    for h in sorted(acc):
        a = acc[h]
        if a[0] < min_samples:  # Stunde mit zu wenigen Messungen (Lücke)
            skipped += 1
            continue
        for k, key in enumerate(KEYS):
            nd = (4, 3) if key == "lowest" else (1, 1)
            res[key][h] = {"mean": round(a[1 + 3 * k] / a[0], nd[0]), "min": round(a[2 + 3 * k], nd[1]), "max": round(a[3 + 3 * k], nd[1])}
    return res, skipped, bms_all


# ----------------------------------------------------------------------------------------------------------
# Tagesarchiv für „Tag abspielen“ (gleiches Format wie archiv/akku_archiv.py)
# ----------------------------------------------------------------------------------------------------------
B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def enc_cells(cells_mv):
    out = []
    for v in cells_mv:
        x = max(0, min(4095, int(round(v)) - 2000))
        out.append(B64[x >> 6] + B64[x & 63])
    return "".join(out)


def bal_hex(words, ncells):
    """Logger: Wort w, Bit b (LSB) = Zelle w*16+b+1  →  Hex wie byd_hvs: Zeichen 0 = Zellen 1–4, MSB = niedrigste Zelle."""
    bits = [0] * ncells
    for w, x in enumerate(words):
        for b in range(16):
            c = w * 16 + b
            if c < ncells and x >> b & 1:
                bits[c] = 1
    if not any(bits):
        return ""
    bits += [0] * (-len(bits) % 4)
    return "".join("%x" % (bits[i] << 3 | bits[i + 1] << 2 | bits[i + 2] << 1 | bits[i + 3]) for i in range(0, len(bits), 4))


def archive(days, tz, out_dir, step=120, overwrite=False, log=print):
    """Schreibt je Tag JJJJMMTT.json + index.json. Tage, die schon HA-Daten im Archiv haben, bleiben (außer overwrite)."""
    os.makedirs(out_dir, exist_ok=True)
    idx_path = os.path.join(out_dir, "index.json")
    try:
        index = {e["day"]: e for e in json.load(open(idx_path, encoding="utf-8"))}
    except FileNotFoundError:
        index = {}
    except (OSError, ValueError, KeyError, TypeError) as err:  # nie einen unlesbaren Index durch einen neuen ersetzen (ab 1.1.3)
        raise SystemExit(f"{idx_path} ist nicht lesbar ({type(err).__name__}). Nichts wurde überschrieben – bitte aus einer Sicherung zurückholen.") from err
    bms_all = sorted({n for d in days.values() for n in d})
    written = skipped = 0
    for d in sorted(days):
        files = days[d]
        if set(files) != set(bms_all):
            continue
        if not overwrite and "ha" in str(index.get(d.isoformat(), {}).get("src", "")):
            skipped += 1
            continue
        per_bms = {n: read_bms_log(pth, tz) for n, pth in files.items()}
        rows = merge_towers(per_bms)
        if len(rows) < 30:
            continue
        meta = []
        for n in bms_all:
            r0 = per_bms[n][0]
            mods = r0[2].get("mods") or 1
            meta.append({"t": n, "modules": mods, "per": len(r0[1]) // mods, "cells": len(r0[1])})
        sec = {n: read_sec_log(pth.replace("_BYD_BMS%d.log" % n, "_BYD_BMS%d_SEC.log" % n), tz) for n, pth in files.items()}
        secs = {n: {int(t.timestamp() // step): w for t, w, _ in x} for n, x in sec.items()}
        uls = {n: {int(t.timestamp() // step): u for t, _, u in x if u is not None} for n, x in sec.items()}
        sp_max = sw_min = 0
        lo_all = 1e9
        W = {}
        for t, cells, ex in rows:
            c = sorted(cells)
            k = len(c)
            med = c[k // 2] if k % 2 else (c[k // 2 - 1] + c[k // 2]) / 2
            sp_max = max(sp_max, (c[-1] - c[0]) * 1000); sw_min = min(sw_min, (c[0] - med) * 1000); lo_all = min(lo_all, c[0] * 1000)
            key = int(t.timestamp() // step)
            w = W.get(key)
            W[key] = [(t, cells, ex), min(w[1], c[0] * 1000) if w else c[0] * 1000]
        keys = sorted(W)
        t0 = int(W[keys[0]][0][0].timestamp())
        multi = len(meta) > 1
        mods = [m["modules"] for m in meta]
        # Ladestand: bei einem Turm der Wert aus dem Log, bei mehreren das Mittel nach Modulzahl (im Log steht je BMS nur
        # der Ladestand seines Turms; bis 1.1.0 stand hier der von Turm 1)
        soc_of = (lambda ex: soc_mean([e.get("soc") for e in ex.get("tw", [])], mods)) if multi else (lambda ex: ex.get("soc"))
        # Temperaturen: bei mehreren Türmen die tiefste/höchste aller Türme (ab 1.1.2, bis 1.1.1 Turm 1), leer, wenn ein Turm
        # keinen Wert hat. Spannung u bleibt die von Turm 1 (welche Spannung die Anlage meldet, steht nicht im Log).
        t_of = (lambda ex, k, f: None if any(e.get(k) is None for e in ex.get("tw", [])) else f(e[k] for e in ex["tw"])) if multi \
            else (lambda ex, k, f: ex.get(k))
        o = {"v": 2 if multi else 1, "day": d.isoformat(), "step": step, "cells": sum(m["cells"] for m in meta), "per": meta[0]["per"], "t0": t0,
             "dt": [], "soc": [], "p": [], "u": [], "tmin": [], "tmax": [], "lo": [], "cv": [], "bal": []}
        if multi:
            o["towers"] = [{"t": m["t"], "modules": m["modules"], "per": m["per"]} for m in meta]
        tw = {"ts": [], "ul": []}  # ab 1.1.0, nur bei mehreren Türmen: Ladestand (%) und Link-Spannung (×10 V) je Turm
        socs = []
        for key in keys:
            (t, cells, ex), lo = W[key]
            o["dt"].append(int(t.timestamp()) - t0)
            soc = soc_of(ex)
            o["soc"].append(round(soc, 1) if soc is not None else None)
            if soc is not None:
                socs.append(soc)
            o["p"].append(int(round(ex["p"])) if ex.get("p") is not None else None)
            o["u"].append(int(round(ex["u"] * 10)) if ex.get("u") is not None else None)
            o["tmin"].append(t_of(ex, "tmin", min)); o["tmax"].append(t_of(ex, "tmax", max)); o["lo"].append(int(round(lo)))
            o["cv"].append(enc_cells([v * 1000 for v in cells]))
            bl = [bal_hex(secs[m["t"]].get(key, []), m["cells"]) for m in meta]
            o["bal"].append("|".join(bl) if multi else bl[0])
            if multi:
                tw["ts"].append([round(e["soc"], 1) if e.get("soc") is not None else None for e in ex.get("tw", [])])
                tw["ul"].append([int(round(uls[m["t"]][key] * 10)) if key in uls[m["t"]] else None for m in meta])
        for k, lst in tw.items():
            if any(v is not None for r in lst for v in r):
                o[k] = [r if len(r) == len(meta) else [None] * len(meta) for r in lst]
        socs_all = [v for v in (soc_of(ex) for _, _, ex in rows) if v is not None]
        with open(os.path.join(out_dir, d.strftime("%Y%m%d") + ".json"), "w", encoding="utf-8") as fh:
            json.dump(o, fh, separators=(",", ":"))
        index[d.isoformat()] = {"day": d.isoformat(), "n": len(keys), "socMin": min(socs_all) if socs_all else None,
                                "socMax": max(socs_all) if socs_all else None, "spMax": int(round(sp_max)), "lo": int(round(lo_all)),
                                "swMin": int(round(sw_min)), "src": "logger"}
        written += 1
    with open(idx_path, "w", encoding="utf-8") as fh:
        json.dump(sorted(index.values(), key=lambda e: e["day"]), fh, separators=(",", ":"))
    log(f"Archiv: {written} Tage geschrieben nach {out_dir}" + (f", {skipped} Tage mit HA-Daten übersprungen" if skipped else ""))


# ----------------------------------------------------------------------------------------------------------
# Kleiner WebSocket-Client (nur Standardbibliothek)
# ----------------------------------------------------------------------------------------------------------
class HAWebSocket:
    def __init__(self, url, token, timeout=60):
        u = urllib.parse.urlparse(url if "://" in url else "http://" + url)
        secure = u.scheme in ("https", "wss")
        host, port = u.hostname, u.port or (443 if secure else 80)
        path = (u.path.rstrip("/") or "") + "/api/websocket"
        raw = socket.create_connection((host, port), timeout=timeout)
        self.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=host) if secure else raw
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall((f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                           f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("Verbindung beim Handshake getrennt")
            buf += chunk
        head, self.buf = buf.split(b"\r\n\r\n", 1)
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise ConnectionError("kein WebSocket-Handshake: " + head.split(b"\r\n")[0].decode(errors="replace"))
        self.id = 0
        m = self.recv()
        if m.get("type") != "auth_required":
            raise ConnectionError(f"unerwartet: {m}")
        self.send({"type": "auth", "access_token": token})
        m = self.recv()
        if m.get("type") != "auth_ok":
            raise PermissionError("Anmeldung abgelehnt – Token prüfen")
        self.ha_version = m.get("ha_version", "?")

    def _exact(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(1 << 16)
            if not chunk:
                raise ConnectionError("Verbindung getrennt")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _frame(self, op, data):
        hdr = bytes([0x80 | op])
        n = len(data)
        if n < 126:
            hdr += bytes([0x80 | n])
        elif n < 65536:
            hdr += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            hdr += bytes([0x80 | 127]) + struct.pack(">Q", n)
        mask = os.urandom(4)
        self.sock.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def send(self, obj):
        self._frame(0x1, json.dumps(obj).encode())

    def recv(self):
        parts = []
        while True:
            b1, b2 = self._exact(2)
            op, n = b1 & 0x0F, b2 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._exact(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._exact(8))[0]
            mask = self._exact(4) if b2 & 0x80 else None
            data = self._exact(n)
            if mask:
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
            if op == 0x8:
                raise ConnectionError("Home Assistant hat die Verbindung geschlossen")
            if op == 0x9:
                self._frame(0xA, data)
                continue
            if op in (0x1, 0x2, 0x0):
                parts.append(data)
                if b1 & 0x80:
                    return json.loads(b"".join(parts))

    def call(self, **cmd):
        self.id += 1
        my = self.id
        self.send({"id": my, **cmd})
        while True:
            m = self.recv()
            if m.get("type") == "result" and m.get("id") == my:
                if not m.get("success"):
                    raise RuntimeError(f"{cmd.get('type')}: {m.get('error')}")
                return m.get("result")

    def close(self):
        try:
            self._frame(0x8, b"")
            self.sock.close()
        except OSError:
            pass


# ----------------------------------------------------------------------------------------------------------
def iso(h):
    return h.strftime("%Y-%m-%dT%H:%M:%S+00:00")


def ts(v):
    """Zeitstempel aus der Statistik-Antwort (ms seit 1970 oder ISO-Text, je nach HA-Version) → UTC-datetime."""
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v / 1000, timezone.utc)
    return datetime.fromisoformat(str(v).replace("Z", "+00:00")).astimezone(timezone.utc)


def read_token(args):
    if args.token_file:
        with open(os.path.expanduser(args.token_file), encoding="utf-8") as fh:
            return fh.read().strip()
    tok = os.environ.get("HA_TOKEN", "").strip()
    if not tok:
        sys.exit("Kein Token: --token-file <datei> angeben oder Umgebungsvariable HA_TOKEN setzen.")
    return tok


def main():
    ap = argparse.ArgumentParser(description="BYD-Logger-Tageslogs in die Langzeitstatistik von Home Assistant übernehmen "
                                             "(nur Stunden vor dem Anlegen der Sensoren; ohne --apply nur Probelauf).")
    ap.add_argument("--logs", required=True, help="Ordner mit YYYYMMDD_BYD_BMS1.log (…_BMS2.log, …_BMS3.log)")
    ap.add_argument("--url", default="http://homeassistant.local:8123", help="Adresse von Home Assistant")
    ap.add_argument("--token-file", help="Datei mit dem langlebigen Zugriffstoken (sonst Umgebungsvariable HA_TOKEN)")
    ap.add_argument("--tz", help="Zeitzone der Log-Zeiten (Standard: Zeitzone von Home Assistant, offline Europe/Vienna)")
    ap.add_argument("--bms", help="nur diese BMS/Türme, z. B. 1 oder 1,2 (Standard: alle gefundenen)")
    ap.add_argument("--von", help="erster Tag JJJJ-MM-TT")
    ap.add_argument("--bis", help="letzter Tag JJJJ-MM-TT")
    ap.add_argument("--spread", default=DEFAULT_IDS["spread"], help="Sensor Spreizung (leer = auslassen)")
    ap.add_argument("--weak", default=DEFAULT_IDS["weak"], help="Sensor schwächste Zelle (leer = auslassen)")
    ap.add_argument("--lowest", default=DEFAULT_IDS["lowest"], help="Sensor tiefste Zellspannung (leer = auslassen)")
    ap.add_argument("--min-samples", type=int, default=30, help="mindestens so viele Messungen je Stunde (Standard 30)")
    ap.add_argument("--overwrite", action="store_true", help="schon vorhandene Stunden vor dem Anlegen des Sensors ersetzen")
    ap.add_argument("--apply", action="store_true", help="wirklich schreiben (ohne: Probelauf)")
    ap.add_argument("--offline", action="store_true", help="nur Logs auswerten, keine Verbindung zu HA")
    ap.add_argument("--export", help="berechnete Stundenwerte zusätzlich als JSON speichern")
    ap.add_argument("--archiv", help="zusätzlich Tagesarchiv für „Tag abspielen“ in diesen Ordner schreiben "
                                     "(danach nach /config/byd_hvs_logger/archiv kopieren)")
    ap.add_argument("--version", action="version", version=VERSION)
    args = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):  # Windows-Konsole (cp1252): Sonderzeichen nicht abstürzen lassen
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass

    if not os.path.isdir(args.logs):
        sys.exit(f"Ordner nicht gefunden: {args.logs}")
    ids = {"spread": args.spread.strip(), "weak": args.weak.strip(), "lowest": args.lowest.strip()}
    bms = {int(x) for x in args.bms.split(",")} if args.bms else None
    d_from = date.fromisoformat(args.von) if args.von else None
    d_to = date.fromisoformat(args.bis) if args.bis else None

    token = None if args.offline else read_token(args)

    def connect():
        try:
            return HAWebSocket(args.url, token)
        except (OSError, ConnectionError, PermissionError) as e:
            sys.exit(f"Keine Verbindung zu {args.url}: {e}")

    ha = None if args.offline else connect()
    t_start = datetime.now()
    try:
        cfg = ha.call(type="get_config") if ha else {}
        tzname = args.tz or cfg.get("time_zone") or "Europe/Vienna"
        try:
            tz = ZoneInfo(tzname)
        except Exception:
            sys.exit(f"Zeitzone {tzname} unbekannt (unter Windows: pip install tzdata)")
        print(f"byd_log_import {VERSION} · Logs: {args.logs} · Zeitzone der Logs: {tzname}"
              + (f" · Home Assistant {ha.ha_version}" if ha else " · offline"))

        # --- Grenze je Sensor: Anlegen in der Registry, auf die volle Stunde abgerundet ---
        now_h = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
        cut, meta = {}, {}
        if ha:
            for key, sid in ids.items():
                if not sid:
                    continue
                try:
                    reg = ha.call(type="config/entity_registry/get", entity_id=sid)
                except RuntimeError:
                    sys.exit(f"{sid} gibt es nicht. Erst die Sensoren aus dem Paket anlegen (helfer/), "
                             f"mindestens eine volle Stunde laufen lassen, dann importieren.")
                md = ha.call(type="recorder/get_statistics_metadata", statistic_ids=[sid])
                if not md:
                    sys.exit(f"{sid} hat noch keine Langzeitstatistik (state_class measurement? schon eine volle Stunde alt?).")
                meta[key] = md[0]
                created = reg.get("created_at")
                if created:
                    c = datetime.fromtimestamp(created, timezone.utc).replace(minute=0, second=0, microsecond=0)
                else:  # ältere HA-Versionen ohne created_at: erste vorhandene Statistikstunde
                    first = ha.call(type="recorder/statistics_during_period", start_time="2000-01-01T00:00:00+00:00",
                                    period="month", statistic_ids=[sid], types=["mean"]).get(sid) or []
                    c = ts(first[0]["start"]) if first else now_h
                    print(f"  Hinweis: Registry ohne created_at – Grenze = erste Statistik {iso(c)}")
                cut[key] = min(c, now_h)
                unit = md[0].get("statistics_unit_of_measurement")
                want = "V" if key == "lowest" else "mV"
                if unit not in ("V", "mV"):
                    sys.exit(f"{sid}: Einheit {unit!r} – erwartet V oder mV")
                if unit != want:
                    print(f"  Hinweis: {sid} speichert in {unit}, Werte werden umgerechnet")
        until = max(cut.values()) if cut else now_h

        # --- Logs auswerten (dauert; Verbindung so lange trennen, HA beendet sonst stille Verbindungen) ---
        if ha:
            ha.close()
            ha = None
        days = find_logs(args.logs, bms, d_from, d_to)
        if not days:
            sys.exit("Keine Dateien YYYYMMDD_BYD_BMS<n>.log gefunden.")
        print(f"Lese {sum(len(v) for v in days.values())} Logdateien ({min(days)} … {max(days)}) …")
        res, skipped, bms_all = hourly(days, tz, args.min_samples, until=until, log=print)
        print(f"BMS/Türme: {', '.join(map(str, bms_all))} · Stunden mit Werten: {len(res['spread'])}"
              + (f" · {skipped} Stunden mit < {args.min_samples} Messungen ausgelassen" if skipped else ""))
        if args.archiv:
            archive(days, tz, args.archiv, overwrite=args.overwrite)
        if args.export:
            with open(args.export, "w", encoding="utf-8") as fh:
                json.dump({k: [{"start": iso(h), **v} for h, v in sorted(res[k].items())] for k in KEYS}, fh)
            print(f"Stundenwerte gespeichert: {args.export}")
        print(f"Auswertung fertig nach {(datetime.now() - t_start).seconds} s")
        if args.offline:
            return
        ha = connect()

        # --- je Sensor: vorhandene Stunden, Vergleich, Import ---
        total = 0
        for key, sid in ids.items():
            if not sid:
                continue
            rows = {h: v for h, v in res[key].items() if h < cut[key]}
            if not rows:
                print(f"\n{sid}: keine Log-Stunden vor {iso(cut[key])} – nichts zu tun")
                continue
            first = min(rows)
            have = ha.call(type="recorder/statistics_during_period", start_time=iso(first), end_time=iso(cut[key]),
                           period="hour", statistic_ids=[sid], types=["mean", "min", "max"]).get(sid) or []
            have = {ts(x["start"]): x for x in have}
            unit = meta[key].get("statistics_unit_of_measurement")
            f = 1.0
            if key == "lowest" and unit == "mV":
                f = 1000.0
            elif key != "lowest" and unit == "V":
                f = 0.001
            todo = sorted(h for h in rows if args.overwrite or h not in have)
            both = [h for h in rows if h in have and have[h].get("mean") is not None]
            print(f"\n{sid} – {LABEL[key]}")
            print(f"  Grenze (Sensor angelegt): {iso(cut[key])}")
            print(f"  Log-Stunden davor: {len(rows)} ({iso(first)} … {iso(max(rows))})")
            if both:
                # Vergleich Log ↔ HA: mittlere und größte Abweichung des Stundenmittels, Stunden über Rundungsgenauigkeit
                dev = sorted(((abs(rows[h]["mean"] * f - have[h]["mean"]), h) for h in both), reverse=True)
                tol = 0.0006 if unit == "V" else 0.06
                over = [x for x in dev if x[0] > tol]
                print(f"  schon in HA: {len(both)} · Abweichung Log ↔ HA im Mittel {sum(d for d, _ in dev) / len(dev):.3g} {unit}, "
                      f"höchstens {dev[0][0]:.3g} {unit} · {len(over)} Stunden über Rundung")
                for d, h in over[:5]:
                    print(f"    {iso(h)}: Log {rows[h]['mean'] * f:.4g} · HA {have[h]['mean']:.4g} {unit}")
            else:
                print("  schon in HA: 0")
            print(f"  {'zu ersetzen' if args.overwrite else 'neu'}: {len(todo)}"
                  + (f" ({iso(todo[0])} … {iso(todo[-1])})" if todo else ""))
            if 0 < len(todo) <= 10:
                print("    " + ", ".join(iso(h) for h in todo))
            if not todo or not args.apply:
                continue
            m = meta[key]
            md = {"source": "recorder", "statistic_id": sid, "name": None, "unit_of_measurement": unit,
                  "has_mean": m.get("has_mean", True), "has_sum": False}
            for opt in ("mean_type", "unit_class"):  # je nach HA-Version vorhanden
                if opt in m:
                    md[opt] = m[opt]
            stats = [{"start": iso(h), **{k: round(v * f, 6) for k, v in rows[h].items()}} for h in todo]
            for i in range(0, len(stats), 500):
                ha.call(type="recorder/import_statistics", metadata=md, stats=stats[i:i + 500])
            total += len(stats)
            print(f"  → {len(stats)} Stunden geschrieben")
        if args.apply:
            print(f"\nFertig: {total} Stunden importiert.")
        else:
            print("\nProbelauf – nichts geschrieben. Mit --apply übernehmen.")
    finally:
        if ha:
            ha.close()


if __name__ == "__main__":
    main()
