# HA BYD HVS/HVM Logger

<!-- ha-marketplace:exclude-start -->
[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger)
[![HACS check](https://img.shields.io/github/actions/workflow/status/jdeixi/ha-byd-hvs-hvm-logger/hacs.yml?branch=main&label=HACS%20check&logo=github)](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/actions/workflows/hacs.yml)
[![Release](https://img.shields.io/github/v/release/jdeixi/ha-byd-hvs-hvm-logger)](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/releases)
[![Downloads](https://img.shields.io/github/downloads/jdeixi/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js?label=downloads)](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/releases)
[![Home Assistant](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fmain%2Fhacs.json&query=%24.homeassistant&prefix=%E2%89%A5%20&label=Home%20Assistant&logo=homeassistant&logoColor=white&color=18BCF2)](hacs.json)
[![License](https://img.shields.io/github/license/jdeixi/ha-byd-hvs-hvm-logger)](LICENSE)
[![languages: 12](https://img.shields.io/badge/languages-12-blue)](#languages)
[![donate: PayPal](https://img.shields.io/badge/donate-PayPal-00457C?logo=paypal&logoColor=white)](https://paypal.me/jdeixi)
<!-- ha-marketplace:exclude-end -->

> **AI disclosure:** The code and the documentation in this repository were written with Claude (Anthropic's AI). I
> decide what gets built and use it every day with my own battery.

Battery monitoring for Home Assistant – BYD Battery-Box Premium HVS / HVM (1–3 towers).

**🌐 English · [Deutsch](README.de.md)** — **📖 Step-by-step guide with pictures: [English](docs/guide.md) · [Deutsch](docs/anleitung.md)**

- **Battery cells card:** every single cell per module, module voltage and SOC, balancing, trend of the weakest cell,
  detail view with 24 h history, play back whole days (with a day chart like the BYD-Logger), selectable scale,
  min/max per cell, battery info (BMS table), BMS event log, module history with a condition report (for your installer
  or BYD), a helper for adding or replacing a module (with a Fronius GEN24 also "bring to target and hold") and the
  "Package" button for troubleshooting (all cards with their version in the browser and on the server)
- **Battery balance card:** what the battery earns in euros (per month and year), its lifetime (cycles, efficiency,
  usable capacity, SoH, forced recharges from the grid) and whether it fits the system (days empty/full, calculation
  with a different size) – from the HA energy statistics, also for other batteries; with time-of-use or hourly
  tariffs the import price of each hour
- **Companion integration** (separate repository, recommended): polling interval, daily archive and BMS log – data
  only with authentication
- **Key-figure sensors, alert blueprint, daily archive**
- **Data import:** bring old values from the "BYD-Logger mit Ladeleistungsbegrenzung" and from Fronius Solar.web Premium into
  Home Assistant – in the browser, with a preview and undo
- optional for **Fronius GEN24**: battery control (charge from the grid with target and end time), charge & hold (e.g.
  before an announced grid shutdown; in a power outage the inverter releases the battery), charge block for adding a
  module, full-charge guard (charges to 100 % regularly), charge brake (cell protection), charge limit (highest charging power from PV), calibration aid (helps the BMS with its SOC fine calibration), discharge brake (protects a weak cell at the end of discharging), gentle grid charging (lowers the power near the end when charging from the grid), follow-down reserve (keeps a reserve in winter without the inverter recharging from the grid), schedule (charge & hold at fixed times), peak loads (show and lower the highest quarter-hour of the month), feed-in (from the battery at fixed times) winter care (does not let a weak cell sit almost empty for long) and balancing hold (takes the battery once into a window in which the BMS balances a lagging module); plus a weekly report and buttons in push notifications
- plus three **PV cards**: statistics (day/month/year/total), MPPT heatmap, solar outlook
- a **new view** with everything in one card (statistics, heatmap, solar forecast, battery) and a **New | Classic** switch,
  from 1.74.0 also **[Neo 3](docs/guide.md#neo-3)**: battery and control with the result first;
  with battery control also a **Control** tab that shows every function, its settings and how they depend on each other

This shows early when a cell gets weaker: with an empty battery it drops below the others, the spread grows, and the
other modules get balanced down to it.

![Overview HVS 12.8 kWh](docs/bilder/en/01-overview.png)

| HVM with 3 towers (balancing as bars) | Module detail view with 24 h history |
|---|---|
| ![HVM 3 towers](docs/bilder/en/09-hvm-3-towers.png) | ![Detail view](docs/bilder/en/02-detail-view.png) |

| Play back a day with the day chart | Battery info (like the BMS table of the BYD-Logger) |
|---|---|
| ![Play back a day](docs/bilder/en/03-play-back-day.png) | ![Battery info](docs/bilder/en/11-battery-info.png) |

| Min/max per cell in the detail view | BMS event log ("BMS log" button) |
|---|---|
| ![Min/max per cell](docs/bilder/en/05-detail-min-max.png) | ![BMS log](docs/bilder/en/06-bms-log.png) |

| Add or replace a module | Module history & condition report |
|---|---|
| ![Add a module](docs/bilder/en/12-add-module.png) | ![History & report](docs/bilder/en/13-history-report.png) |

| History: balancing per module | History: usable capacity between empty and full |
|---|---|
| ![Balancing](docs/bilder/en/14-history-balancing.png) | ![Capacity](docs/bilder/en/15-history-capacity.png) |

| History: weakest cells of a module | BMS log per month |
|---|---|
| ![Cells](docs/bilder/en/16-history-cells.png) | ![BMS log per month](docs/bilder/en/20-bms-months.png) |

| Battery balance: what the battery earns | Battery balance: lifetime |
|---|---|
| ![Battery balance](docs/bilder/en/17-battery-balance.png) | ![Lifetime](docs/bilder/en/18-battery-lifetime.png) |

| Battery balance: does the battery fit the system? | |
|---|---|
| ![Right size?](docs/bilder/en/19-battery-fit.png) | |

| New view: statistics | New view: battery |
|---|---|
| ![New view: statistics](docs/bilder/en/23-new-view-statistics.png) | ![New view: battery](docs/bilder/en/24-new-view-battery.png) |

| Battery control with charge & hold (Fronius GEN24) | Battery control compact (chips open "Automations") |
|---|---|
| ![Battery control](docs/bilder/en/07-battery-control.png) | ![Battery control compact](docs/bilder/en/21-battery-control-compact.png) |

<details><summary>On the phone</summary>

<img src="docs/bilder/en/10-phone.png" width="300" alt="Phone view">
</details>

<sub>Pictures from the simulation (no real system), Home Assistant in dark mode.</sub>

## Quick start: in three stages

You can stop after each stage – everything up to there works on its own. Links with ↗ jump straight to the right place
in your own Home Assistant (via [my.home-assistant.io](https://my.home-assistant.io); links to the Marketplace work
from Home Assistant 2026.11). With pictures and every detail: [guide](docs/guide.md).

**Which inverter?** For stages 1 and 2 it does not matter: they only need the battery via byd_hvs, and battery balance
and PV analysis also need the Home Assistant energy dashboard. This is checked in the code, but never tested with
inverters other than Fronius. Only stage 3 needs a Fronius GEN24.

**Stage 1 · Display** – the battery cells card with every cell, detail view, battery info and battery balance

- [ ] install the **byd_hvs** integration ([↗ open in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=bbr111&repository=byd_hvs)) and set it up
      ([↗ start the setup](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs))
- [ ] in its options turn on **Aggregate cell data per module**, set **Scan Interval** to 30–60 s ([↗ open byd_hvs](https://my.home-assistant.io/redirect/integration/?domain=byd_hvs)) –
      [section 1](#1-requirement-the-byd_hvs-integration)
- [ ] install this package: **"HA BYD HVS/HVM Logger – Karten"** ([↗ open in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger)), then reload
      the browser – [section 2](#2-install-the-cards)
- [ ] in the dashboard **Add card** → "Akku-Zellen (BYD HVS/HVM)" – [section 3](#3-set-up-the-card)
- [ ] or everything in one view right away, without YAML (from 1.31.0): Settings → Dashboards → **Add dashboard** →
      "BYD battery" – [guide](docs/guide.md#everything-in-one-view-new--classic)

**Stage 2 · More data** – trend, alert on your phone, playing back older days, BMS log, history & report

- [ ] install the **companion integration** "BYD HVS/HVM Logger" (Marketplace → search "BYD HVS/HVM Logger", type Integration) and set it up
      ([↗ start the setup](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs_logger)) – [section 2](#companion-integration-byd-hvshvm-logger-recommended)
- [ ] **key-figure sensors** for trend and alert: they come with the companion integration from 0.9.0, otherwise add
      them – [section 4](#4-key-figure-sensors)
- [ ] [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_zellwarnung_en.yaml) the **alert** blueprint and create an automation from it –
      [section 5](#5-alert-blueprint)
- [ ] if you like: import old data – [section 6](#6-import-old-data-byd-logger-and-solarweb-optional)

**Stage 3 · Control** – only with Fronius GEN24 Plus and fronius_modbus (Verto Plus untested)

- [ ] add helpers, blueprints and the card as described in the [Fronius guide](fronius-gen24/README.en.md#installation)

**Updates:** the Marketplace only updates the cards (and, separately, the companion integration). Blueprints and helpers
stay on the old version until you renew them yourself –
[how to](docs/guide.md#updates-cards-arrive-by-themselves-blueprints-and-helpers-do-not). For the blueprints the battery
control card helps (from 0.27.0): it shows when one is older than the package and
[updates it at the press of a button](docs/guide.md#updating-blueprints-in-the-card). It also
[creates missing helpers of the battery control](docs/guide.md#creating-helpers-in-the-card) (from 0.28.0). What to do after
an update is said, from 1.35.2, in the first line of every release text ([After every update](docs/guide.md#after-every-update)).

**HA Container or Core:** works too, without add-ons – [what is different](docs/guide.md#ha-container-or-core-without-add-ons).
**Removing:** [Remove everything](docs/guide.md#remove-everything).

## Contents

| Part | File | Purpose |
|---|---|---|
| Companion integration | separate repository [ha-byd-hvs-hvm-logger-integration](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration) | polling interval, daily archive and BMS log with authentication, reading the BMS log, sensors for the early warning (step 2) |
| Cards | `dist/ha-byd-hvs-hvm-logger.js` (loads all) | `akku-zellen-card`, `akku-steuerung-card`, `akku-bilanz-card`, `pv-statistik-card`, `mppt-heatmap-card`, `sonnen-vorschau-card`, `daten-import-card`; new view: `reiter-neo-card`, `akku-neo-card`, `pv-statistik-neo-card`, `mppt-heatmap-neo-card`, `sonnen-vorschau-neo-card`; dashboard to pick: "BYD battery" (`custom:byd-akku`, from 1.31.0) |
| Sensors | companion integration from 0.9.0 – without it `helfer/byd_akku_zellen.yaml` or `helfer/UI-Helfer.md` | spread, weakest cell, lowest and highest cell voltage |
| Alert | `blueprints/automation/byd_akku_zellwarnung_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_zellwarnung_en.yaml) | notification for a too low cell, too large spread or a BMS error |
| Early warning | `blueprints/automation/byd_akku_fruehwarnung_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_fruehwarnung_en.yaml) | notification when a module gets weaker, the SOC jumps at empty or the usable capacity drops (companion integration 0.3.0 or later) |
| Data import | card `daten-import-card` (for the BYD-Logger also as a script: `importer/byd_log_import.py`) | BYD-Logger day logs and Solar.web exports → long-term statistics and daily archive (step 6) |
| Daily archive | companion integration 0.4.0 or later, or `archiv/akku_archiv.py` + `archiv/akku_archiv_paket.yaml` | saves the previous day every night for "play back a day"; figures for "History & report" and the early warning; optionally also every poll as daily logs in the BYD-Logger format (companion integration 0.7.0 or later, step 7) |
| BMS log (optional) | companion integration 0.2.0+ – or `bmslog/byd_bmslog.py` + `bmslog/bmslog_paket.yaml` | the BMS event log read directly from the battery into an SQLite database (by the companion integration itself every 3 h, or by the script daily); sensor "last SOC calibration", "BMS log" window in the battery cells card |
| Fronius GEN24 | `fronius-gen24/` + `blueprints/automation/fronius_akku_*_en.yaml` | battery control, charge & hold, charge block (adding a module), full-charge guard, charge brake, charge limit, calibration aid, discharge brake, gentle grid charging, schedule, peak loads, feed-in, winter care, balancing hold (only GEN24 with fronius_modbus); follow-down reserve (`blueprints/automation/akku_reserve_nachfuehren_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_reserve_nachfuehren_en.yaml), any inverter with its minimum state of charge as a number); weekly report and buttons in notifications (`akku_wochenbericht_en.yaml`, `akku_knoepfe_en.yaml`) |
| PV cards | `docs/pv-karten.md` | statistics, MPPT heatmap, solar outlook; the new view and [Neo 3](docs/guide.md#neo-3) are described in the [guide](docs/guide.md#everything-in-one-view-new--classic) |

Guides and blueprints are in English and German: the English blueprints end in `_en.yaml` and work exactly like the German
ones. The importer script, archive script, BMS log script and the PV card docs are German only for now.

## 1. Requirement: the byd_hvs integration

The card reads the values of the community integration **byd_hvs** (BYD HVS/HVM/LVS Battery). In its **options**
([↗ open byd_hvs](https://my.home-assistant.io/redirect/integration/?domain=byd_hvs)):

- **Turn on "Aggregate cell data per module"** (`aggregate_modules`) – otherwise there are no module sensors
  `sensor.byd_tower_<t>_module_<m>` with the cell voltages.
- **Scan Interval** (polling interval): the default is 600 s; 30–60 s make sense for the card (at least 10 s). The experimental "Module
  lag" learns fastest with "⏱ Polling" at 20 s (see Akku-Zellen).
- The card does **not** need the single-cell sensors (one entity per cell) – turn them off in the options or disable
  them if you don't want them.
- **Balancing:** **enable** the sensor "Tower 1 Balancing Status" (one per tower) under Settings → Devices & services →
  BYD → Entities – it is disabled by default. Without it the card shows "balancing unknown".
  If it is missing in the general list, untick "Enabled" there under Filters → Status.

Note: the battery's BMU usually accepts only **one** connection at a time. If a logger runs alongside (e.g. the
BYD-Logger on a PC), the two get in each other's way at short intervals – then increase the interval.

## 2. Install the cards

A single resource loads all cards: `ha-byd-hvs-hvm-logger.js`.

**Via the Marketplace (Home Assistant 2026.11 or newer):** Settings → Marketplace → search for
**"BYD HVS/HVM Logger"** → open the entry **"HA BYD HVS/HVM Logger – Karten"** ([↗ open in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger);
up to 1.29.0 it had no "– Karten", which means "cards") → **Install** → reload the browser. The Marketplace adds the
resource itself. Only if the card then reports "custom element doesn't exist": Settings → Dashboards → ⋮ → Resources
([↗ open](https://my.home-assistant.io/redirect/lovelace_resources/)) → `/local/community/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js`, type *JavaScript module*.

**Via HACS (before 2026.11):** HACS → search for **"BYD HVS/HVM Logger"** (type *Dashboard*) → download. The resource is
`/hacsfiles/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js`. If you already use HACS, the update to 2026.11 moves
everything to the Marketplace by itself.

**Manually:** copy all files from `dist/` (from 1.53.0 they are also attached to every release) to `/config/www/ha-byd-hvs-hvm-logger/` and add the resource
`/local/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js?v=1` (JavaScript module); raise the number after `?v=`
with every update so browsers and the app load the new version.

### Companion integration "BYD HVS/HVM Logger" (recommended)

A small integration in a separate repository:
**[ha-byd-hvs-hvm-logger-integration](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration)** (type
*Integration*). The cards work without it; with it you also get:

- **Polling interval** adjustable in the card ("⏱ Polling"): the integration triggers byd_hvs at the chosen interval
  (action "update entity") – **without changing the byd_hvs settings**. Without it the button only shows the way to
  the byd_hvs options.
- **Daily archive** for "play back a day" (step 7) and the **BMS log window** (step 8a): the data lives in
  `/config/byd_hvs_logger/` and reaches the card **only with authentication**. Nothing is put under `/config/www` –
  everything there could be fetched without authentication.
- **Reading the BMS log** (from 0.2.0) directly from the battery, without a script (step 8a).
- **Writing the daily archive** (from 0.4.0) itself every night from the HA database, without a script (step 7).
- **Daily logs in the BYD-Logger format** (from 0.7.0, optional): every poll of the day as files in a folder of your
  choice, so the fine history is not lost after 10 days (step 7).
- **Sensors for the early warning** (from 0.3.0): "Weakest module" (mV), "Usable capacity" (kWh) from the daily archive
  and "SOC jump at empty" from the BMS log – with long-term statistics in HA and for the blueprint
  `byd_akku_fruehwarnung.yaml` (step 5).

Installation: Settings → Marketplace → search **"BYD HVS/HVM Logger"** → open **"BYD HVS/HVM Logger – Begleit-Integration"**
(type Integration) → **Install** ([↗ open in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger-integration)).
If the search does not find it (in the catalogue since 14 Dec 2026; the Marketplace re-reads it only every few hours):
**Add from link** → `https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration` → **Add** → open it in the list → **Install** (asks you to connect a
GitHub account once). The Marketplace then offers to set it up; by hand: Settings → Devices & services → Add integration → "BYD HVS/HVM Logger"
([↗ start the setup](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs_logger); if it is not offered there, restart Home Assistant once). In the last window **do not choose an area**, otherwise the sensors get different names ([why](docs/guide.md#troubleshooting)). Before 2026.11: HACS → search "BYD HVS/HVM Logger" (or ⋮ →
Custom repositories → same address, type **Integration**) → download → restart HA.

The Marketplace and HACS only install the cards. Key-figure sensors, daily archive and BMS log come with the companion
integration; helpers and the two basic automations of the battery control are created by the card from package 1.33.0,
the charge limit's from 1.53.0 (see the Fronius part). The rest (other blueprints, importer, the way without the integration) comes from this
repository as described in the following steps; blueprints can be fetched directly via the
file's GitHub address under Settings → Automations & scenes → Blueprints → "Import blueprint" – or with the **↗ import**
links on this page. What an update brings along and what it does not:
[Updates](docs/guide.md#updates-cards-arrive-by-themselves-blueprints-and-helpers-do-not).

## 3. Set up the card

Smallest configuration – towers, modules, cells and balancing are detected:

```yaml
type: custom:akku-zellen-card
```

Typical, with watched cells and trend (needs the sensors from step 4):

```yaml
type: custom:akku-zellen-card
title: Battery
watch: [15, "T2.M3.7"]
trend:
  entity: sensor.akku_schwachste_zelle_abweichung
  days: 90
```

| Key | Default | Meaning |
|---|---|---|
| `title` | "BYD HVS 12.8 kWh" (from type and module count) | heading |
| `language` | `auto` | language of the card (see "Languages"); `auto` = language of Home Assistant |
| `prefix` | `byd` | start of the byd_hvs entity IDs (only change if renamed) |
| `watch` | – | watched cells: number = cell in tower 1 (1…160), or `"M1.15"`, `"T2.M1.15"`, `"T2.47"` |
| `warn_mv` / `alarm_mv` | 60 / 120 | yellow / red from this many mV below the median |
| `trend` | – | `{ entity, days }`: daily minimum of a sensor from the long-term statistics (mV to the median) |
| `scale` | `auto` | scale of the cell bars: `auto`, `day` (fixed to the played-back day) or `[3.0, 3.5]` (volts); also switchable in the card |
| `guides` | `[2.8]` + charge brake | guide lines with a fixed scale (volts); `false` = none |
| `soc_decimals` | automatic | decimals of the state of charge (from 1.72.0): one by itself if tenths are available (with one tower from its sensor), otherwise whole percent; `0`, `1` or `2` sets it |
| `soc_estimate` | `true` | show the estimated module SOC (see below); `false` = off |
| `balance_gain` | `true` | experimental (from 1.51.0): line "Balancing ‹exp.› 30 d +1.8 Ah" in each module box, only when its sensor is enabled (see below); `false` = hide anyway |
| `module_lag` | `true` | experimental (from 1.52.0): line "Lag ‹exp.› 1.0 Ah ±0.5" in each module box, only when the sensor "Module lag (experimental)" is enabled (see below); `false` = hide anyway |
| `minmax` | `off` | min/max per cell like the BYD-Logger: bar red up to the lowest value, yellow up to now, green up to the highest value; `today` (since midnight), `24h`; also switchable in the scale menu (there also "since reset"); applies in the detail view too; lowest / now / highest at the bottom can be switched separately (from 0.50.0, remembered per device) |
| `info` | `true` | "Battery info" button at the top right: all values like the BMS table of the BYD-Logger, one column per tower, modules per tower; `false` = off |
| `paket` | `true` | "Package" button at the far right (from 1.55.0): all cards of the package with the version in the browser and on the server, integrations, environment, "Copy for troubleshooting"; orange dot when something doesn't match; `false` = off |
| `retrofit` | `true` | "Add a module …" button in the "Battery info" window: shows whether the battery is in the BYD window for a new module (25–35 %); with the Fronius helpers also "bring to target and hold" (admins). `false` = off, `{ control: false }` = without the control part; other helpers with `{ hold, flag, marker, until, target, before, mode }` |
| `history` | `true` | "History & report …" button in the "Battery info" window: modules and cells at the lowest SOC, balancing and usable capacity (from the daily archive), cycles (from the statistics, from 0.46.0) and a condition report as an HTML file; `false` = off |
| `history_marks` | – | your own marks in "History & report", e.g. `[{ date: 2026-12-05, text: Module 1 replaced }]`; firmware updates, serial number changes and faults come from the BMS log |
| `forced` | `{ reserve: 5 }` | mark forced recharges (the inverter recharges from the grid below its minimum state of charge): red dots in "History & report" (from the long-term statistics of battery and grid in the energy settings), red bands in the day chart; `reserve` = minimum state of charge in %; `false` = off |
| `totals` | `energy` | key figures "in / out" and "efficiency" (and "Battery info"): `energy` = battery meters of the energy settings over the whole long-term statistics ("since …"), the BMU counters are then in "Battery info"; `bmu` = BMU counters as up to 0.22.0. Without a battery in the energy settings the battery meters from the companion integration's options apply from 0.49.0 (the same as for the capacity), without those the BMU counters (sum over the battery's whole lifetime, "total"). From 0.29.0 "in / out" shows the day in large type – today or the day picked in the day bar, from the statistics of the same meters – with the sum in small type below ("total …"); without statistics only the sum. The BMU measures too little current at low load (on an HVS 12.8 kWh 81.7 % instead of about 92 % efficiency). From 0.35.0: if the whole sum shows more out than in, "efficiency" shows "–" with a note instead of a value above 100 % (from 0.36.0 also checked per month) |
| `energy_period` | `day` | what "in / out" shows in large type (from 0.46.0): `day` = the calendar day, `cycle` = the last finished cycle from low point to low point, the running one in small type (all cycles in "History & report" → Cycles); when replaying a day always the day |
| `battery` | energy settings | `{ charge, discharge }`: other statistic IDs for battery charge and discharge (as in the battery balance). Needed if several batteries are set up in the energy settings: otherwise the card adds them all up and says so from 0.57.0. From 0.57.0 also in the card editor under "More settings" → "Energy meters of this battery" |
| `bilanz` | automatic | "Balance" button at the top right: the battery balance (section 3a) in a window; appears when that card is loaded (always with the package); `{ … }` = its options, `false` = hide |
| `steuerung` | – | "Control" button: the battery control (section 8) with these options in a window, e.g. `{ mode_entity: input_select.akku_modus, …, compact: true }` |
| `bmslog` | automatic | "BMS log" button at the top right (battery event log, see 8a); appears with the companion integration as soon as `sensor.akku_letzte_kalibrierung_bms` exists; `{ sensor }` for another name, `false` = off |
| `balancing_style` | `dots` | balancing as a dot (`dots`) or a stripe in the bar (`bars`); also switchable in the card |
| `power_positive` | `discharge` | sign of `sensor.byd_power`: `discharge` (+ = discharging, as byd_hvs delivers it) or `charge`; the card detects the unit (W, kW, MW) itself (from 1.74.0) |
| `poll_options` / `poll_min` | 10…60 / 10 | choices in the admin button "Polling" (plus "Off"); sets the companion integration, not byd_hvs |
| `replay` | `true` | "play back a day" bar; `false` hides it |
| `history_days` | 10 | how many days the HA history keeps (`recorder: purge_keep_days`) – that is how far playback reaches without the archive |
| `archive` | automatic | daily archive for older days – comes from the companion integration (only with authentication); without it or with `false` only the HA history |
| `entities` | `sensor.<prefix>_…` | replace single key figures: `soc, soh, power, voltage, temp_min, temp_max, charge_total, discharge_total, eta, error, min_cell_no, max_cell_no` – from package 1.56.0 the card also finds the byd_hvs sensors under a different entity ID; only needed if they are named completely differently |
| `modules` + `balancing` | automatic | single tower only, sensors by hand: list of the module sensors and the balancing sensor |
| `towers` | automatic | several towers by hand: `[{ modules: […], balancing: … }, …]` |

**Reading the card**

- Bar height = cell voltage, colour = deviation from the **median of all cells** (green normal, yellow ≥ 60 mV lower,
  red ≥ 120 mV lower, blue ≥ 60 mV higher). Dashed line = median.
- Cell names: `M1.15` = module 1, cell 15; with several towers `T2.M1.15`. Cell numbers count per tower – exactly
  like `min_cell_no` and the balancing of the integration.
- With several towers the **tower header** also shows the voltage at the link (from 1.40.0) and "disconnected" in
  yellow when a tower has decoupled from the bus; during playback the day chart shows the state of charge per tower
  (from the HA history, from 1.41.0 also from the daily archive for days written or imported from then on; integration
  1.1.0 or later).
- Turquoise = cell is being balanced right now (bit mask of the BMS; character 0 of the hex value = cells 1–4).
- Below each module header: **module voltage** (sum of the cells) and **SOC from the BMS**. BYD delivers no SOC per
  module, only for the whole battery or per tower. In addition there is an **estimated module SOC "≈"**: BMS SOC +
  (module average − median) ÷ slope of the rest voltage – only at rest (at least 10 min without charging/discharging)
  and only below 10 % (≈ 6 mV per %) or above 95 % (≈ 3 mV per %). In between, the rest voltage of LFP is so flat
  (3.25–3.29 V between 15 and 90 %) that no estimate is possible; the card then states the reason.
- **Experimental – line "Balancing ‹exp.› 30 d …"** (from 1.51.0, needs the companion integration 1.2.0 or later and the
  daily archive): how much a module caught up with its tower's median through balancing in 30 days (+) or was
  balanced more (−), in Ah; the tooltip and the module window also show 7 and 90 days. Calculated from the balancing
  minutes in the daily archive × 66 mA (measured on one HVS, ±15 %; not measured on HVM) – not a measurement, and it
  does not tell where a module stands. The sensor "Balancing caught up (experimental)" is **disabled** by default;
  only after enabling it (Settings → Devices & services → BYD HVS/HVM Logger → Entities → click the sensor → ⚙ →
  **Enable**, it appears after 30 seconds) the line
  appears. Without it the card stays as before; while playing back a day the line is off.
- **Experimental – line "Lag ‹exp.› …"** (from 1.52.0, needs the companion integration 1.3.0 or later): how much less
  charge a module holds than the median of the modules in its tower, with a range – e.g. "1.0 Ah ±0.5", within the
  range "on par". **Measured** while charging at the small step of the cell voltage at about 60 % (for that the
  integration learns the resistance per cell by itself from current steps), carried forward with the balancing minutes
  in between. **Best set "⏱ Polling" to 20 s.** At 30 to 60 s it also learns from companion integration 1.5.0, but more slowly
  ([table in the guide](docs/guide.md#polling-for-the-module-lag)); up to 1.4.1 it never learned anything then. If the values
  arrive less often than every 80 s, it says "polled too rarely" (from 1.61.6).
  Before the first measurement it shows "learning 47/100" (current steps) or "waiting" (for a charge
  through about 60 % at no more than 6 A); after 6 weeks without a measurement "too old". From 1.52.1 it also shows
  something without a result: "pending" (first run still due, about 3 minutes after enabling), "computing …", "error"
  or "no data", with the reason in the tooltip. The tooltip and the module window give the date, the measured value
  and the range. From 1.60.0 (with companion integration 1.4.0 or later) they also show the **steady loss**: whether a
  module loses more charge every day than the others, e.g. "steady loss 35 mAh/day", "no steady loss" or "learning,
  measurements span 6 of 21 days". It is learned from at least 5 measurements over 21 days, often longer, and included
  once learned. What counts is the days between the first and the last measurement, not calendar days. Tested on one HVS only. The sensor "Module lag
  (experimental)" is **disabled** by default and is enabled as above; only then does the integration start learning
  (hourly, from the recorder).
- **Scale** (button at the bottom): Auto (shows the smallest differences), Day (fixed during playback), 3.00–3.50 V,
  2.70–3.75 V or a custom range with a dual slider. With a fixed scale there are guide lines at 2.80 V and at the start
  of the charge brake; the top and bottom of the bars show the scale limits in volts (not cell values).
- Weak cells show up mainly with an **empty battery** (SOC < 10 %): there a cell with less capacity deviates clearly
  downwards, with a full battery hardly at all.
- Tap a module → detail view: large bars with a voltage axis, 24 h history (band of all cells, weakest/watched/selected
  cell, SOC), day bar ("Last 24 h", the last days, calendar – earlier days right in the window), time slider, cell grid,
  temperatures; ‹ › and the arrow keys switch modules. With several towers the
  detail view refers to the median of the respective tower.
- **Play back a day:** bar at the top – choose a day (today, previous days, calendar) and play it back. Card, key
  figures, trend marker and detail window then show that moment; a point in the trend opens its day. Below it a day
  chart like the BYD-Logger: power (red, − = charging), SOC (green) and balancing (turquoise) over 0–24 h; tapping or
  dragging in the chart jumps to that moment; red background = recharge up to the reserve (forced recharge, see
  `forced`). Without the archive, playback reaches back as far as the HA history keeps
  data (usually 10 days); older days come from the daily archive (step 7, needs the companion integration).
- **Battery info** (button at the top right): a table like the BMS view of the BYD-Logger – serial number, type, SOC,
  SOH, voltages, current, power, Umin/Umax with cell, Uav/Udiff, temperatures, energy and efficiency (from the energy
  settings, below them per BMU), balancing, firmware, parameter table (PT), status; with several towers one column per tower plus "Total". Below it the modules (up to 8 per tower) with U,
  Umin/Umax, Uav/Udiff, temperature, balancing and estimated SOC (only where the voltage is meaningful); with several
  towers via tabs. If the firmware check in byd_hvs (0.5.0 or later) is enabled, the firmware row also says whether BYD offers a
  newer one (from 1.79.5) or it is up to date (from 1.80.5, [guide](docs/guide.md#show-newer-firmware-from-byd)). "Copy as text" puts everything on the clipboard, e.g. for a forum. If the companion integration is
  missing, admins see a yellow note at the bottom with a link to the guide (from 1.29.0).
- **Package** (button at the far right, also at the top right of the battery control, from 1.55.0): all cards of the package and the blueprints with the version in the
  browser and on the server and a status (up to date, outdated, not added, loaded more than once), the integrations
  byd_hvs and companion integration with their version, the environment (HA version, language, browser, admin, loader
  file or single resources, battery type) and "Copy for troubleshooting" – without serial number, addresses, names and
  entity IDs. An orange dot on the button shows that something doesn't match.
- **Add or replace a module** (in the "Battery info" window): shows whether the battery is in the window BYD requires
  for a new module (25–35 %, modules within 5 %), how far there is still to discharge/charge, whether it is at rest,
  when it was last fully charged, and the module voltages – optionally with the measured voltage of the new module for
  comparison. With a Fronius GEN24 (charge & hold + charge block, step 8) additionally **"bring to target and hold"**:
  bring the battery to the target and hold it there until the installation – from below via the backup reserve, from
  above via a charge block (Modbus; if HA fails it stays in place – untested, test it first).
- **History & report** (in the "Battery info" window), five views with 7/14/30/90/365 days or all ("Cycles" without
  "all") – the first four need the daily archive (step 7), "Cycles" only the Home Assistant statistics:
  - **Modules:** for every day, the distance of each module from its tower's median at the lowest SOC of the day –
    average of the module cells and its lowest cell; there weak modules and cells show. Table start → latest → change.
    A new or replaced module should catch up with the others.
  - **Cells:** for each cell of a module the distance from the tower median at the lowest SOC, only on comparable days
    (SOC down to 10 %) – shows which cells are getting weaker and since when; the weakest cells also in the report.
  - **Balancing:** minutes of balancing per cell and day for each module. The BMS balances the cells that are higher –
    a module that is hardly balanced while the others are balanced a lot is lower.
  - **Capacity:** measured energy between **empty** (lowest cell ≈ 2.85 V, BMS sets 1 %) and **full** (highest cell
    ≈ 3.65 V, BMS sets 100 %) – what is really usable, next to the nominal capacity, the health (SoH) according to the
    BMS and the energy per 100 % of the SOC display. Plus, from the BMS log, by how many percentage points the SOC jumps
    at the ends.
  - **Cycles:** from one low point of the battery to the next (at least one fifth of the nominal capacity charged in
    between) – a cloud or a short charge from the grid does not split a cycle. Per cycle start, duration, in, out,
    efficiency (only with almost the same SOC), SOC and end; "!" for a gap, a meter jump or more out than in.
  - **Marks** in all charts: firmware update, serial number changed, fault (BMS log) and your own (`history_marks`);
    red dots at the bottom = forced recharges from the grid (`forced`).
  - **Condition report:** one HTML file with current values, modules, the charts and tables of all three views, the
    cell ranking per module (which cells were most often the lowest or highest),
    the marks, the trend of the weakest cell and the BMS log summary – open it in the browser and print it as PDF for your
    installer or BYD; also "copy as text". In the window and in the report, a box shows all values of the day when you
    move over a chart (on a phone: tap or slide a finger sideways); in the report, terms with a dotted underline and the
    table numbers in their rows and columns also explain themselves (hover or tap).
- **BMS log** (button at the top right, only with step 8a and the companion integration): the battery's event log in a
  window – at the top the last SOC fine calibration, last error, deviation of the battery clock, last read; below it the
  events by day, filterable (calibration, charge/discharge, balancing, errors, system) and by period (7/14/30/90 days, all).
  Tap an entry to see the raw bytes. Switch **"Months"**: per month fine calibrations (rough calibrations in a column of their own, if there were any), state-of-charge jumps at the
  bottom/top (count · avg. points), balancing (avg. minutes per cell and day from the daily archive), faults, firmware
  updates and power-ons – over the whole log.
- Admins see "⏱ Polling" at the bottom: polling interval via the companion integration (off, 10–60 s); the byd_hvs
  settings stay unchanged. The integration can only poll **more often** than byd_hvs itself (its default is 600 s);
  faster than ~20 s does not work because one read takes ~9 s. Without the integration the button leads to the byd_hvs
  options.

## 3a. Battery balance card (optional)

What the battery earns, how it ages and whether it fits the system – from the long-term statistics of the energy
settings (battery, grid, solar) and the state of charge. Easiest via the **"Balance"** button at the top right of the
battery cells card (a window, appears by itself); or as a card of its own. No BYD battery needed (BYD values such as the BMU counters and
the type are added when byd_hvs is there); with the companion integration also the measured usable capacity from the
daily archive.

```yaml
type: custom:akku-bilanz-card
```

- **Balance:** per month (12, 24 or all) or year – grid import saved (discharge × import price), lost feed-in (charging
  from PV × feed-in tariff), charging from the grid (× import price) and the result. Prices per day as in the PV
  statistics card (price sensors of the energy settings with the attribute `tarife`, otherwise the current price or
  fixed prices; price sensors may also be in ct/kWh or EUR/MWh, feed-in from 1.79.2, import from 1.79.3). With several grid meters (e.g. peak/off-peak, EDF Tempo) or a price sensor without `tarife` (e.g.
  Tibber, Nordpool) the import price applies per hour: from the cost statistics Home Assistant keeps for each grid
  meter (cost ÷ kWh, i.e. the price valid at that time), otherwise from the hourly mean of the price sensor (if it has
  long-term statistics), otherwise estimated from the same hour on similar days (from 1.80.6; for meters with a fixed price the one currently set); hours without any grid import take, with several
  meters, the meter that usually counts at that time and also counted on that day (e.g. the Tempo colour), otherwise
  the same hour of the nearest similar day. A feed-in price that changes (e.g. an exchange price) applies per hour in the same way from 1.80.0,
  from the compensation Home Assistant records for each feed-in meter. Charging counts as grid charging when PV could not cover it in that hour.
- **Lifetime:** at the top charged, discharged, full cycles (discharge ÷ nominal capacity) and efficiency over the whole
  statistics ("since …", from the battery meters of the energy settings; the BMU values follow as a note, `totals: bmu`
  shows the BMU at the top as before; more out than in: "–" with a note instead of above 100 %, also checked per month); per month cycles, energy, efficiency (the same meters, corrected for the change
  in state of charge), measured usable capacity, SoH and **forced
  recharges**: when the state of charge falls more than one point below the inverter's minimum, a GEN24 for example
  charges from the grid with ~415 W back up to it (number above the bar).
- **Right size?** Days empty / full / both on the same day per month (both = more battery would have helped), average
  daily swing, and a calculation over the hourly values of the last year: how much grid import and money a battery that
  is absent, half, 1.5 times or twice the size would have meant – simplified (charges only PV surplus, no power limit);
  the differences say more than the absolute values.

| Key | Default | Meaning |
|---|---|---|
| `title` | "Battery balance" | heading |
| `default_tab` | `euro` | tab when opened: `euro`, `life`, `fit` |
| `reserve` | `5` | minimum state of charge of the inverter (%), for forced recharges; "empty" = daily minimum ≤ `reserve` + 0.5 |
| `empty_soc` / `full_soc` | `5.5` / `99.5` | from when a day counts as empty or full (%) |
| `discharge_factor` | `1` | share of the battery discharge that reaches the house – for meters on the DC side (e.g. the battery counters of a Fronius) ~`0.95` |
| `price_import` / `price_export` | energy settings | fixed prices per kWh, come before every price sensor (then no hourly price); `price_import_entity` / `price_export_entity` = other price sensors (a price sensor with long-term statistics and without `tarife` applies per hour, feed-in from 1.80.0) |
| `soc` / `soh` | `sensor.<prefix>_state_of_charge` / `_state_of_health` | state of charge (with long-term statistics) and health – from package 1.57.0 the card also finds these, the BMU counters, type, modules and towers of byd_hvs under a different entity ID (like Battery cells); only set them if they are named completely differently |
| `charge_total` / `discharge_total` | `sensor.<prefix>_charge_total` / `_discharge_total` | BMU counters (note in Lifetime, with `totals: bmu` the lifetime values) |
| `totals` | `energy` | lifetime values at the top of Lifetime: `energy` = battery meters of the energy settings (or `battery`) over the whole statistics, `bmu` = BMU counters as up to 0.1.1; without battery meters the BMU |
| `capacity_kwh` | from type × modules × towers | nominal capacity; with several batteries in the energy settings the size of all of them, then the card also shows full cycles per month |
| `battery` | energy settings | `{ charge, discharge }`: other statistic IDs for battery charge and discharge. Needed if several batteries are set up in the energy settings and only one should count; if only one of the two is given, the other comes from the same battery |
| `archive` | automatic | `false` = do not load the measured capacity from the daily archive |
| `prefix`, `language` | `byd`, `auto` | as for the battery cells card |

When opened, the card loads the hourly values since the first month with battery energy in blocks of three months (a
few seconds) and reloads them every hour.

## 4. Key-figure sensors

Four sensors over **all cells of all towers**:

| Sensor | Unit | Meaning |
|---|---|---|
| `sensor.akku_zellen_spreizung` | mV | highest − lowest cell |
| `sensor.akku_schwachste_zelle_abweichung` | mV | lowest cell − median (negative) – for the trend in the card |
| `sensor.akku_tiefste_zellspannung` | V | lowest cell voltage |
| `sensor.akku_hochste_zellspannung` | V | highest cell voltage – for the charge brake (step 8) |

**With the companion integration from 0.9.0 they come by themselves** – under exactly these entity IDs, without a file
and without a restart.

Without the integration (or with an older one): either **as a package** (`helfer/byd_akku_zellen.yaml` to
`/config/packages/`, instructions in the file) or **via the UI** as template helpers (`helfer/UI-Helfer.md`). Towers
and modules come from `sensor.byd_towers` / `sensor.byd_modules` – nothing to adapt; both must be enabled in byd_hvs
(the companion integration from 1.0.1 works without them and says so under Repairs when they are missing).

If you already have the sensors that way, you keep them: the integration creates nothing twice and never touches
them. Switching is optional, see the [integration's README](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration#english) ("Key-figure sensors").

## 5. Alert (blueprint)

Import `blueprints/automation/byd_akku_zellwarnung_en.yaml` (Settings → Automations → Blueprints → Import blueprint, URL
of the file in the repository) and create an automation from it.

Defaults: cell < 2.80 V for 1 min, spread > 350 mV for 10 min, BMS error for 2 min; at most every 6 h (errors always).
Without further settings a notification appears in the sidebar. Push to the phone: under "Actions when triggered" e.g.

```yaml
- action: notify.mobile_app_my_phone
  data:
    title: "{{ title }}"
    message: "{{ message }}"
    data:
      tag: akku-zellwarnung
      url: "{{ url }}"
```

Example text: *“Cell spread 380 mV, weakest cell M1.15 (−170 mV from the median).”*

On the threshold: under load at the end of discharge the spread is briefly much larger than at rest. On an HVS with an
aged cell, 250 mV would have triggered 10 notifications in one month, 350 mV none.

**Early warning** (`blueprints/automation/byd_akku_fruehwarnung_en.yaml`, needs the companion integration 0.3.0 or later
and the daily archive 1.2.0 or later): checks once a day (default 09:00) and notifies at most every 7 days when

- the **weakest module** is below −150 mV (lowest cell vs the tower median at the lowest SOC, median of the last 7 days
  with the SOC down to 10 % – healthy modules −5 to −20 mV) or gets worse by more than 40 mV within 30 days,
- the SOC jumps by 10 or more percentage points at "empty" on average over the last five times (BMS log, step 8a),
- the **usable capacity** drops below 70 % of the nominal capacity.

Only values from the last 45 days are reported. Every threshold can be set and turned off with 0. Notification and push as for the cell alert (`{{ title }}`,
`{{ message }}`, `{{ url }}`). The default sensors match HA in English – in other languages pick the three sensors of the
integration.

## 6. Import old data: BYD-Logger and Solar.web (optional)

The **data import** card fills Home Assistant's long-term statistics with the time before. It needs no Python and no
token: choose the files, look at the preview, import.

```yaml
type: custom:daten-import-card
```

| Source | Files | What is imported |
|---|---|---|
| **BYD-Logger** mit Ladeleistungsbegrenzung | day logs like `20260125_BYD_BMS1.log`, ideally the whole folder | the sensors from step 4, the byd_hvs sensors (state of charge, power, voltages, temperatures) and the daily archive for "play back a day" (companion integration 0.6.0 or later) |
| **Fronius Solar.web** Premium | reports as Excel files with 5-minute values and all channels, ideally all years at once | the meters of the energy settings (PV per MPPT or total, grid import and export, battery charged and discharged) and the state of charge |

![Data import](docs/bilder/en/28-data-import.png)

- **Preview first:** nothing is written until you press "Import". The card compares the files with the hours Home Assistant
  recorded itself and only ticks what matches.
- **Your own values stay:** only missing hours are written; for meters only the time before the first value. A second run
  changes nothing.
- **Backup and undo:** before writing, the browser downloads a backup. "Undo" on the card takes an import back, even an
  interrupted one.
- **Requirements:** an administrator account, a browser on a PC (the Home Assistant app cannot save the backup; on a phone and in the app the card says so from 1.36.0), Home Assistant
  **2026.11** or later (the preview also works before that), and every sensor must have been running for at least one full
  hour. Everything is calculated in the browser; the files do not leave your device.
- **Order:** if you have both, import the BYD-Logger first (more precise state of charge), then Solar.web.
- **Limits:** costs in euros are not filled in. The column names of a German Solar.web export are recognised reliably; for
  other languages you can pick the columns by hand.

Settings (all optional): `language:` (12 languages, otherwise that of Home Assistant; from 1.75.0, before that only `de`
and `en`), `time_zone:` (time zone of the files, otherwise that of Home Assistant),
`entities:` with `spread`, `weak`, `lowest`, `highest` if the sensors from step 4 have other names.

<details><summary>For older Home Assistant versions or without a browser: the Python script <code>importer/byd_log_import.py</code></summary>

It computes hourly values for the sensors from step 4 from the day logs and writes them into the long-term statistics.

Requirements: Python 3.9+ (standard library only; on Windows possibly `pip install tzdata`), the three sensors have
been running for at least one full hour, a **long-lived access token** (Profile → Security) in a file or in the
environment variable `HA_TOKEN`. Day logs with a decimal comma (BYD-Logger on a German Windows) are read by the script
from package 1.43.1 (before, every line was dropped).

```bash
# 1. dry run – writes nothing, shows what would happen
python3 byd_log_import.py --logs "C:\BYD-Logger\Log" --url http://homeassistant.local:8123 --token-file ha_token.txt
# 2. apply
python3 byd_log_import.py --logs "C:\BYD-Logger\Log" --url http://homeassistant.local:8123 --token-file ha_token.txt --apply
```

Safety:
- Without `--apply` **nothing** is written.
- Only hours **before the sensor was created** (time from the entity registry) are imported – what Home Assistant
  recorded itself stays untouched.
- Hours that already exist (e.g. from the last run) are skipped; a second run therefore changes nothing. `--overwrite`
  replaces them (only before the sensor was created).
- The double hour when the clocks go back (log jumps from 02:59 to 02:00) is separated correctly.
- With several towers the BMS logs are merged by time (±15 s); if a tower's log is missing on a day, the day is
  skipped.

More switches: `--von/--bis` (days), `--bms 1,2` (only these towers), `--tz` (time zone of the log times, default = time
zone of HA), `--spread/--weak/--lowest` (other sensor IDs, empty = leave out), `--min-samples` (measurements per hour,
default 30), `--offline --export file.json` (only compute, without HA), `--archiv FOLDER` (also write the daily archive
for "play back a day" – then copy it to `/config/byd_hvs_logger/archiv/`; days that already have HA data stay
unchanged).

</details>

## 7. Daily archive for "play back a day" (optional)

The HA history usually keeps only 10 days. So that older days can be played back too, the daily archive saves the
previous day from the HA database (read-only) to `/config/byd_hvs_logger/archiv/` every night from 00:20 – about
0.8 MB per day and tower. Towers, modules and time zone are detected. Requirement: the **companion integration**
(step 2) – it delivers the archive to the card with authentication. From companion integration 1.0.0 any Home
Assistant database works (SQLite, MariaDB/MySQL, PostgreSQL): it reads through HA's recorder, without its own
connection and without a password. Before that, and with the package script, only the default SQLite database.

- **With the companion integration 0.4.0 or later (recommended):** it writes the archive itself – no script, no YAML,
  no restart. Option "Write daily archive by" (Settings → Devices & services → BYD HVS/HVM Logger → Configure) =
  **Integration**; that is the default when the package part below is not installed. Button "Write daily archive now",
  sensor "Daily archive" (newest day – should be yesterday). If HA was off at 00:20 it catches up shortly after the
  start; failures show the notification "Battery daily archive failed".
- **Catching up** (button, after a start, script with `--catchup 9`) only works for days that are still in the HA
  database: with a short retention (`recorder: purge_keep_days`, default 10) correspondingly fewer.
- **As a script** (as up to package 1.8.0): installation is described in `archiv/akku_archiv_paket.yaml` (script to
  `/config/scripts/`, package file to `/config/packages/`, restart HA). If the integration is set to "Integration",
  this automation does nothing.
- **Switching from the script:** set "Write daily archive by" to "Integration". Then `/config/scripts/akku_archiv.py`
  and `/config/packages/akku_archiv.yaml` can go (restart HA). An `akku_archiv.yaml` up to package 1.8.0 does not check
  this yet – remove or replace it when switching, otherwise both write at 00:20.
- **Battery energy from the inverter (companion integration 0.5.0 or later, recommended):** the BMS can report too little
  current at low load. Measured on an HVS 12.8, up to ~0.08 A were missing at night, ~7 % of the battery energy
  over the year. The inverter's energy counters are more accurate. Once they are set in the integration ("Battery
  charged – energy counter", "Battery discharged – energy counter"), charged/discharged, the capacity measurements and
  kWh per 100 % come from their hourly statistics. Within each hour the energy is spread by the BMS power curve. All
  days in the archive are recalculated once; the BMS values are kept for comparison.
  - Fronius with fronius_modbus: "Storage charging lifetime energy" (charged) and "Storage discharging lifetime energy"
    (discharged); fronius_modbus picks the right channel itself. If you also have the "SunSpec" integration, its
    `…_mppt_module_2_lifetime_energy` and `…_mppt_module_3_lifetime_energy` work too (on the Symo GEN24 the battery
    "strings" 3 and 4). Compared on one system, both pairs are identical hour by hour.
  - When saving, the integration checks the counters against the BMS (30 days). Expected: ratio about 1.0–1.1 and
    hardly any energy in the opposite direction; swapped or wrong sensors are rejected.
  - As a script: `--energy-in <sensor> --energy-out <sensor>` in `args` or in the `shell_command`; `--energy-check` only checks.
- **Daily logs in the BYD-Logger format (companion integration 0.7.0 or later, optional; HVS with 1–3 towers, several
  from 0.10.0):** the daily archive keeps
  the cells every 2 minutes. Current, the energy counters and the individual temperatures are not in it, and the fine
  history in HA is gone after about 10 days. If you enter a folder in the integration ("Daily logs – folder"), the same
  nightly run also writes the previous day with **every poll** (about every 20 s). The files are built like the day
  logs of the "BYD-Logger mit Ladeleistungsbegrenzung" tool (compared with 301 days of real logs of an HVS 12.8). The
  BYD-Logger loads them via "Logdatei laden" (load log file) → `YYYYMMDD_BATT.log` (tested with one day of an
  HVS 12.8):
  - `YYYYMMDD_BATT.log` (names the two data files), `YYYYMMDD_BYD_BMS1.log` (SOC, power, voltage, current,
    temperature min/max, cell key figures, module averages, every cell) and `YYYYMMDD_BYD_BMS1_SEC.log` (output
    voltage, counters charged/discharged, balancing per cell).
  - In addition `YYYYMMDD_BYD_BMS1_HA.log` with what HA knows beyond that: every temperature probe, SOH, state and
    error number of the BMS, number of the lowest and highest cell. Same rows and time stamps as `…_BYD_BMS1.log`.
  - **Several towers (companion integration 0.10.0 / package 1.35.0 or later):** HVS with 2 or 3 towers get one pair
    `…_BYD_BMS2.log` / `…_BYD_BMS2_SEC.log` etc. per tower (plus `…_BYD_BMS2_HA.log`), built as for one tower; cells
    and modules count from 1 in each tower, `BATT.log` names all of them (`NUMBMS=2`). All files of a day have the same
    time stamps – a row is written only when all towers are complete. Power is the system's (the same in every file),
    voltage, current, temperature and output voltage are the tower's (sensors `tower_<t>_…`). The model was BYD-Logger
    files of an HVS with **2 towers**; 3 towers are derived from it. **On a real system with 2 towers** the daily logs
    are written and the BYD-Logger loads them; according to a user's report, the values matched its own files for one
    day (the readings are just further apart). 3 towers have not run on a real system yet (entity IDs for tower 3 inferred from byd_hvs' naming pattern). Nothing changes with one
    tower.
  - **Folder:** it must exist; you type the full path. With Home Assistant OS, best a network share mounted in HA
    (Settings → System → Storage → add a network storage, usage "Share" → `/share/<name>`). Home Assistant Container
    (Docker) has no such menu: mount the share on the host, pass the folder to the container as a volume (e.g.
    `/mnt/nas/akkulogs:/media/akkulogs`) and enter a subfolder as the container sees it (e.g. `/media/akkulogs/byd`).
    The integration creates `/config/byd_hvs_logger/tage` itself, but that ends up in
    every HA backup (about 6 MB per day, 2.2 GB per year). It does not write below `/config/www`.
  - **How it runs:** right after saving, the last 9 days are written, then the previous day every night from 00:20.
    The button "Write today's daily logs" writes the current day up to now; the nightly run replaces it with the whole
    day. If the folder cannot be reached, the notification "Battery daily archive failed" shows the reason. The
    integration then retries hourly and catches up the days. If the folder was on a mounted network storage last time
    and that storage is not mounted right now, nothing is written. Otherwise the files would end up on HA's own disk,
    and HA could only mount the share again once the folder is empty.
  - **Existing files** from somewhere else (e.g. from the BYD-Logger itself) are never overwritten. The day is then
    skipped and named in the result. The integration remembers what it wrote itself in
    `/config/byd_hvs_logger/archiv/tageslogs.json`.
  - **Differences to the BYD-Logger:** HA polls about every 20 s, the logger every ~11 s, so there are half as many
    rows. The balancing words 11 and 12 are 0, FWA and FWB are equal (HA only knows the active firmware). Time is local
    time without a zone, as in the logger. The header line contains the battery's serial number, as in the logger: do
    not share the files publicly.
  - **Limits:** HVS with 1–3 towers only (there is no sample from the logger for HVM/HVL; towers with different
    numbers of modules do not work), only when the integration writes the archive (up to 0.11.0 SQLite only). It needs these byd_hvs sensors: power, current, battery
    and output voltage, temperature min/max, and from the tower `soc_diagnosis`, `min_cell_voltage_mv`,
    `max_cell_voltage_mv`, `charge_total`, `discharge_total`. With 2–3 towers the tower's values replace the system's
    current, battery and output voltage and temperature: `tower_<t>_battery_voltage`, `tower_<t>_current`,
    `tower_<t>_temperature_min_cell`, `tower_<t>_temperature_max_cell`, `tower_<t>_output_voltage` (whether byd_hvs
    creates them enabled is not checked for several towers). If one is missing, the notification names it.
  - As a script: `--logs FOLDER` in `args` or in the `shell_command` (at most ~35 s per run, the rest on the next
    run); `--logs-today` writes only the current day.

If you have an older archive under `/config/www/akku-archiv/`: move it to `/config/byd_hvs_logger/archiv/`.

For the time before HA: the data import (step 6) does the same from the logger's day logs.

From version 1.1.0 the script also writes a small figure per module into `index.json` for every day (at the lowest
SOC of the day: average and lowest cell of each module vs the tower median) – that is what "History & report" shows.
From 1.2.0 also energy in/out, balancing per module, the moments "empty" and "full" and from them the measurements of
the usable capacity – for "History & report" and the sensors of the companion integration (early warning). From 1.3.0
also the distance of every cell from the tower median for each day ("Cells" view). Older
archive days are filled in automatically, up to 25 s per run.

## 8. Fronius GEN24: battery control, charge & hold, charge block, full charge and charge brake (optional)

Only for **Fronius Symo/Primo GEN24 Plus** with the community integration **fronius_modbus**. Instructions in the
[Fronius guide](fronius-gen24/README.en.md):
- **Battery control** (`custom:akku-steuerung-card` + blueprint `fronius_akku_steuerung_en.yaml`): charge from the grid
  with power, target SOC and maximum duration; ends by itself and switches back to automatic – with a check, retries
  and a test every 5 minutes that the inverter really follows. Powers also in C
  ("2.2 kW (0.17 C)", relative to the nominal capacity). Compact (`compact: true`) with chips and an "Automations"
  window; at its top the **check-up** (until 1.25 "recap"): per automation from the logbook (newer: "Activity") a bar of the last 7 days
  showing when it intervened or would have intervened in "Observe" mode, warnings and a verdict ("acting", "decide",
  "check" …) – helps decide what to switch to "Active"; tapping shows the chart with every intervention. From 1.22.0 also as a page of
  its own: the **Control** tab in the new view (or `layout: page`) lists all functions by group, with their settings,
  what they need and what they give way to ([guide](docs/guide.md#own-page-control)). From 1.23.0 the **fine settings**
  of the automations (check time, powers, voltages, time windows …), which used to exist only in the automation, can be
  changed there as well. From 1.40.0 a function says "No automation – switches nothing" if its automation is missing,
  off or unavailable (for admins; from 1.53.0 with the "BYD HVS/HVM Manager"
  integration it shows instead what 2.0 does per function, e.g. "Off in 2.0"; from 1.58.0 the card uses the helpers 2.0 reads there), from 1.44.0 also if two automations of the same function are on (they switch twice). From
  1.45.0 the **Reset everything** button at the bottom (for admins) ends whatever is running, sets every function on "Active" to
  "Off" (except charge brake, charge limit and discharge brake) and returns the inverter to automatic (from 1.67.0 also with 2.0, which then
  runs the reset itself); from 1.56.0 the
  **manual mode** box above it lets the battery control automation leave the inverter alone for 1 or 4 hours (for trying
  things by hand; other automations keep running; from 1.57.0 also with 2.0 when 2.0 reports its helper). From 1.72.0 the state of charge shows one decimal
  by itself if tenths are available (`soc_decimals: 0` = whole percent). From 1.73.0 the card says "Would charge from the grid" if the
  battery control of 2.0 only observes, and shows the full charge check time from the automation (both for admins). From 1.26.0 the page starts with the **timeline**: state of charge of the
  last 12 hours and forecast for the next 24 with reserve, sun, schedule and "Coming up"; charge & hold can be planned in it by
  dragging the target and "hold until" with a finger. Next to it the settings at a glance (control mode, backup reserve,
  grid charge power, grid target), each with the function that holds it.

  <img src="docs/bilder/en/33-control-page.png" width="620" alt="The Control page with all battery functions">
- **Charge & hold** (blueprint `fronius_akku_laden_halten_en.yaml`, optional): charge the battery to the target and hold it
  until a given time – e.g. when the grid operator announces a shutdown. It is held via the inverter's backup reserve:
  on the grid the battery does not discharge below it, in a power outage the inverter releases it by itself – even
  without Home Assistant (that is what the reserve is for). Afterwards the automation restores the old reserve. The
  battery is held at 95 % at most (from package 1.30.0, adjustable): a GEN24 rejected anything higher as backup
  reserve. With a target above that, it charges to the target and holds at 95 %. Needs backup power set up and
  fronius_modbus with web access; test before you rely on it (instructions in the Fronius file).
  Optionally (from package 1.33.0, off by default) charge & hold holds via the **discharge block** of fronius_modbus
  (`block_discharging`) instead: this also works above 95 %, it holds whatever level the battery has, and charging
  stays possible. How the inverter behaves with it in a power outage has not been tested – keep using the backup
  reserve for announced outages. Switch it on in the fine settings of charge & hold. From package 1.38.0 the battery
  control sets the block itself at the end of charging, without brief discharging in between; details in the Fronius
  file ("Optional: hold via discharge block").

  <img src="docs/bilder/en/08-start-charge-hold.png" width="420" alt="Start charge & hold">
- **Charge block** (blueprint `fronius_akku_ladesperre_en.yaml`, optional, needs charge & hold): additionally blocks
  charging while holding (`block_charging`), so the battery stays at 25–35 % for adding a module. Started from the
  battery cells card ("Add a module …"). Unlike the reserve it is a Modbus block: if Home Assistant fails, charging
  stays blocked. Not yet tested on a real system.
- **Full-charge guard** (blueprint `fronius_akku_vollladen_en.yaml`, optional): the BMS SOC is most accurate after a full
  charge. If the battery has not been full for longer than set (default 14 days), it reminds you ("remind") or charges
  it from the grid to 100 % at night ("active") – at low power, only 500 W (adjustable) once the voltage of the highest cell gets
  high, and a cut-off above 3.70 V (with "gentle grid charging" active, that one lowers the power); target, power and duration
  of the battery control are restored afterwards. Section "Full
  charge" in the battery control card.
- **Charge brake** (blueprint `fronius_akku_lade_bremse_en.yaml`): when the highest cell reaches the start value while
  charging (e.g. 3.45 V), HA lowers the PV charging power in 20 % steps, never below a minimum power – like the charging
  power limitation of the BYD-Logger. Test with "observe only" first.
- **Charge limit** (blueprint `fronius_akku_lade_grenze_en.yaml`, optional, from 1.53.0): the battery charges from PV at
  most with the set power (e.g. 5 kW), from a state of charge on or always; what it does not take above that goes to the
  grid. HA sets the inverter to "PV charge limit" for this only while the battery charges close to the limit. The charge
  brake takes precedence. Test with "observe only" first.
- **Calibration aid** (part of the charge brake, blueprint `fronius_akku_kalibrierhilfe_en.yaml`, optional): at night with
  a low SOC it limits discharging to a few hundred watts so the BMS can do its **SOC fine calibration** ("SOC
  calibration fine"), and remembers the last complete run. It favours the calibration, it cannot force it, and whether
  it happened only the BMS log shows – details and limits in the Fronius guide.
- **Discharge brake** (blueprint `fronius_akku_entlade_bremse_en.yaml`, optional): if the lowest cell falls below a
  threshold at the end of discharging (default 3.00 V), HA raises the backup reserve to the current state of charge – the
  battery stops discharging until the state of charge is 3 points above it again; in a power outage it releases
  immediately. Every 14 days the battery may run down to empty once so the BMS calibrates at the bottom. For a weak cell
  until it is replaced; recalculated on a battery with a weak module: held 8 times in 10 months (all in November), at
  most ~0.3 kWh each. Test with "observe only" first.
- **Gentle grid charging** (blueprint `fronius_akku_netzladen_sanft_en.yaml`, optional): when charging from the grid
  (battery control, also the full-charge guard and charge & hold), HA lowers the grid charging power in two steps shortly
  before the highest cell rises steeply at the end – by default from 3.40 V to 1.2 kW, from 3.41 V to 0.6 kW. It only
  ever lowers the power and never ends the charge itself. Recalculated: from 3.45 V it would be too late. Whether it
  helps the cells is not proven – the BMS only reports "full" once a cell reaches ≈ 3.65 V, at any power; fewer peaks
  above that and fewer charging bursts at the end are possible. Charging takes longer: calculated from a few charges,
  about 10–40 minutes more up to the steep rise; how long the final phase to 100 % takes at 600 W has not been measured
  yet. Test with "observe only" first.
- **Follow-down reserve** (blueprint `akku_reserve_nachfuehren_en.yaml`, optional, not only for Fronius): for winter with
  little PV. Below the start value (e.g. 40 %) the battery no longer discharges; when the BMS's own consumption lowers it,
  HA lowers the inverter's reserve or minimum state of charge step by step – just above the state of charge, down to the
  lower limit (e.g. 5 %). This way the inverter does not recharge from the grid (seen on a GEN24: a good 2 points below
  its minimum it charges with ~400 W up to it). When PV charges the battery above the start value, the reserve goes back.
  Test first which setting triggers the recharge on your own system; while the reserve holds, the BMS does not calibrate
  at the bottom. If the battery discharges despite the reserve, the automation warns (from 1.62.0). Section "Follow-down reserve" in the battery control card. Test with "observe only" first.
  Developed on a Fronius GEN24, never tested on other inverters. **Do not set it to "Active" on Sungrow, SMA or GoodWe:**
  a Sungrow recharges from the grid as soon as the state of charge is below the reserve, and SMA and GoodWe do not intend
  the reserve for continuous writing (flash memory).
- **Schedule** (blueprint `fronius_akku_zeitplan_en.yaml`, optional, needs charge & hold): starts charge & hold at fixed times,
  e.g. every night in the cheap hours – charge and hold or hold only, per weekday. You set the times in the battery control card.
  Tested in the simulation and once for 45 minutes on a GEN24 (charge, then hold). Test with "observe only" first.

  <img src="docs/bilder/en/29-schedule.png" width="420" alt="Schedule in the battery control card">
- **Self-consumption** (card only, from 0.16.0): permanently keep 0 to 200 W of feed-in at the grid meter instead of 0 W – for
  systems with a second storage unit that is regulating too. Tested on one GEN24, but not with a second storage unit.
- **Peak loads** (blueprints `fronius_akku_lastspitzen_en.yaml` and `fronius_akku_netzziel_en.yaml`, optional): shows the highest
  quarter-hour of grid import per month, keeps a limit when charging from the grid and can cap peaks – when the battery is almost
  empty, a little power then comes steadily from the grid so that the battery absorbs large loads. Only useful if your grid operator
  charges for the highest quarter-hour. From 1.79.0 there is an experimental variant without web access
  (`fronius_akku_spitzen_modbus_en.yaml`), not tested on any inverter.

  <img src="docs/bilder/en/31-peak-loads.png" width="420" alt="Peak loads in the battery control card">
- **Feed-in** (blueprint `fronius_akku_netzziel_en.yaml`, optional): feeds in from the battery at fixed times, down to a set state of
  charge. Tested in the simulation, not on a real system yet; the grid draw of the capping ran for 15 minutes on a GEN24. Test with
  "observe only" first.
- **Winter care** (blueprint `fronius_akku_winter_schonung_en.yaml`, optional, needs charge & hold, from 1.26.0): for winter
  with a weak module. If the battery is almost empty (at most 5 %) and the lowest cell stays below 3.00 V for 6 hours, it
  starts charge & hold: briefly charge to 10 % and hold for 24 hours. The discharge brake only protects while discharging;
  if the battery then sits idle, a cell with high self-discharge keeps sinking. Whether that does harm and whether 10 % is
  enough is not proven. It is "Off" after creation; first "Observe", "Active" after asking the manufacturer. Not yet run
  on a real system.
- **Balancing hold** (blueprint `fronius_akku_ausgleich_en.yaml`, optional, needs charge & hold, from 1.42.0): for a tower in
  which one module lags behind in charge. The BMS only balances when the cells are far enough apart and the lowest is not too
  low – in winter almost never. So the automation charges once from the grid to 80 %, lowers the target to 70 % (the house
  discharges into it) and holds there until the next noon. It checks cell voltage and spread and ends right away if the
  window does not fit (a healthy battery ends at once). One run per "Active", afterwards it is on "Observe". How much that
  changes the gap has not been measured. It is "Off" after creation; first "Observe". Not yet run on a real system. From
  1.77.0 it can find the target between 65 and 75 % by itself (experimental, off by default).
- **Skip the full charge** (from 1.26.0): "Skip next charge" in the card (helper `input_datetime.akku_vollladen_aussetzen`); on
  "Active" the full-charge guard announces the charge 3 hours ahead by default.
- **Full charge at night or during the day** (from 1.38.0): switch "At night / During the day" in the card. "During the
  day" charges 30 minutes after the end of the calibration aid (default 10:30), so both get their turn on the same day.
  Grid charging during the day has not been tested on any system.
- **Own check time, from 1 day** (from 1.70.0): any check time right in the "Full charge" row; "at the latest every … days"
  from 1 day (button "Allow from 1 day" for older helpers set to 7–60).
- **Weekly report** (blueprint `akku_wochenbericht_en.yaml`, optional, not only for Fronius): once a week, only if something
  happened: interventions and warnings of the automations, BMS calibrations, recharging and grid charging (estimated in
  kWh, with a price sensor also in money).
- **Buttons in notifications** (blueprint `akku_knoepfe_en.yaml`, optional): "Not tonight" in the advance notice of the full
  charge and "Stop now" for charge & hold right in the push notification of the app – only for the people entered, never
  starts anything.

## 8a. BMS event log into a database (optional)

**With the companion integration 0.2.0 or later, it reads the event log itself** (it suggests the battery address from byd_hvs, from 0.9.0 the address lives in its own settings; same logic as the
script below, option "Read BMS log by: Integration") and provides the sensor "BMS last calibration" – then nothing of
this section needs to be set up. If the package part is still installed, also replace `/config/scripts/byd_bmslog.py`
when updating – its hourly sensor rewrites the event list. The script remains for setups without the integration, for
importing BYD-Logger exports and for reading the whole history once.

The BMS keeps its own event log: charge/discharge start/stop, cell balancing, SOC calibrations, clock setting, errors.
`bmslog/byd_bmslog.py` writes it into an SQLite database (default `/config/byd_bmslog.db`) – **directly from the
battery** (like BYD Be Connect, port 8080) or from a `bmslog.xls` export of the BYD-Logger. Duplicate entries are
detected; exports and direct reading can be mixed. From Be Connect only the raw file ("Historical Data") works; the
translated one ("Historical Info") does not contain the data bytes and is rejected.

```bash
python3 byd_bmslog.py read --host 192.168.1.50   # directly from the battery (tower 1; several towers: --units 1,2,3)
python3 byd_bmslog.py import bmslog.xls          # read an export (as often as you like, older exports too)
python3 byd_bmslog.py info                       # period, event types, last SOC fine calibrations
python3 byd_bmslog.py ha                         # one line of JSON for the sensor
python3 byd_bmslog.py export                     # event list for the "BMS log" button of the battery cells card
```

It only needs Python 3.9 or newer; on Windows possibly also `pip install tzdata`.

- **How often:** with the companion integration at the chosen interval (select "BMS log read": off, 2, 3, 6, 12, 24 h;
  default **3 h**) – the BMS log window shows the next read and, for admins, "Read now". Shorter than 2 h rarely helps:
  the battery only starts again at the newest entries after ~1.5 h of rest. Without the integration the package's
  automation reads daily at 20:00.
- **In Home Assistant:** `bmslog/bmslog_paket.yaml` reads at most 500 entries per tower and run and provides
  `sensor.akku_letzte_kalibrierung_bms` – time of the last SOC fine calibration according to the BMS, with attributes
  SOC before/after, lowest cell, calibrations of the last 30 days, last error, offset of the battery clock, result of
  the last run. Installation is described in the file.
- **Viewing:** "BMS log" button in the battery cells card (needs the **companion integration**, step 2). For it the
  script (option `--json-out`, already set in the package) writes `/config/byd_hvs_logger/bmslog/ereignisse.json`
  hourly and after every read: all events of the last 90 days, plus fine and rough calibrations, errors, on/off and firmware from
  the whole log (~0.5 MB). The integration passes it to the card only with authentication. By hand:
  `byd_bmslog.py export --days 90`. An older list under `/config/www/byd-bmslog/` can go.
- **This is the only way to see whether the BMS calibrated** (event "SOC calibration fine") – the reported SOC does not
  change when it does. Matching: calibration aid (step 8).
- **Go easy on the BMS:** with every request the battery controller pages 20 entries further into the past; after a
  longer pause (observed: ~1.5 h without requests) or ~2 minutes after the end of the log it starts again at the newest.
  The log goes back to commissioning (measured: ~3000 pages after a good four years). A daily run therefore only reads
  until known entries appear (usually 1–3 pages, at most 25). What is left over the first time is not read by any later run. The whole history once:
  `byd_bmslog.py read --host … --pages 5000` (in chunks, many hours).
- **byd_hvs is not disturbed:** while the script is connected, byd_hvs cannot reach the battery. It therefore reads in
  chunks (10 pages, then a 90 s pause).
- **Clock:** the times in the log come from the battery clock (UTC). If nobody sets it, it drifts (measured during
  development: 26 minutes ahead, ~14 s per day). When reading directly, the offset is measured and taken out for
  entries of the last 7 days; original and corrected time are both stored. If the battery clock is set (by at least one minute),
  entries from before that are read only afterwards also get the right time from 1.80.0.
- Only verified fields are decoded: for charge/discharge, timing, calibrations, pre-charge and errors SOC, SoH or target
  SOC, voltages, current, highest/lowest cell and temperatures. The raw bytes are always kept. The rare rough
  calibration ("SOC calibration rough") only from 1.29.0 (integration 0.7.1), checked against two HVM logs with Be
  Connect; entries already stored are decoded on the next start.
- **"Events additional info"** (code 21, from 1.31.0 / integration 0.9.0): the extra entry the BMS writes for every
  "Events record" – SOC, SoH, battery and output voltage, the number of the highest and lowest cell and of the warmest
  and coldest probe (the card adds the module) and the pending BMS warnings. Checked with Be Connect against 633
  entries of two HVM towers; confirmed are the warnings Battery Over/Under Voltage and Cells Over/UnderVoltage, the
  others are shown with a "?". Entries already stored are decoded on the next start.
- Reading procedure after [sarnau/BYD-Battery-Box-Infos](https://github.com/sarnau/BYD-Battery-Box-Infos) and
  [redpomodoro/byd_battery_box](https://github.com/redpomodoro/byd_battery_box).

## 9. PV cards and the new view

Statistics, MPPT heatmap and solar outlook need no BYD battery, only the HA energy dashboard. Configuration (German) in
[`docs/pv-karten.md`](docs/pv-karten.md). Savings and costs use the prices of the energy settings; with several grid
meters (e.g. peak/off-peak, EDF Tempo) or an import price sensor without `tarife` (e.g. Tibber, Nordpool) the import
price of each hour, the same way as the battery balance card. Savings = what the house's power would have cost
without the system − what the grid import costs, so energy charged into the battery from the grid is not counted as
savings (in the day view of the new view as well since 1.27.1, in the heatmap's period and day totals since 1.29.0).

**New view:** `type: custom:reiter-neo-card` shows statistics, heatmap, solar forecast and battery in one card with tabs.
The switch at the top right toggles between **New** and **Classic** (the existing cards), remembered per device. Existing
dashboards do not change. From 1.74.0 it also offers **[Neo 3](docs/guide.md#neo-3)**, a third view for battery and control;
the default stays "New". **Without YAML (from 1.31.0):** the same view as the **"BYD battery"** dashboard – Settings → Dashboards →
Add dashboard → under "Community dashboards"; it sets itself up every time it is opened
([guide](docs/guide.md#everything-in-one-view-new--classic)). Settings: [guide](docs/guide.md#everything-in-one-view-new--classic). With battery control, an
extra **Control** tab puts all its functions on one page ([guide](docs/guide.md#own-page-control)).
The one line only shows what is there without further setup: the "BMS log" button and the full "History" need the companion
integration (step 2; without it "History" only shows "Cycles"), battery control and the "Control" tab need the Fronius part (step 8) and settings of their own in
the card. Updates don't change that. From 1.29.0 "Tabs Neo" ("Reiter Neo" before 1.36.0) fills in battery control and its tab itself when added
via "Add card", if the helpers already exist; from 1.30.0 also the trend if the key-figure sensor exists. If the helpers
exist but the battery card has no `control:`, the battery info says so from 1.30.0 (admins); `control: false` means
"deliberately without control here". From 1.36.0 the "Control" tab also comes along without the helpers as soon as
the inverter's storage control mode exists; it lists the missing helpers and admins create them there. From 1.39.0 the
window stays open until you close it, and the helpers go into the category "BYD battery". Overview: "What
appears when" in the [guide](docs/guide.md#everything-in-one-view-new--classic).

From 1.43.0 you can also set things up without YAML: **Edit card** shows a form for the battery-cells card, the battery
control and "Everything in one view", and so does **Edit dashboard** for the "BYD battery" dashboard (Home Assistant
2024.11 or newer). There you tick the "Control" tab or pick the trend sensor, for example; only what you change is
written.

## Languages

All cards speak **German, English, Italian, French, Spanish, Portuguese, Czech, Polish, Slovenian,
Croatian, Slovak and Dutch**. They take the language of Home Assistant (Profile → Language); in Belgium that means
Dutch or French. Set it per card with `language: en` (or `de`, `it`, `fr`, `es`, `pt`, `cs`, `pl`, `sl`, `hr`, `sk`,
`nl`). Any other language → English (German up to package 1.78.1).

- Numbers, date and time follow the Home Assistant settings.
- Helper values that automations check ("Automatik", "Nur beobachten" …) stay German in HA; only their display is
  translated: in the card, and from package 1.75.0 also in the messages of the English blueprints. Logbook entries and
  notifications are written by the automation: English with the `_en.yaml` blueprints, German with the others.
- The translations are machine-made and not yet checked by native speakers – improvements welcome as an issue or pull
  request (texts in `i18n/<card>.i18n.json`).

## Limits / tested

- Tested on an HVS 12.8 kWh (1 tower, 5 modules) with byd_hvs 0.5.x and Home Assistant 2026.11.
- HVM and 2–3 towers: tested with re-created states of the integration (test page). One user reports that an HVM 27.6 kWh with
  2 towers is displayed correctly; 3 towers have not run on a real system yet. Feedback welcome.
- Data import: recalculated with real data of one system (10 months of BYD-Logger, 3 years of Solar.web); writing, second run
  and undo in a test Home Assistant with artificial data. Several towers, several inverters and English Solar.web exports only
  with artificial data – feedback welcome.
- Log importer and daily archive with several towers: tested with artificially generated logs and an artificial HA
  database, not with real ones.
- Fronius part: developed on a Symo GEN24 10.0 Plus with fronius_modbus; that inverter does not accept discharging to
  the grid (setting in the inverter/installer). The blueprints for battery control, charge & hold, the
  calibration aid, the schedule, peak loads and feed-in can be run without an inverter: `dev/akku-steuerung/test_blueprint.py`,
  `test_laden_halten.py`, `test_kalibrierhilfe.py`, `test_zeitplan.py` and `test_lastspitzen.py` (Python 3 with jinja2 and pyyaml) play through their
  sequences, including Modbus outages. `test_vollladen.py` checks when the full-charge guard starts counting ("last full"),
  skipping and the advance notice; `test_winter_schonung.py`, `test_wochenbericht.py` and `test_knoepfe.py` play through
  the blueprints of 1.26.0, `test_ausgleich.py` the balancing hold (1.42.0).
  The charge limit (1.53.0) ran in a test Home Assistant (2026.12 and 2024.11) with a simulated inverter (control mode,
  PV charge limit, lost writes), not yet on a real system.
- English blueprints: checked automatically against the German ones and, for battery control, charge & hold, the schedule, peak loads, the
  full-charge guard, winter care, the balancing hold, the weekly report and the buttons, in the simulation; not yet tested in a running Home Assistant. Feedback welcome.
- New view: in use on one system (HVS, 1 tower); HVM with 3 towers, other languages and the 12-hour clock tested with the
  simulation.
- LVS: should work, untested.
- `sensor.byd_power` of byd_hvs is positive when discharging and negative when charging (checked on an HVS); for other
  power sensors set `power_positive: charge`. From 1.74.0 cards and blueprints convert kW and MW themselves,
  the daily archive and daily logs from companion integration 1.6.0 or archive script 1.8.1. They convert temperatures in
  °F or K to °C from companion integration 1.6.2 or archive script 1.9.0.
- Battery balance: calculations checked with a statistics export of one system (GEN24 + HVS 12.8 kWh), the card itself
  so far only with the simulation of the test page. Other inverters (AC-coupled batteries, other meters): feedback
  welcome.

## License

MIT – © 2026 jdeixi, see [LICENSE](LICENSE). No warranty: battery control and charge brake act on the inverter – at
your own risk.
