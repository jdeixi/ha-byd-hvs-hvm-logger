# PV-Karten: Statistik, Heatmap, Sonnen-Vorschau

Drei Karten für die PV-Anlage. Sie laden mit derselben Ressource wie die Akku-Karten (`ha-byd-hvs-hvm-logger.js`)
und brauchen keinen BYD-Akku – nur das **Energie-Dashboard** von Home Assistant (Solar, Netz, optional Akku).
Währung und Zeitzone kommen aus den HA-Einstellungen; Monatsnamen „Jänner/Jän“ erscheinen nur bei Land Österreich.

## PV-Statistik (`custom:pv-statistik-card`)

Tag, Monat, Jahr und Gesamt wie in den Portalen der Wechselrichter-Hersteller: Produktion, Eigenverbrauch,
Einspeisung, Netzbezug, Akku – wahlweise in kWh oder als Ersparnis/Kosten in der eingestellten Währung.

```yaml
type: custom:pv-statistik-card
```

| Schlüssel | Vorgabe | Bedeutung |
|---|---|---|
| `default_view` | `tag` | `tag`, `monat`, `jahr` oder `gesamt` |
| `default_unit` | `kwh` | `kwh` oder `eur` (Geldbetrag in der HA-Währung, nur mit Preisen) |
| `soc_entity` | – | Ladestand des Akkus als Linie in der Tagesansicht |
| `fallback_production` | – | Ersatzzähler für die Zeit vor den Solar-Zählern (z. B. AC-Energie des Wechselrichters) |
| `pv`, `imp`, `exp`, `bin`, `bout` | aus dem Energie-Dashboard | Listen von Statistik-IDs, falls abweichend |
| `price_import`, `price_export` | aus dem Energie-Dashboard | feste Preise je kWh |
| `price_import_entity`, `price_export_entity` | aus dem Energie-Dashboard | Preis-Sensoren |
| `forecast` | an | Solarprognose (aus dem Energie-Dashboard) in der Tagesansicht; `false` = aus |
| `forecast_compare` | – | `{ name, entities: [...] }` zweite Prognose mit Attribut `watts` (z. B. Open-Meteo Solar Forecast) |
| `start` | 2015-01-01 | frühester Tag der Statistik |
| `colors` | – | `{ pv, battery, grid, compare }` |
| `language` | `auto` | Sprache der Karte (siehe unten) |

Hinweise: 5-Minuten-Werte gibt es nur für die letzten Tage (so lange, wie HA den Verlauf aufhebt), davor
Stundenwerte. Ohne Netzbezug im Energie-Dashboard werden die Tage aus den Solar-Zählern gebildet.

## MPPT-Heatmap (`custom:mppt-heatmap-card`)

Eine Zeile je Uhrzeit, eine Spalte je Tag, Farbe = Energie je Stunde und String (oder je kWp). Zeigt Ausrichtung,
Verschattung, Schnee und Ausfälle auf einen Blick. Umschaltbar auf Ersparnis/Kosten je Stunde (ganzes Haus).

**Automatisch (Standard):** alle Solarquellen aus dem Energie-Dashboard, durchgezählt als MPPT 1, 2, 3 … über alle
Wechselrichter (bis 10 und mehr). Mehrere Wechselrichter werden erkannt (Gerät des Sensors) und als Gruppen gezeigt,
z. B. „WR 1 · Symo GEN24 10.0“ und „WR 2 · Symo GEN24 6.0“. Kommt ein Wechselrichter dazu, reicht es, seine
MPPT-Zähler im Energie-Dashboard als Solarquelle einzutragen. Oben blenden Chips einzelne Strings aus und ein.

```yaml
type: custom:mppt-heatmap-card
kwp: [8.61, 3.6, 3.0, 3.0]        # optional, in der Reihenfolge des Energie-Dashboards – für „je kWp“
inverter_names: ["WR 1", "WR 2"]  # optional
```

Von Hand (wie bisher), z. B. mit noch nicht angeschlossenem String:

```yaml
type: custom:mppt-heatmap-card
strings:
  - { name: MPPT 1, statistic: sensor.wr1_mppt1_energie, kwp: 6.2, group: WR 1 }
  - { name: MPPT 2, statistic: sensor.wr1_mppt2_energie, kwp: 4.1, group: WR 1 }
  - { name: MPPT 3, planned: "WR 2 · kommt im Frühjahr", group: WR 2 }
first_year: 2024
```

Wurde ein String erweitert, rechnet „je kWp“ für jeden Tag mit der damaligen Größe (`kwp_until`: frühere kWp bis
einschließlich diesem Tag, auch mehrere Stufen). In der Kopfzeile steht dann z. B. „7,20 → 8,61 kWp“, kWh/kWp und
der Vergleich je kWp passen auch über den Umbau hinweg:

```yaml
strings:
  - { name: MPPT 1, statistic: sensor.wr1_mppt1_energie, kwp: 8.61, kwp_until: { "2025-05-26": 7.2 } }
# bei strings: auto in der Reihenfolge des Energie-Dashboards:
# kwp: [8.61, 3.6]
# kwp_until: [{ "2025-05-26": 7.2 }, null]
```

| Schlüssel | Vorgabe | Bedeutung |
|---|---|---|
| `strings` | `auto` | `auto` oder Liste: je String `name`, `statistic`, optional `kwp`, `group`, `note`, `planned` |
| `string_names` | „MPPT n“ | Namen in der Reihenfolge des Energie-Dashboards (nur `auto`) |
| `kwp` | – | Liste (Reihenfolge) oder `{ "MPPT 1": 8.61 }` – nötig für „je kWp“ |
| `kwp_until` | – | frühere Größe bis einschließlich Datum: je String `{ "JJJJ-MM-TT": kWp }`; bei `auto` Liste (Reihenfolge) oder `{ "MPPT 1": { … } }` |
| `group` | `auto` | Gruppen je Wechselrichter; `none` = ohne Gruppen |
| `inverter_names` | „WR n · Modell“ | Namen der Gruppen in Reihenfolge |
| `scale` | `kwh` | `kwh` oder `kwp` |
| `default_metric` | `prod` | `prod`, `save` (Ersparnis) oder `cost` (Kosten) |
| `hours` / `hours_money` | `[4, 21]` / `[0, 24]` | gezeigte Stunden |
| `first_year` | 2020 | frühestes Jahr im Blättern |
| `price_import_entity`, `price_export_entity` | aus dem Energie-Dashboard | Preis-Sensoren |
| `color`, `save_color`, `cost_color` | – | Farben |
| `language` | `auto` | Sprache der Karte (siehe unten) |

Werte über 125 % der kWp je Stunde gelten als Messfehler und werden nicht gezeichnet (mit `kwp_until`: der kWp
dieses Tages).

## Sonnen-Vorschau (`custom:sonnen-vorschau-card`)

Solarertrag der nächsten Tage und die beste Zeit für Waschmaschine & Co. Die Prognosen werden mit den eigenen
Messwerten der letzten Tage korrigiert; der Grundverbrauch je Stunde kommt aus der Energie-Statistik.

```yaml
type: custom:sonnen-vorschau-card
appliances:
  - { name: Waschmaschine, icon: mdi:washing-machine, power_w: 750, duration_h: 1 }
  - { name: Trockner, icon: mdi:tumble-dryer, power_w: 350, duration_h: 2.25, after: Waschmaschine }
```

| Schlüssel | Vorgabe | Bedeutung |
|---|---|---|
| `days` | 8 | Tage in der Vorschau (2–8) |
| `appliances` | Waschmaschine + Trockner | Geräte mit Leistung, Dauer, optional `after` (läuft nach einem anderen Gerät – Name oder `id`); ohne `name` zeigen `id: washer` / `id: dryer` den Namen in der Kartensprache |
| `forecast` | an | Prognosen aus dem Energie-Dashboard (z. B. Forecast.Solar); `false` = aus |
| `forecast_today_entities` | – | Sensoren „Prognose heute“ je Dachfläche – in derselben Reihenfolge wie die Solar-Quellen im Energie-Dashboard; nötig für die Korrektur je Fläche |
| `compare` | – | `{ name, entities: [...], today_entity }` zweite Prognose mit Attribut `watts` (z. B. Open-Meteo, ein Sensor je Tag) |
| `string_names` | „String 1…“ | Namen der Dachflächen in den Hinweisen |
| `calibrate` | an | `false` = rohe Prognosen ohne Korrektur |
| `calibration_days` | 14 | Messtage für die Korrektur |
| `base_load_kw` | aus der Statistik | fester Grundverbrauch (Zahl oder 24 Stundenwerte) |
| `good_share` | 0,8 | ab welchem Anteil Sonnenstrom ein Zeitraum als „gut“ gilt |
| `language` | `auto` | Sprache der Karte (siehe unten) |

Ohne `forecast_today_entities` bzw. `compare.today_entity` zeigt die Karte die rohen Prognosen und sagt das auch.

## Sprache

Alle drei Karten nehmen die Sprache von Home Assistant; `language: en` (oder `de`, `it`, `fr`, `es`, `pt`, `cs`,
`pl`, `sl`, `hr`, `sk`, `nl`) legt sie je Karte fest. Monats- und Wochentagsnamen folgen der Kartensprache, Zahlen
und Uhrzeiten den Einstellungen von Home Assistant. Eigene Namen aus der Konfiguration (Strings, Geräte,
Prognosen) bleiben wie angegeben.
