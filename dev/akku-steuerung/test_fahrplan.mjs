// Prüft die Rechnung des Fahrplans (aksFpSim aus der Karte) ohne Browser: node dev/akku-steuerung/test_fahrplan.mjs
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
const src = readFileSync(fileURLToPath(new URL("../../dist/akku-steuerung-card.js", import.meta.url)), "utf8");
const fn = src.slice(src.indexOf("function aksFpSim(o)"), src.indexOf("const AKS_KWH"));
const aksFpSim = new Function(fn + "; return aksFpSim;")();
const H = 3600e3, now = new Date(2026, 11, 6, 18, 0).getTime(), cap = 12.8, k100 = 12.0;
const prof = Array.from({ length: 24 }, (_, h) => (h >= 17 && h <= 21 ? 0.9 : 0.45)), pvDay = new Map();
for (let t = now; t < now + 30 * H; t += H) { const h = new Date(t).getHours(); pvDay.set(Math.floor(t / H) * H, h >= 9 && h <= 15 ? 1.5 : 0); }
let fail = 0;
const ok = (name, cond, info = "") => { console.log(`${cond ? "ok  " : "FEHLER"} ${name}${info ? " – " + info : ""}`); if (!cond) fail++; };
const last = (r) => r.pts[r.pts.length - 1][1], at = (r, t) => r.pts.reduce((a, p) => (p[0] <= t ? p : a))[1];
const base = { now, cap, k100, prof, pv: pvDay, hours: 24 };
// 1. normal laden: 20 → 60 % mit 2,5 kW
let r = aksFpSim({ ...base, soc: 20, res: 5, plan: { target: 60, until: now + 12 * H, p: 2500, dur: 3, net: true } });
ok("Laden erreicht das Ziel", r.reach && Math.abs(at(r, r.reach) - 60) < 0.01, `Dauer ${r.h.toFixed(2)} h, ${r.kwh.toFixed(2)} kWh`);
ok("Dauer wie der Hinweis (Δ%·cap/p)", Math.abs(r.h - (0.4 * 12.8) / 2.5) < 1e-9 && Math.abs(r.kwh - 0.4 * 12.8) < 0.01);
ok("hält bis zum Ende das Ziel", Math.abs(at(r, now + 11.9 * H) - 60) < 0.01);
ok("danach entlädt er", at(r, now + 14 * H) < 60);
// 2. Ziel ≤ Ladestand: kein Laden, hält beim Ziel (Akku darf bis dahin entladen)
r = aksFpSim({ ...base, soc: 70, res: 5, plan: { target: 50, until: now + 12 * H, p: 2500, dur: 3, net: true } });
ok("Ziel unter dem Ladestand: kein Netzbezug", r.kwh === 0 && r.reach === null);
ok("hält bei 50 %", Math.abs(at(r, now + 11.9 * H) - 50) < 0.01 && at(r, now + 6 * H) >= 50);
// 3. ohne Netzladen (Feinwert n aus): hält beim abgerundeten Ladestand
r = aksFpSim({ ...base, soc: 33.7, res: 5, plan: { target: 60, until: now + 12 * H, p: 2500, dur: 3, net: false } });
ok("ohne Netzladen: hält 33 %", r.kwh === 0 && Math.abs(at(r, now + 11 * H) - 33) < 0.01);
// 4. unter der Reserve: bleibt, bis PV kommt
r = aksFpSim({ ...base, soc: 3.7, res: 5, plan: null });
ok("unter der Reserve: entlädt nicht weiter", at(r, now + 8 * H) <= 3.7 + 1e-9 && r.out && !r.out.sun && r.out.t === now + 300e3);
// 5. Höchstdauer kürzer als nötig: Laden bricht ab, hält beim erreichten Stand
r = aksFpSim({ ...base, soc: 10, res: 5, plan: { target: 90, until: now + 12 * H, p: 2000, dur: 2, net: true } });
ok("Höchstdauer endet vorher", r.stop && !r.reach && Math.abs(r.stop - (now + 2 * H)) < 1, `erreicht ${at(r, r.stop).toFixed(1)} %`);
ok("hält beim erreichten Stand (abgerundet)", Math.abs(at(r, now + 11 * H) - Math.floor(10 + (2 * 2 / 12.8) * 100)) < 0.01);
// 6. Halten endet, bevor das Ziel erreicht ist
r = aksFpSim({ ...base, soc: 10, res: 5, plan: { target: 90, until: now + 1 * H, p: 2000, dur: 6, net: true } });
ok("„Halten bis“ vor dem Ziel: Laden endet mit dem Plan", !r.reach && at(r, now + 1 * H) < 90 && at(r, now + 3 * H) < at(r, now + 1 * H));
// 7. ohne Profil: nur der Plan, danach keine Prognose
r = aksFpSim({ ...base, prof: null, pv: null, soc: 20, res: 5, plan: { target: 60, until: now + 6 * H, p: 2500, dur: 3, net: true } });
ok("ohne Profil: endet mit dem Plan", r.pts[r.pts.length - 1][0] <= now + 6 * H + 300e3 && Math.abs(last(r) - 60) < 0.01 && !r.out);
r = aksFpSim({ ...base, prof: null, pv: null, soc: 20, res: 5, plan: null });
ok("ohne Profil und Plan: keine Prognose", r.pts.length === 1);
// 8. reicht bis zur Sonne
r = aksFpSim({ ...base, soc: 90, res: 5, plan: null });
ok("voller Akku: reicht bis zur Sonne", r.out && r.out.sun, r.out && new Date(r.out.t).toTimeString().slice(0, 5));
console.log(fail ? `${fail} Fehler` : "alle Prüfungen bestanden");
process.exit(fail ? 1 : 0);
