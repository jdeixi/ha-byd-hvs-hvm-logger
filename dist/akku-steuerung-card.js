/*
 * Akku-Steuerung für Home Assistant (Fronius GEN24 + BYD)
 * Die Karte stellt nur Helfer ein (Modus, Leistung, Ziel, Höchstdauer). Das Schalten der Register
 * übernimmt die Automation „Akku: Steuerung“ – sie stellt bei Ziel oder Zeitablauf selbst auf Automatik zurück.
 * Zeigt zusätzlich, was der Wechselrichter tatsächlich gerade tut (aus den Steuerregistern).
 * Bedienen dürfen nur Admins (abschaltbar mit admin_only: false); alle anderen sehen nur den Zustand.
 *
 * Optional brake: true (oder { mode, start, release, min_power, limit, active, cell_max, cell_max_no }) zeigt den Teil
 * „Lade-Bremse“ (Automation „Akku – Lade-Bremse“): Stufe Aus/Nur beobachten/Aktiv, Schwellen, Status, letzte Eingriffe.
 * Ohne brake bleibt die Karte wie bisher (z. B. im Energiefluss-Popup).
 * Zur Lade-Bremse gehört die Kalibrierhilfe (Automation „Lade-Bremse · Kalibrierhilfe“): eigene Stufe, Status, letzter
 * vollständiger Durchgang. Erscheint nur, wenn ihr Helfer existiert; brake: { calibration: false } blendet sie aus,
 * brake: { calibration: { mode, active, last, cell_min, bms } } setzt andere Helfer; bms = Sensor „letzte Kalibrierung
 * laut BMS“ aus dem Paketteil bmslog (Standard sensor.akku_letzte_kalibrierung_bms, erscheint nur, wenn er existiert).
 * Ebenso die Entlade-Bremse (Automation „Entlade-Bremse“): hebt am Entladeende die Notstromreserve an, wenn die tiefste
 * Zelle unter die Schwelle fällt. brake: { discharge: false } blendet sie aus, brake: { discharge: { mode, active, memo,
 * cell_min } } setzt andere Helfer.
 * Ebenso „Sanftes Netzladen“ (Automation „Sanftes Netzladen“): senkt beim Laden aus dem Netz die Leistung in zwei Stufen,
 * bevor die höchste Zelle am Ende steil ansteigt. brake: { grid: false } blendet es aus, brake: { grid: { mode, memo } } setzt
 * andere Helfer (höchste Zelle wie bei der Lade-Bremse).
 *
 * Leistungen stehen zusätzlich als C-Rate in Klammern, bezogen auf die Nennkapazität: „2,2 kW (0,17 C)“.
 *   capacity_kwh: 12.8       # Nennkapazität; ohne: aus sensor.byd_battery_type × byd_modules × byd_towers (HVS 2,56 / HVM 2,76 kWh je Modul)
 *   soh_entity: sensor.byd_state_of_health   # für den Tooltip „bezogen auf Restkapazität“
 *   c_rate: false            # C-Angabe ausblenden
 *   eta: false               # geschätzte Uhrzeit ausblenden (sonst wie im Energiefluss: „voll ~18:40“, bei „Laden aus Netz“
 *                            # „80 % ~18:10“, beim Entladen „reicht bis ~06:30“ bis zur Reserve)
 *   reserve: 5               # Reserve in % für „reicht bis“ (oder reserve_entity: Sensor mit der Reserve)
 *   night: { forecast_factor: 1 }   # „reicht bis“ beim Entladen genauer: Verbrauch je Stunde (Median der letzten 14 Tage wie
 *                            # in der Sonnen-Vorschau) und die Solarprognose der Energie-Einstellungen statt der jetzigen
 *                            # Leistung; reicht der Akku bis die PV den Verbrauch deckt: „reicht bis zur Sonne (~08:40,
 *                            # noch 12 %)“. kWh je Prozent lernt die Karte aus den letzten Nächten. forecast_factor
 *                            # skaliert die Prognose (z. B. 0.8, wenn sie im Winter zu hoch liegt); night: false = wie bisher
 *   language: auto           # Sprache der Karte: auto (= HA) oder de, en, it, fr, es, pt, cs, pl, sl, hr, sk, nl
 *   compact: true            # kurz: Kopf (Ladestand, Status, Modus-Knöpfe) und je Automatik ein Chip mit Stufe; ein Chip
 *                            # öffnet das Fenster „Automatiken“ mit allen Teilen; Regler erst bei „Laden aus Netz“
 *                            # (Helfer-Werte wie „Automatik“ bleiben in HA deutsch, nur die Anzeige wird übersetzt)
 *   review: true             # „Rückblick“ (Standard nur mit compact: true, dort oben im Fenster „Automatiken“): je Automatik
 *                            # aus dem Logbuch, an wie vielen Tagen sie eingegriffen hat bzw. im Modus „Nur beobachten“
 *                            # eingegriffen hätte, Warnungen und die letzte Meldung. review: { days: 10 } = Zeitraum (HA hebt
 *                            # das Logbuch so lange auf wie der Recorder, Standard 10 Tage); review: false = aus
 *
 * Laden & Halten (Automation „Akku Laden & Halten“): erscheint, sobald der Schalter-Helfer existiert. Auf das Ziel laden
 * und bis „Halten bis“ über die Notstromreserve des Wechselrichters halten; bei Stromausfall gibt der Wechselrichter frei.
 *   hold: false              # ausblenden
 *   hold: { switch, until, before, reserve, backup, grid_charge, values, block, block_marker }   # andere Helfer/Entitäten; reserve = Notstromreserve,
 *                            # block/block_marker = Ladesperre (Modul nachrüsten)
 * Zeitplan (Automation „Zeitplan“): erscheint, sobald input_select.akku_zeitplan existiert – Stufe, Zeitfenster mit Wochentagen
 * anlegen und ändern; startet Laden & Halten zur Uhrzeit.  schedule: false blendet ihn aus, schedule: { mode, plan, memo } setzt andere Helfer.
 * Eigenverbrauch: erscheint mit fronius_modbus und Web-Zugang – „Automatisch“ (0 W am Einspeisezähler) oder eigener Zielwert von
 * 0 bis 200 W Einspeisung. Braucht keine Automation. Standard nur mit compact: true; self_consumption: true/false schaltet ihn ein/aus,
 * self_consumption: { mode, target } setzt andere Entitäten (mode = Auswahl auto/manual, target = Zahl „Ziel-Einspeisung“; sonst gesucht).
 * Lastspitzen (Automationen „Lastspitzen“ und „Spitzen kappen und Einspeisen“): erscheint, sobald input_select.akku_lastspitzen existiert –
 * höchste Viertelstunde je Monat, Netzladen begrenzen, Spitzen kappen.  peaks: false blendet es aus, peaks: { mode, values, months, memo }
 * setzt andere Helfer. Einspeisen: erscheint, sobald input_select.akku_einspeisen existiert; feed_in: false bzw. { mode, values, memo }.
 * Vollladen-Wächter (Automation „Vollladen-Wächter“): erscheint, sobald input_select.akku_vollladen existiert – Stufe
 * Aus / Erinnern / Aktiv, zuletzt voll, fällig ab.  full: false blendet ihn aus, full: { mode, last, days, active } setzt andere Helfer.
 * Reserve nachführen (Automation „Reserve nachführen“): erscheint, sobald input_select.akku_reserve_nachfuhren existiert –
 * Stufe, Startwert, Untergrenze, Status (hält bei … seit …, noch ~N Tage bis zur Untergrenze).  reserve_follow: false blendet
 * es aus, reserve_follow: { mode, start, floor, memo, reserve } setzt andere Helfer (reserve = Reserve/Mindest-Ladestand des
 * Wechselrichters, sonst gesucht wie bei Laden & Halten).
 *                            # (sonst gesucht: number.…notstromreserve / …backup_reserve), backup = Binärsensor Notstrom
 *                            # (sonst gesucht: binary_sensor.…backup_modus / …backup_mode), grid_charge: false = nur halten
 *                            # (gilt, solange die Feineinstellungen im Helfer values nichts anderes sagen)
 * Feineinstellungen: aufklappbar am Ende von Laden & Halten, Vollladen, Reserve nachführen, Sanftes Netzladen, Entlade-Bremse,
 * Kalibrierhilfe und Einspeisen – Werte, die sonst nur in der Automation stehen (Prüfzeit, Leistungen, Spannungen, Tage …). Nur für
 * Admins; die Karte liest Eingaben und Helfer aus der Automation (Blueprints ab Paket 1.23.0) und schreibt den JSON-Helfer
 * input_text.akku_…_werte. Ohne Eintrag dort gilt die Eingabe der Automation.
 */
const AKS_BRAKE = { mode: "input_select.akku_lade_bremse", start: "input_number.akku_bremse_start", release: "input_number.akku_bremse_freigabe",
  min_power: "input_number.akku_bremse_mindestleistung", limit: "input_number.akku_bremse_grenze", active: "input_boolean.akku_bremse_eingriff",
  cell_max: "sensor.akku_hochste_zellspannung", cell_max_no: "sensor.byd_tower_1_voltage_max_cell_no" };
// Kalibrierhilfe (Teil der Lade-Bremse)
const AKS_CAL = { mode: "input_select.akku_kalibrierhilfe", active: "input_boolean.akku_kalibrierhilfe_eingriff",
  last: "input_datetime.akku_kalibrierhilfe_zuletzt", cell_min: "sensor.akku_tiefste_zellspannung", bms: "sensor.akku_letzte_kalibrierung_bms" };
// Entlade-Bremse (Teil der Lade-Bremse, Automation fronius_akku_entlade_bremse): Stufe, Eingriff, Merker der Reserve
const AKS_DIS = { mode: "input_select.akku_entlade_bremse", active: "input_boolean.akku_entlade_bremse_eingriff",
  memo: "input_text.akku_entlade_bremse_merker", cell_min: "sensor.akku_tiefste_zellspannung" };
// Sanftes Netzladen (Automation fronius_akku_netzladen_sanft): Stufe, Merker der erreichten Stufe {s, p, t}
const AKS_GRID = { mode: "input_select.akku_netzladen_sanft", memo: "input_text.akku_netzladen_sanft_merker" };
// Laden & Halten: Schalter, Ende, gemerkte Reserve (Notstromreserve und Notstrom-Sensor werden gesucht, wenn nicht gesetzt)
const AKS_HOLD = { switch: "input_boolean.akku_laden_halten", until: "input_datetime.akku_halten_bis", before: "input_number.akku_halten_reserve_vorher",
  reserve: null, backup: null, grid_charge: true, values: "input_text.akku_halten_werte",
  // Ladesperre beim Halten (Modul nachrüsten, Automation fronius_akku_ladesperre): Schalter und Merker
  block: "input_boolean.akku_halten_ladesperre", block_marker: "input_boolean.akku_ladesperre_eingriff" };
// Vollladen-Wächter (Automation fronius_akku_vollladen): Stufe, zuletzt voll, Abstand in Tagen, Eingriffs-Merker,
// „aussetzen bis“ (Knopf „Diese Nacht aussetzen“, ab Paket 1.26.0; fehlt der Helfer, gibt es den Knopf nicht)
const AKS_FULL = { mode: "input_select.akku_vollladen", last: "input_datetime.akku_zuletzt_voll", days: "input_number.akku_vollladen_tage",
  active: "input_boolean.akku_vollladen_eingriff", skip: "input_datetime.akku_vollladen_aussetzen" };
// Reserve nachführen (Automation akku_reserve_nachfuehren): Stufe, Startwert, Untergrenze, Merker {m, v, g, s, q}
const AKS_RES = { mode: "input_select.akku_reserve_nachfuhren", start: "input_number.akku_reserve_start",
  floor: "input_number.akku_reserve_untergrenze", memo: "input_text.akku_reserve_merker", reserve: null };
// Zeitplan (Automation fronius_akku_zeitplan): Stufe, Zeiten „23:00-05:00 60 1234567; …“, Merker {t, e, s, w}
const AKS_PLAN = { mode: "input_select.akku_zeitplan", plan: "input_text.akku_zeitplan_zeiten", memo: "input_text.akku_zeitplan_merker" };
// Lastspitzen und Einspeisen (Automationen fronius_akku_lastspitzen, fronius_akku_netzziel): Stufe, Einstellungen (JSON), Monatsspitzen
// „2612:4.91:021745 …“ (JJMM:kW:TTHHMM), Merker mit dem gesetzten Zielwert {w}. Vorgaben (def) wie in den Automationen
const AKS_PEAK = { mode: "input_select.akku_lastspitzen", values: "input_text.akku_lastspitzen_werte", months: "input_text.akku_lastspitzen_monate",
  memo: "input_text.akku_netzziel_merker" };
const AKS_FEED = { mode: "input_select.akku_einspeisen", values: "input_text.akku_einspeisen_werte", memo: "input_text.akku_netzziel_merker" };
// Winter-Schonung (Automation fronius_akku_winter_schonung, ab Paket 1.26.0): Stufe, Merker {a seit, s an|beob|aus|fertig, w Grund, t, e, z, g},
// Feineinstellungen (u Zelle, s Ladestand, h Stunden, z Ziel, d Halten) – startet Laden & Halten, schreibt nie in den Wechselrichter
const AKS_WIN = { mode: "input_select.akku_winter_schonung", memo: "input_text.akku_winter_schonung_merker", values: "input_text.akku_winter_schonung_werte",
  cell_min: "sensor.akku_tiefste_zellspannung" };
const AKS_XDEF = { peaks: { l: 2000, la: 1, ka: 0, k: [[24, 500], [15, 1200], [10, 1900]], m: [1, 2, 3, 10, 11, 12] },
  feed_in: { a: "20:00", e: "23:00", p: 1500, s: 45, m: [5, 6, 7, 8] }, winter: { u: 3.0, s: 5, h: 6, z: 10, d: 24 } };
// Feineinstellungen: Werte, die sonst nur in der Automation stehen. Je Funktion [Schlüssel im JSON-Helfer der Automation, Eingabe des
// Blueprints (Variable <eingabe>_in), Art n/t/b, min, max, Schritt, Einheit, { hint, sub, zero }] – Bereiche wie die Selektoren der Blueprints;
// die Automation begrenzt selbst noch einmal. Einspeisen: Schlüssel v im Helfer seiner übrigen Werte
const AKS_FINE = {
  hold: [["n", "grid_charge", "b", 0, 1, 1, "", { sub: 1 }], ["t", "max_days", "n", 1, 14, 1, "d"]],
  full: [["u", "check_time", "t"], ["p", "charge_power", "n", 300, 12800, 100, "W"], ["w", "taper_voltage", "n", 3.35, 3.6, 0.005, "V"], ["q", "taper_power", "n", 100, 5000, 100, "W"],
    ["v", "cutoff_voltage", "n", 3.5, 3.75, 0.005, "V", { hint: 1 }], ["h", "max_hours", "n", 1, 12, 0.5, "h"], ["n", "retry_days", "n", 1, 14, 1, "d"]],
  res: [["a", "margin", "n", 1, 1.5, 0.5, "%"], ["m", "confirm_minutes", "n", 0, 60, 5, "min"]],
  gr: [["u", "stage1_voltage", "n", 3.35, 3.5, 0.005, "V"], ["p", "stage1_power", "n", 100, 12800, 50, "W"], ["v", "stage2_voltage", "n", 3.35, 3.55, 0.005, "V"],
    ["q", "stage2_power", "n", 100, 12800, 50, "W"], ["m", "hint_minutes", "n", 0, 180, 5, "min", { zero: "off" }]],
  dis: [["u", "stop_voltage", "n", 2.9, 3.2, 0.01, "V"], ["s", "max_soc", "n", 5, 50, 1, "%"], ["l", "exception_days", "n", 0, 90, 1, "d", { zero: "never" }]],
  cal: [["a", "start_time", "t"], ["e", "end_time", "t"], ["s", "start_soc", "n", 5, 60, 1, "%"], ["i", "current_per_tower", "n", 0.5, 1.9, 0.1, "A", { hint: 1 }],
    ["f", "stop_voltage", "n", 3.0, 3.25, 0.005, "V", { hint: 1 }], ["t", "min_days", "n", 0, 30, 1, "d"]],
  feed_in: [["v", "forecast_min", "n", 0, 200, 1, "kWh"]], // nicht „k“: das sind bei den Lastspitzen die Stufen
  winter: [["u", "cell_voltage", "n", 2.9, 3.2, 0.01, "V"], ["s", "max_soc", "n", 3, 15, 1, "%"], ["h", "low_hours", "n", 1, 48, 1, "h"],
    ["z", "target", "n", 10, 30, 5, "%"], ["d", "hold_hours", "n", 2, 72, 1, "h"]],
};
// Seite „Steuerung“: Abschnitt und Statuszeile je Funktion, Gruppen der Liste mit Zeichen, wer wem den Vortritt lässt (wie in den Automationen geprüft)
const AKS_FN = { charge: [".seg"], hold: [".hold", ".hst"], zp: [".zp", ".zst"], full: [".full", ".fst"], res: [".res", ".rst"], brk: [".brk", ".bst"], gr: [".bgrid", ".gst"], dis: [".bdis", ".dst"],
  cal: [".bcal:not(.bdis):not(.bgrid)", ".cst"], eig: [".eig", ".est"], peaks: [".x-peaks", ".xst"], feed_in: [".x-feed_in", ".xst"], winter: [".x-winter", ".xst"], rev: [".rev"] };
const AKS_GRP = { load: ['<path d="M11 2L4 12h5l-1 6 7-10h-5z"/>', ["charge", "hold", "zp", "full"]], reserve: ['<rect x="5" y="4" width="10" height="14" rx="2"/><path d="M8 2h4M5 12h10"/>', ["res"]],
  cells: ['<path d="M10 2l7 3v5c0 4-3 7-7 8-4-1-7-4-7-8V5z"/>', ["brk", "gr", "dis", "cal", "winter"]], grid: ['<path d="M3 7h13l-3-3M17 13H4l3 3"/>', ["eig", "peaks", "feed_in"]], rev: ["", ["rev"]] };
const AKS_YIELD = { zp: ["full"], full: ["hold"], res: ["charge", "hold", "dis", "cal"], brk: ["charge"], dis: ["charge", "hold", "cal"], cal: ["charge", "hold", "brk"], peaks: ["hold", "eig", "feed_in"], feed_in: ["charge", "hold", "eig"],
  winter: ["charge", "hold", "full", "cal"] };
const AKS_USES = { zp: ["hold"], winter: ["hold"], hold: ["charge"], full: ["charge"] }, AKS_SLOW = { gr: ["charge"], peaks: ["charge"] };
const AKS_STG = ":is(.zseg, .fseg, .rseg, .bseg, .cseg)"; // Stufen-Knöpfe einer Funktion
const aksCap = (t) => t.charAt(0).toUpperCase() + t.slice(1);
const AKS_VERSION = "0.25.0";
// Rückblick: Logbuch-Meldungen der Automationen (Wortlaut der Blueprints, deutsch und englisch) einordnen – Warnung, „hätte“ (Nur beobachten),
// Eingriff je Automatik; alles andere (gelöst, aufgeräumt, eingeschaltet, nichts zu tun, „anderweitig umgestellt“ – das
// meldet die Lade-Bremse auch beim gewöhnlichen Wechsel auf „Laden aus Netz“ …) zählt nicht. Vollladen: zusätzlich Tage,
// an denen sein Eingriffs-Merker an war (Start und Ende meldet er nur als Benachrichtigung)
const AKS_REV = {
  warn: /ließ sich nicht|^Achtung|could not be set|^Warning/i,
  would: /nur beobachtet|observed only/i,
  did: { full: /Ladeleistung auf \d+ W gesenkt|^beendet:|charging power lowered to \d+ W|^ended:/, res: /^(senkt Reserve|hält ab jetzt|Reserve (wieder )?auf den Startwert|lowers reserve|holding from now on|Reserve (back )?to the start value)/,
    brk: /^(bremst|brakes)\b/, gr: /^(senkt|lowers)\b/, cal: /^(begrenzt|limits)\b/, dis: /^(bremst|brakes):/, zp: /^(startet|starts):/,
    peaks: /^(begrenzt das|holt|limits|draws)\b/, feed_in: /^(speist|feeds)\b/, winter: /^(startet|starts):/ },
};
// Prüfstand: Logbuch je Automatik einmal einordnen (beim Laden, nicht bei jedem Auffrischen). Je Funktion: did/would/warn = [{t, m}]
// (Zeit in ms, Meldung), last = letzte gezählte Meldung, sw = Stufenwechsel [{t, s}]
function aksRevScan(rows, defs, from) {
  const at = (e) => (typeof e.when === "number" ? e.when * 1000 : Date.parse(e.when)), out = {};
  for (const d of defs) {
    const R = { did: [], would: [], warn: [], last: null, sw: [] };
    for (const e of rows) {
      const t = at(e);
      if (!(t >= from)) continue;
      if (d.on && e.entity_id === d.on) { if (e.state === "on") R.did.push({ t }); continue; }
      if (e.entity_id !== d.mode) continue;
      if (!e.message) { if (e.state != null) R.sw.push({ t, s: e.state }); continue; }
      const m = String(e.message), kind = AKS_REV.warn.test(m) ? "warn" : AKS_REV.would.test(m) ? "would" : AKS_REV.did[d.k] && AKS_REV.did[d.k].test(m) ? "did" : "";
      if (kind) { R[kind].push({ t, m }); R.last = { t, m }; }
    }
    out[d.k] = R;
  }
  return out;
}
const aksDay = (ms) => { const d = new Date(ms); return d.getFullYear() * 10000 + d.getMonth() * 100 + d.getDate(); };
// „würde“-Reserve aus der Meldung (Reserve nachführen, Entlade-Bremse): „40 → 39 %“ bzw. „Startwert 40 %“ / „start value 40 %“
const aksRevRes = (m) => { const x = /(\d+)\s*→\s*(\d+)\s*%/.exec(m) || /(?:Startwert|start value)\s+(\d+)\s*%/.exec(m); return x ? Number(x[2] || x[1]) : null; };
// Fahrplan: Ladestand alle 5 min fortschreiben (rein, ohne Karte). o = { now, soc, res (Reserve ohne Plan), cap (kWh je 100 %, fürs Laden,
// wie der Hinweis zur Höchstdauer), k100 (kWh je 100 % beim Entladen, aus dem Verlauf), prof[24] (kW je Stunde) | null, pv Map(Stundenbeginn → kW) | null,
// hours, plan { target, until, p (W), dur (h), net (aus dem Netz laden) } | null }. Wie Laden & Halten: liegt der Ladestand unter dem Ziel und
// darf aus dem Netz geladen werden, lädt die Akku-Steuerung mit p bis zum Ziel oder bis zur Höchstdauer; gehalten wird bei
// max(5, min(Ziel, Ladestand beim Laden-Ende)), PV darf darüber laden. Ohne Profil: nur Laden und Halten, danach keine Prognose.
// Ergebnis: pts [[t, %]], kwh (aus dem Netz), h (Ladedauer bis zum Ziel), reach (Ziel erreicht), stop (Höchstdauer vorher um),
// out { t, sun } (nach dem Plan: Reserve erreicht bzw. die Sonne deckt wieder den Verbrauch)
function aksFpSim(o) {
  const step = 300e3, hh = step / 3600e3, end = o.now + (o.hours || 24) * 3600e3, P = o.plan, pts = [[o.now, o.soc]];
  const keep = (v) => Math.max(o.res, Math.max(5, Math.min(P.target, Math.floor(v))));
  let x = o.soc, kwh = 0, reach = null, stop = null, out = null, dark = false;
  let charging = !!(P && P.net && o.soc < P.target - 0.5 && o.cap > 0 && P.p > 0), floor = P && !charging ? keep(o.soc) : o.res;
  const chEnd = charging ? o.now + Math.max(0, P.dur || 0) * 3600e3 : 0;
  for (let t = o.now; t < end; t += step) {
    const h0 = Math.floor(t / 3600e3) * 3600e3, sun = o.pv ? o.pv.get(h0) || 0 : 0, load = o.prof ? o.prof[new Date(t).getHours()] : null, inPlan = !!P && t < P.until;
    if (inPlan && charging) {
      const add = Math.min(P.target - x, ((P.p / 1000) * hh / o.cap) * 100);
      x += add; kwh += (add / 100) * o.cap;
      if (x >= P.target - 0.01) { charging = false; reach = t + step; floor = keep(x); }
      else if (t + step >= chEnd) { charging = false; stop = t + step; floor = keep(x); }
    } else if (load != null && o.k100 > 0) {
      const net = load - sun, f = inPlan ? floor : o.res;
      if (net > 0) { if (x > f) x = Math.max(f, x - ((net * hh) / o.k100) * 100); }
      else x = Math.min(100, x + ((-net * hh * 0.9) / o.k100) * 100);
      if (!inPlan && !out) {
        if (sun < 0.05) dark = true;
        if (dark && sun > 0.05 && net <= 0.05) out = { t, sun: true };
        else if (net > 0 && x <= o.res + 0.3) out = { t: t + step, sun: false };
      }
    } else if (!inPlan) break;
    pts.push([t + step, x]);
  }
  return { pts, kwh, h: P && P.p > 0 && o.cap > 0 ? Math.max(0, ((P.target - o.soc) / 100) * o.cap / (P.p / 1000)) : 0, reach, stop, out };
}
const AKS_KWH = { HVS: 2.56, HVM: 2.76, LVS: 4.0 }; // Modulkapazität je BYD-Typ
const AKS_MODES = [ // Werte des Helfers (nicht übersetzen – die Automation prüft darauf); Anzeige über _t("mode.…")
  ["Automatik", "Automatik"],
  ["Laden aus Netz", "Laden aus Netz"],
  ["Entladen", "Entladen"],
];
// I18N-START (von tools/i18n_merge.py erzeugt – Texte nur in akku-steuerung.i18n.json ändern)
const AKS_I18N = {
  "de":{"title":"Akku-Steuerung","aria.mode":"Modus","btn.start":"Starten","btn.cancel":"Abbrechen","btn.stop":"Jetzt beenden","btn.reset":"Zurücksetzen","brake.title":"Lade-Bremse","brake.confirm":"Aktiv: Sobald eine Zelle beim Laden den Startwert erreicht, begrenzt HA die PV-Ladeleistung am Wechselrichter (in 20-%-Schritten, nie unter die Mindestleistung) und gibt sie unter dem Freigabewert wieder frei. Einschalten?","brake.activate":"Aktiv schalten","brake.log":"Letzte Eingriffe","readonly":"Bedienung nur für Admins","miss.helpers":"Helfer fehlen: {ids}. Ohne das Helfer-Paket (akku_steuerung_helfer.yaml) und eine Automation aus dem Blueprint fronius_akku_steuerung.yaml steuert diese Karte nichts.","miss.link":"Anleitung: Einbau","mode.Automatik":"Automatik","mode.Laden aus Netz":"Laden aus Netz","mode.Entladen":"Entladen","stage.Aus":"Aus","stage.Nur beobachten":"Beobachten","stage.Aktiv":"Aktiv","sl.power":"Leistung","sl.target":"Ziel-Ladestand","sl.duration":"Höchstens","sl.start":"Start ab","sl.release":"Freigabe unter","sl.min":"Mindestens","ctip.nominal":"{c} C bezogen auf die Nennkapazität {cap} kWh","ctip.soh":" · {c} C bezogen auf die Restkapazität {cap} kWh (SoH {soh} %)","bst.off":"ausgeschaltet – der Wechselrichter lädt ohne Begrenzung durch HA","bst.active":"bremst auf {p} · höchste Zelle {cell} {u} (frei unter {rel})","bst.observe":"würde jetzt auf {p} bremsen (nur beobachtet) · höchste Zelle {cell} {u}","bst.ready":"bereit · höchste Zelle {cell} {u} · greift ab {start}","bst.ready_observe":"bereit · höchste Zelle {cell} {u} · greift ab {start} (nur beobachten)","bst.still_limited":" · Wechselrichter noch begrenzt","blog.none":"noch keine – erscheint, sobald eine Zelle beim Laden den Startwert erreicht","conf.reset":"Der Wechselrichter wird gerade von außen gesteuert. Lade- und Entladerate auf 100 % und Steuerung auf Automatik zurücksetzen?","conf.charge":"Aus dem Netz laden mit angefordert {p} bis {target}","conf.discharge":"Akku entladen mit angefordert {p} bis {target}","conf.to_target":"zum Ziel","conf.until_end":", spätestens nach {h} h ({end}).","conf.end":".","conf.discharge_note":" Was das Haus nicht braucht, geht ins Netz.","warn.charge":"Das Ziel ({target} %) liegt nicht über dem aktuellen Ladestand ({soc} %).","warn.discharge":"Das Ziel ({target} %) liegt nicht unter dem aktuellen Ladestand ({soc} %).","inv.auto":"Wechselrichter: Automatik","inv.auto_rates":"Wechselrichter: Automatik, aber Raten {in} % / {out} %","inv.tap_auto":" · „Automatik“ antippen zum Zurücksetzen","inv.force_charge":"Wechselrichter: lädt zwangsweise mit bis zu {p}","inv.force_discharge":"Wechselrichter: entlädt zwangsweise mit bis zu {p}","inv.external":" (von außen gestartet)","inv.brake":"Wechselrichter: Lade-Bremse aktiv (Laden bis {p})","inv.limit":"Wechselrichter: Begrenzung aktiv (Laden {in} %, Entladen {out} %)","flow.charge":"lädt {p}","flow.discharge":"entlädt {p}","flow.idle":"ruht","act.ends_at":"Endet bei {target}","act.ends_down":"Endet bis runter auf {target}","act.target":"Ziel","act.or_latest":" oder spätestens um {time}","act.end":".","cal.title":"Kalibrierhilfe","cal.confirm":"Aktiv: Nachts im Zeitfenster der Automation und bei niedrigem Ladestand begrenzt HA das Entladen auf wenige hundert Watt, damit das BMS seinen Ladestand nachkalibrieren kann (SOC calibration fine). Was das Haus mehr braucht, kommt in dieser Zeit aus dem Netz. Einschalten?","cal.st_off":"ausgeschaltet","cal.st_ready":"bereit – greift nachts bei niedrigem Ladestand ein","cal.st_observe":"beobachtet nur – würde nachts bei niedrigem Ladestand eingreifen (siehe Logbuch)","cal.st_active":"begrenzt das Entladen auf {p} · tiefste Zelle {u}","cal.last":" · letzter vollständiger Durchgang {when}","cal.never":" · noch kein vollständiger Durchgang","cal.bms":" · laut BMS zuletzt kalibriert {when} ({soc})","cal.log":"Kalibrierhilfe: {msg}","inv.cal":"Wechselrichter: Kalibrierhilfe aktiv (Entladen bis {p})","eta.full":" · voll ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · reicht bis ~{time}","eta.sun":" · reicht bis zur Sonne (~{time}, noch {soc} %)","hold.title":"Laden & Halten","hold.start":"Starten …","hold.stop":"Beenden","hold.until":"Halten bis","hold.plus":"+{h} h","hold.st_off":"aus · Notstromreserve {r}","hold.st_charge":"lädt auf {target} · hält danach bis {until}","hold.st_hold":"hält {r} bis {until} · bei Stromausfall gibt der Wechselrichter den Akku frei","hold.st_start":"startet …","hold.st_backup":"Notstrom aktiv – der Wechselrichter hat den Akku freigegeben","hold.st_restore":"aus · Notstromreserve steht noch auf {r}, wird auf {b} zurückgestellt","hold.no_reserve":"Notstromreserve nicht gefunden (fronius_modbus mit Web-Zugang nötig)","hold.conf_charge":"Aus dem Netz laden mit angefordert {p} bis {target}, dann halten bis {until}.","hold.conf_hold":"Akku bei {target} halten bis {until}.","hold.conf_note":" Bis dahin entlädt sich der Akku nicht unter diesen Stand, das Haus nimmt den Strom aus dem Netz. Bei Stromausfall gibt der Wechselrichter den Akku selbst frei.","hold.warn_until":"„Halten bis“ muss in der Zukunft liegen.","hold.chip":"Halten","hold.then":" · danach halten bis {until}","hold.st_noraise":"an, aber die Notstromreserve steht nur auf {r} – der Akku wird nicht gehalten (Meldung beachten, neuer Versuch alle 15 min)","hold.block_on":"Laden gesperrt (Modul nachrüsten)","hold.block_wait":"Ladesperre folgt (Modul nachrüsten)","hold.st_hold_block":"hält {r} bis {until} · Laden gesperrt (Modul nachrüsten) · bei Stromausfall gibt der Wechselrichter nur das Entladen frei","stage.Nur erinnern":"Erinnern","full.title":"Vollladen","full.confirm":"Aktiv: War der Akku {n} Tage nicht voll, lädt ihn Home Assistant nachts aus dem Netz auf 100 % – bis zu {kwh} kWh Netzstrom je Ladung, mit kleiner Leistung und Endleistung ab hoher Zellspannung (Einstellungen in der Automation „Vollladen-Wächter“).","full.st_run":"lädt gerade aus dem Netz auf 100 % (Vollladen-Wächter)","full.st_unknown":"zuletzt voll: noch nicht bekannt – zählt ab jetzt","full.st_ok":"zuletzt voll {ago} ({date}) · fällig ab {due}","full.st_due_on":"zuletzt voll {ago} ({date}) · fällig – lädt in der Nacht aus dem Netz auf 100 %","full.st_due_obs":"zuletzt voll {ago} ({date}) · fällig – bitte einmal auf 100 % laden","full.st_due_off":"zuletzt voll {ago} ({date})","full.today":"heute","full.ago":{"one":"vor {n} Tag","other":"vor {n} Tagen"},"dis.title":"Entlade-Bremse","dis.confirm":"Aktiv: Sinkt die tiefste Zelle am Entladeende unter die Schwelle (Standard 3,00 V), hebt HA die Notstromreserve auf den aktuellen Ladestand an – der Akku entlädt sich nicht weiter, das Haus nimmt den Rest aus dem Netz. Freigabe, sobald der Ladestand wieder 3 Punkte darüber liegt, bei Stromausfall sofort. Alle 14 Tage darf er einmal bis leer laufen, damit das BMS kalibriert. Einschalten?","dis.st_off":"aus","dis.st_ready":"bereit – greift am Entladeende, wenn die tiefste Zelle unter die Schwelle fällt · tiefste Zelle {u}","dis.st_observe":"beobachtet nur – würde am Entladeende die Notstromreserve anheben (siehe Logbuch) · tiefste Zelle {u}","dis.st_active":"hält den Akku: Notstromreserve {r} (vorher {v}) · tiefste Zelle {u} · gibt frei, sobald der Ladestand 3 Punkte darüber liegt","dis.log":"Entlade-Bremse: {msg}","grid.title":"Sanftes Netzladen","grid.confirm":"Aktiv: Beim Laden aus dem Netz senkt HA die Netz-Ladeleistung am Wechselrichter in zwei Stufen, sobald die höchste Zelle gegen Ende steigt. Die Ladung dauert dadurch etwas länger; ob es den Zellen hilft, ist noch nicht belegt. Einschalten?","grid.st_off":"aus – beim Laden aus dem Netz bleibt die eingestellte Leistung bis zum Ende","grid.st_ready":"bereit – greift beim Laden aus dem Netz, wenn die höchste Zelle gegen Ende steigt · höchste Zelle {cell} {u}","grid.st_ready_observe":"beobachtet nur – würde beim Laden aus dem Netz gegen Ende die Leistung senken (siehe Logbuch) · höchste Zelle {cell} {u}","grid.st_active":"senkt das Laden aus dem Netz auf {p} (Stufe {s}) · höchste Zelle {cell} {u}","grid.st_observe":"würde jetzt auf {p} senken (Stufe {s}, nur beobachtet) · höchste Zelle {cell} {u}","grid.log":"Sanftes Netzladen: {msg}","res.title":"Reserve nachführen","res.confirm":"Aktiv: Unter dem Startwert entlädt der Akku nicht mehr. Sinkt er durch den Eigenverbrauch des BMS, senkt HA die Reserve am Wechselrichter Schritt für Schritt mit (bis zur Untergrenze), damit er nicht aus dem Netz nachlädt. Vorher mit „Beobachten“ und einem Test an der eigenen Anlage prüfen. Einschalten?","res.start":"Startwert","res.floor":"Untergrenze","res.st_off":"aus – der Wechselrichter hält seine eingestellte Reserve","res.st_ready":"bereit · Akku {soc} · hält ab {start}","res.st_ready_observe":"beobachtet nur · Akku {soc} · würde ab {start} halten (siehe Logbuch)","res.st_hold":"hält bei {r} (Start {start}) · seit {since}","res.st_hold_observe":"würde bei {r} halten (Start {start}, nur beobachtet) · seit {since}","res.eta":{"one":" · noch ~{n} Tag bis {floor}","other":" · noch ~{n} Tage bis {floor}"},"res.at_floor":" · Untergrenze {floor} erreicht – darunter lädt der Wechselrichter aus dem Netz nach","res.st_pause":"pausiert – {why}","res.why_hold":"Laden & Halten","res.why_brake":"die Entlade-Bremse hält die Reserve","res.why_mode":"Akku-Modus „{mode}“","res.no_entity":"Reserve des Wechselrichters nicht gefunden – in der Karte unter reserve_follow: → reserve: angeben","auto.title":"Automatiken","auto.close":"Schließen","chip.on":"an","chip.off":"aus","rev.title":"Prüfstand","rev.sub":{"one":"letzter Tag · aus dem Logbuch","other":"letzte {n} Tage · aus dem Logbuch"},"rev.did":{"one":"eingegriffen an {n} Tag","other":"eingegriffen an {n} Tagen"},"rev.would":{"one":"hätte an {n} Tag eingegriffen (nur beobachtet)","other":"hätte an {n} Tagen eingegriffen (nur beobachtet)"},"rev.warn":{"one":"Warnung an {n} Tag","other":"Warnungen an {n} Tagen"},"rev.none":"kein Eingriff","rev.since":"seit {date}","rev.last":"zuletzt {when}:","rev.loading":"Logbuch wird gelesen …","rev.error":"Logbuch nicht lesbar","rev.chip":{"one":"{n} Tag","other":"{n} Tage"},"zp.title":"Zeitplan","zp.confirm":"Aktiv: Zu den eingestellten Zeiten startet HA „Laden & Halten“ von selbst und lädt dabei, wenn so eingestellt, aus dem Netz. Das lohnt sich nur, wenn der Strom dann deutlich billiger ist. Einschalten?","zp.st_off":"aus","zp.st_none":"noch keine Zeit eingeschaltet","zp.st_next":"startet {day} um {from}, lädt bis {target} und hält bis {to}","zp.st_next_hold":"startet {day} um {from} und hält bis {to}, ohne zu laden","zp.st_run":"läuft bis {to}","zp.st_skip":"setzt bis {to} aus: {why}","zp.st_soon":"startet gleich …","zp.st_wait":"wartet – läuft die Automation „Zeitplan“ und ist die Notstromreserve lesbar?","zp.st_observe":" · nur beobachtet, schaltet nichts","zp.why_halten":"Laden & Halten läuft schon","zp.why_modus":"Akku-Modus steht nicht auf „Automatik“","zp.why_voll":"Vollladen ist fällig","zp.why_leer":"Ladestand unter 10 %","zp.why_kurz":"weniger als 15 Minuten übrig","zp.leg_charge":"lädt, dann hält","zp.leg_hold":"hält nur","zp.daily":"täglich","zp.row_charge":"Laden bis {target}, dann halten","zp.row_hold":"Nur halten, nicht aus dem Netz laden","zp.add":"Zeit hinzufügen","zp.from":"Beginn","zp.to":"Ende","zp.days":"Wochentage","zp.charge":"Laden und halten","zp.hold":"Nur halten","zp.save":"Übernehmen","zp.del":"Löschen","zp.err_short":"Beginn und Ende müssen mindestens 30 Minuten auseinanderliegen.","zp.err_days":"Mindestens einen Wochentag wählen.","zp.err_overlap":"Überschneidet sich mit {slot}.","zp.hint_now":"Diese Zeit läuft gerade: startet nach dem Übernehmen sofort.","zp.hint_run":"Läuft gerade: Ziel und Ende gelten ab dem nächsten Mal, ein anderer Beginn beendet Laden & Halten.","eig.title":"Eigenverbrauch","eig.auto":"Automatisch","eig.manual":"Eigener Zielwert","eig.target":"Einspeisung","eig.set":"Umstellen","eig.confirm":"Der Wechselrichter hält dann am Einspeisezähler dauernd die gewählte Einspeisung statt 0 W, nachts auch aus dem Akku. Sinnvoll zum Beispiel, wenn ein zweiter Speicher mitregelt. Umstellen?","eig.st_auto":"der Wechselrichter regelt auf 0 W am Einspeisezähler","eig.st_manual":"der Wechselrichter hält {p} Einspeisung am Einspeisezähler","eig.st_draw":"Achtung: Zielwert {p} Netzbezug – der Akku kann damit ohne Ende aus dem Netz laden","eig.st_wait":"wird umgestellt …","peaks.title":"Lastspitzen","peaks.confirm":"Aktiv: HA begrenzt das Laden aus dem Netz und kappt Spitzen, je nachdem, was unten eingeschaltet ist. Beim Spitzen kappen holt der Wechselrichter dauernd etwas Strom aus dem Netz. Fällt HA dabei aus, lädt er weiter, im schlimmsten Fall bis der Akku voll ist. Einschalten?","peaks.now":"{month}: höchste Viertelstunde {kw} ({when})","peaks.none":"zählt ab der nächsten vollen Viertelstunde","peaks.hint":"Höchste Viertelstunde je Monat in kW. Gestrichelt: deine Obergrenze von {p}.","peaks.la":"Netzladen begrenzen","peaks.la_sub":"Haus und Akku zusammen höchstens {p}","peaks.ka":"Spitzen kappen","peaks.ka_sub":"Wird der Akku leer, kommt vorher wenig Strom gleichmäßig aus dem Netz","peaks.max":"Obergrenze","peaks.below":"unter","peaks.st_draw":"holt gerade {p} aus dem Netz","feed_in.title":"Einspeisen","feed_in.confirm":"Aktiv: In den gewählten Monaten speist der Akku zur eingestellten Zeit ins Netz ein. Fällt HA dabei aus, entlädt er weiter bis zur Notstromreserve. Einschalten?","feed_in.until":"Bis Ladestand","feed_in.months":"Monate","feed_in.hint":"Nur in den gewählten Monaten. Mit einer Sonnen-Vorhersage in der Automation nur, wenn am nächsten Tag genug Sonne kommt.","feed_in.st_none":"kein Monat gewählt","feed_in.st_done":"fertig, der Akku hat {soc} erreicht","feed_in.st_run":"speist {p} ein, bis der Akku {soc} hat, spätestens bis {to}","feed_in.st_wait":"wartet auf die Automation oder auf genug Sonne","feed_in.st_next":"startet {day} um {from}: {p} ins Netz, bis der Akku {soc} hat","feed_in.st_month":"wieder ab {month}","eig.st_by":"gerade gesteuert von „{name}“","peaks.st_hand":"pausiert, weil der Eigenverbrauch von Hand geändert wurde. Stufe neu einschalten setzt fort","pg.load":"Laden","pg.reserve":"Reserve","pg.cells":"Zellschutz","pg.grid":"Netz","pg.back":"Alle Funktionen","pg.more":"Weitere Werte stehen in der Automation","pg.less":"{name} weniger","pg.plus":"{name} mehr","pg.days":"Spätestens alle","pg.day_n":{"one":"{n} Tag","other":"{n} Tage"},"pg.grid_charge":"Aus dem Netz laden","pg.wait":"wartet: {name} läuft","d.charge":"Lädt sofort bis zum Ziel. Leistung und Höchstdauer gelten auch für Laden & Halten und den Zeitplan.","d.hold":"Lädt auf das Ziel und hält den Akku bis zur gewählten Zeit. Bei Stromausfall gibt der Wechselrichter ihn frei.","d.zp":"Startet Laden & Halten zu festen Zeiten.","d.full":"War der Akku lange nicht voll, lädt er nachts aus dem Netz auf 100 %. Danach stimmt der Ladestand wieder.","d.res":"Hält im Winter eine Reserve, ohne dass der Wechselrichter aus dem Netz nachlädt.","d.brk":"Drosselt das Laden mit Sonnenstrom, wenn eine Zelle zu voll wird.","d.gr":"Lädt gegen Ende langsamer aus dem Netz, damit keine Zelle zu voll wird.","d.dis":"Hält den Akku, wenn die schwächste Zelle zu tief fällt.","d.cal":"Entlädt nachts langsam, damit der Akku seinen Ladestand nachstellen kann.","d.eig":"Normal hält der Wechselrichter den Netzanschluss auf 0 W. Hier kannst du einen eigenen Wert vorgeben.","d.peaks":"Hält hohe Netzbezüge klein: beim Laden aus dem Netz und bevor der Akku leer ist.","d.feed_in":"Speist am Abend aus dem Akku ins Netz ein.","rel.over":"Geht vor","rel.yield":"Macht Platz für","rel.uses":"Braucht","rel.used":"Wird benutzt von","rel.slow":"Bremst","rel.slowed":"Wird gebremst von","now.ext":"Der Akku wird von außen gesteuert","now.backup":"Stromausfall: Der Akku versorgt das Haus","now.charge":"Der Akku lädt aus dem Netz auf {target}","now.discharge":"Der Akku entlädt bis {target}","now.hold":"Der Akku hält {r} bis {until}","now.hold_sub":"Bis dahin entlädt er nicht weiter.","now.feed":"Der Akku speist {p} ins Netz","now.draw":"Der Wechselrichter holt {p} aus dem Netz","now.brake":"Das Laden ist gebremst","now.cal":"Der Akku entlädt absichtlich langsam","now.stop":"Der Akku entlädt nicht weiter","now.low_sub":"Er steht an der Reserve von {r}.","now.chg":"Der Akku lädt mit {p}","now.dis":"Der Akku entlädt mit {p}","now.idle":"Der Akku ruht","now.auto":"Der Wechselrichter regelt selbst","now.by":"Gesteuert von „{name}“.","own.charge":"Laden höchstens","own.discharge":"Entladen höchstens","own.floor":"Notstromreserve","own.grid":"Netz-Ladeleistung","own.meter":"Ziel am Zähler","own.in":"{p} Einspeisung","own.out":"{p} Bezug","hint.peaks":"an, aber „Netzladen begrenzen“ und „Spitzen kappen“ sind beide aus","hint.eig":"wartet: im Eigenverbrauch ist ein eigener Zielwert eingestellt","hint.feed":"endet schon bei {start}, so viel hält „{name}“","hint.cal":"kommt nicht zum Zug: „{name}“ hält den Akku schon ab {start}","hint.dur":"Bis {target} dauert es etwa {h} h, eingestellt sind höchstens {d} h. Der Akku wird dann nicht bis zum Ziel geladen.","fine.title":"Feineinstellungen","fine.load":"Automation wird gelesen …","fine.none":"Keine passende Automation gefunden. Die Feineinstellungen brauchen die Blueprints ab Paket 1.23.0.","fine.noforecast":"In der Automation ist keine PV-Vorhersage eingetragen – ohne sie gibt es keine Mindest-Vorhersage.","fine.helper":"Es fehlt der Helfer {id} (Text, höchstens 120 Zeichen). Mit ihm lassen sich die Werte hier ändern.","fine.long":"Der Helfer {id} ist zu kurz: {n} Zeichen nötig, erlaubt sind {max}. Die Höchstlänge in HA auf 120 stellen.","fine.foot":"Es gelten die Werte der Automation.","fine.changed":{"one":"{n} Wert weicht von der Automation ab.","other":"{n} Werte weichen von der Automation ab."},"fine.reset":"Werte der Automation verwenden","fine.off":"aus","fine.never":"nie","fine.hold.n":"Vorher aus dem Netz bis zum Ziel laden","fine.hold.n_sub":"Aus: nur halten, was schon im Akku ist","fine.hold.t":"Höchstens halten","fine.full.u":"Prüfzeit","fine.full.p":"Ladeleistung","fine.full.w":"Endleistung ab höchster Zelle","fine.full.q":"Endleistung","fine.full.v":"Abbruch ab höchster Zelle","fine.full.v_hint":"Nicht unter 3,65 V: Erst wenn eine Zelle etwa 3,65 V erreicht, meldet das BMS „voll“ und setzt den Ladestand auf 100 %.","fine.full.h":"Höchstdauer","fine.full.n":"Neuer Versuch frühestens nach","fine.res.a":"Senken ab … unter der Reserve","fine.res.m":"Bestätigungszeit","fine.gr.u":"Stufe 1 ab höchster Zelle","fine.gr.p":"Stufe 1 – Leistung","fine.gr.v":"Stufe 2 ab höchster Zelle","fine.gr.q":"Stufe 2 – Leistung","fine.gr.m":"Hinweis, wenn bis zur Höchstdauer weniger bleibt als","fine.dis.u":"Bremsen unter (tiefste Zelle)","fine.dis.s":"Nur unter diesem Ladestand","fine.dis.l":"Einmal ganz leer laufen lassen alle","fine.cal.a":"Zeitfenster von","fine.cal.e":"bis","fine.cal.s":"Nur unter diesem Ladestand","fine.cal.i":"Strom je Turm","fine.cal.i_hint":"Unter etwa 1,9 A erkennt das BMS „Ruhe“ – etwas Abstand lassen.","fine.cal.f":"Durchgang fertig unter (tiefste Zelle)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Pause nach vollständigem Durchgang","fine.feed_in.v":"Mindest-Vorhersage für morgen","d.rev":"Was die Automatiken in den letzten Tagen getan haben oder mit „Aktiv“ getan hätten. Tippe auf eine Zeile, um die Funktion zu öffnen.","chk.off_w":"aus","chk.off":"Steht auf „Aus“ und schreibt nichts mit. Mit „Beobachten“ siehst du, was sie täte, ohne dass sie eingreift.","chk.bad_w":"prüfen","chk.bad":{"one":"Warnung an {n} Tag. Die Meldungen unten zeigen, was nicht geklappt hat.","other":"Warnungen an {n} Tagen. Die Meldungen unten zeigen, was nicht geklappt hat."},"chk.acts_w":"greift ein","chk.acts":{"one":"Hat an {n} Tag eingegriffen. Die Punkte in der Kurve zeigen, wann.","other":"Hat an {n} Tagen eingegriffen. Die Punkte in der Kurve zeigen, wann."},"chk.ready_w":"bereit","chk.ready":"Ist aktiv. Im Zeitraum war kein Eingriff nötig.","chk.decide_w":"entscheiden","chk.decide":{"one":"Hätte an {n} Tag eingegriffen. Die Kurve zeigt, wann. Ob „Aktiv“ oder „Aus“, entscheidest du.","other":"Hätte an {n} Tagen eingegriffen. Die Kurve zeigt, wann. Ob „Aktiv“ oder „Aus“, entscheidest du."},"chk.collect_w":"sammelt noch","chk.collect":{"one":"Hätte an {n} Tag eingegriffen, beobachtet aber erst seit {since}. Ein paar Tage mehr zeigen, ob das öfter vorkommt.","other":"Hätte an {n} Tagen eingegriffen, beobachtet aber erst seit {since}. Ein paar Tage mehr zeigen, ob das öfter vorkommt."},"chk.wait_w":"wartet","chk.wait":"Beobachtet. Bisher gab es keinen passenden Fall.","chk.c_e":"Warnung","chk.c_g":"eingegriffen","chk.c_w":"hätte eingegriffen","chk.c_o":"aus","chk.c_n":"keine Daten","chk.c_none":"nichts","chk.k_w":"hätte (Beobachten)","chk.k_g":"eingegriffen","chk.k_e":"Warnung","chk.k_o":"aus","chk.sum_on":{"one":"{n} aktiv","other":"{n} aktiv"},"chk.sum_obs":{"one":"{n} beobachtet","other":"{n} beobachten"},"chk.sum_off":{"one":"{n} aus","other":"{n} aus"},"chk.sum_dec":{"one":"{n} zum Entscheiden","other":"{n} zum Entscheiden"},"chk.sum_bad":{"one":"{n} prüfen","other":"{n} prüfen"},"chk.graph":"Ladestand und Reserve der letzten 7 Tage mit den Einträgen der Automatik","chk.loading":"Verlauf wird geladen …","chk.nohist":"Kein Verlauf des Ladestands gefunden.","chk.l_soc":"Ladestand","chk.l_res":"Notstromreserve","chk.l_would":"Reserve mit „Aktiv“","own.mode":"Steuermodus","own.free":"Wechselrichter selbst","own.base":"Grundwert","own.hand":"von Hand","own.idle":"lädt nicht aus dem Netz","own.ext":"von außen, nicht die Karte","own.ext_v":"umgestellt","own.lock":"Ladesperre","own.lock_v":"Laden gesperrt","own.backup_v":"Notstrom","fp.title":"Fahrplan","fp.view":"Ansehen","fp.plan":"Laden & Halten planen","fp.handle":"Ziel und Halten bis","fp.go":"Plan starten","fp.no":"Verwerfen","fp.note":"Ziel, Leistung, Höchstdauer und „Halten bis“ werden wie mit den Reglern übernommen. Gestartet wird erst nach der Rückfrage.","fp.until":"bis {t}","fp.hint_drag":"Punkt ziehen oder in die Kurve tippen: höher = mehr laden, weiter rechts = länger halten.","fp.busy":"{name} läuft. Planen geht wieder, wenn nichts lädt oder hält.","fp.nofc":"Ohne Verbrauchsprofil und Solarprognose zeigt die Kurve nur den Verlauf.","fp.kwh":"aus dem Netz","fp.dur":"Dauer","fp.reach":"Ziel erreicht","fp.maxdur":"Höchstdauer","fp.cost":"Kosten (Preis jetzt)","fp.after":"danach reicht er bis","fp.v_dur":"{h} bei {p}","fp.v_reach":"um {t}","fp.v_stop":"nicht ganz, Laden endet {t}","fp.v_cost":"ca. {c}","fp.v_nocharge":"nichts, hält {r}","fp.v_far":"über {t} hinaus","fp.v_sun":"zur Sonne ({t})","fp.dur_short":"Bei {p} dauert das Laden auf {target} etwa {h} h, die Höchstdauer geht aber nur bis {d} h. Der Akku hält dann beim erreichten Stand.","fp.soon":"Demnächst","fp.n_hold":"Laden & Halten endet, die Reserve geht zurück","fp.n_charge":"Laden aus Netz endet spätestens","fp.n_zp":"Zeitplan startet Laden & Halten","fp.n_full":"Vollladen fällig (lädt in der Nacht darauf)","fp.n_full_rem":"Vollladen fällig (nur Erinnerung)","fp.n_sun":"Die Sonne deckt wieder den Verbrauch","fp.n_res":"Der Akku erreicht die Reserve","fp.est":"Prognose","fp.aria":"Ladestand der letzten 12 und der nächsten 24 Stunden","fp.res":"Reserve {r}","fp.now":"jetzt","fp.l_soc":"Ladestand","fp.l_fc":"Prognose","fp.l_plan":"dein Plan","fp.l_run":"läuft gerade","fp.l_res":"Reserve","fp.l_pv":"Sonne (Prognose)","fp.setting":"Die Werte des Fahrplans werden übernommen …","fp.not_set":"Die Werte des Fahrplans kamen nicht an. Bitte Ziel, Leistung, Höchstdauer und „Halten bis“ prüfen.","btn.close":"Schließen","full.skip":"Diese Nacht aussetzen","full.unskip":"Doch nicht aussetzen","full.skip_until":"ausgesetzt bis {t}","full.skip_hint":"Die nächste Prüfzeit entfällt, danach wie eingestellt.","full.st_due_skip":"zuletzt voll {ago} ({date}) · fällig – ausgesetzt bis {t}","fp.n_full_skip":"Vollladen nicht mehr ausgesetzt","full.skip_after":"Danach wieder wie eingestellt.","winter.title":"Winter-Schonung","winter.confirm":"Aktiv: Liegt der Akku fast leer und die tiefste Zelle viele Stunden unter der Schwelle, startet HA „Laden & Halten“: aus dem Netz auf das Ziel laden und eine Zeit lang halten. Ob das der schwachen Zelle hilft, ist nicht belegt. Einschalten?","winter.st_ready":"bereit · tiefste Zelle {cell} · lädt auf {target}, wenn sie {h} h unter {u} liegt und der Akku höchstens {soc} hat","winter.st_count":"tiefste Zelle seit {since} unter {u} · lädt um {at} auf {target}","winter.st_would":"tiefste Zelle seit {since} unter {u} · hätte um {at} auf {target} geladen","winter.st_run":"hat Laden & Halten gestartet · hält {target} bis {to}","winter.st_skip":"setzt aus: {why}","winter.why_backup":"Stromausfall erkannt","winter.why_cal":"die Kalibrierhilfe greift ein","d.winter":"Lädt kurz aus dem Netz nach, wenn die schwächste Zelle bei fast leerem Akku lange tief liegt.","fine.winter.u":"Tiefste Zelle unter","fine.winter.s":"Nur bis Ladestand","fine.winter.h":"So lange tief","fine.winter.z":"Laden auf","fine.winter.d":"Danach halten"},
  "en":{"title":"Battery control","aria.mode":"Mode","btn.start":"Start","btn.cancel":"Cancel","btn.stop":"Stop now","btn.reset":"Reset","brake.title":"Charge brake","brake.confirm":"Active: as soon as a cell reaches the start value while charging, HA limits the PV charging power at the inverter (in 20 % steps, never below the minimum power) and releases it again below the release value. Turn on?","brake.activate":"Activate","brake.log":"Recent interventions","readonly":"Controls for admins only","miss.helpers":"Helpers missing: {ids}. Without the helper package (akku_steuerung_helfer_en.yaml) and an automation from the blueprint fronius_akku_steuerung_en.yaml this card controls nothing.","miss.link":"Guide: installation","mode.Automatik":"Automatic","mode.Laden aus Netz":"Charge from grid","mode.Entladen":"Discharge","stage.Aus":"Off","stage.Nur beobachten":"Observe","stage.Aktiv":"Active","sl.power":"Power","sl.target":"Target SOC","sl.duration":"Max. duration","sl.start":"Start at","sl.release":"Release below","sl.min":"Min. power","ctip.nominal":"{c} C relative to nominal capacity {cap} kWh","ctip.soh":" · {c} C relative to remaining capacity {cap} kWh (SoH {soh} %)","bst.off":"off – the inverter charges without any limit from HA","bst.active":"braking to {p} · highest cell {cell} {u} (released below {rel})","bst.observe":"would now brake to {p} (observe only) · highest cell {cell} {u}","bst.ready":"ready · highest cell {cell} {u} · kicks in at {start}","bst.ready_observe":"ready · highest cell {cell} {u} · kicks in at {start} (observe only)","bst.still_limited":" · inverter still limited","blog.none":"none yet – appears as soon as a cell reaches the start value while charging","conf.reset":"The inverter is currently being controlled externally. Reset charge and discharge rates to 100 % and control to Automatic?","conf.charge":"Charge from the grid at a requested {p} up to {target}","conf.discharge":"Discharge the battery at a requested {p} down to {target}","conf.to_target":"the target","conf.until_end":", for at most {h} h ({end}).","conf.end":".","conf.discharge_note":" Whatever the house doesn't need goes to the grid.","warn.charge":"The target ({target} %) is not above the current state of charge ({soc} %).","warn.discharge":"The target ({target} %) is not below the current state of charge ({soc} %).","inv.auto":"Inverter: automatic","inv.auto_rates":"Inverter: automatic, but rates {in} % / {out} %","inv.tap_auto":" · tap “Automatic” to reset","inv.force_charge":"Inverter: force-charging at up to {p}","inv.force_discharge":"Inverter: force-discharging at up to {p}","inv.external":" (started externally)","inv.brake":"Inverter: charge brake active (charging up to {p})","inv.limit":"Inverter: limit active (charging {in} %, discharging {out} %)","flow.charge":"charging {p}","flow.discharge":"discharging {p}","flow.idle":"idle","act.ends_at":"Ends at {target}","act.ends_down":"Ends once down to {target}","act.target":"the target","act.or_latest":" or at {time} at the latest","act.end":".","cal.title":"Calibration aid","cal.confirm":"Active: at night, within the automation's time window and at a low state of charge, HA limits discharging to a few hundred watts so the BMS can recalibrate its state of charge (SOC calibration fine). Whatever the house needs beyond that comes from the grid during this time. Turn on?","cal.st_off":"off","cal.st_ready":"ready – kicks in at night at a low state of charge","cal.st_observe":"observing only – would intervene at night at a low state of charge (see logbook)","cal.st_active":"limiting discharge to {p} · lowest cell {u}","cal.last":" · last complete run {when}","cal.never":" · no complete run yet","cal.bms":" · last calibrated per BMS {when} ({soc})","cal.log":"Calibration aid: {msg}","inv.cal":"Inverter: calibration aid active (discharging up to {p})","eta.full":" · full ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · lasts until ~{time}","eta.sun":" · lasts until the sun (~{time}, {soc} % left)","hold.title":"Charge & hold","hold.start":"Start …","hold.stop":"End","hold.until":"Hold until","hold.plus":"+{h} h","hold.st_off":"off · backup reserve {r}","hold.st_charge":"charging to {target} · then holding until {until}","hold.st_hold":"holding {r} until {until} · in a power outage the inverter releases the battery","hold.st_start":"starting …","hold.st_backup":"Backup power active – the inverter has released the battery","hold.st_restore":"off · backup reserve still at {r}, being reset to {b}","hold.no_reserve":"Backup reserve not found (fronius_modbus with web access required)","hold.conf_charge":"Charge from the grid at a requested {p} up to {target}, then hold until {until}.","hold.conf_hold":"Hold the battery at {target} until {until}.","hold.conf_note":" Until then the battery won't discharge below this level; the house draws from the grid. In a power outage the inverter releases the battery by itself.","hold.warn_until":"“Hold until” must be in the future.","hold.chip":"Holding","hold.then":" · then hold until {until}","hold.st_noraise":"on, but the backup reserve is only at {r} – the battery is not being held (see notification, retrying every 15 min)","hold.block_on":"charging blocked (adding a module)","hold.block_wait":"charge block follows (adding a module)","hold.st_hold_block":"holding {r} until {until} · charging blocked (adding a module) · in a power outage the inverter only releases discharging","stage.Nur erinnern":"Remind","full.title":"Full charge","full.confirm":"Active: if the battery has not been full for {n} days, Home Assistant charges it from the grid to 100 % at night – up to {kwh} kWh of grid power per charge, at low power and with a final power from high cell voltage (settings in the \"full charge guard\" automation).","full.st_run":"charging from the grid to 100 % (full charge guard)","full.st_unknown":"last full: not known yet – counting from now","full.st_ok":"last full {ago} ({date}) · due from {due}","full.st_due_on":"last full {ago} ({date}) · due – charging from the grid to 100 % tonight","full.st_due_obs":"last full {ago} ({date}) · due – please charge to 100 % once","full.st_due_off":"last full {ago} ({date})","full.today":"today","full.ago":{"one":"{n} day ago","other":"{n} days ago"},"dis.title":"Discharge brake","dis.confirm":"Active: if the lowest cell falls below the threshold at the end of discharging (default 3.00 V), HA raises the backup reserve to the current state of charge – the battery stops discharging and the house takes the rest from the grid. Released once the state of charge is 3 points above it again, immediately in a power outage. Every 14 days it may run down to empty once so the BMS can calibrate. Turn on?","dis.st_off":"off","dis.st_ready":"ready – kicks in at the end of discharging when the lowest cell falls below the threshold · lowest cell {u}","dis.st_observe":"observing only – would raise the backup reserve at the end of discharging (see logbook) · lowest cell {u}","dis.st_active":"holding the battery: backup reserve {r} (before {v}) · lowest cell {u} · released once the state of charge is 3 points above it","dis.log":"Discharge brake: {msg}","grid.title":"Gentle grid charging","grid.confirm":"Active: when charging from the grid, HA lowers the grid charging power at the inverter in two steps as soon as the highest cell rises near the end. Charging takes a little longer; whether this helps the cells is not proven yet. Turn on?","grid.st_off":"off – when charging from the grid, the set power stays until the end","grid.st_ready":"ready – kicks in when charging from the grid as the highest cell rises near the end · highest cell {cell} {u}","grid.st_ready_observe":"observing only – would lower the power near the end when charging from the grid (see logbook) · highest cell {cell} {u}","grid.st_active":"lowering grid charging to {p} (step {s}) · highest cell {cell} {u}","grid.st_observe":"would now lower to {p} (step {s}, observing only) · highest cell {cell} {u}","grid.log":"Gentle grid charging: {msg}","res.title":"Follow-down reserve","res.confirm":"Active: below the start value the battery no longer discharges. When the BMS's own consumption lowers it, HA lowers the inverter's reserve step by step (down to the lower limit) so the inverter does not recharge from the grid. Check first with “Observe” and a test on your own system. Switch on?","res.start":"Start value","res.floor":"Lower limit","res.st_off":"off – the inverter keeps its configured reserve","res.st_ready":"ready · battery {soc} · holds from {start}","res.st_ready_observe":"observing only · battery {soc} · would hold from {start} (see logbook)","res.st_hold":"holding at {r} (start {start}) · since {since}","res.st_hold_observe":"would hold at {r} (start {start}, observing only) · since {since}","res.eta":{"one":" · ~{n} day left until {floor}","other":" · ~{n} days left until {floor}"},"res.at_floor":" · lower limit {floor} reached – below it the inverter recharges from the grid","res.st_pause":"paused – {why}","res.why_hold":"Charge & hold","res.why_brake":"the discharge brake holds the reserve","res.why_mode":"battery mode “{mode}”","res.no_entity":"Inverter reserve not found – set it in the card under reserve_follow: → reserve:","auto.title":"Automations","auto.close":"Close","chip.on":"on","chip.off":"off","rev.title":"Check-up","rev.sub":{"one":"last day · from the logbook","other":"last {n} days · from the logbook"},"rev.did":{"one":"intervened on {n} day","other":"intervened on {n} days"},"rev.would":{"one":"would have intervened on {n} day (observe only)","other":"would have intervened on {n} days (observe only)"},"rev.warn":{"one":"warning on {n} day","other":"warnings on {n} days"},"rev.none":"no intervention","rev.since":"since {date}","rev.last":"last {when}:","rev.loading":"reading the logbook …","rev.error":"logbook not readable","rev.chip":{"one":"{n} day","other":"{n} days"},"zp.title":"Schedule","zp.confirm":"Active: at the times you set, HA starts “charge & hold” by itself and, if set that way, charges from the grid. This only pays off if electricity is clearly cheaper then. Switch on?","zp.st_off":"off","zp.st_none":"no time switched on yet","zp.st_next":"starts {day} at {from}, charges to {target} and holds until {to}","zp.st_next_hold":"starts {day} at {from} and holds until {to} without charging","zp.st_run":"running until {to}","zp.st_skip":"skipped until {to}: {why}","zp.st_soon":"about to start …","zp.st_wait":"waiting – is the “schedule” automation running and the backup reserve readable?","zp.st_observe":" · observing only, switches nothing","zp.why_halten":"charge & hold is already running","zp.why_modus":"battery mode is not “Automatic”","zp.why_voll":"full charge is due","zp.why_leer":"state of charge below 10 %","zp.why_kurz":"less than 15 minutes left","zp.leg_charge":"charges, then holds","zp.leg_hold":"holds only","zp.daily":"daily","zp.row_charge":"Charge to {target}, then hold","zp.row_hold":"Hold only, no charging from the grid","zp.add":"Add time","zp.from":"Start","zp.to":"End","zp.days":"Weekdays","zp.charge":"Charge and hold","zp.hold":"Hold only","zp.save":"Save","zp.del":"Delete","zp.err_short":"Start and end must be at least 30 minutes apart.","zp.err_days":"Choose at least one weekday.","zp.err_overlap":"Overlaps with {slot}.","zp.hint_now":"This time is running now: it starts right after saving.","zp.hint_run":"Running now: target and end apply from the next time, a different start ends charge & hold.","eig.title":"Self-consumption","eig.auto":"Automatic","eig.manual":"Own target","eig.target":"Feed-in","eig.set":"Change","eig.confirm":"The inverter then permanently keeps the chosen feed-in at the grid meter instead of 0 W, at night from the battery as well. Useful for example if a second storage unit is regulating too. Change?","eig.st_auto":"the inverter regulates to 0 W at the grid meter","eig.st_manual":"the inverter keeps {p} feed-in at the grid meter","eig.st_draw":"Warning: target is {p} grid draw – the battery may keep charging from the grid with no end","eig.st_wait":"changing …","peaks.title":"Peak loads","peaks.confirm":"Active: HA limits charging from the grid and caps peaks, depending on what is switched on below. When capping peaks, the inverter keeps drawing some power from the grid. If HA fails meanwhile, it keeps charging, at worst until the battery is full. Turn on?","peaks.now":"{month}: highest quarter-hour {kw} ({when})","peaks.none":"counts from the next full quarter-hour","peaks.hint":"Highest quarter-hour per month in kW. Dashed: your limit of {p}.","peaks.la":"Limit grid charging","peaks.la_sub":"House and battery together at most {p}","peaks.ka":"Cap peaks","peaks.ka_sub":"Before the battery runs empty, a little power comes steadily from the grid","peaks.max":"Limit","peaks.below":"below","peaks.st_draw":"drawing {p} from the grid","feed_in.title":"Feed-in","feed_in.confirm":"Active: in the chosen months the battery feeds into the grid at the set time. If HA fails meanwhile, it keeps discharging down to the backup reserve. Turn on?","feed_in.until":"Down to SOC","feed_in.months":"Months","feed_in.hint":"Only in the chosen months. With a solar forecast in the automation, only if enough sun is expected the next day.","feed_in.st_none":"no month chosen","feed_in.st_done":"done, the battery has reached {soc}","feed_in.st_run":"feeding in {p} until the battery is at {soc}, until {to} at the latest","feed_in.st_wait":"waiting for the automation or for enough sun","feed_in.st_next":"starts {day} at {from}: {p} to the grid until the battery is at {soc}","feed_in.st_month":"again from {month}","eig.st_by":"currently controlled by “{name}”","peaks.st_hand":"paused because self-consumption was changed by hand. Turn the stage on again to continue","pg.load":"Charging","pg.reserve":"Reserve","pg.cells":"Cell protection","pg.grid":"Grid","pg.back":"All functions","pg.more":"More values are in the automation","pg.less":"{name} less","pg.plus":"{name} more","pg.days":"At least every","pg.day_n":{"one":"{n} day","other":"{n} days"},"pg.grid_charge":"Charge from the grid","pg.wait":"waiting: {name} is running","d.charge":"Charges to the target right away. Power and maximum duration also apply to Charge & hold and the schedule.","d.hold":"Charges to the target and holds the battery until the chosen time. In a power cut the inverter releases it.","d.zp":"Starts Charge & hold at fixed times.","d.full":"If the battery has not been full for a long time, it charges to 100 % from the grid at night. The state of charge is then accurate again.","d.res":"Keeps a reserve in winter without the inverter topping up from the grid.","d.brk":"Slows down solar charging when a cell gets too full.","d.gr":"Charges more slowly from the grid towards the end, so that no cell gets too full.","d.dis":"Holds the battery when the weakest cell drops too low.","d.cal":"Discharges slowly at night so that the battery can correct its state of charge.","d.eig":"The inverter normally keeps the grid connection at 0 W. Here you can set your own value.","d.peaks":"Keeps high grid draw down: while charging from the grid and before the battery is empty.","d.feed_in":"Feeds power from the battery into the grid in the evening.","rel.over":"Takes priority over","rel.yield":"Gives way to","rel.uses":"Needs","rel.used":"Used by","rel.slow":"Slows down","rel.slowed":"Slowed down by","now.ext":"The battery is being controlled externally","now.backup":"Power cut: the battery is supplying the house","now.charge":"The battery is charging from the grid to {target}","now.discharge":"The battery is discharging to {target}","now.hold":"The battery is holding {r} until {until}","now.hold_sub":"Until then it does not discharge further.","now.feed":"The battery is feeding {p} into the grid","now.draw":"The inverter is drawing {p} from the grid","now.brake":"Charging is being slowed down","now.cal":"The battery is discharging slowly on purpose","now.stop":"The battery is not discharging further","now.low_sub":"It is at its reserve of {r}.","now.chg":"The battery is charging at {p}","now.dis":"The battery is discharging at {p}","now.idle":"The battery is idle","now.auto":"The inverter is in control","now.by":"Controlled by “{name}”.","own.charge":"Charging at most","own.discharge":"Discharging at most","own.floor":"Backup reserve","own.grid":"Grid charging power","own.meter":"Grid target","own.in":"{p} feed-in","own.out":"{p} draw","hint.peaks":"on, but “Limit grid charging” and “Cap peaks” are both off","hint.eig":"waiting: a custom target is set under self-consumption","hint.feed":"already ends at {start}, which is what “{name}” holds","hint.cal":"never gets its turn: “{name}” already holds the battery from {start}","hint.dur":"Reaching {target} takes about {h} h, but the maximum is set to {d} h. The battery will not be charged to the target.","fine.title":"Fine settings","fine.load":"Reading the automation …","fine.none":"No matching automation found. The fine settings need the blueprints from package 1.23.0.","fine.noforecast":"The automation has no solar forecast set – without one there is no minimum forecast.","fine.helper":"The helper {id} is missing (text, up to 120 characters). With it you can change the values here.","fine.long":"The helper {id} is too short: {n} characters needed, {max} allowed. Set its maximum length to 120 in HA.","fine.foot":"The automation's values apply.","fine.changed":{"one":"{n} value differs from the automation.","other":"{n} values differ from the automation."},"fine.reset":"Use the automation's values","fine.off":"off","fine.never":"never","fine.hold.n":"Charge from the grid to the target first","fine.hold.n_sub":"Off: only hold what is already in the battery","fine.hold.t":"Hold for at most","fine.full.u":"Check time","fine.full.p":"Charging power","fine.full.w":"Final power from highest cell","fine.full.q":"Final power","fine.full.v":"Stop at highest cell","fine.full.v_hint":"Not below 3.65 V: only when a cell reaches about 3.65 V does the BMS report “full” and set the state of charge to 100 %.","fine.full.h":"Max. duration","fine.full.n":"Try again after at least","fine.res.a":"Lower when … below the reserve","fine.res.m":"Confirmation time","fine.gr.u":"Stage 1 from highest cell","fine.gr.p":"Stage 1 – power","fine.gr.v":"Stage 2 from highest cell","fine.gr.q":"Stage 2 – power","fine.gr.m":"Notify if the time left until the max. duration is less than","fine.dis.u":"Brake below (lowest cell)","fine.dis.s":"Only below this state of charge","fine.dis.l":"Let it run empty once every","fine.cal.a":"Time window from","fine.cal.e":"to","fine.cal.s":"Only below this state of charge","fine.cal.i":"Current per tower","fine.cal.i_hint":"Below about 1.9 A the BMS detects “rest” – leave some margin.","fine.cal.f":"Pass done below (lowest cell)","fine.cal.f_hint":"HVS 3.14 V, HVM 3.17 V.","fine.cal.t":"Pause after a complete pass","fine.feed_in.v":"Minimum forecast for tomorrow","d.rev":"What the automations did in the last few days, or would have done on “Active”. Tap a row to open the function.","chk.off_w":"off","chk.off":"Set to “Off” and records nothing. On “Observe” you see what it would do, without it stepping in.","chk.bad_w":"check","chk.bad":{"one":"Warning on {n} day. The messages below show what did not work.","other":"Warnings on {n} days. The messages below show what did not work."},"chk.acts_w":"acting","chk.acts":{"one":"Stepped in on {n} day. The dots on the curve show when.","other":"Stepped in on {n} days. The dots on the curve show when."},"chk.ready_w":"ready","chk.ready":"Active. No action was needed in this period.","chk.decide_w":"decide","chk.decide":{"one":"Would have stepped in on {n} day. The curve shows when. Whether “Active” or “Off” is up to you.","other":"Would have stepped in on {n} days. The curve shows when. Whether “Active” or “Off” is up to you."},"chk.collect_w":"collecting","chk.collect":{"one":"Would have stepped in on {n} day, but has only been observing since {since}. A few more days show whether it happens more often.","other":"Would have stepped in on {n} days, but has only been observing since {since}. A few more days show whether it happens more often."},"chk.wait_w":"waiting","chk.wait":"Observing. No matching case so far.","chk.c_e":"warning","chk.c_g":"stepped in","chk.c_w":"would have stepped in","chk.c_o":"off","chk.c_n":"no data","chk.c_none":"nothing","chk.k_w":"would have (Observe)","chk.k_g":"stepped in","chk.k_e":"warning","chk.k_o":"off","chk.sum_on":{"one":"{n} active","other":"{n} active"},"chk.sum_obs":{"one":"{n} observing","other":"{n} observing"},"chk.sum_off":{"one":"{n} off","other":"{n} off"},"chk.sum_dec":{"one":"{n} to decide","other":"{n} to decide"},"chk.sum_bad":{"one":"{n} to check","other":"{n} to check"},"chk.graph":"State of charge and reserve over the last 7 days with the automation's entries","chk.loading":"Loading history …","chk.nohist":"No state of charge history found.","chk.l_soc":"State of charge","chk.l_res":"Backup reserve","chk.l_would":"Reserve on “Active”","own.mode":"Control mode","own.free":"Inverter itself","own.base":"Base value","own.hand":"by hand","own.idle":"not charging from the grid","own.ext":"from outside, not this card","own.ext_v":"changed","own.lock":"Charge lock","own.lock_v":"Charging blocked","own.backup_v":"Backup power","fp.title":"Timeline","fp.view":"View","fp.plan":"Plan charge & hold","fp.handle":"Target and hold until","fp.go":"Start plan","fp.no":"Discard","fp.note":"Target, power, maximum duration and “hold until” are applied as with the sliders. Nothing starts before the confirmation.","fp.until":"until {t}","fp.hint_drag":"Drag the point or tap the chart: higher = charge more, further right = hold longer.","fp.busy":"{name} is running. Planning is possible again when nothing charges or holds.","fp.nofc":"Without a consumption profile and solar forecast the chart shows only the history.","fp.kwh":"from the grid","fp.dur":"Duration","fp.reach":"Target reached","fp.maxdur":"Maximum duration","fp.cost":"Cost (current price)","fp.after":"afterwards it lasts until","fp.v_dur":"{h} at {p}","fp.v_reach":"at {t}","fp.v_stop":"not quite, charging ends {t}","fp.v_cost":"approx. {c}","fp.v_nocharge":"nothing, holds {r}","fp.v_far":"beyond {t}","fp.v_sun":"the sun ({t})","fp.dur_short":"At {p}, charging to {target} takes about {h} h, but the maximum duration only goes up to {d} h. The battery then holds at the level reached.","fp.soon":"Coming up","fp.n_hold":"Charge & hold ends, the reserve goes back","fp.n_charge":"Charge from grid ends at the latest","fp.n_zp":"Schedule starts charge & hold","fp.n_full":"Full charge due (charges the following night)","fp.n_full_rem":"Full charge due (reminder only)","fp.n_sun":"The sun covers consumption again","fp.n_res":"The battery reaches the reserve","fp.est":"forecast","fp.aria":"State of charge over the last 12 and the next 24 hours","fp.res":"Reserve {r}","fp.now":"now","fp.l_soc":"State of charge","fp.l_fc":"Forecast","fp.l_plan":"your plan","fp.l_run":"running","fp.l_res":"Reserve","fp.l_pv":"Sun (forecast)","fp.setting":"Applying the timeline values …","fp.not_set":"The timeline values did not arrive. Please check target, power, maximum duration and “hold until”.","btn.close":"Close","full.skip":"Skip tonight","full.unskip":"Don't skip","full.skip_until":"skipped until {t}","full.skip_hint":"The next check time is skipped, then as set.","full.st_due_skip":"last full {ago} ({date}) · due – skipped until {t}","fp.n_full_skip":"Full charge no longer skipped","full.skip_after":"Then as set again.","winter.title":"Winter care","winter.confirm":"Active: if the battery is almost empty and the lowest cell stays below the threshold for many hours, HA starts “Charge & hold”: charge from the grid to the target and hold it for a while. Whether this helps the weak cell is not proven. Switch on?","winter.st_ready":"ready · lowest cell {cell} · charges to {target} when it stays below {u} for {h} h and the battery has at most {soc}","winter.st_count":"lowest cell below {u} since {since} · charges to {target} at {at}","winter.st_would":"lowest cell below {u} since {since} · would have charged to {target} at {at}","winter.st_run":"started Charge & hold · holds {target} until {to}","winter.st_skip":"skips: {why}","winter.why_backup":"power outage detected","winter.why_cal":"the calibration aid is intervening","d.winter":"Briefly charges from the grid when the weakest cell stays low for a long time while the battery is almost empty.","fine.winter.u":"Lowest cell below","fine.winter.s":"Only up to state of charge","fine.winter.h":"Low for","fine.winter.z":"Charge to","fine.winter.d":"Then hold for"},
  "it":{"title":"Controllo batteria","aria.mode":"Modalità","btn.start":"Avvia","btn.cancel":"Annulla","btn.stop":"Termina ora","btn.reset":"Ripristina","brake.title":"Freno di carica","brake.confirm":"Attivo: non appena una cella raggiunge il valore di avvio durante la carica, HA limita la potenza di carica FV sull'inverter (a passi del 20 %, mai sotto la potenza minima) e la rilascia di nuovo sotto il valore di rilascio. Attivare?","brake.activate":"Attiva","brake.log":"Ultimi interventi","readonly":"Comandi solo per amministratori","miss.helpers":"Mancano gli helper: {ids}. Senza il pacchetto di helper (akku_steuerung_helfer_en.yaml) e un'automazione dal blueprint fronius_akku_steuerung_en.yaml questa scheda non comanda nulla.","miss.link":"Guida: installazione","mode.Automatik":"Automatico","mode.Laden aus Netz":"Carica da rete","mode.Entladen":"Scarica","stage.Aus":"Spento","stage.Nur beobachten":"Osserva","stage.Aktiv":"Attivo","sl.power":"Potenza","sl.target":"SOC obiettivo","sl.duration":"Durata max.","sl.start":"Avvio da","sl.release":"Rilascio sotto","sl.min":"Potenza min.","ctip.nominal":"{c} C riferito alla capacità nominale di {cap} kWh","ctip.soh":" · {c} C riferito alla capacità residua di {cap} kWh (SoH {soh} %)","bst.off":"spento – l'inverter carica senza limitazioni da parte di HA","bst.active":"frena a {p} · cella più alta {cell} {u} (rilascio sotto {rel})","bst.observe":"ora frenerebbe a {p} (solo osservazione) · cella più alta {cell} {u}","bst.ready":"pronto · cella più alta {cell} {u} · interviene da {start}","bst.ready_observe":"pronto · cella più alta {cell} {u} · interviene da {start} (solo osservazione)","bst.still_limited":" · inverter ancora limitato","blog.none":"ancora nessuno – compare non appena una cella raggiunge il valore di avvio durante la carica","conf.reset":"L'inverter è attualmente controllato dall'esterno. Ripristinare le percentuali di carica e scarica al 100 % e il controllo su Automatico?","conf.charge":"Caricare dalla rete con una potenza richiesta di {p} fino a {target}","conf.discharge":"Scaricare la batteria con una potenza richiesta di {p} fino a {target}","conf.to_target":"raggiungere l'obiettivo","conf.until_end":", al massimo per {h} h ({end}).","conf.end":".","conf.discharge_note":" Ciò che la casa non consuma va in rete.","warn.charge":"L'obiettivo ({target} %) non è superiore allo stato di carica attuale ({soc} %).","warn.discharge":"L'obiettivo ({target} %) non è inferiore allo stato di carica attuale ({soc} %).","inv.auto":"Inverter: automatico","inv.auto_rates":"Inverter: automatico, ma percentuali {in} % / {out} %","inv.tap_auto":" · tocca «Automatico» per ripristinare","inv.force_charge":"Inverter: carica forzata fino a {p}","inv.force_discharge":"Inverter: scarica forzata fino a {p}","inv.external":" (avviata dall'esterno)","inv.brake":"Inverter: freno di carica attivo (carica fino a {p})","inv.limit":"Inverter: limitazione attiva (carica {in} %, scarica {out} %)","flow.charge":"in carica {p}","flow.discharge":"in scarica {p}","flow.idle":"a riposo","act.ends_at":"Termina a quota {target}","act.ends_down":"Termina scendendo a quota {target}","act.target":"obiettivo","act.or_latest":" o al più tardi alle ore {time}","act.end":".","cal.title":"Aiuto calibrazione","cal.confirm":"Attivo: di notte, nella fascia oraria dell'automazione e con stato di carica basso, HA limita la scarica a poche centinaia di watt, così il BMS può ricalibrare il proprio stato di carica (SOC calibration fine). Ciò che la casa richiede in più arriva in quel periodo dalla rete. Attivare?","cal.st_off":"spento","cal.st_ready":"pronto – interviene di notte con stato di carica basso","cal.st_observe":"solo osservazione – interverrebbe di notte con stato di carica basso (vedi registro)","cal.st_active":"limita la scarica a {p} · cella più bassa {u}","cal.last":" · ultimo ciclo completo {when}","cal.never":" · nessun ciclo completo finora","cal.bms":" · ultima calibrazione secondo il BMS {when} ({soc})","cal.log":"Aiuto calibrazione: {msg}","inv.cal":"Inverter: aiuto calibrazione attivo (scarica fino a {p})","eta.full":" · piena ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · dura fino alle ~{time}","eta.sun":" · dura fino al sole (~{time}, resta {soc} %)","hold.title":"Carica e mantieni","hold.start":"Avvia …","hold.stop":"Termina","hold.until":"Mantieni fino a","hold.plus":"+{h} h","hold.st_off":"spento · riserva di emergenza {r}","hold.st_charge":"in carica fino a {target} · poi mantiene fino a {until}","hold.st_hold":"mantiene {r} fino a {until} · in caso di blackout l'inverter rilascia la batteria","hold.st_start":"avvio …","hold.st_backup":"Alimentazione di emergenza attiva – l'inverter ha rilasciato la batteria","hold.st_restore":"spento · la riserva di emergenza è ancora a {r}, viene riportata a {b}","hold.no_reserve":"Riserva di emergenza non trovata (serve fronius_modbus con accesso web)","hold.conf_charge":"Caricare dalla rete con una potenza richiesta di {p} fino a {target}, poi mantenere fino a {until}.","hold.conf_hold":"Mantenere la batteria a {target} fino a {until}.","hold.conf_note":" Fino ad allora la batteria non si scarica sotto questo livello; la casa preleva dalla rete. In caso di blackout l'inverter rilascia la batteria da solo.","hold.warn_until":"«Mantieni fino a» deve essere nel futuro.","hold.chip":"Mantiene","hold.then":" · poi mantiene fino a {until}","hold.st_noraise":"attivo, ma la riserva di emergenza è solo a {r} – la batteria non viene mantenuta (vedi notifica, nuovo tentativo ogni 15 min)","hold.block_on":"carica bloccata (aggiunta modulo)","hold.block_wait":"segue il blocco di carica (aggiunta modulo)","hold.st_hold_block":"mantiene {r} fino a {until} · carica bloccata (aggiunta modulo) · in caso di blackout l'inverter rilascia solo la scarica","stage.Nur erinnern":"Ricorda","full.title":"Carica completa","full.confirm":"Attivo: se la batteria non è stata piena per {n} giorni, Home Assistant la carica di notte dalla rete al 100 % – fino a {kwh} kWh di corrente di rete per carica, a bassa potenza e con potenza finale da tensione di cella alta (impostazioni nell'automazione «guardiano carica completa»).","full.st_run":"sta caricando dalla rete al 100 % (guardiano carica completa)","full.st_unknown":"ultima carica completa: non ancora nota – conta da adesso","full.st_ok":"ultima carica completa {ago} ({date}) · prevista dal {due}","full.st_due_on":"ultima carica completa {ago} ({date}) · prevista – stanotte carica dalla rete al 100 %","full.st_due_obs":"ultima carica completa {ago} ({date}) · prevista – caricare una volta al 100 %","full.st_due_off":"ultima carica completa {ago} ({date})","full.today":"oggi","full.ago":{"one":"{n} giorno fa","other":"{n} giorni fa"},"dis.title":"Freno di scarica","dis.confirm":"Attivo: se la cella più bassa scende sotto la soglia alla fine della scarica (predefinito 3,00 V), HA alza la riserva di emergenza allo stato di carica attuale – la batteria smette di scaricarsi e la casa prende il resto dalla rete. Rilascio quando lo stato di carica torna 3 punti sopra, subito in caso di blackout. Ogni 14 giorni può scaricarsi una volta fino a vuota, perché il BMS possa calibrare. Attivare?","dis.st_off":"spento","dis.st_ready":"pronto – interviene alla fine della scarica quando la cella più bassa scende sotto la soglia · cella più bassa {u}","dis.st_observe":"solo osservazione – alzerebbe la riserva di emergenza alla fine della scarica (vedi registro) · cella più bassa {u}","dis.st_active":"trattiene la batteria: riserva di emergenza {r} (prima {v}) · cella più bassa {u} · rilascio quando lo stato di carica è 3 punti sopra","dis.log":"Freno di scarica: {msg}","grid.title":"Carica da rete dolce","grid.confirm":"Attivo: durante la carica da rete, HA riduce la potenza di carica da rete dell'inverter in due fasi non appena la cella più alta sale verso la fine. La carica dura un po' di più; non è ancora dimostrato che aiuti le celle. Attivare?","grid.st_off":"spento – durante la carica da rete la potenza impostata resta fino alla fine","grid.st_ready":"pronto – interviene durante la carica da rete quando la cella più alta sale verso la fine · cella più alta {cell} {u}","grid.st_ready_observe":"solo osservazione – ridurrebbe la potenza verso la fine della carica da rete (vedi registro) · cella più alta {cell} {u}","grid.st_active":"riduce la carica da rete a {p} (fase {s}) · cella più alta {cell} {u}","grid.st_observe":"ridurrebbe ora a {p} (fase {s}, solo osservazione) · cella più alta {cell} {u}","grid.log":"Carica da rete dolce: {msg}","res.title":"Riserva che segue","res.confirm":"Attiva: sotto il valore iniziale la batteria non si scarica più. Se scende per il consumo proprio del BMS, HA abbassa passo per passo la riserva dell'inverter (fino al limite inferiore), così l'inverter non ricarica dalla rete. Prima verificare con «Osserva» e un test sul proprio impianto. Attivare?","res.start":"Valore iniziale","res.floor":"Limite inferiore","res.st_off":"spenta – l'inverter mantiene la riserva impostata","res.st_ready":"pronta · batteria {soc} · mantiene da {start}","res.st_ready_observe":"solo osservazione · batteria {soc} · manterrebbe da {start} (vedi registro)","res.st_hold":"mantiene a {r} (inizio {start}) · da {since}","res.st_hold_observe":"manterrebbe a {r} (inizio {start}, solo osservazione) · da {since}","res.eta":{"one":" · ancora ~{n} giorno fino a {floor}","other":" · ancora ~{n} giorni fino a {floor}"},"res.at_floor":" · limite inferiore {floor} raggiunto – sotto l'inverter ricarica dalla rete","res.st_pause":"in pausa – {why}","res.why_hold":"Carica e mantieni","res.why_brake":"il freno di scarica mantiene la riserva","res.why_mode":"modalità batteria «{mode}»","res.no_entity":"Riserva dell'inverter non trovata – indicarla nella scheda sotto reserve_follow: → reserve:","auto.title":"Automazioni","auto.close":"Chiudi","chip.on":"attivo","chip.off":"spento","rev.title":"Verifica","rev.sub":{"one":"ultimo giorno · dal registro","other":"ultimi {n} giorni · dal registro"},"rev.did":{"one":"ha agito in {n} giorno","other":"ha agito in {n} giorni"},"rev.would":{"one":"avrebbe agito in {n} giorno (solo osservazione)","other":"avrebbe agito in {n} giorni (solo osservazione)"},"rev.warn":{"one":"avvisi in {n} giorno","other":"avvisi in {n} giorni"},"rev.none":"nessun intervento","rev.since":"da {date}","rev.last":"ultima volta {when}:","rev.loading":"lettura del registro …","rev.error":"registro non leggibile","rev.chip":{"one":"{n} giorno","other":"{n} giorni"},"zp.title":"Programma orario","zp.confirm":"Attiva: agli orari impostati HA avvia da solo «Carica e mantieni» e, se impostato così, carica dalla rete. Conviene solo se in quel momento l'elettricità costa molto meno. Attivare?","zp.st_off":"spento","zp.st_none":"nessun orario attivo","zp.st_next":"parte {day} alle {from}, carica fino a {target} e mantiene fino alle {to}","zp.st_next_hold":"parte {day} alle {from} e mantiene fino alle {to} senza caricare","zp.st_run":"in corso fino alle {to}","zp.st_skip":"sospeso fino alle {to}: {why}","zp.st_soon":"parte a breve …","zp.st_wait":"in attesa – l'automazione «Programma orario» è attiva e la riserva di emergenza è leggibile?","zp.st_observe":" · solo osservazione, non comanda nulla","zp.why_halten":"«Carica e mantieni» è già in corso","zp.why_modus":"la modalità batteria non è «Automatico»","zp.why_voll":"è prevista la carica completa","zp.why_leer":"SOC sotto il 10 %","zp.why_kurz":"restano meno di 15 minuti","zp.leg_charge":"carica, poi mantiene","zp.leg_hold":"mantiene soltanto","zp.daily":"ogni giorno","zp.row_charge":"Carica fino a {target}, poi mantieni","zp.row_hold":"Mantieni soltanto, senza caricare dalla rete","zp.add":"Aggiungi orario","zp.from":"Inizio","zp.to":"Fine","zp.days":"Giorni della settimana","zp.charge":"Carica e mantieni","zp.hold":"Mantieni soltanto","zp.save":"Salva","zp.del":"Elimina","zp.err_short":"Tra inizio e fine servono almeno 30 minuti.","zp.err_days":"Scegli almeno un giorno della settimana.","zp.err_overlap":"Si sovrappone a {slot}.","zp.hint_now":"Questo orario è in corso: parte subito dopo il salvataggio.","zp.hint_run":"In corso ora: obiettivo e fine valgono dalla prossima volta, un altro inizio termina «Carica e mantieni».","eig.title":"Autoconsumo","eig.auto":"Automatico","eig.manual":"Valore proprio","eig.target":"Immissione","eig.set":"Cambia","eig.confirm":"L'inverter mantiene allora al contatore sempre l'immissione scelta invece di 0 W, di notte anche dalla batteria. Utile ad esempio se regola anche un secondo accumulo. Cambiare?","eig.st_auto":"l'inverter regola a 0 W al contatore di rete","eig.st_manual":"l'inverter mantiene {p} di immissione al contatore di rete","eig.st_draw":"Attenzione: obiettivo {p} di prelievo – la batteria può caricare dalla rete senza fine","eig.st_wait":"modifica in corso …","peaks.title":"Picchi di carico","peaks.confirm":"Attiva: HA limita la carica dalla rete e taglia i picchi, secondo ciò che è acceso qui sotto. Tagliando i picchi, l'inverter preleva di continuo un po' di corrente dalla rete. Se nel frattempo HA si ferma, continua a caricare, nel peggiore dei casi finché la batteria è piena. Attivare?","peaks.now":"{month}: quarto d'ora più alto {kw} ({when})","peaks.none":"conta dal prossimo quarto d'ora intero","peaks.hint":"Quarto d'ora più alto di ogni mese in kW. Tratteggiato: il tuo limite di {p}.","peaks.la":"Limita la carica dalla rete","peaks.la_sub":"Casa e batteria insieme al massimo {p}","peaks.ka":"Taglia i picchi","peaks.ka_sub":"Prima che la batteria si scarichi, arriva poca corrente costante dalla rete","peaks.max":"Limite","peaks.below":"sotto","peaks.st_draw":"preleva {p} dalla rete","feed_in.title":"Immissione","feed_in.confirm":"Attiva: nei mesi scelti la batteria immette in rete all'orario impostato. Se nel frattempo HA si ferma, continua a scaricarsi fino alla riserva di emergenza. Attivare?","feed_in.until":"Fino alla carica","feed_in.months":"Mesi","feed_in.hint":"Solo nei mesi scelti. Con una previsione solare nell'automazione, solo se il giorno dopo è previsto abbastanza sole.","feed_in.st_none":"nessun mese scelto","feed_in.st_done":"finito, la batteria ha raggiunto {soc}","feed_in.st_run":"immette {p} finché la batteria è al {soc}, al più tardi fino alle {to}","feed_in.st_wait":"attende l'automazione o abbastanza sole","feed_in.st_next":"parte {day} alle {from}: {p} in rete finché la batteria è al {soc}","feed_in.st_month":"di nuovo da {month}","eig.st_by":"ora controllato da «{name}»","peaks.st_hand":"in pausa perché l'autoconsumo è stato cambiato a mano. Riattiva il livello per continuare","pg.load":"Carica","pg.reserve":"Riserva","pg.cells":"Protezione celle","pg.grid":"Rete","pg.back":"Tutte le funzioni","pg.more":"Altri valori si trovano nell'automazione","pg.less":"{name} meno","pg.plus":"{name} più","pg.days":"Al più tardi ogni","pg.day_n":{"one":"{n} giorno","other":"{n} giorni"},"pg.grid_charge":"Carica dalla rete","pg.wait":"in attesa: {name} è in corso","d.charge":"Carica subito fino all'obiettivo. Potenza e durata massima valgono anche per Carica e mantieni e per il programma orario.","d.hold":"Carica fino all'obiettivo e mantiene la batteria fino all'ora scelta. In caso di blackout l'inverter la rilascia.","d.zp":"Avvia Carica e mantieni a orari fissi.","d.full":"Se la batteria non è stata piena per molto tempo, di notte la carica dalla rete al 100 %. Dopo, lo stato di carica torna corretto.","d.res":"In inverno mantiene una riserva senza che l'inverter ricarichi dalla rete.","d.brk":"Riduce la carica solare quando una cella diventa troppo piena.","d.gr":"Verso la fine carica più lentamente dalla rete, così nessuna cella diventa troppo piena.","d.dis":"Mantiene la batteria quando la cella più debole scende troppo.","d.cal":"Di notte scarica lentamente, così la batteria può correggere il proprio stato di carica.","d.eig":"Normalmente l'inverter mantiene il punto di connessione alla rete a 0 W. Qui puoi impostare un valore tuo.","d.peaks":"Mantiene bassi i prelievi elevati dalla rete: durante la carica dalla rete e prima che la batteria sia vuota.","d.feed_in":"La sera immette nella rete energia dalla batteria.","rel.over":"Ha la precedenza su","rel.yield":"Cede il passo a","rel.uses":"Richiede","rel.used":"Usato da","rel.slow":"Rallenta","rel.slowed":"Rallentato da","now.ext":"La batteria è controllata dall'esterno","now.backup":"Blackout: la batteria alimenta la casa","now.charge":"La batteria si carica dalla rete fino a {target}","now.discharge":"La batteria si scarica fino a {target}","now.hold":"La batteria mantiene {r} fino a {until}","now.hold_sub":"Fino ad allora non si scarica oltre.","now.feed":"La batteria immette {p} nella rete","now.draw":"L'inverter preleva {p} dalla rete","now.brake":"La carica è rallentata","now.cal":"La batteria si scarica lentamente di proposito","now.stop":"La batteria non si scarica oltre","now.low_sub":"È alla riserva del {r}.","now.chg":"La batteria si carica con {p}","now.dis":"La batteria si scarica con {p}","now.idle":"La batteria è a riposo","now.auto":"L'inverter regola da solo","now.by":"Controllato da «{name}».","own.charge":"Carica al massimo","own.discharge":"Scarica al massimo","own.floor":"Riserva di emergenza","own.grid":"Potenza di carica da rete","own.meter":"Obiettivo al contatore","own.in":"{p} di immissione","own.out":"{p} di prelievo","hint.peaks":"attivo, ma «Limita la carica dalla rete» e «Taglia i picchi» sono entrambi spenti","hint.eig":"in attesa: in Autoconsumo è impostato un valore obiettivo proprio","hint.feed":"termina già al {start}, quanto mantiene «{name}»","hint.cal":"non entra mai in azione: «{name}» mantiene la batteria già dal {start}","hint.dur":"Per arrivare al {target} servono circa {h} h, ma il massimo impostato è {d} h. La batteria non verrà caricata fino all'obiettivo.","fine.title":"Impostazioni di dettaglio","fine.load":"Lettura dell'automazione …","fine.none":"Nessuna automazione adatta trovata. Le impostazioni di dettaglio richiedono i blueprint dal pacchetto 1.23.0.","fine.noforecast":"Nell'automazione non è impostata alcuna previsione FV – senza non c'è una previsione minima.","fine.helper":"Manca l'helper {id} (testo, al massimo 120 caratteri). Con esso puoi modificare i valori qui.","fine.long":"L'helper {id} è troppo corto: servono {n} caratteri, ne sono ammessi {max}. Imposta in HA la lunghezza massima a 120.","fine.foot":"Valgono i valori dell'automazione.","fine.changed":{"one":"{n} valore è diverso dall'automazione.","other":"{n} valori sono diversi dall'automazione."},"fine.reset":"Usa i valori dell'automazione","fine.off":"spento","fine.never":"mai","fine.hold.n":"Prima carica dalla rete fino all'obiettivo","fine.hold.n_sub":"Spento: mantiene solo ciò che è già nella batteria","fine.hold.t":"Mantieni al massimo","fine.full.u":"Ora di controllo","fine.full.p":"Potenza di carica","fine.full.w":"Potenza finale da cella più alta","fine.full.q":"Potenza finale","fine.full.v":"Interruzione da cella più alta","fine.full.v_hint":"Non sotto 3,65 V: solo quando una cella raggiunge circa 3,65 V il BMS segnala «pieno» e porta lo stato di carica al 100 %.","fine.full.h":"Durata max.","fine.full.n":"Nuovo tentativo non prima di","fine.res.a":"Abbassa quando … sotto la riserva","fine.res.m":"Tempo di conferma","fine.gr.u":"Livello 1 da cella più alta","fine.gr.p":"Livello 1 – potenza","fine.gr.v":"Livello 2 da cella più alta","fine.gr.q":"Livello 2 – potenza","fine.gr.m":"Avviso se alla durata max. manca meno di","fine.dis.u":"Frena sotto (cella più bassa)","fine.dis.s":"Solo sotto questo stato di carica","fine.dis.l":"Lascia scaricare del tutto una volta ogni","fine.cal.a":"Fascia oraria da","fine.cal.e":"a","fine.cal.s":"Solo sotto questo stato di carica","fine.cal.i":"Corrente per torre","fine.cal.i_hint":"Sotto circa 1,9 A il BMS riconosce «riposo» – lascia un po' di margine.","fine.cal.f":"Passaggio completo sotto (cella più bassa)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Pausa dopo un passaggio completo","fine.feed_in.v":"Previsione minima per domani","d.rev":"Cosa hanno fatto le automazioni negli ultimi giorni, o cosa avrebbero fatto con «Attivo». Tocca una riga per aprire la funzione.","chk.off_w":"spenta","chk.off":"È su «Spento» e non registra nulla. Con «Osserva» vedi cosa farebbe, senza che intervenga.","chk.bad_w":"da verificare","chk.bad":{"one":"Avviso in {n} giorno. I messaggi qui sotto mostrano cosa non ha funzionato.","other":"Avvisi in {n} giorni. I messaggi qui sotto mostrano cosa non ha funzionato."},"chk.acts_w":"interviene","chk.acts":{"one":"Ha agito in {n} giorno. I punti sulla curva mostrano quando.","other":"Ha agito in {n} giorni. I punti sulla curva mostrano quando."},"chk.ready_w":"pronta","chk.ready":"È attiva. Nel periodo non è servito alcun intervento.","chk.decide_w":"da decidere","chk.decide":{"one":"Avrebbe agito in {n} giorno. La curva mostra quando. «Attivo» o «Spento»: decidi tu.","other":"Avrebbe agito in {n} giorni. La curva mostra quando. «Attivo» o «Spento»: decidi tu."},"chk.collect_w":"raccoglie dati","chk.collect":{"one":"Avrebbe agito in {n} giorno, ma osserva solo dal {since}. Qualche giorno in più mostrerà se succede più spesso.","other":"Avrebbe agito in {n} giorni, ma osserva solo dal {since}. Qualche giorno in più mostrerà se succede più spesso."},"chk.wait_w":"in attesa","chk.wait":"In osservazione. Finora nessun caso adatto.","chk.c_e":"avviso","chk.c_g":"ha agito","chk.c_w":"avrebbe agito","chk.c_o":"spenta","chk.c_n":"nessun dato","chk.c_none":"niente","chk.k_w":"avrebbe (Osserva)","chk.k_g":"ha agito","chk.k_e":"avviso","chk.k_o":"spenta","chk.sum_on":{"one":"{n} attiva","other":"{n} attive"},"chk.sum_obs":{"one":"{n} in osservazione","other":"{n} in osservazione"},"chk.sum_off":{"one":"{n} spenta","other":"{n} spente"},"chk.sum_dec":{"one":"{n} da decidere","other":"{n} da decidere"},"chk.sum_bad":{"one":"{n} da verificare","other":"{n} da verificare"},"chk.graph":"Stato di carica e riserva degli ultimi 7 giorni con le voci dell'automazione","chk.loading":"Caricamento cronologia …","chk.nohist":"Nessuna cronologia dello stato di carica trovata.","chk.l_soc":"Stato di carica","chk.l_res":"Riserva di emergenza","chk.l_would":"Riserva con «Attivo»","own.mode":"Modalità di controllo","own.free":"Inverter stesso","own.base":"Valore base","own.hand":"a mano","own.idle":"non carica dalla rete","own.ext":"dall'esterno, non da questa scheda","own.ext_v":"modificata","own.lock":"Blocco di carica","own.lock_v":"Carica bloccata","own.backup_v":"Emergenza","fp.title":"Tabella di marcia","fp.view":"Mostra","fp.plan":"Pianifica Carica e mantieni","fp.handle":"Obiettivo e mantieni fino a","fp.go":"Avvia piano","fp.no":"Scarta","fp.note":"Obiettivo, potenza, durata massima e «Mantieni fino a» vengono applicati come con i cursori. Si avvia solo dopo la conferma.","fp.until":"fino a {t}","fp.hint_drag":"Trascina il punto o tocca il grafico: più in alto = carica di più, più a destra = mantieni più a lungo.","fp.busy":"{name} è in corso. Potrai pianificare di nuovo quando nulla carica o mantiene.","fp.nofc":"Senza profilo di consumo e previsione solare il grafico mostra solo l'andamento.","fp.kwh":"dalla rete","fp.dur":"Durata","fp.reach":"Obiettivo raggiunto","fp.maxdur":"Durata massima","fp.cost":"Costo (prezzo attuale)","fp.after":"poi dura fino a","fp.v_dur":"{h} a {p}","fp.v_reach":"alle {t}","fp.v_stop":"non del tutto, carica fino a {t}","fp.v_cost":"ca. {c}","fp.v_nocharge":"niente, mantiene {r}","fp.v_far":"oltre {t}","fp.v_sun":"quando arriva il sole ({t})","fp.dur_short":"A {p}, caricare fino a {target} richiede circa {h} h, ma la durata massima arriva solo a {d} h. La batteria mantiene poi il livello raggiunto.","fp.soon":"In arrivo","fp.n_hold":"Carica e mantieni termina, la riserva viene ripristinata","fp.n_charge":"La carica da rete termina al più tardi","fp.n_zp":"Il programma orario avvia Carica e mantieni","fp.n_full":"Carica completa prevista (carica la notte seguente)","fp.n_full_rem":"Carica completa prevista (solo promemoria)","fp.n_sun":"Il sole copre di nuovo il consumo","fp.n_res":"La batteria raggiunge la riserva","fp.est":"previsione","fp.aria":"Stato di carica delle ultime 12 e delle prossime 24 ore","fp.res":"Riserva {r}","fp.now":"ora","fp.l_soc":"Stato di carica","fp.l_fc":"Previsione","fp.l_plan":"il tuo piano","fp.l_run":"in corso","fp.l_res":"Riserva","fp.l_pv":"Sole (previsione)","fp.setting":"Applicazione dei valori della tabella di marcia …","fp.not_set":"I valori della tabella di marcia non sono arrivati. Controlla obiettivo, potenza, durata massima e «Mantieni fino a».","btn.close":"Chiudi","full.skip":"Sospendi stanotte","full.unskip":"Non sospendere","full.skip_until":"sospesa fino a {t}","full.skip_hint":"La prossima ora di controllo salta, poi come impostato.","full.st_due_skip":"ultima carica completa {ago} ({date}) · prevista – sospesa fino a {t}","fp.n_full_skip":"Carica completa non più sospesa","full.skip_after":"Poi di nuovo come impostato.","winter.title":"Protezione invernale","winter.confirm":"Attiva: se la batteria è quasi vuota e la cella più bassa resta per molte ore sotto la soglia, HA avvia «Carica e mantieni»: carica dalla rete fino all'obiettivo e lo mantiene per un po'. Non è dimostrato che aiuti la cella debole. Attivare?","winter.st_ready":"pronta · cella più bassa {cell} · carica fino a {target} se resta {h} h sotto {u} e la batteria ha al massimo {soc}","winter.st_count":"cella più bassa sotto {u} da {since} · alle {at} carica fino a {target}","winter.st_would":"cella più bassa sotto {u} da {since} · alle {at} avrebbe caricato fino a {target}","winter.st_run":"ha avviato Carica e mantieni · mantiene {target} fino a {to}","winter.st_skip":"sospesa: {why}","winter.why_backup":"blackout rilevato","winter.why_cal":"l'aiuto calibrazione sta intervenendo","d.winter":"Ricarica brevemente dalla rete quando, a batteria quasi vuota, la cella più debole resta bassa a lungo.","fine.winter.u":"Cella più bassa sotto","fine.winter.s":"Stato di carica al massimo","fine.winter.h":"Bassa per","fine.winter.z":"Carica fino a","fine.winter.d":"Poi mantieni per"},
  "fr":{"title":"Pilotage batterie","aria.mode":"Mode","btn.start":"Démarrer","btn.cancel":"Annuler","btn.stop":"Arrêter","btn.reset":"Réinitialiser","brake.title":"Frein de charge","brake.confirm":"Actif : dès qu'une cellule atteint la valeur de démarrage pendant la charge, HA limite la puissance de charge PV sur l'onduleur (par paliers de 20 %, jamais en dessous de la puissance minimale) et la libère à nouveau sous la valeur de libération. Activer ?","brake.activate":"Activer","brake.log":"Dernières interventions","readonly":"Commandes réservées aux admins","miss.helpers":"Entrées manquantes : {ids}. Sans le paquet d'entrées (akku_steuerung_helfer_en.yaml) et une automatisation issue du blueprint fronius_akku_steuerung_en.yaml, cette carte ne pilote rien.","miss.link":"Guide : installation","mode.Automatik":"Automatique","mode.Laden aus Netz":"Charge réseau","mode.Entladen":"Décharge","stage.Aus":"Désactivé","stage.Nur beobachten":"Observation","stage.Aktiv":"Actif","sl.power":"Puissance","sl.target":"SOC cible","sl.duration":"Durée max.","sl.start":"Démarrage à","sl.release":"Libération sous","sl.min":"Puissance min.","ctip.nominal":"{c} C par rapport à la capacité nominale de {cap} kWh","ctip.soh":" · {c} C par rapport à la capacité restante de {cap} kWh (SoH {soh} %)","bst.off":"désactivé – l'onduleur charge sans limitation par HA","bst.active":"freine à {p} · cellule la plus haute {cell} {u} (libération sous {rel})","bst.observe":"freinerait maintenant à {p} (observation seule) · cellule la plus haute {cell} {u}","bst.ready":"prêt · cellule la plus haute {cell} {u} · agit dès {start}","bst.ready_observe":"prêt · cellule la plus haute {cell} {u} · agit dès {start} (observation seule)","bst.still_limited":" · onduleur encore limité","blog.none":"aucune pour l'instant – apparaît dès qu'une cellule atteint la valeur de démarrage pendant la charge","conf.reset":"L'onduleur est actuellement piloté de l'extérieur. Remettre les taux de charge et de décharge à 100 % et le pilotage sur Automatique ?","conf.charge":"Charger depuis le réseau avec une puissance demandée de {p} jusqu'à {target}","conf.discharge":"Décharger la batterie avec une puissance demandée de {p} jusqu'à {target}","conf.to_target":"l'objectif","conf.until_end":", au plus tard après {h} h ({end}).","conf.end":".","conf.discharge_note":" Ce dont la maison n'a pas besoin part dans le réseau.","warn.charge":"L'objectif ({target} %) n'est pas supérieur à l'état de charge actuel ({soc} %).","warn.discharge":"L'objectif ({target} %) n'est pas inférieur à l'état de charge actuel ({soc} %).","inv.auto":"Onduleur : automatique","inv.auto_rates":"Onduleur : automatique, mais taux {in} % / {out} %","inv.tap_auto":" · touchez « Automatique » pour réinitialiser","inv.force_charge":"Onduleur : charge forcée jusqu'à {p}","inv.force_discharge":"Onduleur : décharge forcée jusqu'à {p}","inv.external":" (lancée de l'extérieur)","inv.brake":"Onduleur : frein de charge actif (charge jusqu'à {p})","inv.limit":"Onduleur : limitation active (charge {in} %, décharge {out} %)","flow.charge":"charge {p}","flow.discharge":"décharge {p}","flow.idle":"au repos","act.ends_at":"Se termine à {target}","act.ends_down":"Se termine après décharge jusqu'à {target}","act.target":"l'objectif","act.or_latest":" ou au plus tard à {time}","act.end":".","cal.title":"Aide à l'étalonnage","cal.confirm":"Actif : la nuit, dans la plage horaire de l'automatisation et à faible état de charge, HA limite la décharge à quelques centaines de watts pour que le BMS puisse recalibrer son état de charge (SOC calibration fine). Ce dont la maison a besoin en plus provient alors du réseau. Activer ?","cal.st_off":"désactivée","cal.st_ready":"prête – agit la nuit à faible état de charge","cal.st_observe":"observe seulement – agirait la nuit à faible état de charge (voir journal)","cal.st_active":"limite la décharge à {p} · cellule la plus basse {u}","cal.last":" · dernier passage complet {when}","cal.never":" · aucun passage complet pour l'instant","cal.bms":" · dernier étalonnage selon le BMS {when} ({soc})","cal.log":"Aide à l'étalonnage : {msg}","inv.cal":"Onduleur : aide à l'étalonnage active (décharge jusqu'à {p})","eta.full":" · pleine ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · tient jusqu'à ~{time}","eta.sun":" · tient jusqu'au soleil (~{time}, reste {soc} %)","hold.title":"Charger et maintenir","hold.start":"Démarrer …","hold.stop":"Terminer","hold.until":"Maintenir jusqu'à","hold.plus":"+{h} h","hold.st_off":"désactivé · réserve de secours {r}","hold.st_charge":"charge jusqu'à {target} · puis maintient jusqu'à {until}","hold.st_hold":"maintient {r} jusqu'à {until} · en cas de coupure, l'onduleur libère la batterie","hold.st_start":"démarrage …","hold.st_backup":"Alimentation de secours active – l'onduleur a libéré la batterie","hold.st_restore":"désactivé · la réserve de secours est encore à {r}, elle est remise à {b}","hold.no_reserve":"Réserve de secours introuvable (fronius_modbus avec accès web requis)","hold.conf_charge":"Charger depuis le réseau avec une puissance demandée de {p} jusqu'à {target}, puis maintenir jusqu'à {until}.","hold.conf_hold":"Maintenir la batterie à {target} jusqu'à {until}.","hold.conf_note":" D'ici là, la batterie ne se décharge pas en dessous de ce niveau ; la maison prend le courant du réseau. En cas de coupure, l'onduleur libère lui-même la batterie.","hold.warn_until":"« Maintenir jusqu'à » doit être dans le futur.","hold.chip":"Maintien","hold.then":" · puis maintien jusqu'à {until}","hold.st_noraise":"activé, mais la réserve de secours n'est qu'à {r} – la batterie n'est pas maintenue (voir la notification, nouvel essai toutes les 15 min)","hold.block_on":"charge bloquée (ajout de module)","hold.block_wait":"blocage de charge à suivre (ajout de module)","hold.st_hold_block":"maintient {r} jusqu'à {until} · charge bloquée (ajout de module) · en cas de coupure, l'onduleur ne libère que la décharge","stage.Nur erinnern":"Rappeler","full.title":"Charge complète","full.confirm":"Actif : si la batterie n'a pas été pleine depuis {n} jours, Home Assistant la charge la nuit depuis le réseau à 100 % – jusqu'à {kwh} kWh de courant réseau par charge, à faible puissance et avec une puissance finale dès une tension de cellule élevée (réglages dans l'automatisation « gardien de charge complète »).","full.st_run":"charge depuis le réseau à 100 % (gardien de charge complète)","full.st_unknown":"dernière charge complète : pas encore connue – compte à partir de maintenant","full.st_ok":"dernière charge complète {ago} ({date}) · due à partir du {due}","full.st_due_on":"dernière charge complète {ago} ({date}) · due – charge depuis le réseau à 100 % cette nuit","full.st_due_obs":"dernière charge complète {ago} ({date}) · due – charger une fois à 100 %","full.st_due_off":"dernière charge complète {ago} ({date})","full.today":"aujourd'hui","full.ago":{"one":"il y a {n} jour","other":"il y a {n} jours"},"dis.title":"Frein de décharge","dis.confirm":"Actif : si la cellule la plus basse passe sous le seuil en fin de décharge (3,00 V par défaut), HA relève la réserve de secours à l'état de charge actuel – la batterie cesse de se décharger et la maison prend le reste sur le réseau. Libération dès que l'état de charge repasse 3 points au-dessus, immédiatement en cas de coupure. Tous les 14 jours, elle peut se vider une fois pour que le BMS s'étalonne. Activer ?","dis.st_off":"désactivé","dis.st_ready":"prêt – agit en fin de décharge quand la cellule la plus basse passe sous le seuil · cellule la plus basse {u}","dis.st_observe":"observe seulement – relèverait la réserve de secours en fin de décharge (voir journal) · cellule la plus basse {u}","dis.st_active":"retient la batterie : réserve de secours {r} (avant {v}) · cellule la plus basse {u} · libérée dès que l'état de charge est 3 points au-dessus","dis.log":"Frein de décharge : {msg}","grid.title":"Charge réseau douce","grid.confirm":"Actif : pendant la charge depuis le réseau, HA réduit la puissance de charge réseau de l'onduleur en deux paliers dès que la cellule la plus haute monte en fin de charge. La charge dure un peu plus longtemps ; il n'est pas encore prouvé que cela aide les cellules. Activer ?","grid.st_off":"désactivé – pendant la charge réseau, la puissance réglée reste jusqu'à la fin","grid.st_ready":"prêt – agit pendant la charge réseau quand la cellule la plus haute monte en fin de charge · cellule la plus haute {cell} {u}","grid.st_ready_observe":"observe seulement – réduirait la puissance en fin de charge réseau (voir journal) · cellule la plus haute {cell} {u}","grid.st_active":"réduit la charge réseau à {p} (palier {s}) · cellule la plus haute {cell} {u}","grid.st_observe":"réduirait maintenant à {p} (palier {s}, observe seulement) · cellule la plus haute {cell} {u}","grid.log":"Charge réseau douce : {msg}","res.title":"Réserve suiveuse","res.confirm":"Actif : sous la valeur de départ, la batterie ne se décharge plus. Si elle baisse par la consommation propre du BMS, HA abaisse pas à pas la réserve de l'onduleur (jusqu'à la limite basse) pour qu'il ne recharge pas depuis le réseau. Vérifier d'abord avec « Observation » et un essai sur sa propre installation. Activer ?","res.start":"Valeur de départ","res.floor":"Limite basse","res.st_off":"désactivée – l'onduleur garde la réserve réglée","res.st_ready":"prête · batterie {soc} · maintient dès {start}","res.st_ready_observe":"observation seule · batterie {soc} · maintiendrait dès {start} (voir journal)","res.st_hold":"maintient à {r} (départ {start}) · depuis {since}","res.st_hold_observe":"maintiendrait à {r} (départ {start}, observation seule) · depuis {since}","res.eta":{"one":" · encore ~{n} jour jusqu'à {floor}","other":" · encore ~{n} jours jusqu'à {floor}"},"res.at_floor":" · limite basse {floor} atteinte – en dessous l'onduleur recharge depuis le réseau","res.st_pause":"en pause – {why}","res.why_hold":"Charger et maintenir","res.why_brake":"le frein de décharge maintient la réserve","res.why_mode":"mode batterie « {mode} »","res.no_entity":"Réserve de l'onduleur introuvable – l'indiquer dans la carte sous reserve_follow: → reserve:","auto.title":"Automatismes","auto.close":"Fermer","chip.on":"actif","chip.off":"arrêt","rev.title":"Bilan de santé","rev.sub":{"one":"dernier jour · d'après le journal","other":"{n} derniers jours · d'après le journal"},"rev.did":{"one":"a agi {n} jour","other":"a agi {n} jours"},"rev.would":{"one":"aurait agi {n} jour (observation seule)","other":"aurait agi {n} jours (observation seule)"},"rev.warn":{"one":"avertissement sur {n} jour","other":"avertissements sur {n} jours"},"rev.none":"aucune intervention","rev.since":"depuis le {date}","rev.last":"dernière fois {when} :","rev.loading":"lecture du journal …","rev.error":"journal illisible","rev.chip":{"one":"{n} jour","other":"{n} jours"},"zp.title":"Programme horaire","zp.confirm":"Actif : aux heures réglées, HA lance « Charger et maintenir » tout seul et, si c'est réglé ainsi, charge depuis le réseau. Cela ne vaut la peine que si l'électricité est alors nettement moins chère. Activer ?","zp.st_off":"désactivé","zp.st_none":"aucun horaire activé","zp.st_next":"démarre {day} à {from}, charge jusqu'à {target} et maintient jusqu'à {to}","zp.st_next_hold":"démarre {day} à {from} et maintient jusqu'à {to} sans charger","zp.st_run":"en cours jusqu'à {to}","zp.st_skip":"suspendu jusqu'à {to} : {why}","zp.st_soon":"démarre bientôt …","zp.st_wait":"en attente – l'automatisation « Programme horaire » fonctionne-t-elle et la réserve de secours est-elle lisible ?","zp.st_observe":" · observation seule, ne commande rien","zp.why_halten":"« Charger et maintenir » est déjà en cours","zp.why_modus":"le mode batterie n'est pas « Automatique »","zp.why_voll":"la charge complète est due","zp.why_leer":"SOC inférieur à 10 %","zp.why_kurz":"il reste moins de 15 minutes","zp.leg_charge":"charge, puis maintient","zp.leg_hold":"maintient seulement","zp.daily":"tous les jours","zp.row_charge":"Charger jusqu'à {target}, puis maintenir","zp.row_hold":"Maintenir seulement, sans charger depuis le réseau","zp.add":"Ajouter un horaire","zp.from":"Début","zp.to":"Fin","zp.days":"Jours de la semaine","zp.charge":"Charger et maintenir","zp.hold":"Maintenir seulement","zp.save":"Enregistrer","zp.del":"Supprimer","zp.err_short":"Il faut au moins 30 minutes entre le début et la fin.","zp.err_days":"Choisir au moins un jour de la semaine.","zp.err_overlap":"Chevauche {slot}.","zp.hint_now":"Cet horaire est en cours : démarre dès l'enregistrement.","zp.hint_run":"En cours : la cible et la fin s'appliquent la prochaine fois, un autre début termine « Charger et maintenir ».","eig.title":"Autoconsommation","eig.auto":"Automatique","eig.manual":"Valeur propre","eig.target":"Injection","eig.set":"Changer","eig.confirm":"L'onduleur maintient alors en permanence au compteur l'injection choisie au lieu de 0 W, la nuit aussi depuis la batterie. Utile par exemple si un second stockage régule également. Changer ?","eig.st_auto":"l'onduleur régule à 0 W au compteur réseau","eig.st_manual":"l'onduleur maintient {p} d'injection au compteur réseau","eig.st_draw":"Attention : cible de {p} de soutirage – la batterie peut charger sans fin depuis le réseau","eig.st_wait":"changement en cours …","peaks.title":"Pics de charge","peaks.confirm":"Actif : HA limite la charge depuis le réseau et écrête les pics, selon ce qui est activé ci-dessous. Pour écrêter, l'onduleur prélève en continu un peu de courant sur le réseau. Si HA tombe en panne, il continue à charger, au pire jusqu'à ce que la batterie soit pleine. Activer ?","peaks.now":"{month} : quart d'heure le plus élevé {kw} ({when})","peaks.none":"compte à partir du prochain quart d'heure entier","peaks.hint":"Quart d'heure le plus élevé de chaque mois en kW. En pointillé : ta limite de {p}.","peaks.la":"Limiter la charge réseau","peaks.la_sub":"Maison et batterie ensemble au maximum {p}","peaks.ka":"Écrêter les pics","peaks.ka_sub":"Avant que la batterie soit vide, un peu de courant arrive régulièrement du réseau","peaks.max":"Limite","peaks.below":"sous","peaks.st_draw":"prélève {p} sur le réseau","feed_in.title":"Injection","feed_in.confirm":"Actif : pendant les mois choisis, la batterie injecte dans le réseau à l'heure réglée. Si HA tombe en panne, elle continue à se décharger jusqu'à la réserve de secours. Activer ?","feed_in.until":"Jusqu'au niveau","feed_in.months":"Mois","feed_in.hint":"Seulement pendant les mois choisis. Avec une prévision solaire dans l'automatisation, seulement s'il y a assez de soleil le lendemain.","feed_in.st_none":"aucun mois choisi","feed_in.st_done":"terminé, la batterie a atteint {soc}","feed_in.st_run":"injecte {p} jusqu'à ce que la batterie soit à {soc}, au plus tard jusqu'à {to}","feed_in.st_wait":"attend l'automatisation ou assez de soleil","feed_in.st_next":"démarre {day} à {from} : {p} vers le réseau jusqu'à ce que la batterie soit à {soc}","feed_in.st_month":"de nouveau à partir de {month}","eig.st_by":"actuellement piloté par « {name} »","peaks.st_hand":"en pause car l'autoconsommation a été modifiée à la main. Réactive le niveau pour continuer","pg.load":"Charge","pg.reserve":"Réserve","pg.cells":"Protection des cellules","pg.grid":"Réseau","pg.back":"Toutes les fonctions","pg.more":"D'autres valeurs se trouvent dans l'automatisation","pg.less":"{name} moins","pg.plus":"{name} plus","pg.days":"Au plus tard tous les","pg.day_n":{"one":"{n} jour","other":"{n} jours"},"pg.grid_charge":"Charger depuis le réseau","pg.wait":"en attente : {name} est en cours","d.charge":"Charge immédiatement jusqu'à la cible. La puissance et la durée maximale valent aussi pour Charger et maintenir et pour le programme horaire.","d.hold":"Charge jusqu'à la cible et maintient la batterie jusqu'à l'heure choisie. En cas de coupure, l'onduleur la libère.","d.zp":"Lance Charger et maintenir à heures fixes.","d.full":"Si la batterie n'a pas été pleine depuis longtemps, elle se charge la nuit depuis le réseau à 100 %. L'état de charge est ensuite de nouveau exact.","d.res":"Garde une réserve en hiver sans que l'onduleur ne recharge depuis le réseau.","d.brk":"Ralentit la charge solaire quand une cellule devient trop pleine.","d.gr":"Charge plus lentement depuis le réseau vers la fin, pour qu'aucune cellule ne devienne trop pleine.","d.dis":"Maintient la batterie quand la cellule la plus faible descend trop bas.","d.cal":"Décharge lentement la nuit pour que la batterie puisse corriger son état de charge.","d.eig":"Normalement, l'onduleur maintient le raccordement au réseau à 0 W. Ici, vous pouvez définir votre propre valeur.","d.peaks":"Limite les forts soutirages sur le réseau : pendant la charge depuis le réseau et avant que la batterie soit vide.","d.feed_in":"Injecte le soir l'énergie de la batterie dans le réseau.","rel.over":"A la priorité sur","rel.yield":"Cède la place à","rel.uses":"Nécessite","rel.used":"Utilisé par","rel.slow":"Ralentit","rel.slowed":"Ralenti par","now.ext":"La batterie est pilotée de l'extérieur","now.backup":"Coupure de courant : la batterie alimente la maison","now.charge":"La batterie se charge depuis le réseau jusqu'à {target}","now.discharge":"La batterie se décharge jusqu'à {target}","now.hold":"La batterie maintient {r} jusqu'à {until}","now.hold_sub":"D'ici là, elle ne se décharge pas davantage.","now.feed":"La batterie injecte {p} dans le réseau","now.draw":"L'onduleur soutire {p} du réseau","now.brake":"La charge est ralentie","now.cal":"La batterie se décharge lentement exprès","now.stop":"La batterie ne se décharge plus","now.low_sub":"Elle est à sa réserve de {r}.","now.chg":"La batterie se charge à {p}","now.dis":"La batterie se décharge à {p}","now.idle":"La batterie est au repos","now.auto":"L'onduleur régule lui-même","now.by":"Piloté par « {name} ».","own.charge":"Charge au maximum","own.discharge":"Décharge au maximum","own.floor":"Réserve de secours","own.grid":"Puissance de charge réseau","own.meter":"Cible au compteur","own.in":"{p} d'injection","own.out":"{p} de soutirage","hint.peaks":"actif, mais « Limiter la charge réseau » et « Écrêter les pics » sont tous deux désactivés","hint.eig":"en attente : une valeur cible propre est réglée sous Autoconsommation","hint.feed":"s'arrête déjà à {start}, ce que maintient « {name} »","hint.cal":"n'entre jamais en jeu : « {name} » maintient déjà la batterie à partir de {start}","hint.dur":"Atteindre {target} prend environ {h} h, mais le maximum réglé est de {d} h. La batterie ne sera pas chargée jusqu'à la cible.","fine.title":"Réglages fins","fine.load":"Lecture de l'automatisation …","fine.none":"Aucune automatisation correspondante trouvée. Les réglages fins nécessitent les blueprints à partir du paquet 1.23.0.","fine.noforecast":"L'automatisation n'a pas de prévision solaire – sans elle, il n'y a pas de prévision minimale.","fine.helper":"L'entrée {id} manque (texte, 120 caractères au plus). Avec elle, les valeurs se modifient ici.","fine.long":"L'entrée {id} est trop courte : {n} caractères nécessaires, {max} autorisés. Régler sa longueur maximale à 120 dans HA.","fine.foot":"Les valeurs de l'automatisation s'appliquent.","fine.changed":{"one":"{n} valeur diffère de l'automatisation.","other":"{n} valeurs diffèrent de l'automatisation."},"fine.reset":"Utiliser les valeurs de l'automatisation","fine.off":"désactivé","fine.never":"jamais","fine.hold.n":"Charger d'abord depuis le réseau jusqu'à la cible","fine.hold.n_sub":"Désactivé : maintenir seulement ce qui est déjà dans la batterie","fine.hold.t":"Maintenir au plus","fine.full.u":"Heure de contrôle","fine.full.p":"Puissance de charge","fine.full.w":"Puissance finale dès cellule la plus haute","fine.full.q":"Puissance finale","fine.full.v":"Arrêt dès cellule la plus haute","fine.full.v_hint":"Pas sous 3,65 V : ce n'est qu'à environ 3,65 V sur une cellule que le BMS signale « plein » et met l'état de charge à 100 %.","fine.full.h":"Durée max.","fine.full.n":"Nouvel essai au plus tôt après","fine.res.a":"Baisser dès … sous la réserve","fine.res.m":"Temps de confirmation","fine.gr.u":"Palier 1 dès cellule la plus haute","fine.gr.p":"Palier 1 – puissance","fine.gr.v":"Palier 2 dès cellule la plus haute","fine.gr.q":"Palier 2 – puissance","fine.gr.m":"Avertir s'il reste moins jusqu'à la durée max. que","fine.dis.u":"Freiner sous (cellule la plus basse)","fine.dis.s":"Seulement sous cet état de charge","fine.dis.l":"Laisser se vider complètement une fois tous les","fine.cal.a":"Plage horaire de","fine.cal.e":"à","fine.cal.s":"Seulement sous cet état de charge","fine.cal.i":"Courant par tour","fine.cal.i_hint":"Sous environ 1,9 A, le BMS détecte « repos » – garder un peu de marge.","fine.cal.f":"Passage terminé sous (cellule la plus basse)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Pause après un passage complet","fine.feed_in.v":"Prévision minimale pour demain","d.rev":"Ce que les automatismes ont fait ces derniers jours, ou auraient fait en « Actif ». Touchez une ligne pour ouvrir la fonction.","chk.off_w":"désactivée","chk.off":"Sur « Désactivé », elle n'enregistre rien. En « Observation », vous voyez ce qu'elle ferait, sans qu'elle intervienne.","chk.bad_w":"à vérifier","chk.bad":{"one":"Avertissement sur {n} jour. Les messages ci-dessous montrent ce qui n'a pas fonctionné.","other":"Avertissements sur {n} jours. Les messages ci-dessous montrent ce qui n'a pas fonctionné."},"chk.acts_w":"agit","chk.acts":{"one":"A agi {n} jour. Les points sur la courbe indiquent quand.","other":"A agi {n} jours. Les points sur la courbe indiquent quand."},"chk.ready_w":"prête","chk.ready":"Elle est active. Aucune intervention n'a été nécessaire sur la période.","chk.decide_w":"à décider","chk.decide":{"one":"Aurait agi {n} jour. La courbe indique quand. « Actif » ou « Désactivé » : à vous de décider.","other":"Aurait agi {n} jours. La courbe indique quand. « Actif » ou « Désactivé » : à vous de décider."},"chk.collect_w":"collecte encore","chk.collect":{"one":"Aurait agi {n} jour, mais n'observe que depuis le {since}. Quelques jours de plus montreront si cela arrive plus souvent.","other":"Aurait agi {n} jours, mais n'observe que depuis le {since}. Quelques jours de plus montreront si cela arrive plus souvent."},"chk.wait_w":"en attente","chk.wait":"En observation. Aucun cas correspondant jusqu'ici.","chk.c_e":"avertissement","chk.c_g":"a agi","chk.c_w":"aurait agi","chk.c_o":"désactivée","chk.c_n":"aucune donnée","chk.c_none":"rien","chk.k_w":"aurait (Observation)","chk.k_g":"a agi","chk.k_e":"avertissement","chk.k_o":"désactivée","chk.sum_on":{"one":"{n} active","other":"{n} actives"},"chk.sum_obs":{"one":"{n} en observation","other":"{n} en observation"},"chk.sum_off":{"one":"{n} désactivée","other":"{n} désactivées"},"chk.sum_dec":{"one":"{n} à décider","other":"{n} à décider"},"chk.sum_bad":{"one":"{n} à vérifier","other":"{n} à vérifier"},"chk.graph":"État de charge et réserve des 7 derniers jours avec les entrées de l'automatisme","chk.loading":"Chargement de l'historique …","chk.nohist":"Aucun historique de l'état de charge trouvé.","chk.l_soc":"État de charge","chk.l_res":"Réserve de secours","chk.l_would":"Réserve en « Actif »","own.mode":"Mode de pilotage","own.free":"Onduleur lui-même","own.base":"Valeur de base","own.hand":"à la main","own.idle":"ne charge pas depuis le réseau","own.ext":"de l'extérieur, pas cette carte","own.ext_v":"modifié","own.lock":"Blocage de charge","own.lock_v":"Charge bloquée","own.backup_v":"Secours","fp.title":"Feuille de route","fp.view":"Afficher","fp.plan":"Planifier Charger et maintenir","fp.handle":"Cible et maintien jusqu'à","fp.go":"Lancer le plan","fp.no":"Abandonner","fp.note":"Cible, puissance, durée maximale et « Maintenir jusqu'à » sont repris comme avec les curseurs. Rien ne démarre avant la confirmation.","fp.until":"jusqu'à {t}","fp.hint_drag":"Faites glisser le point ou touchez le graphique : plus haut = charger plus, plus à droite = maintenir plus longtemps.","fp.busy":"{name} est en cours. La planification redevient possible quand rien ne charge ni ne maintient.","fp.nofc":"Sans profil de consommation ni prévision solaire, le graphique ne montre que l'historique.","fp.kwh":"depuis le réseau","fp.dur":"Durée","fp.reach":"Cible atteinte","fp.maxdur":"Durée maximale","fp.cost":"Coût (prix actuel)","fp.after":"ensuite, elle tient jusqu'à","fp.v_dur":"{h} à {p}","fp.v_reach":"à {t}","fp.v_stop":"pas tout à fait, charge jusqu'à {t}","fp.v_cost":"env. {c}","fp.v_nocharge":"rien, maintient {r}","fp.v_far":"au-delà de {t}","fp.v_sun":"l'arrivée du soleil ({t})","fp.dur_short":"À {p}, charger jusqu'à {target} prend environ {h} h, mais la durée maximale ne va que jusqu'à {d} h. La batterie se maintient alors au niveau atteint.","fp.soon":"À venir","fp.n_hold":"Charger et maintenir se termine, la réserve est rétablie","fp.n_charge":"La charge réseau se termine au plus tard","fp.n_zp":"Le programme horaire lance Charger et maintenir","fp.n_full":"Charge complète due (charge la nuit suivante)","fp.n_full_rem":"Charge complète due (rappel seulement)","fp.n_sun":"Le soleil couvre de nouveau la consommation","fp.n_res":"La batterie atteint la réserve","fp.est":"prévision","fp.aria":"État de charge des 12 dernières et des 24 prochaines heures","fp.res":"Réserve {r}","fp.now":"maintenant","fp.l_soc":"État de charge","fp.l_fc":"Prévision","fp.l_plan":"votre plan","fp.l_run":"en cours","fp.l_res":"Réserve","fp.l_pv":"Soleil (prévision)","fp.setting":"Application des valeurs de la feuille de route …","fp.not_set":"Les valeurs de la feuille de route ne sont pas arrivées. Vérifier la cible, la puissance, la durée maximale et « Maintenir jusqu'à ».","btn.close":"Fermer","full.skip":"Suspendre cette nuit","full.unskip":"Ne pas suspendre","full.skip_until":"suspendue jusqu'à {t}","full.skip_hint":"La prochaine heure de contrôle est ignorée, ensuite comme réglé.","full.st_due_skip":"dernière charge complète {ago} ({date}) · due – suspendue jusqu'à {t}","fp.n_full_skip":"La charge complète n'est plus suspendue","full.skip_after":"Puis à nouveau comme réglé.","winter.title":"Protection hivernale","winter.confirm":"Actif : si la batterie est presque vide et que la cellule la plus basse reste sous le seuil pendant de nombreuses heures, HA lance « Charger et maintenir » : charge depuis le réseau jusqu'à la cible et maintien pendant un moment. Rien ne prouve que cela aide la cellule faible. Activer ?","winter.st_ready":"prête · cellule la plus basse {cell} · charge jusqu'à {target} si elle reste {h} h sous {u} et que la batterie a au plus {soc}","winter.st_count":"cellule la plus basse sous {u} depuis {since} · charge jusqu'à {target} à {at}","winter.st_would":"cellule la plus basse sous {u} depuis {since} · aurait chargé jusqu'à {target} à {at}","winter.st_run":"a lancé Charger et maintenir · maintient {target} jusqu'à {to}","winter.st_skip":"suspendue : {why}","winter.why_backup":"coupure de courant détectée","winter.why_cal":"l'aide à l'étalonnage agit","d.winter":"Recharge brièvement depuis le réseau quand la cellule la plus faible reste basse longtemps, batterie presque vide.","fine.winter.u":"Cellule la plus basse sous","fine.winter.s":"État de charge au plus","fine.winter.h":"Basse pendant","fine.winter.z":"Charger jusqu'à","fine.winter.d":"Puis maintenir pendant"},
  "es":{"title":"Control de batería","aria.mode":"Modo","btn.start":"Iniciar","btn.cancel":"Cancelar","btn.stop":"Detener ahora","btn.reset":"Restablecer","brake.title":"Freno de carga","brake.confirm":"Activo: en cuanto una celda alcanza el valor de inicio durante la carga, HA limita la potencia de carga FV en el inversor (en pasos del 20 %, nunca por debajo de la potencia mínima) y la vuelve a liberar por debajo del valor de liberación. ¿Activar?","brake.activate":"Activar","brake.log":"Últimas intervenciones","readonly":"Controles solo para administradores","miss.helpers":"Faltan ayudantes: {ids}. Sin el paquete de ayudantes (akku_steuerung_helfer_en.yaml) y una automatización del blueprint fronius_akku_steuerung_en.yaml, esta tarjeta no controla nada.","miss.link":"Guía: instalación","mode.Automatik":"Automático","mode.Laden aus Netz":"Cargar de la red","mode.Entladen":"Descargar","stage.Aus":"Apagado","stage.Nur beobachten":"Observar","stage.Aktiv":"Activo","sl.power":"Potencia","sl.target":"SOC objetivo","sl.duration":"Duración máx.","sl.start":"Inicio desde","sl.release":"Liberación bajo","sl.min":"Potencia mín.","ctip.nominal":"{c} C respecto a la capacidad nominal de {cap} kWh","ctip.soh":" · {c} C respecto a la capacidad restante de {cap} kWh (SoH {soh} %)","bst.off":"apagado – el inversor carga sin limitación por parte de HA","bst.active":"frena a {p} · celda más alta {cell} {u} (liberación bajo {rel})","bst.observe":"ahora frenaría a {p} (solo observación) · celda más alta {cell} {u}","bst.ready":"listo · celda más alta {cell} {u} · actúa desde {start}","bst.ready_observe":"listo · celda más alta {cell} {u} · actúa desde {start} (solo observación)","bst.still_limited":" · inversor aún limitado","blog.none":"ninguna todavía – aparece en cuanto una celda alcanza el valor de inicio durante la carga","conf.reset":"El inversor está siendo controlado desde fuera. ¿Restablecer las tasas de carga y descarga al 100 % y el control a Automático?","conf.charge":"Cargar de la red con una potencia solicitada de {p} hasta {target}","conf.discharge":"Descargar la batería con una potencia solicitada de {p} hasta {target}","conf.to_target":"el objetivo","conf.until_end":", como máximo {h} h ({end}).","conf.end":".","conf.discharge_note":" Lo que la casa no necesita va a la red.","warn.charge":"El objetivo ({target} %) no está por encima del estado de carga actual ({soc} %).","warn.discharge":"El objetivo ({target} %) no está por debajo del estado de carga actual ({soc} %).","inv.auto":"Inversor: automático","inv.auto_rates":"Inversor: automático, pero tasas {in} % / {out} %","inv.tap_auto":" · toque «Automático» para restablecer","inv.force_charge":"Inversor: carga forzada de hasta {p}","inv.force_discharge":"Inversor: descarga forzada de hasta {p}","inv.external":" (iniciada desde fuera)","inv.brake":"Inversor: freno de carga activo (carga hasta {p})","inv.limit":"Inversor: limitación activa (carga {in} %, descarga {out} %)","flow.charge":"cargando {p}","flow.discharge":"descargando {p}","flow.idle":"en reposo","act.ends_at":"Termina en {target}","act.ends_down":"Termina al bajar hasta {target}","act.target":"el objetivo","act.or_latest":" o, como muy tarde, a las {time}","act.end":".","cal.title":"Ayuda de calibración","cal.confirm":"Activo: por la noche, dentro de la franja horaria de la automatización y con un estado de carga bajo, HA limita la descarga a unos cientos de vatios para que el BMS pueda recalibrar su estado de carga (SOC calibration fine). Lo que la casa necesite de más llega entonces de la red. ¿Activar?","cal.st_off":"apagada","cal.st_ready":"lista – actúa por la noche con estado de carga bajo","cal.st_observe":"solo observa – actuaría por la noche con estado de carga bajo (ver registro)","cal.st_active":"limita la descarga a {p} · celda más baja {u}","cal.last":" · último ciclo completo {when}","cal.never":" · aún ningún ciclo completo","cal.bms":" · última calibración según el BMS {when} ({soc})","cal.log":"Ayuda de calibración: {msg}","inv.cal":"Inversor: ayuda de calibración activa (descarga hasta {p})","eta.full":" · llena ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · dura hasta ~{time}","eta.sun":" · dura hasta el sol (~{time}, quedan {soc} %)","hold.title":"Cargar y mantener","hold.start":"Iniciar …","hold.stop":"Terminar","hold.until":"Mantener hasta","hold.plus":"+{h} h","hold.st_off":"apagado · reserva de emergencia {r}","hold.st_charge":"cargando hasta {target} · luego mantiene hasta {until}","hold.st_hold":"mantiene {r} hasta {until} · en un apagón el inversor libera la batería","hold.st_start":"iniciando …","hold.st_backup":"Alimentación de emergencia activa – el inversor ha liberado la batería","hold.st_restore":"apagado · la reserva de emergencia sigue en {r}, se restablece a {b}","hold.no_reserve":"Reserva de emergencia no encontrada (se necesita fronius_modbus con acceso web)","hold.conf_charge":"Cargar de la red con una potencia solicitada de {p} hasta {target} y luego mantener hasta {until}.","hold.conf_hold":"Mantener la batería en {target} hasta {until}.","hold.conf_note":" Hasta entonces la batería no se descarga por debajo de este nivel; la casa toma la energía de la red. En un apagón el inversor libera la batería por sí mismo.","hold.warn_until":"«Mantener hasta» debe estar en el futuro.","hold.chip":"Mantiene","hold.then":" · luego mantener hasta {until}","hold.st_noraise":"activo, pero la reserva de emergencia solo está en {r} – la batería no se mantiene (ver notificación, nuevo intento cada 15 min)","hold.block_on":"carga bloqueada (añadir módulo)","hold.block_wait":"sigue el bloqueo de carga (añadir módulo)","hold.st_hold_block":"mantiene {r} hasta {until} · carga bloqueada (añadir módulo) · en un apagón el inversor solo libera la descarga","stage.Nur erinnern":"Recordar","full.title":"Carga completa","full.confirm":"Activo: si la batería no ha estado llena en {n} días, Home Assistant la carga de noche desde la red al 100 %: hasta {kwh} kWh de red por carga, con poca potencia y potencia final a partir de una tensión de celda alta (ajustes en la automatización «vigilante de carga completa»).","full.st_run":"cargando desde la red al 100 % (vigilante de carga completa)","full.st_unknown":"última carga completa: aún desconocida – cuenta desde ahora","full.st_ok":"última carga completa {ago} ({date}) · toca a partir del {due}","full.st_due_on":"última carga completa {ago} ({date}) · toca – esta noche carga de la red al 100 %","full.st_due_obs":"última carga completa {ago} ({date}) · toca – cargar una vez al 100 %","full.st_due_off":"última carga completa {ago} ({date})","full.today":"hoy","full.ago":{"one":"hace {n} día","other":"hace {n} días"},"dis.title":"Freno de descarga","dis.confirm":"Activo: si la celda más baja cae por debajo del umbral al final de la descarga (3,00 V por defecto), HA sube la reserva de emergencia al estado de carga actual – la batería deja de descargarse y la casa toma el resto de la red. Se libera cuando el estado de carga vuelve a estar 3 puntos por encima, de inmediato en un apagón. Cada 14 días puede vaciarse una vez para que el BMS se calibre. ¿Activar?","dis.st_off":"apagado","dis.st_ready":"listo – actúa al final de la descarga cuando la celda más baja cae por debajo del umbral · celda más baja {u}","dis.st_observe":"solo observa – subiría la reserva de emergencia al final de la descarga (ver registro) · celda más baja {u}","dis.st_active":"retiene la batería: reserva de emergencia {r} (antes {v}) · celda más baja {u} · se libera cuando el estado de carga esté 3 puntos por encima","dis.log":"Freno de descarga: {msg}","grid.title":"Carga suave de la red","grid.confirm":"Activo: al cargar de la red, HA reduce la potencia de carga de red del inversor en dos pasos en cuanto la celda más alta sube hacia el final. La carga tarda algo más; aún no está demostrado que ayude a las celdas. ¿Activar?","grid.st_off":"apagado – al cargar de la red, la potencia ajustada se mantiene hasta el final","grid.st_ready":"listo – actúa al cargar de la red cuando la celda más alta sube hacia el final · celda más alta {cell} {u}","grid.st_ready_observe":"solo observa – reduciría la potencia hacia el final de la carga de red (ver registro) · celda más alta {cell} {u}","grid.st_active":"reduce la carga de red a {p} (paso {s}) · celda más alta {cell} {u}","grid.st_observe":"reduciría ahora a {p} (paso {s}, solo observa) · celda más alta {cell} {u}","grid.log":"Carga suave de la red: {msg}","res.title":"Reserva que acompaña","res.confirm":"Activa: por debajo del valor inicial la batería ya no se descarga. Si baja por el consumo propio del BMS, HA reduce paso a paso la reserva del inversor (hasta el límite inferior) para que no recargue desde la red. Comprobar antes con «Observar» y una prueba en la propia instalación. ¿Activar?","res.start":"Valor inicial","res.floor":"Límite inferior","res.st_off":"apagada – el inversor mantiene la reserva configurada","res.st_ready":"lista · batería {soc} · mantiene desde {start}","res.st_ready_observe":"solo observa · batería {soc} · mantendría desde {start} (ver registro)","res.st_hold":"mantiene en {r} (inicio {start}) · desde {since}","res.st_hold_observe":"mantendría en {r} (inicio {start}, solo observa) · desde {since}","res.eta":{"one":" · quedan ~{n} día hasta {floor}","other":" · quedan ~{n} días hasta {floor}"},"res.at_floor":" · límite inferior {floor} alcanzado – por debajo el inversor recarga desde la red","res.st_pause":"en pausa – {why}","res.why_hold":"Cargar y mantener","res.why_brake":"el freno de descarga mantiene la reserva","res.why_mode":"modo de batería «{mode}»","res.no_entity":"Reserva del inversor no encontrada – indicarla en la tarjeta en reserve_follow: → reserve:","auto.title":"Automatizaciones","auto.close":"Cerrar","chip.on":"activado","chip.off":"desactivado","rev.title":"Revisión","rev.sub":{"one":"último día · del registro","other":"últimos {n} días · del registro"},"rev.did":{"one":"actuó {n} día","other":"actuó {n} días"},"rev.would":{"one":"habría actuado {n} día (solo observación)","other":"habría actuado {n} días (solo observación)"},"rev.warn":{"one":"avisos en {n} día","other":"avisos en {n} días"},"rev.none":"ninguna intervención","rev.since":"desde el {date}","rev.last":"última vez {when}:","rev.loading":"leyendo el registro …","rev.error":"registro no legible","rev.chip":{"one":"{n} día","other":"{n} días"},"zp.title":"Horario","zp.confirm":"Activo: a las horas fijadas, HA inicia «Cargar y mantener» por sí solo y, si está configurado así, carga de la red. Solo compensa si entonces la electricidad es claramente más barata. ¿Activar?","zp.st_off":"apagado","zp.st_none":"ninguna hora activada","zp.st_next":"empieza {day} a las {from}, carga hasta {target} y mantiene hasta las {to}","zp.st_next_hold":"empieza {day} a las {from} y mantiene hasta las {to} sin cargar","zp.st_run":"en marcha hasta las {to}","zp.st_skip":"en pausa hasta las {to}: {why}","zp.st_soon":"empieza enseguida …","zp.st_wait":"esperando: ¿funciona la automatización «Horario» y se puede leer la reserva de emergencia?","zp.st_observe":" · solo observa, no conmuta nada","zp.why_halten":"«Cargar y mantener» ya está en marcha","zp.why_modus":"el modo de batería no es «Automático»","zp.why_voll":"toca la carga completa","zp.why_leer":"SOC inferior al 10 %","zp.why_kurz":"quedan menos de 15 minutos","zp.leg_charge":"carga y luego mantiene","zp.leg_hold":"solo mantiene","zp.daily":"a diario","zp.row_charge":"Cargar hasta {target} y luego mantener","zp.row_hold":"Solo mantener, sin cargar de la red","zp.add":"Añadir hora","zp.from":"Inicio","zp.to":"Fin","zp.days":"Días de la semana","zp.charge":"Cargar y mantener","zp.hold":"Solo mantener","zp.save":"Guardar","zp.del":"Eliminar","zp.err_short":"Entre el inicio y el fin debe haber al menos 30 minutos.","zp.err_days":"Elige al menos un día de la semana.","zp.err_overlap":"Se solapa con {slot}.","zp.hint_now":"Esta hora está en curso: empieza en cuanto se guarde.","zp.hint_run":"En marcha: el objetivo y el fin valen a partir de la próxima vez; otro inicio termina «Cargar y mantener».","eig.title":"Autoconsumo","eig.auto":"Automático","eig.manual":"Valor propio","eig.target":"Inyección","eig.set":"Cambiar","eig.confirm":"El inversor mantiene entonces siempre en el contador la inyección elegida en vez de 0 W, de noche también desde la batería. Útil, por ejemplo, si un segundo acumulador también regula. ¿Cambiar?","eig.st_auto":"el inversor regula a 0 W en el contador de red","eig.st_manual":"el inversor mantiene {p} de inyección en el contador de red","eig.st_draw":"Atención: objetivo de {p} de consumo de red – la batería puede cargar de la red sin fin","eig.st_wait":"cambiando …","peaks.title":"Picos de carga","peaks.confirm":"Activo: HA limita la carga desde la red y recorta los picos, según lo que esté activado abajo. Al recortar picos, el inversor toma continuamente algo de corriente de la red. Si HA falla mientras tanto, sigue cargando, en el peor caso hasta que la batería esté llena. ¿Activar?","peaks.now":"{month}: cuarto de hora más alto {kw} ({when})","peaks.none":"cuenta desde el próximo cuarto de hora completo","peaks.hint":"Cuarto de hora más alto de cada mes en kW. Línea discontinua: tu límite de {p}.","peaks.la":"Limitar la carga de la red","peaks.la_sub":"Casa y batería juntas como máximo {p}","peaks.ka":"Recortar picos","peaks.ka_sub":"Antes de que la batería se vacíe, llega poca corriente constante de la red","peaks.max":"Límite","peaks.below":"bajo","peaks.st_draw":"toma {p} de la red","feed_in.title":"Inyección","feed_in.confirm":"Activo: en los meses elegidos la batería inyecta a la red a la hora fijada. Si HA falla mientras tanto, sigue descargándose hasta la reserva de emergencia. ¿Activar?","feed_in.until":"Hasta la carga","feed_in.months":"Meses","feed_in.hint":"Solo en los meses elegidos. Con una previsión solar en la automatización, solo si al día siguiente se espera suficiente sol.","feed_in.st_none":"ningún mes elegido","feed_in.st_done":"terminado, la batería ha llegado al {soc}","feed_in.st_run":"inyecta {p} hasta que la batería esté al {soc}, como tarde hasta las {to}","feed_in.st_wait":"espera a la automatización o a que haya suficiente sol","feed_in.st_next":"empieza {day} a las {from}: {p} a la red hasta que la batería esté al {soc}","feed_in.st_month":"de nuevo desde {month}","eig.st_by":"ahora controlado por «{name}»","peaks.st_hand":"en pausa porque el autoconsumo se cambió a mano. Vuelve a activar el nivel para continuar","pg.load":"Carga","pg.reserve":"Reserva","pg.cells":"Protección de celdas","pg.grid":"Red","pg.back":"Todas las funciones","pg.more":"Hay más valores en la automatización","pg.less":"{name} menos","pg.plus":"{name} más","pg.days":"Como muy tarde cada","pg.day_n":{"one":"{n} día","other":"{n} días"},"pg.grid_charge":"Cargar de la red","pg.wait":"en espera: {name} está en marcha","d.charge":"Carga de inmediato hasta el objetivo. La potencia y la duración máxima valen también para Cargar y mantener y para el horario.","d.hold":"Carga hasta el objetivo y mantiene la batería hasta la hora elegida. En un apagón el inversor la libera.","d.zp":"Inicia Cargar y mantener a horas fijas.","d.full":"Si la batería lleva mucho tiempo sin llenarse, se carga de noche desde la red al 100 %. Después el estado de carga vuelve a ser correcto.","d.res":"Mantiene una reserva en invierno sin que el inversor recargue desde la red.","d.brk":"Frena la carga solar cuando una celda se llena demasiado.","d.gr":"Al final carga más despacio desde la red para que ninguna celda se llene demasiado.","d.dis":"Mantiene la batería cuando la celda más débil baja demasiado.","d.cal":"Descarga despacio por la noche para que la batería pueda corregir su estado de carga.","d.eig":"Normalmente el inversor mantiene la conexión a la red en 0 W. Aquí puede fijar un valor propio.","d.peaks":"Mantiene bajos los consumos altos de la red: al cargar desde la red y antes de que la batería se vacíe.","d.feed_in":"Por la tarde inyecta energía de la batería en la red.","rel.over":"Tiene prioridad sobre","rel.yield":"Cede el paso a","rel.uses":"Necesita","rel.used":"Usado por","rel.slow":"Frena","rel.slowed":"Frenado por","now.ext":"La batería se controla desde fuera","now.backup":"Apagón: la batería abastece la casa","now.charge":"La batería se carga desde la red hasta {target}","now.discharge":"La batería se descarga hasta {target}","now.hold":"La batería mantiene {r} hasta {until}","now.hold_sub":"Hasta entonces no se descarga más.","now.feed":"La batería inyecta {p} en la red","now.draw":"El inversor toma {p} de la red","now.brake":"La carga está frenada","now.cal":"La batería se descarga despacio a propósito","now.stop":"La batería no se descarga más","now.low_sub":"Está en su reserva del {r}.","now.chg":"La batería se carga con {p}","now.dis":"La batería se descarga con {p}","now.idle":"La batería está en reposo","now.auto":"El inversor regula por sí mismo","now.by":"Controlado por «{name}».","own.charge":"Carga como máximo","own.discharge":"Descarga como máximo","own.floor":"Reserva de emergencia","own.grid":"Potencia de carga de red","own.meter":"Objetivo en contador","own.in":"{p} de inyección","own.out":"{p} de consumo","hint.peaks":"activo, pero «Limitar la carga de la red» y «Recortar picos» están ambos apagados","hint.eig":"en espera: en Autoconsumo hay un valor objetivo propio","hint.feed":"termina ya en {start}, lo que mantiene «{name}»","hint.cal":"nunca llega a actuar: «{name}» ya mantiene la batería desde {start}","hint.dur":"Llegar a {target} lleva unas {h} h, pero el máximo ajustado es de {d} h. La batería no se cargará hasta el objetivo.","fine.title":"Ajustes finos","fine.load":"Leyendo la automatización …","fine.none":"No se encontró ninguna automatización adecuada. Los ajustes finos necesitan los blueprints a partir del paquete 1.23.0.","fine.noforecast":"La automatización no tiene previsión solar – sin ella no hay previsión mínima.","fine.helper":"Falta el ayudante {id} (texto, como máximo 120 caracteres). Con él se pueden cambiar los valores aquí.","fine.long":"El ayudante {id} es demasiado corto: se necesitan {n} caracteres, se permiten {max}. Pon su longitud máxima a 120 en HA.","fine.foot":"Se aplican los valores de la automatización.","fine.changed":{"one":"{n} valor difiere de la automatización.","other":"{n} valores difieren de la automatización."},"fine.reset":"Usar los valores de la automatización","fine.off":"apagado","fine.never":"nunca","fine.hold.n":"Cargar antes desde la red hasta el objetivo","fine.hold.n_sub":"Apagado: solo mantener lo que ya hay en la batería","fine.hold.t":"Mantener como máximo","fine.full.u":"Hora de comprobación","fine.full.p":"Potencia de carga","fine.full.w":"Potencia final desde celda más alta","fine.full.q":"Potencia final","fine.full.v":"Corte desde celda más alta","fine.full.v_hint":"No por debajo de 3,65 V: solo cuando una celda llega a unos 3,65 V el BMS indica «lleno» y pone el estado de carga al 100 %.","fine.full.h":"Duración máx.","fine.full.n":"Nuevo intento como pronto tras","fine.res.a":"Bajar desde … por debajo de la reserva","fine.res.m":"Tiempo de confirmación","fine.gr.u":"Nivel 1 desde celda más alta","fine.gr.p":"Nivel 1 – potencia","fine.gr.v":"Nivel 2 desde celda más alta","fine.gr.q":"Nivel 2 – potencia","fine.gr.m":"Avisar si hasta la duración máx. queda menos de","fine.dis.u":"Frenar por debajo de (celda más baja)","fine.dis.s":"Solo por debajo de este estado de carga","fine.dis.l":"Dejar que se vacíe del todo una vez cada","fine.cal.a":"Franja horaria de","fine.cal.e":"a","fine.cal.s":"Solo por debajo de este estado de carga","fine.cal.i":"Corriente por torre","fine.cal.i_hint":"Por debajo de unos 1,9 A el BMS detecta «reposo» – deja algo de margen.","fine.cal.f":"Pasada terminada por debajo de (celda más baja)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Pausa tras una pasada completa","fine.feed_in.v":"Previsión mínima para mañana","d.rev":"Lo que las automatizaciones hicieron en los últimos días o habrían hecho con «Activo». Toca una fila para abrir la función.","chk.off_w":"apagado","chk.off":"Está en «Apagado» y no registra nada. Con «Observar» ves lo que haría, sin que actúe.","chk.bad_w":"revisar","chk.bad":{"one":"Aviso en {n} día. Los mensajes de abajo muestran qué no funcionó.","other":"Avisos en {n} días. Los mensajes de abajo muestran qué no funcionó."},"chk.acts_w":"actúa","chk.acts":{"one":"Actuó en {n} día. Los puntos de la curva muestran cuándo.","other":"Actuó en {n} días. Los puntos de la curva muestran cuándo."},"chk.ready_w":"listo","chk.ready":"Está activo. En este periodo no hizo falta actuar.","chk.decide_w":"decidir","chk.decide":{"one":"Habría actuado en {n} día. La curva muestra cuándo. Si «Activo» o «Apagado», lo decides tú.","other":"Habría actuado en {n} días. La curva muestra cuándo. Si «Activo» o «Apagado», lo decides tú."},"chk.collect_w":"recopilando","chk.collect":{"one":"Habría actuado en {n} día, pero solo observa desde {since}. Unos días más mostrarán si pasa más a menudo.","other":"Habría actuado en {n} días, pero solo observa desde {since}. Unos días más mostrarán si pasa más a menudo."},"chk.wait_w":"esperando","chk.wait":"Observa. Aún sin ningún caso adecuado.","chk.c_e":"aviso","chk.c_g":"actuó","chk.c_w":"habría actuado","chk.c_o":"apagado","chk.c_n":"sin datos","chk.c_none":"nada","chk.k_w":"habría (Observar)","chk.k_g":"actuó","chk.k_e":"aviso","chk.k_o":"apagado","chk.sum_on":{"one":"{n} activa","other":"{n} activas"},"chk.sum_obs":{"one":"{n} observa","other":"{n} observan"},"chk.sum_off":{"one":"{n} apagada","other":"{n} apagadas"},"chk.sum_dec":{"one":"{n} por decidir","other":"{n} por decidir"},"chk.sum_bad":{"one":"{n} por revisar","other":"{n} por revisar"},"chk.graph":"Estado de carga y reserva de los últimos 7 días con las entradas de la automatización","chk.loading":"Cargando historial …","chk.nohist":"No se encontró historial del estado de carga.","chk.l_soc":"Estado de carga","chk.l_res":"Reserva de emergencia","chk.l_would":"Reserva con «Activo»","own.mode":"Modo de control","own.free":"El propio inversor","own.base":"Valor base","own.hand":"a mano","own.idle":"no carga de la red","own.ext":"desde fuera, no esta tarjeta","own.ext_v":"cambiado","own.lock":"Bloqueo de carga","own.lock_v":"Carga bloqueada","own.backup_v":"Emergencia","fp.title":"Línea de tiempo","fp.view":"Ver","fp.plan":"Planear Cargar y mantener","fp.handle":"Objetivo y mantener hasta","fp.go":"Iniciar plan","fp.no":"Descartar","fp.note":"Objetivo, potencia, duración máxima y «Mantener hasta» se aplican como con los reguladores. Nada se inicia antes de confirmar.","fp.until":"hasta {t}","fp.hint_drag":"Arrastra el punto o toca la curva: más arriba = cargar más, más a la derecha = mantener más tiempo.","fp.busy":"{name} está en marcha. Podrás volver a planear cuando nada cargue ni mantenga.","fp.nofc":"Sin perfil de consumo ni previsión solar, la curva solo muestra el historial.","fp.kwh":"de la red","fp.dur":"Duración","fp.reach":"Objetivo alcanzado","fp.maxdur":"Duración máxima","fp.cost":"Coste (precio actual)","fp.after":"después dura hasta","fp.v_dur":"{h} con {p}","fp.v_reach":"{t}","fp.v_stop":"no del todo, carga hasta {t}","fp.v_cost":"aprox. {c}","fp.v_nocharge":"nada, mantiene {r}","fp.v_far":"después de {t}","fp.v_sun":"el sol ({t})","fp.dur_short":"Con {p}, cargar hasta {target} lleva unas {h} h, pero la duración máxima solo llega a {d} h. La batería se mantiene entonces en el nivel alcanzado.","fp.soon":"Próximamente","fp.n_hold":"Cargar y mantener termina, la reserva se restablece","fp.n_charge":"Cargar de la red termina como muy tarde","fp.n_zp":"El horario inicia Cargar y mantener","fp.n_full":"Toca la carga completa (carga la noche siguiente)","fp.n_full_rem":"Toca la carga completa (solo recordatorio)","fp.n_sun":"El sol vuelve a cubrir el consumo","fp.n_res":"La batería llega a la reserva","fp.est":"previsión","fp.aria":"Estado de carga de las últimas 12 y las próximas 24 horas","fp.res":"Reserva {r}","fp.now":"ahora","fp.l_soc":"Estado de carga","fp.l_fc":"Previsión","fp.l_plan":"tu plan","fp.l_run":"en marcha","fp.l_res":"Reserva","fp.l_pv":"Sol (previsión)","fp.setting":"Aplicando valores de la línea de tiempo …","fp.not_set":"Los valores de la línea de tiempo no llegaron. Revisa objetivo, potencia, duración máxima y «Mantener hasta».","btn.close":"Cerrar","full.skip":"Omitir esta noche","full.unskip":"No omitir","full.skip_until":"omitida hasta {t}","full.skip_hint":"Se omite la próxima hora de comprobación; luego, según lo ajustado.","full.st_due_skip":"última carga completa {ago} ({date}) · toca – omitida hasta {t}","fp.n_full_skip":"Carga completa ya no omitida","full.skip_after":"Luego, de nuevo como está ajustado.","winter.title":"Cuidado invernal","winter.confirm":"Activo: si la batería está casi vacía y la celda más baja pasa muchas horas por debajo del umbral, HA inicia «Cargar y mantener»: carga de la red hasta el objetivo y lo mantiene un tiempo. No está demostrado que esto ayude a la celda débil. ¿Activar?","winter.st_ready":"listo · celda más baja {cell} · carga hasta {target} si pasa {h} h por debajo de {u} y la batería tiene como máximo {soc}","winter.st_count":"celda más baja por debajo de {u} desde {since} · carga hasta {target} a partir de {at}","winter.st_would":"celda más baja por debajo de {u} desde {since} · habría cargado hasta {target} a partir de {at}","winter.st_run":"inició Cargar y mantener · mantiene {target} hasta {to}","winter.st_skip":"en pausa: {why}","winter.why_backup":"apagón detectado","winter.why_cal":"la ayuda de calibración está actuando","d.winter":"Carga brevemente de la red cuando la celda más débil pasa mucho tiempo baja con la batería casi vacía.","fine.winter.u":"Celda más baja por debajo de","fine.winter.s":"Solo hasta estado de carga","fine.winter.h":"Baja durante","fine.winter.z":"Cargar hasta","fine.winter.d":"Luego mantener"},
  "pt":{"title":"Gestão da bateria","aria.mode":"Modo","btn.start":"Iniciar","btn.cancel":"Cancelar","btn.stop":"Parar agora","btn.reset":"Redefinir","brake.title":"Travão de carga","brake.confirm":"Ativo: assim que uma célula atingir o valor de início durante a carga, o HA limita a potência de carga FV no inversor (em passos de 20 %, nunca abaixo da potência mínima) e retira o limite abaixo do valor de fim. Ativar?","brake.activate":"Ativar","brake.log":"Últimas intervenções","readonly":"Comandos só para administradores","miss.helpers":"Faltam auxiliares: {ids}. Sem o pacote de auxiliares (akku_steuerung_helfer_en.yaml) e uma automação do blueprint fronius_akku_steuerung_en.yaml, este cartão não controla nada.","miss.link":"Guia: instalação","mode.Automatik":"Automático","mode.Laden aus Netz":"Carregar da rede","mode.Entladen":"Descarregar","stage.Aus":"Desligado","stage.Nur beobachten":"Observar","stage.Aktiv":"Ativo","sl.power":"Potência","sl.target":"SOC alvo","sl.duration":"Duração máx.","sl.start":"Início em","sl.release":"Fim abaixo de","sl.min":"Potência mín.","ctip.nominal":"{c} C em relação à capacidade nominal de {cap} kWh","ctip.soh":" · {c} C em relação à capacidade restante de {cap} kWh (SoH {soh} %)","bst.off":"desligado – o inversor carrega sem limitação pelo HA","bst.active":"trava a {p} · célula mais alta {cell} {u} (livre abaixo de {rel})","bst.observe":"travaria agora a {p} (só observação) · célula mais alta {cell} {u}","bst.ready":"pronto · célula mais alta {cell} {u} · atua a partir de {start}","bst.ready_observe":"pronto · célula mais alta {cell} {u} · atua a partir de {start} (só observação)","bst.still_limited":" · inversor ainda limitado","blog.none":"ainda nenhuma – aparece assim que uma célula atingir o valor de início durante a carga","conf.reset":"O inversor é atualmente controlado externamente. Redefinir as taxas de carga e descarga para 100 % e o controlo para Automático?","conf.charge":"Carregar da rede com uma potência solicitada de {p} até {target}","conf.discharge":"Descarregar a bateria com uma potência solicitada de {p} até {target}","conf.to_target":"atingir o objetivo","conf.until_end":", no máximo {h} h ({end}).","conf.end":".","conf.discharge_note":" O que a casa não consumir vai para a rede.","warn.charge":"O objetivo ({target} %) não está acima do estado de carga atual ({soc} %).","warn.discharge":"O objetivo ({target} %) não está abaixo do estado de carga atual ({soc} %).","inv.auto":"Inversor: automático","inv.auto_rates":"Inversor: automático, mas taxas {in} % / {out} %","inv.tap_auto":" · toque em «Automático» para redefinir","inv.force_charge":"Inversor: carga forçada até {p}","inv.force_discharge":"Inversor: descarga forçada até {p}","inv.external":" (iniciada externamente)","inv.brake":"Inversor: travão de carga ativo (carga até {p})","inv.limit":"Inversor: limitação ativa (carga {in} %, descarga {out} %)","flow.charge":"carrega {p}","flow.discharge":"descarrega {p}","flow.idle":"em repouso","act.ends_at":"Termina ao atingir {target}","act.ends_down":"Termina ao descer para {target}","act.target":"o objetivo","act.or_latest":" ou, o mais tardar, às {time}","act.end":".","cal.title":"Ajuda de calibração","cal.confirm":"Ativo: à noite, dentro do intervalo horário da automação e com estado de carga baixo, o HA limita a descarga a algumas centenas de watts para que o BMS possa recalibrar o seu estado de carga (SOC calibration fine). O que a casa precisar a mais vem, nesse período, da rede. Ativar?","cal.st_off":"desligada","cal.st_ready":"pronta – atua à noite com estado de carga baixo","cal.st_observe":"apenas observa – atuaria à noite com estado de carga baixo (ver registo)","cal.st_active":"limita a descarga a {p} · célula mais baixa {u}","cal.last":" · último ciclo completo {when}","cal.never":" · ainda nenhum ciclo completo","cal.bms":" · última calibração segundo o BMS {when} ({soc})","cal.log":"Ajuda de calibração: {msg}","inv.cal":"Inversor: ajuda de calibração ativa (descarga até {p})","eta.full":" · cheia ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · dura até ~{time}","eta.sun":" · dura até ao sol (~{time}, restam {soc} %)","hold.title":"Carregar e manter","hold.start":"Iniciar …","hold.stop":"Terminar","hold.until":"Manter até","hold.plus":"+{h} h","hold.st_off":"desligado · reserva de emergência {r}","hold.st_charge":"a carregar até {target} · depois mantém até {until}","hold.st_hold":"mantém {r} até {until} · numa falha de energia o inversor liberta a bateria","hold.st_start":"a iniciar …","hold.st_backup":"Alimentação de emergência ativa – o inversor libertou a bateria","hold.st_restore":"desligado · a reserva de emergência ainda está em {r}, vai ser reposta em {b}","hold.no_reserve":"Reserva de emergência não encontrada (é necessário fronius_modbus com acesso web)","hold.conf_charge":"Carregar da rede com uma potência solicitada de {p} até {target} e depois manter até {until}.","hold.conf_hold":"Manter a bateria em {target} até {until}.","hold.conf_note":" Até lá a bateria não descarrega abaixo deste nível; a casa consome da rede. Numa falha de energia o inversor liberta a bateria por si só.","hold.warn_until":"«Manter até» tem de estar no futuro.","hold.chip":"Mantém","hold.then":" · depois manter até {until}","hold.st_noraise":"ativo, mas a reserva de emergência está só em {r} – a bateria não está a ser mantida (ver notificação, nova tentativa a cada 15 min)","hold.block_on":"carga bloqueada (adicionar módulo)","hold.block_wait":"segue o bloqueio de carga (adicionar módulo)","hold.st_hold_block":"mantém {r} até {until} · carga bloqueada (adicionar módulo) · numa falha de energia o inversor só liberta a descarga","stage.Nur erinnern":"Lembrar","full.title":"Carga completa","full.confirm":"Ativo: se a bateria não esteve cheia há {n} dias, o Home Assistant carrega-a à noite da rede até 100 % – até {kwh} kWh de rede por carga, com potência baixa e potência final a partir de tensão de célula alta (definições na automação «guardião de carga completa»).","full.st_run":"a carregar da rede até 100 % (guardião de carga completa)","full.st_unknown":"última carga completa: ainda desconhecida – conta a partir de agora","full.st_ok":"última carga completa {ago} ({date}) · devida a partir de {due}","full.st_due_on":"última carga completa {ago} ({date}) · devida – carrega da rede até 100 % esta noite","full.st_due_obs":"última carga completa {ago} ({date}) · devida – carregar uma vez a 100 %","full.st_due_off":"última carga completa {ago} ({date})","full.today":"hoje","full.ago":{"one":"há {n} dia","other":"há {n} dias"},"dis.title":"Travão de descarga","dis.confirm":"Ativo: se a célula mais baixa descer abaixo do limiar no fim da descarga (3,00 V por defeito), o HA sobe a reserva de emergência para o estado de carga atual – a bateria deixa de descarregar e a casa tira o resto da rede. Liberta quando o estado de carga voltar a estar 3 pontos acima, de imediato num corte de energia. A cada 14 dias pode descarregar uma vez até vazia, para o BMS calibrar. Ativar?","dis.st_off":"desligado","dis.st_ready":"pronto – atua no fim da descarga quando a célula mais baixa desce abaixo do limiar · célula mais baixa {u}","dis.st_observe":"apenas observa – subiria a reserva de emergência no fim da descarga (ver registo) · célula mais baixa {u}","dis.st_active":"segura a bateria: reserva de emergência {r} (antes {v}) · célula mais baixa {u} · liberta quando o estado de carga estiver 3 pontos acima","dis.log":"Travão de descarga: {msg}","grid.title":"Carga suave da rede","grid.confirm":"Ativo: ao carregar da rede, o HA reduz a potência de carga da rede no inversor em dois passos assim que a célula mais alta sobe perto do fim. A carga demora um pouco mais; ainda não está provado que ajude as células. Ativar?","grid.st_off":"desligado – ao carregar da rede, a potência definida mantém-se até ao fim","grid.st_ready":"pronto – atua ao carregar da rede quando a célula mais alta sobe perto do fim · célula mais alta {cell} {u}","grid.st_ready_observe":"apenas observa – reduziria a potência perto do fim da carga da rede (ver registo) · célula mais alta {cell} {u}","grid.st_active":"reduz a carga da rede para {p} (passo {s}) · célula mais alta {cell} {u}","grid.st_observe":"reduziria agora para {p} (passo {s}, apenas observa) · célula mais alta {cell} {u}","grid.log":"Carga suave da rede: {msg}","res.title":"Reserva acompanhante","res.confirm":"Ativa: abaixo do valor inicial a bateria deixa de descarregar. Se descer pelo consumo próprio do BMS, o HA baixa passo a passo a reserva do inversor (até ao limite inferior) para que não recarregue da rede. Verificar antes com «Observar» e um teste na própria instalação. Ativar?","res.start":"Valor inicial","res.floor":"Limite inferior","res.st_off":"desligada – o inversor mantém a reserva configurada","res.st_ready":"pronta · bateria {soc} · mantém a partir de {start}","res.st_ready_observe":"só observa · bateria {soc} · manteria a partir de {start} (ver registo)","res.st_hold":"mantém em {r} (início {start}) · desde {since}","res.st_hold_observe":"manteria em {r} (início {start}, só observa) · desde {since}","res.eta":{"one":" · faltam ~{n} dia até {floor}","other":" · faltam ~{n} dias até {floor}"},"res.at_floor":" · limite inferior {floor} atingido – abaixo o inversor recarrega da rede","res.st_pause":"em pausa – {why}","res.why_hold":"Carregar e manter","res.why_brake":"o travão de descarga mantém a reserva","res.why_mode":"modo da bateria «{mode}»","res.no_entity":"Reserva do inversor não encontrada – indicá-la no cartão em reserve_follow: → reserve:","auto.title":"Automatizações","auto.close":"Fechar","chip.on":"ligado","chip.off":"desligado","rev.title":"Revisão","rev.sub":{"one":"último dia · do registo","other":"últimos {n} dias · do registo"},"rev.did":{"one":"atuou em {n} dia","other":"atuou em {n} dias"},"rev.would":{"one":"teria atuado em {n} dia (só observação)","other":"teria atuado em {n} dias (só observação)"},"rev.warn":{"one":"avisos em {n} dia","other":"avisos em {n} dias"},"rev.none":"nenhuma intervenção","rev.since":"desde {date}","rev.last":"última vez {when}:","rev.loading":"a ler o registo …","rev.error":"registo ilegível","rev.chip":{"one":"{n} dia","other":"{n} dias"},"zp.title":"Horário","zp.confirm":"Ativa: às horas definidas, o HA inicia «Carregar e manter» sozinho e, se assim definido, carrega da rede. Só compensa se a eletricidade for então claramente mais barata. Ativar?","zp.st_off":"desligado","zp.st_none":"nenhuma hora ativada","zp.st_next":"começa {day} às {from}, carrega até {target} e mantém até às {to}","zp.st_next_hold":"começa {day} às {from} e mantém até às {to} sem carregar","zp.st_run":"em curso até às {to}","zp.st_skip":"suspenso até às {to}: {why}","zp.st_soon":"começa em breve …","zp.st_wait":"à espera – a automação «Horário» está ativa e a reserva de emergência é legível?","zp.st_observe":" · só observa, não comuta nada","zp.why_halten":"«Carregar e manter» já está em curso","zp.why_modus":"o modo da bateria não é «Automático»","zp.why_voll":"a carga completa é devida","zp.why_leer":"SOC abaixo de 10 %","zp.why_kurz":"restam menos de 15 minutos","zp.leg_charge":"carrega e depois mantém","zp.leg_hold":"só mantém","zp.daily":"todos os dias","zp.row_charge":"Carregar até {target}, depois manter","zp.row_hold":"Só manter, sem carregar da rede","zp.add":"Adicionar hora","zp.from":"Início","zp.to":"Fim","zp.days":"Dias da semana","zp.charge":"Carregar e manter","zp.hold":"Só manter","zp.save":"Guardar","zp.del":"Eliminar","zp.err_short":"Entre o início e o fim tem de haver pelo menos 30 minutos.","zp.err_days":"Escolher pelo menos um dia da semana.","zp.err_overlap":"Sobrepõe-se a {slot}.","zp.hint_now":"Esta hora está em curso: começa logo após guardar.","zp.hint_run":"Em curso: o alvo e o fim valem a partir da próxima vez; outro início termina «Carregar e manter».","eig.title":"Autoconsumo","eig.auto":"Automático","eig.manual":"Valor próprio","eig.target":"Injeção","eig.set":"Alterar","eig.confirm":"O inversor mantém então sempre no contador a injeção escolhida em vez de 0 W, de noite também a partir da bateria. Útil, por exemplo, se um segundo acumulador também regular. Alterar?","eig.st_auto":"o inversor regula para 0 W no contador da rede","eig.st_manual":"o inversor mantém {p} de injeção no contador da rede","eig.st_draw":"Atenção: alvo de {p} de consumo da rede – a bateria pode carregar da rede sem fim","eig.st_wait":"a alterar …","peaks.title":"Picos de carga","peaks.confirm":"Ativo: o HA limita o carregamento da rede e corta os picos, conforme o que estiver ligado em baixo. Ao cortar picos, o inversor retira continuamente alguma corrente da rede. Se o HA falhar entretanto, continua a carregar, no pior caso até a bateria estar cheia. Ligar?","peaks.now":"{month}: quarto de hora mais alto {kw} ({when})","peaks.none":"conta a partir do próximo quarto de hora completo","peaks.hint":"Quarto de hora mais alto de cada mês em kW. Tracejado: o teu limite de {p}.","peaks.la":"Limitar carga da rede","peaks.la_sub":"Casa e bateria juntas no máximo {p}","peaks.ka":"Cortar picos","peaks.ka_sub":"Antes de a bateria ficar vazia, chega pouca corrente constante da rede","peaks.max":"Limite","peaks.below":"abaixo de","peaks.st_draw":"retira {p} da rede","feed_in.title":"Injeção","feed_in.confirm":"Ativo: nos meses escolhidos, a bateria injeta na rede à hora definida. Se o HA falhar entretanto, continua a descarregar até à reserva de emergência. Ligar?","feed_in.until":"Até à carga","feed_in.months":"Meses","feed_in.hint":"Só nos meses escolhidos. Com uma previsão solar na automação, só se no dia seguinte houver sol suficiente.","feed_in.st_none":"nenhum mês escolhido","feed_in.st_done":"concluído, a bateria chegou a {soc}","feed_in.st_run":"injeta {p} até a bateria estar a {soc}, o mais tardar até às {to}","feed_in.st_wait":"espera pela automação ou por sol suficiente","feed_in.st_next":"começa {day} às {from}: {p} para a rede até a bateria estar a {soc}","feed_in.st_month":"de novo a partir de {month}","eig.st_by":"agora controlado por «{name}»","peaks.st_hand":"em pausa porque o autoconsumo foi alterado à mão. Volta a ativar o nível para continuar","pg.load":"Carga","pg.reserve":"Reserva","pg.cells":"Proteção das células","pg.grid":"Rede","pg.back":"Todas as funções","pg.more":"Há mais valores na automação","pg.less":"{name} menos","pg.plus":"{name} mais","pg.days":"No máximo a cada","pg.day_n":{"one":"{n} dia","other":"{n} dias"},"pg.grid_charge":"Carregar da rede","pg.wait":"em espera: {name} está a decorrer","d.charge":"Carrega de imediato até ao alvo. A potência e a duração máxima valem também para Carregar e manter e para o horário.","d.hold":"Carrega até ao alvo e mantém a bateria até à hora escolhida. Numa falha de energia o inversor liberta-a.","d.zp":"Inicia Carregar e manter a horas fixas.","d.full":"Se a bateria não esteve cheia há muito tempo, carrega à noite da rede até 100 %. Depois o estado de carga volta a estar certo.","d.res":"Mantém uma reserva no inverno sem que o inversor recarregue da rede.","d.brk":"Abranda a carga solar quando uma célula fica demasiado cheia.","d.gr":"Perto do fim carrega mais devagar da rede, para que nenhuma célula fique demasiado cheia.","d.dis":"Mantém a bateria quando a célula mais fraca desce demasiado.","d.cal":"Descarrega devagar à noite para que a bateria possa corrigir o seu estado de carga.","d.eig":"Normalmente o inversor mantém a ligação à rede em 0 W. Aqui pode definir um valor próprio.","d.peaks":"Mantém baixos os consumos elevados da rede: ao carregar da rede e antes de a bateria ficar vazia.","d.feed_in":"Ao fim do dia injeta energia da bateria na rede.","rel.over":"Tem prioridade sobre","rel.yield":"Dá lugar a","rel.uses":"Precisa de","rel.used":"Usado por","rel.slow":"Abranda","rel.slowed":"Abrandado por","now.ext":"A bateria está a ser controlada externamente","now.backup":"Falha de energia: a bateria abastece a casa","now.charge":"A bateria está a carregar da rede até {target}","now.discharge":"A bateria está a descarregar até {target}","now.hold":"A bateria mantém {r} até {until}","now.hold_sub":"Até lá não descarrega mais.","now.feed":"A bateria injeta {p} na rede","now.draw":"O inversor consome {p} da rede","now.brake":"A carga está abrandada","now.cal":"A bateria descarrega devagar de propósito","now.stop":"A bateria não descarrega mais","now.low_sub":"Está na reserva de {r}.","now.chg":"A bateria carrega com {p}","now.dis":"A bateria descarrega com {p}","now.idle":"A bateria está em repouso","now.auto":"O inversor regula sozinho","now.by":"Controlado por «{name}».","own.charge":"Carga no máximo","own.discharge":"Descarga no máximo","own.floor":"Reserva de emergência","own.grid":"Potência de carga da rede","own.meter":"Alvo no contador","own.in":"{p} de injeção","own.out":"{p} de consumo","hint.peaks":"ativo, mas «Limitar carga da rede» e «Cortar picos» estão ambos desligados","hint.eig":"em espera: em Autoconsumo está definido um valor alvo próprio","hint.feed":"termina já em {start}, o que «{name}» mantém","hint.cal":"nunca chega a atuar: «{name}» já mantém a bateria a partir de {start}","hint.dur":"Chegar a {target} demora cerca de {h} h, mas o máximo definido é {d} h. A bateria não será carregada até ao alvo.","fine.title":"Ajustes finos","fine.load":"A ler a automação …","fine.none":"Não foi encontrada nenhuma automação adequada. Os ajustes finos precisam dos blueprints a partir do pacote 1.23.0.","fine.noforecast":"A automação não tem previsão solar – sem ela não há previsão mínima.","fine.helper":"Falta o auxiliar {id} (texto, no máximo 120 caracteres). Com ele, os valores podem ser alterados aqui.","fine.long":"O auxiliar {id} é demasiado curto: são precisos {n} caracteres, são permitidos {max}. Define o comprimento máximo para 120 no HA.","fine.foot":"Valem os valores da automação.","fine.changed":{"one":"{n} valor difere da automação.","other":"{n} valores diferem da automação."},"fine.reset":"Usar os valores da automação","fine.off":"desligado","fine.never":"nunca","fine.hold.n":"Carregar antes da rede até ao alvo","fine.hold.n_sub":"Desligado: só manter o que já está na bateria","fine.hold.t":"Manter no máximo","fine.full.u":"Hora de verificação","fine.full.p":"Potência de carga","fine.full.w":"Potência final a partir da célula mais alta","fine.full.q":"Potência final","fine.full.v":"Corte a partir da célula mais alta","fine.full.v_hint":"Não abaixo de 3,65 V: só quando uma célula chega a cerca de 3,65 V é que o BMS indica «cheio» e põe o estado de carga a 100 %.","fine.full.h":"Duração máx.","fine.full.n":"Nova tentativa no mínimo após","fine.res.a":"Baixar a partir de … abaixo da reserva","fine.res.m":"Tempo de confirmação","fine.gr.u":"Nível 1 a partir da célula mais alta","fine.gr.p":"Nível 1 – potência","fine.gr.v":"Nível 2 a partir da célula mais alta","fine.gr.q":"Nível 2 – potência","fine.gr.m":"Avisar se até à duração máx. faltar menos de","fine.dis.u":"Travar abaixo de (célula mais baixa)","fine.dis.s":"Só abaixo deste estado de carga","fine.dis.l":"Deixar esvaziar por completo uma vez a cada","fine.cal.a":"Intervalo horário de","fine.cal.e":"a","fine.cal.s":"Só abaixo deste estado de carga","fine.cal.i":"Corrente por torre","fine.cal.i_hint":"Abaixo de cerca de 1,9 A o BMS deteta «repouso» – deixa alguma margem.","fine.cal.f":"Passagem concluída abaixo de (célula mais baixa)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Pausa após uma passagem completa","fine.feed_in.v":"Previsão mínima para amanhã","d.rev":"O que as automações fizeram nos últimos dias ou teriam feito com «Ativo». Toca numa linha para abrir a função.","chk.off_w":"desligado","chk.off":"Está em «Desligado» e não regista nada. Com «Observar» vês o que faria, sem que atue.","chk.bad_w":"verificar","chk.bad":{"one":"Aviso em {n} dia. As mensagens abaixo mostram o que não funcionou.","other":"Avisos em {n} dias. As mensagens abaixo mostram o que não funcionou."},"chk.acts_w":"atua","chk.acts":{"one":"Atuou em {n} dia. Os pontos na curva mostram quando.","other":"Atuou em {n} dias. Os pontos na curva mostram quando."},"chk.ready_w":"pronto","chk.ready":"Está ativo. Neste período não foi preciso atuar.","chk.decide_w":"decidir","chk.decide":{"one":"Teria atuado em {n} dia. A curva mostra quando. «Ativo» ou «Desligado», decides tu.","other":"Teria atuado em {n} dias. A curva mostra quando. «Ativo» ou «Desligado», decides tu."},"chk.collect_w":"a recolher","chk.collect":{"one":"Teria atuado em {n} dia, mas só observa desde {since}. Mais alguns dias mostram se acontece mais vezes.","other":"Teria atuado em {n} dias, mas só observa desde {since}. Mais alguns dias mostram se acontece mais vezes."},"chk.wait_w":"à espera","chk.wait":"A observar. Ainda sem nenhum caso adequado.","chk.c_e":"aviso","chk.c_g":"atuou","chk.c_w":"teria atuado","chk.c_o":"desligado","chk.c_n":"sem dados","chk.c_none":"nada","chk.k_w":"teria (Observar)","chk.k_g":"atuou","chk.k_e":"aviso","chk.k_o":"desligado","chk.sum_on":{"one":"{n} ativa","other":"{n} ativas"},"chk.sum_obs":{"one":"{n} a observar","other":"{n} a observar"},"chk.sum_off":{"one":"{n} desligada","other":"{n} desligadas"},"chk.sum_dec":{"one":"{n} por decidir","other":"{n} por decidir"},"chk.sum_bad":{"one":"{n} por verificar","other":"{n} por verificar"},"chk.graph":"Estado de carga e reserva dos últimos 7 dias com as entradas da automação","chk.loading":"A carregar o histórico …","chk.nohist":"Sem histórico do estado de carga.","chk.l_soc":"Estado de carga","chk.l_res":"Reserva de emergência","chk.l_would":"Reserva com «Ativo»","own.mode":"Modo de controlo","own.free":"O próprio inversor","own.base":"Valor base","own.hand":"à mão","own.idle":"não carrega da rede","own.ext":"externamente, não este cartão","own.ext_v":"alterado","own.lock":"Bloqueio de carga","own.lock_v":"Carga bloqueada","own.backup_v":"Emergência","fp.title":"Cronologia","fp.view":"Ver","fp.plan":"Planear Carregar e manter","fp.handle":"Alvo e manter até","fp.go":"Iniciar plano","fp.no":"Descartar","fp.note":"Alvo, potência, duração máxima e «Manter até» são aplicados como com os cursores. Nada começa antes da confirmação.","fp.until":"até {t}","fp.hint_drag":"Arrasta o ponto ou toca na curva: mais acima = carregar mais, mais à direita = manter mais tempo.","fp.busy":"{name} está em curso. Podes planear de novo quando nada estiver a carregar ou a manter.","fp.nofc":"Sem perfil de consumo e previsão solar, a curva mostra só o histórico.","fp.kwh":"da rede","fp.dur":"Duração","fp.reach":"Alvo atingido","fp.maxdur":"Duração máxima","fp.cost":"Custo (preço atual)","fp.after":"depois dura até","fp.v_dur":"{h} com {p}","fp.v_reach":"{t}","fp.v_stop":"não totalmente, carrega até {t}","fp.v_cost":"aprox. {c}","fp.v_nocharge":"nada, mantém {r}","fp.v_far":"depois de {t}","fp.v_sun":"ao sol ({t})","fp.dur_short":"Com {p}, carregar até {target} demora cerca de {h} h, mas a duração máxima só vai até {d} h. A bateria mantém-se então no nível atingido.","fp.soon":"Em breve","fp.n_hold":"Carregar e manter termina, a reserva é reposta","fp.n_charge":"Carregar da rede termina o mais tardar","fp.n_zp":"O horário inicia Carregar e manter","fp.n_full":"Carga completa devida (carrega na noite seguinte)","fp.n_full_rem":"Carga completa devida (só lembrete)","fp.n_sun":"O sol volta a cobrir o consumo","fp.n_res":"A bateria chega à reserva","fp.est":"previsão","fp.aria":"Estado de carga das últimas 12 e das próximas 24 horas","fp.res":"Reserva {r}","fp.now":"agora","fp.l_soc":"Estado de carga","fp.l_fc":"Previsão","fp.l_plan":"o teu plano","fp.l_run":"em curso","fp.l_res":"Reserva","fp.l_pv":"Sol (previsão)","fp.setting":"A aplicar os valores da cronologia …","fp.not_set":"Os valores da cronologia não chegaram. Verifica alvo, potência, duração máxima e «Manter até».","btn.close":"Fechar","full.skip":"Suspender esta noite","full.unskip":"Não suspender","full.skip_until":"suspensa até {t}","full.skip_hint":"A próxima hora de verificação fica suspensa; depois, como definido.","full.st_due_skip":"última carga completa {ago} ({date}) · devida – suspensa até {t}","fp.n_full_skip":"Carga completa já não suspensa","full.skip_after":"Depois, de novo como definido.","winter.title":"Cuidado de inverno","winter.confirm":"Ativo: se a bateria estiver quase vazia e a célula mais baixa ficar muitas horas abaixo do limiar, o HA inicia «Carregar e manter»: carrega da rede até ao alvo e mantém-no durante algum tempo. Não está provado que isto ajude a célula fraca. Ativar?","winter.st_ready":"pronto · célula mais baixa {cell} · carrega até {target} se ficar {h} h abaixo de {u} e a bateria tiver no máximo {soc}","winter.st_count":"célula mais baixa abaixo de {u} desde {since} · carrega até {target} a partir de {at}","winter.st_would":"célula mais baixa abaixo de {u} desde {since} · teria carregado até {target} a partir de {at}","winter.st_run":"iniciou Carregar e manter · mantém {target} até {to}","winter.st_skip":"suspenso: {why}","winter.why_backup":"falha de energia detetada","winter.why_cal":"a ajuda de calibração está a atuar","d.winter":"Carrega brevemente da rede quando a célula mais fraca fica muito tempo baixa com a bateria quase vazia.","fine.winter.u":"Célula mais baixa abaixo de","fine.winter.s":"Só até ao estado de carga","fine.winter.h":"Baixa durante","fine.winter.z":"Carregar até","fine.winter.d":"Depois manter"},
  "cs":{"title":"Řízení baterie","aria.mode":"Režim","btn.start":"Spustit","btn.cancel":"Zrušit","btn.stop":"Ukončit nyní","btn.reset":"Resetovat","brake.title":"Brzda nabíjení","brake.confirm":"Aktivní: jakmile některý článek při nabíjení dosáhne startovní hodnoty, HA omezí nabíjecí výkon z FV na střídači (v krocích po 20 %, nikdy pod minimální výkon) a pod hodnotou uvolnění jej opět uvolní. Zapnout?","brake.activate":"Aktivovat","brake.log":"Poslední zásahy","readonly":"Ovládání jen pro správce","miss.helpers":"Chybí pomocníci: {ids}. Bez balíčku pomocníků (akku_steuerung_helfer_en.yaml) a automatizace z blueprintu fronius_akku_steuerung_en.yaml tato karta nic neovládá.","miss.link":"Návod: instalace","mode.Automatik":"Automaticky","mode.Laden aus Netz":"Nabíjet ze sítě","mode.Entladen":"Vybíjet","stage.Aus":"Vypnuto","stage.Nur beobachten":"Sledovat","stage.Aktiv":"Aktivní","sl.power":"Výkon","sl.target":"Cílový SOC","sl.duration":"Max. doba","sl.start":"Start od","sl.release":"Uvolnit pod","sl.min":"Min. výkon","ctip.nominal":"{c} C vztaženo ke jmenovité kapacitě {cap} kWh","ctip.soh":" · {c} C vztaženo ke zbývající kapacitě {cap} kWh (SoH {soh} %)","bst.off":"vypnuta – střídač nabíjí bez omezení ze strany HA","bst.active":"brzdí na {p} · nejvyšší článek {cell} {u} (uvolní pod {rel})","bst.observe":"nyní by brzdila na {p} (jen sledování) · nejvyšší článek {cell} {u}","bst.ready":"připravena · nejvyšší článek {cell} {u} · zasáhne od {start}","bst.ready_observe":"připravena · nejvyšší článek {cell} {u} · zasáhne od {start} (jen sledování)","bst.still_limited":" · střídač stále omezen","blog.none":"zatím žádné – zobrazí se, jakmile některý článek při nabíjení dosáhne startovní hodnoty","conf.reset":"Střídač je právě řízen zvenčí. Resetovat rychlosti nabíjení a vybíjení na 100 % a řízení na „Automaticky“?","conf.charge":"Nabíjet ze sítě s požadovaným výkonem {p} do {target}","conf.discharge":"Vybíjet baterii s požadovaným výkonem {p} do {target}","conf.to_target":"cíle","conf.until_end":", nejdéle {h} h ({end}).","conf.end":".","conf.discharge_note":" Co dům nespotřebuje, jde do sítě.","warn.charge":"Cíl ({target} %) není nad aktuálním stavem nabití ({soc} %).","warn.discharge":"Cíl ({target} %) není pod aktuálním stavem nabití ({soc} %).","inv.auto":"Střídač: automaticky","inv.auto_rates":"Střídač: automaticky, ale rychlosti {in} % / {out} %","inv.tap_auto":" · pro reset klepněte na „Automaticky“","inv.force_charge":"Střídač: nucené nabíjení až {p}","inv.force_discharge":"Střídač: nucené vybíjení až {p}","inv.external":" (spuštěno zvenčí)","inv.brake":"Střídač: brzda nabíjení aktivní (nabíjení až {p})","inv.limit":"Střídač: omezení aktivní (nabíjení {in} %, vybíjení {out} %)","flow.charge":"nabíjí {p}","flow.discharge":"vybíjí {p}","flow.idle":"v klidu","act.ends_at":"Skončí po dosažení {target}","act.ends_down":"Skončí po vybití do {target}","act.target":"cíle","act.or_latest":" nebo nejpozději do {time}","act.end":".","cal.title":"Pomoc s kalibrací","cal.confirm":"Aktivní: v noci v časovém okně automatizace a při nízkém stavu nabití omezí HA vybíjení na několik set wattů, aby BMS mohl znovu zkalibrovat stav nabití (SOC calibration fine). Co dům potřebuje navíc, jde v té době ze sítě. Zapnout?","cal.st_off":"vypnuta","cal.st_ready":"připravena – zasáhne v noci při nízkém stavu nabití","cal.st_observe":"jen sleduje – zasáhla by v noci při nízkém stavu nabití (viz deník)","cal.st_active":"omezuje vybíjení na {p} · nejnižší článek {u}","cal.last":" · poslední úplný průběh {when}","cal.never":" · zatím žádný úplný průběh","cal.bms":" · poslední kalibrace podle BMS {when} ({soc})","cal.log":"Pomoc s kalibrací: {msg}","inv.cal":"Střídač: pomoc s kalibrací aktivní (vybíjení až {p})","eta.full":" · plná ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · vydrží do ~{time}","eta.sun":" · vydrží do slunce (~{time}, zbývá {soc} %)","hold.title":"Nabít a držet","hold.start":"Spustit …","hold.stop":"Ukončit","hold.until":"Držet do","hold.plus":"+{h} h","hold.st_off":"vypnuto · záložní rezerva {r}","hold.st_charge":"nabíjí na {target} · pak drží do {until}","hold.st_hold":"drží {r} do {until} · při výpadku proudu střídač baterii uvolní","hold.st_start":"spouští se …","hold.st_backup":"Záložní napájení aktivní – střídač baterii uvolnil","hold.st_restore":"vypnuto · záložní rezerva je stále na {r}, vrací se na {b}","hold.no_reserve":"Záložní rezerva nenalezena (je potřeba fronius_modbus s webovým přístupem)","hold.conf_charge":"Nabíjet ze sítě s požadovaným výkonem {p} do {target}, pak držet do {until}.","hold.conf_hold":"Držet baterii na {target} do {until}.","hold.conf_note":" Do té doby se baterie nevybije pod tuto úroveň, dům bere proud ze sítě. Při výpadku proudu střídač baterii sám uvolní.","hold.warn_until":"„Držet do“ musí být v budoucnosti.","hold.chip":"Drží","hold.then":" · pak držet do {until}","hold.st_noraise":"zapnuto, ale záložní rezerva je jen na {r} – baterie se nedrží (viz oznámení, nový pokus každých 15 min)","hold.block_on":"nabíjení zablokováno (přidání modulu)","hold.block_wait":"blokace nabíjení následuje (přidání modulu)","hold.st_hold_block":"drží {r} do {until} · nabíjení zablokováno (přidání modulu) · při výpadku proudu střídač uvolní jen vybíjení","stage.Nur erinnern":"Připomenout","full.title":"Plné nabití","full.confirm":"Aktivní: Pokud baterie nebyla {n} dní plná, Home Assistant ji v noci nabije ze sítě na 100 % – až {kwh} kWh ze sítě na jedno nabití, malým výkonem a od vysokého napětí článku koncovým výkonem (nastavení v automatizaci „hlídač plného nabití“).","full.st_run":"nabíjí ze sítě na 100 % (hlídač plného nabití)","full.st_unknown":"naposledy plná: zatím neznámo – počítá se od teď","full.st_ok":"naposledy plná {ago} ({date}) · na řadě od {due}","full.st_due_on":"naposledy plná {ago} ({date}) · na řadě – v noci nabije ze sítě na 100 %","full.st_due_obs":"naposledy plná {ago} ({date}) · na řadě – jednou nabijte na 100 %","full.st_due_off":"naposledy plná {ago} ({date})","full.today":"dnes","full.ago":{"one":"před {n} dnem","few":"před {n} dny","many":"před {n} dny","other":"před {n} dny"},"dis.title":"Brzda vybíjení","dis.confirm":"Aktivní: klesne-li nejnižší článek na konci vybíjení pod práh (výchozí 3,00 V), HA zvýší záložní rezervu na aktuální stav nabití – baterie se dál nevybíjí a dům bere zbytek ze sítě. Uvolnění, jakmile je stav nabití znovu o 3 body výš, při výpadku proudu okamžitě. Každých 14 dní se smí jednou vybít do prázdna, aby BMS mohl kalibrovat. Zapnout?","dis.st_off":"vypnuto","dis.st_ready":"připraveno – zasáhne na konci vybíjení, když nejnižší článek klesne pod práh · nejnižší článek {u}","dis.st_observe":"jen sleduje – na konci vybíjení by zvýšila záložní rezervu (viz deník) · nejnižší článek {u}","dis.st_active":"drží baterii: záložní rezerva {r} (předtím {v}) · nejnižší článek {u} · uvolní, jakmile je stav nabití o 3 body výš","dis.log":"Brzda vybíjení: {msg}","grid.title":"Šetrné nabíjení ze sítě","grid.confirm":"Aktivní: při nabíjení ze sítě HA sníží nabíjecí výkon ze sítě na střídači ve dvou krocích, jakmile nejvyšší článek ke konci stoupá. Nabíjení tím trvá o něco déle; zda to článkům pomáhá, zatím není prokázáno. Zapnout?","grid.st_off":"vypnuto – při nabíjení ze sítě zůstává nastavený výkon až do konce","grid.st_ready":"připraveno – zasáhne při nabíjení ze sítě, když nejvyšší článek ke konci stoupá · nejvyšší článek {cell} {u}","grid.st_ready_observe":"jen sleduje – ke konci nabíjení ze sítě by snížilo výkon (viz deník) · nejvyšší článek {cell} {u}","grid.st_active":"snižuje nabíjení ze sítě na {p} (krok {s}) · nejvyšší článek {cell} {u}","grid.st_observe":"nyní by snížilo na {p} (krok {s}, jen sleduje) · nejvyšší článek {cell} {u}","grid.log":"Šetrné nabíjení ze sítě: {msg}","res.title":"Posuvná rezerva","res.confirm":"Aktivní: pod počáteční hodnotou se baterie už nevybíjí. Klesá-li vlastní spotřebou BMS, HA postupně snižuje rezervu střídače (až k dolní mezi), aby nedobíjel ze sítě. Nejdřív ověřit režimem „Sledovat“ a testem na vlastním zařízení. Zapnout?","res.start":"Počáteční hodnota","res.floor":"Dolní mez","res.st_off":"vypnuto – střídač drží nastavenou rezervu","res.st_ready":"připraveno · baterie {soc} · drží od {start}","res.st_ready_observe":"jen sleduje · baterie {soc} · držela by od {start} (viz deník)","res.st_hold":"drží na {r} (start {start}) · od {since}","res.st_hold_observe":"držela by na {r} (start {start}, jen sleduje) · od {since}","res.eta":{"one":" · ještě ~{n} den do {floor}","few":" · ještě ~{n} dny do {floor}","many":" · ještě ~{n} dne do {floor}","other":" · ještě ~{n} dní do {floor}"},"res.at_floor":" · dolní mez {floor} dosažena – pod ní střídač dobíjí ze sítě","res.st_pause":"pozastaveno – {why}","res.why_hold":"Nabít a držet","res.why_brake":"brzda vybíjení drží rezervu","res.why_mode":"režim baterie „{mode}“","res.no_entity":"Rezerva střídače nenalezena – uvést v kartě pod reserve_follow: → reserve:","auto.title":"Automatiky","auto.close":"Zavřít","chip.on":"zap.","chip.off":"vyp.","rev.title":"Prověrka","rev.sub":{"one":"poslední den · z deníku","few":"poslední {n} dny · z deníku","many":"posledních {n} dne · z deníku","other":"posledních {n} dní · z deníku"},"rev.did":{"one":"dny se zásahem: {n}","few":"dny se zásahem: {n}","many":"dny se zásahem: {n}","other":"dny se zásahem: {n}"},"rev.would":{"one":"dny, kdy by zasáhla: {n} (jen sledování)","few":"dny, kdy by zasáhla: {n} (jen sledování)","many":"dny, kdy by zasáhla: {n} (jen sledování)","other":"dny, kdy by zasáhla: {n} (jen sledování)"},"rev.warn":{"one":"dny s varováním: {n}","few":"dny s varováním: {n}","many":"dny s varováním: {n}","other":"dny s varováním: {n}"},"rev.none":"žádný zásah","rev.since":"od {date}","rev.last":"naposledy {when}:","rev.loading":"čtu deník …","rev.error":"deník nelze přečíst","rev.chip":{"one":"{n} den","few":"{n} dny","many":"{n} dne","other":"{n} dní"},"zp.title":"Časový plán","zp.confirm":"Aktivní: v nastavených časech HA sám spustí „Nabít a držet“ a podle nastavení přitom nabíjí ze sítě. Vyplatí se to jen tehdy, když je elektřina v tu dobu výrazně levnější. Zapnout?","zp.st_off":"vypnuto","zp.st_none":"zatím není zapnutý žádný čas","zp.st_next":"začne {day} v {from}, nabije na {target} a drží do {to}","zp.st_next_hold":"začne {day} v {from} a drží do {to} bez nabíjení","zp.st_run":"běží do {to}","zp.st_skip":"vynechává do {to}: {why}","zp.st_soon":"začne za chvíli …","zp.st_wait":"čeká – běží automatizace „Časový plán“ a lze číst záložní rezervu?","zp.st_observe":" · jen sleduje, nic nespíná","zp.why_halten":"„Nabít a držet“ už běží","zp.why_modus":"režim baterie není „Automaticky“","zp.why_voll":"na řadě je plné nabití","zp.why_leer":"SOC pod 10 %","zp.why_kurz":"zbývá méně než 15 minut","zp.leg_charge":"nabije, pak drží","zp.leg_hold":"jen drží","zp.daily":"denně","zp.row_charge":"Nabít na {target}, pak držet","zp.row_hold":"Jen držet, nenabíjet ze sítě","zp.add":"Přidat čas","zp.from":"Začátek","zp.to":"Konec","zp.days":"Dny v týdnu","zp.charge":"Nabít a držet","zp.hold":"Jen držet","zp.save":"Uložit","zp.del":"Smazat","zp.err_short":"Mezi začátkem a koncem musí být aspoň 30 minut.","zp.err_days":"Vyber aspoň jeden den v týdnu.","zp.err_overlap":"Překrývá se s {slot}.","zp.hint_now":"Tento čas právě běží: spustí se hned po uložení.","zp.hint_run":"Právě běží: cíl a konec platí až příště, jiný začátek ukončí „Nabít a držet“.","eig.title":"Vlastní spotřeba","eig.auto":"Automaticky","eig.manual":"Vlastní cíl","eig.target":"Dodávka do sítě","eig.set":"Přepnout","eig.confirm":"Střídač pak na elektroměru trvale drží zvolenou dodávku místo 0 W, v noci i z baterie. Hodí se například, když reguluje i druhé úložiště. Přepnout?","eig.st_auto":"střídač reguluje na 0 W na elektroměru","eig.st_manual":"střídač drží na elektroměru dodávku {p}","eig.st_draw":"Pozor: cíl je odběr {p} ze sítě – baterie se může bez konce nabíjet ze sítě","eig.st_wait":"přepíná se …","peaks.title":"Odběrové špičky","peaks.confirm":"Aktivní: HA omezuje nabíjení ze sítě a ořezává špičky podle toho, co je níže zapnuté. Při ořezávání špiček střídač trvale odebírá trochu proudu ze sítě. Pokud HA mezitím vypadne, nabíjí dál, v nejhorším případě dokud není baterie plná. Zapnout?","peaks.now":"{month}: nejvyšší čtvrthodina {kw} ({when})","peaks.none":"počítá od příští celé čtvrthodiny","peaks.hint":"Nejvyšší čtvrthodina každého měsíce v kW. Čárkovaně: tvoje hranice {p}.","peaks.la":"Omezit nabíjení ze sítě","peaks.la_sub":"Dům a baterie dohromady nejvýše {p}","peaks.ka":"Ořezávat špičky","peaks.ka_sub":"Než se baterie vybije, přichází ze sítě rovnoměrně trochu proudu","peaks.max":"Hranice","peaks.below":"pod","peaks.st_draw":"odebírá {p} ze sítě","feed_in.title":"Dodávka do sítě","feed_in.confirm":"Aktivní: ve zvolených měsících baterie v nastavený čas dodává do sítě. Pokud HA mezitím vypadne, vybíjí se dál až na záložní rezervu. Zapnout?","feed_in.until":"Do stavu nabití","feed_in.months":"Měsíce","feed_in.hint":"Jen ve zvolených měsících. S předpovědí slunce v automatizaci jen tehdy, když má být další den dost slunce.","feed_in.st_none":"není zvolen žádný měsíc","feed_in.st_done":"hotovo, baterie dosáhla {soc}","feed_in.st_run":"dodává {p}, dokud baterie nemá {soc}, nejpozději do {to}","feed_in.st_wait":"čeká na automatizaci nebo na dost slunce","feed_in.st_next":"začne {day} v {from}: {p} do sítě, dokud baterie nemá {soc}","feed_in.st_month":"znovu od: {month}","eig.st_by":"právě řídí „{name}“","peaks.st_hand":"pozastaveno, protože vlastní spotřeba byla změněna ručně. Pokračuje po novém zapnutí stupně","pg.load":"Nabíjení","pg.reserve":"Rezerva","pg.cells":"Ochrana článků","pg.grid":"Síť","pg.back":"Všechny funkce","pg.more":"Další hodnoty jsou v automatizaci","pg.less":"{name} méně","pg.plus":"{name} více","pg.days":"Nejpozději každých","pg.day_n":{"one":"{n} den","few":"{n} dny","many":"{n} dne","other":"{n} dní"},"pg.grid_charge":"Nabít ze sítě","pg.wait":"čeká: běží {name}","d.charge":"Nabíjí hned až do cíle. Výkon a maximální doba platí i pro Nabít a držet a pro časový plán.","d.hold":"Nabije do cíle a drží baterii do zvoleného času. Při výpadku proudu ji střídač uvolní.","d.zp":"Spouští Nabít a držet v pevných časech.","d.full":"Pokud baterie dlouho nebyla plná, v noci se nabije ze sítě na 100 %. Stav nabití pak opět sedí.","d.res":"V zimě drží rezervu, aniž by střídač dobíjel ze sítě.","d.brk":"Zpomalí nabíjení ze slunce, když je některý článek příliš plný.","d.gr":"Ke konci nabíjí ze sítě pomaleji, aby žádný článek nebyl příliš plný.","d.dis":"Drží baterii, když nejslabší článek klesne příliš nízko.","d.cal":"V noci pomalu vybíjí, aby si baterie mohla opravit stav nabití.","d.eig":"Běžně střídač drží přípojku k síti na 0 W. Zde můžete zadat vlastní hodnotu.","d.peaks":"Udržuje nízké vysoké odběry ze sítě: při nabíjení ze sítě a dříve, než je baterie prázdná.","d.feed_in":"Večer dodává energii z baterie do sítě.","rel.over":"Má přednost před","rel.yield":"Ustupuje","rel.uses":"Potřebuje","rel.used":"Používá ho","rel.slow":"Brzdí","rel.slowed":"Brzdí ho","now.ext":"Baterie je řízena zvenčí","now.backup":"Výpadek proudu: baterie napájí dům","now.charge":"Baterie se nabíjí ze sítě na {target}","now.discharge":"Baterie se vybíjí na {target}","now.hold":"Baterie drží {r} do {until}","now.hold_sub":"Do té doby se dál nevybíjí.","now.feed":"Baterie dodává {p} do sítě","now.draw":"Střídač odebírá {p} ze sítě","now.brake":"Nabíjení je zpomalené","now.cal":"Baterie se záměrně vybíjí pomalu","now.stop":"Baterie se dál nevybíjí","now.low_sub":"Je na rezervě {r}.","now.chg":"Baterie se nabíjí výkonem {p}","now.dis":"Baterie se vybíjí výkonem {p}","now.idle":"Baterie je v klidu","now.auto":"Střídač reguluje sám","now.by":"Řídí „{name}“.","own.charge":"Nabíjení nejvýše","own.discharge":"Vybíjení nejvýše","own.floor":"Záložní rezerva","own.grid":"Nabíjecí výkon ze sítě","own.meter":"Cíl na elektroměru","own.in":"{p} dodávka","own.out":"{p} odběr","hint.peaks":"zapnuto, ale „Omezit nabíjení ze sítě“ i „Ořezávat špičky“ jsou vypnuté","hint.eig":"čeká: ve Vlastní spotřebě je nastavena vlastní cílová hodnota","hint.feed":"končí už na {start}, tolik drží „{name}“","hint.cal":"nikdy se nedostane ke slovu: „{name}“ drží baterii už od {start}","hint.dur":"Dosažení {target} trvá asi {h} h, nastaveno je nejvýše {d} h. Baterie se pak nenabije až do cíle.","fine.title":"Jemné nastavení","fine.load":"Čte se automatizace …","fine.none":"Nenalezena žádná vhodná automatizace. Jemné nastavení potřebuje blueprinty od balíčku 1.23.0.","fine.noforecast":"V automatizaci není zadaná předpověď FV – bez ní neplatí žádná minimální předpověď.","fine.helper":"Chybí pomocník {id} (text, nejvýše 120 znaků). S ním lze hodnoty měnit zde.","fine.long":"Pomocník {id} je příliš krátký: potřeba {n} znaků, povoleno {max}. Nastavte v HA maximální délku na 120.","fine.foot":"Platí hodnoty automatizace.","fine.changed":{"one":"{n} hodnota se liší od automatizace.","few":"{n} hodnoty se liší od automatizace.","many":"{n} hodnoty se liší od automatizace.","other":"{n} hodnot se liší od automatizace."},"fine.reset":"Použít hodnoty automatizace","fine.off":"vyp.","fine.never":"nikdy","fine.hold.n":"Nejdřív nabít ze sítě do cíle","fine.hold.n_sub":"Vyp.: jen držet, co už v baterii je","fine.hold.t":"Držet nejvýše","fine.full.u":"Čas kontroly","fine.full.p":"Nabíjecí výkon","fine.full.w":"Koncový výkon od nejvyššího článku","fine.full.q":"Koncový výkon","fine.full.v":"Ukončení od nejvyššího článku","fine.full.v_hint":"Ne pod 3,65 V: teprve když článek dosáhne asi 3,65 V, hlásí BMS „plno“ a nastaví stav nabití na 100 %.","fine.full.h":"Max. doba","fine.full.n":"Nový pokus nejdříve po","fine.res.a":"Snížit od … pod rezervou","fine.res.m":"Doba potvrzení","fine.gr.u":"Stupeň 1 od nejvyššího článku","fine.gr.p":"Stupeň 1 – výkon","fine.gr.v":"Stupeň 2 od nejvyššího článku","fine.gr.q":"Stupeň 2 – výkon","fine.gr.m":"Upozornit, když do max. doby zbývá méně než","fine.dis.u":"Brzdit pod (nejnižší článek)","fine.dis.s":"Jen pod tímto stavem nabití","fine.dis.l":"Jednou úplně vybít každých","fine.cal.a":"Časové okno od","fine.cal.e":"do","fine.cal.s":"Jen pod tímto stavem nabití","fine.cal.i":"Proud na věž","fine.cal.i_hint":"Pod asi 1,9 A rozpozná BMS „klid“ – nechte trochu rezervu.","fine.cal.f":"Průchod hotov pod (nejnižší článek)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Pauza po úplném průchodu","fine.feed_in.v":"Minimální předpověď na zítřek","d.rev":"Co automatiky v posledních dnech udělaly nebo by udělaly v režimu „Aktivní“. Klepnutím na řádek otevřete funkci.","chk.off_w":"vypnuto","chk.off":"Stojí na „Vypnuto“ a nic nezaznamenává. V režimu „Sledovat“ uvidíte, co by dělala, aniž by zasahovala.","chk.bad_w":"zkontrolovat","chk.bad":{"one":"{n} den s varováním. Hlášení níže ukazují, co nefungovalo.","few":"{n} dny s varováním. Hlášení níže ukazují, co nefungovalo.","many":"{n} dne s varováním. Hlášení níže ukazují, co nefungovalo.","other":"{n} dní s varováním. Hlášení níže ukazují, co nefungovalo."},"chk.acts_w":"zasahuje","chk.acts":{"one":"{n} den se zásahem. Body na křivce ukazují kdy.","few":"{n} dny se zásahem. Body na křivce ukazují kdy.","many":"{n} dne se zásahem. Body na křivce ukazují kdy.","other":"{n} dní se zásahem. Body na křivce ukazují kdy."},"chk.ready_w":"připraveno","chk.ready":"Aktivní. V tomto období nebyl nutný žádný zásah.","chk.decide_w":"rozhodnout","chk.decide":{"one":"{n} den, kdy by zasáhla. Křivka ukazuje kdy. Zda „Aktivní“, nebo „Vypnuto“, je na vás.","few":"{n} dny, kdy by zasáhla. Křivka ukazuje kdy. Zda „Aktivní“, nebo „Vypnuto“, je na vás.","many":"{n} dne, kdy by zasáhla. Křivka ukazuje kdy. Zda „Aktivní“, nebo „Vypnuto“, je na vás.","other":"{n} dní, kdy by zasáhla. Křivka ukazuje kdy. Zda „Aktivní“, nebo „Vypnuto“, je na vás."},"chk.collect_w":"sbírá data","chk.collect":{"one":"{n} den, kdy by zasáhla, ale sleduje teprve od {since}. Pár dalších dní ukáže, zda se to stává častěji.","few":"{n} dny, kdy by zasáhla, ale sleduje teprve od {since}. Pár dalších dní ukáže, zda se to stává častěji.","many":"{n} dne, kdy by zasáhla, ale sleduje teprve od {since}. Pár dalších dní ukáže, zda se to stává častěji.","other":"{n} dní, kdy by zasáhla, ale sleduje teprve od {since}. Pár dalších dní ukáže, zda se to stává častěji."},"chk.wait_w":"čeká","chk.wait":"Sleduje. Zatím nenastal žádný vhodný případ.","chk.c_e":"varování","chk.c_g":"zásah","chk.c_w":"zásah (jen sledování)","chk.c_o":"vypnuto","chk.c_n":"bez dat","chk.c_none":"nic","chk.k_w":"zásah (Sledovat)","chk.k_g":"zásah","chk.k_e":"varování","chk.k_o":"vypnuto","chk.sum_on":{"one":"{n} aktivní","few":"{n} aktivní","many":"{n} aktivní","other":"{n} aktivních"},"chk.sum_obs":{"one":"{n} sleduje","few":"{n} sledují","many":"{n} sleduje","other":"{n} sleduje"},"chk.sum_off":{"one":"{n} vypnutá","few":"{n} vypnuté","many":"{n} vypnuté","other":"{n} vypnutých"},"chk.sum_dec":{"one":"{n} k rozhodnutí","few":"{n} k rozhodnutí","many":"{n} k rozhodnutí","other":"{n} k rozhodnutí"},"chk.sum_bad":{"one":"{n} ke kontrole","few":"{n} ke kontrole","many":"{n} ke kontrole","other":"{n} ke kontrole"},"chk.graph":"Stav nabití a rezerva za posledních 7 dní se záznamy automatizace","chk.loading":"Načítá se historie …","chk.nohist":"Historie stavu nabití nenalezena.","chk.l_soc":"Stav nabití","chk.l_res":"Záložní rezerva","chk.l_would":"Rezerva při „Aktivní“","own.mode":"Režim řízení","own.free":"Střídač sám","own.base":"Základní hodnota","own.hand":"ručně","own.idle":"nenabíjí ze sítě","own.ext":"zvenčí, ne tato karta","own.ext_v":"změněno","own.lock":"Blokace nabíjení","own.lock_v":"Nabíjení zablokováno","own.backup_v":"Záložní napájení","fp.title":"Časová osa","fp.view":"Zobrazit","fp.plan":"Naplánovat „Nabít a držet“","fp.handle":"Cíl a držet do","fp.go":"Spustit plán","fp.no":"Zahodit","fp.note":"Cíl, výkon, maximální doba a „Držet do“ se převezmou jako z posuvníků. Spustí se až po potvrzení.","fp.until":"do {t}","fp.hint_drag":"Přetáhněte bod nebo klepněte do grafu: výš = nabít víc, víc vpravo = držet déle.","fp.busy":"Běží {name}. Plánovat půjde znovu, až se nic nenabíjí ani nedrží.","fp.nofc":"Bez profilu spotřeby a předpovědi FV ukazuje graf jen historii.","fp.kwh":"ze sítě","fp.dur":"Doba","fp.reach":"Cíl dosažen","fp.maxdur":"Maximální doba","fp.cost":"Náklady (aktuální cena)","fp.after":"pak vydrží do","fp.v_dur":"{h} při {p}","fp.v_reach":"v {t}","fp.v_stop":"ne zcela, nabíjení skončí {t}","fp.v_cost":"cca {c}","fp.v_nocharge":"nic, drží {r}","fp.v_far":"i po {t}","fp.v_sun":"slunce ({t})","fp.dur_short":"Při {p} trvá nabíjení na {target} asi {h} h, maximální doba je ale jen {d} h. Baterie pak drží dosaženou úroveň.","fp.soon":"Nadcházející","fp.n_hold":"„Nabít a držet“ končí, rezerva se vrací","fp.n_charge":"Nabíjení ze sítě končí nejpozději","fp.n_zp":"Časový plán spouští „Nabít a držet“","fp.n_full":"Plné nabití na řadě (nabije se následující noc)","fp.n_full_rem":"Plné nabití na řadě (jen připomenutí)","fp.n_sun":"Slunce opět pokryje spotřebu","fp.n_res":"Baterie dosáhne rezervy","fp.est":"předpověď","fp.aria":"Stav nabití za posledních 12 a příštích 24 hodin","fp.res":"Rezerva {r}","fp.now":"teď","fp.l_soc":"Stav nabití","fp.l_fc":"Předpověď","fp.l_plan":"váš plán","fp.l_run":"právě běží","fp.l_res":"Rezerva","fp.l_pv":"Slunce (předpověď)","fp.setting":"Nastavují se hodnoty časové osy …","fp.not_set":"Hodnoty časové osy nedorazily. Zkontrolujte prosím cíl, výkon, maximální dobu a „Držet do“.","btn.close":"Zavřít","full.skip":"Tuto noc vynechat","full.unskip":"Nevynechávat","full.skip_until":"vynecháno do {t}","full.skip_hint":"Příští čas kontroly odpadne, pak podle nastavení.","full.st_due_skip":"naposledy plná {ago} ({date}) · na řadě – vynecháno do {t}","fp.n_full_skip":"Plné nabití se už nevynechává","full.skip_after":"Pak opět podle nastavení.","winter.title":"Zimní ochrana","winter.confirm":"Aktivní: je-li baterie téměř prázdná a nejnižší článek je mnoho hodin pod prahem, HA spustí „Nabít a držet“: nabije ze sítě na cíl a nějakou dobu ho drží. Zda to slabému článku pomáhá, není prokázáno. Zapnout?","winter.st_ready":"připravena · nejnižší článek {cell} · nabije na {target}, když je {h} h pod {u} a baterie má nejvýše {soc}","winter.st_count":"nejnižší článek od {since} pod {u} · v {at} nabije na {target}","winter.st_would":"nejnižší článek od {since} pod {u} · v {at} by nabila na {target}","winter.st_run":"spustila „Nabít a držet“ · drží {target} do {to}","winter.st_skip":"vynechává: {why}","winter.why_backup":"zjištěn výpadek proudu","winter.why_cal":"zasahuje pomoc s kalibrací","d.winter":"Krátce dobije ze sítě, když je nejslabší článek při téměř prázdné baterii dlouho nízko.","fine.winter.u":"Nejnižší článek pod","fine.winter.s":"Jen do stavu nabití","fine.winter.h":"Nízko po dobu","fine.winter.z":"Nabít na","fine.winter.d":"Pak držet"},
  "pl":{"title":"Sterowanie baterią","aria.mode":"Tryb","btn.start":"Uruchom","btn.cancel":"Anuluj","btn.stop":"Zakończ teraz","btn.reset":"Resetuj","brake.title":"Hamulec ładowania","brake.confirm":"Aktywny: gdy tylko któreś ogniwo podczas ładowania osiągnie wartość startową, HA ogranicza moc ładowania z PV na falowniku (w krokach po 20 %, nigdy poniżej mocy minimalnej) i ponownie ją zwalnia poniżej wartości zwolnienia. Włączyć?","brake.activate":"Aktywuj","brake.log":"Ostatnie interwencje","readonly":"Obsługa tylko dla administratorów","miss.helpers":"Brakuje pomocników: {ids}. Bez pakietu pomocników (akku_steuerung_helfer_en.yaml) i automatyzacji z blueprintu fronius_akku_steuerung_en.yaml ta karta niczym nie steruje.","miss.link":"Instrukcja: instalacja","mode.Automatik":"Automatyczny","mode.Laden aus Netz":"Ładuj z sieci","mode.Entladen":"Rozładuj","stage.Aus":"Wyłączony","stage.Nur beobachten":"Obserwuj","stage.Aktiv":"Aktywny","sl.power":"Moc","sl.target":"Docelowy SOC","sl.duration":"Maks. czas","sl.start":"Start od","sl.release":"Zwolnij poniżej","sl.min":"Min. moc","ctip.nominal":"{c} C względem pojemności nominalnej {cap} kWh","ctip.soh":" · {c} C względem pozostałej pojemności {cap} kWh (SoH {soh} %)","bst.off":"wyłączony – falownik ładuje bez ograniczeń ze strony HA","bst.active":"hamuje do {p} · najwyższe ogniwo {cell} {u} (zwolnienie poniżej {rel})","bst.observe":"teraz hamowałby do {p} (tylko obserwacja) · najwyższe ogniwo {cell} {u}","bst.ready":"gotowy · najwyższe ogniwo {cell} {u} · działa od {start}","bst.ready_observe":"gotowy · najwyższe ogniwo {cell} {u} · działa od {start} (tylko obserwacja)","bst.still_limited":" · falownik nadal ograniczony","blog.none":"jeszcze brak – pojawią się, gdy któreś ogniwo podczas ładowania osiągnie wartość startową","conf.reset":"Falownik jest obecnie sterowany z zewnątrz. Zresetować współczynniki ładowania i rozładowania do 100 % i sterowanie na „Automatyczny”?","conf.charge":"Ładować z sieci z żądaną mocą {p} do {target}","conf.discharge":"Rozładować baterię z żądaną mocą {p} do {target}","conf.to_target":"celu","conf.until_end":", najdłużej {h} h ({end}).","conf.end":".","conf.discharge_note":" To, czego dom nie zużyje, trafia do sieci.","warn.charge":"Cel ({target} %) nie jest wyższy niż aktualny stan naładowania ({soc} %).","warn.discharge":"Cel ({target} %) nie jest niższy niż aktualny stan naładowania ({soc} %).","inv.auto":"Falownik: automatyczny","inv.auto_rates":"Falownik: automatyczny, ale współczynniki {in} % / {out} %","inv.tap_auto":" · dotknij „Automatyczny”, aby zresetować","inv.force_charge":"Falownik: wymuszone ładowanie do {p}","inv.force_discharge":"Falownik: wymuszone rozładowanie do {p}","inv.external":" (uruchomione z zewnątrz)","inv.brake":"Falownik: hamulec ładowania aktywny (ładowanie do {p})","inv.limit":"Falownik: ograniczenie aktywne (ładowanie {in} %, rozładowanie {out} %)","flow.charge":"ładuje {p}","flow.discharge":"rozładowuje {p}","flow.idle":"w spoczynku","act.ends_at":"Zakończy się po osiągnięciu {target}","act.ends_down":"Zakończy się po rozładowaniu do {target}","act.target":"celu","act.or_latest":" lub najpóźniej o {time}","act.end":".","cal.title":"Pomoc w kalibracji","cal.confirm":"Aktywny: w nocy, w oknie czasowym automatyzacji i przy niskim stanie naładowania, HA ogranicza rozładowanie do kilkuset watów, aby BMS mógł ponownie skalibrować stan naładowania (SOC calibration fine). To, czego dom potrzebuje więcej, pochodzi wtedy z sieci. Włączyć?","cal.st_off":"wyłączona","cal.st_ready":"gotowa – działa w nocy przy niskim stanie naładowania","cal.st_observe":"tylko obserwuje – zadziałałaby w nocy przy niskim stanie naładowania (zob. dziennik)","cal.st_active":"ogranicza rozładowanie do {p} · najniższe ogniwo {u}","cal.last":" · ostatni pełny przebieg {when}","cal.never":" · jeszcze brak pełnego przebiegu","cal.bms":" · ostatnia kalibracja wg BMS {when} ({soc})","cal.log":"Pomoc w kalibracji: {msg}","inv.cal":"Falownik: pomoc w kalibracji aktywna (rozładowanie do {p})","eta.full":" · pełna ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · wystarczy do ~{time}","eta.sun":" · wystarczy do słońca (~{time}, zostanie {soc} %)","hold.title":"Naładuj i utrzymaj","hold.start":"Uruchom …","hold.stop":"Zakończ","hold.until":"Utrzymuj do","hold.plus":"+{h} h","hold.st_off":"wyłączone · rezerwa awaryjna {r}","hold.st_charge":"ładuje do {target} · potem utrzymuje do {until}","hold.st_hold":"utrzymuje {r} do {until} · przy awarii zasilania falownik zwalnia baterię","hold.st_start":"uruchamianie …","hold.st_backup":"Zasilanie awaryjne aktywne – falownik zwolnił baterię","hold.st_restore":"wyłączone · rezerwa awaryjna nadal na {r}, zostanie przywrócona do {b}","hold.no_reserve":"Nie znaleziono rezerwy awaryjnej (wymagany fronius_modbus z dostępem web)","hold.conf_charge":"Ładować z sieci z żądaną mocą {p} do {target}, a potem utrzymywać do {until}.","hold.conf_hold":"Utrzymywać baterię na {target} do {until}.","hold.conf_note":" Do tego czasu bateria nie rozładuje się poniżej tego poziomu, dom pobiera prąd z sieci. Przy awarii zasilania falownik sam zwalnia baterię.","hold.warn_until":"„Utrzymuj do” musi być w przyszłości.","hold.chip":"Utrzymuje","hold.then":" · potem utrzymywać do {until}","hold.st_noraise":"włączone, ale rezerwa awaryjna jest tylko na {r} – bateria nie jest utrzymywana (zob. powiadomienie, ponowna próba co 15 min)","hold.block_on":"ładowanie zablokowane (dodanie modułu)","hold.block_wait":"blokada ładowania nastąpi (dodanie modułu)","hold.st_hold_block":"utrzymuje {r} do {until} · ładowanie zablokowane (dodanie modułu) · przy awarii zasilania falownik zwalnia tylko rozładowanie","stage.Nur erinnern":"Przypominaj","full.title":"Pełne ładowanie","full.confirm":"Aktywne: jeśli bateria nie była pełna od {n} dni, Home Assistant naładuje ją w nocy z sieci do 100 % – do {kwh} kWh z sieci na ładowanie, małą mocą i mocą końcową od wysokiego napięcia ogniwa (ustawienia w automatyzacji „strażnik pełnego ładowania”).","full.st_run":"ładuje z sieci do 100 % (strażnik pełnego ładowania)","full.st_unknown":"ostatnio pełna: jeszcze nieznane – liczy od teraz","full.st_ok":"ostatnio pełna {ago} ({date}) · należne od {due}","full.st_due_on":"ostatnio pełna {ago} ({date}) · należne – w nocy naładuje z sieci do 100 %","full.st_due_obs":"ostatnio pełna {ago} ({date}) · należne – naładuj raz do 100 %","full.st_due_off":"ostatnio pełna {ago} ({date})","full.today":"dziś","full.ago":{"one":"{n} dzień temu","few":"{n} dni temu","many":"{n} dni temu","other":"{n} dnia temu"},"dis.title":"Hamulec rozładowania","dis.confirm":"Aktywny: gdy najniższe ogniwo pod koniec rozładowania spadnie poniżej progu (domyślnie 3,00 V), HA podnosi rezerwę awaryjną do bieżącego stanu naładowania – akumulator przestaje się rozładowywać, a dom bierze resztę z sieci. Zwolnienie, gdy stan naładowania znów będzie o 3 punkty wyżej, przy awarii zasilania natychmiast. Co 14 dni może raz rozładować się do końca, aby BMS mógł się skalibrować. Włączyć?","dis.st_off":"wyłączone","dis.st_ready":"gotowy – działa pod koniec rozładowania, gdy najniższe ogniwo spadnie poniżej progu · najniższe ogniwo {u}","dis.st_observe":"tylko obserwuje – pod koniec rozładowania podniósłby rezerwę awaryjną (zob. dziennik) · najniższe ogniwo {u}","dis.st_active":"trzyma akumulator: rezerwa awaryjna {r} (wcześniej {v}) · najniższe ogniwo {u} · zwolni, gdy stan naładowania będzie o 3 punkty wyżej","dis.log":"Hamulec rozładowania: {msg}","grid.title":"Łagodne ładowanie z sieci","grid.confirm":"Aktywne: podczas ładowania z sieci HA obniża moc ładowania z sieci w falowniku w dwóch krokach, gdy tylko najwyższe ogniwo pod koniec rośnie. Ładowanie trwa przez to nieco dłużej; nie jest jeszcze udowodnione, że pomaga ogniwom. Włączyć?","grid.st_off":"wyłączone – podczas ładowania z sieci ustawiona moc pozostaje do końca","grid.st_ready":"gotowe – działa podczas ładowania z sieci, gdy najwyższe ogniwo pod koniec rośnie · najwyższe ogniwo {cell} {u}","grid.st_ready_observe":"tylko obserwuje – pod koniec ładowania z sieci obniżyłoby moc (zob. dziennik) · najwyższe ogniwo {cell} {u}","grid.st_active":"obniża ładowanie z sieci do {p} (krok {s}) · najwyższe ogniwo {cell} {u}","grid.st_observe":"obniżyłoby teraz do {p} (krok {s}, tylko obserwuje) · najwyższe ogniwo {cell} {u}","grid.log":"Łagodne ładowanie z sieci: {msg}","res.title":"Rezerwa nadążna","res.confirm":"Aktywna: poniżej wartości startowej bateria już się nie rozładowuje. Gdy spada przez zużycie własne BMS, HA krok po kroku obniża rezerwę falownika (do dolnej granicy), aby nie doładowywał z sieci. Najpierw sprawdzić trybem „Obserwuj” i testem we własnej instalacji. Włączyć?","res.start":"Wartość startowa","res.floor":"Dolna granica","res.st_off":"wyłączona – falownik trzyma ustawioną rezerwę","res.st_ready":"gotowa · bateria {soc} · trzyma od {start}","res.st_ready_observe":"tylko obserwuje · bateria {soc} · trzymałaby od {start} (zob. dziennik)","res.st_hold":"trzyma na {r} (start {start}) · od {since}","res.st_hold_observe":"trzymałaby na {r} (start {start}, tylko obserwuje) · od {since}","res.eta":{"one":" · jeszcze ~{n} dzień do {floor}","few":" · jeszcze ~{n} dni do {floor}","many":" · jeszcze ~{n} dni do {floor}","other":" · jeszcze ~{n} dnia do {floor}"},"res.at_floor":" · dolna granica {floor} osiągnięta – poniżej falownik doładowuje z sieci","res.st_pause":"wstrzymana – {why}","res.why_hold":"Ładuj i trzymaj","res.why_brake":"hamulec rozładowania trzyma rezerwę","res.why_mode":"tryb baterii „{mode}”","res.no_entity":"Nie znaleziono rezerwy falownika – podać w karcie pod reserve_follow: → reserve:","auto.title":"Automatyki","auto.close":"Zamknij","chip.on":"wł.","chip.off":"wył.","rev.title":"Przegląd","rev.sub":{"one":"ostatni dzień · z dziennika","few":"ostatnie {n} dni · z dziennika","many":"ostatnich {n} dni · z dziennika","other":"ostatnich {n} dnia · z dziennika"},"rev.did":{"one":"dni z ingerencją: {n}","few":"dni z ingerencją: {n}","many":"dni z ingerencją: {n}","other":"dni z ingerencją: {n}"},"rev.would":{"one":"dni, w których by zadziałała: {n} (tylko obserwacja)","few":"dni, w których by zadziałała: {n} (tylko obserwacja)","many":"dni, w których by zadziałała: {n} (tylko obserwacja)","other":"dni, w których by zadziałała: {n} (tylko obserwacja)"},"rev.warn":{"one":"dni z ostrzeżeniem: {n}","few":"dni z ostrzeżeniem: {n}","many":"dni z ostrzeżeniem: {n}","other":"dni z ostrzeżeniem: {n}"},"rev.none":"brak ingerencji","rev.since":"od {date}","rev.last":"ostatnio {when}:","rev.loading":"odczyt dziennika …","rev.error":"dziennik nieczytelny","rev.chip":{"one":"{n} dzień","few":"{n} dni","many":"{n} dni","other":"{n} dnia"},"zp.title":"Harmonogram","zp.confirm":"Aktywny: o ustawionych godzinach HA sam uruchamia „Naładuj i utrzymaj” i, jeśli tak ustawiono, ładuje z sieci. Opłaca się to tylko wtedy, gdy prąd jest w tym czasie wyraźnie tańszy. Włączyć?","zp.st_off":"wyłączony","zp.st_none":"nie włączono żadnej godziny","zp.st_next":"start {day} o {from}, ładuje do {target} i utrzymuje do {to}","zp.st_next_hold":"start {day} o {from}, utrzymuje do {to} bez ładowania","zp.st_run":"działa do {to}","zp.st_skip":"pomija do {to}: {why}","zp.st_soon":"zaraz się zacznie …","zp.st_wait":"czeka – czy automatyzacja „Harmonogram” działa i czy rezerwa awaryjna jest odczytywana?","zp.st_observe":" · tylko obserwuje, niczego nie przełącza","zp.why_halten":"„Naładuj i utrzymaj” już działa","zp.why_modus":"tryb baterii nie jest „Automatyczny”","zp.why_voll":"należne jest pełne ładowanie","zp.why_leer":"SOC poniżej 10 %","zp.why_kurz":"zostało mniej niż 15 minut","zp.leg_charge":"ładuje, potem utrzymuje","zp.leg_hold":"tylko utrzymuje","zp.daily":"codziennie","zp.row_charge":"Ładuj do {target}, potem utrzymuj","zp.row_hold":"Tylko utrzymuj, bez ładowania z sieci","zp.add":"Dodaj godzinę","zp.from":"Początek","zp.to":"Koniec","zp.days":"Dni tygodnia","zp.charge":"Ładuj i utrzymuj","zp.hold":"Tylko utrzymuj","zp.save":"Zapisz","zp.del":"Usuń","zp.err_short":"Między początkiem a końcem musi być co najmniej 30 minut.","zp.err_days":"Wybierz co najmniej jeden dzień tygodnia.","zp.err_overlap":"Nakłada się na {slot}.","zp.hint_now":"Ten czas właśnie trwa: start zaraz po zapisaniu.","zp.hint_run":"Właśnie działa: cel i koniec obowiązują od następnego razu, inny początek kończy „Naładuj i utrzymaj”.","eig.title":"Autokonsumpcja","eig.auto":"Automatycznie","eig.manual":"Własny cel","eig.target":"Oddawanie","eig.set":"Przełącz","eig.confirm":"Falownik stale utrzymuje wtedy na liczniku wybrane oddawanie zamiast 0 W, w nocy także z baterii. Przydatne na przykład, gdy reguluje też drugi magazyn. Przełączyć?","eig.st_auto":"falownik reguluje do 0 W na liczniku sieci","eig.st_manual":"falownik utrzymuje {p} oddawania na liczniku sieci","eig.st_draw":"Uwaga: cel to {p} poboru z sieci – bateria może ładować się z sieci bez końca","eig.st_wait":"przełączanie …","peaks.title":"Szczyty poboru","peaks.confirm":"Aktywny: HA ogranicza ładowanie z sieci i ścina szczyty, zależnie od tego, co jest włączone poniżej. Przy ścinaniu szczytów falownik stale pobiera trochę prądu z sieci. Jeśli HA w tym czasie przestanie działać, ładuje dalej, w najgorszym razie do pełnej baterii. Włączyć?","peaks.now":"{month}: najwyższy kwadrans {kw} ({when})","peaks.none":"liczy od następnego pełnego kwadransa","peaks.hint":"Najwyższy kwadrans każdego miesiąca w kW. Linia przerywana: twój limit {p}.","peaks.la":"Ogranicz ładowanie z sieci","peaks.la_sub":"Dom i bateria razem najwyżej {p}","peaks.ka":"Ścinaj szczyty","peaks.ka_sub":"Zanim bateria się rozładuje, z sieci równomiernie płynie trochę prądu","peaks.max":"Limit","peaks.below":"poniżej","peaks.st_draw":"pobiera {p} z sieci","feed_in.title":"Oddawanie do sieci","feed_in.confirm":"Aktywny: w wybranych miesiącach bateria o ustawionej godzinie oddaje prąd do sieci. Jeśli HA w tym czasie przestanie działać, rozładowuje się dalej do rezerwy awaryjnej. Włączyć?","feed_in.until":"Do poziomu","feed_in.months":"Miesiące","feed_in.hint":"Tylko w wybranych miesiącach. Z prognozą słońca w automatyzacji tylko wtedy, gdy następnego dnia ma być dość słońca.","feed_in.st_none":"nie wybrano miesiąca","feed_in.st_done":"gotowe, bateria osiągnęła {soc}","feed_in.st_run":"oddaje {p}, aż bateria będzie miała {soc}, najpóźniej do {to}","feed_in.st_wait":"czeka na automatyzację albo na dość słońca","feed_in.st_next":"start {day} o {from}: {p} do sieci, aż bateria będzie miała {soc}","feed_in.st_month":"znów od: {month}","eig.st_by":"teraz steruje „{name}”","peaks.st_hand":"wstrzymane, bo autokonsumpcję zmieniono ręcznie. Włącz stopień ponownie, aby kontynuować","pg.load":"Ładowanie","pg.reserve":"Rezerwa","pg.cells":"Ochrona ogniw","pg.grid":"Sieć","pg.back":"Wszystkie funkcje","pg.more":"Więcej wartości jest w automatyzacji","pg.less":"{name} mniej","pg.plus":"{name} więcej","pg.days":"Najpóźniej co","pg.day_n":{"one":"{n} dzień","few":"{n} dni","many":"{n} dni","other":"{n} dnia"},"pg.grid_charge":"Naładuj z sieci","pg.wait":"czeka: trwa {name}","d.charge":"Ładuje od razu do celu. Moc i maksymalny czas obowiązują też dla Naładuj i utrzymaj oraz dla harmonogramu.","d.hold":"Ładuje do celu i utrzymuje baterię do wybranej godziny. Przy awarii zasilania falownik ją zwalnia.","d.zp":"Uruchamia Naładuj i utrzymaj o stałych godzinach.","d.full":"Jeśli bateria długo nie była pełna, w nocy ładuje się z sieci do 100 %. Potem stan naładowania znów się zgadza.","d.res":"Zimą utrzymuje rezerwę bez doładowywania przez falownik z sieci.","d.brk":"Zwalnia ładowanie z PV, gdy któreś ogniwo jest zbyt pełne.","d.gr":"Pod koniec ładuje z sieci wolniej, aby żadne ogniwo nie było zbyt pełne.","d.dis":"Utrzymuje baterię, gdy najsłabsze ogniwo spada zbyt nisko.","d.cal":"W nocy rozładowuje powoli, aby bateria mogła skorygować stan naładowania.","d.eig":"Zwykle falownik utrzymuje przyłącze sieciowe na 0 W. Tutaj możesz ustawić własną wartość.","d.peaks":"Ogranicza wysoki pobór z sieci: podczas ładowania z sieci i zanim bateria się rozładuje.","d.feed_in":"Wieczorem oddaje energię z baterii do sieci.","rel.over":"Ma pierwszeństwo przed","rel.yield":"Ustępuje","rel.uses":"Potrzebuje","rel.used":"Używane przez","rel.slow":"Spowalnia","rel.slowed":"Spowalniane przez","now.ext":"Bateria jest sterowana z zewnątrz","now.backup":"Awaria zasilania: bateria zasila dom","now.charge":"Bateria ładuje się z sieci do {target}","now.discharge":"Bateria rozładowuje się do {target}","now.hold":"Bateria utrzymuje {r} do {until}","now.hold_sub":"Do tego czasu nie rozładowuje się dalej.","now.feed":"Bateria oddaje {p} do sieci","now.draw":"Falownik pobiera {p} z sieci","now.brake":"Ładowanie jest spowolnione","now.cal":"Bateria celowo rozładowuje się powoli","now.stop":"Bateria nie rozładowuje się dalej","now.low_sub":"Jest na rezerwie {r}.","now.chg":"Bateria ładuje się mocą {p}","now.dis":"Bateria rozładowuje się mocą {p}","now.idle":"Bateria odpoczywa","now.auto":"Falownik reguluje sam","now.by":"Steruje „{name}”.","own.charge":"Ładowanie maksymalnie","own.discharge":"Rozładowanie maksymalnie","own.floor":"Rezerwa awaryjna","own.grid":"Moc ładowania z sieci","own.meter":"Cel na liczniku","own.in":"{p} oddawania","own.out":"{p} poboru","hint.peaks":"włączone, ale „Ogranicz ładowanie z sieci” i „Ścinaj szczyty” są oba wyłączone","hint.eig":"czeka: w Autokonsumpcji ustawiona jest własna wartość docelowa","hint.feed":"kończy się już na {start}, tyle utrzymuje „{name}”","hint.cal":"nigdy nie dochodzi do głosu: „{name}” utrzymuje baterię już od {start}","hint.dur":"Do {target} potrzeba około {h} h, a ustawiono maksymalnie {d} h. Bateria nie naładuje się wtedy do celu.","fine.title":"Ustawienia szczegółowe","fine.load":"Odczyt automatyzacji …","fine.none":"Nie znaleziono pasującej automatyzacji. Ustawienia szczegółowe wymagają blueprintów od pakietu 1.23.0.","fine.noforecast":"Automatyzacja nie ma ustawionej prognozy PV – bez niej nie ma prognozy minimalnej.","fine.helper":"Brakuje pomocnika {id} (tekst, najwyżej 120 znaków). Z nim wartości można zmieniać tutaj.","fine.long":"Pomocnik {id} jest za krótki: potrzeba {n} znaków, dozwolone {max}. Ustaw w HA maksymalną długość na 120.","fine.foot":"Obowiązują wartości automatyzacji.","fine.changed":{"one":"{n} wartość różni się od automatyzacji.","few":"{n} wartości różnią się od automatyzacji.","many":"{n} wartości różni się od automatyzacji.","other":"{n} wartości różni się od automatyzacji."},"fine.reset":"Użyj wartości automatyzacji","fine.off":"wył.","fine.never":"nigdy","fine.hold.n":"Najpierw naładuj z sieci do celu","fine.hold.n_sub":"Wył.: tylko utrzymuj to, co już jest w baterii","fine.hold.t":"Utrzymuj najwyżej","fine.full.u":"Godzina sprawdzenia","fine.full.p":"Moc ładowania","fine.full.w":"Moc końcowa od najwyższego ogniwa","fine.full.q":"Moc końcowa","fine.full.v":"Przerwanie od najwyższego ogniwa","fine.full.v_hint":"Nie poniżej 3,65 V: dopiero gdy ogniwo osiągnie ok. 3,65 V, BMS zgłasza „pełna” i ustawia stan naładowania na 100 %.","fine.full.h":"Maks. czas","fine.full.n":"Kolejna próba najwcześniej po","fine.res.a":"Obniżaj od … poniżej rezerwy","fine.res.m":"Czas potwierdzenia","fine.gr.u":"Stopień 1 od najwyższego ogniwa","fine.gr.p":"Stopień 1 – moc","fine.gr.v":"Stopień 2 od najwyższego ogniwa","fine.gr.q":"Stopień 2 – moc","fine.gr.m":"Powiadom, gdy do maks. czasu zostaje mniej niż","fine.dis.u":"Hamuj poniżej (najniższe ogniwo)","fine.dis.s":"Tylko poniżej tego stanu naładowania","fine.dis.l":"Raz całkowicie rozładuj co","fine.cal.a":"Okno czasowe od","fine.cal.e":"do","fine.cal.s":"Tylko poniżej tego stanu naładowania","fine.cal.i":"Prąd na wieżę","fine.cal.i_hint":"Poniżej ok. 1,9 A BMS rozpoznaje „spoczynek” – zostaw trochę zapasu.","fine.cal.f":"Przebieg zakończony poniżej (najniższe ogniwo)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Przerwa po pełnym przebiegu","fine.feed_in.v":"Minimalna prognoza na jutro","d.rev":"Co automatyki zrobiły w ostatnich dniach lub zrobiłyby w trybie „Aktywny”. Dotknij wiersza, aby otworzyć funkcję.","chk.off_w":"wył.","chk.off":"Ustawiona na „Wyłączony” i nic nie zapisuje. W trybie „Obserwuj” zobaczysz, co by zrobiła, bez jej ingerencji.","chk.bad_w":"sprawdź","chk.bad":{"one":"Ostrzeżenie w {n} dniu. Komunikaty poniżej pokazują, co nie zadziałało.","few":"Ostrzeżenia w {n} dniach. Komunikaty poniżej pokazują, co nie zadziałało.","many":"Ostrzeżenia w {n} dniach. Komunikaty poniżej pokazują, co nie zadziałało.","other":"Ostrzeżenia w {n} dnia. Komunikaty poniżej pokazują, co nie zadziałało."},"chk.acts_w":"ingeruje","chk.acts":{"one":"Ingerowała w {n} dniu. Punkty na wykresie pokazują, kiedy.","few":"Ingerowała w {n} dniach. Punkty na wykresie pokazują, kiedy.","many":"Ingerowała w {n} dniach. Punkty na wykresie pokazują, kiedy.","other":"Ingerowała w {n} dnia. Punkty na wykresie pokazują, kiedy."},"chk.ready_w":"gotowa","chk.ready":"Aktywna. W tym okresie żadna ingerencja nie była potrzebna.","chk.decide_w":"zdecyduj","chk.decide":{"one":"Ingerowałaby w {n} dniu. Wykres pokazuje, kiedy. „Aktywny” czy „Wyłączony” – decydujesz ty.","few":"Ingerowałaby w {n} dniach. Wykres pokazuje, kiedy. „Aktywny” czy „Wyłączony” – decydujesz ty.","many":"Ingerowałaby w {n} dniach. Wykres pokazuje, kiedy. „Aktywny” czy „Wyłączony” – decydujesz ty.","other":"Ingerowałaby w {n} dnia. Wykres pokazuje, kiedy. „Aktywny” czy „Wyłączony” – decydujesz ty."},"chk.collect_w":"zbiera dane","chk.collect":{"one":"Ingerowałaby w {n} dniu, ale obserwuje dopiero od {since}. Kilka kolejnych dni pokaże, czy zdarza się to częściej.","few":"Ingerowałaby w {n} dniach, ale obserwuje dopiero od {since}. Kilka kolejnych dni pokaże, czy zdarza się to częściej.","many":"Ingerowałaby w {n} dniach, ale obserwuje dopiero od {since}. Kilka kolejnych dni pokaże, czy zdarza się to częściej.","other":"Ingerowałaby w {n} dnia, ale obserwuje dopiero od {since}. Kilka kolejnych dni pokaże, czy zdarza się to częściej."},"chk.wait_w":"czeka","chk.wait":"Obserwuje. Jak dotąd nie było pasującego przypadku.","chk.c_e":"ostrzeżenie","chk.c_g":"ingerowała","chk.c_w":"ingerowałaby","chk.c_o":"wył.","chk.c_n":"brak danych","chk.c_none":"nic","chk.k_w":"ingerowałaby (Obserwuj)","chk.k_g":"ingerowała","chk.k_e":"ostrzeżenie","chk.k_o":"wył.","chk.sum_on":{"one":"{n} aktywna","few":"{n} aktywne","many":"{n} aktywnych","other":"{n} aktywnej"},"chk.sum_obs":{"one":"{n} obserwuje","few":"{n} obserwują","many":"{n} obserwuje","other":"{n} obserwuje"},"chk.sum_off":{"one":"{n} wyłączona","few":"{n} wyłączone","many":"{n} wyłączonych","other":"{n} wyłączonej"},"chk.sum_dec":{"one":"{n} do decyzji","few":"{n} do decyzji","many":"{n} do decyzji","other":"{n} do decyzji"},"chk.sum_bad":{"one":"{n} do sprawdzenia","few":"{n} do sprawdzenia","many":"{n} do sprawdzenia","other":"{n} do sprawdzenia"},"chk.graph":"Stan naładowania i rezerwa z ostatnich 7 dni z wpisami automatyzacji","chk.loading":"Wczytywanie historii …","chk.nohist":"Nie znaleziono historii stanu naładowania.","chk.l_soc":"Stan naładowania","chk.l_res":"Rezerwa awaryjna","chk.l_would":"Rezerwa przy „Aktywny”","own.mode":"Tryb sterowania","own.free":"Falownik sam","own.base":"Wartość bazowa","own.hand":"ręcznie","own.idle":"nie ładuje z sieci","own.ext":"z zewnątrz, nie z tej karty","own.ext_v":"zmienione","own.lock":"Blokada ładowania","own.lock_v":"Ładowanie zablokowane","own.backup_v":"Zasilanie awaryjne","fp.title":"Oś czasu","fp.view":"Pokaż","fp.plan":"Zaplanuj „Naładuj i utrzymaj”","fp.handle":"Cel i utrzymanie do","fp.go":"Uruchom plan","fp.no":"Odrzuć","fp.note":"Cel, moc, maksymalny czas i „Utrzymuj do” zostaną ustawione tak jak suwakami. Start nastąpi dopiero po potwierdzeniu.","fp.until":"do {t}","fp.hint_drag":"Przeciągnij punkt lub dotknij wykresu: wyżej = ładuj więcej, dalej w prawo = utrzymuj dłużej.","fp.busy":"Trwa {name}. Planowanie będzie znów możliwe, gdy nic nie ładuje ani nie utrzymuje.","fp.nofc":"Bez profilu zużycia i prognozy PV wykres pokazuje tylko historię.","fp.kwh":"z sieci","fp.dur":"Czas trwania","fp.reach":"Cel osiągnięty","fp.maxdur":"Maksymalny czas","fp.cost":"Koszt (obecna cena)","fp.after":"potem wystarczy do","fp.v_dur":"{h} przy {p}","fp.v_reach":"o {t}","fp.v_stop":"nie całkiem, ładowanie kończy się {t}","fp.v_cost":"ok. {c}","fp.v_nocharge":"nic, utrzymuje {r}","fp.v_far":"dłużej niż do {t}","fp.v_sun":"słońca ({t})","fp.dur_short":"Przy {p} ładowanie do {target} trwa ok. {h} h, ale maksymalny czas to tylko {d} h. Bateria utrzyma wtedy osiągnięty poziom.","fp.soon":"Wkrótce","fp.n_hold":"Koniec „Naładuj i utrzymaj”, rezerwa wraca","fp.n_charge":"Ładowanie z sieci kończy się najpóźniej","fp.n_zp":"Harmonogram uruchamia „Naładuj i utrzymaj”","fp.n_full":"Należne pełne ładowanie (ładuje następnej nocy)","fp.n_full_rem":"Należne pełne ładowanie (tylko przypomnienie)","fp.n_sun":"Słońce znów pokrywa zużycie","fp.n_res":"Bateria osiąga rezerwę","fp.est":"prognoza","fp.aria":"Stan naładowania z ostatnich 12 i następnych 24 godzin","fp.res":"Rezerwa {r}","fp.now":"teraz","fp.l_soc":"Stan naładowania","fp.l_fc":"Prognoza","fp.l_plan":"twój plan","fp.l_run":"trwa","fp.l_res":"Rezerwa","fp.l_pv":"Słońce (prognoza)","fp.setting":"Ustawianie wartości z osi czasu …","fp.not_set":"Wartości z osi czasu nie dotarły. Sprawdź cel, moc, maksymalny czas i „Utrzymuj do”.","btn.close":"Zamknij","full.skip":"Pomiń tej nocy","full.unskip":"Jednak nie pomijaj","full.skip_until":"pominięte do {t}","full.skip_hint":"Najbliższa godzina sprawdzenia odpada, potem jak ustawiono.","full.st_due_skip":"ostatnio pełna {ago} ({date}) · należne – pominięte do {t}","fp.n_full_skip":"Pełne ładowanie już nie jest pomijane","full.skip_after":"Potem znów jak ustawiono.","winter.title":"Ochrona zimowa","winter.confirm":"Aktywna: gdy bateria jest prawie pusta, a najniższe ogniwo przez wiele godzin pozostaje poniżej progu, HA uruchamia „Naładuj i utrzymaj”: ładuje z sieci do celu i przez jakiś czas utrzymuje. Nie jest udowodnione, że pomaga to słabemu ogniwu. Włączyć?","winter.st_ready":"gotowa · najniższe ogniwo {cell} · ładuje do {target}, gdy przez {h} h jest poniżej {u}, a bateria ma najwyżej {soc}","winter.st_count":"najniższe ogniwo od {since} poniżej {u} · o {at} ładuje do {target}","winter.st_would":"najniższe ogniwo od {since} poniżej {u} · o {at} naładowałaby do {target}","winter.st_run":"uruchomiła „Naładuj i utrzymaj” · utrzymuje {target} do {to}","winter.st_skip":"pomija: {why}","winter.why_backup":"wykryto awarię zasilania","winter.why_cal":"działa pomoc w kalibracji","d.winter":"Krótko doładowuje z sieci, gdy przy prawie pustej baterii najsłabsze ogniwo długo pozostaje nisko.","fine.winter.u":"Najniższe ogniwo poniżej","fine.winter.s":"Tylko do stanu naładowania","fine.winter.h":"Nisko przez","fine.winter.z":"Ładuj do","fine.winter.d":"Potem utrzymuj przez"},
  "sl":{"title":"Upravljanje baterije","aria.mode":"Način","btn.start":"Zaženi","btn.cancel":"Prekliči","btn.stop":"Končaj zdaj","btn.reset":"Ponastavi","brake.title":"Zavora polnjenja","brake.confirm":"Aktivno: takoj ko katera od celic med polnjenjem doseže začetno vrednost, HA omeji moč polnjenja iz sončne elektrarne na razsmerniku (v korakih po 20 %, nikoli pod najmanjšo moč) in jo pod vrednostjo sprostitve znova sprosti. Vklopiti?","brake.activate":"Aktiviraj","brake.log":"Zadnji posegi","readonly":"Upravljanje samo za skrbnike","miss.helpers":"Manjkajo pomočniki: {ids}. Brez paketa pomočnikov (akku_steuerung_helfer_en.yaml) in avtomatizacije iz blueprinta fronius_akku_steuerung_en.yaml ta kartica ničesar ne upravlja.","miss.link":"Navodila: namestitev","mode.Automatik":"Samodejno","mode.Laden aus Netz":"Polni iz omrežja","mode.Entladen":"Prazni","stage.Aus":"Izklopljeno","stage.Nur beobachten":"Opazuj","stage.Aktiv":"Aktivno","sl.power":"Moč","sl.target":"Ciljni SOC","sl.duration":"Maks. trajanje","sl.start":"Začetek pri","sl.release":"Sprostitev pod","sl.min":"Najm. moč","ctip.nominal":"{c} C glede na nazivno kapaciteto {cap} kWh","ctip.soh":" · {c} C glede na preostalo kapaciteto {cap} kWh (SoH {soh} %)","bst.off":"izklopljena – razsmernik polni brez omejitve s strani HA","bst.active":"zavira na {p} · najvišja celica {cell} {u} (sprostitev pod {rel})","bst.observe":"zdaj bi zavirala na {p} (samo opazovanje) · najvišja celica {cell} {u}","bst.ready":"pripravljena · najvišja celica {cell} {u} · ukrepa od {start}","bst.ready_observe":"pripravljena · najvišja celica {cell} {u} · ukrepa od {start} (samo opazovanje)","bst.still_limited":" · razsmernik še omejen","blog.none":"še ni posegov – prikažejo se, ko katera od celic med polnjenjem doseže začetno vrednost","conf.reset":"Razsmernik je trenutno voden od zunaj. Ponastaviti hitrosti polnjenja in praznjenja na 100 % in upravljanje na „Samodejno“?","conf.charge":"Polnjenje iz omrežja z zahtevano močjo {p} do {target}","conf.discharge":"Praznjenje baterije z zahtevano močjo {p} do {target}","conf.to_target":"cilja","conf.until_end":", največ {h} h ({end}).","conf.end":".","conf.discharge_note":" Kar hiša ne porabi, gre v omrežje.","warn.charge":"Cilj ({target} %) ni nad trenutnim stanjem napolnjenosti ({soc} %).","warn.discharge":"Cilj ({target} %) ni pod trenutnim stanjem napolnjenosti ({soc} %).","inv.auto":"Razsmernik: samodejno","inv.auto_rates":"Razsmernik: samodejno, a hitrosti {in} % / {out} %","inv.tap_auto":" · za ponastavitev tapnite „Samodejno“","inv.force_charge":"Razsmernik: prisilno polnjenje do {p}","inv.force_discharge":"Razsmernik: prisilno praznjenje do {p}","inv.external":" (zagnano od zunaj)","inv.brake":"Razsmernik: zavora polnjenja aktivna (polnjenje do {p})","inv.limit":"Razsmernik: omejitev aktivna (polnjenje {in} %, praznjenje {out} %)","flow.charge":"polni {p}","flow.discharge":"prazni {p}","flow.idle":"miruje","act.ends_at":"Konča se, ko doseže {target}","act.ends_down":"Konča se, ko pade na {target}","act.target":"cilj","act.or_latest":" ali najpozneje ob {time}","act.end":".","cal.title":"Pomoč pri kalibraciji","cal.confirm":"Aktivno: ponoči v časovnem oknu avtomatizacije in pri nizkem stanju napolnjenosti HA omeji praznjenje na nekaj sto vatov, da lahko BMS ponovno umeri stanje napolnjenosti (SOC calibration fine). Kar hiša potrebuje več, takrat pride iz omrežja. Vklopiti?","cal.st_off":"izklopljena","cal.st_ready":"pripravljena – ukrepa ponoči pri nizkem stanju napolnjenosti","cal.st_observe":"samo opazuje – ponoči bi ukrepala pri nizkem stanju napolnjenosti (glej dnevnik)","cal.st_active":"omejuje praznjenje na {p} · najnižja celica {u}","cal.last":" · zadnji popolni potek {when}","cal.never":" · popolnega poteka še ni bilo","cal.bms":" · zadnja kalibracija po BMS {when} ({soc})","cal.log":"Pomoč pri kalibraciji: {msg}","inv.cal":"Razsmernik: pomoč pri kalibraciji aktivna (praznjenje do {p})","eta.full":" · polna ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · zadošča do ~{time}","eta.sun":" · zadošča do sonca (~{time}, ostane {soc} %)","hold.title":"Napolni in zadrži","hold.start":"Zaženi …","hold.stop":"Končaj","hold.until":"Zadrži do","hold.plus":"+{h} h","hold.st_off":"izklopljeno · rezerva za izpad {r}","hold.st_charge":"polni na {target} · nato zadrži do {until}","hold.st_hold":"zadrži {r} do {until} · ob izpadu elektrike razsmernik sprosti baterijo","hold.st_start":"zaganjanje …","hold.st_backup":"Rezervno napajanje aktivno – razsmernik je sprostil baterijo","hold.st_restore":"izklopljeno · rezerva za izpad je še na {r}, vrača se na {b}","hold.no_reserve":"Rezerve za izpad ni mogoče najti (potreben je fronius_modbus s spletnim dostopom)","hold.conf_charge":"Polnjenje iz omrežja z zahtevano močjo {p} do {target}, nato zadrži do {until}.","hold.conf_hold":"Zadrži baterijo pri {target} do {until}.","hold.conf_note":" Do takrat se baterija ne izprazni pod to raven, hiša jemlje elektriko iz omrežja. Ob izpadu elektrike razsmernik sam sprosti baterijo.","hold.warn_until":"„Zadrži do“ mora biti v prihodnosti.","hold.chip":"Zadrži","hold.then":" · nato zadrži do {until}","hold.st_noraise":"vklopljeno, a rezerva za izpad je le na {r} – baterija se ne zadržuje (glej obvestilo, nov poskus vsakih 15 min)","hold.block_on":"polnjenje zaklenjeno (dodajanje modula)","hold.block_wait":"zapora polnjenja sledi (dodajanje modula)","hold.st_hold_block":"zadrži {r} do {until} · polnjenje zaklenjeno (dodajanje modula) · ob izpadu elektrike razsmernik sprosti le praznjenje","stage.Nur erinnern":"Opomni","full.title":"Polno polnjenje","full.confirm":"Aktivno: če baterija {n} dni ni bila polna, jo Home Assistant ponoči napolni iz omrežja na 100 % – do {kwh} kWh iz omrežja na polnjenje, z majhno močjo in končno močjo od visoke napetosti celice (nastavitve v avtomatizaciji „čuvaj polnega polnjenja“).","full.st_run":"polni iz omrežja na 100 % (čuvaj polnega polnjenja)","full.st_unknown":"nazadnje polna: še ni znano – šteje od zdaj","full.st_ok":"nazadnje polna {ago} ({date}) · na vrsti od {due}","full.st_due_on":"nazadnje polna {ago} ({date}) · na vrsti – ponoči napolni iz omrežja na 100 %","full.st_due_obs":"nazadnje polna {ago} ({date}) · na vrsti – enkrat napolnite na 100 %","full.st_due_off":"nazadnje polna {ago} ({date})","full.today":"danes","full.ago":{"one":"pred {n} dnem","two":"pred {n} dnevoma","few":"pred {n} dnevi","other":"pred {n} dnevi"},"dis.title":"Zavora praznjenja","dis.confirm":"Aktivno: če najnižja celica ob koncu praznjenja pade pod prag (privzeto 3,00 V), HA dvigne rezervo za izpad na trenutno stanje napolnjenosti – baterija se ne prazni več, hiša vzame preostanek iz omrežja. Sprostitev, ko je stanje napolnjenosti spet 3 točke višje, ob izpadu takoj. Vsakih 14 dni se sme enkrat izprazniti do konca, da BMS lahko kalibrira. Vklopim?","dis.st_off":"izklopljeno","dis.st_ready":"pripravljeno – ukrepa ob koncu praznjenja, ko najnižja celica pade pod prag · najnižja celica {u}","dis.st_observe":"samo opazuje – ob koncu praznjenja bi dvignila rezervo za izpad (glej dnevnik) · najnižja celica {u}","dis.st_active":"drži baterijo: rezerva za izpad {r} (prej {v}) · najnižja celica {u} · sprosti, ko je stanje napolnjenosti 3 točke višje","dis.log":"Zavora praznjenja: {msg}","grid.title":"Nežno polnjenje iz omrežja","grid.confirm":"Aktivno: pri polnjenju iz omrežja HA zmanjša moč polnjenja iz omrežja na razsmerniku v dveh korakih, takoj ko najvišja celica proti koncu naraste. Polnjenje zato traja nekoliko dlje; ali to pomaga celicam, še ni dokazano. Vklopim?","grid.st_off":"izklopljeno – pri polnjenju iz omrežja ostane nastavljena moč do konca","grid.st_ready":"pripravljeno – ukrepa pri polnjenju iz omrežja, ko najvišja celica proti koncu narašča · najvišja celica {cell} {u}","grid.st_ready_observe":"samo opazuje – proti koncu polnjenja iz omrežja bi zmanjšalo moč (glej dnevnik) · najvišja celica {cell} {u}","grid.st_active":"zmanjšuje polnjenje iz omrežja na {p} (korak {s}) · najvišja celica {cell} {u}","grid.st_observe":"bi zdaj zmanjšalo na {p} (korak {s}, samo opazuje) · najvišja celica {cell} {u}","grid.log":"Nežno polnjenje iz omrežja: {msg}","res.title":"Sledilna rezerva","res.confirm":"Aktivno: pod začetno vrednostjo se baterija ne prazni več. Če pada zaradi lastne porabe BMS, HA korak za korakom znižuje rezervo razsmernika (do spodnje meje), da ne polni iz omrežja. Najprej preveri z »Opazuj« in s preizkusom na lastni napravi. Vklopim?","res.start":"Začetna vrednost","res.floor":"Spodnja meja","res.st_off":"izklopljeno – razsmernik drži nastavljeno rezervo","res.st_ready":"pripravljeno · baterija {soc} · drži od {start}","res.st_ready_observe":"samo opazuje · baterija {soc} · bi držala od {start} (glej dnevnik)","res.st_hold":"drži pri {r} (začetek {start}) · od {since}","res.st_hold_observe":"bi držala pri {r} (začetek {start}, samo opazuje) · od {since}","res.eta":{"one":" · še ~{n} dan do {floor}","two":" · še ~{n} dneva do {floor}","few":" · še ~{n} dni do {floor}","other":" · še ~{n} dni do {floor}"},"res.at_floor":" · spodnja meja {floor} dosežena – pod njo razsmernik polni iz omrežja","res.st_pause":"zaustavljeno – {why}","res.why_hold":"Napolni in drži","res.why_brake":"zavora praznjenja drži rezervo","res.why_mode":"način baterije »{mode}«","res.no_entity":"Rezerve razsmernika ni mogoče najti – navedi jo v kartici pod reserve_follow: → reserve:","auto.title":"Avtomatike","auto.close":"Zapri","chip.on":"vklop","chip.off":"izklop","rev.title":"Preverjanje","rev.sub":{"one":"zadnji dan · iz dnevnika","two":"zadnja {n} dneva · iz dnevnika","few":"zadnji {n} dnevi · iz dnevnika","other":"zadnjih {n} dni · iz dnevnika"},"rev.did":{"one":"dni s posegom: {n}","two":"dni s posegom: {n}","few":"dni s posegom: {n}","other":"dni s posegom: {n}"},"rev.would":{"one":"dni, ko bi posegla: {n} (samo opazovanje)","two":"dni, ko bi posegla: {n} (samo opazovanje)","few":"dni, ko bi posegla: {n} (samo opazovanje)","other":"dni, ko bi posegla: {n} (samo opazovanje)"},"rev.warn":{"one":"dni z opozorilom: {n}","two":"dni z opozorilom: {n}","few":"dni z opozorilom: {n}","other":"dni z opozorilom: {n}"},"rev.none":"brez posega","rev.since":"od {date}","rev.last":"nazadnje {when}:","rev.loading":"berem dnevnik …","rev.error":"dnevnika ni mogoče prebrati","rev.chip":{"one":"{n} dan","two":"{n} dneva","few":"{n} dnevi","other":"{n} dni"},"zp.title":"Urnik","zp.confirm":"Aktivno: ob nastavljenih urah HA sam zažene »Napolni in zadrži« in, če je tako nastavljeno, polni iz omrežja. Splača se le, če je elektrika takrat precej cenejša. Vklopim?","zp.st_off":"izklopljeno","zp.st_none":"vklopljena ni še nobena ura","zp.st_next":"začne {day} ob {from}, napolni na {target} in drži do {to}","zp.st_next_hold":"začne {day} ob {from} in drži do {to} brez polnjenja","zp.st_run":"teče do {to}","zp.st_skip":"izpuščeno do {to}: {why}","zp.st_soon":"kmalu začne …","zp.st_wait":"čaka – ali avtomatizacija »Urnik« teče in je rezerva za izpad berljiva?","zp.st_observe":" · samo opazuje, ničesar ne preklaplja","zp.why_halten":"»Napolni in zadrži« že teče","zp.why_modus":"način baterije ni »Samodejno«","zp.why_voll":"na vrsti je polno polnjenje","zp.why_leer":"SOC pod 10 %","zp.why_kurz":"ostane manj kot 15 minut","zp.leg_charge":"napolni, nato drži","zp.leg_hold":"samo drži","zp.daily":"vsak dan","zp.row_charge":"Napolni na {target}, nato drži","zp.row_hold":"Samo drži, brez polnjenja iz omrežja","zp.add":"Dodaj uro","zp.from":"Začetek","zp.to":"Konec","zp.days":"Dnevi v tednu","zp.charge":"Napolni in drži","zp.hold":"Samo drži","zp.save":"Shrani","zp.del":"Izbriši","zp.err_short":"Med začetkom in koncem mora biti vsaj 30 minut.","zp.err_days":"Izberi vsaj en dan v tednu.","zp.err_overlap":"Prekriva se z {slot}.","zp.hint_now":"Ta čas ravno teče: začne takoj po shranjevanju.","zp.hint_run":"Ravno teče: cilj in konec veljata od naslednjič, drug začetek konča »Napolni in zadrži«.","eig.title":"Lastna poraba","eig.auto":"Samodejno","eig.manual":"Lastni cilj","eig.target":"Oddaja","eig.set":"Preklopi","eig.confirm":"Razsmernik potem na števcu stalno drži izbrano oddajo namesto 0 W, ponoči tudi iz baterije. Koristno na primer, če regulira še drug hranilnik. Preklopim?","eig.st_auto":"razsmernik regulira na 0 W na omrežnem števcu","eig.st_manual":"razsmernik drži {p} oddaje na omrežnem števcu","eig.st_draw":"Pozor: cilj je {p} odjema iz omrežja – baterija se lahko brez konca polni iz omrežja","eig.st_wait":"preklapljanje …","peaks.title":"Konice odjema","peaks.confirm":"Aktivno: HA omejuje polnjenje iz omrežja in reže konice, glede na to, kaj je spodaj vklopljeno. Pri rezanju konic razsmernik stalno jemlje nekaj toka iz omrežja. Če HA medtem odpove, polni naprej, v najslabšem primeru do polne baterije. Vklopim?","peaks.now":"{month}: najvišja četrt ure {kw} ({when})","peaks.none":"šteje od naslednje polne četrt ure","peaks.hint":"Najvišja četrt ure v vsakem mesecu v kW. Črtkano: tvoja meja {p}.","peaks.la":"Omeji polnjenje iz omrežja","peaks.la_sub":"Hiša in baterija skupaj največ {p}","peaks.ka":"Reži konice","peaks.ka_sub":"Preden se baterija izprazni, iz omrežja enakomerno prihaja malo toka","peaks.max":"Meja","peaks.below":"pod","peaks.st_draw":"jemlje {p} iz omrežja","feed_in.title":"Oddaja v omrežje","feed_in.confirm":"Aktivno: v izbranih mesecih baterija ob nastavljeni uri oddaja v omrežje. Če HA medtem odpove, se prazni naprej do rezerve za izpad. Vklopim?","feed_in.until":"Do napolnjenosti","feed_in.months":"Meseci","feed_in.hint":"Samo v izbranih mesecih. Z napovedjo sonca v avtomatizaciji le, če je naslednji dan dovolj sonca.","feed_in.st_none":"izbran ni noben mesec","feed_in.st_done":"končano, baterija je dosegla {soc}","feed_in.st_run":"oddaja {p}, dokler baterija nima {soc}, najpozneje do {to}","feed_in.st_wait":"čaka na avtomatizacijo ali na dovolj sonca","feed_in.st_next":"začne {day} ob {from}: {p} v omrežje, dokler baterija nima {soc}","feed_in.st_month":"spet od: {month}","eig.st_by":"trenutno krmili »{name}«","peaks.st_hand":"premor, ker je bila lastna poraba spremenjena ročno. Za nadaljevanje znova vklopi stopnjo","pg.load":"Polnjenje","pg.reserve":"Rezerva","pg.cells":"Zaščita celic","pg.grid":"Omrežje","pg.back":"Vse funkcije","pg.more":"Več vrednosti je v avtomatizaciji","pg.less":"{name} manj","pg.plus":"{name} več","pg.days":"Najdlje na","pg.day_n":{"one":"{n} dan","two":"{n} dneva","few":"{n} dni","other":"{n} dni"},"pg.grid_charge":"Napolni iz omrežja","pg.wait":"čaka: teče {name}","d.charge":"Takoj polni do cilja. Moč in najdaljši čas veljata tudi za Napolni in zadrži ter za urnik.","d.hold":"Napolni do cilja in zadrži baterijo do izbranega časa. Ob izpadu elektrike jo razsmernik sprosti.","d.zp":"Zažene Napolni in zadrži ob stalnih urah.","d.full":"Če baterija dolgo ni bila polna, se ponoči napolni iz omrežja na 100 %. Nato je stanje napolnjenosti spet pravilno.","d.res":"Pozimi zadrži rezervo, ne da bi razsmernik dopolnjeval iz omrežja.","d.brk":"Upočasni sončno polnjenje, ko je katera celica preveč polna.","d.gr":"Proti koncu polni iz omrežja počasneje, da nobena celica ni preveč polna.","d.dis":"Zadrži baterijo, ko najšibkejša celica pade prenizko.","d.cal":"Ponoči počasi prazni, da lahko baterija popravi svoje stanje napolnjenosti.","d.eig":"Običajno razsmernik drži priključek na omrežje na 0 W. Tukaj lahko nastavite svojo vrednost.","d.peaks":"Drži visok odjem iz omrežja nizko: med polnjenjem iz omrežja in preden je baterija prazna.","d.feed_in":"Zvečer oddaja energijo iz baterije v omrežje.","rel.over":"Ima prednost pred","rel.yield":"Se umakne za","rel.uses":"Potrebuje","rel.used":"Uporablja ga","rel.slow":"Zavira","rel.slowed":"Zavira ga","now.ext":"Baterijo upravlja zunanji vir","now.backup":"Izpad elektrike: baterija napaja hišo","now.charge":"Baterija se polni iz omrežja do {target}","now.discharge":"Baterija se prazni do {target}","now.hold":"Baterija zadrži {r} do {until}","now.hold_sub":"Do takrat se ne prazni naprej.","now.feed":"Baterija oddaja {p} v omrežje","now.draw":"Razsmernik jemlje {p} iz omrežja","now.brake":"Polnjenje je upočasnjeno","now.cal":"Baterija se namenoma prazni počasi","now.stop":"Baterija se ne prazni naprej","now.low_sub":"Je na rezervi {r}.","now.chg":"Baterija se polni z {p}","now.dis":"Baterija se prazni z {p}","now.idle":"Baterija miruje","now.auto":"Razsmernik regulira sam","now.by":"Upravlja „{name}“.","own.charge":"Polnjenje največ","own.discharge":"Praznjenje največ","own.floor":"Rezerva za izpad","own.grid":"Moč polnjenja iz omrežja","own.meter":"Cilj na števcu","own.in":"{p} oddaje","own.out":"{p} odjema","hint.peaks":"vklopljeno, vendar sta „Omeji polnjenje iz omrežja“ in „Reži konice“ oba izklopljena","hint.eig":"čaka: pri Lastni porabi je nastavljena lastna ciljna vrednost","hint.feed":"se konča že pri {start}, toliko zadrži „{name}“","hint.cal":"nikoli ne pride na vrsto: „{name}“ zadrži baterijo že od {start}","hint.dur":"Do {target} traja približno {h} h, nastavljenih pa je največ {d} h. Baterija se potem ne napolni do cilja.","fine.title":"Fine nastavitve","fine.load":"Branje avtomatizacije …","fine.none":"Ni ustrezne avtomatizacije. Fine nastavitve potrebujejo blueprinte od paketa 1.23.0.","fine.noforecast":"V avtomatizaciji ni vnesene napovedi FE – brez nje ni najmanjše napovedi.","fine.helper":"Manjka pomočnik {id} (besedilo, največ 120 znakov). Z njim lahko vrednosti spreminjate tukaj.","fine.long":"Pomočnik {id} je prekratek: potrebnih je {n} znakov, dovoljenih {max}. V HA nastavite največjo dolžino na 120.","fine.foot":"Veljajo vrednosti avtomatizacije.","fine.changed":{"one":"{n} vrednost se razlikuje od avtomatizacije.","two":"{n} vrednosti se razlikujeta od avtomatizacije.","few":"{n} vrednosti se razlikujejo od avtomatizacije.","other":"{n} vrednosti se razlikuje od avtomatizacije."},"fine.reset":"Uporabi vrednosti avtomatizacije","fine.off":"izkl.","fine.never":"nikoli","fine.hold.n":"Najprej napolni iz omrežja do cilja","fine.hold.n_sub":"Izkl.: samo zadrži, kar je že v bateriji","fine.hold.t":"Zadrži največ","fine.full.u":"Čas preverjanja","fine.full.p":"Moč polnjenja","fine.full.w":"Končna moč od najvišje celice","fine.full.q":"Končna moč","fine.full.v":"Prekinitev od najvišje celice","fine.full.v_hint":"Ne pod 3,65 V: šele ko celica doseže približno 3,65 V, BMS javi „polno“ in nastavi stanje napolnjenosti na 100 %.","fine.full.h":"Maks. trajanje","fine.full.n":"Nov poskus najprej po","fine.res.a":"Znižaj od … pod rezervo","fine.res.m":"Čas potrditve","fine.gr.u":"Stopnja 1 od najvišje celice","fine.gr.p":"Stopnja 1 – moč","fine.gr.v":"Stopnja 2 od najvišje celice","fine.gr.q":"Stopnja 2 – moč","fine.gr.m":"Opozori, če do maks. trajanja ostane manj kot","fine.dis.u":"Zaviraj pod (najnižja celica)","fine.dis.s":"Samo pod tem stanjem napolnjenosti","fine.dis.l":"Enkrat povsem izprazni vsakih","fine.cal.a":"Časovno okno od","fine.cal.e":"do","fine.cal.s":"Samo pod tem stanjem napolnjenosti","fine.cal.i":"Tok na stolp","fine.cal.i_hint":"Pod približno 1,9 A BMS prepozna „mirovanje“ – pustite nekaj rezerve.","fine.cal.f":"Prehod končan pod (najnižja celica)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Premor po celotnem prehodu","fine.feed_in.v":"Najmanjša napoved za jutri","d.rev":"Kaj so avtomatike storile v zadnjih dneh ali bi storile pri „Aktivno“. Tapni vrstico, da odpreš funkcijo.","chk.off_w":"izklopljeno","chk.off":"Nastavljeno na „Izklopljeno“, nič se ne beleži. Pri „Opazuj“ vidiš, kaj bi se zgodilo, brez posega.","chk.bad_w":"preveri","chk.bad":{"one":"{n} dan z opozorilom. Sporočila spodaj kažejo, kaj ni uspelo.","two":"{n} dneva z opozorilom. Sporočila spodaj kažejo, kaj ni uspelo.","few":"{n} dnevi z opozorilom. Sporočila spodaj kažejo, kaj ni uspelo.","other":"{n} dni z opozorilom. Sporočila spodaj kažejo, kaj ni uspelo."},"chk.acts_w":"posega","chk.acts":{"one":"{n} dan s posegom. Pike na krivulji kažejo, kdaj.","two":"{n} dneva s posegom. Pike na krivulji kažejo, kdaj.","few":"{n} dnevi s posegom. Pike na krivulji kažejo, kdaj.","other":"{n} dni s posegom. Pike na krivulji kažejo, kdaj."},"chk.ready_w":"pripravljeno","chk.ready":"Aktivno. V tem obdobju poseg ni bil potreben.","chk.decide_w":"odloči se","chk.decide":{"one":"{n} dan, ko bi posegla. Krivulja kaže, kdaj. Odločiš ti: „Aktivno“ ali „Izklopljeno“.","two":"{n} dneva, ko bi posegla. Krivulja kaže, kdaj. Odločiš ti: „Aktivno“ ali „Izklopljeno“.","few":"{n} dnevi, ko bi posegla. Krivulja kaže, kdaj. Odločiš ti: „Aktivno“ ali „Izklopljeno“.","other":"{n} dni, ko bi posegla. Krivulja kaže, kdaj. Odločiš ti: „Aktivno“ ali „Izklopljeno“."},"chk.collect_w":"še zbira","chk.collect":{"one":"{n} dan, ko bi posegla, a opazuje šele od {since}. Še nekaj dni bo pokazalo, ali se to dogaja pogosteje.","two":"{n} dneva, ko bi posegla, a opazuje šele od {since}. Še nekaj dni bo pokazalo, ali se to dogaja pogosteje.","few":"{n} dnevi, ko bi posegla, a opazuje šele od {since}. Še nekaj dni bo pokazalo, ali se to dogaja pogosteje.","other":"{n} dni, ko bi posegla, a opazuje šele od {since}. Še nekaj dni bo pokazalo, ali se to dogaja pogosteje."},"chk.wait_w":"čaka","chk.wait":"Opazuje. Ustreznega primera še ni bilo.","chk.c_e":"opozorilo","chk.c_g":"poseg","chk.c_w":"bi posegla","chk.c_o":"izklopljeno","chk.c_n":"ni podatkov","chk.c_none":"nič","chk.k_w":"bi posegla (Opazuj)","chk.k_g":"poseg","chk.k_e":"opozorilo","chk.k_o":"izklopljeno","chk.sum_on":{"one":"{n} aktivna","two":"{n} aktivni","few":"{n} aktivne","other":"{n} aktivnih"},"chk.sum_obs":{"one":"{n} opazuje","two":"{n} opazujeta","few":"{n} opazujejo","other":"{n} opazuje"},"chk.sum_off":{"one":"{n} izkl.","two":"{n} izkl.","few":"{n} izkl.","other":"{n} izkl."},"chk.sum_dec":{"one":"{n} za odločitev","two":"{n} za odločitev","few":"{n} za odločitev","other":"{n} za odločitev"},"chk.sum_bad":{"one":"{n} za preverjanje","two":"{n} za preverjanje","few":"{n} za preverjanje","other":"{n} za preverjanje"},"chk.graph":"Stanje napolnjenosti in rezerva v zadnjih 7 dneh z vnosi avtomatike","chk.loading":"Nalaganje zgodovine …","chk.nohist":"Zgodovine stanja napolnjenosti ni mogoče najti.","chk.l_soc":"Stanje napolnjenosti","chk.l_res":"Rezerva za izpad","chk.l_would":"Rezerva pri „Aktivno“","own.mode":"Način upravljanja","own.free":"Razsmernik sam","own.base":"Osnovna vrednost","own.hand":"ročno","own.idle":"ne polni iz omrežja","own.ext":"od zunaj, ne ta kartica","own.ext_v":"spremenjeno","own.lock":"Zapora polnjenja","own.lock_v":"Polnjenje zaklenjeno","own.backup_v":"Rezervno napajanje","fp.title":"Časovnica","fp.view":"Poglej","fp.plan":"Načrtuj „Napolni in zadrži“","fp.handle":"Cilj in zadrži do","fp.go":"Zaženi načrt","fp.no":"Zavrzi","fp.note":"Cilj, moč, maks. trajanje in „Zadrži do“ se prevzamejo kot z drsniki. Nič se ne zažene pred potrditvijo.","fp.until":"do {t}","fp.hint_drag":"Povleci točko ali tapni graf: višje = napolni več, bolj desno = zadrži dlje.","fp.busy":"Teče {name}. Načrtovanje bo spet mogoče, ko ne bo polnjenja ali zadrževanja.","fp.nofc":"Brez profila porabe in napovedi sonca graf kaže le zgodovino.","fp.kwh":"iz omrežja","fp.dur":"Trajanje","fp.reach":"Cilj dosežen","fp.maxdur":"Maks. trajanje","fp.cost":"Strošek (trenutna cena)","fp.after":"nato zadošča do","fp.v_dur":"{h} pri {p}","fp.v_reach":"ob {t}","fp.v_stop":"ne povsem, polnjenje se konča ob {t}","fp.v_cost":"pribl. {c}","fp.v_nocharge":"nič, zadrži {r}","fp.v_far":"{t} in dlje","fp.v_sun":"sonca ({t})","fp.dur_short":"Pri {p} traja polnjenje do {target} približno {h} h, maks. trajanje pa je le {d} h. Baterija nato zadrži doseženo raven.","fp.soon":"Kmalu","fp.n_hold":"Napolni in zadrži se konča, rezerva se vrne","fp.n_charge":"Polnjenje iz omrežja se konča najpozneje","fp.n_zp":"Urnik zažene Napolni in zadrži","fp.n_full":"Polno polnjenje na vrsti (polni naslednjo noč)","fp.n_full_rem":"Polno polnjenje na vrsti (samo opomnik)","fp.n_sun":"Sonce spet pokrije porabo","fp.n_res":"Baterija doseže rezervo","fp.est":"napoved","fp.aria":"Stanje napolnjenosti v zadnjih 12 in naslednjih 24 urah","fp.res":"Rezerva {r}","fp.now":"zdaj","fp.l_soc":"Stanje napolnjenosti","fp.l_fc":"Napoved","fp.l_plan":"tvoj načrt","fp.l_run":"ravno teče","fp.l_res":"Rezerva","fp.l_pv":"Sonce (napoved)","fp.setting":"Prevzemanje vrednosti časovnice …","fp.not_set":"Vrednosti časovnice niso prispele. Preveri cilj, moč, maks. trajanje in „Zadrži do“.","btn.close":"Zapri","full.skip":"Izpusti to noč","full.unskip":"Vseeno ne izpusti","full.skip_until":"izpuščeno do {t}","full.skip_hint":"Naslednji čas preverjanja odpade, nato kot nastavljeno.","full.st_due_skip":"nazadnje polna {ago} ({date}) · na vrsti – izpuščeno do {t}","fp.n_full_skip":"Polno polnjenje ni več izpuščeno","full.skip_after":"Nato spet kot nastavljeno.","winter.title":"Zimska zaščita","winter.confirm":"Aktivno: če je baterija skoraj prazna in najnižja celica več ur ostane pod pragom, HA zažene „Napolni in zadrži“: napolni iz omrežja do cilja in nekaj časa zadrži. Ali to pomaga šibki celici, ni dokazano. Vklopim?","winter.st_ready":"pripravljena · najnižja celica {cell} · napolni na {target}, ko je {h} h pod {u} in ima baterija največ {soc}","winter.st_count":"najnižja celica pod {u} od {since} · napolni na {target} ob {at}","winter.st_would":"najnižja celica pod {u} od {since} · ob {at} bi napolnila na {target}","winter.st_run":"zagnala je Napolni in zadrži · zadrži {target} do {to}","winter.st_skip":"izpušča: {why}","winter.why_backup":"zaznan izpad elektrike","winter.why_cal":"pomoč pri kalibraciji posega","d.winter":"Na kratko dopolni iz omrežja, ko je najšibkejša celica pri skoraj prazni bateriji dolgo nizko.","fine.winter.u":"Najnižja celica pod","fine.winter.s":"Samo do stanja napolnjenosti","fine.winter.h":"Nizko vsaj","fine.winter.z":"Napolni na","fine.winter.d":"Nato zadrži"},
  "hr":{"title":"Upravljanje baterijom","aria.mode":"Način","btn.start":"Pokreni","btn.cancel":"Odustani","btn.stop":"Završi sada","btn.reset":"Resetiraj","brake.title":"Kočnica punjenja","brake.confirm":"Aktivno: čim neka ćelija tijekom punjenja dosegne početnu vrijednost, HA ograničava snagu punjenja iz sunčane elektrane na izmjenjivaču (u koracima od 20 %, nikad ispod minimalne snage) i ponovno je otpušta ispod vrijednosti otpuštanja. Uključiti?","brake.activate":"Aktiviraj","brake.log":"Posljednji zahvati","readonly":"Upravljanje samo za administratore","miss.helpers":"Nedostaju pomoćnici: {ids}. Bez paketa pomoćnika (akku_steuerung_helfer_en.yaml) i automatizacije iz blueprinta fronius_akku_steuerung_en.yaml ova kartica ničime ne upravlja.","miss.link":"Upute: instalacija","mode.Automatik":"Automatski","mode.Laden aus Netz":"Puni iz mreže","mode.Entladen":"Prazni","stage.Aus":"Isključeno","stage.Nur beobachten":"Promatraj","stage.Aktiv":"Aktivno","sl.power":"Snaga","sl.target":"Ciljni SOC","sl.duration":"Maks. trajanje","sl.start":"Početak od","sl.release":"Otpuštanje ispod","sl.min":"Min. snaga","ctip.nominal":"{c} C u odnosu na nazivni kapacitet {cap} kWh","ctip.soh":" · {c} C u odnosu na preostali kapacitet {cap} kWh (SoH {soh} %)","bst.off":"isključena – izmjenjivač puni bez ograničenja od strane HA","bst.active":"koči na {p} · najviša ćelija {cell} {u} (otpušta ispod {rel})","bst.observe":"sada bi kočila na {p} (samo promatranje) · najviša ćelija {cell} {u}","bst.ready":"spremna · najviša ćelija {cell} {u} · djeluje od {start}","bst.ready_observe":"spremna · najviša ćelija {cell} {u} · djeluje od {start} (samo promatranje)","bst.still_limited":" · izmjenjivač još ograničen","blog.none":"još nema zahvata – pojavit će se čim neka ćelija tijekom punjenja dosegne početnu vrijednost","conf.reset":"Izmjenjivačem se trenutačno upravlja izvana. Vratiti brzine punjenja i pražnjenja na 100 % i upravljanje na „Automatski”?","conf.charge":"Punjenje iz mreže sa zatraženom snagom {p} do {target}","conf.discharge":"Pražnjenje baterije sa zatraženom snagom {p} do {target}","conf.to_target":"cilja","conf.until_end":", najdulje {h} h ({end}).","conf.end":".","conf.discharge_note":" Što kuća ne potroši, ide u mrežu.","warn.charge":"Cilj ({target} %) nije iznad trenutačnog stanja napunjenosti ({soc} %).","warn.discharge":"Cilj ({target} %) nije ispod trenutačnog stanja napunjenosti ({soc} %).","inv.auto":"Izmjenjivač: automatski","inv.auto_rates":"Izmjenjivač: automatski, ali brzine {in} % / {out} %","inv.tap_auto":" · dodirnite „Automatski” za resetiranje","inv.force_charge":"Izmjenjivač: prisilno punjenje do {p}","inv.force_discharge":"Izmjenjivač: prisilno pražnjenje do {p}","inv.external":" (pokrenuto izvana)","inv.brake":"Izmjenjivač: kočnica punjenja aktivna (punjenje do {p})","inv.limit":"Izmjenjivač: ograničenje aktivno (punjenje {in} %, pražnjenje {out} %)","flow.charge":"puni {p}","flow.discharge":"prazni {p}","flow.idle":"miruje","act.ends_at":"Završava kad dosegne {target}","act.ends_down":"Završava kad padne na {target}","act.target":"cilj","act.or_latest":" ili najkasnije u {time}","act.end":".","cal.title":"Pomoć pri kalibraciji","cal.confirm":"Aktivno: noću u vremenskom prozoru automatizacije i pri niskom stanju napunjenosti HA ograničava pražnjenje na nekoliko stotina vata kako bi BMS mogao ponovno kalibrirati stanje napunjenosti (SOC calibration fine). Ono što kuća treba više tada dolazi iz mreže. Uključiti?","cal.st_off":"isključena","cal.st_ready":"spremna – djeluje noću pri niskom stanju napunjenosti","cal.st_observe":"samo promatra – djelovala bi noću pri niskom stanju napunjenosti (vidi dnevnik)","cal.st_active":"ograničava pražnjenje na {p} · najniža ćelija {u}","cal.last":" · zadnji potpuni prolaz {when}","cal.never":" · još nema potpunog prolaza","cal.bms":" · zadnja kalibracija prema BMS-u {when} ({soc})","cal.log":"Pomoć pri kalibraciji: {msg}","inv.cal":"Izmjenjivač: pomoć pri kalibraciji aktivna (pražnjenje do {p})","eta.full":" · puna ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · traje do ~{time}","eta.sun":" · traje do sunca (~{time}, ostaje {soc} %)","hold.title":"Napuni i zadrži","hold.start":"Pokreni …","hold.stop":"Završi","hold.until":"Zadrži do","hold.plus":"+{h} h","hold.st_off":"isključeno · rezerva za nestanak struje {r}","hold.st_charge":"puni na {target} · zatim zadržava do {until}","hold.st_hold":"zadržava {r} do {until} · pri nestanku struje izmjenjivač otpušta bateriju","hold.st_start":"pokretanje …","hold.st_backup":"Rezervno napajanje aktivno – izmjenjivač je otpustio bateriju","hold.st_restore":"isključeno · rezerva je još na {r}, vraća se na {b}","hold.no_reserve":"Rezerva za nestanak struje nije pronađena (potreban je fronius_modbus s web pristupom)","hold.conf_charge":"Puniti iz mreže sa zatraženom snagom {p} do {target}, zatim zadržati do {until}.","hold.conf_hold":"Zadržati bateriju na {target} do {until}.","hold.conf_note":" Do tada se baterija ne prazni ispod te razine, kuća uzima struju iz mreže. Pri nestanku struje izmjenjivač sam otpušta bateriju.","hold.warn_until":"„Zadrži do” mora biti u budućnosti.","hold.chip":"Zadržava","hold.then":" · zatim zadržati do {until}","hold.st_noraise":"uključeno, ali rezerva je samo na {r} – baterija se ne zadržava (vidi obavijest, novi pokušaj svakih 15 min)","hold.block_on":"punjenje blokirano (dodavanje modula)","hold.block_wait":"blokada punjenja slijedi (dodavanje modula)","hold.st_hold_block":"zadržava {r} do {until} · punjenje blokirano (dodavanje modula) · pri nestanku struje izmjenjivač otpušta samo pražnjenje","stage.Nur erinnern":"Podsjeti","full.title":"Puno punjenje","full.confirm":"Aktivno: ako baterija {n} dana nije bila puna, Home Assistant je noću puni iz mreže na 100 % – do {kwh} kWh iz mreže po punjenju, malom snagom i završnom snagom od visokog napona ćelije (postavke u automatizaciji „čuvar punog punjenja”).","full.st_run":"puni iz mreže na 100 % (čuvar punog punjenja)","full.st_unknown":"zadnji put puna: još nepoznato – broji od sada","full.st_ok":"zadnji put puna {ago} ({date}) · na redu od {due}","full.st_due_on":"zadnji put puna {ago} ({date}) · na redu – noćas puni iz mreže na 100 %","full.st_due_obs":"zadnji put puna {ago} ({date}) · na redu – jednom napunite na 100 %","full.st_due_off":"zadnji put puna {ago} ({date})","full.today":"danas","full.ago":{"one":"prije {n} dan","few":"prije {n} dana","other":"prije {n} dana"},"dis.title":"Kočnica pražnjenja","dis.confirm":"Aktivno: padne li najniža ćelija na kraju pražnjenja ispod praga (zadano 3,00 V), HA podiže rezervu za nestanak struje na trenutno stanje napunjenosti – baterija se više ne prazni, a kuća ostatak uzima iz mreže. Otpuštanje čim je stanje napunjenosti ponovno 3 boda više, kod nestanka struje odmah. Svakih 14 dana smije se jednom isprazniti do kraja kako bi BMS mogao kalibrirati. Uključiti?","dis.st_off":"isključeno","dis.st_ready":"spremno – djeluje na kraju pražnjenja kad najniža ćelija padne ispod praga · najniža ćelija {u}","dis.st_observe":"samo promatra – na kraju pražnjenja podigla bi rezervu za nestanak struje (vidi dnevnik) · najniža ćelija {u}","dis.st_active":"drži bateriju: rezerva za nestanak struje {r} (prije {v}) · najniža ćelija {u} · otpušta čim je stanje napunjenosti 3 boda više","dis.log":"Kočnica pražnjenja: {msg}","grid.title":"Blago punjenje iz mreže","grid.confirm":"Aktivno: pri punjenju iz mreže HA smanjuje snagu punjenja iz mreže na izmjenjivaču u dva koraka čim najviša ćelija pred kraj raste. Punjenje zato traje nešto dulje; još nije dokazano da to pomaže ćelijama. Uključiti?","grid.st_off":"isključeno – pri punjenju iz mreže postavljena snaga ostaje do kraja","grid.st_ready":"spremno – djeluje pri punjenju iz mreže kad najviša ćelija pred kraj raste · najviša ćelija {cell} {u}","grid.st_ready_observe":"samo promatra – pred kraj punjenja iz mreže smanjilo bi snagu (vidi dnevnik) · najviša ćelija {cell} {u}","grid.st_active":"smanjuje punjenje iz mreže na {p} (korak {s}) · najviša ćelija {cell} {u}","grid.st_observe":"sada bi smanjilo na {p} (korak {s}, samo promatra) · najviša ćelija {cell} {u}","grid.log":"Blago punjenje iz mreže: {msg}","res.title":"Prateća rezerva","res.confirm":"Aktivno: ispod početne vrijednosti baterija se više ne prazni. Ako pada zbog vlastite potrošnje BMS-a, HA korak po korak spušta rezervu izmjenjivača (do donje granice) da ne puni iz mreže. Najprije provjeri s „Promatraj” i testom na vlastitom sustavu. Uključiti?","res.start":"Početna vrijednost","res.floor":"Donja granica","res.st_off":"isključeno – izmjenjivač drži postavljenu rezervu","res.st_ready":"spremno · baterija {soc} · drži od {start}","res.st_ready_observe":"samo promatra · baterija {soc} · držala bi od {start} (vidi dnevnik)","res.st_hold":"drži na {r} (početak {start}) · od {since}","res.st_hold_observe":"držala bi na {r} (početak {start}, samo promatra) · od {since}","res.eta":{"one":" · još ~{n} dan do {floor}","few":" · još ~{n} dana do {floor}","other":" · još ~{n} dana do {floor}"},"res.at_floor":" · donja granica {floor} dosegnuta – ispod nje izmjenjivač puni iz mreže","res.st_pause":"pauzirano – {why}","res.why_hold":"Napuni i drži","res.why_brake":"kočnica pražnjenja drži rezervu","res.why_mode":"način baterije „{mode}”","res.no_entity":"Rezerva izmjenjivača nije pronađena – navedi je u kartici pod reserve_follow: → reserve:","auto.title":"Automatike","auto.close":"Zatvori","chip.on":"uklj.","chip.off":"isklj.","rev.title":"Provjera","rev.sub":{"one":"zadnji dan · iz dnevnika","few":"zadnja {n} dana · iz dnevnika","other":"zadnjih {n} dana · iz dnevnika"},"rev.did":{"one":"dani s intervencijom: {n}","few":"dani s intervencijom: {n}","other":"dani s intervencijom: {n}"},"rev.would":{"one":"dani kad bi intervenirala: {n} (samo promatranje)","few":"dani kad bi intervenirala: {n} (samo promatranje)","other":"dani kad bi intervenirala: {n} (samo promatranje)"},"rev.warn":{"one":"dani s upozorenjem: {n}","few":"dani s upozorenjem: {n}","other":"dani s upozorenjem: {n}"},"rev.none":"bez intervencije","rev.since":"od {date}","rev.last":"zadnji put {when}:","rev.loading":"čitam dnevnik …","rev.error":"dnevnik nije čitljiv","rev.chip":{"one":"{n} dan","few":"{n} dana","other":"{n} dana"},"zp.title":"Raspored","zp.confirm":"Aktivno: u postavljeno vrijeme HA sam pokreće „Napuni i zadrži” i, ako je tako postavljeno, puni iz mreže. Isplati se samo ako je struja tada znatno jeftinija. Uključiti?","zp.st_off":"isključeno","zp.st_none":"nijedno vrijeme nije uključeno","zp.st_next":"počinje {day} u {from}, puni do {target} i zadržava do {to}","zp.st_next_hold":"počinje {day} u {from} i zadržava do {to} bez punjenja","zp.st_run":"traje do {to}","zp.st_skip":"preskače do {to}: {why}","zp.st_soon":"uskoro počinje …","zp.st_wait":"čeka – radi li automatizacija „Raspored” i može li se očitati rezerva za nestanak struje?","zp.st_observe":" · samo promatra, ništa ne prebacuje","zp.why_halten":"„Napuni i zadrži” već radi","zp.why_modus":"način baterije nije „Automatski”","zp.why_voll":"na redu je puno punjenje","zp.why_leer":"SOC ispod 10 %","zp.why_kurz":"preostalo je manje od 15 minuta","zp.leg_charge":"puni, zatim zadržava","zp.leg_hold":"samo zadržava","zp.daily":"svaki dan","zp.row_charge":"Napuni do {target}, zatim zadrži","zp.row_hold":"Samo zadrži, bez punjenja iz mreže","zp.add":"Dodaj vrijeme","zp.from":"Početak","zp.to":"Kraj","zp.days":"Dani u tjednu","zp.charge":"Napuni i zadrži","zp.hold":"Samo zadrži","zp.save":"Spremi","zp.del":"Izbriši","zp.err_short":"Između početka i kraja mora biti najmanje 30 minuta.","zp.err_days":"Odaberi barem jedan dan u tjednu.","zp.err_overlap":"Preklapa se s {slot}.","zp.hint_now":"Ovo vrijeme upravo traje: počinje odmah nakon spremanja.","zp.hint_run":"Upravo traje: cilj i kraj vrijede od sljedećeg puta, drugi početak završava „Napuni i zadrži”.","eig.title":"Vlastita potrošnja","eig.auto":"Automatski","eig.manual":"Vlastiti cilj","eig.target":"Predaja u mrežu","eig.set":"Promijeni","eig.confirm":"Izmjenjivač tada na brojilu stalno drži odabranu predaju umjesto 0 W, noću i iz baterije. Korisno na primjer ako regulira i drugi spremnik. Promijeniti?","eig.st_auto":"izmjenjivač regulira na 0 W na mrežnom brojilu","eig.st_manual":"izmjenjivač drži {p} predaje na mrežnom brojilu","eig.st_draw":"Pozor: cilj je {p} preuzimanja iz mreže – baterija se može bez kraja puniti iz mreže","eig.st_wait":"mijenja se …","peaks.title":"Vršna opterećenja","peaks.confirm":"Aktivno: HA ograničava punjenje iz mreže i reže vršna opterećenja, ovisno o tome što je dolje uključeno. Pri rezanju vršnih opterećenja izmjenjivač stalno uzima malo struje iz mreže. Ako HA u međuvremenu zakaže, puni dalje, u najgorem slučaju dok baterija nije puna. Uključiti?","peaks.now":"{month}: najviših četvrt sata {kw} ({when})","peaks.none":"broji od sljedećih punih četvrt sata","peaks.hint":"Najviših četvrt sata svakog mjeseca u kW. Isprekidano: tvoja granica {p}.","peaks.la":"Ograniči punjenje iz mreže","peaks.la_sub":"Kuća i baterija zajedno najviše {p}","peaks.ka":"Reži vršna opterećenja","peaks.ka_sub":"Prije nego se baterija isprazni, iz mreže ravnomjerno dolazi malo struje","peaks.max":"Granica","peaks.below":"ispod","peaks.st_draw":"uzima {p} iz mreže","feed_in.title":"Predaja u mrežu","feed_in.confirm":"Aktivno: u odabranim mjesecima baterija u postavljeno vrijeme predaje u mrežu. Ako HA u međuvremenu zakaže, prazni se dalje do rezerve za nestanak struje. Uključiti?","feed_in.until":"Do napunjenosti","feed_in.months":"Mjeseci","feed_in.hint":"Samo u odabranim mjesecima. S prognozom sunca u automatizaciji samo ako je idući dan dovoljno sunca.","feed_in.st_none":"nije odabran nijedan mjesec","feed_in.st_done":"gotovo, baterija je dosegla {soc}","feed_in.st_run":"predaje {p} dok baterija nema {soc}, najkasnije do {to}","feed_in.st_wait":"čeka automatizaciju ili dovoljno sunca","feed_in.st_next":"počinje {day} u {from}: {p} u mrežu dok baterija nema {soc}","feed_in.st_month":"opet od: {month}","eig.st_by":"trenutno upravlja „{name}”","peaks.st_hand":"pauzirano jer je vlastita potrošnja promijenjena ručno. Za nastavak ponovno uključi stupanj","pg.load":"Punjenje","pg.reserve":"Rezerva","pg.cells":"Zaštita ćelija","pg.grid":"Mreža","pg.back":"Sve funkcije","pg.more":"Više vrijednosti nalazi se u automatizaciji","pg.less":"{name} manje","pg.plus":"{name} više","pg.days":"Najkasnije svakih","pg.day_n":{"one":"{n} dan","few":"{n} dana","other":"{n} dana"},"pg.grid_charge":"Napuni iz mreže","pg.wait":"čeka: radi {name}","d.charge":"Puni odmah do cilja. Snaga i najdulje trajanje vrijede i za Napuni i zadrži te za raspored.","d.hold":"Puni do cilja i zadržava bateriju do odabranog vremena. Pri nestanku struje izmjenjivač je otpušta.","d.zp":"Pokreće Napuni i zadrži u stalna vremena.","d.full":"Ako baterija dugo nije bila puna, noću se puni iz mreže na 100 %. Nakon toga stanje napunjenosti opet je točno.","d.res":"Zimi zadržava rezervu, a da izmjenjivač ne dopunjava iz mreže.","d.brk":"Usporava solarno punjenje kad je neka ćelija prepuna.","d.gr":"Pred kraj puni iz mreže sporije, da nijedna ćelija ne bude prepuna.","d.dis":"Zadržava bateriju kad najslabija ćelija padne prenisko.","d.cal":"Noću polako prazni kako bi baterija mogla ispraviti svoje stanje napunjenosti.","d.eig":"Inače izmjenjivač drži priključak na mrežu na 0 W. Ovdje možete zadati vlastitu vrijednost.","d.peaks":"Drži visoku potrošnju iz mreže niskom: pri punjenju iz mreže i prije nego što se baterija isprazni.","d.feed_in":"Navečer predaje energiju iz baterije u mrežu.","rel.over":"Ima prednost pred","rel.yield":"Ustupa mjesto","rel.uses":"Treba","rel.used":"Koristi ga","rel.slow":"Usporava","rel.slowed":"Usporava ga","now.ext":"Baterijom se upravlja izvana","now.backup":"Nestanak struje: baterija napaja kuću","now.charge":"Baterija se puni iz mreže do {target}","now.discharge":"Baterija se prazni do {target}","now.hold":"Baterija zadržava {r} do {until}","now.hold_sub":"Do tada se ne prazni dalje.","now.feed":"Baterija predaje {p} u mrežu","now.draw":"Izmjenjivač uzima {p} iz mreže","now.brake":"Punjenje je usporeno","now.cal":"Baterija se namjerno polako prazni","now.stop":"Baterija se ne prazni dalje","now.low_sub":"Nalazi se na rezervi od {r}.","now.chg":"Baterija se puni snagom {p}","now.dis":"Baterija se prazni snagom {p}","now.idle":"Baterija miruje","now.auto":"Izmjenjivač regulira sam","now.by":"Upravlja „{name}”.","own.charge":"Punjenje najviše","own.discharge":"Pražnjenje najviše","own.floor":"Rezerva za nestanak struje","own.grid":"Snaga punjenja iz mreže","own.meter":"Cilj na brojilu","own.in":"{p} predaje","own.out":"{p} potrošnje","hint.peaks":"uključeno, ali „Ograniči punjenje iz mreže” i „Reži vršna opterećenja” oba su isključena","hint.eig":"čeka: u Vlastitoj potrošnji postavljena je vlastita ciljna vrijednost","hint.feed":"završava već na {start}, toliko zadržava „{name}”","hint.cal":"nikad ne dođe na red: „{name}” zadržava bateriju već od {start}","hint.dur":"Do {target} treba otprilike {h} h, a postavljeno je najviše {d} h. Baterija se tada neće napuniti do cilja.","fine.title":"Fine postavke","fine.load":"Čita se automatizacija …","fine.none":"Nije pronađena odgovarajuća automatizacija. Fine postavke trebaju blueprinte od paketa 1.23.0.","fine.noforecast":"U automatizaciji nije upisana FN prognoza – bez nje nema minimalne prognoze.","fine.helper":"Nedostaje pomoćnik {id} (tekst, najviše 120 znakova). S njim se vrijednosti mogu mijenjati ovdje.","fine.long":"Pomoćnik {id} je prekratak: potrebno {n} znakova, dopušteno {max}. U HA postavite najveću duljinu na 120.","fine.foot":"Vrijede vrijednosti automatizacije.","fine.changed":{"one":"{n} vrijednost razlikuje se od automatizacije.","few":"{n} vrijednosti razlikuju se od automatizacije.","other":"{n} vrijednosti razlikuje se od automatizacije."},"fine.reset":"Koristi vrijednosti automatizacije","fine.off":"isklj.","fine.never":"nikad","fine.hold.n":"Prije napuni iz mreže do cilja","fine.hold.n_sub":"Isklj.: samo zadrži ono što je već u bateriji","fine.hold.t":"Zadrži najviše","fine.full.u":"Vrijeme provjere","fine.full.p":"Snaga punjenja","fine.full.w":"Završna snaga od najviše ćelije","fine.full.q":"Završna snaga","fine.full.v":"Prekid od najviše ćelije","fine.full.v_hint":"Ne ispod 3,65 V: tek kad ćelija dosegne oko 3,65 V, BMS javlja „puno” i postavlja stanje napunjenosti na 100 %.","fine.full.h":"Maks. trajanje","fine.full.n":"Novi pokušaj najranije nakon","fine.res.a":"Snizi od … ispod rezerve","fine.res.m":"Vrijeme potvrde","fine.gr.u":"Stupanj 1 od najviše ćelije","fine.gr.p":"Stupanj 1 – snaga","fine.gr.v":"Stupanj 2 od najviše ćelije","fine.gr.q":"Stupanj 2 – snaga","fine.gr.m":"Upozori ako do maks. trajanja ostaje manje od","fine.dis.u":"Koči ispod (najniža ćelija)","fine.dis.s":"Samo ispod ovog stanja napunjenosti","fine.dis.l":"Jednom potpuno isprazni svakih","fine.cal.a":"Vremenski prozor od","fine.cal.e":"do","fine.cal.s":"Samo ispod ovog stanja napunjenosti","fine.cal.i":"Struja po tornju","fine.cal.i_hint":"Ispod otprilike 1,9 A BMS prepoznaje „mirovanje” – ostavite malo rezerve.","fine.cal.f":"Prolaz gotov ispod (najniža ćelija)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Pauza nakon potpunog prolaza","fine.feed_in.v":"Minimalna prognoza za sutra","d.rev":"Što su automatike napravile posljednjih dana ili bi napravile uz „Aktivno”. Dodirni redak da otvoriš funkciju.","chk.off_w":"isključeno","chk.off":"Postavljeno na „Isključeno”, ništa se ne bilježi. Uz „Promatraj” vidiš što bi se dogodilo, bez intervencije.","chk.bad_w":"provjeri","chk.bad":{"one":"{n} dan s upozorenjem. Poruke ispod pokazuju što nije uspjelo.","few":"{n} dana s upozorenjem. Poruke ispod pokazuju što nije uspjelo.","other":"{n} dana s upozorenjem. Poruke ispod pokazuju što nije uspjelo."},"chk.acts_w":"intervenira","chk.acts":{"one":"{n} dan s intervencijom. Točke na krivulji pokazuju kada.","few":"{n} dana s intervencijom. Točke na krivulji pokazuju kada.","other":"{n} dana s intervencijom. Točke na krivulji pokazuju kada."},"chk.ready_w":"spremno","chk.ready":"Aktivno. U ovom razdoblju intervencija nije bila potrebna.","chk.decide_w":"odluči","chk.decide":{"one":"{n} dan kad bi intervenirala. Krivulja pokazuje kada. Odlučuješ ti: „Aktivno” ili „Isključeno”.","few":"{n} dana kad bi intervenirala. Krivulja pokazuje kada. Odlučuješ ti: „Aktivno” ili „Isključeno”.","other":"{n} dana kad bi intervenirala. Krivulja pokazuje kada. Odlučuješ ti: „Aktivno” ili „Isključeno”."},"chk.collect_w":"još prikuplja","chk.collect":{"one":"{n} dan kad bi intervenirala, ali promatra tek od {since}. Još nekoliko dana pokazat će događa li se to češće.","few":"{n} dana kad bi intervenirala, ali promatra tek od {since}. Još nekoliko dana pokazat će događa li se to češće.","other":"{n} dana kad bi intervenirala, ali promatra tek od {since}. Još nekoliko dana pokazat će događa li se to češće."},"chk.wait_w":"čeka","chk.wait":"Promatra. Odgovarajućeg slučaja još nije bilo.","chk.c_e":"upozorenje","chk.c_g":"intervencija","chk.c_w":"intervenirala bi","chk.c_o":"isključeno","chk.c_n":"nema podataka","chk.c_none":"ništa","chk.k_w":"intervenirala bi (Promatraj)","chk.k_g":"intervencija","chk.k_e":"upozorenje","chk.k_o":"isključeno","chk.sum_on":{"one":"{n} aktivna","few":"{n} aktivne","other":"{n} aktivnih"},"chk.sum_obs":{"one":"{n} promatra","few":"{n} promatraju","other":"{n} promatra"},"chk.sum_off":{"one":"{n} isklj.","few":"{n} isklj.","other":"{n} isklj."},"chk.sum_dec":{"one":"{n} za odluku","few":"{n} za odluku","other":"{n} za odluku"},"chk.sum_bad":{"one":"{n} za provjeru","few":"{n} za provjeru","other":"{n} za provjeru"},"chk.graph":"Stanje napunjenosti i rezerva u posljednjih 7 dana s unosima automatike","chk.loading":"Učitavanje povijesti …","chk.nohist":"Povijest stanja napunjenosti nije pronađena.","chk.l_soc":"Stanje napunjenosti","chk.l_res":"Rezerva za nestanak struje","chk.l_would":"Rezerva uz „Aktivno”","own.mode":"Način upravljanja","own.free":"Izmjenjivač sam","own.base":"Osnovna vrijednost","own.hand":"ručno","own.idle":"ne puni iz mreže","own.ext":"izvana, ne ova kartica","own.ext_v":"promijenjeno","own.lock":"Blokada punjenja","own.lock_v":"Punjenje blokirano","own.backup_v":"Rezervno napajanje","fp.title":"Vremenska crta","fp.view":"Pogledaj","fp.plan":"Planiraj „Napuni i zadrži”","fp.handle":"Cilj i zadrži do","fp.go":"Pokreni plan","fp.no":"Odbaci","fp.note":"Cilj, snaga, maks. trajanje i „Zadrži do” preuzimaju se kao s klizačima. Ništa se ne pokreće prije potvrde.","fp.until":"do {t}","fp.hint_drag":"Povuci točku ili dodirni grafikon: gore = napuni više, desnije = zadrži dulje.","fp.busy":"Radi {name}. Planiranje je opet moguće kad nema punjenja ni zadržavanja.","fp.nofc":"Bez profila potrošnje i prognoze sunca grafikon prikazuje samo povijest.","fp.kwh":"iz mreže","fp.dur":"Trajanje","fp.reach":"Cilj dosegnut","fp.maxdur":"Maks. trajanje","fp.cost":"Trošak (trenutna cijena)","fp.after":"zatim traje do","fp.v_dur":"{h} pri {p}","fp.v_reach":"u {t}","fp.v_stop":"ne sasvim, punjenje završava u {t}","fp.v_cost":"oko {c}","fp.v_nocharge":"ništa, zadržava {r}","fp.v_far":"{t} i dulje","fp.v_sun":"sunca ({t})","fp.dur_short":"Uz {p} punjenje do {target} traje otprilike {h} h, ali maks. trajanje je samo {d} h. Baterija tada zadržava dosegnutu razinu.","fp.soon":"Uskoro","fp.n_hold":"Napuni i zadrži završava, rezerva se vraća","fp.n_charge":"Punjenje iz mreže završava najkasnije","fp.n_zp":"Raspored pokreće Napuni i zadrži","fp.n_full":"Puno punjenje na redu (puni sljedeće noći)","fp.n_full_rem":"Puno punjenje na redu (samo podsjetnik)","fp.n_sun":"Sunce opet pokriva potrošnju","fp.n_res":"Baterija dostiže rezervu","fp.est":"prognoza","fp.aria":"Stanje napunjenosti za posljednjih 12 i sljedeća 24 sata","fp.res":"Rezerva {r}","fp.now":"sada","fp.l_soc":"Stanje napunjenosti","fp.l_fc":"Prognoza","fp.l_plan":"tvoj plan","fp.l_run":"upravo traje","fp.l_res":"Rezerva","fp.l_pv":"Sunce (prognoza)","fp.setting":"Preuzimanje vrijednosti vremenske crte …","fp.not_set":"Vrijednosti vremenske crte nisu stigle. Provjeri cilj, snagu, maks. trajanje i „Zadrži do”.","btn.close":"Zatvori","full.skip":"Preskoči noćas","full.unskip":"Ipak ne preskači","full.skip_until":"preskočeno do {t}","full.skip_hint":"Sljedeće vrijeme provjere se preskače, zatim prema postavkama.","full.st_due_skip":"zadnji put puna {ago} ({date}) · na redu – preskočeno do {t}","fp.n_full_skip":"Puno punjenje više nije preskočeno","full.skip_after":"Zatim opet prema postavkama.","winter.title":"Zimska zaštita","winter.confirm":"Aktivno: ako je baterija gotovo prazna, a najniža ćelija mnogo sati ostaje ispod praga, HA pokreće „Napuni i zadrži”: puni iz mreže do cilja i neko vrijeme zadržava. Nije dokazano pomaže li to slaboj ćeliji. Uključiti?","winter.st_ready":"spremna · najniža ćelija {cell} · puni do {target} kad je {h} h ispod {u}, a baterija ima najviše {soc}","winter.st_count":"najniža ćelija ispod {u} od {since} · puni do {target} u {at}","winter.st_would":"najniža ćelija ispod {u} od {since} · u {at} napunila bi do {target}","winter.st_run":"pokrenula je Napuni i zadrži · zadržava {target} do {to}","winter.st_skip":"preskače: {why}","winter.why_backup":"otkriven nestanak struje","winter.why_cal":"pomoć pri kalibraciji intervenira","d.winter":"Kratko dopunjava iz mreže kad je najslabija ćelija dugo nisko, a baterija gotovo prazna.","fine.winter.u":"Najniža ćelija ispod","fine.winter.s":"Samo do stanja napunjenosti","fine.winter.h":"Nisko barem","fine.winter.z":"Napuni do","fine.winter.d":"Zatim zadrži"},
  "sk":{"title":"Riadenie batérie","aria.mode":"Režim","btn.start":"Spustiť","btn.cancel":"Zrušiť","btn.stop":"Ukončiť teraz","btn.reset":"Resetovať","brake.title":"Brzda nabíjania","brake.confirm":"Aktívne: hneď ako niektorý článok pri nabíjaní dosiahne štartovaciu hodnotu, HA obmedzí nabíjací výkon z FV na meniči (v krokoch po 20 %, nikdy pod minimálny výkon) a pod hodnotou uvoľnenia ho opäť uvoľní. Zapnúť?","brake.activate":"Aktivovať","brake.log":"Posledné zásahy","readonly":"Ovládanie len pre správcov","miss.helpers":"Chýbajú pomocníci: {ids}. Bez balíka pomocníkov (akku_steuerung_helfer_en.yaml) a automatizácie z blueprintu fronius_akku_steuerung_en.yaml táto karta nič neovláda.","miss.link":"Návod: inštalácia","mode.Automatik":"Automaticky","mode.Laden aus Netz":"Nabíjať zo siete","mode.Entladen":"Vybíjať","stage.Aus":"Vypnuté","stage.Nur beobachten":"Sledovať","stage.Aktiv":"Aktívne","sl.power":"Výkon","sl.target":"Cieľový SOC","sl.duration":"Max. doba","sl.start":"Štart od","sl.release":"Uvoľniť pod","sl.min":"Min. výkon","ctip.nominal":"{c} C vzhľadom na menovitú kapacitu {cap} kWh","ctip.soh":" · {c} C vzhľadom na zostávajúcu kapacitu {cap} kWh (SoH {soh} %)","bst.off":"vypnutá – menič nabíja bez obmedzenia zo strany HA","bst.active":"brzdí na {p} · najvyšší článok {cell} {u} (uvoľní pod {rel})","bst.observe":"teraz by brzdila na {p} (len sledovanie) · najvyšší článok {cell} {u}","bst.ready":"pripravená · najvyšší článok {cell} {u} · zasiahne od {start}","bst.ready_observe":"pripravená · najvyšší článok {cell} {u} · zasiahne od {start} (len sledovanie)","bst.still_limited":" · menič stále obmedzený","blog.none":"zatiaľ žiadne – zobrazia sa, keď niektorý článok pri nabíjaní dosiahne štartovaciu hodnotu","conf.reset":"Menič je práve riadený zvonka. Resetovať rýchlosti nabíjania a vybíjania na 100 % a riadenie na „Automaticky“?","conf.charge":"Nabíjať zo siete s požadovaným výkonom {p} do {target}","conf.discharge":"Vybíjať batériu s požadovaným výkonom {p} do {target}","conf.to_target":"cieľa","conf.until_end":", najdlhšie {h} h ({end}).","conf.end":".","conf.discharge_note":" Čo dom nespotrebuje, ide do siete.","warn.charge":"Cieľ ({target} %) nie je nad aktuálnym stavom nabitia ({soc} %).","warn.discharge":"Cieľ ({target} %) nie je pod aktuálnym stavom nabitia ({soc} %).","inv.auto":"Menič: automaticky","inv.auto_rates":"Menič: automaticky, ale rýchlosti {in} % / {out} %","inv.tap_auto":" · na reset ťuknite na „Automaticky“","inv.force_charge":"Menič: nútené nabíjanie až {p}","inv.force_discharge":"Menič: nútené vybíjanie až {p}","inv.external":" (spustené zvonka)","inv.brake":"Menič: brzda nabíjania aktívna (nabíjanie až {p})","inv.limit":"Menič: obmedzenie aktívne (nabíjanie {in} %, vybíjanie {out} %)","flow.charge":"nabíja {p}","flow.discharge":"vybíja {p}","flow.idle":"v pokoji","act.ends_at":"Skončí po dosiahnutí {target}","act.ends_down":"Skončí po vybití do {target}","act.target":"cieľa","act.or_latest":" alebo najneskôr o {time}","act.end":".","cal.title":"Pomoc pri kalibrácii","cal.confirm":"Aktívne: v noci v časovom okne automatizácie a pri nízkom stave nabitia obmedzí HA vybíjanie na niekoľko sto wattov, aby BMS mohol znova nakalibrovať stav nabitia (SOC calibration fine). Čo dom potrebuje navyše, ide v tom čase zo siete. Zapnúť?","cal.st_off":"vypnutá","cal.st_ready":"pripravená – zasiahne v noci pri nízkom stave nabitia","cal.st_observe":"len sleduje – zasiahla by v noci pri nízkom stave nabitia (pozri denník)","cal.st_active":"obmedzuje vybíjanie na {p} · najnižší článok {u}","cal.last":" · posledný úplný priebeh {when}","cal.never":" · zatiaľ žiadny úplný priebeh","cal.bms":" · posledná kalibrácia podľa BMS {when} ({soc})","cal.log":"Pomoc pri kalibrácii: {msg}","inv.cal":"Menič: pomoc pri kalibrácii aktívna (vybíjanie až {p})","eta.full":" · plná ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · vydrží do ~{time}","eta.sun":" · vydrží do slnka (~{time}, zostáva {soc} %)","hold.title":"Nabiť a držať","hold.start":"Spustiť …","hold.stop":"Ukončiť","hold.until":"Držať do","hold.plus":"+{h} h","hold.st_off":"vypnuté · záložná rezerva {r}","hold.st_charge":"nabíja na {target} · potom drží do {until}","hold.st_hold":"drží {r} do {until} · pri výpadku prúdu menič batériu uvoľní","hold.st_start":"spúšťa sa …","hold.st_backup":"Záložné napájanie aktívne – menič batériu uvoľnil","hold.st_restore":"vypnuté · záložná rezerva je stále na {r}, vracia sa na {b}","hold.no_reserve":"Záložná rezerva sa nenašla (potrebný fronius_modbus s webovým prístupom)","hold.conf_charge":"Nabíjať zo siete s požadovaným výkonom {p} do {target}, potom držať do {until}.","hold.conf_hold":"Držať batériu na {target} do {until}.","hold.conf_note":" Dovtedy sa batéria nevybije pod túto úroveň, dom berie prúd zo siete. Pri výpadku prúdu menič batériu sám uvoľní.","hold.warn_until":"„Držať do“ musí byť v budúcnosti.","hold.chip":"Drží","hold.then":" · potom držať do {until}","hold.st_noraise":"zapnuté, ale záložná rezerva je len na {r} – batéria sa nedrží (pozri oznámenie, nový pokus každých 15 min)","hold.block_on":"nabíjanie zablokované (pridanie modulu)","hold.block_wait":"blokovanie nabíjania nasleduje (pridanie modulu)","hold.st_hold_block":"drží {r} do {until} · nabíjanie zablokované (pridanie modulu) · pri výpadku prúdu menič uvoľní len vybíjanie","stage.Nur erinnern":"Pripomenúť","full.title":"Plné nabitie","full.confirm":"Aktívne: Ak batéria nebola {n} dní plná, Home Assistant ju v noci nabije zo siete na 100 % – až {kwh} kWh zo siete na jedno nabitie, malým výkonom a od vysokého napätia článku koncovým výkonom (nastavenia v automatizácii „strážca plného nabitia“).","full.st_run":"nabíja zo siete na 100 % (strážca plného nabitia)","full.st_unknown":"naposledy plná: zatiaľ neznáme – počíta sa od teraz","full.st_ok":"naposledy plná {ago} ({date}) · na rade od {due}","full.st_due_on":"naposledy plná {ago} ({date}) · na rade – v noci nabije zo siete na 100 %","full.st_due_obs":"naposledy plná {ago} ({date}) · na rade – raz nabite na 100 %","full.st_due_off":"naposledy plná {ago} ({date})","full.today":"dnes","full.ago":{"one":"pred {n} dňom","few":"pred {n} dňami","many":"pred {n} dňami","other":"pred {n} dňami"},"dis.title":"Brzda vybíjania","dis.confirm":"Aktívne: ak najnižší článok na konci vybíjania klesne pod prah (predvolene 3,00 V), HA zvýši záložnú rezervu na aktuálny stav nabitia – batéria sa ďalej nevybíja a dom berie zvyšok zo siete. Uvoľnenie, keď je stav nabitia znova o 3 body vyššie, pri výpadku prúdu okamžite. Každých 14 dní sa smie raz vybiť do prázdna, aby BMS mohol kalibrovať. Zapnúť?","dis.st_off":"vypnuté","dis.st_ready":"pripravené – zasiahne na konci vybíjania, keď najnižší článok klesne pod prah · najnižší článok {u}","dis.st_observe":"len sleduje – na konci vybíjania by zvýšila záložnú rezervu (pozri denník) · najnižší článok {u}","dis.st_active":"drží batériu: záložná rezerva {r} (predtým {v}) · najnižší článok {u} · uvoľní, keď je stav nabitia o 3 body vyššie","dis.log":"Brzda vybíjania: {msg}","grid.title":"Šetrné nabíjanie zo siete","grid.confirm":"Aktívne: pri nabíjaní zo siete HA zníži nabíjací výkon zo siete na meniči v dvoch krokoch, hneď ako najvyšší článok ku koncu stúpa. Nabíjanie preto trvá o niečo dlhšie; či to článkom pomáha, zatiaľ nie je preukázané. Zapnúť?","grid.st_off":"vypnuté – pri nabíjaní zo siete zostáva nastavený výkon až do konca","grid.st_ready":"pripravené – zasiahne pri nabíjaní zo siete, keď najvyšší článok ku koncu stúpa · najvyšší článok {cell} {u}","grid.st_ready_observe":"len sleduje – ku koncu nabíjania zo siete by znížilo výkon (pozri denník) · najvyšší článok {cell} {u}","grid.st_active":"znižuje nabíjanie zo siete na {p} (krok {s}) · najvyšší článok {cell} {u}","grid.st_observe":"teraz by znížilo na {p} (krok {s}, len sleduje) · najvyšší článok {cell} {u}","grid.log":"Šetrné nabíjanie zo siete: {msg}","res.title":"Posuvná rezerva","res.confirm":"Aktívne: pod počiatočnou hodnotou sa batéria už nevybíja. Ak klesá vlastnou spotrebou BMS, HA postupne znižuje rezervu striedača (až po dolnú hranicu), aby nedobíjal zo siete. Najprv overiť režimom „Sledovať“ a testom na vlastnom zariadení. Zapnúť?","res.start":"Počiatočná hodnota","res.floor":"Dolná hranica","res.st_off":"vypnuté – striedač drží nastavenú rezervu","res.st_ready":"pripravené · batéria {soc} · drží od {start}","res.st_ready_observe":"len sleduje · batéria {soc} · držala by od {start} (pozri denník)","res.st_hold":"drží na {r} (štart {start}) · od {since}","res.st_hold_observe":"držala by na {r} (štart {start}, len sleduje) · od {since}","res.eta":{"one":" · ešte ~{n} deň do {floor}","few":" · ešte ~{n} dni do {floor}","many":" · ešte ~{n} dňa do {floor}","other":" · ešte ~{n} dní do {floor}"},"res.at_floor":" · dolná hranica {floor} dosiahnutá – pod ňou striedač dobíja zo siete","res.st_pause":"pozastavené – {why}","res.why_hold":"Nabiť a držať","res.why_brake":"brzda vybíjania drží rezervu","res.why_mode":"režim batérie „{mode}“","res.no_entity":"Rezerva striedača sa nenašla – uviesť v karte pod reserve_follow: → reserve:","auto.title":"Automatiky","auto.close":"Zavrieť","chip.on":"zap.","chip.off":"vyp.","rev.title":"Previerka","rev.sub":{"one":"posledný deň · z denníka","few":"posledné {n} dni · z denníka","many":"posledných {n} dňa · z denníka","other":"posledných {n} dní · z denníka"},"rev.did":{"one":"dni so zásahom: {n}","few":"dni so zásahom: {n}","many":"dni so zásahom: {n}","other":"dni so zásahom: {n}"},"rev.would":{"one":"dni, keď by zasiahla: {n} (len sledovanie)","few":"dni, keď by zasiahla: {n} (len sledovanie)","many":"dni, keď by zasiahla: {n} (len sledovanie)","other":"dni, keď by zasiahla: {n} (len sledovanie)"},"rev.warn":{"one":"dni s upozornením: {n}","few":"dni s upozornením: {n}","many":"dni s upozornením: {n}","other":"dni s upozornením: {n}"},"rev.none":"žiadny zásah","rev.since":"od {date}","rev.last":"naposledy {when}:","rev.loading":"čítam denník …","rev.error":"denník sa nedá prečítať","rev.chip":{"one":"{n} deň","few":"{n} dni","many":"{n} dňa","other":"{n} dní"},"zp.title":"Časový plán","zp.confirm":"Aktívne: v nastavených časoch HA sám spustí „Nabiť a držať“ a podľa nastavenia pritom nabíja zo siete. Oplatí sa to len vtedy, keď je elektrina v tom čase výrazne lacnejšia. Zapnúť?","zp.st_off":"vypnuté","zp.st_none":"zatiaľ nie je zapnutý žiadny čas","zp.st_next":"začne {day} o {from}, nabije na {target} a drží do {to}","zp.st_next_hold":"začne {day} o {from} a drží do {to} bez nabíjania","zp.st_run":"beží do {to}","zp.st_skip":"vynecháva do {to}: {why}","zp.st_soon":"začne o chvíľu …","zp.st_wait":"čaká – beží automatizácia „Časový plán“ a dá sa čítať záložná rezerva?","zp.st_observe":" · len sleduje, nič nespína","zp.why_halten":"„Nabiť a držať“ už beží","zp.why_modus":"režim batérie nie je „Automaticky“","zp.why_voll":"na rade je plné nabitie","zp.why_leer":"SOC pod 10 %","zp.why_kurz":"zostáva menej ako 15 minút","zp.leg_charge":"nabije, potom drží","zp.leg_hold":"len drží","zp.daily":"denne","zp.row_charge":"Nabiť na {target}, potom držať","zp.row_hold":"Len držať, nenabíjať zo siete","zp.add":"Pridať čas","zp.from":"Začiatok","zp.to":"Koniec","zp.days":"Dni v týždni","zp.charge":"Nabiť a držať","zp.hold":"Len držať","zp.save":"Uložiť","zp.del":"Vymazať","zp.err_short":"Medzi začiatkom a koncom musí byť aspoň 30 minút.","zp.err_days":"Vyber aspoň jeden deň v týždni.","zp.err_overlap":"Prekrýva sa s {slot}.","zp.hint_now":"Tento čas práve beží: spustí sa hneď po uložení.","zp.hint_run":"Práve beží: cieľ a koniec platia až nabudúce, iný začiatok ukončí „Nabiť a držať“.","eig.title":"Vlastná spotreba","eig.auto":"Automaticky","eig.manual":"Vlastný cieľ","eig.target":"Dodávka do siete","eig.set":"Prepnúť","eig.confirm":"Menič potom na elektromere trvalo drží zvolenú dodávku namiesto 0 W, v noci aj z batérie. Hodí sa napríklad, keď reguluje aj druhé úložisko. Prepnúť?","eig.st_auto":"menič reguluje na 0 W na elektromere","eig.st_manual":"menič drží na elektromere dodávku {p}","eig.st_draw":"Pozor: cieľ je odber {p} zo siete – batéria sa môže bez konca nabíjať zo siete","eig.st_wait":"prepína sa …","peaks.title":"Odberové špičky","peaks.confirm":"Aktívne: HA obmedzuje nabíjanie zo siete a orezáva špičky podľa toho, čo je nižšie zapnuté. Pri orezávaní špičiek striedač trvalo odoberá trochu prúdu zo siete. Ak HA medzitým vypadne, nabíja ďalej, v najhoršom prípade kým nie je batéria plná. Zapnúť?","peaks.now":"{month}: najvyššia štvrťhodina {kw} ({when})","peaks.none":"počíta od ďalšej celej štvrťhodiny","peaks.hint":"Najvyššia štvrťhodina každého mesiaca v kW. Čiarkovane: tvoja hranica {p}.","peaks.la":"Obmedziť nabíjanie zo siete","peaks.la_sub":"Dom a batéria spolu najviac {p}","peaks.ka":"Orezávať špičky","peaks.ka_sub":"Kým sa batéria vybije, prichádza zo siete rovnomerne trochu prúdu","peaks.max":"Hranica","peaks.below":"pod","peaks.st_draw":"odoberá {p} zo siete","feed_in.title":"Dodávka do siete","feed_in.confirm":"Aktívne: vo zvolených mesiacoch batéria v nastavenom čase dodáva do siete. Ak HA medzitým vypadne, vybíja sa ďalej až po záložnú rezervu. Zapnúť?","feed_in.until":"Do stavu nabitia","feed_in.months":"Mesiace","feed_in.hint":"Len vo zvolených mesiacoch. S predpoveďou slnka v automatizácii len vtedy, keď má byť na ďalší deň dosť slnka.","feed_in.st_none":"nie je zvolený žiadny mesiac","feed_in.st_done":"hotovo, batéria dosiahla {soc}","feed_in.st_run":"dodáva {p}, kým batéria nemá {soc}, najneskôr do {to}","feed_in.st_wait":"čaká na automatizáciu alebo na dosť slnka","feed_in.st_next":"začne {day} o {from}: {p} do siete, kým batéria nemá {soc}","feed_in.st_month":"znova od: {month}","eig.st_by":"práve riadi „{name}“","peaks.st_hand":"pozastavené, lebo vlastná spotreba bola zmenená ručne. Pokračuje po novom zapnutí stupňa","pg.load":"Nabíjanie","pg.reserve":"Rezerva","pg.cells":"Ochrana článkov","pg.grid":"Sieť","pg.back":"Všetky funkcie","pg.more":"Ďalšie hodnoty sú v automatizácii","pg.less":"{name} menej","pg.plus":"{name} viac","pg.days":"Najneskôr každých","pg.day_n":{"one":"{n} deň","few":"{n} dni","many":"{n} dňa","other":"{n} dní"},"pg.grid_charge":"Nabiť zo siete","pg.wait":"čaká: beží {name}","d.charge":"Nabíja hneď až do cieľa. Výkon a maximálny čas platia aj pre Nabiť a držať a pre časový plán.","d.hold":"Nabije do cieľa a drží batériu do zvoleného času. Pri výpadku prúdu ju menič uvoľní.","d.zp":"Spúšťa Nabiť a držať v pevných časoch.","d.full":"Ak batéria dlho nebola plná, v noci sa nabije zo siete na 100 %. Stav nabitia potom opäť sedí.","d.res":"V zime drží rezervu bez toho, aby menič dobíjal zo siete.","d.brk":"Spomalí nabíjanie zo slnka, keď je niektorý článok príliš plný.","d.gr":"Ku koncu nabíja zo siete pomalšie, aby žiadny článok nebol príliš plný.","d.dis":"Drží batériu, keď najslabší článok klesne príliš nízko.","d.cal":"V noci pomaly vybíja, aby si batéria mohla opraviť stav nabitia.","d.eig":"Bežne menič drží prípojku k sieti na 0 W. Tu môžete zadať vlastnú hodnotu.","d.peaks":"Udržiava vysoké odbery zo siete nízko: pri nabíjaní zo siete a skôr, než je batéria prázdna.","d.feed_in":"Večer dodáva energiu z batérie do siete.","rel.over":"Má prednosť pred","rel.yield":"Ustupuje","rel.uses":"Potrebuje","rel.used":"Používa ho","rel.slow":"Brzdí","rel.slowed":"Brzdí ho","now.ext":"Batéria je riadená zvonka","now.backup":"Výpadok prúdu: batéria napája dom","now.charge":"Batéria sa nabíja zo siete na {target}","now.discharge":"Batéria sa vybíja na {target}","now.hold":"Batéria drží {r} do {until}","now.hold_sub":"Dovtedy sa ďalej nevybíja.","now.feed":"Batéria dodáva {p} do siete","now.draw":"Menič odoberá {p} zo siete","now.brake":"Nabíjanie je spomalené","now.cal":"Batéria sa zámerne vybíja pomaly","now.stop":"Batéria sa ďalej nevybíja","now.low_sub":"Je na rezerve {r}.","now.chg":"Batéria sa nabíja výkonom {p}","now.dis":"Batéria sa vybíja výkonom {p}","now.idle":"Batéria je v pokoji","now.auto":"Menič reguluje sám","now.by":"Riadi „{name}“.","own.charge":"Nabíjanie najviac","own.discharge":"Vybíjanie najviac","own.floor":"Záložná rezerva","own.grid":"Nabíjací výkon zo siete","own.meter":"Cieľ na elektromere","own.in":"{p} dodávka","own.out":"{p} odber","hint.peaks":"zapnuté, ale „Obmedziť nabíjanie zo siete“ aj „Orezávať špičky“ sú vypnuté","hint.eig":"čaká: vo Vlastnej spotrebe je nastavená vlastná cieľová hodnota","hint.feed":"končí už na {start}, toľko drží „{name}“","hint.cal":"nikdy sa nedostane k slovu: „{name}“ drží batériu už od {start}","hint.dur":"Dosiahnuť {target} trvá asi {h} h, nastavené je najviac {d} h. Batéria sa potom nenabije až do cieľa.","fine.title":"Jemné nastavenia","fine.load":"Číta sa automatizácia …","fine.none":"Nenašla sa vhodná automatizácia. Jemné nastavenia potrebujú blueprinty od balíka 1.23.0.","fine.noforecast":"V automatizácii nie je zadaná predpoveď FV – bez nej neplatí žiadna minimálna predpoveď.","fine.helper":"Chýba pomocník {id} (text, najviac 120 znakov). S ním sa dajú hodnoty meniť tu.","fine.long":"Pomocník {id} je príliš krátky: treba {n} znakov, povolených je {max}. Nastavte v HA maximálnu dĺžku na 120.","fine.foot":"Platia hodnoty automatizácie.","fine.changed":{"one":"{n} hodnota sa líši od automatizácie.","few":"{n} hodnoty sa líšia od automatizácie.","many":"{n} hodnoty sa líši od automatizácie.","other":"{n} hodnôt sa líši od automatizácie."},"fine.reset":"Použiť hodnoty automatizácie","fine.off":"vyp.","fine.never":"nikdy","fine.hold.n":"Najprv nabiť zo siete do cieľa","fine.hold.n_sub":"Vyp.: len držať, čo už v batérii je","fine.hold.t":"Držať najviac","fine.full.u":"Čas kontroly","fine.full.p":"Nabíjací výkon","fine.full.w":"Koncový výkon od najvyššieho článku","fine.full.q":"Koncový výkon","fine.full.v":"Ukončenie od najvyššieho článku","fine.full.v_hint":"Nie pod 3,65 V: až keď článok dosiahne asi 3,65 V, hlási BMS „plná“ a nastaví stav nabitia na 100 %.","fine.full.h":"Max. doba","fine.full.n":"Nový pokus najskôr po","fine.res.a":"Znížiť od … pod rezervou","fine.res.m":"Doba potvrdenia","fine.gr.u":"Stupeň 1 od najvyššieho článku","fine.gr.p":"Stupeň 1 – výkon","fine.gr.v":"Stupeň 2 od najvyššieho článku","fine.gr.q":"Stupeň 2 – výkon","fine.gr.m":"Upozorniť, keď do max. doby zostáva menej ako","fine.dis.u":"Brzdiť pod (najnižší článok)","fine.dis.s":"Len pod týmto stavom nabitia","fine.dis.l":"Raz úplne vybiť každých","fine.cal.a":"Časové okno od","fine.cal.e":"do","fine.cal.s":"Len pod týmto stavom nabitia","fine.cal.i":"Prúd na vežu","fine.cal.i_hint":"Pod asi 1,9 A rozpozná BMS „pokoj“ – nechajte trochu rezervu.","fine.cal.f":"Prechod hotový pod (najnižší článok)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Prestávka po úplnom prechode","fine.feed_in.v":"Minimálna predpoveď na zajtra","d.rev":"Čo automatiky v posledných dňoch urobili alebo by urobili v režime „Aktívne“. Ťuknutím na riadok otvoríte funkciu.","chk.off_w":"vypnuté","chk.off":"Je na „Vypnuté“ a nič nezaznamenáva. V režime „Sledovať“ uvidíte, čo by robila, bez toho, aby zasahovala.","chk.bad_w":"skontrolovať","chk.bad":{"one":"{n} deň s upozornením. Hlásenia nižšie ukazujú, čo nefungovalo.","few":"{n} dni s upozornením. Hlásenia nižšie ukazujú, čo nefungovalo.","many":"{n} dňa s upozornením. Hlásenia nižšie ukazujú, čo nefungovalo.","other":"{n} dní s upozornením. Hlásenia nižšie ukazujú, čo nefungovalo."},"chk.acts_w":"zasahuje","chk.acts":{"one":"{n} deň so zásahom. Body na krivke ukazujú kedy.","few":"{n} dni so zásahom. Body na krivke ukazujú kedy.","many":"{n} dňa so zásahom. Body na krivke ukazujú kedy.","other":"{n} dní so zásahom. Body na krivke ukazujú kedy."},"chk.ready_w":"pripravené","chk.ready":"Aktívne. V tomto období nebol potrebný žiadny zásah.","chk.decide_w":"rozhodnúť","chk.decide":{"one":"{n} deň, keď by zasiahla. Krivka ukazuje kedy. Či „Aktívne“, alebo „Vypnuté“, je na vás.","few":"{n} dni, keď by zasiahla. Krivka ukazuje kedy. Či „Aktívne“, alebo „Vypnuté“, je na vás.","many":"{n} dňa, keď by zasiahla. Krivka ukazuje kedy. Či „Aktívne“, alebo „Vypnuté“, je na vás.","other":"{n} dní, keď by zasiahla. Krivka ukazuje kedy. Či „Aktívne“, alebo „Vypnuté“, je na vás."},"chk.collect_w":"zbiera dáta","chk.collect":{"one":"{n} deň, keď by zasiahla, ale sleduje až od {since}. Pár ďalších dní ukáže, či sa to stáva častejšie.","few":"{n} dni, keď by zasiahla, ale sleduje až od {since}. Pár ďalších dní ukáže, či sa to stáva častejšie.","many":"{n} dňa, keď by zasiahla, ale sleduje až od {since}. Pár ďalších dní ukáže, či sa to stáva častejšie.","other":"{n} dní, keď by zasiahla, ale sleduje až od {since}. Pár ďalších dní ukáže, či sa to stáva častejšie."},"chk.wait_w":"čaká","chk.wait":"Sleduje. Zatiaľ nenastal žiadny vhodný prípad.","chk.c_e":"upozornenie","chk.c_g":"zásah","chk.c_w":"zásah (len sledovanie)","chk.c_o":"vypnuté","chk.c_n":"bez údajov","chk.c_none":"nič","chk.k_w":"zásah (Sledovať)","chk.k_g":"zásah","chk.k_e":"upozornenie","chk.k_o":"vypnuté","chk.sum_on":{"one":"{n} aktívna","few":"{n} aktívne","many":"{n} aktívnej","other":"{n} aktívnych"},"chk.sum_obs":{"one":"{n} sleduje","few":"{n} sledujú","many":"{n} sleduje","other":"{n} sleduje"},"chk.sum_off":{"one":"{n} vypnutá","few":"{n} vypnuté","many":"{n} vypnutej","other":"{n} vypnutých"},"chk.sum_dec":{"one":"{n} na rozhodnutie","few":"{n} na rozhodnutie","many":"{n} na rozhodnutie","other":"{n} na rozhodnutie"},"chk.sum_bad":{"one":"{n} na kontrolu","few":"{n} na kontrolu","many":"{n} na kontrolu","other":"{n} na kontrolu"},"chk.graph":"Stav nabitia a rezerva za posledných 7 dní so záznamami automatizácie","chk.loading":"Načítava sa história …","chk.nohist":"História stavu nabitia sa nenašla.","chk.l_soc":"Stav nabitia","chk.l_res":"Záložná rezerva","chk.l_would":"Rezerva pri „Aktívne“","own.mode":"Režim riadenia","own.free":"Menič sám","own.base":"Základná hodnota","own.hand":"ručne","own.idle":"nenabíja zo siete","own.ext":"zvonka, nie táto karta","own.ext_v":"zmenené","own.lock":"Blokovanie nabíjania","own.lock_v":"Nabíjanie zablokované","own.backup_v":"Záložné napájanie","fp.title":"Časová os","fp.view":"Zobraziť","fp.plan":"Naplánovať „Nabiť a držať“","fp.handle":"Cieľ a držať do","fp.go":"Spustiť plán","fp.no":"Zahodiť","fp.note":"Cieľ, výkon, maximálna doba a „Držať do“ sa prevezmú ako z posúvačov. Spustí sa až po potvrdení.","fp.until":"do {t}","fp.hint_drag":"Potiahnite bod alebo ťuknite do grafu: vyššie = nabiť viac, viac vpravo = držať dlhšie.","fp.busy":"Beží {name}. Plánovať sa bude dať znova, keď sa nič nenabíja ani nedrží.","fp.nofc":"Bez profilu spotreby a predpovede FV ukazuje graf len históriu.","fp.kwh":"zo siete","fp.dur":"Doba","fp.reach":"Cieľ dosiahnutý","fp.maxdur":"Maximálna doba","fp.cost":"Náklady (aktuálna cena)","fp.after":"potom vydrží do","fp.v_dur":"{h} pri {p}","fp.v_reach":"{t}","fp.v_stop":"nie celkom, nabíjanie skončí {t}","fp.v_cost":"cca {c}","fp.v_nocharge":"nič, drží {r}","fp.v_far":"aj po {t}","fp.v_sun":"slnka ({t})","fp.dur_short":"Pri {p} trvá nabíjanie na {target} asi {h} h, maximálna doba je však len {d} h. Batéria potom drží dosiahnutú úroveň.","fp.soon":"Nadchádzajúce","fp.n_hold":"„Nabiť a držať“ končí, rezerva sa vracia","fp.n_charge":"Nabíjanie zo siete končí najneskôr","fp.n_zp":"Časový plán spúšťa „Nabiť a držať“","fp.n_full":"Plné nabitie na rade (nabije sa nasledujúcu noc)","fp.n_full_rem":"Plné nabitie na rade (len pripomenutie)","fp.n_sun":"Slnko opäť pokryje spotrebu","fp.n_res":"Batéria dosiahne rezervu","fp.est":"predpoveď","fp.aria":"Stav nabitia za posledných 12 a nasledujúcich 24 hodín","fp.res":"Rezerva {r}","fp.now":"teraz","fp.l_soc":"Stav nabitia","fp.l_fc":"Predpoveď","fp.l_plan":"váš plán","fp.l_run":"práve beží","fp.l_res":"Rezerva","fp.l_pv":"Slnko (predpoveď)","fp.setting":"Nastavujú sa hodnoty časovej osi …","fp.not_set":"Hodnoty časovej osi neprišli. Skontrolujte, prosím, cieľ, výkon, maximálnu dobu a „Držať do“.","btn.close":"Zavrieť","full.skip":"Túto noc vynechať","full.unskip":"Nevynechávať","full.skip_until":"vynechané do {t}","full.skip_hint":"Najbližší čas kontroly odpadne, potom podľa nastavenia.","full.st_due_skip":"naposledy plná {ago} ({date}) · na rade – vynechané do {t}","fp.n_full_skip":"Plné nabitie sa už nevynecháva","full.skip_after":"Potom opäť podľa nastavenia.","winter.title":"Zimná ochrana","winter.confirm":"Aktívne: ak je batéria takmer prázdna a najnižší článok je mnoho hodín pod prahom, HA spustí „Nabiť a držať“: nabije zo siete na cieľ a nejaký čas ho drží. Či to slabému článku pomáha, nie je preukázané. Zapnúť?","winter.st_ready":"pripravená · najnižší článok {cell} · nabije na {target}, keď je {h} h pod {u} a batéria má najviac {soc}","winter.st_count":"najnižší článok od {since} pod {u} · o {at} nabije na {target}","winter.st_would":"najnižší článok od {since} pod {u} · o {at} by nabila na {target}","winter.st_run":"spustila „Nabiť a držať“ · drží {target} do {to}","winter.st_skip":"vynecháva: {why}","winter.why_backup":"zistený výpadok prúdu","winter.why_cal":"zasahuje pomoc pri kalibrácii","d.winter":"Krátko dobije zo siete, keď je najslabší článok pri takmer prázdnej batérii dlho nízko.","fine.winter.u":"Najnižší článok pod","fine.winter.s":"Len do stavu nabitia","fine.winter.h":"Nízko počas","fine.winter.z":"Nabiť na","fine.winter.d":"Potom držať"},
  "nl":{"title":"Batterijbesturing","aria.mode":"Modus","btn.start":"Starten","btn.cancel":"Annuleren","btn.stop":"Nu stoppen","btn.reset":"Resetten","brake.title":"Laadrem","brake.confirm":"Actief: zodra een cel tijdens het laden de startwaarde bereikt, beperkt HA het PV-laadvermogen op de omvormer (in stappen van 20 %, nooit onder het minimumvermogen) en geeft het onder de vrijgavewaarde weer vrij. Inschakelen?","brake.activate":"Activeren","brake.log":"Laatste ingrepen","readonly":"Bediening alleen voor beheerders","miss.helpers":"Helpers ontbreken: {ids}. Zonder het helperpakket (akku_steuerung_helfer_en.yaml) en een automatisering uit de blueprint fronius_akku_steuerung_en.yaml bestuurt deze kaart niets.","miss.link":"Handleiding: installatie","mode.Automatik":"Automatisch","mode.Laden aus Netz":"Laden uit net","mode.Entladen":"Ontladen","stage.Aus":"Uit","stage.Nur beobachten":"Observeren","stage.Aktiv":"Actief","sl.power":"Vermogen","sl.target":"Doel-SOC","sl.duration":"Max. duur","sl.start":"Start vanaf","sl.release":"Vrijgave onder","sl.min":"Min. vermogen","ctip.nominal":"{c} C ten opzichte van de nominale capaciteit {cap} kWh","ctip.soh":" · {c} C ten opzichte van de resterende capaciteit {cap} kWh (SoH {soh} %)","bst.off":"uitgeschakeld – de omvormer laadt zonder begrenzing door HA","bst.active":"remt af tot {p} · hoogste cel {cell} {u} (vrij onder {rel})","bst.observe":"zou nu afremmen tot {p} (alleen observeren) · hoogste cel {cell} {u}","bst.ready":"gereed · hoogste cel {cell} {u} · grijpt in vanaf {start}","bst.ready_observe":"gereed · hoogste cel {cell} {u} · grijpt in vanaf {start} (alleen observeren)","bst.still_limited":" · omvormer nog begrensd","blog.none":"nog geen – verschijnt zodra een cel tijdens het laden de startwaarde bereikt","conf.reset":"De omvormer wordt momenteel van buitenaf aangestuurd. Laad- en ontlaadsnelheid terugzetten naar 100 % en de besturing naar “Automatisch”?","conf.charge":"Laden uit het net met een gevraagd vermogen van {p} tot {target}","conf.discharge":"Batterij ontladen met een gevraagd vermogen van {p} tot {target}","conf.to_target":"het doel","conf.until_end":", uiterlijk na {h} h ({end}).","conf.end":".","conf.discharge_note":" Wat het huis niet nodig heeft, gaat naar het net.","warn.charge":"Het doel ({target} %) ligt niet boven de huidige laadtoestand ({soc} %).","warn.discharge":"Het doel ({target} %) ligt niet onder de huidige laadtoestand ({soc} %).","inv.auto":"Omvormer: automatisch","inv.auto_rates":"Omvormer: automatisch, maar snelheden {in} % / {out} %","inv.tap_auto":" · tik op “Automatisch” om te resetten","inv.force_charge":"Omvormer: geforceerd laden met max. {p}","inv.force_discharge":"Omvormer: geforceerd ontladen met max. {p}","inv.external":" (van buitenaf gestart)","inv.brake":"Omvormer: laadrem actief (laden tot {p})","inv.limit":"Omvormer: begrenzing actief (laden {in} %, ontladen {out} %)","flow.charge":"laadt {p}","flow.discharge":"ontlaadt {p}","flow.idle":"in rust","act.ends_at":"Stopt bij {target}","act.ends_down":"Stopt na ontladen tot {target}","act.target":"het doel","act.or_latest":" of uiterlijk om {time}","act.end":".","cal.title":"Kalibratiehulp","cal.confirm":"Actief: 's nachts binnen het tijdvenster van de automatisering en bij een lage laadtoestand begrenst HA het ontladen tot een paar honderd watt, zodat het BMS zijn laadtoestand opnieuw kan kalibreren (SOC calibration fine). Wat het huis meer nodig heeft, komt in die tijd van het net. Inschakelen?","cal.st_off":"uitgeschakeld","cal.st_ready":"gereed – grijpt 's nachts in bij een lage laadtoestand","cal.st_observe":"observeert alleen – zou 's nachts ingrijpen bij een lage laadtoestand (zie logboek)","cal.st_active":"begrenst het ontladen tot {p} · laagste cel {u}","cal.last":" · laatste volledige doorloop {when}","cal.never":" · nog geen volledige doorloop","cal.bms":" · laatst gekalibreerd volgens BMS {when} ({soc})","cal.log":"Kalibratiehulp: {msg}","inv.cal":"Omvormer: kalibratiehulp actief (ontladen tot {p})","eta.full":" · vol ~{time}","eta.target":" · {target} % ~{time}","eta.reserve":" · gaat mee tot ~{time}","eta.sun":" · gaat mee tot de zon (~{time}, nog {soc} %)","hold.title":"Laden & vasthouden","hold.start":"Starten …","hold.stop":"Beëindigen","hold.until":"Vasthouden tot","hold.plus":"+{h} h","hold.st_off":"uit · noodstroomreserve {r}","hold.st_charge":"laadt tot {target} · houdt daarna vast tot {until}","hold.st_hold":"houdt {r} vast tot {until} · bij een stroomstoring geeft de omvormer de batterij vrij","hold.st_start":"start …","hold.st_backup":"Noodstroom actief – de omvormer heeft de batterij vrijgegeven","hold.st_restore":"uit · noodstroomreserve staat nog op {r}, wordt teruggezet naar {b}","hold.no_reserve":"Noodstroomreserve niet gevonden (fronius_modbus met webtoegang nodig)","hold.conf_charge":"Laden uit het net met een gevraagd vermogen van {p} tot {target}, daarna vasthouden tot {until}.","hold.conf_hold":"Batterij op {target} vasthouden tot {until}.","hold.conf_note":" Tot dan ontlaadt de batterij niet onder dit niveau; het huis neemt stroom uit het net. Bij een stroomstoring geeft de omvormer de batterij zelf vrij.","hold.warn_until":"“Vasthouden tot” moet in de toekomst liggen.","hold.chip":"Vasthouden","hold.then":" · daarna vasthouden tot {until}","hold.st_noraise":"aan, maar de noodstroomreserve staat maar op {r} – de batterij wordt niet vastgehouden (zie melding, nieuwe poging elke 15 min)","hold.block_on":"laden geblokkeerd (module bijplaatsen)","hold.block_wait":"laadblokkade volgt (module bijplaatsen)","hold.st_hold_block":"houdt {r} vast tot {until} · laden geblokkeerd (module bijplaatsen) · bij een stroomstoring geeft de omvormer alleen het ontladen vrij","stage.Nur erinnern":"Herinneren","full.title":"Volledig laden","full.confirm":"Actief: was de batterij {n} dagen niet vol, dan laadt Home Assistant hem 's nachts uit het net tot 100 % – tot {kwh} kWh netstroom per lading, met laag vermogen en eindvermogen vanaf hoge celspanning (instellingen in de automatisering „volledig-laden-bewaker”).","full.st_run":"laadt uit het net tot 100 % (volledig-laden-bewaker)","full.st_unknown":"laatst vol: nog niet bekend – telt vanaf nu","full.st_ok":"laatst vol {ago} ({date}) · aan de beurt vanaf {due}","full.st_due_on":"laatst vol {ago} ({date}) · aan de beurt – laadt vannacht uit het net tot 100 %","full.st_due_obs":"laatst vol {ago} ({date}) · aan de beurt – één keer tot 100 % laden","full.st_due_off":"laatst vol {ago} ({date})","full.today":"vandaag","full.ago":{"one":"{n} dag geleden","other":"{n} dagen geleden"},"dis.title":"Ontlaadrem","dis.confirm":"Actief: zakt de laagste cel aan het einde van het ontladen onder de drempel (standaard 3,00 V), dan verhoogt HA de noodstroomreserve naar de huidige laadtoestand – de accu ontlaadt niet verder en het huis haalt de rest uit het net. Vrijgave zodra de laadtoestand weer 3 punten hoger ligt, bij een stroomstoring direct. Elke 14 dagen mag hij één keer leeglopen, zodat het BMS kan kalibreren. Inschakelen?","dis.st_off":"uit","dis.st_ready":"gereed – grijpt in aan het einde van het ontladen als de laagste cel onder de drempel zakt · laagste cel {u}","dis.st_observe":"observeert alleen – zou aan het einde van het ontladen de noodstroomreserve verhogen (zie logboek) · laagste cel {u}","dis.st_active":"houdt de accu vast: noodstroomreserve {r} (eerder {v}) · laagste cel {u} · vrijgave zodra de laadtoestand 3 punten hoger ligt","dis.log":"Ontlaadrem: {msg}","grid.title":"Zacht laden uit net","grid.confirm":"Actief: bij laden uit het net verlaagt HA het netlaadvermogen van de omvormer in twee stappen zodra de hoogste cel tegen het einde stijgt. Het laden duurt daardoor wat langer; of het de cellen helpt, is nog niet bewezen. Inschakelen?","grid.st_off":"uit – bij laden uit het net blijft het ingestelde vermogen tot het einde","grid.st_ready":"gereed – grijpt in bij laden uit het net wanneer de hoogste cel tegen het einde stijgt · hoogste cel {cell} {u}","grid.st_ready_observe":"observeert alleen – zou tegen het einde van het laden uit het net het vermogen verlagen (zie logboek) · hoogste cel {cell} {u}","grid.st_active":"verlaagt laden uit net naar {p} (stap {s}) · hoogste cel {cell} {u}","grid.st_observe":"zou nu verlagen naar {p} (stap {s}, observeert alleen) · hoogste cel {cell} {u}","grid.log":"Zacht laden uit net: {msg}","res.title":"Meelopende reserve","res.confirm":"Actief: onder de startwaarde ontlaadt de batterij niet meer. Daalt ze door het eigen verbruik van het BMS, dan verlaagt HA stap voor stap de reserve van de omvormer (tot de ondergrens), zodat die niet uit het net bijlaadt. Eerst controleren met „Observeren” en een test op de eigen installatie. Inschakelen?","res.start":"Startwaarde","res.floor":"Ondergrens","res.st_off":"uit – de omvormer houdt zijn ingestelde reserve","res.st_ready":"klaar · batterij {soc} · houdt vanaf {start}","res.st_ready_observe":"observeert alleen · batterij {soc} · zou vanaf {start} houden (zie logboek)","res.st_hold":"houdt op {r} (start {start}) · sinds {since}","res.st_hold_observe":"zou op {r} houden (start {start}, alleen observeren) · sinds {since}","res.eta":{"one":" · nog ~{n} dag tot {floor}","other":" · nog ~{n} dagen tot {floor}"},"res.at_floor":" · ondergrens {floor} bereikt – daaronder laadt de omvormer uit het net bij","res.st_pause":"gepauzeerd – {why}","res.why_hold":"Laden & vasthouden","res.why_brake":"de ontlaadrem houdt de reserve","res.why_mode":"batterijmodus „{mode}”","res.no_entity":"Reserve van de omvormer niet gevonden – in de kaart opgeven onder reserve_follow: → reserve:","auto.title":"Automatiseringen","auto.close":"Sluiten","chip.on":"aan","chip.off":"uit","rev.title":"Controle","rev.sub":{"one":"laatste dag · uit het logboek","other":"laatste {n} dagen · uit het logboek"},"rev.did":{"one":"greep in op {n} dag","other":"greep in op {n} dagen"},"rev.would":{"one":"zou op {n} dag hebben ingegrepen (alleen observeren)","other":"zou op {n} dagen hebben ingegrepen (alleen observeren)"},"rev.warn":{"one":"waarschuwing op {n} dag","other":"waarschuwingen op {n} dagen"},"rev.none":"geen ingreep","rev.since":"sinds {date}","rev.last":"laatst {when}:","rev.loading":"logboek wordt gelezen …","rev.error":"logboek niet leesbaar","rev.chip":{"one":"{n} dag","other":"{n} dagen"},"zp.title":"Tijdschema","zp.confirm":"Actief: op de ingestelde tijden start HA „Laden & vasthouden” vanzelf en laadt daarbij, als dat zo is ingesteld, uit het net. Dat loont alleen als de stroom dan duidelijk goedkoper is. Inschakelen?","zp.st_off":"uit","zp.st_none":"nog geen tijd ingeschakeld","zp.st_next":"start {day} om {from}, laadt tot {target} en houdt vast tot {to}","zp.st_next_hold":"start {day} om {from} en houdt vast tot {to} zonder te laden","zp.st_run":"loopt tot {to}","zp.st_skip":"slaat over tot {to}: {why}","zp.st_soon":"start zo …","zp.st_wait":"wacht – loopt de automatisering „Tijdschema” en is de noodstroomreserve leesbaar?","zp.st_observe":" · alleen observeren, schakelt niets","zp.why_halten":"„Laden & vasthouden” loopt al","zp.why_modus":"de batterijmodus staat niet op „Automatisch”","zp.why_voll":"volledig laden is aan de beurt","zp.why_leer":"SOC onder 10 %","zp.why_kurz":"minder dan 15 minuten over","zp.leg_charge":"laadt, houdt dan vast","zp.leg_hold":"houdt alleen vast","zp.daily":"dagelijks","zp.row_charge":"Laden tot {target}, dan vasthouden","zp.row_hold":"Alleen vasthouden, niet uit het net laden","zp.add":"Tijd toevoegen","zp.from":"Begin","zp.to":"Einde","zp.days":"Weekdagen","zp.charge":"Laden en vasthouden","zp.hold":"Alleen vasthouden","zp.save":"Opslaan","zp.del":"Verwijderen","zp.err_short":"Tussen begin en einde moeten minstens 30 minuten zitten.","zp.err_days":"Kies minstens één weekdag.","zp.err_overlap":"Overlapt met {slot}.","zp.hint_now":"Deze tijd loopt nu: start meteen na het opslaan.","zp.hint_run":"Loopt nu: doel en einde gelden vanaf de volgende keer, een ander begin beëindigt „Laden & vasthouden”.","eig.title":"Eigen verbruik","eig.auto":"Automatisch","eig.manual":"Eigen doelwaarde","eig.target":"Teruglevering","eig.set":"Wijzigen","eig.confirm":"De omvormer houdt dan op de netmeter steeds de gekozen teruglevering aan in plaats van 0 W, 's nachts ook uit de batterij. Handig bijvoorbeeld als een tweede opslag ook regelt. Wijzigen?","eig.st_auto":"de omvormer regelt naar 0 W op de netmeter","eig.st_manual":"de omvormer houdt {p} teruglevering aan op de netmeter","eig.st_draw":"Let op: doel is {p} netafname – de batterij kan eindeloos uit het net laden","eig.st_wait":"wordt gewijzigd …","peaks.title":"Piekbelasting","peaks.confirm":"Actief: HA begrenst het laden uit het net en vlakt pieken af, afhankelijk van wat hieronder aan staat. Bij pieken afvlakken haalt de omvormer voortdurend wat stroom uit het net. Valt HA intussen uit, dan laadt hij door, in het ergste geval tot de accu vol is. Inschakelen?","peaks.now":"{month}: hoogste kwartier {kw} ({when})","peaks.none":"telt vanaf het volgende hele kwartier","peaks.hint":"Hoogste kwartier per maand in kW. Gestippeld: jouw grens van {p}.","peaks.la":"Netladen begrenzen","peaks.la_sub":"Huis en accu samen hoogstens {p}","peaks.ka":"Pieken afvlakken","peaks.ka_sub":"Voordat de accu leeg raakt, komt er gelijkmatig een beetje stroom uit het net","peaks.max":"Grens","peaks.below":"onder","peaks.st_draw":"haalt {p} uit het net","feed_in.title":"Terugleveren","feed_in.confirm":"Actief: in de gekozen maanden levert de accu op de ingestelde tijd terug aan het net. Valt HA intussen uit, dan ontlaadt hij door tot de noodstroomreserve. Inschakelen?","feed_in.until":"Tot laadniveau","feed_in.months":"Maanden","feed_in.hint":"Alleen in de gekozen maanden. Met een zonverwachting in de automatisering alleen als er de volgende dag genoeg zon komt.","feed_in.st_none":"geen maand gekozen","feed_in.st_done":"klaar, de accu heeft {soc} bereikt","feed_in.st_run":"levert {p} terug tot de accu op {soc} zit, uiterlijk tot {to}","feed_in.st_wait":"wacht op de automatisering of op genoeg zon","feed_in.st_next":"start {day} om {from}: {p} naar het net tot de accu op {soc} zit","feed_in.st_month":"weer vanaf {month}","eig.st_by":"nu geregeld door „{name}”","peaks.st_hand":"gepauzeerd omdat het eigen verbruik met de hand is gewijzigd. Zet de stand opnieuw aan om door te gaan","pg.load":"Laden","pg.reserve":"Reserve","pg.cells":"Celbescherming","pg.grid":"Net","pg.back":"Alle functies","pg.more":"Meer waarden staan in de automatisering","pg.less":"{name} minder","pg.plus":"{name} meer","pg.days":"Uiterlijk elke","pg.day_n":{"one":"{n} dag","other":"{n} dagen"},"pg.grid_charge":"Laden uit het net","pg.wait":"wacht: {name} loopt","d.charge":"Laadt direct tot het doel. Vermogen en maximale duur gelden ook voor Laden & vasthouden en het tijdschema.","d.hold":"Laadt tot het doel en houdt de batterij vast tot de gekozen tijd. Bij een stroomstoring geeft de omvormer hem vrij.","d.zp":"Start Laden & vasthouden op vaste tijden.","d.full":"Was de batterij lang niet vol, dan laadt hij 's nachts uit het net tot 100 %. Daarna klopt de laadtoestand weer.","d.res":"Houdt in de winter een reserve vast zonder dat de omvormer uit het net bijlaadt.","d.brk":"Remt het laden met zonnestroom af als een cel te vol wordt.","d.gr":"Laadt tegen het einde langzamer uit het net, zodat geen cel te vol wordt.","d.dis":"Houdt de batterij vast als de zwakste cel te laag zakt.","d.cal":"Ontlaadt 's nachts langzaam, zodat de batterij zijn laadtoestand kan bijstellen.","d.eig":"Normaal houdt de omvormer de netaansluiting op 0 W. Hier kun je een eigen waarde instellen.","d.peaks":"Houdt hoge netafname laag: bij laden uit het net en voordat de batterij leeg is.","d.feed_in":"Levert 's avonds stroom uit de batterij terug aan het net.","rel.over":"Gaat voor","rel.yield":"Maakt plaats voor","rel.uses":"Heeft nodig","rel.used":"Gebruikt door","rel.slow":"Remt","rel.slowed":"Geremd door","now.ext":"De batterij wordt van buitenaf aangestuurd","now.backup":"Stroomstoring: de batterij voedt het huis","now.charge":"De batterij laadt uit het net tot {target}","now.discharge":"De batterij ontlaadt tot {target}","now.hold":"De batterij houdt {r} vast tot {until}","now.hold_sub":"Tot dan ontlaadt hij niet verder.","now.feed":"De batterij levert {p} terug aan het net","now.draw":"De omvormer neemt {p} af uit het net","now.brake":"Het laden wordt afgeremd","now.cal":"De batterij ontlaadt bewust langzaam","now.stop":"De batterij ontlaadt niet verder","now.low_sub":"Hij staat op zijn reserve van {r}.","now.chg":"De batterij laadt met {p}","now.dis":"De batterij ontlaadt met {p}","now.idle":"De batterij rust","now.auto":"De omvormer regelt zelf","now.by":"Aangestuurd door “{name}”.","own.charge":"Laden maximaal","own.discharge":"Ontladen maximaal","own.floor":"Noodstroomreserve","own.grid":"Netlaadvermogen","own.meter":"Doel op de netmeter","own.in":"{p} teruglevering","own.out":"{p} afname","hint.peaks":"aan, maar “Netladen begrenzen” en “Pieken afvlakken” staan allebei uit","hint.eig":"wacht: bij Eigen verbruik is een eigen doelwaarde ingesteld","hint.feed":"stopt al bij {start}, zoveel houdt “{name}” vast","hint.cal":"komt nooit aan de beurt: “{name}” houdt de batterij al vast vanaf {start}","hint.dur":"Tot {target} duurt het ongeveer {h} h, maar het maximum staat op {d} h. De batterij wordt dan niet tot het doel geladen.","fine.title":"Fijnafstelling","fine.load":"Automatisering wordt gelezen …","fine.none":"Geen passende automatisering gevonden. De fijnafstelling heeft de blueprints vanaf pakket 1.23.0 nodig.","fine.noforecast":"In de automatisering staat geen zonneverwachting – zonder die is er geen minimale verwachting.","fine.helper":"De helper {id} ontbreekt (tekst, hoogstens 120 tekens). Daarmee kun je de waarden hier wijzigen.","fine.long":"De helper {id} is te kort: {n} tekens nodig, {max} toegestaan. Zet de maximale lengte in HA op 120.","fine.foot":"De waarden van de automatisering gelden.","fine.changed":{"one":"{n} waarde wijkt af van de automatisering.","other":"{n} waarden wijken af van de automatisering."},"fine.reset":"Waarden van de automatisering gebruiken","fine.off":"uit","fine.never":"nooit","fine.hold.n":"Eerst uit het net tot het doel laden","fine.hold.n_sub":"Uit: alleen vasthouden wat al in de batterij zit","fine.hold.t":"Hoogstens vasthouden","fine.full.u":"Controletijd","fine.full.p":"Laadvermogen","fine.full.w":"Eindvermogen vanaf hoogste cel","fine.full.q":"Eindvermogen","fine.full.v":"Afbreken vanaf hoogste cel","fine.full.v_hint":"Niet onder 3,65 V: pas als een cel ongeveer 3,65 V bereikt, meldt het BMS “vol” en zet de laadtoestand op 100 %.","fine.full.h":"Max. duur","fine.full.n":"Nieuwe poging op zijn vroegst na","fine.res.a":"Verlagen vanaf … onder de reserve","fine.res.m":"Bevestigingstijd","fine.gr.u":"Stap 1 vanaf hoogste cel","fine.gr.p":"Stap 1 – vermogen","fine.gr.v":"Stap 2 vanaf hoogste cel","fine.gr.q":"Stap 2 – vermogen","fine.gr.m":"Melden als tot de max. duur minder over is dan","fine.dis.u":"Remmen onder (laagste cel)","fine.dis.s":"Alleen onder deze laadtoestand","fine.dis.l":"Eén keer helemaal leeg laten lopen elke","fine.cal.a":"Tijdvenster van","fine.cal.e":"tot","fine.cal.s":"Alleen onder deze laadtoestand","fine.cal.i":"Stroom per toren","fine.cal.i_hint":"Onder ongeveer 1,9 A herkent het BMS “rust” – laat wat marge.","fine.cal.f":"Doorgang klaar onder (laagste cel)","fine.cal.f_hint":"HVS 3,14 V, HVM 3,17 V.","fine.cal.t":"Pauze na een volledige doorgang","fine.feed_in.v":"Minimale verwachting voor morgen","d.rev":"Wat de automatiseringen de afgelopen dagen deden of met „Actief” gedaan zouden hebben. Tik op een regel om de functie te openen.","chk.off_w":"uit","chk.off":"Staat op „Uit” en registreert niets. Met „Observeren” zie je wat ze zou doen, zonder dat ze ingrijpt.","chk.bad_w":"controleren","chk.bad":{"one":"Waarschuwing op {n} dag. De meldingen hieronder tonen wat niet gelukt is.","other":"Waarschuwingen op {n} dagen. De meldingen hieronder tonen wat niet gelukt is."},"chk.acts_w":"grijpt in","chk.acts":{"one":"Greep in op {n} dag. De punten in de grafiek tonen wanneer.","other":"Greep in op {n} dagen. De punten in de grafiek tonen wanneer."},"chk.ready_w":"gereed","chk.ready":"Actief. In deze periode was geen ingreep nodig.","chk.decide_w":"beslissen","chk.decide":{"one":"Zou op {n} dag hebben ingegrepen. De grafiek toont wanneer. „Actief” of „Uit”? Dat beslis jij.","other":"Zou op {n} dagen hebben ingegrepen. De grafiek toont wanneer. „Actief” of „Uit”? Dat beslis jij."},"chk.collect_w":"verzamelt nog","chk.collect":{"one":"Zou op {n} dag hebben ingegrepen, maar observeert pas sinds {since}. Een paar dagen meer laten zien of dat vaker gebeurt.","other":"Zou op {n} dagen hebben ingegrepen, maar observeert pas sinds {since}. Een paar dagen meer laten zien of dat vaker gebeurt."},"chk.wait_w":"wacht","chk.wait":"Observeert. Tot nu toe geen passend geval.","chk.c_e":"waarschuwing","chk.c_g":"ingegrepen","chk.c_w":"zou hebben ingegrepen","chk.c_o":"uit","chk.c_n":"geen gegevens","chk.c_none":"niets","chk.k_w":"zou hebben (Observeren)","chk.k_g":"ingegrepen","chk.k_e":"waarschuwing","chk.k_o":"uit","chk.sum_on":{"one":"{n} actief","other":"{n} actief"},"chk.sum_obs":{"one":"{n} observeert","other":"{n} observeren"},"chk.sum_off":{"one":"{n} uit","other":"{n} uit"},"chk.sum_dec":{"one":"{n} te beslissen","other":"{n} te beslissen"},"chk.sum_bad":{"one":"{n} te controleren","other":"{n} te controleren"},"chk.graph":"Laadtoestand en reserve van de afgelopen 7 dagen met de meldingen van de automatisering","chk.loading":"Geschiedenis wordt geladen …","chk.nohist":"Geen geschiedenis van de laadtoestand gevonden.","chk.l_soc":"Laadtoestand","chk.l_res":"Noodstroomreserve","chk.l_would":"Reserve bij „Actief”","own.mode":"Besturingsmodus","own.free":"Omvormer zelf","own.base":"Basiswaarde","own.hand":"met de hand","own.idle":"laadt niet uit het net","own.ext":"van buitenaf, niet door deze kaart","own.ext_v":"gewijzigd","own.lock":"Laadblokkade","own.lock_v":"Laden geblokkeerd","own.backup_v":"Noodstroom","fp.title":"Tijdlijn","fp.view":"Bekijken","fp.plan":"Laden & vasthouden plannen","fp.handle":"Doel en vasthouden tot","fp.go":"Plan starten","fp.no":"Verwerpen","fp.note":"Doel, vermogen, maximale duur en „Vasthouden tot” worden overgenomen zoals met de schuifregelaars. Er wordt pas gestart na bevestiging.","fp.until":"tot {t}","fp.hint_drag":"Sleep het punt of tik in de grafiek: hoger = meer laden, verder naar rechts = langer vasthouden.","fp.busy":"{name} loopt. Plannen kan weer als er niets laadt of vasthoudt.","fp.nofc":"Zonder verbruiksprofiel en zonneverwachting toont de grafiek alleen het verloop.","fp.kwh":"uit het net","fp.dur":"Duur","fp.reach":"Doel bereikt","fp.maxdur":"Maximale duur","fp.cost":"Kosten (huidige prijs)","fp.after":"daarna gaat hij mee tot","fp.v_dur":"{h} bij {p}","fp.v_reach":"om {t}","fp.v_stop":"niet helemaal, laden stopt {t}","fp.v_cost":"ca. {c}","fp.v_nocharge":"niets, houdt {r} vast","fp.v_far":"na {t}","fp.v_sun":"de zon ({t})","fp.dur_short":"Bij {p} duurt laden tot {target} ongeveer {h} h, maar de maximale duur gaat maar tot {d} h. De batterij houdt dan het bereikte niveau vast.","fp.soon":"Binnenkort","fp.n_hold":"Laden & vasthouden stopt, de reserve gaat terug","fp.n_charge":"Laden uit net stopt uiterlijk","fp.n_zp":"Tijdschema start Laden & vasthouden","fp.n_full":"Volledig laden aan de beurt (laadt de nacht erna)","fp.n_full_rem":"Volledig laden aan de beurt (alleen herinnering)","fp.n_sun":"De zon dekt het verbruik weer","fp.n_res":"De batterij bereikt de reserve","fp.est":"verwachting","fp.aria":"Laadtoestand van de afgelopen 12 en de komende 24 uur","fp.res":"Reserve {r}","fp.now":"nu","fp.l_soc":"Laadtoestand","fp.l_fc":"Verwachting","fp.l_plan":"jouw plan","fp.l_run":"loopt nu","fp.l_res":"Reserve","fp.l_pv":"Zon (verwachting)","fp.setting":"Waarden van de tijdlijn worden overgenomen …","fp.not_set":"De waarden van de tijdlijn kwamen niet aan. Controleer doel, vermogen, maximale duur en „Vasthouden tot”.","btn.close":"Sluiten","full.skip":"Vannacht overslaan","full.unskip":"Toch niet overslaan","full.skip_until":"overgeslagen tot {t}","full.skip_hint":"De volgende controletijd vervalt, daarna zoals ingesteld.","full.st_due_skip":"laatst vol {ago} ({date}) · aan de beurt – overgeslagen tot {t}","fp.n_full_skip":"Volledig laden niet meer overgeslagen","full.skip_after":"Daarna weer zoals ingesteld.","winter.title":"Winterbescherming","winter.confirm":"Actief: is de batterij bijna leeg en blijft de laagste cel vele uren onder de drempel, dan start HA „Laden & vasthouden”: uit het net tot het doel laden en een tijd lang vasthouden. Of dat de zwakke cel helpt, is niet bewezen. Inschakelen?","winter.st_ready":"gereed · laagste cel {cell} · laadt tot {target} als die {h} h onder {u} blijft en de batterij hoogstens {soc} heeft","winter.st_count":"laagste cel sinds {since} onder {u} · laadt om {at} tot {target}","winter.st_would":"laagste cel sinds {since} onder {u} · zou om {at} tot {target} hebben geladen","winter.st_run":"heeft Laden & vasthouden gestart · houdt {target} vast tot {to}","winter.st_skip":"slaat over: {why}","winter.why_backup":"stroomstoring gedetecteerd","winter.why_cal":"de kalibratiehulp grijpt in","d.winter":"Laadt kort bij uit het net als de zwakste cel bij een bijna lege batterij lang laag blijft.","fine.winter.u":"Laagste cel onder","fine.winter.s":"Alleen tot laadtoestand","fine.winter.h":"Zo lang laag","fine.winter.z":"Laden tot","fine.winter.d":"Daarna vasthouden"}
};
// I18N-END
// Sprache: Konfiguration `language` (auto = HA), sonst hass.locale.language; Grundsprache; unbekannt → de; qps = Prüfsprache
function aksLang(config, hass) {
  const want = String((config && config.language && config.language !== "auto" ? config.language
    : hass && ((hass.locale && hass.locale.language) || hass.language)) || "de").toLowerCase();
  const base = want.split(/[-_]/)[0];
  return base === "qps" ? "qps" : AKS_I18N[base] ? base : "de";
}
function aksT(lang, key, vars) {
  let v = (AKS_I18N[lang] && AKS_I18N[lang][key]) ?? AKS_I18N.de[key];
  if (v == null) return key;
  if (typeof v === "object") {
    let cat = "other";
    try { cat = new Intl.PluralRules(lang === "qps" ? "de" : lang).select(Number(vars && vars.n)); } catch (e) { /* egal */ }
    v = v[cat] ?? v.other;
  }
  const s = String(v).replace(/\{(\w+)\}/g, (m, k) => (vars && vars[k] != null ? vars[k] : m));
  return lang === "qps" ? `⟦${s}⟧` : s;
}

class AkkuSteuerungCard extends HTMLElement {
  // „Karte hinzufügen“: gleich mit den Helfern aus fronius-gen24/akku_steuerung_helfer.yaml (deutsche und englische Datei
  // haben dieselben IDs) – mit mode_entity allein fehlten Regler, Ladestand und Lade-Bremse. Die Lade-Bremse nur, wenn ihr
  // Helfer existiert (ohne hass: immer). Nicht eingetragen: capacity_kwh (kommt aus byd_hvs), reset_script (nur selbst angelegt)
  static getStubConfig(hass) {
    const c = { mode_entity: "input_select.akku_modus", power_entity: "input_number.akku_ladeleistung", target_entity: "input_number.akku_ziel_ladestand",
      duration_entity: "input_number.akku_hochstdauer", end_entity: "input_datetime.akku_steuerung_ende", soc_entity: "sensor.byd_state_of_charge" };
    if (!(hass && hass.states) || hass.states["input_select.akku_lade_bremse"]) c.brake = true;
    return { ...c, modes: ["Automatik", "Laden aus Netz"], compact: true };
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._pending = null; // Modus, der auf Bestätigung wartet
  }

  setConfig(config) {
    const c = { ...config };
    if (!c.mode_entity) throw new Error("mode_entity fehlt");
    c.max_power_w = Number(c.max_power_w) || 12800;
    // welche Modi als Knöpfe erscheinen (z. B. ohne „Entladen“, solange der Wechselrichter es nicht annimmt)
    c.modes = Array.isArray(c.modes) && c.modes.length ? c.modes : AKS_MODES.map(([v]) => v);
    c.layout = ["page", "now"].includes(c.layout) ? c.layout : null; // page = Seite „Steuerung“, now = nur, was gerade passiert (Knöpfe führen zum Reiter `page`, Standard steuerung)
    if (c.layout) c.compact = false;
    c.colors = { battery: "#14A38B", grid: "#5B5FD6", pv: "#E8A21A", ...(c.colors || {}) };
    c.brake = c.brake === true ? { ...AKS_BRAKE } : c.brake && typeof c.brake === "object" ? { ...AKS_BRAKE, ...c.brake } : null;
    // Eingriffs-Merker der Lade-Bremse (auch ohne brake-Teil: damit ihr Eingriff nicht als „von außen gesteuert“ gilt)
    c.brake_active_entity = c.brake_active_entity || (c.brake ? c.brake.active : AKS_BRAKE.active);
    if (c.brake) c.brake.cal = c.brake.calibration === false ? null : { ...AKS_CAL, ...(c.brake.calibration && typeof c.brake.calibration === "object" ? c.brake.calibration : {}) };
    // Eingriffs-Merker der Kalibrierhilfe: ihr begrenztes Entladen gilt ebenfalls nicht als „von außen gesteuert“
    c.cal_active_entity = c.cal_active_entity || (c.brake && c.brake.cal ? c.brake.cal.active : AKS_CAL.active);
    if (c.brake) c.brake.dis = c.brake.discharge === false ? null : { ...AKS_DIS, ...(c.brake.discharge && typeof c.brake.discharge === "object" ? c.brake.discharge : {}) };
    if (c.brake) c.brake.gr = c.brake.grid === false ? null : { ...AKS_GRID, ...(c.brake.grid && typeof c.brake.grid === "object" ? c.brake.grid : {}) };
    c.hold = c.hold === false ? null : { ...AKS_HOLD, ...(c.hold && typeof c.hold === "object" ? c.hold : {}) };
    c.full = c.full === false ? null : { ...AKS_FULL, ...(c.full && typeof c.full === "object" ? c.full : {}) };
    c.reserve_follow = c.reserve_follow === false ? null : { ...AKS_RES, ...(c.reserve_follow && typeof c.reserve_follow === "object" ? c.reserve_follow : {}) };
    c.schedule = c.schedule === false ? null : { ...AKS_PLAN, ...(c.schedule && typeof c.schedule === "object" ? c.schedule : {}) };
    c.peaks = c.peaks === false ? null : { ...AKS_PEAK, ...(c.peaks && typeof c.peaks === "object" ? c.peaks : {}) };
    c.feed_in = c.feed_in === false ? null : { ...AKS_FEED, ...(c.feed_in && typeof c.feed_in === "object" ? c.feed_in : {}) };
    c.winter = c.winter === false ? null : { ...AKS_WIN, ...(c.winter && typeof c.winter === "object" ? c.winter : {}) };
    const sc = c.self_consumption === undefined ? !!(c.compact || c.layout) : c.self_consumption; // Standard wie der Rückblick nur in der Kompaktansicht
    c.self_consumption = sc ? { ...(typeof sc === "object" ? sc : {}) } : null;
    // Rückblick: Standard nur in der Kompaktansicht (Energiefluss-Popup u. a. bleiben unverändert)
    const rv = c.review === undefined ? !!(c.compact || c.layout === "page") : c.review;
    c.review = rv ? { days: Math.max(1, Math.min(60, Math.round(Number(rv.days)) || 10)) } : null;
    this._config = c;
    this._build();
  }

  set hass(hass) {
    this._hass = hass;
    this._nightLoad(); // „reicht bis“ genauer (lädt höchstens alle 30 min, im Hintergrund)
    // Sprache erst mit hass bekannt: bei Wechsel (auch beim ersten Mal) neu beschriften
    const lng = aksLang(this._config, hass);
    const cal = this._hasCal(), dis = this._hasDis(), gr = this._hasGrid(), hold = this._hasHold(), full = this._hasFull(), res = this._hasRes(), zp = this._hasPlan(), eig = !!this._eigEnt("mode"), xs = this._xList().join();
    if (lng !== this._lng || cal !== this._cal || dis !== this._dis || gr !== this._gr || hold !== this._hold || full !== this._full || res !== this._res || zp !== this._zp || eig !== this._eig || xs !== this._xs) { this._lng = lng; this._cal = cal; this._dis = dis; this._gr = gr; this._hold = hold; this._full = full; this._res = res; this._zp = zp; this._eig = eig; this._xs = xs; this._build(); return; }
    this._update();
  }
  // Vollladen-Wächter nur zeigen, wenn sein Stufen-Helfer in HA existiert
  _hasFull() { const f = this._config && this._config.full; return !!(f && this._hass && this._hass.states && this._hass.states[f.mode]); }
  // Reserve nachführen nur zeigen, wenn sein Stufen-Helfer in HA existiert
  _hasRes() { const f = this._config && this._config.reserve_follow; return !!(f && this._hass && this._hass.states && this._hass.states[f.mode]); }
  // Zeitplan nur zeigen, wenn sein Stufen-Helfer in HA existiert
  _hasPlan() { const f = this._config && this._config.schedule; return !!(f && this._hass && this._hass.states && this._hass.states[f.mode]); }
  // Lastspitzen und Einspeisen: die Teile, deren Stufen-Helfer in HA existiert
  _xList() { return ["peaks", "feed_in", "winter"].filter((k) => this._config && this._config[k] && this._hass && this._hass.states && this._hass.states[this._config[k].mode]); }
  // Eigenverbrauch: Auswahl und Zielwert von fronius_modbus, aus der Konfiguration oder gesucht (höchstens alle 30 s neu)
  _eigEnt(kind) {
    const k = this._config && this._config.self_consumption;
    if (!k || !this._hass || !this._hass.states) return null;
    if (k[kind]) return this._hass.states[k[kind]] ? k[kind] : null;
    const f = (this._eigFound = this._eigFound || {});
    if (!f[kind] || (!f[kind].id && Date.now() - f[kind].at > 30e3)) {
      const re = kind === "mode" ? /^select\..*(eigenverbrauchs_optimierung|self_consumption_optimisation)$/ : /^number\..*(ziel_einspeisung|target_feed_in)$/;
      f[kind] = { id: Object.keys(this._hass.states).find((id) => re.test(id)) || null, at: Date.now() };
    }
    return f[kind].id;
  }
  // Laden & Halten nur zeigen, wenn sein Schalter-Helfer in HA existiert
  _hasHold() { const h = this._config && this._config.hold; return !!(h && this._hass && this._hass.states && this._hass.states[h.switch]); }
  // Notstromreserve bzw. Notstrom-Sensor: aus der Konfiguration oder gesucht (einmal je Karte)
  _holdEnt(kind) {
    const h = this._config.hold;
    if (h[kind]) return h[kind];
    // gefunden: merken; nicht gefunden: höchstens alle 30 s neu suchen (Integration lädt evtl. erst später)
    this._holdFound = this._holdFound || {};
    const f = this._holdFound[kind];
    if ((!f || (!f.id && Date.now() - f.at > 30e3)) && this._hass) {
      const re = kind === "reserve" ? /^number\..*(notstromreserve|backup_reserve)$/ : /^binary_sensor\..*(backup_modus|backup_mode)$/;
      this._holdFound[kind] = { id: Object.keys(this._hass.states).find((id) => re.test(id)) || null, at: Date.now() };
    }
    return this._holdFound[kind].id;
  }
  _t(key, vars) { return aksT(this._lng || "de", key, vars); }
  // Kalibrierhilfe nur zeigen, wenn ihr Helfer in HA existiert
  _hasCal() { const k = this._config && this._config.brake && this._config.brake.cal; return !!(k && this._hass && this._hass.states && this._hass.states[k.mode]); }
  // Entlade-Bremse nur zeigen, wenn ihr Helfer in HA existiert
  _hasDis() { const k = this._config && this._config.brake && this._config.brake.dis; return !!(k && this._hass && this._hass.states && this._hass.states[k.mode]); }
  // Sanftes Netzladen nur zeigen, wenn sein Helfer in HA existiert
  _hasGrid() { const k = this._config && this._config.brake && this._config.brake.gr; return !!(k && this._hass && this._hass.states && this._hass.states[k.mode]); }
  // Anzeige eines Helfer-Werts (Modus/Stufe); unbekannte Werte unverändert
  _tv(prefix, v) { return AKS_I18N.de && AKS_I18N.de[prefix + v] != null ? this._t(prefix + v) : v; }

  getCardSize() { return 6; }
  getGridOptions() { return { columns: 6, min_columns: 4, rows: "auto" }; }

  _s(id) { return id && this._hass ? this._hass.states[id] : undefined; }
  _v(id) { const s = this._s(id); const v = s ? parseFloat(s.state) : NaN; return isFinite(v) ? v : null; }
  _lang() { return (this._hass && ((this._hass.locale && this._hass.locale.language) || this._hass.language)) || "de"; }
  // Ladestand oben groß: soc_decimals Nachkommastellen (0–2, Standard 0), volle 100 % ohne Kommastelle
  _socTxt(v) {
    const n = this._config.soc_decimals == null ? NaN : Number(this._config.soc_decimals);
    let d = Number.isFinite(n) ? Math.max(0, Math.min(2, Math.round(n))) : 0;
    if (Number(Number(v).toFixed(d)) >= 100) d = 0;
    return Number(v).toLocaleString(this._lang(), { minimumFractionDigits: d, maximumFractionDigits: d });
  }
  _kw(w) { return Math.abs(w) < 1000 ? `${Math.round(w)} W` : `${(w / 1000).toLocaleString(this._lang(), { minimumFractionDigits: 1, maximumFractionDigits: 2 })} kW`; }
  // Nennkapazität in kWh: aus der Konfiguration oder aus Typ × Module × Türme der Integration byd_hvs
  _capKwh() {
    if (this._config.c_rate === false) return null;
    return this._capAll();
  }
  // Nennkapazität: capacity_kwh oder aus Typ × Module × Türme (byd_hvs)
  _capAll() {
    const c = this._config;
    if (Number(c.capacity_kwh) > 0) return Number(c.capacity_kwh);
    const typ = (this._s("sensor.byd_battery_type") || {}).state, m = this._v("sensor.byd_modules"), t = this._v("sensor.byd_towers") || 1;
    return AKS_KWH[typ] && m > 0 ? AKS_KWH[typ] * m * t : null;
  }
  // geschätzte Uhrzeit wie im Energiefluss: Laden → „voll ~hh:mm“ (bei „Laden aus Netz“ bis zum Ziel),
  // Entladen → „reicht bis ~hh:mm“ (bis zur Reserve; bei „Entladen“ bis zum Ziel)
  _etaTxt(chg, dis, soc, mode) {
    const c = this._config, cap = this._capAll();
    if (c.eta === false || soc == null || !cap) return "";
    const clock = (h) => (isFinite(h) && h > 0 && h <= 36 ? this._time(Date.now() + h * 3600e3) : "");
    const tgt = this._v(c.target_entity), wh = cap * 1000;
    if (chg > 30) {
      if (mode === "Laden aus Netz" && tgt != null && tgt > soc && tgt < 100) { const t = clock(((tgt - soc) / 100) * wh / chg); return t ? this._t("eta.target", { target: Math.round(tgt), time: t }) : ""; }
      const t = clock(((100 - soc) / 100) * wh / chg);
      return t ? this._t("eta.full", { time: t }) : "";
    }
    if (dis > 30) {
      if (mode === "Entladen" && tgt != null && tgt < soc) { const t = clock(((soc - tgt) / 100) * wh / dis); return t ? this._t("eta.target", { target: Math.round(tgt), time: t }) : ""; }
      const rv = this._v(c.reserve_entity), res = rv != null ? rv : Number(c.reserve) >= 0 && c.reserve !== "" && c.reserve != null ? Number(c.reserve) : 5;
      const N = soc > res ? this._nightSim(soc, res, dis) : null;
      if (N) { const tt = this._time(N.t); return N.sun ? this._t("eta.sun", { time: tt, soc: Math.max(res, Math.round(N.soc)) }) : this._t("eta.reserve", { time: tt }); }
      const t = soc > res ? clock(((soc - res) / 100) * wh / dis) : "";
      return t ? this._t("eta.reserve", { time: t }) : "";
    }
    return "";
  }
  /* ---------- Kompaktansicht: Chips der Automatiken ---------- */
  _renderChips(mode) {
    const c = this._config, box = this.shadowRoot.querySelector(".chips");
    if (!box) return;
    const st = (id) => (this._s(id) || {}).state, on = (id) => st(id) === "on", L = [];
    const stage = (v) => (v == null ? "–" : this._tv("stage.", v));
    // Rückblick zuerst: Zeitraum, bei Warnungen deren Zahl (rot)
    if (c.review && this._rvDefs().length) { const w = this._rvWarn || 0; L.push({ sec: "rev", t: this._t("rev.title"), v: w ? "⚠ " + this._t("rev.warn", { n: w }) : this._t("rev.chip", { n: c.review.days }), warn: w > 0 }); }
    if (this._zp) { const k = st(c.schedule.mode), z = this._zpState(); L.push({ sec: "zp", t: this._t("zp.title"), v: k !== "Aktiv" ? stage(k) : z.s === "run" ? this._t("chip.on") : z.from ? this._time(z.from) : "–", act: k === "Aktiv" && z.s === "run", off: k === "Aus" }); }
    if (this._hold) L.push({ sec: "hold", t: this._t("hold.title"), v: on(c.hold.switch) ? this._t("chip.on") : this._t("chip.off"), act: on(c.hold.switch), off: !on(c.hold.switch) });
    if (this._full) L.push({ sec: "full", t: this._t("full.title"), v: stage(st(c.full.mode)), act: on(c.full.active), off: st(c.full.mode) === "Aus" });
    if (this._res) L.push({ sec: "res", t: this._t("res.title"), v: stage(st(c.reserve_follow.mode)), off: st(c.reserve_follow.mode) === "Aus" });
    if (c.brake) {
      const b = c.brake;
      L.push({ sec: "brk", t: this._t("brake.title"), v: stage(st(b.mode)), act: on(b.active), off: st(b.mode) === "Aus" });
      if (this._gr && b.gr) L.push({ sec: "bgrid", t: this._t("grid.title"), v: stage(st(b.gr.mode)), act: mode === "Laden aus Netz" && st(b.gr.mode) === "Aktiv", off: st(b.gr.mode) === "Aus" });
      if (this._cal && b.cal) L.push({ sec: "bcal:not(.bgrid):not(.bdis)", t: this._t("cal.title"), v: stage(st(b.cal.mode)), act: on(b.cal.active), off: st(b.cal.mode) === "Aus" });
      if (this._dis && b.dis) L.push({ sec: "bdis", t: this._t("dis.title"), v: stage(st(b.dis.mode)), act: on(b.dis.active), off: st(b.dis.mode) === "Aus" });
    }
    for (const k of this._xList()) {
      const sx = st(c[k].mode), w = this._xMemo(k), z = k === "feed_in" && sx === "Aktiv" ? this._feedState() : {}, P = k === "peaks" && this._peak();
      L.push({ sec: "x-" + k, t: this._t(`${k}.title`), v: P ? this._kwh1(P.kw) : sx !== "Aktiv" || k === "peaks" ? stage(sx) : (k === "winter" ? this._running(k) : w > 0) ? this._t("chip.on") : z.from && z.from - Date.now() < 864e5 ? this._time(z.from) : stage(sx),
        act: k === "peaks" ? w < 0 : k === "winter" ? this._running(k) : w > 0, off: sx === "Aus" });
    }
    if (this._eig) { const m = st(this._eigEnt("mode")), by = this._eigBy(); L.push({ sec: "eig", t: this._t("eig.title"), v: m === "auto" ? this._t("eig.auto") : by || (m === "manual" ? this._eigTxt() : "–") }); }
    const esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
    const html = L.map((x) => `<button data-sec="${x.sec}" class="${x.warn ? "warn" : x.act ? "act" : x.off ? "off" : ""}">${esc(x.t)}: <b>${esc(x.v)}</b></button>`).join("");
    if (box.innerHTML !== html) box.innerHTML = html;
    box.hidden = !L.length;
  }
  /* ---------- „Reicht der Akku heute Nacht?“: Verbrauch je Stunde + Solarprognose ---------- */
  // Lädt alle 30 min: Verbrauch je Stunde der letzten 14 Tage (Median je Uhrzeit, Verbrauch = PV + Bezug + Entladung −
  // Einspeisung − Ladung), den Ladestand dazu (kWh je 100 % aus Stunden ohne PV und ohne Laden) und die Solarprognose.
  async _nightLoad() {
    const c = this._config, h = this._hass;
    if (c.eta === false || c.night === false || !h || !h.callWS || this._ntBusy || (this._nt && Date.now() - this._nt.at < 1800e3)) return;
    this._ntBusy = true;
    let nt = null;
    try {
      const prefs = await h.callWS({ type: "energy/get_prefs" });
      const gs = (prefs.energy_sources || []).find((s) => s.type === "grid"), gf = gs && ((gs.flow_from || [])[0] || gs);
      this._priceSrc = gf ? (gf.number_energy_price != null ? { n: Number(gf.number_energy_price) } : gf.entity_energy_price ? { id: gf.entity_energy_price } : null) : null;
      const ids = { pv: [], imp: [], exp: [], bin: [], bout: [], fc: [] };
      for (const s of prefs.energy_sources || []) {
        if (s.type === "solar" && s.stat_energy_from) { ids.pv.push(s.stat_energy_from); (s.config_entry_solar_forecast || []).forEach((f) => { if (!ids.fc.includes(f)) ids.fc.push(f); }); }
        if (s.type === "battery") { if (s.stat_energy_from) ids.bout.push(s.stat_energy_from); if (s.stat_energy_to) ids.bin.push(s.stat_energy_to); }
        if (s.type === "grid") {
          if (s.stat_energy_from) ids.imp.push(s.stat_energy_from);
          if (s.stat_energy_to) ids.exp.push(s.stat_energy_to);
          (s.flow_from || []).forEach((f) => ids.imp.push(f.stat_energy_from)); (s.flow_to || []).forEach((f) => ids.exp.push(f.stat_energy_to));
        }
      }
      if (ids.imp.length && ids.fc.length) {
        const now = Date.now(), from = new Date(now - 14 * 86400e3); from.setMinutes(0, 0, 0);
        const all = [...new Set([...ids.pv, ...ids.imp, ...ids.exp, ...ids.bin, ...ids.bout])];
        const [st, sc, fc] = await Promise.all([
          h.callWS({ type: "recorder/statistics_during_period", start_time: from.toISOString(), period: "hour", statistic_ids: all, types: ["change"], units: { energy: "kWh" } }),
          h.callWS({ type: "recorder/statistics_during_period", start_time: from.toISOString(), period: "hour", statistic_ids: [c.soc_entity], types: ["mean"] }),
          h.callWS({ type: "energy/solar_forecast" }),
        ]);
        const H = new Map(), add = (list, k) => { for (const id of list) for (const r of st[id] || []) { const x = H.get(r.start) || { pv: 0, imp: 0, exp: 0, bin: 0, bout: 0 }; x[k] += Math.max(0, r.change || 0); H.set(r.start, x); } };
        add(ids.pv, "pv"); add(ids.imp, "imp"); add(ids.exp, "exp"); add(ids.bin, "bin"); add(ids.bout, "bout");
        const soc = new Map((sc[c.soc_entity] || []).filter((r) => r.mean != null).map((r) => [r.start, r.mean]));
        const per = Array.from({ length: 24 }, () => []);
        let sl = 0, ss = 0;
        for (const [t, x] of H) {
          const load = Math.max(0, x.pv + x.imp + x.bout - x.exp - x.bin);
          per[new Date(t).getHours()].push(load);
          const a = soc.get(t), b = soc.get(t + 3600e3);
          // nur Stunden, in denen der Akku den Verbrauch wirklich deckt (nicht gehalten, Haus nicht aus dem Netz)
          if (x.pv < 0.01 && x.bin < 0.01 && load > 0.1 && x.bout >= 0.8 * load && a != null && b != null && a > b && b > 10) { sl += load; ss += a - b; }
        }
        const med = (v) => { const s = [...v].sort((p, q) => p - q), n = s.length; return n ? (n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2) : null; };
        const prof = per.map(med);
        // Solarprognose: Wh je Stunde (Schlüssel = Beginn), alle Prognosen der Energie-Einstellungen zusammen
        const f = Number(c.night && c.night.forecast_factor) > 0 ? Number(c.night.forecast_factor) : 1, pv = new Map();
        for (const id of ids.fc) for (const [k, wh] of Object.entries((fc[id] && fc[id].wh_hours) || {})) { const t = Math.floor(Date.parse(k) / 3600e3) * 3600e3; if (isFinite(t)) pv.set(t, (pv.get(t) || 0) + (Number(wh) || 0) * f / 1000); }
        const cap = this._capAll(), soh = this._v(c.soh_entity || "sensor.byd_state_of_health");
        const k100 = ss >= 20 ? (100 * sl) / ss : cap ? (cap * (soh > 0 && soh <= 100 ? soh : 100)) / 100 : null;
        if (prof.every((v) => v != null) && pv.size && k100) nt = { prof, pv, k100 };
      }
    } catch (e) { /* ohne Statistik bzw. Prognose: wie bisher */ }
    this._nt = { ...(nt || {}), ok: !!nt, at: Date.now() };
    this._ntBusy = false;
    if (nt) this._update();
  }
  // Ladestand Stunde für Stunde fortschreiben: jetzt mit der aktuellen Entladeleistung, danach mit dem Verbrauchsprofil
  // minus Prognose. Ergebnis {t, sun:false} = Reserve erreicht, {t, sun:true, soc} = die PV deckt vorher den Verbrauch.
  _nightSim(soc, res, dis) {
    const N = this._nt;
    if (!N || !N.ok) return null;
    let t = Date.now(), x = soc, dark = false;   // „bis zur Sonne“ erst nach einer Stunde ohne PV (die Nacht)
    for (let i = 0; i < 40; i++) {
      const h0 = Math.floor(t / 3600e3) * 3600e3, end = h0 + 3600e3, dt = (end - t) / 3600e3;
      const pv = N.pv.get(h0) || 0, load = i === 0 ? dis / 1000 + pv : N.prof[new Date(h0).getHours()];
      const net = load - pv;                       // kW, die der Akku liefern muss (negativ = PV-Überschuss)
      if (pv < 0.05) dark = true;
      if (dark && pv > 0.05 && net <= 0.05) return { t, sun: true, soc: x };
      if (net > 0) {
        const drop = ((net * dt) / N.k100) * 100;
        if (x - drop <= res) return { t: t + ((x - res) / drop) * dt * 3600e3, sun: false };
        x -= drop;
      } else x = Math.min(100, x + ((-net * dt * 0.9) / N.k100) * 100); // tagsüber lädt der Überschuss nach
      t = end;
    }
    return null;
  }
  _c(w) { const cap = this._capKwh(); return cap ? Math.abs(w) / 1000 / cap : null; }
  _cTxt(x) { return `${x.toLocaleString(this._lang(), { minimumFractionDigits: 2, maximumFractionDigits: 2 })} C`; }
  // Leistung mit C-Rate in Klammern: „2,2 kW (0,17 C)“
  _kwc(w) { const x = this._c(w); return x == null ? this._kw(w) : `${this._kw(w)} (${this._cTxt(x)})`; }
  // Tooltip: Nennkapazität und Restkapazität (SoH)
  _cTip(w) {
    const cap = this._capKwh(); if (!cap) return "";
    const n = (v, d) => v.toLocaleString(this._lang(), { minimumFractionDigits: d, maximumFractionDigits: d });
    const soh = this._v(this._config.soh_entity || "sensor.byd_state_of_health");
    let t = this._t("ctip.nominal", { c: n(Math.abs(w) / 1000 / cap, 2), cap: n(cap, 1) });
    if (soh > 0 && soh <= 100) t += this._t("ctip.soh", { c: n(Math.abs(w) / 1000 / (cap * soh / 100), 2), cap: n(cap * soh / 100, 1), soh: Math.round(soh) });
    return t;
  }
  _time(ms) { return new Date(ms).toLocaleTimeString(this._lang(), { hour: "2-digit", minute: "2-digit" }); }

  _build() {
    const c = this._config;
    // die Abschnitte (Laden & Halten, Vollladen, Reserve, Bremsen); mit compact: true in einem Fenster „Automatiken“
    const secs = `${c.review ? `
      <div class="rev">
        <div class="bh"><span class="bt">${this._t("rev.title")}</span><span class="rvsub">${this._t("rev.sub", { n: c.review.days })}</span></div>
        <div class="rvl"></div>
      </div>` : ""}${this._zp ? `
      <div class="zp">
        <div class="bh"><span class="bt">${this._t("zp.title")}</span><div class="zseg" role="group" aria-label="${this._t("zp.title")}"></div></div>
        <div class="zst"></div>
        <div class="zconfirm" hidden><p>${this._t("zp.confirm")}</p><div class="btns"><button class="zgo">${this._t("brake.activate")}</button><button class="zno">${this._t("btn.cancel")}</button></div></div>
        <div class="zbox"></div>
        <button class="zadd">+ ${this._t("zp.add")}</button>
        <div class="zed" hidden>
          <div class="zf"><label>${this._t("zp.from")}<input type="time" class="za"></label><label>${this._t("zp.to")}<input type="time" class="zb"></label></div>
          <div class="zd" role="group" aria-label="${this._t("zp.days")}">${[1, 2, 3, 4, 5, 6, 7].map((d) => `<button data-d="${d}">${this._wd(d)}</button>`).join("")}</div>
          <div class="zm" role="group"><button data-m="1">${this._t("zp.charge")}</button><button data-m="">${this._t("zp.hold")}</button></div>
          <label class="sl ztg"><span class="sn">${this._t("sl.target")}</span><input type="range" min="10" max="100" step="5"><span class="sv"></span></label>
          <div class="zhint"></div>
          <div class="btns"><button class="zok">${this._t("zp.save")}</button><button class="zdel">${this._t("zp.del")}</button><button class="zx">${this._t("btn.cancel")}</button></div>
        </div>
      </div>` : ""}${this._hold ? `
      <div class="hold">
        <div class="bh"><span class="bt">${this._t("hold.title")}</span><button class="hbtn"></button></div>
        <div class="hst"></div>
        <div class="hrow"><span class="hn">${this._t("hold.until")}</span><input type="datetime-local" class="hin"><span class="hq">${[6, 12, 24].map((h) => `<button data-h="${h}">${this._t("hold.plus", { h })}</button>`).join("")}</span></div>
        <div class="hconfirm" hidden><p></p><div class="warn" hidden></div><div class="btns"><button class="hgo">${this._t("btn.start")}</button><button class="hno">${this._t("btn.cancel")}</button></div></div>
      </div>` : ""}
      ${this._full ? `<div class="full">
        <div class="bh"><span class="ct">${this._t("full.title")}</span><div class="fseg" role="group" aria-label="${this._t("full.title")}"></div></div>
        <div class="fst"></div>
        <div class="fskip" hidden><button class="hbtn fskb"></button><span class="fskt"></span></div>
        <div class="fconfirm" hidden><p></p><div class="btns"><button class="fgo">${this._t("brake.activate")}</button><button class="fno">${this._t("btn.cancel")}</button></div></div>
      </div>` : ""}${this._res ? `
      <div class="res">
        <div class="bh"><span class="ct">${this._t("res.title")}</span><div class="rseg" role="group" aria-label="${this._t("res.title")}"></div></div>
        <div class="rst"></div>
        <div class="rsliders"></div>
        <div class="rconfirm" hidden><p>${this._t("res.confirm")}</p><div class="btns"><button class="rgo">${this._t("brake.activate")}</button><button class="rno">${this._t("btn.cancel")}</button></div></div>
      </div>` : ""}
      ${c.brake ? `<div class="brk">
        <div class="bh"><span class="bt">${this._t("brake.title")}</span><div class="bseg" role="group" aria-label="${this._t("brake.title")}"></div></div>
        <div class="bst"></div>
        <div class="bconfirm" hidden><p>${this._t("brake.confirm")}</p><div class="btns"><button class="bgo">${this._t("brake.activate")}</button><button class="bno">${this._t("btn.cancel")}</button></div></div>
        <div class="bsliders"></div>${this._gr ? `
        <div class="bcal bgrid">
          <div class="bh"><span class="ct">${this._t("grid.title")}</span><div class="cseg gseg" role="group" aria-label="${this._t("grid.title")}"></div></div>
          <div class="cst gst"></div>
          <div class="cconfirm gconfirm" hidden><p>${this._t("grid.confirm")}</p><div class="btns"><button class="cgo ggo">${this._t("brake.activate")}</button><button class="gno">${this._t("btn.cancel")}</button></div></div>
        </div>` : ""}${this._cal ? `
        <div class="bcal">
          <div class="bh"><span class="ct">${this._t("cal.title")}</span><div class="cseg" role="group" aria-label="${this._t("cal.title")}"></div></div>
          <div class="cst"></div>
          <div class="cconfirm" hidden><p>${this._t("cal.confirm")}</p><div class="btns"><button class="cgo">${this._t("brake.activate")}</button><button class="cno">${this._t("btn.cancel")}</button></div></div>
        </div>` : ""}${this._dis ? `
        <div class="bcal bdis">
          <div class="bh"><span class="ct">${this._t("dis.title")}</span><div class="cseg dseg" role="group" aria-label="${this._t("dis.title")}"></div></div>
          <div class="cst dst"></div>
          <div class="cconfirm dconfirm" hidden><p>${this._t("dis.confirm")}</p><div class="btns"><button class="cgo dgo">${this._t("brake.activate")}</button><button class="dno">${this._t("btn.cancel")}</button></div></div>
        </div>` : ""}
        <div class="blog"><div class="blh">${this._t("brake.log")}</div><div class="ble"></div></div>
      </div>` : ""}${this._xList().map((k) => this._xHtml(k)).join("")}${this._eig ? `
      <div class="eig">
        <div class="bh"><span class="bt">${this._t("eig.title")}</span><div class="eseg" role="group" aria-label="${this._t("eig.title")}"><button data-e="auto">${this._t("eig.auto")}</button><button data-e="manual">${this._t("eig.manual")}</button></div></div>
        <div class="est"></div>
        <label class="sl esl"><span class="sn">${this._t("eig.target")}</span><input type="range" min="0" max="200" step="10"><span class="sv"></span></label>
        <div class="econfirm" hidden><p>${this._t("eig.confirm")}</p><div class="btns"><button class="ego">${this._t("eig.set")}</button><button class="eno">${this._t("btn.cancel")}</button></div></div>
      </div>` : ""}`;
    this.shadowRoot.innerHTML = `<style>${AKS_CSS}</style><ha-card>
      <div class="head"><span class="title"></span><span class="chip"></span></div>
      <div class="soc"><div class="big"></div><div class="flow"></div></div>
      <div class="bar"><i></i></div>
      <div class="inv"></div>
      <div class="miss" hidden></div>
      <div class="seg" role="group" aria-label="${this._t("aria.mode")}"></div>
      <div class="confirm" hidden><p></p><div class="warn" hidden></div><div class="btns"><button class="go">${this._t("btn.start")}</button><button class="no">${this._t("btn.cancel")}</button></div></div>
      <div class="active" hidden><span></span><button class="stop">${this._t("btn.stop")}</button></div>
      <div class="sliders"></div>${c.compact ? `
      <div class="chips"></div>
      <dialog class="autd"><div class="adh"><span class="adt">${this._t("auto.title")}</span><button class="adx" aria-label="${this._t("auto.close")}">✕</button></div><div class="adb"><div class="adi">${secs}</div></div></dialog>` : secs}
      <div class="ro" hidden>${this._t("readonly")}</div>
    </ha-card>`;
    const r = this.shadowRoot;
    r.querySelector("ha-card").style.setProperty("--aks-bat", c.colors.battery);
    r.querySelector("ha-card").style.setProperty("--aks-grid", c.colors.grid);
    r.querySelector(".title").textContent = c.title === false ? "" : c.title || this._t("title"); // false: im Fenster der Akku-Zellen-Karte
    if (c.compact) {
      const d = r.querySelector(".autd");
      r.querySelector(".adx").addEventListener("click", () => d.close());
      d.addEventListener("click", (ev) => { if (ev.target === d) d.close(); });
      // Höhe festhalten: Safari und die HA-App rechnen beim Auffrischen kurz ohne die neuen Texte, das Fenster würde kürzer und die Ansicht spränge nach oben
      const ab = r.querySelector(".adb");
      if (this._adRo) this._adRo.disconnect();
      this._adRo = new ResizeObserver(([e]) => { ab.style.minHeight = `${e.contentRect.height}px`; });
      this._adRo.observe(ab.firstElementChild);
      r.querySelector(".chips").addEventListener("click", (ev) => {
        const b = ev.target.closest("[data-sec]");
        if (!b) return;
        if (!d.open) { d.showModal(); if (c.review) this._loadLog(true); }
        const el = d.querySelector("." + b.dataset.sec);
        if (el) el.scrollIntoView({ block: "start" });
      });
    }
    // Rückblick: Zeile antippen → zum Teil der Automatik; Meldung antippen → ganz zeigen
    const rvl = r.querySelector(".rvl");
    if (rvl) rvl.addEventListener("click", (ev) => {
      const m = ev.target.closest(".rvm");
      if (m) { m.classList.toggle("open"); return; }
      const row = ev.target.closest(".rvr[data-sec]");
      const el = row && r.querySelector("." + row.dataset.sec);
      if (el && c.layout) this._go(el.closest(".pp").dataset.fn);
      else if (el) el.scrollIntoView({ block: "start", behavior: "smooth" });
    });
    this._rvHtml = null;
    const seg = r.querySelector(".seg");
    seg.style.gridTemplateColumns = `repeat(${c.modes.length}, minmax(0, 1fr))`;
    for (const [val] of AKS_MODES.filter(([v]) => c.modes.includes(v))) {
      const b = document.createElement("button");
      b.textContent = this._tv("mode.", val); b.dataset.m = val;
      b.addEventListener("click", () => this._choose(val));
      seg.appendChild(b);
    }
    r.querySelector(".go").addEventListener("click", () => {
      const m = this._pending; this._pending = null;
      if (this._readOnly()) return this._update();
      if (m === "reset") { this._hass.callService("script", "turn_on", { entity_id: this._config.reset_script || "script.reset_charging" }); this._update(); return; }
      this._setMode(m);
    });
    r.querySelector(".no").addEventListener("click", () => { this._pending = null; this._update(); });
    r.querySelector(".stop").addEventListener("click", () => this._setMode("Automatik"));
    // Regler
    const sl = r.querySelector(".sliders");
    this._sliders = [];
    const add = (key, label, fmt, box = sl, ent = c) => {
      const id = ent[key];
      if (!id) return;
      const row = document.createElement("label");
      row.className = "sl";
      row.innerHTML = `<span class="sn"></span><input type="range"><span class="sv"></span>`;
      row.querySelector(".sn").textContent = label;
      const inp = row.querySelector("input");
      inp.addEventListener("input", () => { const sv = row.querySelector(".sv"); sv.textContent = fmt(+inp.value); if (fmt === this._kwcF) sv.title = this._cTip(+inp.value); this._dragging = true; this._renderConfirm(); });
      inp.addEventListener("change", () => {
        this._dragging = false;
        if (this._readOnly()) return this._update();
        this._hass.callService("input_number", "set_value", { entity_id: id, value: +inp.value });
      });
      box.appendChild(row);
      this._sliders.push({ id, inp, out: row.querySelector(".sv"), fmt, cr: fmt === this._kwcF });
    };
    this._kwcF = (v) => this._kwc(v);
    add("power_entity", this._t("sl.power"), this._kwcF);
    add("target_entity", this._t("sl.target"), (v) => `${Math.round(v)} %`);
    add("duration_entity", this._t(c.layout ? "own.charge" : "sl.duration"), (v) => `${Number(v).toLocaleString(this._lang(), { maximumFractionDigits: 2 })} h`);
    if (this._hold) {
      const h = c.hold, svc = (d, s, data) => { if (!this._readOnly()) this._hass.callService(d, s, data); };
      // „Halten bis“ setzen: Feld (datetime-local, Ortszeit) oder Schnellwahl +6/+12/+24 h (auf 15 min aufgerundet)
      const setUntil = (ms) => {
        const d = new Date(ms), p = (n) => String(n).padStart(2, "0");
        svc("input_datetime", "set_datetime", { entity_id: h.until, datetime: `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:00` });
      };
      r.querySelector(".hin").addEventListener("change", (e) => { const ms = Date.parse(e.target.value); if (isFinite(ms)) setUntil(ms); });
      r.querySelectorAll(".hq button").forEach((b) => b.addEventListener("click", () => setUntil(Math.ceil((Date.now() + +b.dataset.h * 3600e3) / 900e3) * 900e3)));
      r.querySelector(".hbtn").addEventListener("click", () => {
        if (this._readOnly()) return;
        if ((this._s(h.switch) || {}).state === "on") { this._hPending = false; svc("input_boolean", "turn_off", { entity_id: h.switch }); return; }
        this._hPending = !this._hPending; this._update();
      });
      r.querySelector(".hgo").addEventListener("click", () => { this._hPending = false; svc("input_boolean", "turn_on", { entity_id: h.switch }); this._update(); });
      r.querySelector(".hno").addEventListener("click", () => { this._hPending = false; this._update(); });
    }
    if (this._zp) {
      const seg7 = r.querySelector(".zseg");
      for (const val of ["Aus", "Nur beobachten", "Aktiv"]) { // Werte des Helfers – nur die Anzeige übersetzen
        const b = document.createElement("button");
        b.textContent = this._tv("stage.", val); b.dataset.f = val;
        b.addEventListener("click", () => this._choosePlan(val));
        seg7.appendChild(b);
      }
      r.querySelector(".zgo").addEventListener("click", () => { this._zPending = false; this._setPlanMode("Aktiv"); });
      r.querySelector(".zno").addEventListener("click", () => { this._zPending = false; this._update(); });
      this._zpEvents();
    }
    if (c.brake) {
      const bs = r.querySelector(".bsliders"), V = (v) => `${v.toLocaleString(this._lang(), { minimumFractionDigits: 3, maximumFractionDigits: 3 })} V`;
      add("start", this._t("sl.start"), V, bs, c.brake);
      add("release", this._t("sl.release"), V, bs, c.brake);
      add("min_power", this._t("sl.min"), this._kwcF, bs, c.brake);
      const seg2 = r.querySelector(".bseg");
      for (const val of ["Aus", "Nur beobachten", "Aktiv"]) { // Werte des Helfers – nur die Anzeige übersetzen
        const b = document.createElement("button");
        b.textContent = this._tv("stage.", val); b.dataset.b = val;
        b.addEventListener("click", () => this._chooseBrake(val));
        seg2.appendChild(b);
      }
      r.querySelector(".bgo").addEventListener("click", () => { this._bPending = false; this._setBrake("Aktiv"); });
      r.querySelector(".bno").addEventListener("click", () => { this._bPending = false; this._update(); });
      if (this._cal) {
        const seg3 = r.querySelector(".cseg:not(.dseg):not(.gseg)");
        for (const val of ["Aus", "Nur beobachten", "Aktiv"]) {
          const b = document.createElement("button");
          b.textContent = this._tv("stage.", val); b.dataset.k = val;
          b.addEventListener("click", () => this._chooseCal(val));
          seg3.appendChild(b);
        }
        r.querySelector(".bcal:not(.bdis):not(.bgrid) .cgo").addEventListener("click", () => { this._cPending = false; this._setCal("Aktiv"); });
        r.querySelector(".cno").addEventListener("click", () => { this._cPending = false; this._update(); });
      }
      if (this._gr) {
        const seg6 = r.querySelector(".gseg");
        for (const val of ["Aus", "Nur beobachten", "Aktiv"]) {
          const b = document.createElement("button");
          b.textContent = this._tv("stage.", val); b.dataset.k = val;
          b.addEventListener("click", () => this._chooseGrid(val));
          seg6.appendChild(b);
        }
        r.querySelector(".ggo").addEventListener("click", () => { this._gPending = false; this._setGrid("Aktiv"); });
        r.querySelector(".gno").addEventListener("click", () => { this._gPending = false; this._update(); });
      }
      if (this._dis) {
        const seg5 = r.querySelector(".dseg");
        for (const val of ["Aus", "Nur beobachten", "Aktiv"]) {
          const b = document.createElement("button");
          b.textContent = this._tv("stage.", val); b.dataset.k = val;
          b.addEventListener("click", () => this._chooseDis(val));
          seg5.appendChild(b);
        }
        r.querySelector(".dgo").addEventListener("click", () => { this._dPending = false; this._setDis("Aktiv"); });
        r.querySelector(".dno").addEventListener("click", () => { this._dPending = false; this._update(); });
      }
    }
    this._xList().forEach((k) => this._xEvents(k));
    if (this._eig) {
      const inp = r.querySelector(".esl input"), sv = r.querySelector(".esl .sv");
      r.querySelector(".eseg").addEventListener("click", (ev) => {
        const b = ev.target.closest("[data-e]"), cur = (this._s(this._eigEnt("mode")) || {}).state;
        if (!b || this._readOnly() || b.dataset.e === cur) return;
        this._ePending = b.dataset.e === "manual"; this._eWant = null;
        if (b.dataset.e === "auto") this._eigMode("auto"); else this._update();
      });
      inp.addEventListener("input", () => { this._eDrag = true; sv.textContent = `${inp.value} W`; });
      inp.addEventListener("change", () => {
        if (this._ePending) return; // gilt erst mit „Umstellen“
        this._eDrag = false;
        if (!this._readOnly()) this._hass.callService("number", "set_value", { entity_id: this._eigEnt("target"), value: +inp.value });
      });
      r.querySelector(".ego").addEventListener("click", () => { this._ePending = this._eDrag = false; this._eWant = { w: +inp.value, at: Date.now() }; this._eigMode("manual"); });
      r.querySelector(".eno").addEventListener("click", () => { this._ePending = this._eDrag = false; this._update(); });
      this._ePending = this._eDrag = false;
    }
    if (this._full) {
      const seg4 = r.querySelector(".fseg");
      for (const val of ["Aus", "Nur erinnern", "Aktiv"]) {
        const b = document.createElement("button");
        b.textContent = this._tv("stage.", val); b.dataset.f = val;
        b.addEventListener("click", () => this._chooseFull(val));
        seg4.appendChild(b);
      }
      r.querySelector(".fgo").addEventListener("click", () => { this._fPending = false; this._setFull("Aktiv"); });
      r.querySelector(".fno").addEventListener("click", () => { this._fPending = false; this._update(); });
      r.querySelector(".fskb").addEventListener("click", () => this._skipFull());
      if (c.layout && this._s(c.full.days)) {
        const fs = document.createElement("div"); fs.className = "fsliders"; r.querySelector(".full").append(fs);
        add("days", this._t("pg.days"), (n) => this._t("pg.day_n", { n: Math.round(n) }), fs, c.full);
      }
    }
    if (this._res) {
      const k = c.reserve_follow, segR = r.querySelector(".rseg"), pct = (v) => `${Math.round(v)} %`;
      for (const val of ["Aus", "Nur beobachten", "Aktiv"]) { // Werte des Helfers – nur die Anzeige übersetzen
        const b = document.createElement("button");
        b.textContent = this._tv("stage.", val); b.dataset.r = val;
        b.addEventListener("click", () => this._chooseRes(val));
        segR.appendChild(b);
      }
      const rs = r.querySelector(".rsliders");
      add("start", this._t("res.start"), pct, rs, k);
      add("floor", this._t("res.floor"), pct, rs, k);
      r.querySelector(".rgo").addEventListener("click", () => { this._rPending = false; this._setRes("Aktiv"); });
      r.querySelector(".rno").addEventListener("click", () => { this._rPending = false; this._update(); });
    }
    this._fineBuild(); // vor _page: die Regler bekommen dort − und +
    if (c.layout) this._page();
    this._update();
  }

  // Helfer der Grundsteuerung, die eingetragen sind, in Home Assistant aber fehlen (erst prüfen, wenn hass Zustände hat)
  _missingHelpers() {
    const c = this._config, st = this._hass && this._hass.states;
    if (!st || !Object.keys(st).length) return [];
    return [c.mode_entity, c.power_entity, c.target_entity, c.duration_entity, c.end_entity].filter((id) => id && /^input_/.test(id) && !st[id]);
  }

  // nur ansehen: Benutzer ohne Admin-Rechte (oder unbekannt)
  _readOnly() { return this._config.admin_only !== false && !(this._hass && this._hass.user && this._hass.user.is_admin); }

  _choose(m) {
    if (this._readOnly()) return;
    const cur = this._s(this._config.mode_entity);
    if (cur && cur.state === m) {
      // Helfer steht schon auf Automatik, der Wechselrichter ist aber von außen gezwungen (wie am 26.11.): zurücksetzen anbieten
      if (m === "Automatik" && this._inverterText().forced) { this._pending = "reset"; this._update(); }
      return;
    }
    if (m === "Automatik") { this._pending = null; return this._setMode(m); }
    this._pending = m; // erst bestätigen lassen
    this._update();
  }

  _chooseBrake(v) {
    if (this._readOnly()) return;
    if (v === "Aktiv" && (this._s(this._config.brake.mode) || {}).state !== "Aktiv") { this._bPending = true; this._update(); return; }
    this._bPending = false; this._setBrake(v);
  }
  _setBrake(v) {
    if (!this._hass || this._readOnly()) return;
    this._hass.callService("input_select", "select_option", { entity_id: this._config.brake.mode, option: v });
  }
  _chooseCal(v) {
    if (this._readOnly()) return;
    if (v === "Aktiv" && (this._s(this._config.brake.cal.mode) || {}).state !== "Aktiv") { this._cPending = true; this._update(); return; }
    this._cPending = false; this._setCal(v);
  }
  _setCal(v) {
    if (!this._hass || this._readOnly()) return;
    this._hass.callService("input_select", "select_option", { entity_id: this._config.brake.cal.mode, option: v });
  }
  _chooseDis(v) {
    if (this._readOnly()) return;
    if (v === "Aktiv" && (this._s(this._config.brake.dis.mode) || {}).state !== "Aktiv") { this._dPending = true; this._update(); return; }
    this._dPending = false; this._setDis(v);
  }
  _setDis(v) {
    if (!this._hass || this._readOnly()) return;
    this._hass.callService("input_select", "select_option", { entity_id: this._config.brake.dis.mode, option: v });
  }
  _chooseGrid(v) {
    if (this._readOnly()) return;
    if (v === "Aktiv" && (this._s(this._config.brake.gr.mode) || {}).state !== "Aktiv") { this._gPending = true; this._update(); return; }
    this._gPending = false; this._setGrid(v);
  }
  _setGrid(v) {
    if (!this._hass || this._readOnly()) return;
    this._hass.callService("input_select", "select_option", { entity_id: this._config.brake.gr.mode, option: v });
  }
  _chooseFull(v) {
    if (this._readOnly()) return;
    if (v === "Aktiv" && (this._s(this._config.full.mode) || {}).state !== "Aktiv") { this._fPending = true; this._update(); return; }
    this._fPending = false; this._setFull(v);
  }
  _setFull(v) {
    if (!this._hass || this._readOnly()) return;
    this._hass.callService("input_select", "select_option", { entity_id: this._config.full.mode, option: v });
  }
  // „Vollladen aussetzen bis“ in ms (0: Helfer fehlt oder leer)
  _fullSkipTs() {
    const f = this._config.full, x = f && f.skip ? this._s(f.skip) : null, ts = x && x.attributes ? Number(x.attributes.timestamp) * 1000 : 0;
    return isFinite(ts) ? ts : 0;
  }
  // „Diese Nacht aussetzen“: jetzt + 24 h – genau eine Prüfzeit fällt hinein, gleich welche eingestellt ist. Aufheben: auf jetzt.
  _skipFull() {
    const f = this._config.full;
    if (!this._hass || this._readOnly() || !f || !f.skip || !this._s(f.skip)) return;
    const now = Math.floor(Date.now() / 1000), on = this._fullSkipTs() > Date.now();
    this._buzz("light");
    this._hass.callService("input_datetime", "set_datetime", { entity_id: f.skip, timestamp: on ? now - 60 : now + 86400 });
  }
  _chooseRes(v) {
    if (this._readOnly()) return;
    if (v === "Aktiv" && (this._s(this._config.reserve_follow.mode) || {}).state !== "Aktiv") { this._rPending = true; this._update(); return; }
    this._rPending = false; this._setRes(v);
  }
  _setRes(v) {
    if (!this._hass || this._readOnly()) return;
    this._hass.callService("input_select", "select_option", { entity_id: this._config.reserve_follow.mode, option: v });
  }
  // Reserve des Wechselrichters: aus der Konfiguration, sonst wie bei Laden & Halten gesucht
  _resEnt() {
    const k = this._config.reserve_follow;
    if (k.reserve) return k.reserve;
    if (this._config.hold) return this._holdEnt("reserve");
    if (!this._resFound || (!this._resFound.id && Date.now() - this._resFound.at > 30e3)) {
      this._resFound = { id: this._hass ? Object.keys(this._hass.states).find((id) => /^number\..*(notstromreserve|backup_reserve)$/.test(id)) || null : null, at: Date.now() };
    }
    return this._resFound.id;
  }
  // Pause der Automation (wie dort): Laden & Halten (auch solange es seine Reserve noch zurückstellt), Entlade-Bremse, Modus
  _resPause() {
    const c = this._config, h = c.hold, ds = c.brake && c.brake.dis ? c.brake.dis : AKS_DIS;
    if (h && ((this._s(h.switch) || {}).state === "on" || (this._v(h.before) || 0) >= 5)) return this._t("res.why_hold");
    if (String((this._s(ds.memo) || {}).state || "").startsWith("{")) return this._t("res.why_brake");
    const mode = (this._s(c.mode_entity) || {}).state;
    if (mode === "Laden aus Netz" || mode === "Entladen") return this._t("res.why_mode", { mode: this._tv("mode.", mode) });
    return "";
  }
  // Reserve nachführen: Stufe, gehaltene Reserve, seit wann, wie lange noch bis zur Untergrenze
  _renderRes() {
    const r = this.shadowRoot, k = this._config.reserve_follow;
    if (!k || !r.querySelector(".res")) return;
    const stufe = (this._s(k.mode) || {}).state || "–";
    r.querySelectorAll(".rseg button").forEach((x) => { x.setAttribute("aria-pressed", String(x.dataset.r === stufe)); x.classList.toggle("pending", x.dataset.r === "Aktiv" && !!this._rPending); });
    r.querySelector(".rconfirm").hidden = !this._rPending;
    let m = {};
    try { const s = String((this._s(k.memo) || {}).state || ""); if (s.startsWith("{")) m = JSON.parse(s); } catch (e) { m = {}; }
    const pc = (v) => `${Math.round(v)}\u00a0%`;
    const soc = this._v(this._config.soc_entity), start = this._v(k.start), floor = this._v(k.floor);
    const resId = this._resEnt(), resV = resId ? this._v(resId) : null, obs = stufe === "Nur beobachten";
    const g = obs && typeof m.g === "number" ? m.g : resV, why = stufe === "Aus" ? "" : this._resPause();
    let t, cls = "";
    if (stufe === "Aus") t = this._t("res.st_off");
    else if (!obs && resV == null) { t = this._t("res.no_entity"); cls = "obs"; }
    else if (why) t = this._t("res.st_pause", { why });
    else if (soc == null || start == null || g == null) t = "–";
    else if (soc >= start || !(m.s > 0)) { t = this._t(obs ? "res.st_ready_observe" : "res.st_ready", { soc: pc(soc), start: pc(start) }); cls = obs ? "obs" : ""; }
    else {
      // Selbstentladung seit Beginn des Haltens → Tage bis zur Untergrenze (erst nach einem halben Tag)
      const days = (Date.now() / 1000 - m.s) / 86400, rate = days >= 0.5 && m.q > soc ? (m.q - soc) / days : 0;
      t = this._t(obs ? "res.st_hold_observe" : "res.st_hold", { r: pc(g), start: pc(start), since: this._dt(m.s * 1000) })
        + (floor != null && g <= floor ? this._t("res.at_floor", { floor: pc(floor) })
          : rate > 0.05 && floor != null ? this._t("res.eta", { n: Math.max(1, Math.round((g - floor) / rate)), floor: pc(floor) }) : "");
      cls = obs ? "obs" : "on";
    }
    const st = r.querySelector(".rst"); st.textContent = t; st.className = "rst " + cls;
  }
  /* ---------- Eigenverbrauch: Zielwert am Einspeisezähler (fronius_modbus, Web-Zugang) ---------- */
  _eigMode(option) {
    if (!this._readOnly()) this._hass.callService("select", "select_option", { entity_id: this._eigEnt("mode"), option });
    this._update();
  }
  _eigTxt() { const v = this._v(this._eigEnt("target")); return v == null ? "–" : `${Math.round(v)} W`; }
  _renderEig() {
    const r = this.shadowRoot;
    if (!this._eig || !r.querySelector(".eig")) return;
    const mode = (this._s(this._eigEnt("mode")) || {}).state, id = this._eigEnt("target"), v = this._v(id);
    // Der Zielwert lässt sich erst nach dem Umstellen schreiben: gewählten Wert nachreichen, sobald die Zahl da ist (höchstens 2 min)
    const w = this._eWant, late = w && Date.now() - w.at > 120e3;
    if (late || (w && mode === "manual" && v != null)) this._eWant = null;
    const P = !!this._ePending;
    r.querySelectorAll(".eseg button").forEach((b) => { b.setAttribute("aria-pressed", String(b.dataset.e === mode)); b.classList.toggle("pending", P && b.dataset.e === "manual"); });
    r.querySelector(".econfirm").hidden = !P;
    const sl = r.querySelector(".esl"), inp = sl.querySelector("input");
    const by = this._eigBy();
    sl.hidden = !P && (!!by || !(mode === "manual" && v != null));
    if (!this._eDrag) { inp.value = mode === "manual" && v != null ? v : 20; sl.querySelector(".sv").textContent = `${inp.value} W`; }
    const st = r.querySelector(".est"), draw = !by && mode === "manual" && v != null && v < 0;
    st.textContent = by ? this._t("eig.st_by", { name: by }) : this._eWant ? this._t("eig.st_wait") : mode === "auto" ? this._t("eig.st_auto") : mode !== "manual" ? "–"
      : this._t(draw ? "eig.st_draw" : "eig.st_manual", { p: v == null ? "–" : `${Math.abs(Math.round(v))} W` });
    st.className = "est " + (draw || this._eWant ? "obs" : mode === "manual" ? "on" : "");
    if (w && !this._eWant && !late && v !== w.w) this._hass.callService("number", "set_value", { entity_id: id, value: w.w });
  }
  /* ---------- Lastspitzen und Einspeisen: Einstellungen und Anzeige, schalten machen die Automationen ---------- */
  _json(id) { try { const s = String((this._s(id) || {}).state || ""); return s.startsWith("{") ? JSON.parse(s) : {}; } catch (e) { return {}; } }
  _xVal(k) { return { ...AKS_XDEF[k], ...this._json(this._config[k].values) }; }
  // von der Automation gesetzter Zielwert in W: + = Einspeisung, − = Netzbezug, 0 = nichts
  _xMemo(k) { const m = this._json(this._config[k].memo); return m.s === "ok" || m.s === "weg" ? Number(m.w) || 0 : 0; }
  // steuert gerade eine der beiden Automationen den Eigenverbrauch? → ihr Name
  _eigBy() { const k = this._xList().find((x) => (x === "peaks" ? -1 : 1) * this._xMemo(x) > 0); return k ? this._t(`${k}.title`) : ""; }
  _kwh1(v) { return `${v.toLocaleString(this._lang(), { minimumFractionDigits: 1, maximumFractionDigits: 1 })} kW`; }
  _mon(m, style) { return new Date(2024, m - 1, 15).toLocaleDateString(this._lang(), { month: style }).replace(/\.$/, ""); }
  // Monatsspitzen: [{ id (JJMM), m, kw, at }]; _peak = die des laufenden Monats
  _peaks() {
    return String((this._s(this._config.peaks.months) || {}).state || "").split(" ").map((x) => x.match(/^(\d\d)(\d\d):([\d.]+):(\d\d)(\d\d)(\d\d)$/)).filter(Boolean)
      .map((x) => ({ id: +(x[1] + x[2]), m: +x[2], kw: +x[3], at: new Date(2000 + +x[1], x[2] - 1, +x[4], +x[5], +x[6]) }));
  }
  _peak() { const n = new Date(), id = (n.getFullYear() % 100) * 100 + n.getMonth() + 1; return this._peaks().find((p) => p.id === id); }
  _peakBars(limit) {
    const n = new Date(), all = new Map(this._peaks().map((p) => [p.id, p])), kw = limit / 1000;
    if (!all.size) return "";
    const L = Array.from({ length: 12 }, (_, i) => { const d = new Date(n.getFullYear(), n.getMonth() - 11 + i, 15); return { m: d.getMonth() + 1, p: all.get((d.getFullYear() % 100) * 100 + d.getMonth() + 1) }; });
    const top = Math.max(kw * 1.25, ...L.map((x) => (x.p ? x.p.kw : 0)));
    return `<div class="pbars">${L.map((x) => `<span><em>${x.p ? x.p.kw.toLocaleString(this._lang(), { minimumFractionDigits: 1, maximumFractionDigits: 1 }) : ""}</em><i style="height:${x.p ? ((x.p.kw / top) * 64).toFixed(1) : 0}px"></i></span>`).join("")}`
      + `<b style="bottom:${((kw / top) * 64).toFixed(1)}px"></b></div><div class="pbars pm">${L.map((x) => `<span>${this._mon(x.m, "narrow")}</span>`).join("")}</div><div class="zhint">${this._t("peaks.hint", { p: this._kw(limit) })}</div>`;
  }
  // Einspeisen: läuft gerade ein Zeitfenster (cur) oder wann beginnt das nächste?
  _feedState() {
    const v = this._xVal("feed_in"), n = new Date(), at = (t, d) => { const [h, m] = String(t).split(":").map(Number); return new Date(n.getFullYear(), n.getMonth(), n.getDate() + d, h, m).getTime(); };
    for (let d = -1; d < 400; d++) {
      const from = at(v.a, d), to = at(v.e, d + (v.e > v.a ? 0 : 1));
      if (to > Date.now() && v.m.includes(new Date(from).getMonth() + 1)) return { from, to, cur: from <= Date.now() };
    }
    return {};
  }
  _xHtml(k) {
    const t = (x, o) => this._t(`${k}.${x}`, o), sl = (path, name, min, max, step) => `<label class="sl"><span class="sn">${name}</span><input type="range" data-p="${path}" min="${min}" max="${max}" step="${step}"><span class="sv"></span></label>`;
    const sw = (path) => `<div class="zrow"><button class="zt" data-t="${path}"><b>${t(path)}</b><span class="s-${path}"></span></button><button class="zsw" role="switch" data-t="${path}" aria-label="${t(path)}"></button></div>`;
    const months = `<div class="zd xm" role="group" aria-label="${this._t("feed_in.months")}">${Array.from({ length: 12 }, (_, i) => i + 1).map((m) => `<button data-m="${m}">${this._mon(m, "short").slice(0, 3)}</button>`).join("")}</div>`;
    return `
      <div class="x x-${k}">
        <div class="bh"><span class="bt">${t("title")}</span><div class="zseg xseg" role="group" aria-label="${t("title")}">${["Aus", "Nur beobachten", "Aktiv"].map((v) => `<button data-f="${v}">${this._tv("stage.", v)}</button>`).join("")}</div></div>
        <div class="zst xst"></div>
        <div class="zconfirm xconfirm" hidden><p>${t("confirm")}</p><div class="btns"><button class="xgo">${this._t("brake.activate")}</button><button class="xno">${this._t("btn.cancel")}</button></div></div>
        ${k === "winter" ? "" : k === "peaks" ? `<div class="pbox"></div>${sw("la")}${sl("l", t("max"), 1000, 10000, 100)}${sw("ka")}
        <div class="xk">${[0, 1, 2].map((i) => `<label class="sl"><span class="sn">${this._t("peaks.below")} <input type="number" data-p="k.${i}.0" min="6" max="90"> %</span><input type="range" data-p="k.${i}.1" min="100" max="5000" step="100"><span class="sv"></span></label>`).join("")}${months}</div>`
      : `<div class="zbar"></div><div class="zax"><span>0</span><span>6</span><span>12</span><span>18</span><span>24</span></div>
        <div class="zf"><label>${this._t("zp.from")}<input type="time" data-p="a"></label><label>${this._t("zp.to")}<input type="time" data-p="e"></label></div>
        ${sl("p", this._t("sl.power"), 200, 10000, 100)}${sl("s", t("until"), 10, 90, 5)}${months}<div class="zhint">${t("hint")}</div>`}
      </div>`;
  }
  _xEvents(k) {
    const box = this.shadowRoot.querySelector(".x-" + k), c = this._config[k], call = (d, s, v) => this._readOnly() || this._hass.callService(d, s, { entity_id: v[0], [v[1]]: v[2] });
    const stage = (v) => call("input_select", "select_option", [c.mode, "option", v]);
    const save = (fn) => { const v = JSON.parse(JSON.stringify(this._xVal(k))); fn(v); call("input_text", "set_value", [c.values, "value", JSON.stringify(v)]); };
    this._xPend = this._xPend || {}; this._xDrag = this._xDrag || {};
    this._xPend[k] = this._xDrag[k] = null;
    box.addEventListener("click", (ev) => {
      const b = ev.target.closest("button");
      if (!b || this._readOnly()) return;
      const d = b.dataset;
      if (d.f) {
        this._xPend[k] = d.f === "Aktiv" && (this._s(c.mode) || {}).state !== "Aktiv";
        if (this._xPend[k]) this._update(); else stage(d.f);
      } else if (b.matches(".xgo, .xno")) { this._xPend[k] = null; if (b.matches(".xgo")) stage("Aktiv"); this._update(); }
      else if (d.t) save((v) => { v[d.t] = v[d.t] ? 0 : 1; });
      else if (d.m) save((v) => { const m = +d.m; v.m = v.m.includes(m) ? v.m.filter((x) => x !== m) : [...v.m, m].sort((x, y) => x - y); });
    });
    box.addEventListener("input", (ev) => { if (ev.target.dataset.p) { this._xDrag[k] = ev.target; this._xSv(k, ev.target); } });
    box.addEventListener("change", (ev) => {
      const e = ev.target, path = (e.dataset.p || "").split(".");
      this._xDrag[k] = null;
      if (!path[0] || !e.value || !e.checkValidity()) { this._update(); return; }
      save((v) => { let o = v; while (path.length > 1) o = o[path.shift()]; o[path[0]] = e.type === "time" ? e.value : +e.value; if (Array.isArray(v.k)) v.k.sort((x, y) => y[0] - x[0]); });
    });
  }
  // Wert neben dem Regler
  _xSv(k, e) { const s = e.parentElement.querySelector(".sv"); if (s && e.type === "range") s.textContent = e.dataset.p === "s" ? `${e.value}\u00a0%` : this._kw(+e.value); }
  _renderX(k) {
    const c = this._config[k], box = this.shadowRoot.querySelector(".x-" + k);
    if (!box) return;
    const stufe = (this._s(c.mode) || {}).state || "–", obs = stufe === "Nur beobachten", v = this._xVal(k), w = this._xMemo(k), P = !!this._xPend[k], q = (s) => box.querySelector(s);
    box.querySelectorAll(".xseg button").forEach((b) => { b.setAttribute("aria-pressed", String(b.dataset.f === stufe)); b.classList.toggle("pending", P && b.dataset.f === "Aktiv"); });
    q(".xconfirm").hidden = !P;
    box.querySelectorAll("[data-p]").forEach((e) => {
      if (e === this._xDrag[k] || e === this.shadowRoot.activeElement && e.type !== "range") return;
      const n = String(e.dataset.p.split(".").reduce((o, x) => o[x], v)); if (e.value !== n) e.value = n; this._xSv(k, e);
    });
    box.querySelectorAll(".xm button").forEach((b) => b.setAttribute("aria-pressed", String(v.m.includes(+b.dataset.m))));
    const html = (el, h) => { if (el._h !== h) { el._h = h; el.innerHTML = h; } };
    let t, cls = "";
    if (k === "peaks") {
      const p = this._peak();
      t = p ? this._t("peaks.now", { month: this._mon(p.m, "long"), kw: this._kwh1(p.kw), when: p.at.toLocaleString(this._lang(), { day: "numeric", month: "numeric", hour: "2-digit", minute: "2-digit" }) }) : this._t("peaks.none");
      if (w < 0) { t += " · " + this._t("peaks.st_draw", { p: this._kw(-w) }); cls = "on"; }
      html(q(".pbox"), this._peakBars(v.l));
      q(".s-la").textContent = this._t("peaks.la_sub", { p: this._kw(v.l) }); q(".s-ka").textContent = this._t("peaks.ka_sub");
      for (const x of ["la", "ka"]) q(`.zsw[data-t=${x}]`).setAttribute("aria-checked", String(!!v[x]));
      q("[data-p=l]").parentElement.hidden = !v.la; q(".xk").hidden = !v.ka;
    } else if (k === "winter") {
      const m = this._json(c.memo), u = this._v(c.cell_min), N = (x) => Number(x), pc = (x) => `${Math.round(N(x))}\u00a0%`, a = N(m.a) * 1000 || 0;
      const V = (x) => `${N(x).toLocaleString(this._lang(), { minimumFractionDigits: 2, maximumFractionDigits: 3 })}\u00a0V`, when = (ms) => (Math.abs(ms - Date.now()) < 72e6 ? this._time(ms) : this._dt(ms));
      const why = { halten: "zp.why_halten", modus: "zp.why_modus", voll: "zp.why_voll", notstrom: "winter.why_backup", kalib: "winter.why_cal" }[m.w];
      if (stufe === "Aus") t = this._t("zp.st_off");
      else if (m.s === "an" && this._running(k)) { t = this._t("winter.st_run", { target: pc(m.g), to: when(N(m.e) * 1000) }); cls = "on"; }
      else if (m.s === "aus" && why) { t = this._t("winter.st_skip", { why: this._t(why) }); cls = "obs"; }
      else if (a > 0) t = this._t(m.s === "beob" ? "winter.st_would" : "winter.st_count", { since: when(a), u: V(v.u), at: when(a + N(v.h) * 3600e3), target: pc(v.z) });
      else t = this._t("winter.st_ready", { cell: u != null ? V(u) : "–", u: V(v.u), h: N(v.h), soc: pc(v.s), target: pc(v.z) });
    } else {
      const z = this._feedState(), soc = this._v(this._config.soc_entity), pc = `${v.s}\u00a0%`, to = z.to && this._time(z.to), hold = (this._s((this._config.hold || AKS_HOLD).switch) || {}).state === "on", p = this._kw(v.p);
      const d0 = new Date().setHours(0, 0, 0, 0), n = z.from ? Math.round((new Date(z.from).setHours(0, 0, 0, 0) - d0) / 864e5) : 0;
      if (stufe === "Aus") t = this._t("zp.st_off");
      else if (!z.from) t = this._t("feed_in.st_none");
      else if (z.cur && (hold || (this._s(this._config.mode_entity) || {}).state !== "Automatik")) { t = this._t("zp.st_skip", { to, why: this._t(hold ? "zp.why_halten" : "zp.why_modus") }); cls = "obs"; }
      else if (z.cur && w <= 0 && soc != null && soc <= v.s) t = this._t("feed_in.st_done", { soc: pc });
      else if (z.cur) { t = w > 0 || obs ? this._t("feed_in.st_run", { p, soc: pc, to }) : this._t("feed_in.st_wait"); cls = w > 0 ? "on" : "obs"; }
      else if (n < 7) { t = this._t("feed_in.st_next", { day: n < 2 ? new Intl.RelativeTimeFormat(this._lang(), { numeric: "auto" }).format(n, "day") : this._wd(new Date(z.from).getDay() || 7), from: this._time(z.from), p, soc: pc }); cls = "on"; }
      else t = this._t("feed_in.st_month", { month: this._mon(new Date(z.from).getMonth() + 1, "long") });
      const m = (x) => { const [h, i] = x.split(":").map(Number); return h * 60 + i; }, a = m(v.a), e = m(v.e), pct = (x) => ((x / 1440) * 100).toFixed(2), now = new Date();
      html(q(".zbar"), (e > a ? [[a, e]] : [[a, 1440], [0, e]]).map(([x, y]) => `<i class="c${v.m.includes(now.getMonth() + 1) ? "" : " dim"}" style="left:${pct(x)}%;width:${pct(y - x)}%"></i>`).join("") + `<b style="left:${pct(now.getHours() * 60 + now.getMinutes())}%"></b>`);
    }
    if (obs) { t += this._t("zp.st_observe"); cls = "obs"; }
    else if (stufe === "Aktiv" && !w && this._json(c.memo).p) { t += " · " + this._t("peaks.st_hand"); cls = "obs"; }
    q(".xst").textContent = t; q(".xst").className = "zst xst " + cls;
  }
  /* ---------- Zeitplan: Zeitfenster anzeigen und ändern, starten macht die Automation ---------- */
  _choosePlan(v) {
    if (this._readOnly()) return;
    if (v === "Aktiv" && (this._s(this._config.schedule.mode) || {}).state !== "Aktiv") { this._zPending = true; this._update(); return; }
    this._zPending = false; this._setPlanMode(v);
  }
  _setPlanMode(v) {
    if (!this._hass || this._readOnly()) return;
    this._hass.callService("input_select", "select_option", { entity_id: this._config.schedule.mode, option: v });
  }
  _wd(d) { return new Date(2024, 0, d).toLocaleDateString(this._lang(), { weekday: "short" }).replace(/\.$/, ""); } // 1 = Montag (1.1.2024)
  _hm(min) { return this._time(new Date(2024, 0, 1, 0, min).getTime()); }
  // Text des Helfers → [{ a, b (Minuten), tgt (0 = nur halten), days, on }]; Unlesbares fällt weg, wie in der Automation
  _zpSlots() {
    return String((this._s(this._config.schedule.plan) || {}).state || "").split(";").map((x) => {
      const m = x.trim().match(/^([01]\d|2[0-3]):([0-5]\d)-([01]\d|2[0-3]):([0-5]\d)\s+(-|\d+)\s+([1-7]+)(\s+aus)?$/);
      return m && { a: +m[1] * 60 + +m[2], b: +m[3] * 60 + +m[4], tgt: +m[5] >= 10 ? Math.min(100, +m[5]) : 0, days: m[6], on: !m[7] };
    }).filter(Boolean);
  }
  _zpSave(L) {
    if (!this._hass || this._readOnly()) return;
    const h = (m) => `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
    this._hass.callService("input_text", "set_value", { entity_id: this._config.schedule.plan,
      value: L.map((s) => `${h(s.a)}-${h(s.b)} ${s.tgt || "-"} ${s.days}${s.on ? "" : " aus"}`).join("; ") });
  }
  _zpDays(days) {
    const D = [...new Set(days)].sort().map(Number);
    if (D.length === 7) return this._t("zp.daily");
    return D.length > 2 && D[D.length - 1] - D[0] === D.length - 1 ? `${this._wd(D[0])}–${this._wd(D[D.length - 1])}` : D.map((d) => this._wd(d)).join(", ");
  }
  // was der Zeitplan gerade tut: s = run (läuft) | skip (setzt aus, w = Grund) | soon (entscheidet gleich) | next | none
  _zpState() {
    const c = this._config, k = c.schedule, now = Date.now(), L = [];
    let m = {};
    try { const s = String((this._s(k.memo) || {}).state || ""); if (s.startsWith("{")) m = JSON.parse(s); } catch (e) { m = {}; }
    const stufe = (this._s(k.mode) || {}).state, hold = (this._s((c.hold || AKS_HOLD).switch) || {}).state === "on";
    for (let d = -1; d <= 7; d++) for (const s of this._zpSlots()) {
      const n = new Date(now), at = (min, x = 0) => new Date(n.getFullYear(), n.getMonth(), n.getDate() + d + x, 0, min).getTime();
      const from = at(s.a), to = at(s.b, s.b <= s.a ? 1 : 0);
      if (s.on && s.days.includes(String(new Date(from).getDay() || 7)) && to > now) L.push({ from, to, tgt: s.tgt });
    }
    L.sort((x, y) => x.from - y.from);
    const cur = L.filter((x) => x.from <= now).pop(), next = L.find((x) => x.from > now), t = (m.t || 0) * 1000;
    if (m.s === "an" && hold) return { s: "run", to: (c.hold && this._holdUntil()) || m.e * 1000 };
    if (cur && t === cur.from && m.s === "aus") return { s: "skip", to: cur.to, w: m.w, from: next && next.from };
    if (cur && t === cur.from && m.s === "beob" && stufe !== "Aktiv") return { s: m.w ? "skip" : "run", to: cur.to, w: m.w };
    if (cur && (t < cur.from || m.s === "beob")) return { s: "soon", ...cur };
    return next ? { s: "next", ...next } : { s: "none" };
  }
  _renderPlan() {
    const r = this.shadowRoot, k = this._config.schedule;
    if (!k || !r.querySelector(".zp")) return;
    const stufe = (this._s(k.mode) || {}).state || "–", obs = stufe === "Nur beobachten";
    r.querySelectorAll(".zp .zseg button").forEach((x) => { x.setAttribute("aria-pressed", String(x.dataset.f === stufe)); x.classList.toggle("pending", x.dataset.f === "Aktiv" && !!this._zPending); });
    r.querySelector(".zconfirm").hidden = !this._zPending;
    // Status
    const z = this._zpState(), to = z.to ? this._time(z.to) : "", pc = (v) => `${Math.round(v)}\u00a0%`;
    let t, cls = "";
    if (stufe === "Aus") t = this._t("zp.st_off");
    else if (z.s === "none") t = this._t("zp.st_none");
    else {
      if (z.s === "run") t = this._t("zp.st_run", { to });
      else if (z.s === "skip") t = this._t("zp.st_skip", { to, why: this._t("zp.why_" + (["halten", "modus", "voll", "leer", "kurz"].includes(z.w) ? z.w : "modus")) });
      else if (z.s === "soon") {
        // ab Beginn oder letzter Änderung 3 Minuten Zeit, sonst fehlt wohl die Automation oder die Notstromreserve ist nicht lesbar
        const since = Math.max(z.from, ...[k.mode, k.plan, (this._config.hold || AKS_HOLD).switch].map((id) => Date.parse((this._s(id) || {}).last_changed) || 0));
        t = this._t(Date.now() - since > 180e3 ? "zp.st_wait" : "zp.st_soon");
      } else {
        const d0 = new Date().setHours(0, 0, 0, 0), n = Math.round((new Date(z.from).setHours(0, 0, 0, 0) - d0) / 86400e3);
        const day = n < 2 ? new Intl.RelativeTimeFormat(this._lang(), { numeric: "auto" }).format(n, "day") : this._wd(new Date(z.from).getDay() || 7);
        t = this._t(z.tgt ? "zp.st_next" : "zp.st_next_hold", { day, from: this._time(z.from), target: pc(z.tgt), to });
      }
      if (obs) t += this._t("zp.st_observe");
      cls = obs || z.s === "skip" || z.s === "soon" ? "obs" : "on";
    }
    const st = r.querySelector(".zst"); st.textContent = t; st.className = "zst " + cls;
    // Tagesleiste (blass = gilt heute nicht) und Zeilen
    const L = this._zpSlots(), now = new Date(), wd = now.getDay() || 7, pct = (m) => ((m / 1440) * 100).toFixed(2);
    const bar = L.filter((s) => s.on).flatMap((s) => (s.b > s.a ? [[s.a, s.b, wd, s]] : [[s.a, 1440, wd, s], [0, s.b, wd === 1 ? 7 : wd - 1, s]]))
      .map(([a, b, d, s]) => `<i class="${s.tgt ? "c" : "h"}${s.days.includes(String(d)) ? "" : " dim"}" style="left:${pct(a)}%;width:${pct(b - a)}%"></i>`).join("");
    const html = !L.length ? "" : `<div class="zbar">${bar}<b style="left:${pct(now.getHours() * 60 + now.getMinutes())}%"></b></div><div class="zax"><span>0</span><span>6</span><span>12</span><span>18</span><span>24</span></div>`
      + `<div class="zleg"><span class="c">${this._t("zp.leg_charge")}</span><span class="h">${this._t("zp.leg_hold")}</span></div>`
      + L.map((s, i) => `<div class="zrow${s.on ? "" : " off"}${this._zEdit && this._zEdit.i === i ? " ed" : ""}" data-i="${i}"><button class="zt"><b>${this._hm(s.a)} – ${this._hm(s.b)} · ${this._zpDays(s.days)}</b><span>${s.tgt ? this._t("zp.row_charge", { target: pc(s.tgt) }) : this._t("zp.row_hold")}</span></button>`
        + `<button class="zsw" role="switch" aria-checked="${s.on}" aria-label="${this._hm(s.a)} – ${this._hm(s.b)}"></button></div>`).join("");
    const box = r.querySelector(".zbox");
    if (html !== this._zHtml) { this._zHtml = html; box.innerHTML = html; }
    r.querySelector(".zadd").hidden = !!this._zEdit || L.length >= 8 || ["unavailable", undefined].includes((this._s(k.plan) || {}).state);
    r.querySelector(".zed").hidden = !this._zEdit;
  }
  // Bearbeiten-Feld: wird nur bei Bedienung neu gefüllt, nicht bei jeder Änderung in HA
  _zpEvents() {
    const r = this.shadowRoot, q = (s) => r.querySelector(s), min = (v) => { const m = /^(\d\d):(\d\d)/.exec(v); return m ? +m[1] * 60 + +m[2] : NaN; };
    const hh = (m) => `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
    this._zHtml = null;
    const show = () => {
      const e = this._zEdit;
      if (!e) return this._update();
      r.querySelectorAll(".zd button").forEach((b) => b.setAttribute("aria-pressed", String(e.days.includes(b.dataset.d))));
      r.querySelectorAll(".zm button").forEach((b) => b.setAttribute("aria-pressed", String(!!b.dataset.m === e.chg)));
      q(".ztg").hidden = !e.chg; q(".ztg input").value = e.tgt; q(".ztg .sv").textContent = `${e.tgt} %`;
      q(".zdel").hidden = e.i < 0;
      // prüfen: Dauer, Tage, Überschneidung; läuft das Zeitfenster gerade, gilt die Änderung sofort
      const len = (s) => (s.b - s.a + 1440) % 1440, wk = (s) => [...s.days].flatMap((d) => [0, 10080].map((x) => [(d - 1) * 1440 + s.a + x, (d - 1) * 1440 + s.a + x + (len(s) || 1440)]));
      const others = this._zpSlots().filter((s, i) => i !== e.i && s.on), ok = isFinite(e.a) && isFinite(e.b) && len(e) >= 30 && e.days;
      const hit = ok && e.on && others.find((s) => wk(s).some(([a, b]) => wk(e).some(([x, y]) => a < y && x < b)));
      const n = new Date(), nm = ((n.getDay() || 7) - 1) * 1440 + n.getHours() * 60 + n.getMinutes(), live = ok && e.on && wk(e).some(([x, y]) => (x <= nm && nm < y) || (x <= nm + 10080 && nm + 10080 < y));
      const z = this._zpState(), run = z.s === "run" && e.i >= 0, akt = (this._s(this._config.schedule.mode) || {}).state === "Aktiv";
      const h = q(".zhint");
      h.textContent = !e.days ? this._t("zp.err_days") : !ok ? this._t("zp.err_short") : hit ? this._t("zp.err_overlap", { slot: `${this._hm(hit.a)} – ${this._hm(hit.b)}` }) : live && akt ? this._t(run ? "zp.hint_run" : "zp.hint_now") : "";
      h.hidden = !h.textContent; h.classList.toggle("bad", !ok || !!hit);
      q(".zok").disabled = !ok || !!hit;
      this._update();
    };
    const open = (e) => { if (this._readOnly()) return; this._zEdit = e; q(".za").value = hh(e.a); q(".zb").value = hh(e.b); show(); q(".zed").scrollIntoView({ block: "nearest", behavior: "smooth" }); };
    q(".zbox").addEventListener("click", (ev) => {
      const row = ev.target.closest(".zrow");
      if (!row || this._readOnly()) return;
      const L = this._zpSlots(), i = +row.dataset.i, s = L[i];
      if (!s) return;
      if (ev.target.closest(".zsw")) { s.on = !s.on; this._zpSave(L); return; }
      open({ ...s, i, chg: !!s.tgt, tgt: s.tgt || 60 });
    });
    q(".zadd").addEventListener("click", () => {
      const L = this._zpSlots(), p = L[L.length - 1];
      open({ i: -1, a: p ? p.b : 1380, b: p ? (p.b + 120) % 1440 : 300, days: "1234567", chg: true, tgt: 60, on: true });
    });
    q(".za").addEventListener("input", (ev) => { this._zEdit.a = min(ev.target.value); show(); });
    q(".zb").addEventListener("input", (ev) => { this._zEdit.b = min(ev.target.value); show(); });
    q(".zd").addEventListener("click", (ev) => {
      const b = ev.target.closest("[data-d]"), e = this._zEdit;
      if (!b) return;
      e.days = e.days.includes(b.dataset.d) ? e.days.replace(b.dataset.d, "") : [...e.days, b.dataset.d].sort().join("");
      show();
    });
    q(".zm").addEventListener("click", (ev) => { const b = ev.target.closest("button"); if (b) { this._zEdit.chg = !!b.dataset.m; show(); } });
    q(".ztg input").addEventListener("input", (ev) => { this._zEdit.tgt = +ev.target.value; show(); });
    q(".zok").addEventListener("click", () => {
      const e = this._zEdit, L = this._zpSlots(), s = { a: e.a, b: e.b, tgt: e.chg ? e.tgt : 0, days: e.days, on: e.on };
      if (e.i >= 0) L[e.i] = s; else L.push(s);
      this._zEdit = null; this._zpSave(L); this._update();
    });
    q(".zdel").addEventListener("click", () => { const L = this._zpSlots(); L.splice(this._zEdit.i, 1); this._zEdit = null; this._zpSave(L); this._update(); });
    q(".zx").addEventListener("click", () => { this._zEdit = null; this._update(); });
    this._zEdit = null; // neu aufgebaut (Sprache, neue Helfer): Feld geschlossen
  }
  // Vollladen-Wächter: Stufe, zuletzt voll, fällig ab
  _renderFull() {
    const r = this.shadowRoot, f = this._config.full;
    if (!f || !r.querySelector(".full")) return;
    const stufe = (this._s(f.mode) || {}).state || "–";
    r.querySelectorAll(".fseg button").forEach((x) => { x.setAttribute("aria-pressed", String(x.dataset.f === stufe)); x.classList.toggle("pending", x.dataset.f === "Aktiv" && !!this._fPending); });
    const days = this._v(f.days) || 14, on = (this._s(f.active) || {}).state === "on";
    const box = r.querySelector(".fconfirm");
    box.hidden = !this._fPending;
    const cap = this._capKwh();
    box.querySelector("p").textContent = this._t("full.confirm", { n: Math.round(days), kwh: cap != null ? cap.toLocaleString(this._lang(), { maximumFractionDigits: 1 }) : "?" });
    // „zuletzt voll“: genau 00:00:00 = noch nicht bekannt (neuer Helfer)
    const ls = this._s(f.last), ts = ls && ls.attributes && !/00:00:00$/.test(String(ls.state)) ? Number(ls.attributes.timestamp) * 1000 : 0;
    const d0 = new Date(); d0.setHours(0, 0, 0, 0);
    const dd = (ms) => new Date(ms).toLocaleDateString(this._lang(), { day: "2-digit", month: "2-digit" });
    let t, cls = "", due = Infinity;
    const sk = this._fullSkipTs(), skip = sk > Date.now() && stufe !== "Aus";
    if (on) { t = this._t("full.st_run"); cls = "on"; }
    else if (!(ts > 86400e3)) t = this._t("full.st_unknown");
    else {
      const l0 = new Date(ts); l0.setHours(0, 0, 0, 0);
      const n = Math.round((d0 - l0) / 86400e3), ago = n <= 0 ? this._t("full.today") : this._t("full.ago", { n });
      due = ts + days * 86400e3;
      if (Date.now() >= due && skip) t = this._t("full.st_due_skip", { ago, date: dd(ts), t: this._fpT(sk) });
      else if (Date.now() >= due) {
        t = this._t(stufe === "Aktiv" ? "full.st_due_on" : stufe === "Nur erinnern" ? "full.st_due_obs" : "full.st_due_off", { ago, date: dd(ts) });
        cls = stufe === "Aus" ? "" : "obs";
      } else t = this._t("full.st_ok", { ago, date: dd(ts), due: dd(due) });
    }
    const st = r.querySelector(".fst"); st.textContent = t; st.className = "fst " + cls;
    // „Diese Nacht aussetzen“: wenn in den nächsten 24 h fällig (oder schon ausgesetzt, zum Aufheben); nur mit Helfer, nicht beim Laden
    const fs = r.querySelector(".fskip");
    if (fs) {
      fs.hidden = this._readOnly() || on || !(f.skip && this._s(f.skip)) || stufe === "Aus" || !(skip || due <= Date.now() + 86400e3);
      fs.querySelector(".fskb").textContent = this._t(skip ? "full.unskip" : "full.skip");
      fs.querySelector(".fskb").classList.toggle("on", skip);
      fs.querySelector(".fskt").textContent = !skip ? this._t("full.skip_hint") : Date.now() >= due ? this._t("full.skip_after") : this._t("full.skip_until", { t: this._fpT(sk) });
    }
  }
  // Logbuch der Stufen-Helfer (alle 5 min oder bei Änderung neu, force: beim Öffnen des Fensters, höchstens jede Minute):
  // „Letzte Eingriffe“ der Lade-Bremse (7 Tage) und der Rückblick (review.days) aus einer Abfrage
  _loadLog(force) {
    const c = this._config, b = c.brake, h = this._hass;
    if (!(b || c.review) || !h || this._bLogLoading) return;
    if (!h.callWS) { this._rvErr = true; return; }
    const k = b && this._cal ? b.cal : null, ds = b && this._dis ? b.dis : null, gr = b && this._gr ? b.gr : null;
    const rf = c.review && this._res ? c.reserve_follow : null, fu = c.review && this._full ? c.full : null, zp = c.review && this._zp ? c.schedule : null;
    const st = (id) => (this._s(id) || {}).state;
    const sig = (b ? `${st(b.limit)}|${st(b.mode)}` : "") + (k ? `|${st(k.mode)}|${st(k.active)}|${st(k.last)}` : "")
      + (ds ? `|${st(ds.mode)}|${st(ds.active)}` : "") + (gr ? `|${st(gr.mode)}|${st(gr.memo)}` : "")
      + (rf ? `|${st(rf.mode)}|${st(rf.memo)}` : "") + (fu ? `|${st(fu.mode)}|${st(fu.active)}|${st(fu.last)}|${st(fu.skip)}` : "") + (zp ? `|${st(zp.mode)}|${st(zp.memo)}` : "");
    const age = this._bLogAt ? Date.now() - this._bLogAt : Infinity;
    if (force ? age < 60e3 : age < 300e3 && sig === this._bLogSig) return;
    const ids = [b && b.mode, k && k.mode, ds && ds.mode, gr && gr.mode, rf && rf.mode, fu && fu.mode, fu && fu.active, zp && zp.mode, ...(c.review ? this._xList().map((x) => c[x].mode) : [])].filter(Boolean);
    if (!ids.length) return;
    this._bLogLoading = true; this._bLogSig = sig;
    const days = Math.max(b ? 7 : 0, c.review ? c.review.days : 0);
    const at = (e) => (typeof e.when === "number" ? e.when * 1000 : Date.parse(e.when));
    h.callWS({ type: "logbook/get_events", start_time: new Date(Date.now() - days * 86400e3).toISOString(), entity_ids: ids })
      .then((r) => {
        const rows = (Array.isArray(r) ? r : []).slice().sort((x, y) => at(x) - at(y));
        this._rvRows = rows; this._rvErr = false; // mit Zustandswechseln (ohne message) für „seit …“
        if (!b) return;
        const from = Date.now() - 7 * 86400e3, all = rows.filter((e) => e.message && at(e) >= from);
        // Kalibrierhilfe, Entlade-Bremse, Sanftes Netzladen: je höchstens die letzten 2 Einträge, damit die der Lade-Bremse nicht verdrängt werden
        const extra = [k && k.mode, ds && ds.mode, gr && gr.mode].filter(Boolean);
        const L = [...all.filter((e) => e.entity_id === b.mode), ...extra.flatMap((m) => all.filter((e) => e.entity_id === m).slice(-2))];
        if (extra.length) L.sort((x, y) => at(x) - at(y));
        this._bLog = L.slice(-6).reverse();
      })
      .catch(() => { this._bLog = this._bLog || []; this._rvErr = !this._rvRows; })
      .finally(() => {
        this._bLogLoading = false; this._bLogAt = Date.now();
        if (b) this._renderBrake();
        this._renderReview();
        if (c.compact) this._renderChips(st(c.mode_entity));
        if (c.layout) this._renderPage();
      });
  }
  /* ---------- Rückblick: je Automatik Tage mit Eingriff / „hätte“ (Nur beobachten), Warnungen, letzte Meldung ---------- */
  // Zeilen des Rückblicks: Automatiken, deren Stufen-Helfer existiert (ohne Laden & Halten – das startet man von Hand)
  _rvDefs() {
    const c = this._config, b = c.brake, defs = [];
    if (!c.review) return defs;
    if (this._zp) defs.push({ k: "zp", sec: "zp", t: this._t("zp.title"), mode: c.schedule.mode });
    for (const k of this._xList()) defs.push({ k, sec: "x-" + k, t: this._t(`${k}.title`), mode: c[k].mode });
    if (this._full) defs.push({ k: "full", sec: "full", t: this._t("full.title"), mode: c.full.mode, on: c.full.active });
    if (this._res) defs.push({ k: "res", sec: "res", t: this._t("res.title"), mode: c.reserve_follow.mode });
    if (b) {
      defs.push({ k: "brk", sec: "brk", t: this._t("brake.title"), mode: b.mode });
      if (this._gr && b.gr) defs.push({ k: "gr", sec: "bgrid", t: this._t("grid.title"), mode: b.gr.mode });
      if (this._cal && b.cal) defs.push({ k: "cal", sec: "bcal:not(.bgrid):not(.bdis)", t: this._t("cal.title"), mode: b.cal.mode });
      if (this._dis && b.dis) defs.push({ k: "dis", sec: "bdis", t: this._t("dis.title"), mode: b.dis.mode });
    }
    return defs;
  }
  // Einordnung zwischenspeichern, bis neue Logbuch-Zeilen kommen
  _rvData() {
    const c = this._config, rows = this._rvRows, defs = this._rvDefs(), sig = defs.map((d) => d.k).join();
    if (!c.review || !rows) return null;
    if (!this._rvScan || this._rvScan.rows !== rows || this._rvScan.sig !== sig) { const from = Date.now() - c.review.days * 86400e3; this._rvScan = { rows, sig, from, data: aksRevScan(rows, defs, from) }; }
    return this._rvScan;
  }
  // Urteil nach festen Regeln (nur gezählte Tage, keine Empfehlung): c = off | bad | ok | dec | wait, t = Textschlüssel
  _rvVerdict(d, R) {
    const S = (this._s(d.mode) || {}).state, n = (L) => new Set(L.map((x) => aksDay(x.t))).size;
    if (!S || ["Aus", "unavailable", "unknown"].includes(S)) return { c: "off", t: "chk.off" };
    const warn = n(R.warn), did = n(R.did), would = n(R.would);
    if (warn) return { c: "bad", t: "chk.bad", n: warn };
    if (S === "Aktiv") return did ? { c: "ok", t: "chk.acts", n: did } : { c: "ok", t: "chk.ready" };
    // beobachtet: erst nach 3 Tagen „entscheiden“ (seit dem letzten Wechsel auf diese Stufe; ohne Wechsel im Zeitraum: ganzer Zeitraum)
    const sw = R.sw[R.sw.length - 1], since = sw && sw.s === S ? sw.t : null, days = since ? (Date.now() - since) / 86400e3 : this._config.review.days;
    if (would) return days >= 3 ? { c: "dec", t: "chk.decide", n: would, since } : { c: "wait", t: "chk.collect", n: would, since };
    return { c: "wait", t: "chk.wait", since };
  }
  // 7-Tage-Leiste: e Warnung, g eingegriffen, w hätte (beobachtet), o ganzer Tag „Aus“, n vor dem Zeitraum; t = heute
  _rvStrip(R, S, from) {
    const esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
    const has = (L) => new Set(L.map((x) => aksDay(x.t))), E = has(R.warn), G = has(R.did), W = has(R.would), tips = [];
    const stageAt = (t) => { let s = R.sw.length ? null : S; for (const x of R.sw) { if (x.t <= t) s = x.s; else break; } return s; };
    let cells = "";
    for (let i = 6; i >= 0; i--) {
      const a = new Date(); a.setHours(0, 0, 0, 0); a.setDate(a.getDate() - i);
      const t0 = a.getTime(), b = new Date(a); b.setDate(b.getDate() + 1); const t1 = b.getTime(), k = aksDay(t0);
      const cls = t1 <= from ? "n" : E.has(k) ? "e" : G.has(k) ? "g" : W.has(k) ? "w" : stageAt(t0) === "Aus" && !R.sw.some((x) => x.t >= t0 && x.t < t1) ? "o" : "";
      const tip = `${a.toLocaleDateString(this._lang(), { weekday: "short", day: "2-digit", month: "2-digit" })}: ${this._t("chk.c_" + (cls || "none"))}`;
      tips.push(tip); cells += `<i class="${cls}${i ? "" : " t"}" title="${esc(tip)}"></i>`;
    }
    return `<span class="rvx" role="img" aria-label="${esc(tips.join("; "))}">${cells}</span>`;
  }
  _renderReview() {
    const c = this._config, box = this.shadowRoot.querySelector(".rvl");
    if (!c.review || !box) return;
    const defs = this._rvDefs(), D = this._rvData();
    const esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
    const dd = (ms) => new Date(ms).toLocaleDateString(this._lang(), { day: "2-digit", month: "2-digit" });
    const cnt = { on: 0, obs: 0, off: 0, dec: 0, bad: 0 }, warnDays = new Set();
    let html;
    if (!defs.length) html = "";
    else if (!D) html = `<div class="rvc">${esc(this._t(this._rvErr ? "rev.error" : "rev.loading"))}</div>`;
    else html = defs.map((d) => {
      const R = D.data[d.k], S = (this._s(d.mode) || {}).state, V = this._rvVerdict(d, R), n = (L) => new Set(L.map((x) => aksDay(x.t))).size;
      cnt[V.c === "off" ? "off" : S === "Aktiv" ? "on" : "obs"]++;
      if (V.c === "dec" || V.c === "bad") cnt[V.c]++;
      R.warn.forEach((x) => warnDays.add(aksDay(x.t)));
      const parts = [];
      if (R.did.length) parts.push(`<span class="did">${esc(this._t("rev.did", { n: n(R.did) }))}</span>`);
      if (R.would.length) parts.push(`<span class="would">${esc(this._t("rev.would", { n: n(R.would) }))}</span>`);
      if (R.warn.length) parts.push(`<span class="warn">⚠ ${esc(this._t("rev.warn", { n: n(R.warn) }))}</span>`);
      if (!parts.length) parts.push(esc(this._t("rev.none")));
      // Stufe jetzt; „seit …“, wenn der letzte Stufenwechsel im Zeitraum liegt
      const sw = R.sw[R.sw.length - 1], stage = (S == null ? "–" : this._tv("stage.", S)) + (sw && sw.s === S ? " " + this._t("rev.since", { date: dd(sw.t) }) : "");
      const L = R.last, lt = L ? `${dd(L.t)} ${this._time(L.t)}` : "";
      return `<div class="rvr" data-sec="${esc(d.sec)}"><div class="rvh"><span class="rvn">${esc(d.t)}</span><span class="rvs">${esc(stage)}</span><span class="rvv ${V.c}">${esc(this._t(V.t + "_w"))}</span></div>`
        + `<div class="rvb"><div class="rvc">${parts.join(" · ")}</div>${this._rvStrip(R, S, D.from)}</div>`
        + (L ? `<div class="rvm" title="${esc(L.m)}"><b>${esc(this._t("rev.last", { when: lt }))}</b> ${esc(L.m)}</div>` : "") + `</div>`;
    }).join("");
    if (D && defs.length) {
      const pill = (k) => (cnt[k] ? `<span class="${k}">${esc(this._t("chk.sum_" + k, { n: cnt[k] }))}</span>` : "");
      const key = ["w", "g", "e", "o"].map((k) => `<span><i class="${k}"></i>${esc(this._t("chk.k_" + k))}</span>`).join("");
      html = `<div class="rvp">${["on", "obs", "off", "dec", "bad"].map(pill).join("")}</div>${html}<div class="rvk">${key}</div>`;
    }
    this._rvWarn = warnDays.size; this._rvSum = cnt;
    if (html !== this._rvHtml) { this._rvHtml = html; box.innerHTML = html; }
    const sec = box.parentElement;
    if (sec) sec.hidden = !defs.length;
  }
  /* ---------- Prüfstand in der Detailansicht: Urteil und Kurve (Ladestand, Reserve, Einträge der letzten 7 Tage) ---------- */
  _resId() { const c = this._config; return c.hold ? this._holdEnt("reserve") : c.reserve_follow ? this._resEnt() : null; }
  // Ladestand (Stundenmittel der Statistik, sonst Verlauf) und Reserve (Verlauf) ab Mitternacht vor 6 Tagen; erst beim Öffnen, 10 min gemerkt
  async _histLoad() {
    const c = this._config, h = this._hass;
    if (!h || !h.callWS || this._hsBusy || (this._hs && Date.now() - this._hs.at < 600e3)) return;
    this._hsBusy = true;
    const a = new Date(); a.setHours(0, 0, 0, 0); a.setDate(a.getDate() - 6);
    const from = a.getTime(), iso = a.toISOString(), rid = this._resId(), hs = { at: Date.now(), from, soc: [], res: [] };
    const pts = (L) => (L || []).map((x) => [Math.max(from, x.lu != null ? x.lu * 1000 : Date.parse(x.last_updated || x.last_changed)), parseFloat(x.s != null ? x.s : x.state)]).filter(([t, v]) => isFinite(t) && isFinite(v));
    try {
      const st = await h.callWS({ type: "recorder/statistics_during_period", start_time: iso, period: "hour", statistic_ids: [c.soc_entity], types: ["mean"] });
      hs.soc = ((st && st[c.soc_entity]) || []).filter((r) => r.mean != null).map((r) => [(typeof r.start === "number" ? r.start : Date.parse(r.start)) + 1800e3, r.mean]);
    } catch (e) { /* ohne Statistik: Verlauf */ }
    try {
      const ids = [rid, ...(hs.soc.length ? [] : [c.soc_entity])].filter(Boolean);
      if (ids.length) {
        const hi = await h.callWS({ type: "history/history_during_period", start_time: iso, entity_ids: ids, minimal_response: true, no_attributes: true, significant_changes_only: false });
        if (rid) hs.res = pts(hi && hi[rid]);
        if (!hs.soc.length) hs.soc = pts(hi && hi[c.soc_entity]);
      }
    } catch (e) { /* ohne Verlauf: nur Urteil */ }
    try {
      const st = await h.callWS({ type: "recorder/statistics_during_period", start_time: new Date(Date.now() - 13 * 3600e3).toISOString(), period: "5minute", statistic_ids: [c.soc_entity], types: ["mean"] });
      hs.soc5 = ((st && st[c.soc_entity]) || []).filter((r) => r.mean != null).map((r) => [(typeof r.start === "number" ? r.start : Date.parse(r.start)) + 150e3, r.mean]);
    } catch (e) { hs.soc5 = []; }
    if (!hs.soc5.length) hs.soc5 = hs.soc.filter(([t]) => t > Date.now() - 13 * 3600e3);
    const v = this._v(c.soc_entity), r = this._v(rid);
    if (v != null) { hs.soc.push([Date.now(), v]); hs.soc5.push([Date.now(), v]); }
    if (r != null) hs.res.push([Date.now(), r]);
    this._hs = hs; this._hsBusy = false;
    this._renderPage();
  }
  _chkRender(box, k) {
    const c = this._config, D = this._rvData(), d = this._rvDefs().find((x) => x.k === k);
    box.hidden = !D || !d;
    if (box.hidden) return;
    const esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
    const R = D.data[k], V = this._rvVerdict(d, R), v = box.querySelector(".pcv");
    const vh = `<b class="${V.c}">${esc(aksCap(this._t(V.t + "_w")))}</b> ${esc(this._t(V.t, { n: V.n || 0, since: V.since ? new Date(V.since).toLocaleDateString(this._lang(), { day: "2-digit", month: "2-digit" }) : "", days: c.review.days }))}`;
    if (v._h !== vh) { v._h = vh; v.innerHTML = vh; }
    const g = box.querySelector(".pcg"), key = box.querySelector(".pck"), H = this._hs;
    const W = Math.max(260, Math.round(g.clientWidth || 320)), sig = [k, W, H ? H.at : 0, D.rows.length, this._lang()].join("|");
    if (g._k === sig) return;
    g._k = sig;
    if (!H || H.soc.length < 2) { g.innerHTML = `<div class="pcl">${esc(this._t(H ? "chk.nohist" : "chk.loading"))}</div>`; key.innerHTML = ""; return; }
    const Hh = 168, pl = 34, pr = 6, pt = 10, pb = 20, T0 = H.from, T1 = Date.now();
    const x = (t) => pl + ((t - T0) / (T1 - T0)) * (W - pl - pr), y = (q) => pt + (1 - Math.max(0, Math.min(100, q)) / 100) * (Hh - pt - pb), f = (n) => n.toFixed(1);
    const socAt = (t) => { const S = H.soc; let lo = 0, hi = S.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (S[m][0] < t) lo = m + 1; else hi = m; } return S[lo][1]; };
    const step = (L, end) => L.length ? L.map(([t, q], i) => (i ? `H${f(x(t))}V${f(y(q))}` : `M${f(x(t))},${f(y(q))}`)).join("") + `H${f(x(end))}` : "";
    let s = `<svg viewBox="0 0 ${W} ${Hh}" width="${W}" height="${Hh}" role="img" aria-label="${esc(this._t("chk.graph"))}">`;
    for (const q of [0, 50, 100]) s += `<line x1="${pl}" x2="${W - pr}" y1="${f(y(q))}" y2="${f(y(q))}" class="gl"/><text x="${pl - 5}" y="${f(y(q) + 4)}" text-anchor="end">${q} %</text>`;
    for (let i = 0; i < 7; i++) { const a = new Date(T0); a.setDate(a.getDate() + i); const t = a.getTime(); if (i) s += `<line x1="${f(x(t))}" x2="${f(x(t))}" y1="${pt}" y2="${Hh - pb}" class="gd"/>`; s += `<text x="${f(Math.min(x(t + 12 * 3600e3), W - pr - 10))}" y="${Hh - 5}" text-anchor="middle">${esc(a.toLocaleDateString(this._lang(), { weekday: "short" }).replace(/\.$/, ""))}</text>`; }
    if (H.res.length) s += `<path d="${step(H.res, T1)}" class="cr"/>`;
    s += `<path d="${H.soc.map(([t, q], i) => `${i ? "L" : "M"}${f(x(t))},${f(y(q))}`).join("")}" class="cs"/>`;
    // „würde“: Reserve nachführen als Stufenlinie (bis zum nächsten Stufenwechsel), Entlade-Bremse als Strich auf der Höhe der Reserve
    const wr = R.would.map((e) => [e.t, aksRevRes(e.m)]).filter(([, q]) => q != null);
    if (k === "res" && wr.length) { const nx = R.sw.find((e) => e.t > wr[wr.length - 1][0]); s += `<path d="${step(wr, nx ? nx.t : T1)}" class="cw"/>`; }
    else for (const [t, q] of wr) s += `<line x1="${f(x(t) - 6)}" x2="${f(x(t) + 6)}" y1="${f(y(q))}" y2="${f(y(q))}" class="cwt"/>`;
    const dots = [...R.would.map((e) => ["w", e.t]), ...R.did.map((e) => ["g", e.t]), ...R.warn.map((e) => ["e", e.t])].filter(([, t]) => t >= T0).slice(-400);
    for (const [cl, t] of dots) s += `<circle cx="${f(x(t))}" cy="${f(y(socAt(t)))}" r="${cl === "w" ? 3.2 : 3.6}" class="m${cl}"><title>${esc(this._t("chk.c_" + cl))}, ${esc(this._time(t))}</title></circle>`;
    g.innerHTML = s + "</svg>";
    const kk = [["ks", "chk.l_soc"], ...(H.res.length ? [["kr", "chk.l_res"]] : []), ...(k === "res" && wr.length ? [["kw", "chk.l_would"]] : []), ...(R.would.length ? [["mw", "chk.c_w"]] : []), ...(R.did.length ? [["mg", "chk.c_g"]] : []), ...(R.warn.length ? [["me", "chk.c_e"]] : [])];
    key.innerHTML = kk.map(([cl, t]) => `<span><i class="${cl}"></i>${esc(this._t(t))}</span>`).join("");
  }
  _renderBrake() {
    const r = this.shadowRoot, b = this._config.brake;
    if (!b || !r.querySelector(".brk")) return;
    const stufe = (this._s(b.mode) || {}).state || "–";
    r.querySelectorAll(".bseg button").forEach((x) => { x.setAttribute("aria-pressed", String(x.dataset.b === stufe)); x.classList.toggle("pending", x.dataset.b === "Aktiv" && !!this._bPending); });
    r.querySelector(".bconfirm").hidden = !this._bPending;
    const umax = this._v(b.cell_max), start = this._v(b.start), rel = this._v(b.release), lim = this._v(b.limit) || 0;
    const nr = this._v(b.cell_max_no), on = (this._s(b.active) || {}).state === "on";
    const cell = nr ? `M${Math.floor((nr - 1) / 32) + 1}.${((nr - 1) % 32) + 1}` : "";
    const V = (v) => (v == null ? "–" : `${v.toLocaleString(this._lang(), { minimumFractionDigits: 3, maximumFractionDigits: 3 })} V`);
    const st = r.querySelector(".bst");
    let t, cls = "";
    if (stufe === "Aus") t = this._t("bst.off");
    else if (lim > 0 && stufe === "Aktiv") { t = this._t("bst.active", { p: this._kwc(lim), cell, u: V(umax), rel: V(rel) }); cls = "on"; }
    else if (lim > 0) { t = this._t("bst.observe", { p: this._kwc(lim), cell, u: V(umax) }); cls = "obs"; }
    else t = this._t(stufe === "Nur beobachten" ? "bst.ready_observe" : "bst.ready", { cell, u: V(umax), start: V(start) });
    if (on && lim === 0) { t += this._t("bst.still_limited"); cls = "on"; }
    st.textContent = t; st.className = "bst " + cls;
    const le = r.querySelector(".ble");
    const L = this._bLog || [];
    const fmt = (e) => { const d = new Date((typeof e.when === "number" ? e.when * 1000 : Date.parse(e.when))); return `${d.toLocaleDateString(this._lang(), { day: "2-digit", month: "2-digit" })} ${this._time(d.getTime())}`; };
    const km = this._cal ? b.cal.mode : null, dm = this._dis ? b.dis.mode : null, gm = this._gr ? b.gr.mode : null;
    const msg = L.map((e) => (km && e.entity_id === km ? this._t("cal.log", { msg: e.message }) : dm && e.entity_id === dm ? this._t("dis.log", { msg: e.message }) : gm && e.entity_id === gm ? this._t("grid.log", { msg: e.message }) : e.message));
    const html = L.length ? L.map((e) => `<div class="bl"><span>${fmt(e)}</span><span></span></div>`).join("") : `<div class="bl none">${this._t("blog.none")}</div>`, key = html + JSON.stringify(msg);
    if (le._h !== key) { le._h = key; le.innerHTML = html; if (L.length) le.querySelectorAll(".bl span:last-child").forEach((el, i) => { el.textContent = msg[i]; }); }
    this._renderCal();
    this._renderDis();
    this._renderGrid();
  }
  // Sanftes Netzladen: Stufe; während einer Netzladung die erreichte Stufe und ihre Leistung (aus dem Merker)
  _renderGrid() {
    const r = this.shadowRoot, b = this._config.brake, k = b && b.gr;
    if (!k || !r.querySelector(".bgrid")) return;
    const stufe = (this._s(k.mode) || {}).state || "–";
    r.querySelectorAll(".gseg button").forEach((x) => { x.setAttribute("aria-pressed", String(x.dataset.k === stufe)); x.classList.toggle("pending", x.dataset.k === "Aktiv" && !!this._gPending); });
    r.querySelector(".gconfirm").hidden = !this._gPending;
    const umax = this._v(b.cell_max), nr = this._v(b.cell_max_no);
    const cell = nr ? `M${Math.floor((nr - 1) / 32) + 1}.${((nr - 1) % 32) + 1}` : "";
    const V = (v) => (v == null ? "–" : `${v.toLocaleString(this._lang(), { minimumFractionDigits: 3, maximumFractionDigits: 3 })} V`);
    let memo = {};
    try { const t = (this._s(k.memo) || {}).state; memo = t && t.startsWith("{") ? JSON.parse(t) : {}; } catch (e) { memo = {}; }
    const grid = (this._s(this._config.mode_entity) || {}).state === "Laden aus Netz", s = Number(memo.s) || 0, p = Number(memo.p);
    let t, cls = "";
    if (stufe === "Aus") t = this._t("grid.st_off");
    else if (grid && s > 0 && isFinite(p)) { t = this._t(stufe === "Aktiv" ? "grid.st_active" : "grid.st_observe", { p: this._kw(p), s, cell, u: V(umax) }); cls = stufe === "Aktiv" ? "on" : "obs"; }
    else if (stufe === "Nur beobachten") { t = this._t("grid.st_ready_observe", { cell, u: V(umax) }); cls = "obs"; }
    else t = this._t("grid.st_ready", { cell, u: V(umax) });
    const st = r.querySelector(".gst"); st.textContent = t; st.className = "cst gst " + cls;
  }
  // Entlade-Bremse: Stufe, gehaltene Notstromreserve, tiefste Zelle
  _renderDis() {
    const r = this.shadowRoot, k = this._config.brake && this._config.brake.dis;
    if (!k || !r.querySelector(".bdis")) return;
    const stufe = (this._s(k.mode) || {}).state || "–";
    r.querySelectorAll(".dseg button").forEach((x) => { x.setAttribute("aria-pressed", String(x.dataset.k === stufe)); x.classList.toggle("pending", x.dataset.k === "Aktiv" && !!this._dPending); });
    r.querySelector(".dconfirm").hidden = !this._dPending;
    const on = (this._s(k.active) || {}).state === "on", umin = this._v(k.cell_min);
    const V = (v) => (v == null ? "–" : `${v.toLocaleString(this._lang(), { minimumFractionDigits: 3, maximumFractionDigits: 3 })} V`);
    let memo = {};
    try { const t = (this._s(k.memo) || {}).state; memo = t && t.startsWith("{") ? JSON.parse(t) : {}; } catch (e) { memo = {}; }
    const res = this._config.hold ? this._v(this._holdEnt("reserve")) : null, pc = (v) => (v == null || !isFinite(v) ? "–" : `${Math.round(v)} %`);
    let t, cls = "";
    if (on) { t = this._t("dis.st_active", { r: pc(res != null ? res : memo.g), v: pc(memo.v), u: V(umin) }); cls = "on"; }
    else if (stufe === "Aus") t = this._t("dis.st_off");
    else if (stufe === "Nur beobachten") { t = this._t("dis.st_observe", { u: V(umin) }); cls = "obs"; }
    else t = this._t("dis.st_ready", { u: V(umin) });
    const st = r.querySelector(".dst"); st.textContent = t; st.className = "cst dst " + cls;
  }
  _renderCal() {
    const r = this.shadowRoot, k = this._config.brake && this._config.brake.cal;
    if (!k || !r.querySelector(".bcal:not(.bdis):not(.bgrid)")) return;
    const stufe = (this._s(k.mode) || {}).state || "–";
    r.querySelectorAll(".cseg:not(.dseg):not(.gseg) button").forEach((x) => { x.setAttribute("aria-pressed", String(x.dataset.k === stufe)); x.classList.toggle("pending", x.dataset.k === "Aktiv" && !!this._cPending); });
    r.querySelector(".cconfirm:not(.dconfirm):not(.gconfirm)").hidden = !this._cPending;
    const on = (this._s(k.active) || {}).state === "on", umin = this._v(k.cell_min);
    const V = (v) => (v == null ? "–" : `${v.toLocaleString(this._lang(), { minimumFractionDigits: 3, maximumFractionDigits: 3 })} V`);
    // ein neuer Datums-Helfer steht auf „heute 00:00:00“ = noch kein Durchgang
    const ls = this._s(k.last), ts = ls && ls.attributes && !/00:00:00$/.test(String(ls.state)) ? Number(ls.attributes.timestamp) : 0;
    const last = ts > 86400 ? this._t("cal.last", { when: `${new Date(ts * 1000).toLocaleDateString(this._lang(), { day: "2-digit", month: "2-digit", year: "numeric" })} ${this._time(ts * 1000)}` }) : this._t("cal.never");
    let t, cls = "";
    if (on) { const out = this._v(this._config.outwrte_entity); t = this._t("cal.st_active", { p: out != null ? this._kwc(Math.abs(out) / 100 * this._config.max_power_w) : "–", u: V(umin) }); cls = "on"; }
    else if (stufe === "Aus") t = this._t("cal.st_off");
    else if (stufe === "Nur beobachten") { t = this._t("cal.st_observe"); cls = "obs"; }
    else t = this._t("cal.st_ready");
    const st = r.querySelector(".cst:not(.dst):not(.gst)");
    // letzte echte Kalibrierung laut BMS-Ereignislog (Paketteil bmslog), falls vorhanden
    let bms = "";
    // Sensor des Paketteils bmslog, sonst der der Begleit-Integration (ab 0.2.0 liest sie das BMS-Log selbst)
    const lg = this._hass && this._hass.entities ? Object.values(this._hass.entities).find((e) => e.platform === "byd_hvs_logger" && e.translation_key === "letzte_kalibrierung") : null;
    const bs = (k.bms && this._s(k.bms)) || (lg && this._s(lg.entity_id)), bt = bs ? Date.parse(bs.state) : NaN;
    if (isFinite(bt)) bms = this._t("cal.bms", { when: `${new Date(bt).toLocaleDateString(this._lang(), { day: "2-digit", month: "2-digit", year: "numeric" })} ${this._time(bt)}`, soc: (bs.attributes && bs.attributes.letzte_kalibrierung_soc) || "–" });
    st.textContent = t + last + bms; st.className = "cst " + cls;
  }
  // Datum mit Wochentag und Uhrzeit: „Sa., 29.11., 18:00“
  _dt(ms) { return new Date(ms).toLocaleString(this._lang(), { weekday: "short", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }); }
  // seit wann der Schalter an ist (ms); kurz nach dem Start ist „nicht angehoben“ noch normal
  _holdSince() { const s = this._s(this._config.hold.switch), t = s && Date.parse(s.last_changed); return isFinite(t) ? t : 0; }
  _holdUntil() { const s = this._s(this._config.hold.until), ts = s && s.attributes ? Number(s.attributes.timestamp) : NaN; return isFinite(ts) && ts > 86400 ? ts * 1000 : NaN; }
  _renderHold() {
    const r = this.shadowRoot, c = this._config, h = c.hold;
    if (!h || !r.querySelector(".hold")) return;
    const on = (this._s(h.switch) || {}).state === "on", mode = (this._s(c.mode_entity) || {}).state;
    const resId = this._holdEnt("reserve"), res = this._v(resId), before = this._v(h.before) || 0;
    const bk = this._holdEnt("backup"), backup = bk && (this._s(bk) || {}).state === "on";
    const until = this._holdUntil(), uTxt = isFinite(until) ? this._dt(until) : "–";
    const pc = (v) => (v == null ? "–" : `${Math.round(v)} %`);
    const target = this._v(c.target_entity), soc = this._v(c.soc_entity);
    // Knopf
    const btn = r.querySelector(".hbtn");
    btn.textContent = this._t(on ? "hold.stop" : "hold.start"); btn.classList.toggle("on", on); btn.disabled = !resId && !on;
    // Status; Ladesperre (Modul nachrüsten): an = Laden zusätzlich gesperrt
    const block = on && h.block && (this._s(h.block) || {}).state === "on", blockOn = block && (this._s(h.block_marker) || {}).state === "on";
    let t, cls = "", held = false;
    if (!resId) { t = this._t("hold.no_reserve"); cls = "obs"; }
    else if (backup) { t = this._t("hold.st_backup"); cls = "obs"; }
    else if (on && mode === "Laden aus Netz") { t = this._t("hold.st_charge", { target: pc(target), until: uTxt }); cls = "on"; }
    else if (on && before >= 5 && res != null && Math.round(res) > Math.round(before)) { t = this._t(blockOn ? "hold.st_hold_block" : "hold.st_hold", { r: pc(res), until: uTxt }); cls = "on"; held = true; }
    // an, Laden vorbei, aber Reserve nicht angehoben (Schreiben fehlgeschlagen oder Ziel ≤ alte Reserve)
    else if (on && before >= 5 && mode === "Automatik" && res != null && Date.now() - this._holdSince() > 180e3) { t = this._t("hold.st_noraise", { r: pc(res) }); cls = "obs"; }
    else if (on) t = this._t("hold.st_start");
    else if (before >= 5 && res != null && Math.round(res) !== Math.round(before)) { t = this._t("hold.st_restore", { r: pc(res), b: pc(before) }); cls = "obs"; }
    else t = this._t("hold.st_off", { r: pc(res) });
    if (block && !held) t += " · " + this._t(blockOn ? "hold.block_on" : "hold.block_wait");
    const st = r.querySelector(".hst"); st.textContent = t; st.className = "hst " + cls;
    // Eingabefeld „Halten bis“ (nicht überschreiben, während es bedient wird)
    const inp = r.querySelector(".hin");
    if (this.shadowRoot.activeElement !== inp) {
      const d = isFinite(until) ? new Date(until) : null, p = (n) => String(n).padStart(2, "0");
      inp.value = d ? `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}` : "";
    }
    // Bestätigung
    const box = r.querySelector(".hconfirm");
    if (on || this._readOnly() || !resId) this._hPending = false;
    box.hidden = !this._hPending;
    btn.classList.toggle("pending", !!this._hPending);
    if (!this._hPending) { this._fpWant = null; return; }
    const net = this._holdNet();
    const charge = net && soc != null && target != null && soc < target - 0.5;
    const p = this._v(c.power_entity);
    const keep = target != null && soc != null ? Math.max(5, Math.min(Math.round(target), Math.floor(soc))) : target;
    box.querySelector("p").textContent = (charge
      ? this._t("hold.conf_charge", { p: p != null ? this._kwc(p) : "?", target: pc(target), until: uTxt })
      : this._t("hold.conf_hold", { target: pc(keep), until: uTxt })) + this._t("hold.conf_note");
    let bad = !(isFinite(until) && until > Date.now() + 300e3) ? this._t("hold.warn_until") : "";
    const W = this._fpWant, eq = (id, v, e) => v == null || Math.abs((this._v(id) == null ? -1e9 : this._v(id)) - v) < e;
    if (W) {
      if (eq(c.target_entity, W.tgt, 0.01) && eq(c.power_entity, W.p, 0.5) && eq(c.duration_entity, W.dur, 0.01) && Math.abs(until - W.until) < 61e3) this._fpWant = null;
      else bad = this._t(Date.now() - W.at > 15e3 ? "fp.not_set" : "fp.setting");
    }
    const w = box.querySelector(".warn"); w.hidden = !bad; w.textContent = bad;
    box.querySelector(".hgo").disabled = !!bad;
  }

  // Laden & Halten lädt aus dem Netz? Feineinstellung „n“ vor der Kartenoption grid_charge
  _holdNet() { const h = this._config.hold, gc = this._json(h.values).n; return typeof gc === "boolean" ? gc : [0, 1, "0", "1", "true", "false", "on", "off"].includes(gc) ? [1, "1", "true", "on"].includes(gc) : h.grid_charge !== false; }
  _setMode(m) {
    if (!m || !this._hass || this._readOnly()) return;
    this._hass.callService("input_select", "select_option", { entity_id: this._config.mode_entity, option: m });
  }

  _sliderVal(id) {
    const s = this._sliders && this._sliders.find((x) => x.id === id);
    return s && this._dragging ? +s.inp.value : this._v(id);
  }

  _renderConfirm() {
    const r = this.shadowRoot, c = this._config, m = this._pending;
    const box = r.querySelector(".confirm");
    box.hidden = !m;
    if (!m) return;
    const p = this._sliderVal(c.power_entity), target = this._sliderVal(c.target_entity), h = this._sliderVal(c.duration_entity);
    const soc = this._v(c.soc_entity);
    const end = h != null ? this._time(Date.now() + h * 3600e3) : null;
    if (m === "reset") {
      box.querySelector("p").textContent = this._t("conf.reset");
      box.querySelector(".warn").hidden = true; box.querySelector(".go").disabled = false; box.querySelector(".go").textContent = this._t("btn.reset");
      return;
    }
    box.querySelector(".go").textContent = this._t("btn.start");
    const tgt = target != null ? Math.round(target) + " %" : this._t("conf.to_target");
    box.querySelector("p").textContent = this._t(m === "Laden aus Netz" ? "conf.charge" : "conf.discharge", { p: p != null ? this._kwc(p) : "?", target: tgt })
      + (end ? this._t("conf.until_end", { h: Number(h).toLocaleString(this._lang(), { maximumFractionDigits: 2 }), end }) : this._t("conf.end"))
      + (m === "Entladen" ? this._t("conf.discharge_note") : "");
    const warn = box.querySelector(".warn");
    let bad = "";
    if (soc != null && target != null) {
      if (m === "Laden aus Netz" && target <= soc) bad = this._t("warn.charge", { target: Math.round(target), soc: Math.round(soc) });
      if (m === "Entladen" && target >= soc) bad = this._t("warn.discharge", { target: Math.round(target), soc: Math.round(soc) });
    }
    warn.hidden = !bad; warn.textContent = bad;
    box.querySelector(".go").disabled = !!bad;
  }

  /* Was der Wechselrichter laut Steuerregistern gerade tut */
  _inverterText() {
    const c = this._config;
    const ctl = this._s(c.storctl_entity), out = this._v(c.outwrte_entity), inn = this._v(c.inwrte_entity);
    if (!ctl || out == null || inn == null) return { text: "", warn: false };
    const k = String(ctl.state);
    const w = (pct) => this._kwc(Math.abs(pct) / 100 * c.max_power_w);
    const mode = (this._s(c.mode_entity) || {}).state;
    const brakeOn = (this._s(c.brake_active_entity) || {}).state === "on";
    const calOn = (this._s(c.cal_active_entity) || {}).state === "on";
    const ext = mode === "Automatik" && !brakeOn && !calOn; // Helfer sagt Automatik, Register sagen etwas anderes = von außen gesteuert (außer Lade-Bremse/Kalibrierhilfe)
    if (k === "auto" && out >= 99.5 && inn >= 99.5) return { text: this._t("inv.auto"), warn: false, forced: false };
    if (k === "auto") return { text: this._t("inv.auto_rates", { in: Math.round(inn), out: Math.round(out) }) + (ext ? this._t("inv.tap_auto") : ""), warn: true, forced: ext };
    // Steuerung aktiv: Vorzeichen der Raten entscheidet (negativ = erzwungen), unabhängig vom Text des Steuermodus
    if (out < 0) return { text: this._t("inv.force_charge", { p: w(out) }) + (ext ? this._t("inv.external") : ""), warn: ext, forced: ext };
    if (inn < 0) return { text: this._t("inv.force_discharge", { p: w(inn) }) + (ext ? this._t("inv.external") : ""), warn: ext, forced: ext };
    if (brakeOn) return { text: this._t("inv.brake", { p: w(inn) }), warn: false, forced: false };
    if (calOn) return { text: this._t("inv.cal", { p: w(out) }), warn: false, forced: false };
    return { text: this._t("inv.limit", { in: Math.round(inn), out: Math.round(out) }), warn: ext, forced: ext };
  }

  _update() {
    const r = this.shadowRoot, c = this._config;
    if (!r || !r.querySelector(".big") || !this._hass) return;
    const mode = (this._s(c.mode_entity) || {}).state || "–";
    const soc = this._v(c.soc_entity);
    const ro = this._readOnly();
    if (ro) this._pending = null;
    r.querySelector("ha-card").classList.toggle("readonly", ro);
    r.querySelector(".ro").hidden = !ro;
    // Helfer fehlen (z. B. Karte über „Karte hinzufügen“ ohne Helfer-Paket): sagen, statt eine leere Karte zu zeigen
    const miss = this._missingHelpers(), me = r.querySelector(".miss");
    me.hidden = !miss.length;
    if (miss.length && me.dataset.k !== miss.join(",") + this._lng) {
      me.dataset.k = miss.join(",") + this._lng;
      const esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
      const url = this._lng === "de" ? "https://github.com/jdeixi/ha-byd-hvs-hvm-logger/blob/main/fronius-gen24/README.md#einbau"
        : "https://github.com/jdeixi/ha-byd-hvs-hvm-logger/blob/main/fronius-gen24/README.en.md#installation";
      me.innerHTML = `${esc(this._t("miss.helpers", { ids: miss.join(", ") }))} <a href="${url}" target="_blank" rel="noopener">${esc(this._t("miss.link"))}</a>`;
    }
    const chg = this._v(c.charge_entity) || 0, dis = this._v(c.discharge_entity) || 0;
    // Kopf
    const chip = r.querySelector(".chip");
    const holdOn = this._hold && (this._s(c.hold.switch) || {}).state === "on";
    chip.textContent = holdOn && mode === "Automatik" ? this._t("hold.chip") : this._tv("mode.", mode);
    chip.className = "chip " + (holdOn && mode === "Automatik" ? "bat" : mode === "Automatik" ? "auto" : mode === "Laden aus Netz" ? "grid" : "bat");
    r.querySelector(".big").textContent = soc != null ? `${this._socTxt(soc)} %` : "–";
    r.querySelector("ha-card").classList.toggle("cr", this._capKwh() != null);
    const fl = r.querySelector(".flow");
    fl.textContent = chg > 30 ? this._t("flow.charge", { p: this._kwc(chg) }) : dis > 30 ? this._t("flow.discharge", { p: this._kwc(dis) }) : this._t("flow.idle");
    fl.title = chg > 30 ? this._cTip(chg) : dis > 30 ? this._cTip(dis) : "";
    r.querySelector(".bar i").style.width = soc != null ? Math.max(0, Math.min(100, soc)) + "%" : "0";
    // Wechselrichter-Zustand
    const inv = this._inverterText(), eta = this._etaTxt(chg, dis, soc, mode);
    const invEl = r.querySelector(".inv");
    invEl.textContent = inv.text ? inv.text + eta : ""; invEl.classList.toggle("warn", inv.warn);
    if (!inv.text && eta) fl.textContent += eta; // ohne Wechselrichter-Zeile: Uhrzeit hinter „lädt …“
    // Modus-Knöpfe
    r.querySelectorAll(".seg button").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.m === mode));
      b.classList.toggle("pending", b.dataset.m === this._pending);
    });
    // aktiver Modus: Ende anzeigen
    const act = r.querySelector(".active");
    act.hidden = mode === "Automatik" || !!this._pending || !this._s(c.mode_entity); // ohne Modus-Helfer kein „Jetzt beenden“
    if (!act.hidden) {
      const target = this._v(c.target_entity);
      const endS = this._s(c.end_entity);
      const ts = endS && endS.attributes && isFinite(endS.attributes.timestamp) ? endS.attributes.timestamp * 1000 : NaN;
      const tgt = target != null ? Math.round(target) + " %" : this._t("act.target");
      act.querySelector("span").textContent = this._t(mode === "Entladen" ? "act.ends_down" : "act.ends_at", { target: tgt })
        + (isFinite(ts) && ts > Date.now() ? this._t("act.or_latest", { time: this._time(ts) }) : "")
        + (holdOn && mode === "Laden aus Netz" && isFinite(this._holdUntil()) ? this._t("hold.then", { until: this._dt(this._holdUntil()) }) : "")
        + this._t("act.end");
    }
    // Regler (nicht während des Ziehens überschreiben)
    if (!this._dragging) for (const s of this._sliders || []) {
      const st = this._s(s.id);
      if (!st) continue;
      const a = st.attributes || {};
      s.inp.min = a.min ?? 0; s.inp.max = a.max ?? 100; s.inp.step = a.step ?? 1;
      if (s.id === c.power_entity) { s.inp.min = Math.max(+s.inp.min, 500); s.inp.step = 100; }
      s.inp.value = st.state;
      s.out.textContent = s.fmt(+st.state);
      if (s.cr) s.out.title = this._cTip(+st.state);
    }
    if (c.compact) {
      r.querySelector(".sliders").hidden = mode === "Automatik" && !(this._pending && this._pending !== "reset");
      this._renderChips(mode);
    }
    this._renderConfirm();
    this._renderHold();
    if (ro) { this._zPending = false; this._zEdit = null; this._ePending = false; }
    this._renderPlan();
    this._xList().forEach((k) => this._renderX(k));
    this._renderEig();
    this._renderFull();
    if (ro) this._rPending = false;
    this._renderRes();
    if (c.brake) { if (ro) { this._bPending = false; this._cPending = false; this._dPending = false; this._gPending = false; } this._renderBrake(); }
    if (c.review) this._renderReview();
    if (c.brake || c.review) this._loadLog();
    r.querySelectorAll("details.fine").forEach((d) => this._fineRender(d));
    if (c.layout) this._renderPage();
  }
  /* ---------- Seite „Steuerung“ (layout: page) und Kurzfassung für den Akku-Reiter (layout: now) ----------
     Baut keine Einstellung neu: Die Abschnitte aus _build wandern samt ihrer Bedienung je in eine Detailansicht;
     davor stehen, was gerade passiert, und die Liste aller Funktionen. */
  _fnName(k) { return k === "charge" ? this._tv("mode.", "Laden aus Netz") : this._t(({ brk: "brake", gr: "grid" }[k] || k) + ".title"); }
  _fnStage(k) { const c = this._config, b = c.brake || {}, e = { zp: c.schedule, full: c.full, res: c.reserve_follow, brk: b, gr: b.gr, dis: b.dis, cal: b.cal, peaks: c.peaks, feed_in: c.feed_in, winter: c.winter }[k]; return e && e.mode ? { id: e.mode, v: (this._s(e.mode) || {}).state } : null; }
  _pane(k) { return this.shadowRoot.querySelector(`.pp[data-fn="${k}"]`); }
  _page() {
    const r = this.shadowRoot, card = r.querySelector("ha-card"), c = this._config, esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
    const pg = document.createElement("div"), have = Object.keys(AKS_FN).filter((k) => card.querySelector(AKS_FN[k][0]) && (k !== "rev" || this._rvDefs().length)), icon = (g) => `<svg viewBox="0 0 20 20" aria-hidden="true">${AKS_GRP[g][0]}</svg>`;
    const ctl = (k) => (this._fnStage(k) ? `<button class="psw" role="checkbox" data-sw="${k}" aria-label="${esc(this._fnName(k))}"></button>` : k === "charge" || k === "hold" ? `<button class="pst" data-st="${k}"></button>` : `<i aria-hidden="true">›</i>`);
    pg.className = "pg";
    pg.innerHTML = `<div class="pgi"><div class="pl"><section class="pc pnow"><h2></h2><p></p><div class="pa"></div><div class="pown"></div>${c.timeline !== false && c.layout === "page" ? `<div class="pfp"><div class="fph"><b>${esc(this._t("fp.title"))}</b>${this._hold && !this._readOnly() ? `<div class="fpm" role="group" aria-label="${esc(this._t("fp.title"))}"><button data-fpm="view" aria-pressed="true">${esc(this._t("fp.view"))}</button><button data-fpm="plan" aria-pressed="false">${esc(this._t("fp.plan"))}</button></div>` : ""}</div><div class="fpc"><div class="fpg"></div><button class="fpd" role="slider" aria-label="${esc(this._t("fp.handle"))}" hidden></button></div><div class="fpk"></div><div class="fpi"></div><div class="fpp" hidden><div class="fpb"></div><div class="fpw" role="group" aria-label="${esc(this._t("sl.power"))}"></div><dl></dl><div class="fpx" hidden></div><div class="btns"><button class="fpgo">${esc(this._t("fp.go"))}</button><button class="fpno">${esc(this._t("fp.no"))}</button></div><div class="fpn">${esc(this._t("fp.note"))}</div></div><div class="fps"></div></div>` : ""}<div class="pwn"></div></section>${Object.keys(AKS_GRP).map((g) => {
      const L = AKS_GRP[g][1].filter((k) => have.includes(k));
      return L.length ? `<section class="pc pgr">${g === "rev" ? "" : `<h3>${icon(g)}${esc(this._t("pg." + g))}</h3>`}${L.map((k) => `<div class="pr" data-fn="${k}"><button class="prn" data-go="${k}"><b>${esc(this._fnName(k))}</b><span></span></button>${ctl(k)}</div>`).join("")}</section>` : "";
    }).join("")}</div><div class="pd"><button class="pback">‹ ${esc(this._t("pg.back"))}</button><section class="pc"><div class="pdi">${have.map((k) => `<div class="pp" data-fn="${k}" hidden><h2 tabindex="-1">${esc(this._fnName(k))}</h2><p>${esc(this._t("d." + k))}</p><div class="phint" hidden></div>${this._rvDefs().some((d) => d.k === k) ? `<div class="pchk" hidden><div class="pcv"></div><div class="pcg"></div><div class="pck"></div></div>` : ""}${this._fnStage(k) ? `<div class="plog" hidden><div class="blh">${esc(this._t("brake.log"))}</div><div></div></div>` : ""}<div class="prel"></div></div>`).join("")}</div></section></div></div>`;
    card.append(pg); // erst einhängen: Teile der Lade-Bremse stecken noch ineinander
    for (const k of have) {
      const p = pg.querySelector(`.pp[data-fn="${k}"]`), at = p.querySelector(".phint");
      for (const s of AKS_FN[k][0] === ".seg" ? [".seg", ".confirm", ".active"] : [AKS_FN[k][0]]) at.before(card.querySelector(s));
      const R = (key, list) => { const L = list.filter((x) => x !== k && have.includes(x)); return L.length ? `<div><span>${esc(this._t("rel." + key))}</span><div>${L.map((x) => `<button data-go="${x}">${esc(this._fnName(x))}</button>`).join("")}</div></div>` : ""; };
      const inv = (m) => Object.keys(m).filter((x) => m[x].includes(k));
      p.querySelector(".prel").innerHTML = R("uses", AKS_USES[k] || []) + R("over", inv(AKS_YIELD)) + R("yield", AKS_YIELD[k] || []) + R("slow", AKS_SLOW[k] || []) + R("slowed", inv(AKS_SLOW)) + R("used", inv(AKS_USES));
    }
    // Rest der Karte (Kopf, Ladestand) bleibt für _update im Dokument, aber unsichtbar
    const rest = document.createElement("div"); rest.hidden = true;
    for (const e of [...card.children]) if (!e.matches(".ro, .pg, .miss")) rest.append(e);
    card.append(rest); card.classList.add(c.layout === "now" ? "lnow" : "lpage");
    // Regler: − und + daneben (hinter dem Regler im Dokument, sonst löste ein Tipp auf die Beschriftung das Minus aus)
    card.querySelectorAll(".sl").forEach((sl) => {
      const inp = sl.querySelector("input[type=range]"), name = (sl.querySelector(".sn").textContent || "").trim();
      for (const [d, t, k] of [[-1, "−", "pg.less"], [1, "+", "pg.plus"]]) {
        const b = document.createElement("button"); b.type = "button"; b.className = d < 0 ? "sm" : "sp"; b.textContent = t; b.setAttribute("aria-label", this._t(k, { name }));
        b.addEventListener("click", (ev) => {
          ev.preventDefault();
          if (this._readOnly()) return;
          if (d < 0) inp.stepDown(); else inp.stepUp();
          inp.dispatchEvent(new Event("input", { bubbles: true }));
          clearTimeout(inp._t); inp._t = setTimeout(() => inp.dispatchEvent(new Event("change", { bubbles: true })), 600); // mehrere Tipps: nur einmal schreiben
        });
        sl.append(b);
      }
    });
    pg.addEventListener("input", (ev) => { if (ev.target.type === "range") this._renderPage(); });
    pg.addEventListener("click", (ev) => {
      const b = ev.target.closest("button"), d = b ? b.dataset : {};
      if (!b) return;
      if (b.matches(".pback")) { pg.classList.remove("open"); const row = pg.querySelector(`.pr[data-fn="${this._fn}"]`); if (row) row.scrollIntoView({ block: "center" }); }
      else if (d.go) this._go(d.go, d.ask);
      else if (d.act) { if (!this._readOnly()) { this._stopNow(d.act); this._buzz("medium"); } }
      else if (d.st) { if (this._running(d.st)) this._stopNow(d.st); else this._go(d.st, "1"); }
      else if (d.sw) {
        if (this._readOnly()) return; // gesperrt ist er sonst nur per CSS, die Tastatur käme noch durch
        const on = this._fnStage(d.sw).v === "Aktiv", off = this._pane(d.sw).querySelector(`${AKS_STG} [data-f=Aus], ${AKS_STG} [data-b=Aus], ${AKS_STG} [data-k=Aus], ${AKS_STG} [data-r=Aus]`);
        if (on) off.click(); else this._go(d.sw, "1"); // einschalten immer mit der Rückfrage der Funktion
      }
      else if (d.auto) { history.pushState(null, "", "/config/automation/edit/" + d.auto); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false }, bubbles: true, composed: true })); }
    });
    if (pg.querySelector(".pfp")) this._fpEvents(pg.querySelector(".pfp"));
    this._phone(pg);
    // Höhe festhalten (siehe Fenster „Automatiken“): Safari und die HA-App rechnen beim Auffrischen kurz ohne die neuen Texte
    if (this._pgRo) this._pgRo.disconnect();
    this._pgRo = new ResizeObserver((L) => L.forEach((e) => { e.target.parentElement.style.minHeight = `${e.borderBoxSize && e.borderBoxSize[0] ? e.borderBoxSize[0].blockSize : e.target.offsetHeight}px`; }));
    this._pgRo.observe(pg.querySelector(".pgi")); this._pgRo.observe(pg.querySelector(".pdi"));
    if (this._chkRo) this._chkRo.disconnect();
    this._chkRo = new ResizeObserver(() => { const b = this._fn && this._pane(this._fn).querySelector(".pchk"); if (b && !b.hidden) this._chkRender(b, this._fn); });
    pg.querySelectorAll(".pcg").forEach((g) => this._chkRo.observe(g));
    if (this._hass) this._show(have.includes(this._fn) ? this._fn : ["zp", "full", ...have].find((k) => this._running(k)) || "charge"); // anfangs, was gerade läuft
  }
  // Funktion in der Detailansicht zeigen; Ziel, Leistung und Höchstdauer gehören zu Laden aus Netz und zu Laden & Halten
  _show(k) {
    const p = this._pane(k);
    if (!p) return;
    this._fn = k;
    this.shadowRoot.querySelectorAll(".pp").forEach((x) => { x.hidden = x !== p; });
    this.shadowRoot.querySelectorAll(".pr").forEach((x) => x.classList.toggle("sel", x.dataset.fn === k));
    if (k === "charge" || k === "hold") p.querySelector(".phint").before(this.shadowRoot.querySelector(".sliders"));
    const f = k === "hold" && p.querySelector("details.fine");
    if (f) p.querySelector(".phint").before(f); // Feineinstellungen hinter Ziel, Leistung und Höchstdauer
    if (p.querySelector(".pchk")) this._histLoad();
    this._more(k);
  }
  // öffnen; ask = gleich die Rückfrage zum Einschalten zeigen. Im Akku-Reiter: zur Seite „Steuerung“ springen
  _go(k, ask) {
    const c = this._config, r = this.shadowRoot;
    if (c.layout === "now") {
      AkkuSteuerungCard.want = { k, ask };
      const h = "#" + (typeof c.page === "string" ? c.page : "steuerung");
      if (location.hash === h) window.dispatchEvent(new Event("location-changed")); else location.hash = h;
      return;
    }
    const pg = r.querySelector(".pg"), pd = r.querySelector(".pd");
    if (k) {
      this._pending = null; this._xPend = {}; // offene Rückfragen der anderen Funktionen schließen
      if (k !== "hold") this._fpWant = null;
      for (const x of ["_hPending", "_zPending", "_bPending", "_cPending", "_gPending", "_dPending", "_fPending", "_rPending", "_ePending", "_eDrag"]) this[x] = false;
      this._show(k); pg.classList.add("open"); pd.scrollTop = 0;
      if (ask && !this._readOnly()) {
        this._buzz("light");
        if (k === "charge") this._choose(ask === "reset" ? "Automatik" : "Laden aus Netz");
        else if (k === "hold") { const b = r.querySelector(".hbtn"); if (!this._running("hold")) b.click(); }
        else { const b = this._pane(k).querySelector(`${AKS_STG} [data-f=Aktiv], ${AKS_STG} [data-b=Aktiv], ${AKS_STG} [data-k=Aktiv], ${AKS_STG} [data-r=Aktiv]`); if (b) b.click(); }
      }
      this._update();
    }
    // am Handy beginnt die Detailansicht oben, am Mac steht sie neben der Liste
    if (!k || getComputedStyle(r.querySelector(".pback")).display !== "none") (k ? pd : r.querySelector("ha-card")).scrollIntoView({ block: "start" });
  }
  _running(k) {
    const c = this._config, on = (id) => !!id && (this._s(id) || {}).state === "on", b = c.brake || {};
    if (k === "charge") { const m = (this._s(c.mode_entity) || {}).state; return m === "Laden aus Netz" || m === "Entladen"; }
    if (k === "eig") return !!this._eig && !this._eigBy() && (this._s(this._eigEnt("mode")) || {}).state === "manual";
    if (k === "peaks" || k === "feed_in") return this._xList().includes(k) && (k === "peaks" ? -1 : 1) * this._xMemo(k) > 0;
    if (k === "winter") return this._xList().includes(k) && this._running("hold") && this._json(c.winter.memo).s === "an";
    if (k === "zp") return !!this._zp && this._running("hold") && this._json(c.schedule.memo).s === "an";
    return { hold: this._hold && on(c.hold.switch), full: this._full && on(c.full.active), brk: on(b.active), cal: this._cal && b.cal && on(b.cal.active), dis: this._dis && b.dis && on(b.dis.active) }[k] || false;
  }
  _stopNow(k) {
    if (k === "hold") this._hass.callService("input_boolean", "turn_off", { entity_id: this._config.hold.switch }); // beendet auch das Laden und stellt die Reserve zurück
    else this._setMode("Automatik");
  }
  _resNow() { const c = this._config; return this._v(c.hold ? this._holdEnt("reserve") : c.reserve_follow ? this._resEnt() : null); }
  // was gerade passiert: t Satz, s Erklärung, by Funktion, die steuert, a Knöpfe
  _now() {
    const c = this._config, pc = (v) => (v == null ? "–" : `${Math.round(v)} %`), R = (k) => this._running(k), q = (s) => { const e = this.shadowRoot.querySelector(s); return e ? e.textContent : ""; };
    const mode = (this._s(c.mode_entity) || {}).state, soc = this._v(c.soc_entity), res = this._resNow(), inv = this._inverterText(), chg = this._v(c.charge_entity) || 0, dis = this._v(c.discharge_entity) || 0;
    const stop = (k) => [{ t: this._t("btn.stop"), act: k }], hold = R("hold"), bk = c.hold && this._holdEnt("backup"), lock = c.hold && (this._s(c.hold.block_marker) || {}).state === "on";
    if (bk && (this._s(bk) || {}).state === "on") return { t: this._t("now.backup"), s: "" };
    if (inv.forced && !lock) return { t: this._t("now.ext"), s: inv.text, a: [{ t: this._t("btn.reset"), go: "charge", ask: "reset" }], warn: 1 };
    const by = R("zp") ? "zp" : R("winter") ? "winter" : hold ? "hold" : R("full") ? "full" : null;
    if (R("charge")) return { t: this._t(mode === "Entladen" ? "now.discharge" : "now.charge", { target: pc(this._v(c.target_entity)) }), s: q(".active span"), by, a: stop(hold ? "hold" : "charge") };
    if (hold) {
      const u = this._holdUntil(), ok = this._pane("hold").querySelector(".hst").classList.contains("on"), until = isFinite(u) ? (u - Date.now() < 72e6 ? this._time(u) : this._dt(u)) : "–";
      return ok ? { t: this._t("now.hold", { r: pc(res), until }), s: this._t("now.hold_sub"), by, a: stop("hold") } : { t: this._fnName("hold"), s: aksCap(q(".hst")), a: stop("hold"), warn: q(".hst.obs") !== "" };
    }
    for (const [k, t, s] of [["dis", "now.stop", ".dst"], ["brk", "now.brake", ".bst"], ["cal", "now.cal", ".cst:not(.dst):not(.gst)"]]) if (R(k)) return { t: this._t(t), s: aksCap(q(s)), by: k };
    for (const [k, t] of [["feed_in", "now.feed"], ["peaks", "now.draw"]]) if (R(k)) return { t: this._t(t, { p: this._kw(Math.abs(this._xMemo(k))) }), s: "", by: k };
    const eta = this._etaTxt(chg, dis, soc, mode), low = res != null && soc != null && soc <= res + 0.5 && chg <= 30 && dis <= 30;
    const a = [{ t: this._t("pg.grid_charge"), go: "charge", ask: "1" }, ...(this._hold ? [{ t: this._fnName("hold"), go: "hold", ask: "1" }] : [])];
    return { t: chg > 30 ? this._t("now.chg", { p: this._kw(chg) }) : dis > 30 ? this._t("now.dis", { p: this._kw(dis) }) : this._t(low ? "now.stop" : "now.idle"), s: low ? this._t("now.low_sub", { r: pc(res) }) : this._t("now.auto") + eta, a };
  }
  // Stellschrauben des Wechselrichters und wer sie gerade hält: {l Beschriftung, v Wert, o wer (Text), k Funktion zum Öffnen, cls on|free|warn}.
  // Steuermodus (mit den Lade-/Entladegrenzen der Bremsen), Notstromreserve, Netz-Ladeleistung, Zielwert am Zähler – nur, was die Karte kennt
  _owners() {
    const c = this._config, b = c.brake || {}, L = [], R = (k) => this._running(k), res = this._resNow(), free = this._t("own.free");
    const pct = (id) => { const v = this._v(id); return v == null ? "–" : this._kw((Math.abs(v) / 100) * c.max_power_w); };
    const add = (l, v, k, o, cls) => L.push({ l: this._t("own." + l), v, k, o: o != null ? o : k ? this._fnName(k) : free, cls: cls || (k ? "on" : "free") });
    const mode = (this._s(c.mode_entity) || {}).state, chg = R("charge"), by = R("zp") ? "zp" : R("winter") ? "winter" : R("hold") ? "hold" : R("full") ? "full" : null;
    const inv = this._inverterText(), lock = c.hold && (this._s(c.hold.block_marker) || {}).state === "on", bk = c.hold && this._holdEnt("backup");
    if (bk && (this._s(bk) || {}).state === "on") add("mode", this._t("own.backup_v"), null);
    else if (chg) add("mode", this._tv("mode.", mode), by || "charge", by ? null : this._t("own.hand"));
    else if (inv.forced && !lock) add("mode", this._t("own.ext_v"), "charge", this._t("own.ext"), "warn");
    else if (lock) add("mode", this._t("own.lock_v"), "hold", this._t("own.lock"));
    else if (R("brk")) add("mode", `${this._t("own.charge")} ${pct(c.inwrte_entity)}`, "brk");
    else if (R("cal")) add("mode", `${this._t("own.discharge")} ${pct(c.outwrte_entity)}`, "cal");
    else if (c.storctl_entity || c.mode_entity) add("mode", this._tv("mode.", "Automatik"), null);
    if (R("brk") && R("cal")) add("mode", `${this._t("own.discharge")} ${pct(c.outwrte_entity)}`, "cal"); // beide Bremsen: zweite Kachel
    const m = this._res && this._fnStage("res").v === "Aktiv" ? this._json(c.reserve_follow.memo) : {};
    const f = R("hold") && this._pane("hold") && this._pane("hold").querySelector(".hst.on") && !chg ? "hold" : R("dis") ? "dis" : m.s > 0 && !this._resPause() ? "res" : null;
    if (res != null) add("floor", `${Math.round(res)} %`, f, f ? null : this._t("own.base"));
    if (c.power_entity) {
      const g = this._gr && b.gr && this._fnStage("gr").v === "Aktiv" && chg ? this._json(b.gr.memo) : {};
      if (chg && mode === "Laden aus Netz") { if (g.s > 0 && isFinite(g.p)) add("grid", this._kw(Number(g.p)), "gr"); else add("grid", this._kw(this._v(c.power_entity) || 0), by || "charge", by ? null : this._t("own.hand")); }
      else add("grid", "–", null, this._t("own.idle"));
    }
    if (this._eig || this._xList().length) {
      const x = ["feed_in", "peaks"].find(R), w = x ? this._xMemo(x) : R("eig") ? this._v(this._eigEnt("target")) : null;
      if (w != null && (x || R("eig"))) add("meter", w ? this._t(w > 0 ? "own.in" : "own.out", { p: this._kw(Math.abs(w)) }) : "0 W", x || "eig");
      else add("meter", "0 W", null);
    }
    return L;
  }
  // Einstellungen, die sich in die Quere kommen: k Funktion, t Text, to = dort ändern, soft = nur in der Detailansicht
  _hints() {
    const c = this._config, H = [], A = (k) => (this._fnStage(k) || {}).v === "Aktiv", add = (k, t, o) => H.push({ k, t, ...o }), T = (k, v) => this._t(k, v), pc = (v) => `${Math.round(v)} %`, X = this._xList(), own = this._running("eig"), rs = this._res && A("res") ? this._v(c.reserve_follow.start) : null;
    if (this._zp && A("zp") && !this._zpSlots().some((s) => s.on)) add("zp", T("zp.st_none"));
    for (const k of X) if (A(k)) {
      const v = this._xVal(k);
      if (k === "peaks" && !v.la && !v.ka) add(k, T("hint.peaks"));
      else if ((k === "feed_in" || v.ka) && !v.m.length) add(k, T("feed_in.st_none"));
      else if ((k === "feed_in" || v.ka) && own) add(k, T("hint.eig"), { to: "eig" });
      else if (k === "feed_in" && rs != null && v.s < rs) add(k, T("hint.feed", { start: pc(rs), name: this._fnName("res") }), { to: "res" });
    }
    const cal = (c.brake || {}).cal;
    if (this._cal && cal && (this._fnStage("cal") || {}).v !== "Aus" && rs != null && rs >= (Number(cal.start_soc) || 30)) add("cal", T("hint.cal", { start: pc(rs), name: this._fnName("res") }), { to: "res" });
    // Höchstdauer reicht nicht bis zum Ziel
    const soc = this._v(c.soc_entity), tg = this._sliderVal(c.target_entity), p = this._sliderVal(c.power_entity), d = this._sliderVal(c.duration_entity), cap = this._capAll(), n = (v) => v.toLocaleString(this._lang(), { maximumFractionDigits: 1 });
    if (cap && p > 0 && d > 0 && soc != null && tg > soc) { const h = (((tg - soc) / 100) * cap * 1000) / p; if (h > d + 0.25) for (const k of ["charge", "hold"]) add(k, T("hint.dur", { target: pc(tg), h: n(h), d: n(d) }), { soft: 1 }); }
    return H;
  }
  // Werte, die nur in der Automation stehen: Link dorthin (für Admins, aus „Verwandtes“ des Stufen-Helfers)
  async _more(k) {
    const s = this._fnStage(k), p = this._pane(k), h = this._hass;
    if (!s || !h || !h.callWS || this._readOnly() || p.querySelector(".pmore")) return;
    const e = document.createElement("div"); e.className = "pmore"; p.append(e);
    try {
      const x = await h.callWS({ type: "search/related", item_type: "entity", item_id: s.id }), L = (x.automation || []).map((id) => h.states[id]).filter((a) => a && a.attributes && a.attributes.id);
      if (L.length) { e.textContent = this._t("pg.more"); for (const a of L.slice(0, 2)) { const b = document.createElement("button"); b.dataset.auto = a.attributes.id; b.textContent = a.attributes.friendly_name || a.attributes.id; e.append(b); } }
    } catch (err) { /* ohne Recht oder ohne Suche: kein Link */ }
  }
  /* ---------- Fahrplan (Kopf der Seite „Steuerung“): Ladestand −12 h … +24 h, Prognose, Laden & Halten zum Ziehen ----------
     Geplant wird nur, wenn nichts lädt oder hält: Ziel, Leistung und Höchstdauer gelten auch für Laden aus Netz, Zeitplan und
     Vollladen. „Plan starten“ schreibt die Werte wie die Regler und öffnet die Rückfrage von Laden & Halten; „Starten“ dort
     erst, wenn alle Werte in HA angekommen sind. */
  _fpBusy() { return ["hold", "charge", "zp", "full"].find((k) => this._running(k)) || null; }
  _fpT(ms) { const d = new Date(ms), n = new Date(); return d.toDateString() === n.toDateString() ? this._time(ms) : `${d.toLocaleDateString(this._lang(), { weekday: "short" }).replace(/\.$/, "")} ${this._time(ms)}`; }
  _fpSnap(id, v) {
    const a = (this._s(id) || {}).attributes || {}, st = Number(a.step) > 0 ? Number(a.step) : 1;
    let x = Math.round(v / st) * st;
    if (isFinite(Number(a.min))) x = Math.max(Number(a.min), x);
    if (isFinite(Number(a.max))) x = Math.min(Number(a.max), x);
    return +x.toFixed(4);
  }
  // Höchstdauer, die zum Plan passt (Ladedauer + 15 min, auf den Schritt des Helfers aufgerundet); over = länger als der Helfer erlaubt
  _fpDur(h) {
    const id = this._config.duration_entity;
    if (!id) return { dur: null };
    const a = (this._s(id) || {}).attributes || {}, st = Number(a.step) > 0 ? Number(a.step) : 0.5, mx = isFinite(Number(a.max)) ? Number(a.max) : 24, need = Math.ceil((h + 0.25) / st - 1e-9) * st;
    return { dur: this._fpSnap(id, Math.min(mx, need)), over: need > mx + 1e-9, max: mx };
  }
  // Plan: im Planen der gezogene, sonst der laufende (nur ansehen)
  _fpPlan() {
    const c = this._config, R = (k) => this._running(k), busy = this._fpBusy();
    if (this._fpMode === "plan" && this._fp && !busy) {
      const soc = this._v(c.soc_entity) || 0, cap = this._capAll() || 0, h = cap && this._fp.p ? Math.max(0, ((this._fp.target - soc) / 100) * cap / (this._fp.p / 1000)) : 0, D = this._fpDur(h);
      return { ...this._fp, dur: D.dur != null ? D.dur : 24, net: this._holdNet() }; // Höchstdauer, die „Plan starten“ setzen wird
    }
    if (R("hold")) return { target: this._v(c.target_entity) || 0, until: this._holdUntil(), p: this._v(c.power_entity) || 0, dur: (this._v(c.duration_entity) || 0) - (Date.now() - this._holdSince()) / 3600e3, net: this._holdNet() && (this._s(c.mode_entity) || {}).state === "Laden aus Netz", run: 1 };
    if (R("charge") && (this._s(c.mode_entity) || {}).state === "Laden aus Netz") {
      const e = this._s(c.end_entity), ts = e && e.attributes ? Number(e.attributes.timestamp) * 1000 : NaN, tg = this._v(c.target_entity) || 0, p = this._v(c.power_entity) || 0, soc = this._v(c.soc_entity) || 0, cap = this._capAll();
      const h = cap && p ? Math.max(0, ((tg - soc) / 100) * cap / (p / 1000)) : 0, until = Math.min(isFinite(ts) ? ts : Infinity, Date.now() + h * 3600e3 + 60e3);
      return { target: tg, until, p, dur: (until - Date.now()) / 3600e3, net: true, run: 1, free: 1 };
    }
    return null;
  }
  _fpSimNow(P) {
    const c = this._config, N = this._nt && this._nt.ok ? this._nt : null, soc = this._v(c.soc_entity);
    if (soc == null) return null;
    const bf = c.hold ? this._v(c.hold.before) : null, res = P && P.run && !P.free && bf >= 5 ? bf : this._resNow() || 0; // läuft Laden & Halten: Reserve ohne Halten
    const S = aksFpSim({ now: Date.now(), soc, res, cap: this._capAll() || 0, k100: N ? N.k100 : 0, prof: N ? N.prof : null, pv: N ? N.pv : null, hours: 24, plan: P && !P.free ? P : P && P.free ? { ...P, net: true } : null });
    if (P && P.free && S.reach == null && S.stop == null) S.stop = P.until; // Laden aus Netz ohne Halten: endet mit dem Ziel
    return S;
  }
  _price() {
    const q = this._priceSrc, cur = (this._hass && this._hass.config && this._hass.config.currency) || "EUR";
    if (!q) return null;
    if (q.n != null) return isFinite(q.n) && q.n > 0 ? { v: q.n, cur } : null;
    const s = this._s(q.id), v = s ? parseFloat(s.state) : NaN, u = String((s && s.attributes && s.attributes.unit_of_measurement) || "");
    if (!isFinite(v) || v <= 0) return null;
    const f = /\/kWh$/i.test(u) ? (/^(ct|cent)/i.test(u) ? 0.01 : 1) : /\/MWh$/i.test(u) ? 0.001 : null; // andere Einheiten: lieber keine Kosten
    return f == null ? null : { v: v * f, cur };
  }
  // Demnächst: nur, was die Karte selbst weiß (E2 „aussetzen bis“ verschiebt den Vollladen hier)
  _fpSoon(S) {
    const c = this._config, L = [], now = Date.now(), R = (k) => this._running(k);
    if (R("hold")) { const u = this._holdUntil(); if (isFinite(u)) L.push({ t: u, k: "hold", txt: this._t("fp.n_hold") }); }
    else if (R("charge")) { const e = this._s(c.end_entity), ts = e && e.attributes ? Number(e.attributes.timestamp) * 1000 : NaN; if (isFinite(ts) && ts > now) L.push({ t: ts, k: "charge", txt: this._t("fp.n_charge") }); }
    if (this._zp && (this._fnStage("zp") || {}).v === "Aktiv" && !R("zp")) { const z = this._zpState(); if ((z.s === "next" || z.s === "soon") && z.from > now) L.push({ t: z.from, k: "zp", txt: this._t("fp.n_zp") }); }
    const due = this._fullDue();
    if (due && !R("full")) L.push({ t: Math.max(due.t, now), k: "full", day: !due.skip, txt: this._t(due.skip ? "fp.n_full_skip" : due.v === "Aktiv" ? "fp.n_full" : "fp.n_full_rem") });
    if (S && S.out && S.out.t > now + 300e3) L.push({ t: S.out.t, txt: this._t(S.out.sun ? "fp.n_sun" : "fp.n_res"), est: 1 });
    return L.sort((a, b) => a.t - b.t).slice(0, 5);
  }
  _fullDue() {
    const f = this._config.full;
    if (!this._full || !f) return null;
    const v = (this._fnStage("full") || {}).v, ls = this._s(f.last), ts = ls && ls.attributes && !/00:00:00$/.test(String(ls.state)) ? Number(ls.attributes.timestamp) * 1000 : 0;
    if (!(v && v !== "Aus" && ts)) return null;
    const t = ts + (this._v(f.days) || 14) * 86400e3, sk = this._fullSkipTs(), skip = sk > Date.now() && sk > t;
    return { t: skip ? sk : t, v, skip }; // ausgesetzt: frühestens danach
  }
  _fpRender(box, force) {
    const c = this._config, ro = this._readOnly(), busy = this._fpBusy();
    if (!this._hs) this._histLoad();
    if (this._fpMode === "plan" && (busy || ro || !this._hold)) this._fpMode = "view";
    const plan = this._fpMode === "plan", P = this._fpPlan(), S = this._fpSimNow(P), soon = this._fpSoon(S);
    const esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
    const fm = box.querySelector(".fpm"); if (fm) fm.hidden = ro;
    box.querySelectorAll(".fpm button").forEach((b) => { b.setAttribute("aria-pressed", String((b.dataset.fpm === "plan") === plan)); if (b.dataset.fpm === "plan") b.disabled = !!busy; });
    // Info-Zeile: Ereignis (angetippt) > Hinweis beim Planen > was läuft
    const fi = box.querySelector(".fpi"), it = this._fpInfo && Date.now() - this._fpInfo.at < 60e3 ? this._fpInfo.t : plan ? this._t("fp.hint_drag") : busy && this._hold && !ro ? this._t("fp.busy", { name: this._fnName(busy) }) : !(this._nt && this._nt.ok) ? this._t("fp.nofc") : "";
    if (fi.textContent !== it) fi.textContent = it;
    // Plan-Kasten
    const pp = box.querySelector(".fpp"); pp.hidden = !plan;
    if (plan && P && S) {
      const pc = (v) => `${Math.round(v)} %`, n1 = (v) => v.toLocaleString(this._lang(), { maximumFractionDigits: 1 }), D = this._fpDur(S.h), pr = this._price();
      const hm = (h) => { const m = Math.round((h * 60) / 5) * 5; return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h${m % 60 ? ` ${m % 60} min` : ""}`; };
      const set = (sel, h) => { const e = box.querySelector(sel); if (e._h !== h) { e._h = h; e.innerHTML = h; } };
      set(".fpb", `${esc(pc(P.target))} <small>${esc(this._t("fp.until", { t: this._fpT(P.until) }))}</small>`);
      const pw = (this._s(c.power_entity) || {}).attributes || {}, mn = Number(pw.min) || 0, mx = Number(pw.max) || 1e9;
      const ch = [...new Set([1000, 1500, 2500, 4000, Math.round(this._v(c.power_entity) || 0), P.p].map((v) => this._fpSnap(c.power_entity, v)))].filter((v) => v >= mn && v <= mx && v > 0).sort((a, b) => a - b);
      set(".fpw", ch.map((v) => `<button data-fpp="${v}" aria-pressed="${v === P.p}">${esc(this._kw(v))}</button>`).join(""));
      const charge = P.net && S.kwh > 0.005, rows = [];
      if (charge) {
        rows.push([this._t("fp.kwh"), `${n1(S.kwh)} kWh`], [this._t("fp.dur"), this._t("fp.v_dur", { h: hm(S.h), p: this._kw(P.p) })]);
        rows.push([this._t("fp.reach"), S.reach ? this._t("fp.v_reach", { t: this._fpT(S.reach) }) : this._t("fp.v_stop", { t: this._fpT(S.stop || P.until) })]);
        if (D.dur != null) rows.push([this._t("fp.maxdur"), `${n1(D.dur)} h`]);
        if (pr) rows.push([this._t("fp.cost"), this._t("fp.v_cost", { c: (S.kwh * pr.v).toLocaleString(this._lang(), { style: "currency", currency: pr.cur }) })]);
      } else rows.push([this._t("fp.kwh"), this._t("fp.v_nocharge", { r: pc(Math.max(5, Math.min(P.target, Math.floor(this._v(c.soc_entity) || 0)))) })]);
      rows.push([this._t("fp.after"), !S.out ? (S.pts.length > 1 && S.pts[S.pts.length - 1][0] > P.until ? this._t("fp.v_far", { t: this._fpT(Date.now() + 24 * 3600e3) }) : "–") : S.out.sun ? this._t("fp.v_sun", { t: this._fpT(S.out.t) }) : this._fpT(S.out.t)]);
      set("dl", rows.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join(""));
      const x = box.querySelector(".fpx"), over = charge && D.over ? this._t("fp.dur_short", { p: this._kw(P.p), target: pc(P.target), h: n1(S.h), d: n1(D.max) }) : "";
      x.hidden = !over; if (x.textContent !== over) x.textContent = over;
    }
    // Demnächst
    const sh = soon.length ? `<div class="fpsh">${esc(this._t("fp.soon"))}</div>` + soon.map((e) => `<${e.k ? `button data-go="${e.k}"` : "div"} class="fpr"><span>${esc(e.day ? new Date(e.t).toLocaleDateString(this._lang(), { weekday: "short", day: "2-digit", month: "2-digit" }) : this._fpT(e.t))}</span><span>${esc(e.txt)}</span>${e.est ? `<small>${esc(this._t("fp.est"))}</small>` : ""}</${e.k ? "button" : "div"}>`).join("") : "";
    const fs = box.querySelector(".fps"); if (fs._h !== sh) { fs._h = sh; fs.innerHTML = sh; }
    // Kurve: höchstens einmal pro Minute neu, sonst nur bei Änderungen; während des Ziehens nur vom Ziehen
    if (this._fpDrag && !force) return;
    const g = box.querySelector(".fpg"), W = Math.max(280, Math.round(g.clientWidth || 320));
    const sig = [W, plan, P ? `${P.target}|${P.until}|${P.p}` : "", this._v(c.soc_entity), this._resNow(), this._hs ? this._hs.at : 0, this._nt ? this._nt.at : 0, Math.floor(Date.now() / 60e3), this._lang(), this._rvScan ? this._rvScan.rows.length : 0].join("~");
    if (!force && g._k === sig) return;
    g._k = sig;
    this._fpDraw(box, W, P, S, soon, plan);
  }
  _fpDraw(box, W, P, S, soon, plan) {
    const c = this._config, g = box.querySelector(".fpg"), hd = box.querySelector(".fpd"), now = Date.now(), H = 3600e3, T0 = now - 12 * H, T1 = now + 24 * H;
    const esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]), f = (n) => n.toFixed(1);
    const small = W < 480, Hh = small ? 230 : 260, pl = 34, pr = 8, pt = 26, lane = 20, pb = 18 + lane;
    const past = this._hs ? (this._hs.soc5 || []).filter(([t]) => t >= T0) : [], res = this._resNow(), soc = this._v(c.soc_entity);
    const fc = S ? S.pts : [], all = [...past.map((p) => p[1]), ...fc.map((p) => p[1]), P ? P.target : 0, res || 0, soc || 0];
    const ymax = plan ? 100 : Math.min(100, Math.ceil((Math.max(20, ...all) + 8) / 10) * 10), ystep = ymax > 60 ? 25 : ymax > 30 ? 10 : 5;
    const x = (t) => pl + ((t - T0) / (T1 - T0)) * (W - pl - pr), y = (v) => pt + (1 - Math.max(0, Math.min(ymax, v)) / ymax) * (Hh - pt - pb);
    const line = (L) => L.map(([t, v], i) => `${i ? "L" : "M"}${f(x(Math.max(T0, Math.min(T1, t))))},${f(y(v))}`).join("");
    this._fpGeo = { T0, T1, pl, pr, pt, pb, W, Hh, ymax, now };
    let s = `<svg viewBox="0 0 ${W} ${Hh}" width="${W}" height="${Hh}" role="img" aria-label="${esc(this._t("fp.aria"))}">`;
    for (let v = 0; v <= ymax; v += ystep) s += `<line x1="${pl}" x2="${W - pr}" y1="${f(y(v))}" y2="${f(y(v))}" class="gl"/><text x="${pl - 5}" y="${f(y(v) + 4)}" text-anchor="end">${v} %</text>`;
    const d0 = new Date(T0); d0.setMinutes(0, 0, 0); d0.setHours(Math.ceil(d0.getHours() / 3) * 3);
    for (let t = d0.getTime(); t <= T1; t += 3 * H) { const d = new Date(t), hr = d.getHours(); if (t < T0 + H || t > T1 - H || (small && hr % 6)) continue; s += `<text x="${f(x(t))}" y="${Hh - 4}" text-anchor="middle"${hr ? "" : ' class="lb"'}>${hr ? hr : esc(d.toLocaleDateString(this._lang(), { weekday: "short" }).replace(/\.$/, ""))}</text>`; }
    // Sonne (Prognose): Balken am Boden, nur relativ
    const pvL = this._nt && this._nt.ok ? [...this._nt.pv].filter(([t]) => t >= T0 && t < T1) : [], pvM = Math.max(0.5, ...pvL.map((p) => p[1])), bw = Math.max(2, (x(H) - x(0)) * 0.6);
    for (const [t, kw] of pvL) if (kw > 0.02) { const hh = (kw / pvM) * (Hh - pt - pb) * 0.28; s += `<rect x="${f(x(t + H / 2) - bw / 2)}" y="${f(y(0) - hh)}" width="${f(bw)}" height="${f(hh)}" rx="2" class="fpv"/>`; }
    if (res != null) s += `<line x1="${pl}" x2="${W - pr}" y1="${f(y(res))}" y2="${f(y(res))}" class="fre"/><text x="${W - pr}" y="${f(y(res) - 5)}" text-anchor="end" class="lb">${esc(this._t("fp.res", { r: `${Math.round(res)} %` }))}</text>`;
    s += `<line x1="${f(x(now))}" x2="${f(x(now))}" y1="${pt - 8}" y2="${f(y(0))}" class="fnw"/><text x="${f(x(now))}" y="${pt - 12}" text-anchor="middle" class="lb">${esc(this._t("fp.now"))}</text>`;
    if (past.length > 1) s += `<path d="${line(past)}" class="fso"/>`;
    // Prognose ohne Plan gestrichelt; mit Plan (oder Laufendem) die Plan-Kurve in der Akzentfarbe
    if (P && S && fc.length > 1) {
      const S0 = plan ? this._fpSimNow(null) : null;
      if (S0 && S0.pts.length > 1) s += `<path d="${line(S0.pts)}" class="ffc dim"/>`;
      s += `<path d="${line(fc)}L${f(x(Math.min(T1, fc[fc.length - 1][0])))},${f(y(0))}L${f(x(now))},${f(y(0))}Z" class="fpa"/><path d="${line(fc)}" class="fpl"/>`;
    } else if (fc.length > 1) s += `<path d="${line(fc)}" class="ffc"/>`;
    // Ereignisse: zurück aus dem Prüfstand (letzte 12 h), voraus aus „Demnächst“
    const ly = Hh - 18 - lane / 2, EV = [], D = this._rvData();
    if (D) for (const d of this._rvDefs()) { const R = D.data[d.k]; for (const [cl, L] of [["w", R.would], ["g", R.did], ["e", R.warn]]) for (const e of L) if (e.t >= T0) EV.push({ t: e.t, cl, txt: `${this._fpT(e.t)} · ${d.t}${e.m ? ": " + e.m : ""}` }); }
    for (const e of soon) if (e.t <= T1) EV.push({ t: e.t, cl: "n", txt: `${e.day ? new Date(e.t).toLocaleDateString(this._lang(), { weekday: "short", day: "2-digit", month: "2-digit" }) : this._fpT(e.t)} · ${e.txt}${e.est ? ` (${this._t("fp.est")})` : ""}` });
    this._fpEv = EV.slice(-60);
    s += `<line x1="${pl}" x2="${W - pr}" y1="${f(ly)}" y2="${f(ly)}" class="fln"/>`;
    this._fpEv.forEach((e, i) => { const X = f(x(e.t)); s += `<g class="fev ${e.cl}" data-i="${i}"><rect x="${f(x(e.t) - 10)}" y="${f(ly - 10)}" width="20" height="20" fill="transparent"/><rect x="${f(x(e.t) - 4.5)}" y="${f(ly - 4.5)}" width="9" height="9" rx="2" transform="rotate(45 ${X} ${f(ly)})"/><title>${esc(e.txt)}</title></g>`; });
    // Griff und Beschriftung
    if (plan && P) {
      const hx = x(Math.min(T1, P.until)), hy = y(P.target), lab = `${Math.round(P.target)} % · ${this._fpT(P.until)}`, lw = lab.length * 7 + 18, lx = Math.min(Math.max(hx - lw / 2, pl), W - pr - lw), up = hy - 38 < 0;
      s += `<rect x="${f(lx)}" y="${f(up ? hy + 16 : hy - 38)}" width="${f(lw)}" height="22" rx="11" class="fhl"/><text x="${f(lx + lw / 2)}" y="${f((up ? hy + 16 : hy - 38) + 15)}" text-anchor="middle" class="fht">${esc(lab)}</text>`;
      hd.hidden = false; hd.style.left = `${f(hx)}px`; hd.style.top = `${f(hy)}px`;
      hd.setAttribute("aria-valuetext", lab); hd.setAttribute("aria-valuenow", String(Math.round(P.target))); hd.setAttribute("aria-valuemin", "10"); hd.setAttribute("aria-valuemax", "100");
    } else hd.hidden = true;
    g.innerHTML = s + "</svg>";
    // Legende
    const k = [["fso", "fp.l_soc"], ...(S && S.pts.length > 1 && !(P && P.run) ? [["ffc", "fp.l_fc"]] : []), ...(P ? [["fpl", plan ? "fp.l_plan" : "fp.l_run"]] : []), ...(res != null ? [["fre", "fp.l_res"]] : []), ...(pvL.length ? [["fpv", "fp.l_pv"]] : [])];
    const kh = k.map(([cl, t]) => `<span><i class="${cl}"></i>${esc(this._t(t))}</span>`).join(""), kb = box.querySelector(".fpk");
    if (kb._h !== kh) { kb._h = kh; kb.innerHTML = kh; }
  }
  // Ziehen (Maus/Stift überall in der Kurve, Finger nur am Griff, Tippen setzt den Punkt), Tastatur am Griff
  _fpEvents(box) {
    const c = this._config, fc = box.querySelector(".fpc"), hd = box.querySelector(".fpd");
    const from = (ev) => {
      const G = this._fpDragGeo || this._fpGeo, r = fc.getBoundingClientRect();
      if (!G || !this._fp) return;
      const px = ev.clientX - r.left, py = ev.clientY - r.top, t = G.T0 + ((px - G.pl) / (G.W - G.pl - G.pr)) * (G.T1 - G.T0), v = (1 - (py - G.pt) / (G.Hh - G.pt - G.pb)) * G.ymax;
      this._fp.target = Math.max(10, Math.min(100, Math.round(v / 5) * 5));
      this._fp.until = Math.max(Date.now() + 30 * 60e3, Math.min(G.T1 - 30 * 60e3, Math.round(t / 900e3) * 900e3));
      this._fpRender(box, true);
    };
    const start = (ev, el) => { if (this._fpMode !== "plan") return; this._fpDrag = { id: ev.pointerId, el, x: ev.clientX, y: ev.clientY, moved: false }; this._fpDragGeo = this._fpGeo; try { el.setPointerCapture(ev.pointerId); } catch (e) { /* ohne Capture */ } };
    hd.addEventListener("pointerdown", (ev) => { ev.preventDefault(); start(ev, hd); });
    fc.addEventListener("pointerdown", (ev) => { if (ev.target === hd || this._fpMode !== "plan") return; if (ev.pointerType !== "touch") { start(ev, fc); from(ev); } else this._fpTap = { x: ev.clientX, y: ev.clientY, id: ev.pointerId }; });
    const move = (ev) => { const d = this._fpDrag; if (!d || d.id !== ev.pointerId) return; d.moved = true; from(ev); };
    const end = (ev) => {
      const d = this._fpDrag;
      if (d && d.id === ev.pointerId) { this._fpDrag = null; this._fpDragGeo = null; this._fpRender(box, true); if (ev.type === "pointerup") hd.focus({ preventScroll: true }); this._buzz("selection"); }
    };
    for (const el of [hd, fc]) { el.addEventListener("pointermove", move); el.addEventListener("pointerup", end); el.addEventListener("pointercancel", end); el.addEventListener("lostpointercapture", end); }
    fc.addEventListener("pointerup", (ev) => { const T = this._fpTap; this._fpTap = null; if (T && T.id === ev.pointerId && Math.hypot(ev.clientX - T.x, ev.clientY - T.y) < 8 && this._fpMode === "plan") { from(ev); this._buzz("selection"); } });
    fc.addEventListener("pointercancel", () => { this._fpTap = null; });
    hd.addEventListener("keydown", (ev) => {
      const k = { ArrowUp: [5, 0], ArrowDown: [-5, 0], ArrowRight: [0, 1], ArrowLeft: [0, -1], PageUp: [10, 0], PageDown: [-10, 0] }[ev.key];
      if (!k || !this._fp) return;
      ev.preventDefault();
      this._fp.target = Math.max(10, Math.min(100, this._fp.target + k[0]));
      this._fp.until = Math.max(Date.now() + 30 * 60e3, Math.min(Date.now() + 23.5 * 3600e3, this._fp.until + k[1] * 900e3));
      this._fpRender(box, true); hd.focus({ preventScroll: true });
    });
    box.addEventListener("click", (ev) => {
      const b = ev.target.closest("button"), e = ev.target.closest(".fev");
      if (e) { const x = this._fpEv && this._fpEv[+e.dataset.i]; if (x) { this._fpInfo = { t: x.txt, at: Date.now() }; this._fpRender(box); } return; }
      if (!b) return;
      if (b.dataset.fpm) {
        ev.stopPropagation();
        if (b.dataset.fpm === "plan" && !this._fpBusy() && !this._readOnly()) {
          const u = this._holdUntil(), p = this._v(c.power_entity) || 1500;
          this._fp = { target: Math.max(10, Math.round((this._v(c.target_entity) || 50) / 5) * 5), until: isFinite(u) && u > Date.now() + 1800e3 && u < Date.now() + 23.5 * 3600e3 ? u : Math.ceil((Date.now() + 6 * 3600e3) / 900e3) * 900e3, p };
          this._fpMode = "plan"; this._fpInfo = null;
        } else this._fpMode = "view";
        this._fpRender(box, true);
      } else if (b.dataset.fpp && this._fp) { ev.stopPropagation(); this._fp.p = +b.dataset.fpp; this._fpRender(box, true); }
      else if (b.matches(".fpno")) { ev.stopPropagation(); this._fpMode = "view"; this._fp = null; this._fpRender(box, true); }
      else if (b.matches(".fpgo")) { ev.stopPropagation(); this._fpStart(box); }
    });
  }
  _fpStart(box) {
    const c = this._config, h = c.hold, P = this._fp;
    if (!P || !h || this._readOnly() || this._fpBusy()) return;
    const tgt = this._fpSnap(c.target_entity, P.target), p = this._fpSnap(c.power_entity, P.p), soc = this._v(c.soc_entity) || 0, cap = this._capAll() || 0;
    const D = this._fpDur(cap && p ? Math.max(0, ((tgt - soc) / 100) * cap / (p / 1000)) : 0), until = Math.round(P.until / 60e3) * 60e3, d = new Date(until), z = (n) => String(n).padStart(2, "0");
    const set = (id, v) => { if (id && v != null && this._v(id) !== v) this._hass.callService("input_number", "set_value", { entity_id: id, value: v }); };
    set(c.target_entity, tgt); set(c.power_entity, p); set(c.duration_entity, D.dur);
    if (Math.abs(this._holdUntil() - until) >= 60e3) this._hass.callService("input_datetime", "set_datetime", { entity_id: h.until, datetime: `${d.getFullYear()}-${z(d.getMonth() + 1)}-${z(d.getDate())} ${z(d.getHours())}:${z(d.getMinutes())}:00` });
    this._fpWant = { tgt, p, dur: D.dur, until, at: Date.now() };
    this._fpMode = "view"; this._fp = null;
    this._go("hold", "1"); // Rückfrage von Laden & Halten; „Starten“ erst, wenn die Werte angekommen sind
    this._fpRender(box, true);
  }
  /* ---------- Handy: zwischen den Funktionen wischen, Feineinstellungen als Blatt von unten ---------- */
  _narrow() { const b = this.shadowRoot.querySelector(".pback"); return !!b && getComputedStyle(b).display !== "none"; }
  _phone(pg) {
    const pd = pg.querySelector(".pd"), pdi = pg.querySelector(".pdi");
    let T = null;
    pd.addEventListener("touchstart", (ev) => { const e = ev.touches[0]; T = ev.touches.length === 1 && !ev.target.closest("input, select, textarea, .fpc, .pcg, .zed, .xm, .pbars") ? { x: e.clientX, y: e.clientY, t: Date.now() } : null; }, { passive: true });
    pd.addEventListener("touchend", (ev) => {
      const e = ev.changedTouches[0], S = T; T = null;
      if (!S || !this._narrow() || Date.now() - S.t > 700) return;
      const dx = e.clientX - S.x, dy = e.clientY - S.y;
      if (Math.abs(dx) < 70 || Math.abs(dx) < 2 * Math.abs(dy)) return;
      const L = [...pg.querySelectorAll(".pr")].map((x) => x.dataset.fn), i = L.indexOf(this._fn), k = L[i + (dx < 0 ? 1 : -1)];
      if (!k) return;
      this._go(k);
      pdi.classList.remove("swl", "swr"); void pdi.offsetWidth; pdi.classList.add(dx < 0 ? "swl" : "swr");
      this._buzz("selection");
    }, { passive: true });
    // Feineinstellungen: am Handy ein Blatt von unten (Dialog: liegt über allem, die Seite bleibt, wo sie war)
    const sh = document.createElement("dialog");
    sh.className = "fsh"; sh.innerHTML = `<div class="fshh"><b>${this._t("fine.title")}</b><button class="fshx" aria-label="${this._t("btn.close")}">✕</button></div>`;
    pg.append(sh);
    const close = () => { if (sh.open) sh.close(); };
    sh.addEventListener("close", () => { const d = sh.querySelector("details.fine"); if (d && sh._home) { d.open = false; sh._home.replaceWith(d); } sh._home = null; });
    sh.addEventListener("click", (ev) => { if (ev.target === sh || ev.target.closest(".fshx")) close(); });
    pg.addEventListener("click", (ev) => {
      const sm = ev.target.closest("details.fine > summary"), d = sm && sm.parentElement;
      if (!d || !this._narrow() || sh.open || d.closest(".fsh")) return;
      ev.preventDefault();
      sh._home = document.createComment("fine"); d.replaceWith(sh._home); sh.append(d);
      d.open = true; sh.showModal(); this._buzz("light");
    });
  }
  // kurzer Vibrationshinweis in der HA-App (wie HA selbst: Ereignis „haptic“)
  _buzz(kind) { this.dispatchEvent(new CustomEvent("haptic", { detail: kind, bubbles: true, composed: true })); }
  /* ---------- Feineinstellungen: Werte, die sonst nur in der Automation stehen (nur Admins) ----------
     Aufklappbar am Ende jedes Abschnitts. Beim Öffnen sucht die Karte die Automation (Verwandtes des Stufen-Helfers, bei Laden & Halten des
     Schalters; die mit allen Eingaben der Funktion) und liest deren Eingaben und Helfer (automation/config). Geschrieben wird nur der
     geänderte Schlüssel in den JSON-Helfer der Automation; ohne Eintrag gilt die Eingabe der Automation. */
  _fineBuild() {
    const r = this.shadowRoot;
    for (const k of Object.keys(AKS_FINE)) {
      const sec = k === "feed_in" ? this._xList().includes(k) && r.querySelector(".x-feed_in") : r.querySelector(AKS_FN[k][0]);
      if (!sec) continue;
      const t = (f, x = "") => this._t(`fine.${k}.${f[0]}${x}`), o = (f) => f[7] || {};
      let h = "", tm = "";
      for (const f of AKS_FINE[k]) { // Uhrzeiten nebeneinander wie „von – bis“
        if (f[2] === "t") { tm += `<label>${t(f)}<input type="time" data-fk="${f[0]}"></label>`; continue; }
        if (tm) { h += `<div class="zf">${tm}</div>`; tm = ""; }
        h += f[2] === "b" ? `<div class="zrow"><button class="zt" data-fk="${f[0]}"><b>${t(f)}</b>${o(f).sub ? `<span>${t(f, "_sub")}</span>` : ""}</button><button class="zsw" role="switch" data-fk="${f[0]}" aria-label="${t(f)}"></button></div>`
          : `<label class="sl"><span class="sn">${t(f)}</span><input type="range" data-fk="${f[0]}" min="${f[3]}" max="${f[4]}" step="${f[5]}"><span class="sv"></span></label>`;
        if (o(f).hint) h += `<div class="fhint">${t(f, "_hint")}</div>`;
      }
      if (tm) h += `<div class="zf">${tm}</div>`;
      const d = document.createElement("details"), F = (e) => AKS_FINE[k].find((f) => f[0] === e.dataset.fk);
      d.className = "fine"; d.dataset.fine = k; d.hidden = true;
      d.innerHTML = `<summary>${this._t("fine.title")}</summary><div class="fmsg fhint"></div><div class="frows">${h}</div><div class="ffoot"><span></span><button class="frs">${this._t("fine.reset")}</button></div>`;
      sec.append(d);
      d.addEventListener("toggle", () => { if (d.open) this._fineLoad(d); });
      d.addEventListener("input", (ev) => { const e = ev.target, f = F(e); if (f && e.type === "range") { d._drag = e; this._fineSv(e, f, +e.value); } });
      d.addEventListener("change", (ev) => {
        const e = ev.target, f = F(e);
        d._drag = null;
        if (!f) return;
        if (f[2] === "t") { if (/^([01]\d|2[0-3]):[0-5]\d/.test(e.value)) this._fineSave(d, { [f[0]]: e.value.slice(0, 5) }); else this._fineRender(d); }
        else this._fineSave(d, { [f[0]]: +(+e.value).toFixed((String(f[5]).split(".")[1] || "").length) });
      });
      d.addEventListener("click", (ev) => {
        const b = ev.target.closest("button"), D = d._d;
        if (!b || !this._fineOk() || !D || D.s !== "ok") return;
        if (b.matches(".frs")) this._fineSave(d, null);
        else if (F(b)) this._fineSave(d, { [b.dataset.fk]: this._fineVal(F(b), this._json(D.ent), D.v) ? 0 : 1 });
      });
    }
  }
  _fineOk() { const h = this._hass; return !!(h && h.callWS && h.user && h.user.is_admin) && !this._readOnly(); } // automation/config dürfen nur Admins
  async _fineLoad(d) {
    const k = d.dataset.fine, h = this._hass, c = this._config;
    if (!this._fineOk() || d._busy) return;
    d._busy = true;
    if (!d._d) { d._d = { s: "load" }; this._fineRender(d); }
    let D = { s: "none" };
    try {
      const x = await h.callWS({ type: "search/related", item_type: "entity", item_id: k === "hold" ? c.hold.switch : this._fnStage(k).id });
      const L = await Promise.all((x.automation || []).map((a) => h.callWS({ type: "automation/config", entity_id: a }).then((y) => y && y.config && y.config.variables, () => null)));
      const v = L.find((y) => y && AKS_FINE[k].every((f) => `${f[1]}_in` in y)), e = v && (k === "feed_in" ? v.feed_values_entity || c.feed_in.values : v.values_entity);
      if (v) D = { s: "ok", v, ent: typeof e === "string" ? e : "", fc: k !== "feed_in" || (typeof v.forecast_entity === "string" && !!v.forecast_entity) };
    } catch (err) { /* ohne Recht oder ohne Suche */ }
    d._busy = false; d._d = D; this._fineRender(d);
  }
  // gültiger Wert wie in der Automation: Eintrag im Helfer (Zahl auf den Bereich begrenzt), sonst die Eingabe
  _fineVal(f, j, v) {
    const x = j[f[0]], d = v[`${f[1]}_in`];
    if (f[2] === "n") { const n = typeof x === "number" || (typeof x === "string" && x.trim() !== "" && isFinite(x)) ? +x : NaN; return isFinite(n) ? Math.min(f[4], Math.max(f[3], n)) : Number(d); }
    if (f[2] === "t") return typeof x === "string" && /^([01]\d|2[0-3]):[0-5]\d$/.test(x) ? x : String(d == null ? "" : d).slice(0, 5);
    return typeof x === "boolean" ? x : [0, 1, "0", "1", "true", "false", "on", "off"].includes(x) ? [1, "1", "true", "on"].includes(x) : !!d;
  }
  _fineFmt(f, n) {
    const o = f[7] || {}, dec = (String(f[5]).split(".")[1] || "").length, num = (m) => `${n.toLocaleString(this._lang(), { minimumFractionDigits: m, maximumFractionDigits: Math.max(m, dec) })}\u00a0${f[6]}`;
    if (!n && o.zero) return this._t("fine." + o.zero);
    return f[6] === "W" ? this._kw(n) : f[6] === "d" ? this._t("pg.day_n", { n }) : f[6] === "V" ? num(Math.max(2, dec)) : f[6] === "A" ? num(1) : num(0);
  }
  _fineSv(e, f, n) {
    const s = e.parentElement.querySelector(".sv"), t = this._fineFmt(f, n);
    if (s.textContent !== t) s.textContent = t;
    e.style.setProperty("--f", `${(((+e.value - f[3]) / (f[4] - f[3])) * 100).toFixed(1)}%`);
  }
  _fineRender(d) {
    const k = d.dataset.fine, D = d._d, q = (s) => d.querySelector(s), set = (e, t) => { if (e.textContent !== t) e.textContent = t; };
    d.hidden = !this._fineOk();
    if (d.hidden || !D) return;
    let m = "";
    if (D.s === "load") m = this._t("fine.load");
    else if (D.s === "none") m = this._t("fine.none");
    else if (!D.fc) m = this._t("fine.noforecast");
    else if (!D.ent || !this._s(D.ent)) m = this._t("fine.helper", { id: D.ent || "input_text" });
    const ok = !m, j = ok ? this._json(D.ent) : {}, act = this.shadowRoot.activeElement;
    if (ok && d._long) m = this._t("fine.long", { id: D.ent, ...d._long });
    set(q(".fmsg"), m); q(".fmsg").hidden = !m; q(".frows").hidden = q(".ffoot").hidden = !ok;
    if (!ok) return;
    for (const f of AKS_FINE[k]) {
      const val = this._fineVal(f, j, D.v);
      d.querySelectorAll(`[data-fk="${f[0]}"]`).forEach((e) => {
        if (f[2] === "b") { if (e.matches(".zsw")) e.setAttribute("aria-checked", String(!!val)); return; }
        if (e === d._drag || (f[2] === "t" && e === act)) return;
        if (e.value !== String(val)) e.value = String(val);
        if (f[2] === "n") this._fineSv(e, f, val);
      });
    }
    const n = AKS_FINE[k].filter((f) => f[0] in j).length;
    set(q(".ffoot span"), this._t(n ? "fine.changed" : "fine.foot", { n })); q(".frs").hidden = !n;
  }
  // nur den geänderten Schlüssel schreiben (null = alle der Funktion entfernen); länger als der Helfer erlaubt → Hinweis statt Schreiben
  _fineSave(d, patch) {
    const D = d._d, st = D && D.ent && this._s(D.ent);
    if (!st || D.s !== "ok" || !this._fineOk()) return;
    const P = d._pend, j = P && P.from === st.state && Date.now() - P.at < 10e3 ? JSON.parse(P.s) : this._json(D.ent); // zweite Änderung, bevor HA die erste meldet
    if (patch) Object.assign(j, patch); else for (const f of AKS_FINE[d.dataset.fine]) delete j[f[0]];
    const s = JSON.stringify(j), max = Number(st.attributes && st.attributes.max) || 100;
    d._long = s.length > max ? { n: s.length, max } : null;
    if (d._long) { this._fineRender(d); return; }
    d._pend = { s, from: st.state, at: Date.now() };
    this._hass.callService("input_text", "set_value", { entity_id: D.ent, value: s });
  }
  _renderPage() {
    const r = this.shadowRoot, c = this._config, pg = r.querySelector(".pg"), W = AkkuSteuerungCard.want;
    if (!pg || !this._hass) return;
    if (W && c.layout === "page") { AkkuSteuerungCard.want = null; requestAnimationFrame(() => { this._go(); if (W.k) this._go(W.k, W.ask); }); } // vom Akku-Reiter: Seite von oben zeigen
    // Sprung aus einer Nachricht: …/steuerung?aks=full öffnet den Vollladen, ?aks=rev den Prüfstand (nur öffnen, nie einschalten)
    const q0 = c.layout === "page" && new URLSearchParams(location.search).get("aks"), q = q0 && Object.prototype.hasOwnProperty.call(AKS_FN, q0) ? q0 : null;
    if (q && this._aksQ !== location.href && this._pane(q)) { this._aksQ = location.href; requestAnimationFrame(() => this._go(q)); }
    const set = (e, t) => { if (e && e.textContent !== t) e.textContent = t; }, html = (e, h) => { if (e._h !== h) { e._h = h; e.innerHTML = h; } }, esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
    const N = this._now(), H = this._hints(), ro = this._readOnly();
    const box = r.querySelector(".pnow"); box.classList.toggle("warn", !!N.warn);
    set(box.querySelector("h2"), N.t); set(box.querySelector("p"), [N.by ? this._t("now.by", { name: this._fnName(N.by) }) : "", N.s].filter(Boolean).join(" "));
    html(box.querySelector(".pa"), ro ? "" : (N.a || []).map((b) => `<button ${b.act ? `data-act="${b.act}"` : `data-go="${b.go}" data-ask="${b.ask}"`}>${esc(b.t)}</button>`).join(""));
    html(box.querySelector(".pown"), this._owners().map((o) => `<${o.k ? `button data-go="${o.k}"` : "div"} class="${o.cls}"><span>${esc(o.l)}</span><b>${esc(o.v)}</b><small>${esc(o.o)}</small></${o.k ? "button" : "div"}>`).join(""));
    html(box.querySelector(".pwn"), H.filter((h) => !h.soft).map((h) => `<button data-go="${h.k}"><span><b>${esc(this._fnName(h.k))}</b><span>${esc(aksCap(h.t))}</span></span><i aria-hidden="true">›</i></button>`).join(""));
    const pc = (v) => (v == null ? "–" : `${Math.round(v)} %`);
    r.querySelectorAll(".pr").forEach((row) => {
      const k = row.dataset.fn, p = this._pane(k), st = AKS_FN[k][1] && p.querySelector(AKS_FN[k][1]), h = H.find((x) => x.k === k && !x.soft), s = this._fnStage(k), run = this._running(k), S = s && s.v;
      // Zustand: erster Teil der Statuszeile, der Rest steht in der Detailansicht
      let t = st ? st.textContent.split(k === "full" ? / – / : / [·–] /)[0] : "", cls = run ? "on" : "";
      if (k === "charge") t = run ? aksCap(r.querySelector(".active span").textContent) : `${this._t("sl.target")} ${pc(this._v(c.target_entity))}, ${this._kw(this._v(c.power_entity) || 0)}`;
      else if (k === "rev") { const S = this._rvSum || {}; t = this._rvWarn ? this._t("rev.warn", { n: this._rvWarn }) : S.dec ? this._t("chk.sum_dec", { n: S.dec }) : this._t("rev.sub", { n: c.review.days }).split(" · ")[0]; cls = this._rvWarn ? "bad" : S.dec ? "warn" : ""; }
      else {
        const w = !run && S && S !== "Aus" && ["brk", "cal", "dis"].includes(k) ? (AKS_YIELD[k] || []).find((x) => this._running(x)) : null;
        if (w) t = this._t("pg.wait", { name: this._fnName(w) });
        else if (k === "brk" && S === "Nur beobachten" && !st.classList.contains("obs")) t = this._t("cal.st_observe").split(/ [·–] /)[0]; // sonst stünde hier nur „bereit“
        else if (k === "winter" && S === "Nur beobachten" && !(Number(this._json(c.winter.memo).a) > 0) && this._json(c.winter.memo).s !== "aus") t = this._t("cal.st_observe").split(/ [·–] /)[0]; // ebenso
        const bad = st && st.classList.contains("obs") && ((S === "Aktiv" && k !== "full") || k === "hold"); // gelb heißt sonst nur „beobachtet“
        if (h) { t = h.t; cls = "warn"; } else if (bad) cls = "warn"; else if (st && st.classList.contains("on") && S !== "Aus") cls = "on";
      }
      const sp = row.querySelector(".prn span"); set(sp, aksCap(t)); sp.className = cls;
      const sw = row.querySelector(".psw"), b = row.querySelector(".pst");
      if (sw) sw.setAttribute("aria-checked", S === "Aktiv" ? "true" : S && S !== "Aus" && S !== "–" ? "mixed" : "false");
      if (b) { set(b, this._t(run ? "hold.stop" : "btn.start")); b.disabled = !run && k === "hold" && r.querySelector(".hbtn").disabled; }
      p.classList.toggle("am", S === "Aktiv" || !s);
    });
    r.querySelectorAll(".pp").forEach((p) => {
      const L = H.filter((x) => x.k === p.dataset.fn), e = p.querySelector(".phint");
      e.hidden = !L.length; html(e, L.map((h) => `<p>${esc(aksCap(h.t))}</p>${h.to ? `<button data-go="${h.to}">${esc(this._fnName(h.to))} ›</button>` : ""}`).join(""));
    });
    const fp = r.querySelector(".pfp");
    if (fp) this._fpRender(fp);
    const pk = this._fn && this._pane(this._fn) && this._pane(this._fn).querySelector(".pchk");
    if (pk) this._chkRender(pk, this._fn);
    // letzte Meldungen der gewählten Funktion (Logbuch des Stufen-Helfers)
    const pl = this._fn && this._pane(this._fn).querySelector(".plog");
    if (pl) {
      const id = this._fnStage(this._fn).id, at = (e) => (typeof e.when === "number" ? e.when * 1000 : Date.parse(e.when)), L = (this._rvRows || []).filter((e) => e.entity_id === id && e.message).slice(-5).reverse();
      pl.hidden = !L.length;
      html(pl.lastElementChild, L.map((e) => `<div class="bl"><span>${esc(new Date(at(e)).toLocaleString(this._lang(), { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }).replace(",", ""))}</span><span>${esc(e.message)}</span></div>`).join(""));
    }
    r.querySelectorAll(".pg .sl input[type=range]").forEach((i) => i.style.setProperty("--f", `${(((+i.value - +i.min) / Math.max(1e-9, +i.max - +i.min)) * 100).toFixed(1)}%`));
  }
}

const AKS_CSS = `
:host { display: block; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
.chips[hidden] { display: none; }
.chips button { font: inherit; font-size: 12px; padding: 4px 10px; border-radius: 999px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: none; color: var(--secondary-text-color); cursor: pointer; }
.chips button b { font-weight: 500; color: var(--primary-text-color); }
.chips button.off { opacity: .6; }
.chips button.act { border-color: color-mix(in srgb, var(--aks-bat) 60%, transparent); background: color-mix(in srgb, var(--aks-bat) 14%, transparent); }
.sliders[hidden] { display: none; }
/* contain: am Ende des Fensters nicht die Seite dahinter weiterscrollen */
dialog.autd { overscroll-behavior: contain; width: min(560px, 94vw); max-height: 90vh; padding: 0; border: 0; border-radius: 16px; background: var(--card-background-color, #fff); color: var(--primary-text-color); box-shadow: 0 12px 40px rgba(0,0,0,.35); }
dialog.autd::backdrop { background: rgba(0,0,0,.45); }
.adh { position: sticky; top: 0; z-index: 1; display: flex; justify-content: space-between; align-items: center; padding: 12px 16px; background: var(--card-background-color, #fff); border-bottom: 1px solid var(--divider-color, rgba(127,127,127,.25)); }
.adt { font-size: 16px; font-weight: 500; }
.adx { font: inherit; font-size: 18px; width: 34px; height: 34px; border-radius: 8px; border: 0; background: none; color: var(--primary-text-color); cursor: pointer; }
.adb { padding: 0 16px 16px; }
.adi { display: flow-root; }
/* Chip/Rückblick springt zu einem Teil: nicht unter die feste Kopfzeile des Fensters */
.adb .rev, .adb .zp, .adb .eig, .adb .x, .adb .hold, .adb .full, .adb .res, .adb .brk, .adb .bcal { scroll-margin-top: calc(64px + env(safe-area-inset-top, 0px)); }
@media (max-width: 600px) {
  /* Vollbild am Handy: HA nutzt viewport-fit=cover – Kopfzeile (✕) nicht unter Statusleiste/Dynamic Island legen;
     dvh statt vh, sonst ragt das Fenster bei sichtbarer Browserleiste über den Bildschirm (wie Akku-Zellen) */
  dialog.autd { width: 100vw; max-width: 100vw; height: 100vh; max-height: 100vh; height: 100dvh; max-height: 100dvh; margin: 0; border-radius: 0; }
  .adh { padding: calc(10px + env(safe-area-inset-top, 0px)) calc(12px + env(safe-area-inset-right, 0px)) 10px calc(16px + env(safe-area-inset-left, 0px)); }
  .adx { width: 44px; height: 44px; font-size: 20px; }
  .adb { padding: 0 calc(16px + env(safe-area-inset-right, 0px)) calc(24px + env(safe-area-inset-bottom, 0px)) calc(16px + env(safe-area-inset-left, 0px)); }
}
ha-card { display: block; padding: 14px 16px 14px; }
.head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.title { font-size: 16px; font-weight: 500; color: var(--primary-text-color); }
.chip { font-size: 12px; font-weight: 500; padding: 3px 10px; border-radius: 999px; }
.chip.auto { background: rgba(127,127,127,.14); color: var(--secondary-text-color); }
.chip.grid { background: color-mix(in srgb, var(--aks-grid) 18%, transparent); color: var(--aks-grid); }
.chip.bat { background: color-mix(in srgb, var(--aks-bat) 18%, transparent); color: var(--aks-bat); }
.soc { display: flex; align-items: baseline; justify-content: space-between; gap: 10px; margin-top: 10px; }
.big { font-size: 30px; font-weight: 500; color: var(--primary-text-color); font-variant-numeric: tabular-nums; }
.flow { font-size: 13px; color: var(--secondary-text-color); }
.bar { height: 6px; border-radius: 3px; background: rgba(127,127,127,.15); overflow: hidden; margin: 6px 0 8px; }
.bar i { display: block; height: 100%; background: var(--aks-bat); transition: width .6s; }
.inv { font-size: 12px; color: var(--secondary-text-color); min-height: 1.3em; }
.inv.warn { color: var(--warning-color, #d68b00); }
.miss { margin-top: 8px; padding: 8px 10px; border-radius: 8px; font-size: 12.5px; line-height: 1.4; color: var(--primary-text-color); background: color-mix(in srgb, var(--warning-color, #d68b00) 14%, transparent); border: 1px solid color-mix(in srgb, var(--warning-color, #d68b00) 45%, transparent); overflow-wrap: anywhere; }
.miss a { color: var(--primary-color, #03a9f4); white-space: nowrap; }
.miss[hidden] { display: none; }
.seg { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 2px; padding: 2px; border-radius: 10px; background: rgba(127,127,127,.1); margin-top: 12px; }
.seg button { font: inherit; font-size: 13px; padding: 8px 4px; border: 0; border-radius: 8px; background: none; color: var(--secondary-text-color); cursor: pointer; }
.seg button[aria-pressed=true] { background: var(--card-background-color); color: var(--primary-text-color); box-shadow: 0 1px 2px rgba(0,0,0,.15); font-weight: 500; }
.seg button.pending { outline: 2px dashed var(--secondary-text-color); outline-offset: -3px; }
button:focus-visible, input:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 1px; }
.confirm { margin-top: 10px; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); }
.confirm p { margin: 0 0 8px; font-size: 13.5px; color: var(--primary-text-color); }
.confirm .warn { font-size: 12.5px; color: var(--warning-color, #d68b00); margin-bottom: 8px; }
.btns { display: flex; gap: 8px; }
.btns button, .active button { font: inherit; font-size: 13px; padding: 7px 14px; border-radius: 8px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: none; color: var(--primary-text-color); cursor: pointer; }
.btns .go { background: var(--primary-color, #03a9f4); border-color: transparent; color: var(--text-primary-color, #fff); }
.btns .go:disabled { opacity: .4; cursor: default; }
.active { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-top: 10px; font-size: 13px; color: var(--primary-text-color); }
.active[hidden], .confirm[hidden] { display: none; }
.sliders { display: flex; flex-direction: column; gap: 6px; margin-top: 12px; }
.sl { display: grid; grid-template-columns: 96px 1fr 62px; align-items: center; gap: 8px; font-size: 12.5px; color: var(--secondary-text-color); }
.sl input { width: 100%; accent-color: var(--aks-bat); }
.sl .sv { text-align: right; color: var(--primary-text-color); font-variant-numeric: tabular-nums; }
/* mit C-Rate („2,2 kW (0,17 C)“) braucht die Wertspalte mehr Platz */
ha-card.cr .sl { grid-template-columns: 96px 1fr 118px; }
/* Feineinstellungen: aufklappbar am Ende eines Abschnitts; Beschriftung über dem Regler (sie ist länger als in den Hauptreglern) */
.fine { margin-top: 10px; border-top: 1px solid var(--divider-color, rgba(127,127,127,.15)); font-size: 12.5px; color: var(--secondary-text-color); }
.fine > summary { display: flex; align-items: center; gap: 6px; padding: 8px 0 2px; list-style: none; cursor: pointer; font-size: 13px; color: var(--primary-text-color); }
.fine > summary::-webkit-details-marker { display: none; }
.fine > summary::after { content: "›"; font-size: 1.3em; line-height: 1; color: var(--secondary-text-color); transition: transform .15s; } .fine[open] > summary::after { transform: rotate(90deg); }
.fine > summary:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 2px; border-radius: 6px; }
.fine .frows { display: flex; flex-direction: column; gap: 8px; margin-top: 6px; }
ha-card:not(.lpage, .lnow) .fine .sl { grid-template: "n v" auto "r r" auto / minmax(0, 1fr) auto; gap: 0 8px; }
.fine .sn { grid-area: n; } .fine .sv { grid-area: v; } .fine .sl input { grid-area: r; margin-inline: 0; } /* volle Breite ohne den Rand des Browsers, sonst 2 px über den Block */
.fine .zf { margin: 0; } .fine .fhint { font-size: 12.5px; color: var(--secondary-text-color); } /* eigene Klasse: der Zeitplan sucht seinen Hinweis über .zhint */
.fine .ffoot { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; margin-top: 10px; }
.fine .frs { font: inherit; padding: 5px 10px; border-radius: 8px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: none; color: var(--primary-text-color); cursor: pointer; }
.fine [hidden] { display: none !important; }
.readonly .seg, .readonly .confirm, .readonly .sliders, .readonly .active button { display: none; }
.ro { margin-top: 10px; font-size: 12px; color: var(--secondary-text-color); }
.brk { margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--divider-color, rgba(127,127,127,.25)); }
.bh { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.bt { font-size: 14.5px; font-weight: 500; color: var(--primary-text-color); }
.bseg { display: inline-grid; grid-template-columns: repeat(3, auto); gap: 2px; padding: 2px; border-radius: 10px; background: rgba(127,127,127,.1); }
.bseg button { font: inherit; font-size: 12.5px; padding: 6px 12px; border: 0; border-radius: 8px; background: none; color: var(--secondary-text-color); cursor: pointer; }
.bseg button[aria-pressed=true] { background: var(--card-background-color); color: var(--primary-text-color); box-shadow: 0 1px 2px rgba(0,0,0,.15); font-weight: 500; }
.bseg button[data-b="Aktiv"][aria-pressed=true] { color: var(--aks-bat); }
.bseg button.pending { outline: 2px dashed var(--secondary-text-color); outline-offset: -3px; }
.bst { margin-top: 8px; font-size: 13px; color: var(--secondary-text-color); }
.bst.on { color: var(--aks-bat); font-weight: 500; } .bst.obs { color: var(--warning-color, #d68b00); }
.bconfirm { margin-top: 10px; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); }
.bconfirm p { margin: 0 0 8px; font-size: 13px; color: var(--primary-text-color); }
.bconfirm[hidden] { display: none; }
.btns .bgo { background: var(--primary-color, #03a9f4); border-color: transparent; color: var(--text-primary-color, #fff); }
.bsliders { display: flex; flex-direction: column; gap: 6px; margin-top: 10px; }
.blog { margin-top: 10px; }
.blh { font-size: 12px; color: var(--secondary-text-color); margin-bottom: 4px; }
.bl { display: grid; grid-template-columns: 92px 1fr; gap: 8px; font-size: 12px; color: var(--primary-text-color); padding: 3px 0; border-bottom: 1px solid var(--divider-color, rgba(127,127,127,.15)); }
.bl span:first-child { color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
.bl.none { display: block; color: var(--secondary-text-color); border: 0; }
.readonly .bseg, .readonly .bsliders, .readonly .bconfirm { display: none; }
.ro[hidden] { display: none; }
/* Kalibrierhilfe (Teil der Lade-Bremse) */
.bcal { margin-top: 12px; padding-top: 10px; border-top: 1px dashed var(--divider-color, rgba(127,127,127,.25)); }
.ct { font-size: 13.5px; font-weight: 500; color: var(--primary-text-color); }
.cseg { display: inline-grid; grid-template-columns: repeat(3, auto); gap: 2px; padding: 2px; border-radius: 10px; background: rgba(127,127,127,.1); }
.cseg button { font: inherit; font-size: 12.5px; padding: 6px 12px; border: 0; border-radius: 8px; background: none; color: var(--secondary-text-color); cursor: pointer; }
.cseg button[aria-pressed=true] { background: var(--card-background-color); color: var(--primary-text-color); box-shadow: 0 1px 2px rgba(0,0,0,.15); font-weight: 500; }
.cseg button[data-k="Aktiv"][aria-pressed=true] { color: var(--aks-bat); }
.cseg button.pending { outline: 2px dashed var(--secondary-text-color); outline-offset: -3px; }
.cst { margin-top: 8px; font-size: 13px; color: var(--secondary-text-color); }
.cst.on { color: var(--aks-bat); font-weight: 500; } .cst.obs { color: var(--warning-color, #d68b00); }
.cconfirm { margin-top: 10px; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); }
.cconfirm p { margin: 0 0 8px; font-size: 13px; color: var(--primary-text-color); }
.cconfirm[hidden] { display: none; }
.btns .cgo { background: var(--primary-color, #03a9f4); border-color: transparent; color: var(--text-primary-color, #fff); }
.readonly .cseg, .readonly .cconfirm { display: none; }
/* Laden & Halten */
.hold { margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--divider-color, rgba(127,127,127,.25)); }
.hbtn { font: inherit; font-size: 12.5px; padding: 6px 12px; border-radius: 8px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: none; color: var(--primary-text-color); cursor: pointer; }
.hbtn.on { border-color: var(--aks-bat); color: var(--aks-bat); font-weight: 500; }
.hbtn.pending { outline: 2px dashed var(--secondary-text-color); outline-offset: 1px; }
.hbtn:disabled { opacity: .4; cursor: default; }
.hst { margin-top: 8px; font-size: 13px; color: var(--secondary-text-color); }
.hst.on { color: var(--aks-bat); font-weight: 500; } .hst.obs { color: var(--warning-color, #d68b00); }
.hrow { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px; margin-top: 10px; font-size: 12.5px; color: var(--secondary-text-color); }
.hn { min-width: 88px; }
.hin { font: inherit; font-size: 13px; padding: 5px 8px; border-radius: 8px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: var(--card-background-color); color: var(--primary-text-color); color-scheme: light dark; min-width: 0; max-width: 100%; }
.hq { display: inline-flex; gap: 4px; }
.hq button { font: inherit; font-size: 12px; padding: 5px 8px; border: 0; border-radius: 8px; background: rgba(127,127,127,.12); color: var(--primary-text-color); cursor: pointer; }
.hconfirm { margin-top: 10px; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); }
.hconfirm p { margin: 0 0 8px; font-size: 13px; color: var(--primary-text-color); }
.hconfirm .warn { font-size: 12.5px; color: var(--warning-color, #d68b00); margin-bottom: 8px; }
.hconfirm[hidden], .hconfirm .warn[hidden] { display: none; }
.btns .hgo, .btns .zgo, .btns .zok, .btns .ego { background: var(--primary-color, #03a9f4); border-color: transparent; color: var(--text-primary-color, #fff); }
.btns .hgo:disabled, .btns .zok:disabled { opacity: .4; cursor: default; }
.readonly .hbtn, .readonly .hrow, .readonly .hconfirm { display: none; }
.full, .zp, .eig, .x { margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--divider-color, rgba(127,127,127,.25)); }
.fseg, .zseg, .eseg { display: inline-grid; grid-template-columns: repeat(3, auto); gap: 2px; padding: 2px; border-radius: 10px; background: rgba(127,127,127,.1); }
.fseg button, .zseg button, .eseg button { font: inherit; font-size: 12.5px; padding: 6px 12px; border: 0; border-radius: 8px; background: none; color: var(--secondary-text-color); cursor: pointer; }
.fseg button[aria-pressed=true], .zseg button[aria-pressed=true], .eseg button[aria-pressed=true] { background: var(--card-background-color); color: var(--primary-text-color); box-shadow: 0 1px 2px rgba(0,0,0,.15); font-weight: 500; }
.fseg button[data-f="Aktiv"][aria-pressed=true], .zseg button[data-f="Aktiv"][aria-pressed=true] { color: var(--aks-bat); }
.fseg button.pending, .zseg button.pending, .eseg button.pending { outline: 2px dashed var(--secondary-text-color); outline-offset: -3px; }
.fst, .zst, .est { margin-top: 8px; font-size: 13px; color: var(--secondary-text-color); }
.fskip { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; margin-top: 10px; font-size: 12.5px; color: var(--secondary-text-color); } .fskip[hidden] { display: none; }
.fst.on, .zst.on, .est.on { color: var(--aks-bat); font-weight: 500; } .fst.obs, .zst.obs, .est.obs { color: var(--warning-color, #d68b00); }
.fconfirm, .zconfirm, .econfirm, .zed { margin-top: 10px; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); }
.fconfirm p, .zconfirm p, .econfirm p { margin: 0 0 8px; font-size: 13px; color: var(--primary-text-color); }
.readonly .fseg, .readonly .fconfirm, .readonly .fskip { display: none; }
.res { margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--divider-color, rgba(127,127,127,.25)); }
.rseg { display: inline-grid; grid-template-columns: repeat(3, auto); gap: 2px; padding: 2px; border-radius: 10px; background: rgba(127,127,127,.1); }
.rseg button { font: inherit; font-size: 12.5px; padding: 6px 12px; border: 0; border-radius: 8px; background: none; color: var(--secondary-text-color); cursor: pointer; }
.rseg button[aria-pressed=true] { background: var(--card-background-color); color: var(--primary-text-color); box-shadow: 0 1px 2px rgba(0,0,0,.15); font-weight: 500; }
.rseg button[data-r="Aktiv"][aria-pressed=true] { color: var(--aks-bat); }
.rseg button.pending { outline: 2px dashed var(--secondary-text-color); outline-offset: -3px; }
.rst { margin-top: 8px; font-size: 13px; color: var(--secondary-text-color); }
.rst.on { color: var(--aks-bat); font-weight: 500; } .rst.obs { color: var(--warning-color, #d68b00); }
.rsliders { margin-top: 6px; }
.rconfirm { margin-top: 10px; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); }
.rconfirm p { margin: 0 0 8px; font-size: 13px; color: var(--primary-text-color); }
.readonly .rseg, .readonly .rsliders, .readonly .rconfirm { display: none; }
/* Zeitplan */
.zp [hidden], .eig [hidden], .x [hidden] { display: none; }
.zbar { position: relative; height: 18px; margin-top: 12px; border-radius: 6px; background: rgba(127,127,127,.13); overflow: hidden; }
.zbar i { position: absolute; top: 0; bottom: 0; background: var(--aks-bat); }
.zbar i.c { background: var(--aks-grid); }
.zbar i.dim { opacity: .35; }
.zbar b { position: absolute; top: 0; bottom: 0; width: 2px; margin-left: -1px; background: var(--primary-text-color); }
.zax { display: flex; justify-content: space-between; margin-top: 3px; font-size: 11px; color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
.zleg { display: flex; flex-wrap: wrap; gap: 4px 14px; margin: 6px 0 4px; font-size: 12px; color: var(--secondary-text-color); }
.zleg span::before { content: ""; display: inline-block; width: 9px; height: 9px; margin-right: 6px; border-radius: 3px; background: var(--aks-bat); }
.zleg .c::before { background: var(--aks-grid); }
.zrow { display: flex; align-items: center; gap: 10px; border-bottom: 1px solid var(--divider-color, rgba(127,127,127,.15)); }
.zrow.ed { background: rgba(127,127,127,.08); }
.zt { flex: 1; min-width: 0; padding: 9px 0; border: 0; background: none; font: inherit; text-align: left; cursor: pointer; color: var(--secondary-text-color); }
.zt b { display: block; font-size: 13.5px; font-weight: 500; color: var(--primary-text-color); font-variant-numeric: tabular-nums; }
.zt span { font-size: 12.5px; }
.zrow.off .zt { opacity: .6; }
.zsw { flex: none; position: relative; width: 38px; height: 22px; border: 0; border-radius: 11px; background: rgba(127,127,127,.45); cursor: pointer; }
.zsw::before { content: ""; position: absolute; inset: -10px -4px; }
.zsw::after { content: ""; position: absolute; top: 3px; left: 3px; width: 16px; height: 16px; border-radius: 50%; background: #fff; transition: left .15s; }
.zsw[aria-checked=true] { background: var(--aks-bat); }
.zsw[aria-checked=true]::after { left: 19px; }
.zadd { font: inherit; font-size: 13px; margin-top: 10px; padding: 7px 14px; border-radius: 8px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: none; color: var(--primary-text-color); cursor: pointer; }
.zed { display: grid; gap: 10px; }
.zf { display: flex; flex-wrap: wrap; gap: 8px 16px; font-size: 12.5px; color: var(--secondary-text-color); }
.zf label { display: flex; align-items: center; gap: 8px; }
.zf input { font: inherit; font-size: 14px; padding: 5px 8px; border-radius: 8px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: var(--card-background-color); color: var(--primary-text-color); color-scheme: light dark; }
.zd, .zm { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 4px; }
.zd button, .zm button { font: inherit; font-size: 12.5px; padding: 7px 2px; border: 1px solid transparent; border-radius: 8px; background: rgba(127,127,127,.1); color: var(--secondary-text-color); cursor: pointer; }
.zd button[aria-pressed=true], .zm button[aria-pressed=true] { border-color: var(--aks-bat); color: var(--primary-text-color); font-weight: 500; }
.zhint { font-size: 12.5px; color: var(--secondary-text-color); }
.zhint.bad { color: var(--warning-color, #d68b00); }
.zed .btns { flex-wrap: wrap; }
.esl { margin-top: 10px; }
/* Lastspitzen und Einspeisen */
.pbars { position: relative; isolation: isolate; display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 4px; align-items: end; margin-top: 12px; font-size: 11px; text-align: center; color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
.pbars:not(.pm) { min-height: 80px; }
.pbars em { position: relative; z-index: 1; display: block; width: max-content; margin: 0 auto; padding: 0 2px; font-style: normal; min-height: 14px; background: var(--card-background-color, #fff); }
.pbars i { display: block; border-radius: 4px 4px 0 0; background: var(--aks-grid); }
.pbars b { position: absolute; left: 0; right: 0; border-top: 1.5px dashed var(--primary-text-color); opacity: .7; }
.pbars.pm { margin: 3px 0 8px; }
.x .sl { margin-top: 10px; }
.x .zrow { border-bottom: 0; }
.x .zf { margin-top: 12px; }
.x .zhint { margin: 8px 0; }
.xk .sl { grid-template-columns: minmax(112px, max-content) 1fr 62px; }
.xk .sn { white-space: nowrap; }
.xk input[type=number] { font: inherit; box-sizing: border-box; width: 40px; padding: 3px 2px; text-align: center; border-radius: 6px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: none; color: var(--primary-text-color); -moz-appearance: textfield; }
.xk input[type=number]::-webkit-inner-spin-button { display: none; }
.xm { margin-top: 12px; grid-auto-flow: row; grid-template-columns: repeat(12, minmax(0, 1fr)); }
.xm button { font-size: 11px; }
@media (max-width: 480px) { .xm { grid-template-columns: repeat(6, minmax(0, 1fr)); } }
.readonly .eseg, .readonly .esl, .readonly .econfirm, .readonly .zseg, .readonly .zconfirm, .readonly .zadd, .readonly .zed { display: none; }
.readonly .zrow button, .readonly .x input, .readonly .xm button { pointer-events: none; }
/* Rückblick */
.rev { margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--divider-color, rgba(127,127,127,.25)); }
.rev[hidden] { display: none; }
.rvsub { font-size: 12px; color: var(--secondary-text-color); }
.rvl { margin-top: 6px; }
.rvr { padding: 7px 0; border-bottom: 1px solid var(--divider-color, rgba(127,127,127,.15)); cursor: pointer; min-width: 0; }
.rvr:last-child { border-bottom: 0; }
.rvh { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 2px 10px; font-size: 13px; }
.rvn { font-weight: 500; color: var(--primary-text-color); }
.rvs { font-size: 12px; color: var(--secondary-text-color); }
.rvc { margin-top: 2px; font-size: 12.5px; color: var(--secondary-text-color); overflow-wrap: anywhere; }
.rvc .did { color: var(--aks-bat); font-weight: 500; }
.rvc .would { color: var(--warning-color, #d68b00); }
.rvc .warn { color: var(--error-color, #db4437); font-weight: 500; }
.rvm { margin-top: 3px; font-size: 11.5px; line-height: 1.35; color: var(--secondary-text-color); overflow-wrap: anywhere; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.rvm.open { display: block; }
/* Prüfstand: Zusammenfassung, Urteil, 7-Tage-Leiste, Zeichenerklärung */
.rvp { display: flex; flex-wrap: wrap; gap: 6px; margin: 2px 0 6px; } .rvp span { padding: 1px 9px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); border-radius: 999px; font-size: 12px; color: var(--secondary-text-color); }
.rvp .dec { color: var(--warning-color, #d68b00); border-color: color-mix(in srgb, var(--warning-color, #d68b00) 50%, transparent); } .rvp .bad { color: var(--error-color, #db4437); border-color: color-mix(in srgb, var(--error-color, #db4437) 50%, transparent); }
.rvh .rvs { margin-right: auto; } .rvv { font-size: 12px; font-weight: 500; white-space: nowrap; }
:is(.rvv, .pcv b).ok { color: var(--aks-bat); } :is(.rvv, .pcv b).dec { color: var(--warning-color, #d68b00); } :is(.rvv, .pcv b).bad { color: var(--error-color, #db4437); } :is(.rvv, .pcv b):is(.wait, .off) { color: var(--secondary-text-color); }
.rvb { display: flex; justify-content: space-between; align-items: center; gap: 4px 10px; } .rvb .rvc { min-width: 0; }
.rvx, .rvk { display: flex; gap: 3px; } .rvx { flex: none; }
.rvx i, .rvk i { display: grid; place-items: center; width: 13px; height: 13px; border-radius: 4px; background: color-mix(in srgb, var(--primary-text-color) 8%, transparent); }
.rvx i::after, .rvk i::after { content: ""; width: 7px; height: 7px; border-radius: 50%; box-sizing: border-box; }
:is(.rvx, .rvk) i.w::after { border: 1.6px solid var(--warning-color, #d68b00); } :is(.rvx, .rvk) i.g::after { background: var(--aks-bat); } :is(.rvx, .rvk) i.e::after { background: var(--error-color, #db4437); }
:is(.rvx, .rvk) i.o { opacity: .4; } .rvx i.n { opacity: .2; } .rvx i.t { box-shadow: 0 0 0 1px var(--secondary-text-color); }
.rvk { flex-wrap: wrap; gap: 4px 12px; margin-top: 8px; font-size: 12px; color: var(--secondary-text-color); } .rvk span { display: inline-flex; gap: 5px; align-items: center; }
.pchk { margin-top: 22px; } .pcv { font-size: 15px; } .pcv b { font-weight: 600; } .pcl { padding: 14px 0; font-size: 14px; color: var(--secondary-text-color); }
.pcg { margin-top: 10px; } .pcg svg { display: block; max-width: 100%; }
.pcg text { font-size: 11px; fill: var(--secondary-text-color); } .pcg .gl { stroke: var(--divider-color, rgba(127,127,127,.25)); } .pcg .gd { stroke: var(--divider-color, rgba(127,127,127,.25)); stroke-dasharray: 2 3; }
.pcg .cs { fill: none; stroke: var(--aks-bat); stroke-width: 2; stroke-linejoin: round; } .pcg .cr { fill: none; stroke: var(--secondary-text-color); stroke-width: 1.3; }
.pcg .cw, .pcg .cwt { fill: none; stroke: var(--warning-color, #d68b00); stroke-width: 2; stroke-dasharray: 5 4; }
.pcg .mw { fill: var(--ha-card-background, var(--card-background-color, #fff)); stroke: var(--warning-color, #d68b00); stroke-width: 1.6; } .pcg .mg { fill: var(--aks-bat); stroke: var(--ha-card-background, var(--card-background-color, #fff)); stroke-width: 1; } .pcg .me { fill: var(--error-color, #db4437); }
.pck { display: flex; flex-wrap: wrap; gap: 4px 14px; margin-top: 6px; font-size: 12.5px; color: var(--secondary-text-color); } .pck span { display: inline-flex; gap: 6px; align-items: center; }
.pck i { display: inline-block; width: 16px; height: 0; border-top: 2px solid; } .pck .ks { border-color: var(--aks-bat); } .pck .kr { border-top-width: 1.3px; border-color: var(--secondary-text-color); } .pck .kw { border-top-style: dashed; border-color: var(--warning-color, #d68b00); }
.pck :is(.mw, .mg, .me) { width: 8px; height: 8px; border: 0; border-radius: 50%; } .pck .mw { box-shadow: inset 0 0 0 1.6px var(--warning-color, #d68b00); } .pck .mg { background: var(--aks-bat); } .pck .me { background: var(--error-color, #db4437); }
.rvm b { font-weight: 400; color: var(--primary-text-color); font-variant-numeric: tabular-nums; }
.chips button.warn { border-color: var(--error-color, #db4437); color: var(--error-color, #db4437); }
.chips button.warn b { color: var(--error-color, #db4437); }
/* ---------- Seite „Steuerung“ ---------- */
ha-card.lpage, ha-card.lnow { padding: 0; background: none; border: 0; box-shadow: none; --pl: var(--divider-color, rgba(127,127,127,.25)); --pb: color-mix(in srgb, var(--primary-text-color) 6%, transparent); --pw: color-mix(in srgb, var(--warning-color, #d68b00) 72%, var(--primary-text-color)); --pon: color-mix(in srgb, var(--aks-bat) 78%, var(--primary-text-color)); }
ha-card.lpage { scroll-margin-top: calc(var(--header-height, 56px) + 84px); }
/* ohne Scroll-Anker: WebKit verschiebt die Liste sonst nach dem Scrollen um eine Zeile */
.lpage .pgi { overflow-anchor: none; }
:is(.lpage, .lnow) > .miss { margin: 0 0 12px; }
.pg { container-type: inline-size; font-size: 15px; line-height: 1.4; color: var(--primary-text-color); }
.pg, .pg * { box-sizing: border-box; }
.pg [hidden] { display: none !important; }
:where(.pg) button { font: inherit; color: inherit; cursor: pointer; -webkit-tap-highlight-color: transparent; }
.pg :is(h2, h3, p) { margin: 0; }
.pgi { display: grid; grid-template-columns: minmax(0, 1fr); gap: 12px; align-items: start; }
.pl { display: grid; grid-template-columns: minmax(0, 1fr); gap: 12px; }
.pc { padding: 16px; border: 1px solid var(--pl); border-radius: 16px; background: var(--ha-card-background, var(--card-background-color, #fff)); }
.pnow h2 { font-size: 21px; font-weight: 600; line-height: 1.25; letter-spacing: -.01em; }
.pnow > p { margin-top: 4px; color: var(--secondary-text-color); }
.pnow.warn h2 { color: var(--pw); }
.pa { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.pa:empty, .pown:empty, .pwn:empty, .pnow > p:empty { display: none; }
.pa button, .pg .btns button, .pg .zadd, .pg .hbtn, .pg .active button { min-height: 44px; padding: 0 18px; border: 1px solid var(--pl); border-radius: 14px; background: var(--pb); font-size: 15px; font-weight: 500; }
.pown { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; margin-top: 14px; }
.pown > * { display: grid; gap: 1px; align-content: start; min-width: 0; min-height: 66px; padding: 9px 12px; border: 1px solid var(--pl); border-radius: 13px; background: none; text-align: left; line-height: 1.3; }
.pown span { font-size: 13px; color: var(--secondary-text-color); } .pown b { font-size: 15px; font-weight: 600; overflow-wrap: anywhere; } .pown small { font-size: 13px; color: var(--pon); overflow-wrap: anywhere; }
.pown .on { border-color: color-mix(in srgb, var(--pon) 50%, transparent); } .pown .free small { color: var(--secondary-text-color); }
.pown .warn { border-color: color-mix(in srgb, var(--pw) 60%, transparent); background: color-mix(in srgb, var(--pw) 10%, transparent); } .pown .warn small { color: var(--pw); }
.pwn { margin-top: 14px; }
.pwn button { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 12px; align-items: center; width: 100%; min-height: 48px; padding: 8px 0; border: 0; border-top: 1px solid var(--pl); background: none; text-align: left; line-height: 1.35; }
.pwn button:last-child { padding-bottom: 0; }
.pwn b { display: block; font-weight: 500; } .pwn span span { font-size: 14px; color: var(--pw); } .pwn i, .pr > i { font-style: normal; font-size: 20px; color: var(--secondary-text-color); }
.pgr { padding: 4px 16px 8px; }
.pgr h3 { display: flex; align-items: center; gap: 10px; min-height: 48px; font-size: 16px; font-weight: 600; }
.pgr svg { flex: none; width: 20px; height: 20px; fill: none; stroke: var(--secondary-text-color); stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
.pr { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 12px; align-items: center; border-top: 1px solid var(--pl); }
.pr:first-child { border-top: 0; }
.prn { min-height: 62px; padding: 10px 0; border: 0; background: none; text-align: left; }
.prn b { display: block; font-size: 16px; font-weight: 500; }
.prn span { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; font-size: 14px; line-height: 1.35; color: var(--secondary-text-color); }
.prn span.on { color: var(--pon); } .prn span.warn { color: var(--pw); } .prn span.bad { color: var(--error-color, #db4437); }
.psw { position: relative; flex: none; width: 60px; height: 34px; padding: 0; border: 0; border-radius: 17px; background: color-mix(in srgb, var(--primary-text-color) 22%, transparent); transition: background .2s; }
.psw::before { content: ""; position: absolute; inset: -6px; }
.psw::after { content: ""; position: absolute; top: 3px; left: 3px; width: 28px; height: 28px; border-radius: 50%; background: #fff; transition: transform .22s cubic-bezier(.3, 1.3, .5, 1); }
.psw[aria-checked=mixed] { background: linear-gradient(90deg, var(--aks-bat) 50%, color-mix(in srgb, var(--primary-text-color) 22%, transparent) 50%); } .psw[aria-checked=mixed]::after { transform: translateX(13px); }
.psw[aria-checked=true] { background: var(--aks-bat); } .psw[aria-checked=true]::after { transform: translateX(26px); }
.pst { min-height: 40px; padding: 0 14px; border: 1px solid var(--pl); border-radius: 12px; background: var(--pb); font-size: 14px !important; }
.pst:disabled { opacity: .4; cursor: default; }
/* nur ansehen: Stufe in der Liste bleibt sichtbar, alles zum Bedienen ist weg */
.readonly :is(.pst, .sm, .sp) { display: none; } .readonly .psw { pointer-events: none; opacity: .65; }
.readonly .pp :is(.seg, .zseg, .bseg, .cseg, .fseg, .rseg, .eseg, .sliders, .bsliders, .rsliders, .fsliders, .esl, .hbtn, .hrow, .zadd, .zed, .active button) { display: none !important; }
.pback { display: block; min-height: 44px; margin-bottom: 4px; padding: 0 12px 0 4px; border: 0; background: none; color: var(--primary-color, #03a9f4) !important; }
.pd { scroll-margin-top: calc(var(--header-height, 56px) + 8px); }
.pg :is(.prn, .psw, .pst, .pback, .pa button, .pown button, .pwn button, .prel button):focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 2px; border-radius: 12px; }
/* Detailansicht: dieselben Abschnitte wie im Fenster „Automatiken“, größer und ohne doppelte Überschrift */
.pp > h2 { font-size: 22px; font-weight: 600; outline: 0; } .pp > p { margin-top: 6px; color: var(--secondary-text-color); max-width: 62ch; }
.pg :is(.hold, .full, .res, .brk, .x, .zp, .eig, .rev, .bcal) { margin-top: 0; padding-top: 0; border-top: 0; }
.pg .bh :is(.bt, .ct), .pg .rev .bt { display: none; }
.pg .bh { margin-top: 16px; }
.pg :is(.seg, .zseg, .bseg, .cseg, .fseg, .rseg, .eseg) { display: grid !important; grid-template-columns: none !important; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); width: 100%; gap: 0; padding: 3px; border: 1px solid var(--pl); border-radius: 15px; background: none; }
.pg .seg { margin-top: 16px; }
.pg :is(.seg, .zseg, .bseg, .cseg, .fseg, .rseg, .eseg) button { min-height: 44px; padding: 0 6px; border: 0; border-radius: 12px; font-size: 15px; background: none; color: var(--secondary-text-color); }
.pg :is(.seg, .zseg, .bseg, .cseg, .fseg, .rseg, .eseg) button[aria-pressed=true] { background: color-mix(in srgb, var(--primary-text-color) 14%, transparent); box-shadow: none; color: var(--primary-text-color); font-weight: 600; }
.pg :is([data-f=Aktiv], [data-b=Aktiv], [data-k=Aktiv], [data-r=Aktiv], [data-e=manual], [data-m="Laden aus Netz"], [data-m=Entladen])[aria-pressed=true] { background: color-mix(in srgb, var(--aks-bat) 38%, transparent) !important; }
.pg :is(.hst, .zst, .fst, .rst, .bst, .cst, .est) { margin-top: 14px; font-size: 15px; } .pg .pp:not(.am) .obs { color: var(--secondary-text-color); }
.pg :is(.hst, .zst, .fst, .rst, .bst, .cst, .est)::first-letter { text-transform: uppercase; }
.pg :is(.hst, .zst, .fst, .rst, .bst, .cst, .est).on { color: var(--pon); }
.pg .hbtn { width: 100%; } .pg .hbtn:not(.on) { border-color: transparent; background: color-mix(in srgb, var(--aks-bat) 38%, transparent); }
.pg .fskip { display: grid; gap: 8px; margin-top: 14px; font-size: 14px; } .pg .fskip[hidden] { display: none; }
.pg .fskip .hbtn:not(.on) { min-height: 44px; background: none; border-color: var(--pl, var(--divider-color)); color: var(--primary-text-color); }
.pg .fskip .hbtn.on { min-height: 44px; }
.pg :is(.confirm, .hconfirm, .zconfirm, .bconfirm, .cconfirm, .fconfirm, .rconfirm, .econfirm) { margin-top: 12px; padding: 14px; border: 1px solid var(--primary-color, #03a9f4); border-radius: 14px; background: color-mix(in srgb, var(--primary-color, #03a9f4) 8%, transparent); }
.pg :is(.confirm, .hconfirm, .zconfirm, .bconfirm, .cconfirm, .fconfirm, .rconfirm, .econfirm) p { margin: 0 0 12px; font-size: 15px; }
.pg .btns { flex-wrap: wrap; } .pg .btns :is(.go, .hgo, .zgo, .bgo, .cgo, .fgo, .rgo, .ego, .xgo, .zok) { border-color: transparent; background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); }
.pg .active { margin-top: 14px; font-size: 15px; }
.pg :is(.sliders, .bsliders, .rsliders, .fsliders) { display: grid; gap: 16px; margin-top: 20px; }
.pg .sl, .pg ha-card.cr .sl, .cr .pg .sl { display: grid; grid-template: "n n v v" auto "m r r p" 44px / 44px minmax(0, 1fr) auto 44px; gap: 4px 10px; align-items: center; margin: 0; font-size: 15px; }
.pg .sn { grid-area: n; color: var(--primary-text-color); } .pg .sv { grid-area: v; font-size: 16px; font-weight: 600; white-space: nowrap; } .pg .sl input[type=range] { grid-area: r; }
.pg .sm { grid-area: m; } .pg .sp { grid-area: p; } .pg :is(.sm, .sp) { height: 44px; padding: 0; border: 1px solid var(--pl); border-radius: 13px; background: var(--pb); font-size: 21px; line-height: 1; } .pg :is(.sm, .sp):active { background: color-mix(in srgb, var(--primary-text-color) 18%, transparent); }
.pg input[type=range] { -webkit-appearance: none; appearance: none; width: 100%; height: 44px; margin: 0; background: none; cursor: pointer; }
.pg input[type=range]::-webkit-slider-runnable-track { height: 8px; border-radius: 4px; background: linear-gradient(90deg, var(--aks-bat) var(--f, 0%), color-mix(in srgb, var(--primary-text-color) 18%, transparent) var(--f, 0%)); }
.pg input[type=range]::-webkit-slider-thumb { -webkit-appearance: none; width: 28px; height: 28px; margin-top: -10px; border: 0; border-radius: 50%; background: #fff; box-shadow: 0 1px 4px rgba(0,0,0,.4); }
.pg input[type=range]::-moz-range-track { height: 8px; border-radius: 4px; background: color-mix(in srgb, var(--primary-text-color) 18%, transparent); } .pg input[type=range]::-moz-range-progress { height: 8px; border-radius: 4px; background: var(--aks-bat); }
.pg input[type=range]::-moz-range-thumb { width: 28px; height: 28px; border: 0; border-radius: 50%; background: #fff; box-shadow: 0 1px 4px rgba(0,0,0,.4); }
.pg :is(input[type=time], input[type=datetime-local], .xk input[type=number]) { min-height: 44px; font-size: 16px; border: 1px solid var(--pl); border-radius: 13px; background: var(--pb); } .pg .xk input[type=number] { width: 52px; }
.pg .hrow { gap: 10px; margin-top: 18px; font-size: 15px; } .pg .hn { min-width: 0; color: var(--primary-text-color); } .pg .hq { gap: 6px; } .pg .hq button { min-height: 44px; padding: 0 12px; border-radius: 12px; background: var(--pb); font-size: 14px; }
.pg .zf { gap: 10px 20px; margin-top: 16px; font-size: 15px; } .pg .x .sl, .pg .esl { margin-top: 18px; }
.pg :is(.zd, .zm) { gap: 6px; } .pg :is(.zd, .zm) button { min-height: 44px; border-color: var(--pl); border-radius: 11px; background: none; font-size: 14px; } .pg :is(.zd, .zm) button[aria-pressed=true] { border-color: transparent; background: color-mix(in srgb, var(--aks-bat) 34%, transparent); font-weight: 600; } .pg .xm { grid-template-columns: repeat(6, minmax(0, 1fr)); margin-top: 18px; }
.pg .zt { padding: 12px 0; } .pg .zt b { font-size: 16px; } .pg .zt span, .pg .zhint { font-size: 14px; } .pg .zadd { width: 100%; margin-top: 14px; } .pg .zed { gap: 14px; margin-top: 14px; padding: 14px; border-radius: 14px; }
.pg .zsw { width: 52px; height: 30px; border-radius: 15px; } .pg .zsw::after { width: 24px; height: 24px; } .pg .zsw[aria-checked=true]::after { left: 25px; }
.pg .blog { display: none; } .plog { margin-top: 22px; } .plog .bl:last-child { border-bottom: 0; } .pg .blh { font-size: 14px; } .pg .bl { font-size: 14px; padding: 6px 0; } .pg :is(.rvh) { font-size: 15px; } .pg .rvc { font-size: 14px; } .pg .rvm { font-size: 13px; }
.phint { display: grid; gap: 6px; margin-top: 18px; padding: 13px 14px; border: 1px solid color-mix(in srgb, var(--pw) 55%, transparent); border-radius: 14px; background: color-mix(in srgb, var(--pw) 10%, transparent); } .phint button { justify-self: start; min-height: 40px; padding: 0; border: 0; background: none; text-decoration: underline; text-underline-offset: 3px; }
.prel { display: grid; gap: 10px; margin-top: 24px; padding-top: 16px; border-top: 1px solid var(--pl); font-size: 14px; color: var(--secondary-text-color); } .prel:empty { display: none; }
.prel > div { display: grid; grid-template-columns: 128px minmax(0, 1fr); gap: 10px; align-items: center; } .prel > div > div { display: flex; flex-wrap: wrap; gap: 6px; }
.prel button, .pmore button { min-height: 36px; padding: 0 12px; border: 1px solid var(--pl); border-radius: 11px; background: none; font-size: 14px !important; color: var(--primary-text-color) !important; }
.pg .fine { margin-top: 22px; padding-top: 4px; border-top: 1px solid var(--pl); font-size: 15px; } .pg .fine > summary { min-height: 44px; padding: 0; font-size: 16px; font-weight: 500; }
.pg .fine .frows { gap: 16px; margin-top: 8px; } .pg .fine :is(.ffoot, .fhint) { font-size: 14px; } .pg .fine .frs { min-height: 40px; padding: 0 12px; border-color: var(--pl); border-radius: 11px; font-size: 14px; }
.pmore { margin-top: 16px; font-size: 14px; color: var(--secondary-text-color); } .pmore:empty { display: none; } .pmore button { display: block; margin-top: 8px; text-align: left; }
.lnow .pl > .pgr, .lnow .pd { display: none; }
@container (max-width: 759px) { .pg:not(.open) .pd, .pg.open .pl { display: none; } .prel > div { grid-template-columns: minmax(0, 1fr); gap: 6px; } }
@container (min-width: 760px) {
  .lpage .pgi { grid-template-columns: minmax(310px, 5fr) minmax(0, 7fr); gap: 16px; }
  .pback { display: none; }
  .lpage .pd { position: sticky; top: calc(var(--header-height, 56px) + 12px); max-height: calc(100vh - var(--header-height, 56px) - 24px); overflow: auto; border-radius: 16px; }
  .pd > .pc { padding: 22px 24px 24px; }
  .prn { min-height: 56px; padding: 8px 0; }
  .pr.sel { margin: 0 -10px; padding: 0 10px; border-color: transparent; border-radius: 12px; background: color-mix(in srgb, var(--primary-color, #03a9f4) 16%, transparent); } .pr.sel + .pr { border-color: transparent; }
  .lnow .pnow { display: grid; grid-template-columns: minmax(0, 1fr) auto; column-gap: 24px; } .lnow .pnow > :is(h2, p) { grid-column: 1; } .lnow .pa { grid-column: 2; grid-row: 1 / 3; align-self: center; margin: 0; } .lnow :is(.pown, .pwn) { grid-column: 1 / -1; }
}
/* Fahrplan */
.pfp { margin-top: 16px; padding-top: 14px; border-top: 1px solid var(--pl); }
.fph { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px 12px; } .fph b { font-size: 16px; font-weight: 600; }
.fpm, .fpw { display: inline-flex; flex-wrap: wrap; padding: 3px; gap: 0; border: 1px solid var(--pl); border-radius: 13px; }
.fpm button, .fpw button { min-height: 36px; padding: 0 12px; border: 0; border-radius: 10px; background: none; font-size: 14px; color: var(--secondary-text-color); }
.fpm button[aria-pressed=true], .fpw button[aria-pressed=true] { background: color-mix(in srgb, var(--primary-text-color) 14%, transparent); color: var(--primary-text-color); font-weight: 600; } .fpm button:disabled { opacity: .45; cursor: default; }
.fpc { position: relative; margin-top: 10px; user-select: none; -webkit-user-select: none; } .fpg svg { display: block; max-width: 100%; overflow: visible; }
.fpg text { font-size: 11px; fill: var(--secondary-text-color); } .fpg .lb { fill: var(--primary-text-color); font-size: 11.5px; } .fpg .gl { stroke: var(--divider-color, rgba(127,127,127,.22)); }
.fpg .fso { fill: none; stroke: var(--aks-bat); stroke-width: 2.4; stroke-linejoin: round; } .fpg .ffc { fill: none; stroke: var(--aks-bat); stroke-width: 2; stroke-dasharray: 5 5; opacity: .75; } .fpg .ffc.dim { opacity: .3; }
.fpg .fpl { fill: none; stroke: var(--primary-color, #03a9f4); stroke-width: 2.6; stroke-linejoin: round; } .fpg .fpa { fill: var(--primary-color, #03a9f4); opacity: .08; }
.fpg .fre { stroke: var(--secondary-text-color); stroke-dasharray: 2 4; } .fpg .fnw { stroke: var(--secondary-text-color); } .fpg .fpv { fill: var(--aks-pv, #f5a623); opacity: .35; } .fpg .fln { stroke: var(--divider-color, rgba(127,127,127,.3)); }
.fpg .fev { cursor: pointer; } .fpg .fev rect + rect { fill: var(--secondary-text-color); } .fpg .fev.g rect + rect { fill: var(--aks-bat); } .fpg .fev.e rect + rect { fill: var(--error-color, #db4437); }
.fpg .fev.w rect + rect { fill: var(--ha-card-background, var(--card-background-color, #fff)); stroke: var(--warning-color, #d68b00); stroke-width: 1.5; } .fpg .fev.n rect + rect { fill: var(--ha-card-background, var(--card-background-color, #fff)); stroke: var(--primary-color, #03a9f4); stroke-width: 1.5; }
.fpg .fhl { fill: var(--primary-color, #03a9f4); } .fpg .fht { fill: var(--text-primary-color, #fff); font-size: 12.5px; font-weight: 600; }
.fpd { position: absolute; width: 44px; height: 44px; margin: -22px 0 0 -22px; padding: 0; border: 0; border-radius: 50%; background: none; cursor: grab; touch-action: none; }
.fpd::before { content: ""; position: absolute; inset: 9px; border-radius: 50%; border: 2px solid var(--primary-color, #03a9f4); background: var(--ha-card-background, var(--card-background-color, #fff)); }
.fpd::after { content: ""; position: absolute; inset: 17px; border-radius: 50%; background: var(--primary-color, #03a9f4); } .fpd:focus-visible { outline: none; } .fpd:focus-visible::before { border-width: 3px; box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary-color, #03a9f4) 30%, transparent); }
.fpk { display: flex; flex-wrap: wrap; gap: 4px 14px; margin-top: 4px; font-size: 12.5px; color: var(--secondary-text-color); } .fpk span { display: inline-flex; gap: 6px; align-items: center; }
.fpk i { display: inline-block; width: 16px; height: 0; border-top: 2px solid var(--aks-bat); } .fpk .ffc { border-top-style: dashed; } .fpk .fpl { border-color: var(--primary-color, #03a9f4); } .fpk .fre { border-top: 1.5px dotted var(--secondary-text-color); } .fpk .fpv { height: 8px; width: 8px; border: 0; border-radius: 2px; background: var(--aks-pv, #f5a623); opacity: .5; }
.fpi { min-height: 20px; margin-top: 6px; font-size: 13.5px; color: var(--secondary-text-color); }
.fpp { margin-top: 12px; padding: 14px; border: 1px solid var(--pl); border-radius: 14px; } .fpb { font-size: 24px; font-weight: 600; letter-spacing: -.01em; } .fpb small { font-size: 15px; font-weight: 400; color: var(--secondary-text-color); }
.fpp .fpw { margin-top: 8px; } .fpp dl { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 6px 12px; margin: 12px 0; font-size: 14px; } .fpp dt { color: var(--secondary-text-color); } .fpp dd { margin: 0; text-align: right; font-variant-numeric: tabular-nums; }
.fpx { margin-bottom: 10px; padding: 10px 12px; border-radius: 12px; font-size: 14px; color: var(--pw); background: color-mix(in srgb, var(--pw) 10%, transparent); }
.fpp .btns { display: flex; gap: 8px; } .fpp .btns button { flex: 1; min-height: 44px; border: 1px solid var(--pl); border-radius: 14px; background: var(--pb); font-size: 15px; font-weight: 500; } .fpp .fpgo { border-color: transparent !important; background: var(--primary-color, #03a9f4) !important; color: var(--text-primary-color, #fff); }
.fpn { margin-top: 8px; font-size: 12.5px; color: var(--secondary-text-color); }
.fps { margin-top: 12px; } .fpsh { font-size: 14px; color: var(--secondary-text-color); margin-bottom: 2px; }
.fpr { display: grid; grid-template-columns: 112px minmax(0, 1fr) auto; gap: 10px; align-items: baseline; width: 100%; padding: 8px 0; border: 0; border-top: 1px solid var(--pl); background: none; text-align: left; font-size: 14px; line-height: 1.35; }
.fpr span:first-child { color: var(--secondary-text-color); font-variant-numeric: tabular-nums; } .fpr small { font-size: 12.5px; color: var(--secondary-text-color); }
.lnow .pfp, .lnow .pown .free { display: none; }
@container (max-width: 480px) { .fpr { grid-template-columns: 88px minmax(0, 1fr); } .fpr small { grid-column: 2; } .fph .fpm { width: 100%; } .fph .fpm button { flex: 1; } }
/* Handy: Wischen und Blatt */
.pdi.swl { animation: aks-swl .22s ease-out; } .pdi.swr { animation: aks-swr .22s ease-out; }
@keyframes aks-swl { from { transform: translateX(28px); opacity: .4; } } @keyframes aks-swr { from { transform: translateX(-28px); opacity: .4; } }
.fsh { position: fixed; inset: auto 0 0 0; width: 100%; max-width: 100%; max-height: 85vh; margin: 0; padding: 6px 18px calc(20px + env(safe-area-inset-bottom, 0px)); border: 0; border-radius: 20px 20px 0 0; background: var(--ha-card-background, var(--card-background-color, #fff)); color: var(--primary-text-color); box-shadow: 0 -8px 30px rgba(0,0,0,.3); overflow: auto; overscroll-behavior: contain; }
.fsh[open] { animation: aks-up .24s ease-out; } @keyframes aks-up { from { transform: translateY(40%); opacity: .5; } }
.fsh::backdrop { background: rgba(0,0,0,.45); }
.fsh::before { content: ""; display: block; width: 40px; height: 5px; margin: 2px auto 6px; border-radius: 3px; background: color-mix(in srgb, var(--primary-text-color) 25%, transparent); }
.fshh { display: flex; justify-content: space-between; align-items: center; min-height: 44px; } .fshh b { font-size: 17px; font-weight: 600; }
.fshx { width: 44px; height: 44px; border: 0; border-radius: 50%; background: none; font-size: 18px; color: var(--secondary-text-color); }
.fsh .fine { margin-top: 0; padding-top: 0; border-top: 0; } .fsh .fine > summary { display: none; }
@media (prefers-reduced-motion: reduce) { .psw, .psw::after, .fine > summary::after { transition: none; } .pdi.swl, .pdi.swr, .fsh[open] { animation: none; } }
`;

if (!customElements.get("akku-steuerung-card")) {
  customElements.define("akku-steuerung-card", AkkuSteuerungCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "akku-steuerung-card", name: "Akku-Steuerung", description: "Automatik, Laden aus Netz, Entladen – mit Ziel und automatischem Ende", preview: false });
  console.info(`%c AKKU-STEUERUNG-CARD %c ${AKS_VERSION} `, "background:#14A38B;color:#fff;font-weight:600", "background:#333;color:#fff");
}
