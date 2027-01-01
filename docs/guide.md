# Guide: HA BYD HVS/HVM Logger

Step by step from the first setup to everyday use of the cards. For reference (every key, every option) see the
[README](../README.md) and the [Fronius guide](../fronius-gen24/README.en.md).

*Deutsche Fassung: [anleitung.md](anleitung.md)*

<sub>All pictures come from the simulation on the test pages or from made-up data (no real system), Home Assistant
in dark mode. The cards are fully translated, the blueprints come in English and German; some scripts are in German only.</sub>

**Contents**

- [What the package does](#what-the-package-does)
- **Part 1 – Setup:** [1. Requirements](#1-requirements) · [2. byd_hvs](#2-set-up-the-byd_hvs-integration) ·
  [3. Install the cards](#3-install-the-cards) · [4. Add the card](#4-add-the-card-to-a-dashboard) ·
  [5. Key-figure sensors](#5-key-figure-sensors) · [6. Alert](#6-alert-on-your-phone) ·
  [7. Older data and archive](#7-older-data-and-daily-archive-optional) · [8. BMS log](#8-bms-event-log-optional) ·
  [9. Fronius GEN24](#9-fronius-gen24-optional) · [10. PV cards and language](#10-pv-cards-and-language)
- **Part 2 – Everyday use:** [Reading the card](#reading-the-card) · [Detail view](#module-detail-view) ·
  [Play back a day](#play-back-a-day) · [Scale and min/max](#scale-and-minmax-per-cell) ·
  [Battery info](#battery-info) · [Add a module](#add-or-replace-a-module) · [History & report](#history--report) · [BMS log](#viewing-the-bms-log) · [Battery balance](#battery-balance) · [Everything in one view](#everything-in-one-view-new--classic) · [Phone](#on-the-phone) · [Battery control](#battery-control-fronius)
- **Part 3:** [After every update](#after-every-update) · [Updates](#updates-cards-arrive-by-themselves-blueprints-and-helpers-do-not) ·
  [HA Container or Core](#ha-container-or-core-without-add-ons) · [Remove everything](#remove-everything) ·
  [Troubleshooting](#troubleshooting)

---

## What the package does

![Battery cells card](bilder/en/01-overview.png)

- **See every cell:** all cells of all modules and towers (HVS and HVM, 1–3 towers) as bars. The colour shows the
  deviation from the median: green normal, yellow ≥ 60 mV lower, red ≥ 120 mV lower. A cell that is getting weaker
  stands out early – most clearly when the battery is empty.
- **Key figures:** SOC, power, voltage, spread, lowest/highest cell, temperature, health, energy in/out, efficiency;
  plus module voltage and SOC per module. **In/out** shows the day in large type: today, or the day picked in the day
  bar (from the statistics of Home Assistant). Below it in small type is "total": the sum from the battery meters of the
  energy settings over the whole statistics (since when is in the explanation); the efficiency comes from it too. If **several
  batteries** are set up there, both tiles cover all of them together; from battery cells 0.57.0 "2 batteries combined" is
  shown below. For this battery only: edit the card → "More settings" → "Energy meters of this battery" and select its two
  energy meters there (charged and discharged). This then also applies to "Cycles" and the forced charges. The battery
  balance adds up all batteries as well; there you enter the meters as `battery:` in YAML. The BMU
  measures too little current at low load, its counters are in "Battery info" (as before with `totals: bmu`). Without a
  battery in the energy settings the card uses the battery meters from the companion integration's options from 0.49.0
  (the same as for the capacity); without those too, everything comes from the BMU counters – "total" is then the sum
  over the battery's whole lifetime ("12,345" is 12 345 kWh). If there are no statistics for the meters, only the sum is shown, followed
  by "total". With `energy_period: cycle` (from battery cells 0.46.0; in the form under "More": "“in / out” counts" →
  "per cycle") the tile shows the **last finished cycle** in large instead of the day – from low point to low point, see
  [History & report](#history--report) → Cycles –, and the running one in small; when replaying a day it still shows
  the day. If the whole sum shows **more out than in**, "Efficiency" shows "–" instead of a value above 100 % (from
  battery cells 0.35.0): if a battery that was full when the statistics started explains the surplus (out − 97 % of in
  at most one full battery), it shows "not enough data yet" – that sorts itself out with more charging. Otherwise the
  statistics cannot be right ("check statistics", tile in yellow): usually a piece of the long-term statistics is
  missing or a meter was replaced. The explanation is in the ⓘ and in "Battery info" below the table, plus the meter
  reading of the sensors if they count longer than the statistics. Look under Settings → Tools → Statistics (older versions: Developer tools → Statistics).
  From battery cells 0.36.0 **every month** is checked as well: if more came out than went in during a month – by more
  than a full battery – the statistics cannot be right there, even if the sum looks plausible. The value then stays,
  the tile turns yellow and the note names these months with an estimated efficiency without them.
- **Weakest cell trend** over weeks and months, a **detail view** per module with 24 h history, **play back a day**
  like a video with a daily chart, **min/max per cell** as in the BYD-Logger, and the **BMS event log** in a window.
- **History & report:** modules at the lowest SOC over months, balancing per module, **usable capacity** between
  empty and full, firmware updates as marks – and a condition report for your installer or BYD.
- **Battery balance** ("Balance" button or a card of its own): what the battery earns in euros per month and year; its **lifetime** with cycles,
  efficiency, usable capacity, SoH and **forced recharges** from the grid; and whether it **fits the system**.
- **Alert** on your phone for a cell that is too low, a spread that is too large, or a BMS error – and an **early
  warning** when a module gets weaker or the usable capacity drops.
- Optional for **Fronius GEN24**: charge from the grid with target and end time, **charge & hold** (e.g. before an
  announced grid shutdown), a **charge brake** to protect the cells, and a **calibration aid** for the BMS SOC
  calibration.
- Three **PV cards**: statistics, MPPT heatmap, solar outlook.
- **Data import:** bring in old values from the BYD-Logger and from Fronius Solar.web (step 7).
- All cards in 12 languages (Neo 3 and the data import from 1.75.0, before that in German and English).

| HVM with 3 towers | Battery control with charge & hold, charge brake and calibration aid |
|---|---|
| ![HVM 3 towers](bilder/en/09-hvm-3-towers.png) | ![Battery control](bilder/en/07-battery-control.png) |

---

# Part 1 – Setup

Only steps 1–4 are required. Everything after that is a building block you can add.

**In three stages** – you can stop after each one, everything up to there works on its own:

| Stage | What you get | Steps |
|---|---|---|
| **1 · Display** | battery cells card with every cell, detail view, battery info and battery balance | 1–4 |
| **2 · More data** | trend, alert on your phone, playing back older days, BMS log, history & report | 5–8 |
| **3 · Control** | battery control for Fronius GEN24 Plus (charging from the grid, charge & hold, protective automations) | 9 |

> **↗ One-click links:** a link with ↗ jumps straight to the right place in your own Home Assistant (via
> [my.home-assistant.io](https://my.home-assistant.io); the first time, the page asks once for the address of your
> Home Assistant). The manual path is always next to it. Links to the Marketplace work from Home Assistant 2026.11.

## 1. Requirements

- [ ] Home Assistant **2024.10 or newer** (HA OS, Supervised, Container or Core – for Container and Core see
      [HA Container or Core](#ha-container-or-core-without-add-ons))
- [ ] **Marketplace** (Settings → Marketplace, built in since Home Assistant 2026.11) – on older versions **HACS**
- [ ] BYD Battery-Box Premium **HVS or HVM**, the BMU is reachable on your network (the address BYD Be Connect
      uses; port 8080)
- [ ] optional: Fronius **GEN24 Plus** with the community integration **fronius_modbus** (for battery control; tested with 1.4.2, no beta needed; in the Marketplace as "Fronius Modbus")
- [ ] optional: the HA **Energy dashboard** is set up (for the PV cards)

## 2. Set up the byd_hvs integration

The cards read the values of the community integration **byd_hvs** ("BYD HVS/HVM/LVS Battery").

> **Marketplace or HACS?** Since Home Assistant 2026.11, HACS is built in and called **Marketplace**. This guide uses the
> new name. On older versions open HACS instead, choose "Download" instead of "Install" and restart Home Assistant after
> installing an integration. If you already use HACS, the update to 2026.11 moves everything by itself.

1. Settings → Marketplace → search "BYD" → open the entry by **bbr111** (`bbr111/byd_hvs`) → **Install**
   ([↗ open in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=bbr111&repository=byd_hvs)).
2. The setup usually opens right away. If not: Settings → Devices & services → **Add integration** → "BYD"
   ([↗ start the setup](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs)). Enter the address of the BMU.
3. In the integration's **options** (gear icon; [↗ open byd_hvs](https://my.home-assistant.io/redirect/integration/?domain=byd_hvs)):
   - Turn on **Aggregate cell data per module** (`aggregate_modules`). Without it there are no sensors
     `sensor.byd_tower_1_module_1` … with the cell voltages – the card stays empty.
   - **Scan Interval** (polling interval) 30–60 s (default 600 s; the integration refuses less than 10 s). Only "Module lag" (experimental,
     step 6) learns faster with "⏱ Polling" in the card set to **20 s** later on.
   - The card does not need the single-cell sensors (one entity per cell). To spare the recorder, turn them off or
     disable them.
4. Enable the sensor **"Tower 1 Balancing Status"** (one per tower): Settings → Devices & services → BYD → Entities →
   click the sensor → ⚙ → **Enabled**. It is disabled by default; without it the card shows "Balancing unknown".
   - **Sensor not in the list?** The general list ("Entities" tab) hides disabled ones. Click "… entities" at the BYD
     integration instead, all of them are listed there. Or untick "Enabled" in the list under **Filters → Status**.

> **Important:** The BMU usually accepts only **one** connection. If BYD Be Connect or a logger on a PC runs at the
> same time, they get in each other's way and values drop out now and then. Close Be Connect after use.

## 3. Install the cards

A single file loads all cards of the package.

1. Settings → Marketplace → search for **"BYD HVS/HVM Logger"** (type Dashboard)
   ([↗ open in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger)).
2. Open **"HA BYD HVS/HVM Logger – Karten"** ("Karten" = cards) → **Install**. (Up to package 1.29.0 the entry had no
   "– Karten"; the Marketplace shows the new name once it has re-read the package.)
3. Reload the browser (Companion app: Settings → Companion app → Troubleshooting → *Reset frontend cache*).

The Marketplace adds the resource itself. You only need to look if the card then reports "custom element doesn't
exist" – see [Troubleshooting](#troubleshooting).

**Companion integration (recommended):** a small integration in its own repository provides the polling interval in
the card, the daily archive (step 7) and the BMS log window (step 8).

4. Settings → Marketplace → search for **"BYD HVS/HVM Logger"** → open the entry **"BYD HVS/HVM Logger –
   Begleit-Integration"** (type Integration; "Begleit-Integration" means companion integration) → **Install**
   ([↗ open in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger-integration)). It has been in the catalogue since
   14 Dec 2026; HACS before 2026.11 finds it the same way. If the search does not find it (the Marketplace re-reads the
   catalogue only every few hours): Marketplace → **Add from link** → `https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration` → **Add** → open it
   in the list → **Install** (asks you to connect a GitHub account once; HACS: ⋮ → **Custom repositories** → same
   address, type **Integration**). With the Marketplace a first install needs no
   restart. With HACS (before 2026.11) **restart Home Assistant** afterwards, and also if the integration is not offered in
   the next step.
5. After installing, the Marketplace offers to set the integration up right away. Or by hand: Settings → Devices & services → **Add integration**
   → "BYD HVS/HVM Logger" ([↗ start the setup](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs_logger)). Then choose a polling interval (e.g. 30 s; 0 = off, the
   byd_hvs interval applies).
   **In the last window ("Name and assign") do not choose an area and leave the device name as it is**, just press
   "Skip and finish". Otherwise Home Assistant renames the sensors: `sensor.byd_hvs_hvm_logger_…` becomes for example
   `sensor.basement_byd_hvs_hvm_logger_…`. The cards still find them, but discharge brake, balancing hold, weekly report and
   early warning suggest the original names. You can set the area on the device afterwards; if Home Assistant then asks whether
   to recreate entity IDs, decline. The same applies when moving to 2.0 ("BYD HVS/HVM Manager"). Already happened? See
   [Troubleshooting](#troubleshooting).

It triggers byd_hvs at the chosen interval without changing its settings, and serves the archive and the BMS log only to
logged-in users.

The Marketplace installs only the **cards**. The key-figure sensors, the daily archive and the BMS log come with the
companion integration. Helpers and the two basic automations of the battery control are created by the card (from
package 1.33.0, step 9). The other blueprints come in with the **↗ import** links; copying by hand is only needed
without the companion integration (sensors, scripts). What an update brings along by itself and what it does not:
[Updates](#updates-cards-arrive-by-themselves-blueprints-and-helpers-do-not).

## 4. Add the card to a dashboard

Dashboard → ✏ Edit → **Add card** → at the very bottom **Manual** → paste:

```yaml
type: custom:akku-zellen-card
```

That's all: the card detects towers, modules, cells and balancing itself. Later you typically add watched cells and
the trend (step 5):

```yaml
type: custom:akku-zellen-card
title: Battery
watch: [15, "T2.M3.7"]        # cell 15 of tower 1, cell 7 in module 3 of tower 2
trend:
  entity: sensor.akku_schwachste_zelle_abweichung
  days: 90
```

**Without YAML (from 1.43.0, Home Assistant 2024.11 or newer):** click the card → **Edit** shows a form with title,
watched cells, trend, thresholds and start values. Only what you change is written. Special cases such as a fixed scale
as a list stay YAML. Where this guide shows YAML to add (`control:`, `trend:`, `tabs` …), click **Show code editor** at
the bottom left of the "Edit card" window.

Tip: the card needs room. In a *Sections* view set it to full width (card → Layout → width), or use a dedicated view
of type *Panel*.

**Rather have everything in one view, without YAML?** From 1.31.0 there is the **"BYD battery"** dashboard to pick:
Settings → Dashboards → Add dashboard – see [Everything in one view](#everything-in-one-view-new--classic).

The **battery balance** (see [Battery balance](#battery-balance)) needs no card of its own: it opens via the
**"Balance"** button at the top right of the battery cells card once the package is loaded, and only needs the battery
in the HA energy settings. If you prefer it as a card on the dashboard:

```yaml
type: custom:akku-bilanz-card
```

## 5. Key-figure sensors

Four sensors across all cells: spread, deviation of the weakest cell (for the **trend**), lowest and highest cell
voltage (for the alert and the charge brake).

**With the companion integration from 0.9.0 there is nothing to do here.** It creates the four sensors itself
(`sensor.akku_zellen_spreizung`, `sensor.akku_schwachste_zelle_abweichung`, `sensor.akku_tiefste_zellspannung`,
`sensor.akku_hochste_zellspannung`) – no file, no restart. The entity IDs stay German on purpose: cards and blueprints
expect exactly these. Continue with step 6.

**Without the companion integration** (or with an older one) there are two ways:

- **As a package:** copy `helfer/byd_akku_zellen.yaml` to `/config/packages/`. Once, in `configuration.yaml`:
  ```yaml
  homeassistant:
    packages: !include_dir_named packages
  ```
  Then Developer tools → YAML → *Check configuration* → restart Home Assistant.
- **Or in the UI:** create four template helpers as described in `helfer/UI-Helfer.md` (Settings → Devices & services
  → Helpers → Create helper → Template → Sensor; [↗ open helpers](https://my.home-assistant.io/redirect/helpers/)).

**You already have the sensors** (package or template helpers) and update the integration to 0.9.0? Then everything
stays as it is: it creates nothing twice and never touches your sensors. Switching is optional – see the
[integration's README](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration#english) ("Key-figure sensors"). Do not add both from scratch: once the integration has
created the sensors, the ones from the package would get a `_2` suffix.

The trend fills up day by day from now on. To see months right away: step 7.

## 6. Alert on your phone

1. Settings → Automations & scenes → **Blueprints** → *Import blueprint* →
   `https://github.com/jdeixi/ha-byd-hvs-hvm-logger/blob/main/blueprints/automation/byd_akku_zellwarnung_en.yaml` ([↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_zellwarnung_en.yaml))
2. Create an automation from it. Defaults: cell < 2.80 V (1 min), spread > 350 mV (10 min), BMS error.
3. For a push message add e.g. `notify.mobile_app_<phone>` with `{{ title }}` and `{{ message }}` under "Actions"
   (example in the README, section 5). Without an action the message appears in the HA sidebar.

**Early warning** (needs the companion integration 0.3.0 or later and the daily archive, step 7): import the blueprint
`https://github.com/jdeixi/ha-byd-hvs-hvm-logger/blob/main/blueprints/automation/byd_akku_fruehwarnung_en.yaml` ([↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_fruehwarnung_en.yaml)) and create
an automation from it. It checks once a day (default 09:00) and notifies at most every 7 days:

- **Weakest module** (sensor of the integration): lowest cell of the module vs the tower median at the lowest SOC,
  median of the last 7 days on which the SOC fell to 10 %. Notifies below −150 mV (healthy modules: −5 to −20 mV) or
  when it gets worse by more than 40 mV within 30 days.
- **SOC jump at empty** from 10 percentage points on average over the last five times (from the BMS log, step 8).
- **Usable capacity** below 70 % of the nominal capacity.

Only values from the last 45 days (adjustable) are reported. Every threshold can be changed or turned off with 0. The default sensors match HA in English; in other languages pick
the three sensors of the "BYD HVS/HVM Logger" integration.

**Experimental – balancing per module** (companion integration 1.2.0 or later, package 1.51.0 or later): the sensor
"Balancing caught up (experimental)" is disabled by default. To try it: Settings → Devices & services → BYD HVS/HVM
Logger → Entities → click the sensor → ⚙ → **Enable**. After about 30 seconds the Akku-Zellen card shows
a line "Balancing" with the mark "exp." and the value for 30 days (e.g. "30 d +1.8 Ah") in every module box:
calculated from the balancing minutes in the daily archive, not a measurement (README, Akku-Zellen). To turn it off again: ⚙ → switch off "Enabled" → Update.

**Experimental – lag per module** (companion integration 1.3.0 or later, package 1.52.0 or later): the sensor "Module
lag (experimental)" is disabled by default as well and is enabled the same way. From then on the integration learns
the resistance of every cell from current steps (hourly, from the recorder) and measures on the next charge through
about 60 % at no more than 6 A. The charge has to begin well below that, preferably below 50 %, and go
far enough for the emptiest module to pass as well, so well above 60 %. The module box shows a line "Lag" with the mark "exp.": first "learning 47/100", then
"waiting", after a measurement e.g. "1.0 Ah ±0.5" (less charge than the median of the modules) or "on par". Right
after enabling it shows "pending" for about 3 minutes and "computing …" during the first run (package 1.52.1 or
later, "computing" with companion integration 1.3.1); the tooltip explains "error" or "no data". On a phone: tap the
module, then the ⓘ of the "Lag" tile in the module window. Tested on one HVS only (README, Akku-Zellen). **It learns
fastest with "⏱ Polling" at 20 s** ([see below](#polling-for-the-module-lag)).
From companion integration 1.4.0 and package 1.60.0 it also learns the **steady loss** per module (does a module lose
more every day than the others?). In the module window the "Lag" tile first shows "steady loss: learning, measurements
span 6 of 21 days", then after 21 days and 5 measurements at the earliest e.g. "steady loss 35 mAh/day" or "no steady loss". If
measurements are still missing after 21 days, it counts those ("learning, 3/5 measurements", from 1.61.0); if the result
is not conclusive yet, it says "still unclear". There is nothing to set up.
What counts is the days between the first and the last measurement, not calendar days: without a new measurement the number
stays where it is. If counting starts over, e.g. after an update, only the second measurement adds days again. The ⓘ of the
tile gives the date of the last measurement (from package 1.79.5).

### Polling for the module lag

**Best set "⏱ Polling" (at the bottom of the card, admins only) to 20 s.** The integration learns from current steps between two
readings. The more often it polls, the more of them it sees:

| Values arrive | learns |
|---|---|
| every 20 s | fastest |
| every 30 s | a little slower |
| every 60 s | about half as fast |
| less often than every 80 s | **not at all** – the card shows "polled too rarely" |

**30 to 60 s only works from companion integration 1.5.0.** Up to 1.4.1 two readings could be at most 25 s apart; at 30 s the line
stayed at "learning 0/100". After the update the integration catches up on the last days from the HA database.

2 or 3 HVS towers with 5 modules each can learn now as well (not tested on a real system). Reading them takes longer, so values only arrive about every 28 or
37 s (calculated from the waiting times in byd_hvs 0.5.1; only one tower was measured). The current is shared between the towers,
so steps of 2 A or more per tower are rarer and learning takes longer.

How good the measurement is with slower polling was checked on ten months of recordings from one HVS: at 60 s, 95 % of the values
were within 0.2 Ah of those at 20 s; single ones differ more. The card shows a range of about ±0.5 Ah. This was not checked on HVM.

## 7. Older data and daily archive (optional)

- **"Play back a day" for more than 10 days:** the HA history usually keeps only 10 days. The daily archive saves the
  previous day every night to `/config/byd_hvs_logger/archiv/` and also works out balancing, energy and the capacity
  measurements for "History & report" and the early warning. The card gets the archive through the companion
  integration (step 3).
  - **With the companion integration 0.4.0 or later** it writes the archive itself – nothing else to install. Check:
    Settings → Devices & services → BYD HVS/HVM Logger → **Configure** → "Write daily archive by" = **Integration**.
    The button "Write daily archive now" catches up missing days of the last 9 days at once; the sensor "Daily archive"
    shows the newest day (should be yesterday). Only days that are still in the HA database can be caught up: with a
    short retention (`recorder: purge_keep_days`, default 10) correspondingly fewer. From 1.0.0 the integration reads
    through HA's recorder and so works with any database (SQLite, MariaDB/MySQL, PostgreSQL); before that, and with the
    script, only with the default SQLite database.
  - **As a script** (without the companion integration or with "… by: Script"): setup is described in
    `archiv/akku_archiv_paket.yaml` (script to `/config/scripts/`, package file to `/config/packages/`, restart). To
    update, just replace the files.
  - **Switching from the script:** set the option to "Integration", then remove `/config/scripts/akku_archiv.py` and
    `/config/packages/akku_archiv.yaml` and restart HA. An `akku_archiv.yaml` up to package 1.8.0 would otherwise
    write at 00:20 as well.
  - **Battery energy from the inverter (recommended, companion integration 0.5.0 or later):** the BMS can measure too
    little current at low load (measured on an HVS 12.8: ~7 % of the energy over a year). In the same options choose "Battery charged –
    energy counter" and "Battery discharged – energy counter". On Fronius these are "Storage charging lifetime
    energy" and "Storage discharging lifetime energy" of fronius_modbus (with the "SunSpec" integration,
    `…_mppt_module_2_lifetime_energy` and `…_mppt_module_3_lifetime_energy` work too). When saving, the integration checks the
    counters; then it recalculates all archive days once (seconds). "History & report" → Capacity then says "Energy
    from the inverter's battery counters" and how much lower the BMS was.
  - **Daily logs in the BYD-Logger format (optional, companion integration 0.7.0 or later; HVS with 1–3 towers,
    several towers from 0.10.0 – run on a real system with 2 towers, 3 towers not yet):** the daily archive has
    one value every 2 minutes, without current, counters and individual temperatures. To keep every poll (about every
    20 s), type the full path of a folder that already exists under "Daily logs – folder" in the same options. With
    Home Assistant OS, best is a mounted network share (Settings → System → Storage → add a network storage, usage
    "Share" → `/share/<name>`). Home Assistant Container (Docker) has no such menu: mount the share on the host, pass
    the folder to the container as a volume (e.g. `/mnt/nas/akkulogs:/media/akkulogs`) and enter a subfolder as the
    container sees it (e.g. `/media/akkulogs/byd`). The nightly
    run then writes four files per day: `YYYYMMDD_BATT.log`, `…_BYD_BMS1.log` and `…_BYD_BMS1_SEC.log`, built like the
    day logs of the BYD-Logger (it loads them via "Logdatei laden" → `YYYYMMDD_BATT.log`), plus `…_BYD_BMS1_HA.log`
    with every temperature probe, SOH and state. About 6 MB per
    day. Right after saving, the last 9 days are written. The button "Write today's daily logs" writes the current day
    up to now. Files that do not come from the integration are never overwritten.
    Details are in the README, step 7.

### Import old data (BYD-Logger, Solar.web)

With the **data import** card, the trend, the statistics and the Energy dashboard also cover the time before Home Assistant.
It reads day logs of the "BYD-Logger mit Ladeleistungsbegrenzung" and Excel exports from **Fronius Solar.web Premium**.

![Data import](bilder/en/28-data-import.png)

1. **Add the card:** dashboard → add card → *Manual* → `type: custom:daten-import-card`. You can remove it after the import.
   To undo an import later, simply add it again.
2. **Get the files:**
   - BYD-Logger: the folder with files like `20260125_BYD_BMS1.log`.
   - Solar.web: export a report with **all channels** and **5-minute values** as Excel, one file per year.
3. **Choose them:** tap "BYD-Logger" or "Solar.web" at the top, then choose the folder or the files. The files stay on your
   device.
4. **Check the preview:** for each sensor you see how many hours are new. "Matches Home Assistant" means that the values agree
   in the hours found both in the file and in Home Assistant. For Solar.web you can compare the totals per year with the portal
   and change the column for each meter.
5. **Import:** the browser first downloads a backup, then the missing hours are written. Values Home Assistant recorded itself
   stay unchanged.
6. **Undo:** under "Earlier imports" on the card.

Importing needs an administrator account, a browser on a PC (not the app; on a phone and in the app the card says so at the top from 1.36.0) and Home Assistant 2026.11 or later. If you have both sources, import the BYD-Logger
first. The daily archive needs the companion integration 0.6.0 or later. Costs in euros are not filled in.

## 8. BMS event log (optional)

The BMS keeps its own event log (charge/discharge, cell balancing, SOC calibrations, clock setting, faults). Only
there can you see, for example, **whether the BMS has calibrated its SOC**.

**With the companion integration from version 0.2.0** (step 3) there is nothing else to do: it reads the log from the
battery itself (it suggests the address from byd_hvs; from 0.9.0 the address lives in its own settings), every 3 hours by default, and provides the sensor **"BMS last calibration"**. The
**"BMS log"** button appears at the top right of the battery cells card. If you used the package part (script) so far:
set "Read BMS log by" to **"Integration"** in the integration's options – the database is reused. As long as the
package part is still installed, also replace `/config/scripts/byd_bmslog.py` when updating: its sensor rewrites the
event list every hour – with an old script the jumps at the ends are missing.

**Without the companion integration** (or with "Read BMS log by: Script"):

1. Copy `bmslog/byd_bmslog.py` to `/config/scripts/byd_bmslog.py`.
2. Copy `bmslog/bmslog_paket.yaml` to `/config/packages/byd_bmslog.yaml` and replace `AKKU-ADRESSE` with the address of
   the BMU (the same as in byd_hvs).
3. Check the configuration, restart Home Assistant.

From then on HA reads up to 500 new entries every evening at 20:00 (in small batches so byd_hvs can keep polling), the
sensor `sensor.akku_letzte_kalibrierung_bms` shows the last calibration, and – with the companion integration (step 3) –
the **"BMS log"** button appears at the top right of the battery cells card. The event list lives in
`/config/byd_hvs_logger/bmslog/` and reaches the card only for logged-in users.

## 9. Fronius GEN24 (optional)

Only for **Symo/Primo GEN24 Plus** (Verto Plus: supported by fronius_modbus, untested with this package) with the
community integration **Fronius Modbus** (`fronius_modbus`; not the built-in "Fronius", which is not enough for this –
check under Settings → Devices & services) and Modbus TCP on the inverter
enabled, control allowed. Details
in the [Fronius guide](../fronius-gen24/README.en.md). Still using the old "Fronius Modbus" by redpomodoro? Do not delete it;
[switch over](../fronius-gen24/README.en.md#switching-from-redpomodoro) instead.

1. **Helpers:** from battery control card 0.28.0 the card creates them: put the card on the dashboard first (point 4),
   then, as an admin, **"Helpers of the package missing" → Show → Create** – no file and no restart
   ([Creating helpers in the card](#creating-helpers-in-the-card)). Or as before: copy
   `fronius-gen24/akku_steuerung_helfer_en.yaml` to `/config/packages/` → check → restart. Stay with **one** way.
2. **Import the blueprints** (as in step 6, or directly with **↗ import**), as needed. The two basics – **battery
   control** and **charge & hold** – can be created by the card from battery control card 0.30.0, automation included:
   card on the dashboard (item 4), create the helpers (item 1), then as an admin
   **"Setup: the automation is missing for …" → Show** ([Setup in the card](#setup-in-the-card)). For these two, this
   item and the next one are then not needed – from battery control card 0.41.0 (package 1.53.0) also for the
   **charge limit**. If you already copied the
   files by hand, stay with that – otherwise you get the blueprint twice (see
   [Updates](#updates-cards-arrive-by-themselves-blueprints-and-helpers-do-not)):
   - `fronius_akku_steuerung_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_steuerung_en.yaml) – charge from the grid with power, target and end time (**the basis for the rest**)
   - `fronius_akku_laden_halten_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_laden_halten_en.yaml) – charge & hold
   - `fronius_akku_lade_bremse_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lade_bremse_en.yaml) – charge brake (needs the "highest cell voltage" sensor from step 5)
   - `fronius_akku_lade_grenze_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lade_grenze_en.yaml) – charge limit, from 1.53.0:
     highest charging power of the battery when charging from PV (enter storage control mode and PV charge limit as for the
     charge brake; it is "Off" after creation; from package 1.53.0 the card creates it too)
   - `fronius_akku_kalibrierhilfe_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_kalibrierhilfe_en.yaml) – calibration aid
   - `fronius_akku_ladesperre_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_ladesperre_en.yaml) – charge block for "Add a module" (needs charge & hold)
   - `fronius_akku_vollladen_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_vollladen_en.yaml) – full-charge guard (enter the power helper of the battery control)
   - `fronius_akku_entlade_bremse_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_entlade_bremse_en.yaml) – discharge brake (enter the backup reserve as for charge & hold)
   - `fronius_akku_netzladen_sanft_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzladen_sanft_en.yaml) – gentle grid charging (enter storage control mode, grid charge power and the
     power helper as for the battery control)
   - `akku_reserve_nachfuehren_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_reserve_nachfuehren_en.yaml) – follow-down reserve (enter the backup reserve and the inverter's own state of charge as for charge & hold; then set the
     start value in the card – right after creating the helper it is 5 %)
   - `fronius_akku_zeitplan_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_zeitplan_en.yaml) – schedule: charge & hold at fixed times (needs charge & hold; enter the backup reserve as
     there, then set the times in the card)
   - `fronius_akku_lastspitzen_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lastspitzen_en.yaml) – peak loads: shows the highest quarter-hour of the month and limits grid charging (enter the
     grid import meter, the grid power and the power helper of the battery control)
   - `fronius_akku_netzziel_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzziel_en.yaml) – cap peaks and feed-in (needs fronius_modbus with web access)
   - `fronius_akku_spitzen_modbus_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_spitzen_modbus_en.yaml) – experimental: cap peaks without web access (enter the grid power, the storage control
     mode and the discharge limit; read the [description](../fronius-gen24/README.en.md) under "Peak loads" first)
   - `fronius_akku_winter_schonung_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_winter_schonung_en.yaml) – winter care: if the battery is almost empty and the lowest cell stays below the threshold for
     many hours, it starts charge & hold (needs charge & hold; enter the backup reserve as there; "Off" after creating it)
   - `fronius_akku_ausgleich_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_ausgleich_en.yaml) – balancing hold: takes a tower with a lagging
     module once via charge & hold into a window in which the BMS balances (needs charge & hold; enter the backup reserve
     as there; "Off" after creating it)
   - `akku_wochenbericht_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_wochenbericht_en.yaml) – weekly report: once a week a message on what the automations did (enter the notification and,
     if you have one, a price sensor; not only for Fronius)
   - `akku_knoepfe_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_knoepfe_en.yaml) – buttons in notifications: carries out "Not tonight" (full charge) and "Stop now" (charge & hold)
     in push notifications of the app (enter the people allowed to use them)
3. Create an automation from each blueprint. Only the fronius_modbus entities are required (storage control mode, grid
   charge power …; for charge & hold the number **"Backup reserve"** and – recommended – the same
   storage control mode). The rest matches the helpers.
4. **Card** (the helper values such as `Automatik` / `Laden aus Netz` stay German – the automations check them;
   the card shows them translated): dashboard → add card → search for "Akku-Steuerung". From card 0.18.1 on the lines
   below are already filled in (the charge brake if its helper exists – from 0.28.0 also if there are no helpers at all
   yet), plus `compact: true`: the sliders then appear after "Laden aus Netz". If the helpers are missing (step 1), the
   card says so from 0.25.0 on in a yellow box at the top, names them and links to the Fronius guide (Installation);
   from 0.28.0 it offers admins right below to create them. From 1.43.0 you can also set the view, rated capacity and
   the visible parts in the form under "Edit card" (picture below the list). Otherwise *Manual* and paste:
   ```yaml
   type: custom:akku-steuerung-card
   mode_entity: input_select.akku_modus
   power_entity: input_number.akku_ladeleistung
   target_entity: input_number.akku_ziel_ladestand
   duration_entity: input_number.akku_hochstdauer
   end_entity: input_datetime.akku_steuerung_ende
   soc_entity: sensor.byd_state_of_charge
   brake: true
   modes: [Automatik, Laden aus Netz]
   ```
5. **Set the charge brake, the charge limit, gentle grid charging, the calibration aid, the discharge brake, the follow-down reserve, the schedule, peak loads and feed-in to "Observe" first** and check the logbook for a few days to see
   what they would do. Only then switch to "Active". Newer Home Assistant versions call the logbook **"Activity"** in the sidebar; from
   0.64.0 the card uses the name that applies to you.
6. **Test charge & hold before you rely on it** – the three tests are in the Fronius guide (hold without charging,
   charge and hold, power outage). It requires **backup power** configured on the inverter and fronius_modbus **with
   web access** (only then does the backup reserve number exist).

<img src="bilder/en/40-card-form.png" width="360" alt="&quot;Edit card&quot; of the battery control: view, language, rated capacity, only admins, parts">

## 10. PV cards and language

- The **PV cards** need no BYD battery, only the Energy dashboard: `type: custom:pv-statistik-card`,
  `custom:mppt-heatmap-card`, `custom:sonnen-vorschau-card` – details in [pv-karten.md](pv-karten.md) (German). If the
  Energy dashboard is still empty, the cards say so from 1.79.4 and take administrators to the energy settings with one click.
- **Prices** in statistics and heatmap: with several grid meters (e.g. peak/off-peak, EDF Tempo) or an import price
  sensor without `tarife` (e.g. Tibber, Nordpool) the import price of each hour, as in the battery balance (see
  below); otherwise the tariff of the day. A feed-in price that changes (e.g. an exchange price) also applies per hour from 1.80.0
  (from the compensation Home Assistant records, see the battery balance below). The cards convert price sensors in ct/kWh or
  EUR/MWh (feed-in from 1.79.2, import from 1.79.3). A sensor in €/kWh is still the best choice: Home Assistant itself reads ct/kWh as €/kWh, so its
  Energy dashboard shows import costs 100 times too high. The hourly prices load in the background (until then the euro values are
  hidden); in the classic cards a note below the chart says where the price comes from. Savings = what the house's
  power would have cost without the system − what the grid import costs: energy charged into the battery from the grid
  counts as grid import, not as savings (since 1.27.1 also in the day view of the new view, like the bars; since 1.29.0
  also in the heatmap's period total and day total – its cells still show each hour on its own).
- **Self-sufficiency** ("of consumption from your own power") = (consumption − grid import) ÷ consumption, never below 0 – from
  1.73.0 also in the day view of the new view. If the battery charges from the grid, it drops clearly on that day, and the day view
  names the amount ("… kWh went from the grid into the battery"). If the house uses that power only the next day, it rises there.
- **New view:** `type: custom:reiter-neo-card` shows everything in one card – see
  [Everything in one view](#everything-in-one-view-new--classic).
- **Language:** the cards follow the Home Assistant language (Profile → Language). To fix it per card use
  `language: en` (or `de`, `it`, `fr`, `es`, `pt`, `cs`, `pl`, `sl`, `hr`, `sk`, `nl`).
- **Time:** from 1.74.0 the battery cells and battery control cards show times with 12 or 24 hours, as set in your profile
  under “Time format”. Typing a time always uses 24 hours.

---

# Part 2 – Everyday use

## Reading the card

![Overview](bilder/en/01-overview.png)

- **Bar** = voltage of one cell. **Colour** = distance from the median of all cells: green normal, yellow ≥ 60 mV
  lower, red ≥ 120 mV lower, blue ≥ 60 mV higher. The dashed line is the median.
- **Cell names:** `M1.15` = module 1, cell 15; with several towers `T2.M1.15`.
- **Tower header** (with several towers): the tower's state of charge from the BMS, the **voltage at the link** (tower
  output to the inverter, from 1.40.0), average and spread. If a tower has almost no voltage at the link (below 50 V)
  while another tower has, it says **"disconnected"** in yellow: the tower has decoupled from the bus (for example
  because it is full) and is not charging or discharging right now. With a single tower this never shows – there the
  link also reads 0 V at rest with an empty battery. byd_hvs does not report whether a tower may charge, so the card
  does not show that.
- **Module header:** average and distance from the median, below it the **module voltage** (sum of the cells) and the
  **SOC from the BMS**. An "≈ %" after it is an estimated module SOC – only at rest and only below 10 % or above 95 %,
  because in between the resting voltage of LFP is too flat.
- **Balancing:** cells the BMS is currently balancing get a dot or a stripe (switch "Dots/Bars" at the bottom).
- **Watched:** the cells from `watch` with voltage and distance from the median.
- **Trend:** daily minimum of the weakest cell (mV below the median). Yellow and red dots = days above the alert
  thresholds. Tap a dot to open that day for playback.
- **Tip:** weak cells show mainly when the battery is **empty** (below ~10 %). When it is full, all cells look almost
  the same.

## Module detail view

Tap a module to open the detail view:

![Detail view](bilder/en/02-detail-view.png)

- the module's key figures at the top, below them large cell bars with a voltage axis. "Estimated SOC" only shows a
  value at rest; otherwise it shows the reason, shortened (full text on hover or tap).
- **History 24 h:** band of all cells (grey), watched or weakest cell (red), median, SOC (area)
- **Day bar** above the history (from battery cells 0.24.0): "Last 24 h" (live), today, yesterday, the days before and
  📅 (calendar of all days in the archive) – like "Play back a day", right in the window. A day shows history, bars and
  key figures of that day, ‹ › flips, ▶ plays it back. "Last 24 h" or "Live" returns. It is the same playback as in the
  card: after closing, the card keeps showing the chosen day.
- **Slider** or tap into the history = choose a moment; bars, grid and key figures follow. "Now" jumps back.
- **Tap a cell** to highlight it in the history and see its lowest and highest value.
- ‹ › or the arrow keys switch modules. On a phone the view fills the screen; ✕ closes it.

## Play back a day

![Play back a day](bilder/en/03-play-back-day.png)

1. At the top, **"▶ Play back a day"** or pick a day (Today, Yesterday, weekdays, 📅 calendar).
2. ▶ plays the day (speed 30 s, 1 min or 3 min per day), ‹ › step, the slider jumps.
3. Below the slider, the **daily chart** shows the whole day (0–24 h) as in the BYD-Logger: **power** as red bars
   (left axis in W, − = charging), **SOC** as a green line (right axis, 0–100 %), and **turquoise bars** along the
   bottom while cells are being balanced. The vertical line is the moment shown – tap or drag in the chart to jump
   there. A **red background** marks a recharge up to the reserve – the inverter recharged the almost empty battery
   from the grid (forced recharge). With several towers, a **dashed line** per tower is added (the tower's state of
   charge, from 1.40.0); the tower header and modules then also show the tower's state of charge and link voltage at the
   chosen moment. Days in the HA history (about 10 days) always have this; older days from the daily archive have the
   per-tower values from companion integration 1.1.0 or package 1.41.0 (archive script and data import) – for days
   written or imported after the update. Days already in the archive stay as they are. For days from BYD-Logger files
   the solid state-of-charge line is the whole battery from package 1.43.1 (mean of the towers by module count);
   before, it was tower 1; from 1.43.2 the lowest and highest temperature are those of all towers too (the battery
   voltage stays tower 1's). To recalculate old days, "Undo" the import on the data import card and import again.
4. Card, key figures, trend marker and detail view show the chosen moment. **Live** ends the playback.

Without the daily archive (step 7) this reaches back as far as the HA history (usually 10 days). In the calendar, days
with data are coloured by the largest spread of the day.

## Scale and min/max per cell

The **"⇕ Scale"** button at the bottom opens the bar settings:

![Scale and min/max](bilder/en/04-min-max-scale.png)

- **Scale:** *Auto* shows the smallest differences (moves with the values), *Day* stays fixed during playback,
  *3.00–3.50 V* and *2.70–3.75 V* show where the battery stands in absolute terms, *Custom* with a dual slider. With a
  fixed scale, the top and bottom of the bars show the scale limits in volts (e.g. "3.50 V" / "3.00 V") – these are
  not cell values.
- **Min/max per cell** as in the BYD-Logger: *Today*, *24 h* or *Since reset*. Each bar is then **red up to the lowest
  value, yellow up to the current value, green up to the highest value** in the period. During playback the whole day
  counts.
- **Switch lowest / now / highest separately** (from battery cells 0.50.0): the three fields at the bottom (in the card
  and in the module window) are buttons – tapping hides or shows the value, one always stays on. This lets you look
  more closely:
  - **one value alone** – the bar shows exactly that value (in the module window also the number above it); *now* alone
    is the normal view with the colours for the deviation, lowest and highest are then only in the tooltip;
  - **lowest + highest** – the range: the bar floats from the lowest to the highest value (red or green edge), a yellow
    line shows the current value;
  - **lowest + now** or **now + highest** – stacked as with all three, just without the missing part;
  - **scale "Auto"** then only covers the values that are on – with only the lowest value, differences of a few mV
    between the cells become visible. If the median is outside, its line is left out. Fixed scales stay fixed.
  - During playback, lowest and highest apply to the whole day – with only lowest or only highest, the bars therefore
    stand still while dragging.
- **Each device** remembers everything for itself (scale, period and which of the three values are on). As a default for
  everyone: `minmax: today` or `scale: …` in the card configuration.

Min/max also applies in the detail view:

![Min/max in the detail view](bilder/en/05-detail-min-max.png)

## Battery info

![Battery info](bilder/en/11-battery-info.png)

The **"Battery info"** button at the top right shows all battery values in a table like the BMS view of the
BYD-Logger – serial number, type, SOC, SOH, internal/link voltage, current, power, Umin/Umax with cell, Uav/Udiff,
temperatures, energy charged/discharged and efficiency (from the energy settings, below them the same values per BMU,
per tower), cells balancing, firmware, parameter table (PT) and status. With several towers there is
one column per tower plus "Total". Below it the **modules** (up to 8 per tower; with several towers via tabs
BMS 1 | 2 | 3) with module voltage, Umin/Umax, Uav/Udiff, temperature, balancing and estimated SOC – the weakest module
is highlighted. **"Copy as text"** puts the table on the clipboard, e.g. for a forum post. At the very bottom it says
which version the browser is running – "Battery cells 0.36.0 · Package 1.49.0" (the package only when it is loaded
through its single package resource); the same line ends the copied text.

### Show newer firmware from BYD

From package 1.79.5 the row "Firmware BMU / BMS" also says whether BYD offers a newer one, e.g. "newer at BYD: BMU 3.27".
From package 1.80.5 it also says "up to date according to BYD: BMU · BMS" if you have the newest one.
The information comes from byd_hvs (0.5.0 or later), where it is **off** by default. To enable it:

1. Open **Settings → Devices & services → BYD HVS Battery** and select the device.
2. Show the disabled entities as well: click "+… disabled entities" at the bottom of the list. "BMU Firmware" and
   "BMS Firmware" exist twice: pick the two whose entity ID starts with `update.` and **enable** both.

From then on byd_hvs asks BYD once a day over the internet which firmware exists.

**If the row shows nothing about it,** there is one of these reasons:

- The two entities are disabled. If only one is enabled, only that one is mentioned.
- BYD has never answered or not for a week, or byd_hvs cannot read the installed version.
- You skipped the newer version in Home Assistant.
- The package is older than 1.80.5: then nothing is shown even if the firmware is up to date.

**Installing** the firmware only works with the BYD app "Be Connect", not from Home Assistant. Newer is not always better:
BYD does not publish what changes. It is best to ask your installer or a forum first.

## Package

![Package](bilder/en/41-package.png)

The **"Package"** button at the far right of the Battery cells bar (in the Neo view to the right of "Control") and at
the top right of the battery control, from package 1.55.0: everything for troubleshooting at a glance.

- **Cards:** all cards of the package and the blueprints, each with a short description, the version the browser is
  running right now and the version on the server. The tag next to the name says which button needs a card (Balance,
  Control). Status: *up to date*; *outdated – reload the page* (the browser runs an older version from its cache);
  *not added* (the card is not loaded – often intended for Data import or Tabs); *loaded more than once* (the package
  is added twice, e.g. the loader file and an old single resource – then the version loaded first runs, even if it is
  older; delete the extra entry under Settings → Dashboards → ⋮ → Resources). Cards from before package 1.55.0 report
  no version ("running, reports no version").
- **With 2.0 and the 1.x card package still installed** (from package 1.65.0): 2.0 brings all cards itself; the 1.x
  card package loads them a second time. Then a grey note at the top says "The 1.x card package … is still installed"
  and how to remove it (Marketplace → "HA BYD HVS/HVM Logger – Karten" → Uninstall, or if added by hand: delete the
  resource `ha-byd-hvs-hvm-logger.js`); the cards show grey as *loaded twice* and do not count as an item on the button.
  A card that is also added on its own stays orange. Only Battery cells 0.52.0 or newer shows the note – if the older
  version from the 1.x package runs first, it says "loaded more than once" in orange as before.
- **With 2.0 and cards added one by one** (from package 1.79.1): if 1.x cards are still listed individually under Resources, for example
  `/local/akku-zellen/akku-zellen-card.js`, they also show grey as *loaded twice*, and the note at the top names the files whose lines you
  can delete there. A card stays orange if an older individual version runs first and hides the one from 2.0, or if it is loaded more than
  twice.
- The **version on the server** comes from the package's loader file; if the cards are added one by one, the window
  reads the beginning of each file. Whether the **blueprints** in Home Assistant are up to date is only visible to an
  admin (like "Update blueprints" in the battery control). With 2.0 (BYD HVS/HVM Manager, from battery cells card 0.58.1) it says
  whether automations made from these blueprints are still on. "Still needed" means: keep the blueprints in Home Assistant.
  What 2.0 already controls itself is shown in the battery control.
- **Integrations:** byd_hvs (required) and the companion integration with their version and whether they are set up;
  "… available" only shows when the Marketplace shows an update. With 2.0 (from package 1.66.0) the 1.x companion
  integration shows grey as *replaced by 2.0 – keep it disabled, do not delete it* (for the way back to 1.x); if it still
  runs with entities next to 2.0, it is orange: *disable it*. If it is not installed, the row is left out.
- **Environment:** Home Assistant version, language, browser or app, admin, how the cards are loaded, battery type with
  towers and modules.
- **Sensors from byd_hvs** (from package 1.56.0): which sensors the card uses for SOC, power, voltage, temperature,
  health, counters, firmware etc. – *found*, *found under another ID* (the ID is shown shortened next to it), *own
  setting (entities:)*, *disabled*, *exists, no value* or *not found*. If a value of the tiles at the top is missing,
  the line turns orange; *disabled* stays grey (may be intended). If everything is found, it only shows "✓ all 16
  found", which you can expand. See [Troubleshooting](#troubleshooting).
- **"Copy for troubleshooting"** puts everything on the clipboard as text – without serial number, addresses, names and
  entity IDs, fine for a forum, a private message or a GitHub issue. Next to it **"Reload page"**.
- An **orange dot** on the button only shows when something doesn't match. What needs the network (integrations,
  blueprints, file beginnings) is only checked when the window opens – so the dot may only appear after that.
  `paket: false` hides the button.
- In the **battery control** the button sits at the top right of the header, next to the mode (in the page view
  `layout: page` at the top right next to the heading), and opens the same
  window with the same checks ("this card" is then shown at the battery control). Window and texts come from the
  Battery cells card: if it is not loaded, there is no button there. Where the control is embedded ("Control" window in
  Battery cells, Neo view), only the bar above it has the button. Switch it off: `paket: false` in the battery control
  (in the form under "More settings").

## Add or replace a module

![Add or replace a module](bilder/en/12-add-module.png)

At the bottom of the "Battery info" window: **"Add a module …"**. It shows whether the battery is at the right level
for a new module. BYD requires (Service Guideline V1.5, sections 2.7 and 3.2): only add a new
module at **25–35 %**, all modules of a tower within **5 %** of each other; new modules ship at about 30 %. Otherwise
temporary capacity loss and SOC jumps may occur. This also applies when replacing a module.

- **Target SOC:** 30 % by default. If you have the table from the BYD manual (measured voltage of the new module →
  SOC), enter the value from there. The window is target ± 5 %.
- **At the top** it says "Ready to install" or how far there is still to discharge or charge (with approximate kWh).
- **State:** rest voltages are only comparable after 10 min without charging/discharging.
- **Last full charge:** from the long-term statistics of the SOC (otherwise from the daily archive). The BMS SOC is
  most accurate after a full charge – so charge to 100 % once beforehand.
- **Modules:** voltage, average per cell and difference to the tower average. If you measure the new module with a
  multimeter, it appears as an extra row for comparison. Only a cross-check: between 10 and 95 % the rest voltage of
  LFP is very flat, and multimeters often have a tolerance of 0.5 % or more – the SOC is what counts.
- With several towers, choose the tower the module goes into. Target and measured value are remembered per device.

**Bring to target and hold** (Fronius GEN24 only, with charge & hold and the "charge block" automation from step 9;
admins only): choose "Hold until" (e.g. until the installer arrives), "Start …", confirm. If the battery is below the
target, it charges from the grid; if it is above, the house load discharges it down to the target (a few hours,
depending on consumption). Then the backup reserve holds it from below and a **charge block** from above, so PV does
not charge it up again. "Stop" or the end time restores everything (reserve, storage control mode, target SOC). If the
full charge or "Discharge" by hand is running at that moment, the target SOC is only back at the old value afterwards
(from 1.61.5).
Important: the charge block is a Modbus setting – **if Home Assistant fails, charging stays blocked** until someone
sets the storage control mode back to `auto`. An option of the Fronius integration can catch this (see
[If Home Assistant fails](../fronius-gen24/README.en.md#if-home-assistant-fails)). During a power outage the inverter only
releases discharging. Not yet tested on a real system: do the "test the charge block" steps from the Fronius guide first.

Without Fronius, use your own inverter's control or wait until the house load empties the battery. The installation is best done by the installer (a
qualified specialist) according to the BYD manual, because the voltage on the modules is life-threatening; afterwards adjust the number of modules in BYD Be Connect. The card then shows the new module. Then
charge the battery to 100 % once.
Hide it with `retrofit: false`.

### After the installation

After the first full charge, the next time the battery is almost empty (below about 10 %), check whether the new modules match
the old ones – in the module boxes and under [History & report](#history--report). If they held less charge than the old ones when they were installed, it looks like this:

- When the battery is almost empty, the cells of the new modules are **clearly lower** than those of the old ones; within each
  module they are close together. In the middle you see little of this, because the voltage of LFP is very flat there.
- The SOC display **jumps**: suddenly to 100 % at the top when charging, suddenly downwards when discharging.
- You get **less energy** out than expected: the battery is empty as soon as the module with the least charge is empty, and
  full as soon as the one with the most is full.

**What helps:** the BMS evens out the modules by itself, but with little current. A large difference takes **weeks**. If the
battery is almost empty most of the time (winter), the BMS hardly balances and it takes longer. Use the battery normally and
charge it fully on a regular basis; there is no need to charge modules separately. A comparison over several weeks shows whether it is working:
the gap of the new modules at an almost empty battery gets smaller.

**Measuring (experimental):** two [sensors of the companion integration](#6-alert-on-your-phone) help, both disabled by default:
"Module lag" estimates how much charge a module is missing; "Balancing caught up" calculates how much the BMS has evened out in
30 days. They have not been checked with a large gap or shortly after a change of modules.

- **Module added:** "Balancing caught up" only counts days with the new number of modules, "Module lag" starts learning again.
- **Module removed:** from companion integration 1.6.3, "Module lag" starts learning again by itself after about a day. Up to 1.6.2 there
  was no value for around ten days.
- **Module replaced** (same number): from companion integration 1.6.0, enter the day under Settings → Devices & services →
  BYD HVS/HVM Logger → **Configure** at "Module replaced on". Both then only count what came after it, and "Module lag" starts
  learning again. Without the date neither notices the swap: "Balancing caught up" still includes the old module for 30 days.
  "Module lag" keeps using some of its values for several months, and the steady loss may be wrong, too. Do not rely on either
  during that time.

**If it does not get better after a few weeks,** or if the battery switches off or reports errors: ask the installer or BYD.
Removing modules again and equalising them individually is work for a specialist – the voltage on the modules is life-threatening, and
all modules must be back at 25–35 %, no more than 5 % apart, when they are put together.

How fast the BMS balances and when it does so has only been observed on a single HVS and is not a statement by BYD. It may be
different on other systems, especially HVM.

## History & report

![History & report](bilder/en/13-history-report.png)

At the bottom of the "Battery info" window: **"History & report …"**. Five views at the top: **Modules**, **Cells**,
**Balancing** and **Capacity** (need the daily archive, step 7) and **Cycles** (from battery cells 0.46.0, from the
Home Assistant statistics only); period 7, 14, 30, 90, 365 days or all (7 and 14 from battery cells 0.37.0; "Cycles"
without "all"), with several towers via tabs.

**Modules**

- **Chart:** for every day, the distance of each module from its tower's median at the **lowest SOC of the day** –
  either the **lowest cell** of the module or the **average** of its cells. With an empty battery weak modules and cells
  show most clearly; a healthy module stays close to 0. Tap a point to see day, value and SOC.
- **Table:** per module the first and the latest value in the period and the change (yellow from −20 mV, red from
  −50 mV).
- **After replacing a module**, the new module should catch up with the others here.

**Cells**

![Cells](bilder/en/16-history-cells.png)

For one module (by default the weakest) the distance of **every cell** from its tower's median at the lowest SOC of the
day – so you see which cells are getting weaker and since when. By default only **days on which the SOC fell to 10 %**:
the lower the SOC, the larger the distances, so only those days are comparable ("all days" switches). In colour the four
weakest cells, grey the others; the table compares the median of the first and the last 7 days per cell. With fewer
than 14 days in the period (for example with 7 or 14 days), start and end are compared over the same number of days
without overlap – the column headers and a note give the number of days; with a single day there is no comparison. The condition
report contains this for the weakest module of each tower. Needs the archive script 1.3.0 or later.

The condition report also has a **cell ranking** for all modules (from package 1.56.0): for each module the three cells
that most often had the lowest or the highest voltage in the module on the same days, with the number of days (e.g.
"M1.15 84×"). On a tie the day counts for each of these cells; if more cells have as many days as the third, "+2 more
with 8×" follows. If it is almost always the same cell at the bottom, it is
the weakest of the module – useful for a warranty claim; if it changes from day to day, that is unremarkable.
"Highest" applies at the lowest SOC, not when fully charged.

![Cell ranking](bilder/en/42-cell-ranking.png)

**Balancing**

![Balancing](bilder/en/14-history-balancing.png)

When balancing, the BMS discharges individual cells through resistors – the ones that are higher than the rest. The
chart shows per module how many **minutes per day** its cells were balanced on average (rolling over 7 days – also
beyond the start of the period, from 0.37.0); the table
shows the average, on how many days there was any balancing and how many cells. **A module that is hardly balanced
while the others are balanced a lot is lower than the rest** – the card then points this out. Whether balancing
changes after a firmware update can be read from the marks.

**Capacity**

![Capacity](bilder/en/15-history-capacity.png)

- **Measured:** the energy that really went into or came out of the battery between **empty** and **full**. Empty means:
  the lowest cell reaches ≈ 2.85 V – that is where the BMS sets its state of charge to 1 %. Full means: the highest cell
  reaches ≈ 3.65 V – there it sets it to 100 %. Precisely, the archive counts as empty: lowest cell ≤ 2.865 V below
  30 % or state of charge ≤ 2 %; as full: highest cell ≥ 3.64 V (from 70 %) or state of charge ≥ 99.5 %.
  Blue = charged empty → full, orange = discharged full → empty. A
  measurement is made when "empty" is followed by "full" (or the other way round), all archive days in between are
  complete and hardly any energy flowed in the opposite direction. In summer the battery is rarely empty – then there
  are few measurements.
- **Approximate measurements with "≈"** (from battery cells 0.58.0, with companion integration 1.6.2 or archive script 1.9.0): if for
  example the discharge brake ends discharging, the battery only gets **almost empty**. If the lowest cell came down to ≤ 3.05 V below
  30 %, this counts as an approximate measurement: "almost empty" and "≈" in the table, a hollow dot in the chart. The last bit down to
  fully empty is missing, so the value is usually a little too low. If there is an exact measurement for the same "full", only that one
  counts. The sensor "Usable capacity" and the early warning still use exact measurements only. The nightly run adds older days.
- **No new row?** If the last exact measurement is more than 7 days old, the card says below the table when the battery was last fully
  empty and last full, and what the reason is (from battery cells 0.58.0).
- **Table of measurements** (from battery cells 0.49.0): **kWh net** = measured energy without the opposite direction,
  **kWh gross** = everything from the start of charging or discharging (net + opposite direction) – this matches "in"
  or "out" of the meters over the same time. **SOC shown (before correction)** is the state of charge the BMS showed when
  empty or full was detected – e.g. "7 → 100 %" does not mean "charged from 7 %". If the BMS log knows the jump at that
  end, "corrected 1 → 100 %" appears below: the BMS set that value right after, and it started from there.
- **Same meters as the tile:** the capacity uses the battery meters from the companion integration's options (otherwise
  the BMS), the "in / out" tile the battery meters of the energy settings. Without a battery in the energy settings the
  tile uses the companion integration's meters from 0.49.0 (before: the BMU). If both still use different meters, the
  summary says so.
- **No measurement yet?** Run the battery fully empty once – ideally with a small, steady current (≈ 0.2 C, about
  2.6 kW for 12.8 kWh) until the BMS jumps to 1 % – and then charge it to full without interruption (or the other way
  round). If the inverter stops earlier at its minimum state of charge or at the backup reserve, there is no empty
  point; if you lower them for this, set them back afterwards. From battery cells 0.43.1 the card says this too. Step
  by step: [Measuring capacity](#measuring-capacity-manual-test).
- **For comparison:** the nominal capacity (battery type × number of modules; without the "Type" sensor from 1.56.0 from the cells per module) and, dashed, the energy that came out
  per 100 % of the SOC display when discharging (between 30 and 95 %, mean over 30 days) – if the display is right, it
  is close to the usable capacity. The summary also shows the health (SoH) according to the BMS.
- **Jump of the state of charge at the ends** (lower chart, from the BMS log): by how many percentage points was the
  BMS off when it detected "empty" (red) or "full" (green)? If it still shows e.g. 13 % with an empty battery and then
  sets 1 %, it assumes more energy than the weakest cell can deliver.
- **Fine calibration** (purple in the same chart, from package 1.46.0): at low current the BMS re-estimates its state
  of charge ("shown → target") and slowly moves the display towards it. Shown is "shown minus target" – plus means, as
  for "bottom": it showed more than was in the battery. Useful for systems whose battery never gets fully empty (the
  inverter stops at its minimum state of charge first): there the measurements above and the red dots stay empty, but
  fine calibrations come regularly. A hint, not a measurement of the capacity – the target is not always right;
  sometimes "empty" still follows within a day (shown when hovering the dot, as is where catching up ended).
- Above it a summary: latest measurements in kWh and percent of the nominal capacity, energy per 100 % of the SOC
  display, health according to the BMS, throughput in the period (≈ full cycles), the latest jump at the bottom and the
  latest fine calibration.

**Cycles**

![Cycles](bilder/en/43-history-cycles.png)

- **A cycle** runs from one low point of the battery to the next. In between at least one fifth of the nominal
  capacity must have been charged and taken out again (2.6 kWh at 12.8 kWh) – a cloud in the afternoon, a short charge
  from the grid or a standstill therefore do not split it. In summer a cycle usually lasts about a day, in winter often
  several. It is calculated from the hourly values of the same battery meters as "in / out" (energy settings,
  `battery:`, from 0.49.0 those of the companion integration, otherwise BMU) – the daily archive is not needed. So that a cycle at the start of the period comes out the same as
  one in the middle, the card also calculates the 14 days before.
- **Table:** per cycle start, duration, in, out, efficiency, SOC at start → end and the end; the running one at the top
  (italic). Period 7, 14, 30, 90 or 365 days; the table shows the last 60, the summary counts all.
- **Efficiency** only if the SOC at start and end is at most 3 points apart (from the statistics of the SOC sensor: at
  each boundary the lowest value of the hour before and after). The card accounts for the difference with the nominal
  capacity: what is in the battery in addition at the end counts as "out", what is missing is subtracted. Cycles with a
  long standstill have a lower efficiency – the battery needs power then too. Otherwise "–".
- **"!"** (hover or tap to see the reason): gap in the statistics (the values are too small), meter jump (an hour with
  more than a whole battery does not count) or more out than in even after accounting for the SOC (more than 2 points
  off) – then a meter is wrong.
- **Summary:** finished cycles and their average duration, average in/out per cycle, the efficiency over all cycles
  with a value (weighted by energy) and the running cycle.

**Marks** in all charts: **FW** = firmware update, **SN** = serial number changed (module replaced?), **!** = fault
reported by the BMS – from the BMS log (step 8). Small ticks at the bottom or top: empty or full according to the BMS.
**Red dots** at the bottom: forced recharges – the state of charge fell below the inverter's minimum and it recharged
from the grid (from the long-term statistics; minimum with `forced: { reserve: 5 }`, off with `forced: false`).
Your own marks, e.g. for a module replacement, in the card configuration:

```yaml
history_marks:
  - { date: 2026-12-05, text: Module 1 replaced }
```

**Condition report:** "Download report (HTML)" creates a file with current values, modules, the charts of all three
views with tables, the cell ranking per module,
the marks, the trend of the weakest cell and the BMS log summary. Open it in the browser and print
it as PDF – e.g. for your installer or a warranty claim with BYD. "Copy as text" puts the essentials on the clipboard.

In the charts of the window (Akku-Zellen 0.41.0 or later) and in the opened report (0.40.0 or later): **move the mouse
over a chart** (on a phone tap it or, from Akku-Zellen 0.41.1, slide a finger sideways across it; the box then sits
above your finger and stays after you lift it until you tap elsewhere or scroll) – a vertical line snaps to the nearest day and a box shows all values of that day: date, state of charge, the value of each module or
cell (the weakest in bold, yellow or red above the warning or alarm threshold) and the marks of that day. In the report
(Akku-Zellen 0.42.0 or later), **terms with a dotted underline** – table headings, chart captions, the trend – and **the
numbers in their rows and columns** also explain themselves the same way: hover or tap, and a box says in 1–2 sentences what is meant
(for numbers with the module or cell and the day; yellow and red cells also name their threshold). Tap again, tap
elsewhere or scroll to hide it. None of this shows when printing.

The archive script writes the figures every night – for "Balancing" and "Capacity" from version 1.2.0; it fills in
older days bit by bit from the daily files (up to 25 s per run). Hide it with `history: false`.

### Measuring capacity (manual test)

For a measurement under "Capacity" the battery has to go from full to empty and back to full once. In everyday use
that rarely happens. This is how to do it on purpose, at ≈ 0.2 C (nominal capacity in kWh × 0.2 = power in kW, about
2.6 kW for 12.8 kWh) – each direction then takes about 5 hours. Tried once on a Fronius system with two HVS towers; HVM,
three towers and other inverters are untested.

**With the button (from 1.63.0):** on the "Control" page (for admins, at the very bottom) there is "Measure capacity …".
After a confirmation it does step 2 for you: every function listed below that is on "Active" goes to "Observe" (full
charge to "Remind"), and it remembers which ones. The page then shows the steps with ticks – it recognises full, empty
and full again from the state of charge. Once the battery is full again, the open page restores the stages; if it is
closed then, the "Restore stages" button does it (also at the top in "What is happening"). Only what is still as the
test set it goes back to "Active". You still set up the rule in the inverter (step 3) and the charging yourself:
**Home Assistant writes nothing to the battery or the inverter.** Starting is blocked during backup power, while charge &
hold is running and while one of the functions is intervening. Needs the helper "Battery capacity test" ("Create
helpers"). "Reset everything" ends the test; the stages then stay switched. Without statistics of the state of charge
the page only detects the steps while it is open. `capacity_test_entity: false` hides it; with the "BYD HVS/HVM
Manager" integration (2.0) it is not there.

**Before you start**

- The test deliberately does what the discharge brake otherwise prevents: the weakest cell goes down to ≈ 2.85 V under
  load, only then does the BMS set 1 %. The BMS protects itself; the BMS log may show a warning "Cells UnderVoltage".
  **Not with a battery that has a conspicuous module** (yellow or red values, an open warranty claim) – clear it with
  your installer first.
- At the end the battery is empty, nothing is left for backup power. Not before announced outages or storms.
- What the house does not need while discharging goes to the grid.
- "Discharge" in the battery control is no use for this: it ends at the target SOC (at least 10 %), and some inverters
  do not accept discharging to the grid at all.

**Steps (Fronius GEN24)**

1. **Charge to full** – with PV or with "Charge from grid" in the battery control, target 100 %. It is full when the BMS
   shows 100 %.
2. **Pause the automations** (or the "Measure capacity" button, see above)**:** note which functions of the battery
   control are on "Active" and set them to "Observe" for
   the test. Above all the **discharge brake** (otherwise raises the backup reserve shortly before empty) and the
   **calibration aid** (otherwise limits the discharge power), likewise the follow-down reserve, winter care, the
   schedule, full charge, balancing hold, peak loads and feed-in. Charge & hold must not be running. The charge brake,
   the charge limit and gentle grid charging stay as they are: the first two only act when charging from PV, gentle
   grid charging slows down shortly before full in step 6.
3. **Add a rule in the inverter:** in the Fronius web interface under energy management → battery management
   (time-dependent battery control), a rule for the **minimum discharge power** (German interface: „Min.
   Entladeleistung“) at ≈ 0.2 C, from now for about 6 hours. "Min." forces the power, "Max." would only limit it; across
   midnight it needs two entries. Otherwise the rule is: no schedule in the inverter next to the control via Modbus
   ([Fronius guide](../fronius-gen24/README.en.md#safety)) – this rule is the exception, only for this discharge.
4. **Wait for empty:** the card shows "discharging … (0.20 C)". The battery is empty when the BMS jumps to 1 %; after that
   the inverter usually recharges briefly from the grid (red dot "forced recharge"). If it stops earlier at its minimum
   state of charge or at the backup reserve, there is no empty point. So start from full, then it is usually enough;
   lower a higher backup reserve for the test.
5. **Delete the rule** – right away, not tomorrow: it runs without Home Assistant and would otherwise discharge again
   every day.
6. **Charge to full again right away:** "Charge from grid" at ≈ 0.2 C, target 100 %, "Max. duration" long enough (e.g.
   8 h). A measurement is only made if "full" follows "empty" within 7 days, at most 15 % of the energy flows the
   other way in between and the daily archive has all days in between complete – charging right away is safest.
7. **Set back once the battery is full again:** the stages from step 2 as before (with the button the page does this),
   and a lowered backup reserve too (always by hand).
8. **Result the next day** (the archive calculates at night) under "History & report" → Capacity: orange = discharged
   full → empty, blue = charged empty → full.

## Viewing the BMS log

Only with step 8: the **"BMS log"** button at the top right of the card.

![BMS log](bilder/en/06-bms-log.png)

- **Top:** last SOC fine calibration (shown state of charge and target, the number in 30 days), last fault, offset of the battery
  clock, last read.
- **Filters:** All, Calibration, Charge/discharge, Balancing, Faults, System – the number is the count in the period.
  **Period:** 7, 14, 30, 90 days or all.
- **List** by day: time, event, plus SOC, voltage, current (− = charging), lowest–highest cell, temperatures. Tap an
  entry to see the raw bytes.
- **Reading:** with the companion integration the log is read at the chosen interval (default every 3 h, select
  "Read BMS log" of the integration). The top shows the **next read** and, for admins, **"Read now"**; new entries appear
  a few minutes later. More often than every 2 h rarely helps, because the battery starts again at the newest entries
  only after ~1.5 h of rest.
- **Months:** the switch at the top shows a table per month over the whole log instead of the list: fine
  calibrations (rough calibrations in a column of their own, if there were any), how often and how far the state of charge jumped at the bottom or top, balancing (avg. minutes per
  cell and day from the daily archive), faults, firmware updates and power-ons.

  ![BMS log per month](bilder/en/20-bms-months.png)
- "SOC calibration fine" is the BMS fine calibration. The line names the state of charge the BMS shows at that moment
  (whole number, cut off) and the target from the cell voltage, e.g. "shown 6 % · target 9 %" (up to 1.35.0
  "SOC 6 → 9 %"). The state of charge does not jump: the BMS then moves the display there step by step, so during
  discharge it falls more slowly or faster. A "SOC calibration stop" with "(remainder)" names what was still open
  afterwards. That is why you hardly see a calibration in HA – the log is the only proof.
- "SOC calibration rough" is rare. The BMS then considers the state of charge clearly too high and sets a target, e.g.
  "shown 50 % · target 21 %" (decoded from 1.29.0 on).
- **"Events additional info"** (from 1.31.0): for every "Events record" the BMS writes an extra entry in the same
  second. It says **which cell** has the highest and the lowest voltage right now and which probe is warmest and
  coldest – e.g. "Warning 1: Cells UnderVoltage · SOC 10 % · 507.1 V · highest cell no. 55 (module 2) · lowest no. 15
  (module 1)". The numbers are the card's numbers. The warning names are shown as in the log; a "?" after a name means
  that this warning's assignment has not been confirmed with a real log yet.

## Battery balance

The **"Balance"** button at the top right of the battery cells card (or a card of its own, `custom:akku-bilanz-card`),
three tabs. It works with the long-term statistics of the energy settings (battery, grid, solar) and the state of charge
– opening it takes a few seconds. Hide the button with `bilanz: false` in the battery cells card.

**Balance** – what the battery earns

![Battery balance](bilder/en/17-battery-balance.png)

- Green upwards: **grid import saved** (what the battery delivered to the house × import price). Downwards: orange the
  **lost feed-in** (PV power that went into the battery instead of the grid × feed-in tariff) and red the **charging
  from the grid** (× import price). The dot is the result.
- At the top the result of this year and since the start of the statistics, below the table per month or year.
- Prices per day from the price sensors of the energy settings (as in the PV statistics card), otherwise fixed prices
  (`price_import`, `price_export`). A fixed price set in the card comes before everything else.
- **Several grid meters or hourly prices** (e.g. peak/off-peak, EDF Tempo, Tibber, Nordpool): then the card uses the
  import price of each hour. It takes the costs Home Assistant records for each grid meter in the energy dashboard:
  cost ÷ kWh is the price that really applied in that hour, even if the price changed later. These costs only exist
  from the day the prices were entered in the energy settings. Before that, the hourly mean of the price sensor applies
  if it has long-term statistics. To switch them on for your own template sensor, open the helper and set "State class" to "Measurement" (`measurement`), with a unit
  such as EUR/kWh and no device class (in YAML: `state_class: measurement`); recording starts from then on. If there is no mean either, the card
  estimates from 1.80.6 on: it takes the usual price of the same hour on the nearest similar days that have one. Up to 1.80.5 the price
  of this very moment applied there, so if it changes during the day, old months changed their amounts with the time of day. For a meter with a fixed
  price, the price currently set still applies. Hours without any grid import take, with
  several meters, the meter that usually counts at that time and also counted on that day (e.g. that day's Tempo
  colour), otherwise the price of the same hour on the nearest similar day (Mon–Fri, Sat or Sun). The note below the table says from when the
  costs count. With a fixed price or a price sensor with `tarife` the card calculates per day as before.
- **A feed-in price that changes** (e.g. an exchange price): from 1.80.0 the card also uses it per hour, from the compensation Home Assistant
  records for each feed-in meter (compensation ÷ kWh). Where it is missing, the hourly mean of the price sensor applies, otherwise from 1.80.6 the same estimate as for import.
  In hours without any feed-in, when the battery takes everything, the price of the same hour on the nearest similar day applies if there is no
  hourly mean. The PV statistics and the heatmap do the same.
- **Order of the prices** (import and feed-in, from 1.80.0 the same in PV statistics and battery balance): first the fixed price of the card, then
  the price sensor of the card, then the energy settings. Until 1.79.x a price sensor came before the fixed price in the PV statistics; if you
  have both, the euro values there change.
- If the battery meters measure on the DC side (e.g. on a Fronius), only ~95 %
  reaches the house – `discharge_factor: 0.95` takes that into account.

**Lifetime**

![Lifetime](bilder/en/18-battery-lifetime.png)

- At the top over the whole statistics ("since …"): charged, discharged, **full cycles** (discharge ÷ nominal capacity)
  and the efficiency – from the same battery meters of the energy settings as the monthly values below and the key
  figures of the battery cells card. The BMU values follow as a note: it measures too little current at low load (on an
  HVS 12.8 kWh 81.7 % instead of about 92 % efficiency). With `totals: bmu` the BMU counters are at the top as before.
  More out than in: efficiency "–" with a note below the table, as in the battery cells card (from battery balance 0.4.0);
  from 0.5.0 the note also names single months in which more came out than went in – by more than a full battery.
- **Several batteries in the energy settings** (from battery balance 0.6.8): the card adds them up and says so. Full cycles cannot be worked out from
  the sum, because the card only knows the size of the BYD. So the full cycles at the top come from the BMU of the BYD ("–" if there is none), and
  the months show "–". Until 0.6.7 the card divided the energy of all batteries by the size of the BYD, so the number was too high.
  - For one battery only: `battery: { charge: …, discharge: … }` with its two energy meters in the card's YAML. In the window of the battery cells
    card, that card's setting "Energy meters of this battery" applies.
  - For all of them together: `capacity_kwh` with the size of all batteries.
- Per month: cycles, energy, efficiency, measured **usable capacity** (from the daily archive, out / in), health (SoH)
  and the **forced recharges** – the number above the bar. A forced recharge: the state of charge fell more than one
  point below the inverter's minimum and it charged from the grid back up to it (a GEN24 with ~415 W, 20–30 min,
  ~0.2 kWh). Minimum with `reserve: 5`.

**Right size?**

![Right size?](bilder/en/19-battery-fit.png)

- Per month the days on which the battery was **empty** (red) or **full** (green); the number above: days with both –
  on such days a larger battery would have helped.
- **Calculation with a different size:** the card replays the last year hour by hour with a battery that is absent,
  half, 1.5 times and twice the size and compares grid import and cost. If 50 % more brings clearly less than the
  second half of the current size, the battery fits. Simplified (charges only PV surplus, no power limit) – the
  differences say more than the absolute values.

## Everything in one view: New | Classic

Statistics, heatmap, solar forecast and battery in **one** card with tabs – with a new, calmer look and large numbers.
The switch at the top right (⇆ on the phone) toggles between **New** and **Classic**: "Classic" shows the same data in the existing cards.
Each device remembers its own choice, so the phone can differ from the PC.
From 1.74.0 it also offers **[Neo 3](#neo-3)**, a third view for battery and control.

![New view: statistics](bilder/en/23-new-view-statistics.png)

| Battery | Solar forecast |
|---|---|
| ![Battery](bilder/en/24-new-view-battery.png) | ![Solar forecast](bilder/en/25-new-view-forecast.png) |

| Heatmap | the same view on "Classic" |
|---|---|
| ![Heatmap](bilder/en/26-new-view-heatmap.png) | ![Classic](bilder/en/27-classic-view.png) |

**Add it:** dashboard → add card → *Manual* → one line is enough:

```yaml
type: custom:reiter-neo-card
```

It works best in a view of its own with a wide section (edit section → width). The card takes what is there: meters and
forecast from the Energy dashboard, the battery from byd_hvs. **Existing cards and dashboards stay as they are** – the
new view only appears if you add it.

**Or as a dashboard of its own – no YAML (from 1.31.0):** Settings → Dashboards → **Add dashboard** → under
"Community dashboards" pick **BYD battery** and give it a name. The dashboard shows the same view and opens on the
"Battery" tab.

![Add dashboard: BYD battery](bilder/en/35-dashboard-picker.png)

- **It sets itself up every time you open it.** It shows the trend as soon as the key-figure sensor exists (step 5),
  and the battery control plus the "Control" tab as soon as the battery control helpers exist (step 9). Unlike
  "Add card", nothing has to be added by hand later.
- **Without the helpers (from 1.36.0):** if the inverter's storage control mode already exists (Fronius Modbus, step 9)
  but the helpers do not yet, the "Control" tab is there anyway. It lists the missing helpers; admins tap **Show** and
  create them right there with **Create**. Other users only see the note.
- **It writes nothing** and changes no other dashboard. To get rid of it: Settings → Dashboards → delete.
- **Adjusting it:** in the dashboard click ✏ – from 1.43.0 "Edit dashboard" shows a form (Home Assistant 2024.11 or
  newer): title, tab on opening (after that, each device remembers the tab last tapped), "With battery control", decimals of the state of charge. For anything else switch to
  the code editor: **Show code editor** (2024.11) or ⋮ → **Edit in YAML** (newer versions). There you see the line
  `type: custom:byd-akku`; below it you may put `card:` with anything `reiter-neo-card` understands
  ([settings, in German](pv-karten.md#alles-in-einer-ansicht-neu--klassisch)) – for example a different start tab:

  ```yaml
  type: custom:byd-akku
  card:
    default: statistik
  ```

  To change only the **battery card** (from 1.31.1): `akku:` with anything `akku-neo-card` understands
  ([settings, in German](pv-karten.md#alles-in-einer-ansicht-neu--klassisch)). It is added to what the dashboard
  finds by itself – the dashboard keeps setting itself up. For example the state of charge in whole percent, or
  a battery control helper that has a different name in your system (otherwise the card reports "helpers missing"
  although nothing is missing):

  ```yaml
  type: custom:byd-akku
  akku:
    soc_decimals: 0
    control:
      power_entity: input_number.my_charging_power
  ```

  Under `control:` only list what differs – the rest stays as found.

  **Without control** (from 1.36.0): `steuerung: false` leaves out the "Control" tab and the controls in the battery
  card, for example for a dashboard that is only for looking:

  ```yaml
  type: custom:byd-akku
  steuerung: false
  ```

  To rebuild it freely: in the same window ⋮ → **Take control**. After that it is an ordinary dashboard and no longer
  sets itself up.
- **Older Home Assistant versions:** the "Community dashboards" section does not exist everywhere (it is there in
  2026.11, not in 2024.11). There, create an empty dashboard, ✏ → ⋮ → **Raw configuration editor**, and enter only this:

  ```yaml
  strategy:
    type: custom:byd-akku
  ```

**What appears when:** with the one line the card shows what is there without further setup. The rest only comes with
the matching parts. Updates don't change that: they only replace the cards, your settings stay as they are.

| Part | appears |
|---|---|
| Statistics, heatmap, solar forecast | right away, with the Energy dashboard |
| "Battery" tab with modules, battery info, balance, "Play back a day" (as far as the HA history goes, usually 10 days) | right away, with byd_hvs |
| "BMS log" button, the full "History" (modules, cells, balancing, capacity), playing back older days | with the companion integration (step 3): install, add it under Devices & services, reload the page (if it is not offered there, restart Home Assistant once). "History" fills from the first night on. Its button is there without it, too, but then only shows "Cycles". |
| Battery control below the cells | only with a Fronius GEN24 Plus: set up the Fronius part first (step 9), then add `control:` to the battery tab (example below) |
| "Control" tab | in addition one line `custom:akku-steuerung-neo-card` in `tabs` ([Own page "Control"](#own-page-control)) |

**Via "Add card"** (from 1.29.0): if the battery control helpers already exist (`input_select.akku_modus`),
"Tabs Neo" fills in `control:` and the "Control" tab right away, "Battery Neo" fills in `control:`. Without the helpers
it stays the one line; from 1.36.0 the "Control" tab is added anyway if the inverter's storage control mode exists, and
it lists the missing helpers (admins create them there). From 1.36.0 the names and descriptions in the card picker are
in the dashboard's language – in English "Tabs Neo" and "Battery Neo" (before: "Reiter Neo" and "Akku Neo"). From 1.30.0 the **trend** comes along as well if the key-figure sensor from step 5 exists (also
for the battery cells card). If the companion integration is missing, the battery info shows admins a yellow note at the
bottom with a link to this guide. The same happens if the battery control helpers exist but the battery card has no
`control:`; with `control: false` you tell the card that you do not want the control here, and the note stays away.

**Via "Edit card"** (from 1.43.0): the form of "Everything in one view" shows the tabs as tick boxes, the tab on first
opening, the trend sensor of the "Battery" tab and the language. Ticking "Control" adds the tab like "Add card" does.
`control:` inside the "Battery" tab itself stays YAML.

- **Reading values:** move a finger or the mouse over a chart; the large number shows the value at that point.
- **Tap a bar** (statistics, heatmap) to open that month, week or day.
- **Long names in the heatmap:** enter a **display name** for the solar source in the Energy dashboard and the heatmap uses it (from 1.80.3). Only newer
  versions of Home Assistant have this field.
- **Battery:** "History" opens history & report, "Trend" unfolds the curve of the weakest cell; modules, "Play back a day",
  battery info and the BMS log work as in the battery cells card.
- **Control** (from 1.22.0, only with battery control): a tab of its own next to "Battery" with all functions of battery
  control – see [Own page "Control"](#own-page-control).

**With your own settings:** each tab holds one card; it takes the same keys as the existing card (only `type` differs).
Tabs without a `name` are named after their card, in the language of Home Assistant.

```yaml
type: custom:reiter-neo-card
tabs:
  - card:
      type: custom:pv-statistik-neo-card
      soc_entity: sensor.byd_state_of_charge
  - card:
      type: custom:mppt-heatmap-neo-card
      kwp: [6.0, 4.0]                  # same order as in the Energy dashboard
  - card:
      type: custom:sonnen-vorschau-neo-card
  - card:
      type: custom:akku-neo-card
      watch: [15]
      trend: { entity: sensor.akku_schwachste_zelle_abweichung, days: 90 }
      control:                         # optional, only with battery control (Fronius GEN24)
        mode_entity: input_select.akku_modus
        power_entity: input_number.akku_ladeleistung
        target_entity: input_number.akku_ziel_ladestand
        duration_entity: input_number.akku_hochstdauer
        end_entity: input_datetime.akku_steuerung_ende
        soc_entity: sensor.byd_state_of_charge
        brake: true
        modes: [Automatik, Laden aus Netz]
  - card:                              # optional: own page "Control" next to the battery (from 1.22.0)
      type: custom:akku-steuerung-neo-card
```

| New card | Same settings as | In addition |
|---|---|---|
| `akku-neo-card` | `akku-zellen-card` | `control`: settings of the `akku-steuerung-card`, which puts battery control below the cells. From 1.25.0: `soc_decimals` (decimals of the state of charge, 0–2; without it, from 1.72.0, one if tenths are available, otherwise none; also applies to the classic view and battery control) and `soc_entity` (own sensor for the large state of charge and its 24 h curve, e.g. the inverter's in 0.1 % steps; modules, estimates and "Play back a day" keep using `entities.soc`) |
| `akku-steuerung-neo-card` | `akku-steuerung-card` | takes `control` from the battery tab, which then only shows what is happening and gets a "Control" button |
| `pv-statistik-neo-card` | `pv-statistik-card` | `vorschau`: settings of the solar forecast for the "expected" line (default: those of the solar forecast tab) |
| `mppt-heatmap-neo-card` | `mppt-heatmap-card` | – |
| `sonnen-vorschau-neo-card` | `sonnen-vorschau-card` | – |
| `reiter-neo-card` | – | `tabs`, `key` (name under which the selection is remembered), `default` (first tab: `statistik`, `heatmap`, `vorschau`, `akku`, `steuerung`), `language` |

- **A single card with the switch:** list only one tab – the tab bar then disappears.
- **Only the new version, without the switch:** put the new card directly on the dashboard, e.g. `type: custom:akku-neo-card`.
- **Direct link:** `…/my-view#akku` opens the battery tab.
- Extra tabs may hold any other card (set `name` and `card`).

### Neo 3

From 1.74.0 there is a third view for the **Battery** and **Control** tabs: the result on top, all values one tap deeper. All other
tabs look the same as in "New". The default stays "New", each device remembers its choice.

- **On the computer:** tap **Neo 3**, **New** or **Classic** at the top right.
- **On the phone** and in narrow windows: tap ⇆ next to the tabs, then one of the three views.

![Battery in Neo 3](bilder/en/44-neo3-battery.png)

**Battery**

- **Tower picture:** your battery with its real number of modules, filled up to the state of charge. Module 1 is at the top. If
  the control is set up, a dashed line shows the reserve.
- **Where the energy comes from:** yellow came from the sun, purple from the grid. This is calculated, not measured, and needs the
  meters of grid and battery in the Energy dashboard and a few days on which the battery was charged.
- **On the right**, on the phone below it, you see the result: is the battery fine, and does a module stand out? If the control is
  set up, **Lasts** is added.
- **Tap** a module to open its detail view, or the head of the tower to open the BMS log (with the companion integration).
- **All values** opens the usual battery card with your battery picture next to it.
- **View** changes the picture, on this device only: real picture, drawing, symbol or no picture, fill colour, fill level per
  tower or per module, module numbers and the colours of the cells.

![Control in Neo 3](bilder/en/45-neo3-control.png)

**Control** (only with battery control)

- **Now** tells you what the battery is doing and who controls it. **Step in** starts "Charge from the grid" and "Charge & hold".
- **Next** shows the state of charge so far and the forecast for 24 hours, **Coming up** tells you what is due and when.
- **Automations** are sorted by effect or by topic. Tap a function to open it.
- **Everything on one page** (under "Tools") shows the usual page. These are the same functions, windows and confirmations; only
  **Stop now** asks once more in Neo 3: tap it a second time within 6 seconds.

For this, Neo 3 needs the separate "Control" tab. With battery control set up, the "BYD battery" dashboard and "Add card" create it by
themselves; for your own configuration see [Everything in one view](#everything-in-one-view-new--classic). If the control is only shown below the cells, you find it
in Neo 3 under **All values**; "Go to control" and "Lasts" then lead nowhere.

**Limits:** From 1.75.0 Neo 3 speaks 12 languages, before that German and English. In any other language the two tabs are in English.
The translations are machine-made and have not been checked by native speakers. Neo 3 has been checked in
Chrome on a computer, also at phone width, but not yet specifically on real phones, in the apps and on wall displays. If something
does not fit there, switch back to "New". If it says "Neo 3 does not fit the card version …", reload the page completely once
(Ctrl+F5, Mac: Cmd+Shift+R).

To set a default for all devices, add these keys to the battery card (`akku-neo-card`, or `akku:` in the "BYD battery" dashboard);
what someone chose on a device takes precedence there. "New" and "Classic" ignore these keys. In dashboards written in YAML, put `"on"` and
`"off"` in quotes:

| Key | Default | Meaning |
|---|---|---|
| `picture` | `photo` | battery picture: `photo`, `drawing`, `symbol` or `none` |
| `fill` | `origin` | fill colour: `origin` or `plain` |
| `level` | `tower` | fill level: `tower` or `module` |
| `numbers` | `off` | module numbers in the picture: `"off"` (only for a module that stands out) or `"on"` |
| `cell_colors` | `deviation` | cells: `deviation` (distance from the middle), `range` (as before), `gray` or `"off"` |
| `control: group_by` | `stage` | automations by effect (`stage`) or by topic (`topic`) |

## On the phone

<img src="bilder/en/10-phone.png" width="300" alt="Phone">

On narrow screens the modules are stacked; the detail view and the BMS log fill the screen. Admins see
**"⏱ Polling"** at the bottom: with the companion integration (step 3) you choose how often byd_hvs is polled (off,
10–60 s) – the byd_hvs settings stay unchanged. Without it the button leads to the byd_hvs options.

From 1.36.0:

- **Tap for explanations:** what appears on a PC when you hover with the mouse, a tap shows on the phone. Tiles with an
  explanation carry an **ⓘ** (for example "in / out" and "Efficiency", in the module window "Estimated SOC"). The
  explanation appears as a small bubble (in the picture above) and closes with the next tap or after 8 seconds.
- **Tab bar:** if not all tabs fit on the screen, the bar fades out at the edge where more tabs follow. Swipe to see
  them.
- **Data import:** on a phone and in the app the card says at the top that the import belongs on a PC.

## Battery control (Fronius)

![Battery control](bilder/en/07-battery-control.png)

**Compact:** with `compact: true` the card shows only the state of charge, the status and the mode buttons, and below
them one chip per automation with its stage (highlighted while it intervenes). A chip opens the **"Automations"** window
with all parts as in the picture above, right at that place; the sliders appear only after "Charge from grid". On the
phone the window fills the screen; the ✕ stays at the top while scrolling, below the status bar.

<img src="bilder/en/21-battery-control-compact.png" width="420" alt="Battery control compact">

**Check-up** (from 1.26.0, formerly "Recap"): at the top of the "Automations" window, each automation shows what it did
in the last few days, taken from the Home Assistant logbook (newer: "Activity"). A bar shows the last 7 days: stepped in (green), would have
stepped in on "Observe" (orange), warning (red, e.g. "backup reserve could not be set") or off. Next to it a one-word
verdict:

- **acting** – active and stepped in; **ready** – active, but has not stepped in yet,
- **not switching** (from 1.79.0) – set to "Active", but nothing carries it out, for example because the automation is missing
  or off, or because 2.0 only observes the function; the note on the function says why; **partly** (from 1.79.0) – for load peaks
  only one of the two tasks "Limit grid charging" and "Cap peaks" is running,
- **decide** – would have stepped in on "Observe", for at least 3 days now: you can now tell whether "Active" or "Off"
  suits better; **collecting** – would have stepped in, but has only been observing briefly; **waiting** – observing,
  no matching case so far,
- **check** – there were warnings; **off**.

A summary sits at the top ("3 active · 2 observing · 1 to decide"). Tapping a row opens the function with a chart: state
of charge and backup reserve of the last 7 days, with dots where it stepped in or would have; for the follow-down reserve
also the reserve it would have set on "Active". If there are warnings, the "Check-up" chip shows them in red. The period
follows the recorder (default 10 days): use `review: { days: 14 }` only if the logbook is kept that long;
`review: false` hides the check-up. Without `compact` it appears only with `review: true` or on the "Control" page.

**Acknowledge a warning** (from 1.64.0): once a warning has been dealt with, tap **Acknowledge** next to it. The warnings
up to then turn grey ("warning on 1 day acknowledged"), no longer count towards the verdict and no longer turn the
"Check-up" chip red; the day stays visible in grey in the bar. A new warning after that is red again. **undo** reverts
it. It is stored in Home Assistant with your user (not in the browser): it applies on every device you are signed in on,
other users still see the warning in red.

<img src="bilder/en/22-check-up.png" width="420" alt="Check-up in the Automations window">

**State of charge with a decimal** (from 1.72.0 by itself): the cards show the state of charge with one decimal if tenths
are available, otherwise in whole percent; a full 100 % always without. byd_hvs reports the battery's state of charge
(`sensor.byd_state_of_charge`) in whole percent only. With one tower the decimal comes from the tower's sensor
(`sensor.byd_tower_1_soc_diagnosis`); the whole number in front of it stays the battery's. With several towers it stays at
whole percent. Your own `soc_entity`, for example the inverter's (Fronius, 0.1 % steps), shows its own tenths. Calculations
and switching keep using the state of charge as before; history and "Play back a day" also stay in whole percent with
byd_hvs. `soc_decimals: 0` sets whole percent everywhere, `1` or `2` always that many decimals (since 1.25.0).

### Own page "Control"

![Control page](bilder/en/33-control-page.png)

If you use many automations, a tab of its own gives a better overview (from 1.22.0). On the left are all functions,
grouped into charging, reserve, cell protection and grid, each with its state and a switch. Tapping a name opens its
settings on the right, on the phone on a page of its own. They also show what the function needs, what it gives way to
and what it slows down. If two settings get in each other's way, the hint appears in amber in the list. At the very top
you see what the battery is doing right now and which function is in control.

**Settings at a glance** (from 1.26.0): below that, tiles show the control mode, backup reserve, grid charge power and
grid target, each with the function currently holding it ("Charge & hold", "Inverter itself" …). Yellow means: changed
from outside, not by this card.

**Timeline** (from 1.26.0): the chart shows the state of charge of the last 12 hours and the forecast for the next 24
from consumption by time of day and the solar forecast, plus reserve, sun and the interventions from the check-up. Below
it "Coming up": when holding or charging ends, the schedule starts, the full charge is due or the battery reaches the
reserve. Without a solar forecast the chart shows only the history; `timeline: false` hides the timeline.
If it says "No forecast: the battery discharges, but …" (from 1.61.1) or "Forecast estimated: on n of the last 14 days …"
(from 1.62.5) below, battery values are missing in the energy settings (see "Troubleshooting"). The estimate uses the
state of charge when the battery size is known; it usually hits the hourly consumption within a few hundred watts.

- **With the schedule** (from 1.61.0): if the schedule is "Active", the chart includes its time slots of the next 24
  hours – charging to the target (with the power and maximum duration you set), holding, then carrying on as usual. They
  are shaded in the chart, and "Coming up" lists each with target and end. If the time is too short for the target, it
  says roughly how far it gets; if the schedule is expected to skip a slot, it gives the reason. On "Observe" or without
  an automation it switches nothing and is therefore not in the chart. If the battery control of 2.0 only observes (from
  1.73.0), nothing charges, and holding only starts at the target: the chart then keeps falling, and it says "Schedule until …
  (does not charge at the moment)". If the battery mode is on "Charge from grid" or "Discharge" by hand meanwhile, the schedule
  skips its slots until you set it back. If it is expected to skip the next slot, the status line of the schedule says so too
  (from 1.73.2). Without a forecast the card only gives reasons it can see without one (battery mode, charge & hold, full charge due).
- **Full charge due** (from 1.61.0): if it is set to "Active", the chart charges to 100 % from the check time, even without
  a schedule. If a time slot starts while it is charging, the schedule skips it. If the forecast says the sun fills the
  battery first, the full charge disappears from the chart and "Coming up" says so. The chart does not show a balancing
  hold afterwards.
- **Plan charge & hold:** drag the point or tap the chart – higher means charge more, further right means hold longer.
  The arrow keys work too. Next to it you see how long it takes, how much comes from the grid and, with an electricity
  price in the energy settings, roughly what it costs.
- **"Start plan"** enters target, power, maximum duration and "hold until" and opens the confirmation of charge & hold –
  nothing starts before that. Planning is only possible while nothing charges or holds.
- **Battery size:** how long charging takes is calculated from the nominal capacity – the byd_hvs "Type" sensor times
  the modules, from 1.56.0 also without "Type" from the cells per module (32 cells = HVS, 16 = HVM). If it can't be
  found, "Battery size unknown" appears above the chart: the chart then shows no charging and "Start plan" enters the
  largest maximum duration. Fix: enable "Type" under the byd_hvs entities or set `capacity_kwh`.

<img src="bilder/en/34-timeline.png" width="420" alt="Timeline with a planned charge & hold">

- **Switches:** if a function is "Off" or "Observe", a tap first opens the confirmation for "Active". If it is "Active",
  a tap switches it off at once. All three stages are also available in the function's settings.
- **Latest actions** per function and the **check-up** come from the logbook (newer: "Activity"). Admins get a link to the automation for each
  function.
- **On the phone** (from 1.26.0): in the view of a function, swiping left or right moves to the next function. The fine
  settings open as a sheet from the bottom. Important buttons give a short vibration (in the Home Assistant app).
- **Jump from messages:** messages with a link open the page at the right function (address with `?aks=full`,
  `?aks=hold`, `?aks=rev` …).
- **Full charge at night or during the day** (from 1.38.0): in the "Full charge" section, the switch "At night / During
  the day" sets the check time to 01:00 or to 30 minutes after the end of the calibration aid (default 10:30). The time is
  shown next to it. Grid charging during the day has not been tested on any system: be there the first time.
- **Own time, from 1 day** (from 1.70.0): the time next to "At night / During the day" is a field – enter any time there;
  the matching button lights up with it (20–6 h "At night"). "At the latest every … days" goes down to 1 day; below 7 days a
  hint appears (in winter often grid charging to 100 %). If the helper "Battery full charge every" is still set to 7–60,
  the card offers admins **"Allow from 1 day"** (only for helpers created in the UI; for YAML helpers set `min: 1` there).
  If the guard itself charged the battery full, the days count from the start of that charge – "every 1 day" therefore
  charges every day at the check time. The new counting comes with **Update blueprints** (full-charge guard; from
  1.70.1 also schedule, winter care and balancing hold, which pause because of it).
  If you set the check time in the automation instead of in the card, the card shows admins that time from 1.73.0 (before:
  01:00). With 2.0 it is the time from its dialog as soon as 2.0 sends it. A time set in the card takes precedence.
- **After a failed attempt** (from 1.71.1): if the battery did not get full in the guard's last attempt, it only charges
  again after the days under "Try again after at least" (fine settings, default 3). The line then says "next attempt on … at …", and the schedule,
  winter care, balancing hold and the curve only count on the full charge from then on (with **Update blueprints**).
  Best change the value in the card's fine settings, not only in the guard's automation – then all of them use the same.
  With 2.0 (from 1.71.2 and 2.0.0b15) the card takes the value from the 2.0 dialog "Full charge" if no fine setting is set –
  from 1.71.4 only once the old automation is off.
- **Skip the full charge** (from 1.26.0): in the "Full charge" section, "Skip next charge" skips the next check time,
  "Don't skip" takes that back. On "Active" the guard announces the charge beforehand; with the buttons in notifications,
  "Not tonight" works right from the message ([Fronius guide](../fronius-gen24/README.en.md#what-the-blueprints-do)).
- **Winter care** (from 1.26.0) is under "Cell protection": if the battery is almost empty and the lowest cell stays
  below the threshold for many hours, it briefly charges to 10 % and holds. The status tells since when the cell has been
  low and when it would charge. It is "Off" after creation; first "Observe", "Active" after asking the manufacturer.
- **Balancing hold** (from 1.42.0) is under "Cell protection": for a tower in which one module lags behind in charge, it
  charges once to 80 %, lowers to 70 % and holds there until the next noon so the BMS balances at rest. The status tells
  which stage it is in and how the last run ended. After one run it is back on "Observe". It is "Off" after creation;
  first a few days on "Observe". From 1.76.0 the target for holding ("Window") is in the fine settings, in whole percent and at
  least 5 % below the upper target. If in doubt, choose a little higher: if it is too low, the BMS stops balancing altogether.
  Once the target has been lowered, a change takes effect from the next run. Balancing hold, charge & hold and battery control need
  the same state of charge sensor; with the defaults they have it. If balancing hold and charge & hold use different ones, the card
  points it out (from 1.79.0 also without "Find the target by itself"): a difference of just 1 point can be enough for the battery not to
  reach the window or for the run to abort. If only battery control uses a different one from charge & hold, a hint appears there while the
  two are 3 points or more apart (from 1.79.0).
  **Find the target by itself (experimental, from 1.77.0):** with this switch in the fine settings, the automation compares the
  modules while discharging. If one lies at least 15 mV below the others of its tower for 3 minutes, it stops the next time the
  displayed state of charge drops. If the display stands still, it does not stop. Off by default. Run it on "Observe" first: when the
  battery discharges through 80 to 65 % by itself, the logbook shows where it would have stopped. If the cell values cannot be read
  or you switch the search off during a run, a fixed target applies. If the battery charged in between, it then holds lower:
  discharged to 67 %, charged to 77 % – it holds at 66 instead of 70 %. The extra yield is only calculated, and the limits come from
  one system ([details](../fronius-gen24/README.en.md)).
- **C-rate:** It follows every charge and discharge power of the battery in brackets, e.g. "2.5 kW (0.20 C)", relative to the
  nominal capacity. Since 1.75.1 also in the fine settings, for the charge limit, in the status lines and in the timeline. If a
  power applies per tower, the C-rate applies to one tower. Values at the grid connection (peak loads, feed-in, self-consumption)
  have none. Hide it with `c_rate: false`.
- **Fine settings** (from 1.23.0, for admins): below a function's settings, "Fine settings" expands the values that
  otherwise exist only in the automation, such as the check time and stop voltage of the full charge, the stages of
  gentle grid charging or the time window of the calibration aid. A changed value applies instead of the input in the
  automation; "Use the automation's values" undoes the changes. This needs the blueprints from 1.23.0 and one text helper
  "Battery … settings" per automation (maximum length 120, see the
  [Fronius guide](../fronius-gen24/README.en.md#installation), step 4). If something is missing, the card says what.
  With the "BYD HVS/HVM Manager" integration (2.0) and no old automation there are no sliders here: the values are in the
  2.0 dialog (Settings → Devices & services → BYD HVS/HVM Manager → Configure); from 1.71.3 the hint says so. If the helper
  still holds values you changed in the card earlier, the hint names them – in 2.0 they take precedence.
  Exception: up to 2.0.0b20, 2.0 does not read the window and "Find the target by itself" of the balancing hold from there.
  An old automation that is switched off counts as none here: for the balancing hold from 1.77.0, for every other function that
  2.0 runs from 1.79.0.
- **No automation** (from 1.40.0, for admins): a function's stage ("Observe", "Active") only switches together
  with its automation. If there is no automation from the function's blueprint, it says **"No automation – switches
  nothing"** in yellow instead of "ready", plus a hint on how to create one (Settings → Automations & scenes →
  Blueprints). The same applies if the automation is off or unavailable. A self-written or taken-over automation on the
  stage helper also counts. In the compact view the chip says "⚠ No automation". If for the peak loads only the automation
  for "Cap peaks" is missing, it says **"Cap peaks: automation missing"** from 1.71.3. The other way round, if only
  "Cap peaks" is running and "Limit grid charging" is off, it says **"Monthly peaks not counted"** from 1.79.5. On "Off" and without admin rights
  nothing changes. From 1.44.0 likewise if two or more automations from the function's blueprint are on for the same
  stage helper: **"Several automations on – switching twice"**, the hint names them (turn one off or delete it). From
  1.53.0 with the "BYD HVS/HVM Manager" integration (2.0): there 2.0 controls by itself and the old automation
  should be off – "No automation" is not an error then. The card asks 2.0 what it does for each function and only
  reports what does not fit: **"Off in 2.0 – switches nothing"**, **"2.0 only observes – old automation on"** (turn the
  old one off), **"2.0 set to observe – does not switch"** (card "Active", 2.0 menu "Observe"), "2.0 not ready" (a
  required entity is missing), "2.0 not loaded" and "2.0 reads another helper". The hint names the way (Settings →
  Devices & services → BYD HVS/HVM Manager → Configure). If 2.0 does not answer (older version), the card only
  reports "Several automations on" under 2.0. From 1.53.0 the card reports none of this while HA is still starting
  (automations and integrations are still loading then). From 1.53.1 the line "Setup: the automation is missing …"
  no longer appears with 2.0.
  **While moving to 2.0** (from 1.71.4): if the 2.0 menu is set to "Observe" and the old automation is still on, it keeps
  controlling as with 1.x. The status line and the schedule then stay normal; the function's detail view says in grey
  **"Old automation in control, 2.0 observes"** with the steps to change over. Only when you turn the old one off while 2.0
  still observes does it say "2.0 set to observe – does not switch".
  **Battery control in 2.0 set to "Observe only"** (from 1.73.0): if the battery mode is then "Charge from grid" or "Discharge",
  the inverter gets no command. The card says so: "Would charge from the grid to 90 %" at the top, "only observed" in the tiles, and the
  timeline does not count on it. If the old automation or one of your own on the battery mode is still on, everything looks as usual. The mode does not end by itself – "Stop now" sets it back. If battery control is off in 2.0 and no
  automation serves the battery mode either, it says "does not switch". If a full charge is due meanwhile, it says "Full charge due
  (does not charge at the moment)" instead of a time.
  **"The inverter keeps charging from the grid"** (from 1.73.0): the old automation was turned off in the middle of charging and 2.0 only
  observes. Then nothing ends the charging, not even at the target. "Reset" sets the battery mode and the inverter to automatic. It is
  best to turn the old automation off only while the battery mode is "Automatic".
  **Several inverters** (from 1.73.1): without `script.reset_charging`, "Reset" only switches if there is exactly one storage control
  mode. Otherwise the card asks you to set it to "auto" by hand on the right inverter. The warning then also needs the register sensors
  in the card configuration (`storctl_entity`, `outwrte_entity`, `inwrte_entity`).
  From battery control 0.64.0 and 2.0.0b26 the card uses the control mode entered in the "Battery control" dialog of 2.0, also with
  several inverters. If a script is entered there too, it first sets "auto" and starts the script 3 seconds later, like 2.0 itself.
  `reset_script` in the card takes precedence. If the control mode entered there is missing, the card does not switch another one.
  From 1.58.0 (battery control 0.46.0) the card uses, under 2.0, **the helpers 2.0 reads** for every function – 2.0
  reports where a role differs from the default (e.g. your own helper for the charge power). This also applies against
  the settings in the card configuration; only "false" (function off) stays. This covers the helpers and the lowest/
  highest cell voltage – your own settings for other sensors (state of charge, cell no., last calibration) stay. If several roles with the same default
  point to different helpers in 2.0, the card uses the default and reports **"2.0 reads several helpers here"**. This
  report exists only for admins: for other users the card configuration applies (by default the card is read-only for
  them anyway, `admin_only`). Under 2.0 the card also finds the lowest and highest cell voltage and the last
  calibration through the integration's sensors.
  From 1.69.0 (battery control 0.53.0) with **another inverter in 2.0** (SMA, Kostal, Sungrow): if a function lacks an
  entity only a Fronius has (e.g. the backup reserve for charge & hold, schedule, reserve follow-up, discharge brake,
  winter care, balancing hold; the PV limit of the charge brake), the card shows **"Not possible with SMA – switches
  nothing"** instead of "2.0 not ready" – grey for information at "Off", otherwise orange with a hint (best set the stage
  to "Off"). Charge & hold then shows "Not possible with SMA – 2.0 does not switch Charge & hold" instead of "Backup
  reserve not found (fronius_modbus …)". If 2.0 only observes a function with this inverter for now: **"Only observes
  with SMA – does not switch"**. With Sungrow without a storage control mode no function switches anything, plus a hint
  that the mode buttons switch nothing. 2.0 itself names the inverter.
  From 1.75.0 (battery control 0.59.0): if your 2.0 can control a **Kostal or SMA** by hand, the card says when 2.0 does
  not accept "Charge from grid" or "Discharge" at the moment, and shows the reason given by 2.0. It appears at the top and
  under "Charge from grid" if the control is locked (e.g. after "Stop SMA control now") or if 2.0 may no longer
  control although its battery control is set to "Active" (e.g. after a firmware update of the inverter; only admins see
  this). If only one of the two commands is not allowed, it is shown in grey under "Charge from grid". The confirmation
  before starting always names the reason. It comes in the language of Home Assistant.
- **Manual mode** (from 1.56.0, for admins): a box above "Reset everything" with "1 h", "4 h" and "End". Until then the
  battery control automation does not reset the storage control mode and the grid charge/discharge power, even if they
  don't match the battery mode – for trying things by hand, e.g. directly in fronius_modbus. Otherwise it checks every
  5 minutes and resets them. Manual mode ends by itself. **Other automations keep running** (charge & hold, schedule,
  brakes, charge limit …); the box names what is running or set to "Active". At the top of "What's happening" it says
  "Manual mode until 16:00 – …" with "End". Needs the helper "Battery manual mode until" ("Create helpers") and the
  battery control blueprint from 1.56.0 ("Update blueprints"; with an older one the box says so and locks the
  buttons). "Reset everything" ends it. `manual_entity: false` hides it. **With 2.0** (from 1.57.0): the box appears
  as soon as 2.0 reports which helper it reads (the card then sets exactly that one; your own `manual_entity` doesn't
  apply there, `manual_entity: false` hides it there too); older versions of 2.0 can't do manual mode, then the box stays hidden.
- **Reset everything** (from 1.45.0, for admins): at the very bottom of the page. The button ends whatever is running
  (charge from grid, charge & hold, feed-in …), sets every function on "Active" to "Off" and returns the inverter to
  automatic. The **charge brake, the charge limit and the discharge brake stay** as they are (cell protection); if one
  is intervening right now, that stays. "Observe" stays as well. The confirmation first shows what will be ended and switched. Then every
  function cleans up by itself, just as when switched to "Off": the backup reserve goes back to its value from before,
  never to a fixed value. This takes up to 5 minutes; the page shows what it is still waiting for. Then the card checks
  the inverter. If it is still stuck, the card sets control mode and self-consumption to automatic itself and calls the
  reset script if there is one (`reset_script`, otherwise `script.reset_charging`), as long as no brake is intervening.
  With several inverters it does not switch the control mode itself (from 1.73.1): with a script it only calls that, without one it
  asks you to set the mode to "auto" by hand.
  The final check only runs while the page is open (also after a reload). From 1.79.0 it expires after 10 minutes, for example if the
  phone was locked meanwhile; then please check yourself. If a stage cannot be switched, the card tries once more and otherwise names it
  under "not everything was reset". If it names the block by charge & hold or the calibration aid, the inverter is not following
  right now or cannot be read: the automation keeps trying, check the control mode after a few minutes. If it is still blocked then, for
  example because the automation no longer exists, press "Reset everything" again. Or set the control mode to "auto" by hand and
  then switch the helper off: `input_boolean.akku_ladesperre_eingriff`, `input_boolean.akku_halten_sperre_eingriff` or
  `input_boolean.akku_kalibrierhilfe_eingriff`. If the control mode itself no longer exists, only switch the helper off. Whatever you switch back on or
  start anew during the reset stays (from 1.80.0): the card does not wait for it, does not end it, and names it at the end ("… is
  intervening right now – that stays"). "Charge from grid" and charge & hold count as started anew if they were off for at least
  10 seconds before. The result stays visible for 30 minutes, also after reloading the page. The logbook of the battery control shows the
  start with the stages from before and the result. During backup power the button is locked. Fine settings, schedule
  times, sliders and the automations themselves stay untouched. `reset_all: false` hides the button; from 1.46.1 it
  was hidden when the "BYD HVS/HVM Manager" integration (2.0) is set up. **With 2.0** (from 1.67.0): the button is
  back as soon as 2.0 can reset by itself (2.0 then has the button "Reset everything" on its device; older versions of
  2.0 can't, then it stays hidden). It starts 2.0's run – same rules, but inside Home Assistant: the final check also
  runs with the page closed, 2.0 writes the logbook and also turns off "grid charging by price". 2.0 only returns the
  inverter through its battery control when that is set to "Active". The card shows 2.0's state, also when the run was
  started on the device. For admins only.
- **Measure capacity** (from 1.63.0, for admins): below "Reset everything". For a test full → empty → full it sets the
  interfering functions to "Observe", shows the steps and restores them afterwards; details under
  [Measuring capacity](#measuring-capacity-manual-test).
- The battery tab then only shows what is happening at the bottom. Its buttons and the "Control" button at the top lead
  to the new page.

Add it in the [new view](#everything-in-one-view-new--classic) with your own tabs: the battery tab keeps its settings
under `control`, followed by one line for the new page.

```yaml
  - card:
      type: custom:akku-neo-card
      control: { … }               # as before
  - card:
      type: custom:akku-steuerung-neo-card
```

Without the new view, `layout: page` in the `akku-steuerung-card` shows the same page as a card of its own.

**Charge from the grid**

1. Set power, target SOC (in whole percent from 1.76.0) and "Max. duration" (hours).
2. Tap **"Charge from grid"** → the card shows what will happen ("Charge from the grid at a requested 2.0 kW up to
   90 %, for at most 4 h …") → **Start**.
3. The automation switches back to **Automatic** by itself when the target is reached or after the maximum duration.
   It checks that the inverter really took the command (control mode and power), repeats it if needed and compares
   battery mode, storage control mode and power every 5 minutes – if the inverter ever gets stuck or sits at 0 W, it
   puts it right and reports it. "Stop now"
   cancels. The line "Inverter: …" shows what the inverter really does, with an estimated time
   ("full ~6:40 PM"). If discharging has been blocked for 6 hours in "Automatic" without charge & hold or peak capping being
   behind it, the automation reports this once (from package 1.79.5). You have to release the block yourself: "Reset".

**Will the battery last tonight?** While discharging, the same line shows how long the battery lasts. From card 0.13.1
it uses the consumption per hour of the day over the last 14 days and the solar forecast of the energy settings:
"lasts until ~5:10 AM" (then the reserve is reached) or "lasts until the sun (~8:40 AM, 12 % left)". Without a solar
forecast it calculates as before with the current power; the same goes if battery values are missing in the energy
settings (from 1.61.1).

**Charge & hold** – e.g. when the grid operator announces a shutdown

![Start charge & hold](bilder/en/08-start-charge-hold.png)

1. Set the target SOC (above) and choose **"Hold until"** – type day, month, year and time, or quick choice +6/+12/+24 h.
2. **"Start …"** → check the text → **Start**.
3. If the battery is below the target, it first charges from the grid, then the inverter **holds** the level (backup
   reserve). The card shows "charging to 90 % · then holding until …" or "holding 90 % until …", the header says
   "Holding".
4. At the set time, with **"End"**, or when a power outage is detected, the previous backup reserve is restored. The
   inverter starts discharging again only after a few minutes.
5. **In a power outage** the inverter releases the battery by itself – even without Home Assistant.
6. If charge & hold was started from "Add a module", it also says "charging blocked (adding a module)" – then the
   inverter only releases discharging during a power outage (see [Add a module](#add-or-replace-a-module)).
7. Every night at the same time (cheap night rate): see "Schedule".

> The charge brake does not act while charging from the grid – for a target of 100 % rather choose a low power, or set
> up "gentle grid charging".

> **Target above 95 %:** from package 1.30.0 the battery is charged to the target but held at 95 % at most. A GEN24
> did not accept more as backup reserve, and then the battery was not held at all. The limit is called "Highest backup
> reserve" and is in the fine settings of charge & hold. The card points this out, also for a time slot in the
> schedule. For this, import the "charge & hold" blueprint again – the card arrives by itself, the blueprint does not.
> **Hold at 100 % after all (from package 1.78.0):** if the target is above this limit, the card asks at the start. "Block
> discharging, hold 100 %" applies to this one run only: the battery then delivers nothing and is not recharged from the grid
> either, so without sun the state of charge slowly drops. Whether the inverter releases it in a power outage anyway has not been tested. "Start with the reserve"
> holds at 95 % at most, as before. Only administrators are asked. Needs the "charge & hold" blueprint from package 1.78.0.

<img src="bilder/en/46-hold-at-100.png" width="420" alt="Question at the start with a target of 100 %: block discharging or start with the reserve">

> **Optional: hold via discharge block** (from package 1.33.0, off by default): in the fine settings of charge & hold
> you can switch on "Hold via discharge block (Modbus)". The automation then blocks discharging through fronius_modbus
> instead of raising the backup reserve. This also works above 95 %; it holds whatever level the battery has, and
> charging stays possible. The card shows "holding at … % · discharging blocked, charging stays possible", the tile
> "Control mode" "Discharging blocked" (card 0.38.5 or later also without the optional register sensors).
> **Caution:** step 5 does not apply then – whether the inverter releases the battery in a power outage despite the
> block has not been tested, and without Home Assistant nobody releases it. So keep using the backup reserve for
> announced outages. Needs the "charge & hold" blueprint from package 1.33.0 and the new helper (the card offers
> "Create helpers"). From package 1.38.0 the battery control sets the block itself at the end of charging – the battery
> no longer discharges briefly in between (press "Update blueprints" for this). While the charge brake intervenes, the
> block is lifted; from package 1.47.1 charge & hold sets it again 10 seconds after the brake releases, before only at the
> next 5-minute check. Details in the [Fronius guide](../fronius-gen24/README.en.md).

<img src="bilder/en/38-hold-discharge-block.png" width="420" alt="Charge & hold holding via the discharge block, with the fine setting below">

**Schedule** – charge & hold at fixed times

<img src="bilder/en/29-schedule.png" width="420" alt="Schedule">

1. **"Add time"** → choose start, end and weekdays, plus **"Charge and hold"** with a target or **"Hold only"** → **Save**. Tap a
   row to change it; the switch next to it suspends it.
2. Start with the stage **Observe**: every night the logbook (newer: "Activity") says what the schedule would do. If that fits, switch to **Active**.
3. At the set time charge & hold starts by itself, and ends by itself. The power comes from the battery control; afterwards the
   target is back at its old value.
4. If something else is going on (battery mode not "Automatic", charge & hold started by hand, full charge due), the schedule skips
   this time; the card says why.

> Charging from the grid only pays off if the electricity is clearly cheaper then (at least about 15 %). Details and limits in the
> [Fronius guide](../fronius-gen24/README.en.md#what-the-blueprints-do).

**Self-consumption** – only useful with a second storage unit

<img src="bilder/en/30-self-consumption.png" width="420" alt="Self-consumption">

- **Automatic:** the inverter regulates to 0 W at the grid meter. **Own target:** it permanently keeps 0 to 200 W of feed-in, at
  night from the battery as well. This helps if a second storage unit also regulates to 0 W and the two work against each other.
- Needs fronius_modbus with web access, but no automation. After the first change, check at the meter that power is really fed in,
  and do not change it while charging from the grid ([details](../fronius-gen24/README.en.md#self-consumption-your-own-target-at-the-grid-meter)).

**Peak loads** – if your grid operator charges for the highest quarter-hour of the month

<img src="bilder/en/31-peak-loads.png" width="420" alt="Peak loads">

1. At the top is the **highest quarter-hour** of this month, below it one bar per month. It always counts, even at "Off".
2. **Limit grid charging:** when the battery charges from the grid, house and battery together stay below the **limit**. Charging then
   takes longer.
3. **Cap peaks:** before the battery runs empty, a little power comes steadily from the grid. That way the battery keeps some charge
   for large loads. The emptier the battery, the more grid import; set the stages and months below.
   This needs an **automation of its own** from `fronius_akku_netzziel_en.yaml` (cap peaks and feed-in), in addition to the one
   from `fronius_akku_lastspitzen_en.yaml`. If it is missing, it says "Cap peaks: automation missing" here.
   If the other one is missing and "Limit grid charging" is off, it says "Monthly peaks not counted"; peaks are still capped.
4. Start with the stage **Observe**, check the logbook (newer: "Activity") after a few days, then **Active**. Without a capacity charge, capping brings
   nothing; it costs a little more electricity.
5. **Cap peaks without web access (experimental, from 1.79.0):** below the level **kept for peaks** the battery only discharges for peaks
   above the limit. This needs an automation of its own from `fronius_akku_spitzen_modbus_en.yaml` and brings nothing to a few euros a
   year. Not tested on any inverter, do not use it with backup power. If Home Assistant fails, the battery stays blocked. More in the
   [Fronius guide](../fronius-gen24/README.en.md) under "Peak loads".
   **With 2.0** (from 2.0.0b26, battery control 0.64.0) you do not need the automation: the switch and the level kept for peaks are in the
   2.0 dialog under "Cap peaks without web access", the card only shows them. You still set the limit and the months in the card.
   **Careful:** the stage in the card applies to this too. If it is on "Active" and so is the function in 2.0, 2.0 really blocks
   discharging. If the helper for it is missing, the card offers to create it here; without it the function cannot be turned on in 2.0.

**Feed-in** – from the battery to the grid at fixed times

<img src="bilder/en/32-feed-in.png" width="420" alt="Feed-in">

1. Choose **start** and **end**, then the **power** and the **state of charge** at which it stops.
2. Tap the **months** in which it should feed in (default May to August).
3. First **Observe**, then **Active**. With a fixed feed-in tariff this earns nothing.

> Both parts pause while charge & hold or another automation is running. If an own target is already set under "Self-consumption", they
> wait as well and report it once after 10 minutes (from package 1.79.5). If Home Assistant fails, the set value stays in the inverter;
> "Automatic" under "Self-consumption" takes it back. Feed-in and absorbing a peak have not run on a real system yet
> ([details](../fronius-gen24/README.en.md#what-the-blueprints-do)).

**Full charge**

- Stages **Off / Remind / Active**. The line below: "last full 5 days ago (11/24) · due from 12/08".
  Right after setting it up it says "not known yet – counting from now"; within 10 minutes the guard enters the current
  time and counts from then. No restart is needed for this.
- If the battery has not been full for longer than set (default 14 days), "Remind" sends a notification; "Active"
  charges it from the grid to 100 % at night – at low power, only 500 W (adjustable) once the voltage of the highest cell gets
  high (or via "gentle grid charging") – and then restores target, power and duration of the battery control.
- **With 2.0 and another inverter** (from battery control 0.65.0 and 2.0.0b27): if 2.0 cannot do the full charge itself with your
  inverter, "Active" only sends a notification too. The line then starts with "reminds only, does not charge". Only admins see this.
  If the stage was "Off", the question before "Active" still mentions charging from the grid.
- Why: the BMS SOC is most accurate after a full charge. Details in the [Fronius guide](../fronius-gen24/README.en.md).

**Follow-down reserve** – for winter with little PV

- Stages **Off / Observe / Active**, plus **start value** (e.g. 40 %) and **lower limit** (e.g. 5 %).
- Down to the start value the battery discharges normally, below it no longer. When the BMS's own consumption lowers the
  state of charge (measured on one HVS: about 3 points a day, probably less on an HVM), HA lowers the backup reserve step by step – always just above the state
  of charge. Otherwise the inverter would recharge from the grid a good 2 points below the reserve.
- The card shows e.g. "holding at 34 % (start 40 %) · since Sat, 11/28 · ~10 days left until 5 %". When PV charges the
  battery above the start value, it shows "ready" again.
- **After switching on or setting the start value higher** it takes 10 to 15 minutes until the reserve rises. Until then the battery
  still discharges. If it is already below the start value by then, it is held at the current state of charge.
- **If the battery keeps discharging anyway** (from 1.62.0, stage "Active"), you get a notification in the sidebar, and the card
  shows "reserve did not hold" for 24 hours. It appears when the state of charge falls much faster below the reserve than the BMS's
  own consumption explains, usually after half an hour to an hour. The reserve is still lowered further. What to check is in
  [Troubleshooting](#troubleshooting).
- Paused during charge & hold, the discharge brake, the calibration aid and "Charge from grid". While the reserve holds, the battery never runs
  empty – the BMS does not calibrate at the bottom. Which setting triggers the recharge differs between systems: use
  "Observe" and a test first ([Fronius guide](../fronius-gen24/README.en.md)).
- **Other inverters:** developed on a Fronius GEN24, never tested on others. **Do not set it to "Active" on Sungrow, SMA or
  GoodWe:** a Sungrow recharges from the grid as soon as the state of charge is below the reserve, and SMA and GoodWe do not
  intend the reserve for continuous writing (flash memory). More in the blueprint's description.
- **Backup power:** on a Fronius GEN24 probably only with backup power set up (PV Point or Full Backup). On one system
  without backup power the inverter did not hold the backup reserve, the battery discharged below it. Observed on one
  system, not proven. The same then applies to the discharge brake.
- **If the inverter does not accept the value** (from 1.62.6), the automation retries every 5 minutes for 30 minutes,
  then once an hour, and the card shows "inverter has not accepted the reserve since …". A changed setting or a restart
  retries at once. It never stops completely: if the reserve stayed put, the inverter could recharge from the grid.
  Before, it always retried every 5 minutes. For inverters that store the reserve in flash, the warning above still
  applies.

**Charge brake**

- Stages **Off / Observe / Active**. When the highest cell reaches the start value while charging (default 3.45 V), HA
  lowers the PV charging power in 20 % steps (never below "Min. power") and releases it below "Release below".
  If the cell does not drop that far, it only releases once the battery has not charged for 10 minutes (from 1.74.0; before, a
  cloud or a state of charge of 99.5 % was enough).
- In "Observe" it only writes to the logbook what it would do. "Recent interventions" at the bottom lists the entries.

**Charge limit** (from 1.53.0)

- Stages **Off / Observe / Active**. The battery charges from PV at most with "At most" (default 5 kW) – from "From SOC"
  (default 80 %) or, with "Always limit", at any state of charge. What it does not take above that goes to the grid.
- For this, HA sets the inverter to "PV charge limit" as soon as the battery charges close to the limit, and back to
  "auto" when it has not charged for 2 minutes. The charge brake takes precedence and hands back to the limit afterwards.
- While it is limiting, the status says "limiting to 5 kW right now" and the header "Charging is limited". When charging
  from the grid, the grid charging power applies, not the limit. Details in the Fronius guide.
- **Limit per tower** (from 1.63.0, only shown with several towers): when on, "At most" applies per tower – the automation
  multiplies it by the number of towers (byd_hvs sensor "Towers", one tower without a valid value). Below it the card
  shows what one tower alone gets at most, e.g. "One tower alone gets up to 6.0 kW (≈ 0.94 C) at the end of charging":
  at the end of charging one tower often drops off the link before the other, which then gets the whole power. Needs
  the blueprint from 1.63.0. The switch only appears once the "Towers" sensor reports more than one tower – if it is
  disabled, enable it under Settings → Devices & services → BYD.

**Gentle grid charging**

- The charge brake only works in "Automatic". When charging from the grid, gentle grid charging lowers the grid charging
  power instead, in two steps as soon as the highest cell rises near the end (default from 3.40 V to 1.2 kW, from
  3.41 V to 0.6 kW). The step reached applies until the end of the charge; the power of the battery control stays as it
  was for the next charge.
- During the charge the card shows e.g. "lowering grid charging to 600 W (step 2)". In "Observe" the logbook only says
  how far it would lower.
- Whether this helps the cells is not proven yet; charging takes a little longer. Details in the [Fronius guide](../fronius-gen24/README.en.md).
- **Power per tower** (from 1.63.0, fine settings, only shown with several towers): when on, the stage powers apply per
  tower (times the number of towers, as with the charge limit); the hint below says what one tower alone gets at the end
  of charging. Needs the blueprint from 1.63.0.

**Calibration aid**

- At night, at a low SOC, it limits discharging to a few hundred watts so the BMS can do its SOC fine calibration. It
  helps the calibration happen; it cannot force it.
- It pauses during charge & hold.
- If the inverter does not accept the discharge power for 10 minutes, it reports this once (from package 1.79.5). That run does not count.
- "last calibrated per BMS …" appears once the BMS log (step 8) is set up.

**Discharge brake**

- For a battery with a weak cell: if the lowest cell falls below the threshold at the end of discharging (default
  3.00 V), HA raises the backup reserve to the current state of charge. The battery stops discharging and the house
  takes the rest from the grid – otherwise the load would pull the weak cell down to ≈ 2.85 V.
- Released once the state of charge is 3 points above the set reserve again, immediately in a power outage. It never writes the reserve while charge
  & hold is running.
- If you change the backup reserve while it is holding, your value becomes the new starting point. If the cell is too low again, it brakes again after
  1 to 11 minutes (from package 1.79.6, before only after the next charge). If you want to keep discharging, set the stage to "Off" or "Observe".
- Every 14 days the battery may run down to empty once so the BMS can calibrate at the bottom (needs the "SOC jump at
  empty" sensor of the companion integration 0.3.0 or later).
- The card shows "holding the battery: backup reserve … (before …)" while it is active. "Observe" first.

---

# Part 3

## After every update

From package 1.35.2 and companion integration 0.10.2 on, every release text starts with **one line** in German and
English. It says what to do after the update:

| first line | what to do |
|---|---|
| **After the update: nothing to do** | Reload the page. If Battery cells still shows the old version at the very bottom of "Battery info": Ctrl+F5 (Mac: Cmd+Shift+R, Safari: Option+Cmd+R), otherwise clear the browser cache; app: Settings → Companion app → Troubleshooting → *Reset frontend cache*. Done. |
| **After the update: press "Update blueprints"** | As an admin, in the battery control card "Blueprints older than the package" → **Show** → **Update** ([how to](#updating-blueprints-in-the-card)). |
| **After the update: press "Create helpers"** | As an admin, in the battery control card "Helpers of the package missing" → **Show** → **Create** ([how to](#creating-helpers-in-the-card)). If your helpers come from the YAML file: copy the file again and restart. |
| **After the update: restart HA** | Settings → System → ⏻ top right → **Restart Home Assistant**. Mostly for the companion integration. |

If an update needs more than one, the line names all steps. The release texts are on GitHub under **Releases**
([cards](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/releases),
[companion integration](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration/releases)). What you copied by hand
(scripts, YAML files) is not renewed by any update – see the table in the next section.

## Updates: cards arrive by themselves, blueprints and helpers do not

The Marketplace (formerly HACS) only updates what it installed itself. Everything you added by hand stays on the old
version until you renew it yourself.

| Part | comes with the update? | how to bring it up to date |
|---|---|---|
| **Cards** (this package) | yes | Install the update in the Marketplace, then reload the page – the Marketplace changes the address of the resource, that is usually enough. Entered by hand: raise the number after `?v=` in the resource. If the old version still shows: see troubleshooting "New feature missing after an update". Your card settings stay. |
| **Companion integration** | yes, as its own update | Install the update in the Marketplace, then restart Home Assistant. |
| **Blueprints** | **no** – the card offers it | With the **battery control** card (from 0.27.0): if a blueprint in Home Assistant is older than in the package, it shows admins "Blueprints older than the package" → **Show** → **Update** – see [Updating blueprints in the card](#updating-blueprints-in-the-card). Without the card as before: imported via a link: Settings → Automations & scenes → Blueprints ([↗ open](https://my.home-assistant.io/redirect/blueprints/)) → ⋮ next to the blueprint → **Re-import blueprint**. Copied by hand: copy the file again (overwrite), then Developer tools → YAML → reload "Automations". The automations keep their inputs. |
| **Helpers** (`helfer/byd_akku_zellen.yaml`, `fronius-gen24/akku_steuerung_helfer_en.yaml`) | **no** – the card offers it | Helpers of the battery control: if one is missing, the **battery control** card (from 0.28.0) shows admins "Helpers of the package missing" → **Show** → **Create** – see [Creating helpers in the card](#creating-helpers-in-the-card). If your helpers come from the YAML file, stay with the file: copy it to `/config/packages/` again → check the configuration → restart Home Assistant. Existing values stay. |
| **Scripts** (importer; archive and BMS log only without the companion integration) | **no** | Copy the file again. |

Whether a version needs new blueprints or helpers is said in the first line of its release text – see
[After every update](#after-every-update).

**Imported or copied?** A blueprint imported via the link is stored under `blueprints/automation/jdeixi/` and can be
re-imported. One copied by hand lies where you put it (in this guide `blueprints/automation/ha-byd-hvs-hvm-logger/`)
and has no source – "Re-import blueprint" does not work for it. Stick to **one** way: if you copied the files and later
use an import link, you have the blueprint twice, and your existing automations stay on the old one.

### Updating blueprints in the card

From package 1.33.0 every blueprint carries its **version**: the package version in which it last changed (in the file
header, e.g. `author: ha-byd-hvs-hvm-logger 1.30.0`). The battery control card (from 0.27.0) knows the versions of the
installed package and compares them with the blueprints in Home Assistant – for admins only, at most every 10 minutes.

1. If a blueprint is older, the card shows the line **"Blueprints older than the package: 3."** – at the very top of
   the "Control" page, otherwise above the mode buttons. ✕ hides it until a package brings newer blueprints again.
2. **Show** lists every affected blueprint: file, "Version old → new" and the automation that uses it. Untick a
   blueprint to leave it as it is.
3. **Update** overwrites the selected files with the version from the package – no matter whether imported or copied
   by hand, and in the language that is there (`…_en.yaml` stays English).

<img src="bilder/en/36-update-blueprints.png" width="420" alt="Update blueprints dialog with three blueprints">

What you need to know:

- **The files are overwritten, there is no undo.** Your own changes in the blueprint are lost, comments too (Home
  Assistant writes the file in its own notation). The inputs in your automations stay. To be safe, make a backup first.
- **Home Assistant immediately restarts the automations for which something changes** – without a restart of Home
  Assistant. A sequence that is running there is cancelled. That is why the card asks back when the battery is not on
  "Automatic" or charge & hold, the full-charge guard, one of the brakes, the calibration aid, capping peaks, feed-in or
  (from 1.79.0) the charge limit is intervening. Automations for which
  nothing changes keep running undisturbed.
- **"Version unknown":** blueprints from a package before 1.33.0 carry no version yet. After updating to 1.33.0 all of
  them are therefore listed once – also those whose content is already current. Update once, then the display is right.
- The card only touches blueprints of this package (file name and `author` line must match), in whatever folder.
  It does not create blueprints that do not exist in Home Assistant yet – import those as before.
- The new versions are in the file `ha-byd-hvs-hvm-logger-blueprints.js`, which is installed with the cards; the card
  loads it only when updating, from your own Home Assistant, not from the internet. If you copy the cards by hand:
  copy this file too.
- **With 2.0 (BYD HVS/HVM Manager, from 1.74.0):** the list only names blueprints that an automation which is **switched on**
  uses. What 2.0 has already taken over needs no new version.
- Switch it off: `blueprints: false` in the card. In `layout: now` the line does not appear.
- The card does not update scripts – for those the table above applies. It creates missing helpers, see the next
  section.

### Creating helpers in the card

The battery control needs helpers (mode, power, target, the stages of the functions …). So far they only came from the
file `fronius-gen24/akku_steuerung_helfer_en.yaml` – copy, check, restart, and again with every version that brings new
helpers. From battery control card 0.28.0 (package 1.33.0) the card can create them: the same 66 helpers with the same
entity IDs, limits and defaults as in the file (one of them only once you turn on "Cap peaks without web access") – just as if you had created them yourself under Settings → Devices &
services → Helpers. Admins only.

1. If a helper of the package is missing, the card shows the line **"Helpers of the package missing: 65."** (that many
   on a fresh installation) – at the very top of the "Control" page, otherwise above the mode buttons. ✕ hides it until
   another helper is missing.
2. **Show** lists the missing helpers with name and entity ID. Without a tick a helper is not created.
3. **Create** creates the selected ones, one after the other. It takes a few seconds, no restart is needed. The card
   shows the new functions as soon as the window is closed. From package 1.79.0 new helpers are named in the language of
   the card (all twelve), before that only in German or English; existing ones keep their name.
4. From package 1.39.0 the new helpers go into the **category "BYD battery"** – under Settings → Devices & services →
   Helpers they are then grouped together. If helpers of the package are already in a category (even renamed), the new
   ones go there; an existing "BYD battery" category is used, otherwise it is created. If that fails, the helpers are
   still there, just without a category (the window then does not name one).

<img src="bilder/en/37-create-helpers.png" width="420" alt="Create helpers dialog with the list of missing helpers">

What you need to know:

- **Every new helper starts with the package default:** all stages on "Off" (`Aus`), the mode on "Automatic"
  (`Automatik`), switches off, numbers on the value from the file. Nothing is switched on by this. Exception from
  package 1.43.3: the **target state of charge** starts at 100 % instead of the lowest value 10 % – otherwise "Charge from
  grid" would end right away because the target would already be reached. If Home Assistant still knows an old value
  above 10 %, that one stays. For "Discharge" set the target below the state of charge before starting.
- **What the card offers:** all helpers of the package that do not exist in Home Assistant – including those for
  functions you do not use (yet); without a tick they stay away. A helper whose job is done by a helper of your own in
  the card (for example `power_entity: input_number.my_power`) is not offered.
- **Names:** in the language of the card (all twelve, from package 1.79.0; before that, German or English). The entity IDs and the
  option values are the same in every language.
- **If the automations already exist,** they notice the new helpers at once. The battery control automation sets the
  inverter to "Automatic" once when the mode helper is created – the window says so. If the battery is not on
  "Automatic" or something is intervening (charge & hold, full charge, a brake …), the card asks first.
- **Switching from the YAML file** (file removed from `/config/packages/`, Home Assistant restarted, then created in the
  card): numbers, texts and times get their last value back as long as Home Assistant still knows it (a few days; the
  window says "Existed before"). Stages, mode and switches start at "Off" and "Automatic" – set the stages again
  afterwards. Four numbers with a default of their own in the file (full charge every … days; start, release and
  minimum power of the charge brake) are back at that default. **Then restart Home Assistant once** – the window says
  so: automations that trigger at a time taken from one of these helpers (end of grid charging, "hold until") will
  not do so otherwise. You do not have to switch, the file keeps working.
- **Do not mix:** if your helpers come from the YAML file, keep copying the file when new helpers arrive (the window
  points this out). If you create the missing ones in the card instead and copy the file again later, the file wins
  and the values stay – but Home Assistant writes one error line per duplicate helper to the log at every start
  ("does not generate unique IDs"). To clean up: delete the duplicates under Settings → Devices & services → Helpers
  and restart Home Assistant right away (until then the helper is missing).
- **Disabled helpers** are not created (Home Assistant would assign an ID ending in "_2"). They are listed with the
  note to enable the helper again.
- The card only creates helpers – no sensors, no automations. It does not change or delete any existing helper. You
  can delete the created ones at any time under Settings → Devices & services → Helpers.
- Switch it off: `helpers: false` in the card. In `layout: now` the line does not appear.

### Setup in the card

The card only sets helpers; at the inverter nothing switches until an automation from the package's blueprint does it.
From battery control card 0.30.0 (package 1.33.0) the card creates the automations of the two basic functions itself:
**battery control** (charge from the grid – the basis for the rest) and **charge & hold**. From battery control card
0.41.0 (package 1.53.0) also the one for the **charge limit** (highest charging power from PV). Admins only. With
the "BYD HVS/HVM Manager" integration (2.0) there is no setup from battery control card 0.41.1 (package 1.53.1)
– there 2.0 controls the functions by itself.

1. If one of these automations is missing, the card shows the line **"Setup: the automation is missing for …"** – in
   the same place as "Helpers of the package missing". It only appears once the helpers exist and fronius_modbus is set
   up (the card looks for a select with the options `auto` and `charge_from_grid`). The line only names the charge
   limit once its stage is not "Off" – in the window it is always listed, but on "Off" it is not preselected (one tick
   is enough).
2. **Show** → step 1 lists what already exists and what is missing. What exists is not offered – not even when the
   automation is switched off, unavailable or disabled.
3. Step 2: the entities of the inverter – storage control mode, grid charging power, grid discharging power, for
   charge & hold the backup reserve, for the charge limit the PV charge limit, for both optionally a backup sensor.
   The card suggests what it recognises from the
   fronius_modbus integration. **Please check** – below a select the card names the automations that already use the
   entity.
4. Step 3: the preview – which blueprint file is created (if it is missing: under `blueprints/automation/jdeixi/`,
   where the import link puts it too), which automation, with which entities. Home Assistant resolves the blueprint as
   a trial. Nothing has been changed up to here.
5. **Create.** The automation for **battery control is created switched off** – until then the mode buttons only
   change the helper. **Switch on …** is a separate step with a confirmation that shows what the storage control mode
   is on right now. If the battery mode is on "Automatic" and the inverter is on charging from the grid or discharging
   to the grid, the automation sets it back to `auto` within 5 minutes. The automation for **charge & hold** is ready
   at once but does nothing as long as charge & hold is off. The automation for the **charge limit** is created
   switched on: on "Off" it does nothing, on "Observe" it only writes to the logbook, and it only writes to the
   inverter on "Active".

<img src="bilder/en/39-setup.png" width="420" alt="Window &quot;Setup&quot;, step 3: the preview">

What you need to know:

- **The card does not touch anything that exists:** no automation, no helper, no foreign blueprint file. If a file that
  does not come from the package lies at the target, it creates nothing.
- **Two automations for the same function** (from package 1.44.0): if you also created one by hand from the same
  blueprint and leave both on, two automations switch the same things. The card then shows the line **"Battery control:
  2 automations are on at the same time (…)"** with the button **Automations** (to the list in Home Assistant) – turn one
  of them off or delete it. Only automations on the same helper count: a second battery control for a second inverter
  with its own mode helper does not. ✕ hides the line until another one is added.
- **When it creates nothing** (the window names the reason): helpers are missing (button "Create helpers …"), the
  blueprint file is older than the package (button "Update blueprints …"), the battery mode is not on "Automatic",
  charge & hold is running, the helper "reserve before" is still filled or an intervention marker is on; for the charge
  limit: it is on "Active" or its marker says it is limiting right now. A new automation would clean up such leftovers
  at once – and write to the inverter while doing so. For the same reasons the card removes nothing.
- **Card and automation use the same helpers:** if the card has its own helpers (e.g.
  `power_entity: input_number.my_power`), the card enters them in the automation.
- **Language:** a card running in German uses the German blueprints, in any other language the English ones (`…_en.yaml`).
- **Remove everything again …** (on the last page) deletes only the automations the assistant created – under the same
  conditions as creating. Helpers and blueprint files stay. You can also delete the automations under Settings →
  Automations & scenes (with 2.0 from 0.41.1 only there – the window does not exist then).
- **All other automations** (full charge, brakes, schedule …) are created from their blueprints as before
  ([step 9](#9-fronius-gen24-optional)). The assistant does not replace the tests at the system.
- Switch it off: `setup: false` in the card. In `layout: now` the line does not appear.

## HA Container or Core (without add-ons)

The package also runs with Home Assistant **Container** (Docker) and **Core**. Only two things differ: how files get
to `/config`, and what is missing without add-ons.

- **Cards and companion integration:** via the Marketplace as in [step 3](#3-install-the-cards) (before 2026.11:
  HACS). No file has to be copied for this.
- **Helpers and the two basic automations** (battery control, charge & hold) are created by the card, see
  [step 9](#9-fronius-gen24-optional). The other blueprints come in with the **↗ import** links. No copying, no restart.
- **Never copy blueprints to `/config/packages/`.** Only YAML packages belong there (helpers, sensors, parts with a
  script). A blueprint there causes a configuration error. Blueprints live under `/config/blueprints/automation/`;
  the import link or the card puts them there.
- **Files to `/config`** (only for the way without the companion integration, or for the helper file): `/config` in the
  container is the folder on the host that `docker-compose.yml` mounts under `volumes` (e.g. `./config:/config`). Copy
  into it – with the file manager, `scp` or the NAS share. With Core it is Home Assistant's configuration folder. Then
  check the configuration and restart, as in the step concerned.
- **Without add-ons** there is no File editor, no Studio Code Server and no Samba: edit files on the host. There is no
  **Network storage** menu either. For the daily logs, mount the share on the host and give it to the container as a
  volume ([step 7](#7-older-data-and-daily-archive-optional), item daily logs).
- **Scripts** (daily archive and BMS log, only without the companion integration) run with the Python inside the
  container, as on HA OS. With the companion integration they are not needed.
- **Everything else** (cards, integration, control, alerts) works as on HA OS.

## Remove everything

Best in this order. Each step also works on its own.

1. **Shut down the battery control first** (only with the Fronius part): in the card set the mode to **"Automatik"**,
   charge & hold off, all stages (brakes, schedule, peak loads …) to "Off". Wait until the inverter's storage control
   mode is `auto` and the backup reserve has its usual value (with "Cap peaks without web access" at least four
   minutes). Otherwise the inverter stays the way the last automation
   left it.
2. **Delete the automations:** Settings → Automations & scenes → every automation made from
   a blueprint of the package → ⋮ → **Delete**. The ones from the setup can also be deleted by the card ("Remove
   everything again …" in the [setup](#setup-in-the-card) window).
3. **Delete the blueprints:** Settings → Automations & scenes → Blueprints ([↗ open](https://my.home-assistant.io/redirect/blueprints/)) → ⋮ →
   **Delete blueprint**. This only works once no automation uses it.
4. **Helpers:** delete the ones the card created under Settings → Devices & services → Helpers
   ([↗ open](https://my.home-assistant.io/redirect/helpers/)). From YAML files (`akku_steuerung_helfer_en.yaml`, `byd_akku_zellen.yaml`): delete the file
   from `/config/packages/`. The same for `byd_bmslog.yaml` and the archive file, if installed, and their scripts under
   `/config/scripts/`. Then restart Home Assistant.
5. **Cards:** take them off the dashboards and delete the "BYD Akku" dashboard (Settings → Dashboards). Then in the
   Marketplace "HA BYD HVS/HVM Logger – Karten" → ⋮ → **Remove**. The Marketplace removes the resource itself.
   Installed by hand: delete the resource (Settings → Dashboards → ⋮ → Resources) and the folder
   `/config/www/ha-byd-hvs-hvm-logger/`.
6. **Companion integration:** Settings → Devices & services → "BYD HVS/HVM Logger" → ⋮ → **Delete**. Then remove it
   in the Marketplace and restart Home Assistant.
7. **What stays:**
   - the integration's data in `/config/byd_hvs_logger/` (daily archive, BMS log) and, if written by the script,
     `/config/byd_bmslog.db`. Delete them when you no longer need them. Daily logs in a folder of their own stay there.
   - the long-term statistics in Home Assistant, including those from the data import. For the four key-figure sensors,
     Developer tools → Statistics offers to delete them once the sensors are gone.
   - byd_hvs and fronius_modbus: separate integrations, they stay.

## Troubleshooting

With the companion integration from 0.8.0, Home Assistant shows under **Settings → Repairs** by itself when byd_hvs
is not set up, the module sensors are missing or the balancing sensor is disabled – each with the way to fix it.
For a question in a forum or on GitHub: Settings → Devices & services → BYD HVS/HVM Logger → ⋮ → **Download
diagnostics**. The file contains no serial number, no address and no folders.

| Problem | Solution |
|---|---|
| Card says "No cell data" | From package 1.30.0 the card says what is missing: byd_hvs is not set up; or the module sensors are missing – then turn on the byd_hvs option **Aggregate cell data per module** (step 2); or the sensors exist and deliver nothing right now (battery reachable? After a restart wait a few minutes). |
| Tiles at the top (SOC, power, voltage, temperature, health) stay empty, the cells are there | From package 1.56.0 Battery cells also finds the byd_hvs sensors under a different entity ID (e.g. `sensor.byd_battery_…_byd_state_of_charge` or with `_2` at the end – some versions of byd_hvs or Home Assistant create them like that) and tells admins below the tiles what is missing. *Disabled*: Settings → Devices & services → byd_hvs → Entities → enable. If the sensors are named completely differently, set them in the card: `entities: { soc: sensor.…, power: sensor.… }` – keys `soc`, `power`, `voltage`, `temp_min`, `temp_max`, `soh`. What the card uses is shown in the **Package** window under "Sensors from byd_hvs" ([Package](#package)). It does not look for the module sensors under other IDs: if they are named differently, set `prefix:` or `towers:` / `modules:`. From package 1.57.0 **Battery balance** (state of charge, health, BMU counters, type, modules, towers) and **Battery control** (state of charge, health, type, modules, towers) search the same way; if the state of charge is missing, they tell admins why. Named completely differently: `soc:` in Battery balance, `soc_entity:` in Battery control. The setup in Battery control creates new automations with the sensor it found; existing ones keep their "State of charge" input – change it there by hand (Settings → Automations & scenes). |
| Discharge brake, balancing hold, weekly report or early warning cannot find a sensor; it is called e.g. `sensor.basement_byd_hvs_hvm_logger_…` | An area was chosen when the companion integration was added (step 3), so Home Assistant put its name in front. Either select the sensor under its new name in the automation. Or bring back the old name: Settings → Devices & services → BYD HVS/HVM Logger → Entities → click the sensor → ⚙ → Entity ID, and delete the area name at the start. History and statistics are kept. |
| "Balancing unknown" | Enable the sensor "Tower 1 Balancing Status", one per tower (step 2). The battery info names the missing sensor for admins and links to byd_hvs. |
| "Configuration error: custom element doesn't exist" | First reload the page or reset the app's frontend cache. If that does not help, check the resource: Settings → Dashboards → ⋮ → **Resources** ([↗ open](https://my.home-assistant.io/redirect/lovelace_resources/)). It must list `/local/community/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js` (JavaScript module); with HACS the address starts with `/hacsfiles/` instead of `/local/community/`. If it is missing: "Add resource" with exactly this address. If you keep your resources in YAML, add it there yourself. |
| A blueprint is listed twice | Copied by hand once and imported via a link once (folder `jdeixi/`). Stick to one way and delete the other blueprint as soon as no automation uses it – see [Updates](#updates-cards-arrive-by-themselves-blueprints-and-helpers-do-not). |
| A blueprint or helper is still the old one after an update | The Marketplace only updates the cards. Blueprints: in the battery control card "Blueprints older than the package" → Show → Update ([how to](#updating-blueprints-in-the-card)). Helpers: the battery control card creates missing ones ([how to](#creating-helpers-in-the-card)); with the YAML file by hand – see [Updates](#updates-cards-arrive-by-themselves-blueprints-and-helpers-do-not). |
| The battery control shows "… 2 automations are on at the same time …" or a function "Several automations on – switching twice" | Two automations from the same blueprint are on (e.g. one created by the assistant and one by hand) and switch the same things twice. Turn one off or delete it: button **Automations** or Settings → Automations & scenes. |
| The battery control shows "Setup: the automation is missing for …" | As an admin: **Show** and follow the three steps ([Setup in the card](#setup-in-the-card)). If the window says "missing – not possible right now", it names the reason (helpers missing, blueprint older than the package, battery mode not on "Automatic" …). |
| The mode buttons change nothing at the inverter | The automation for battery control is missing or switched off. Card created it: open **Show** in the line "Setup: the automation … is still switched off" → **Switch on …**. Otherwise Settings → Automations & scenes. |
| Notification "Battery control – warning: right after the correction the storage control mode was back at …" or "corrected" every 5 minutes | Usually a second program is writing to the inverter via Modbus, e.g. another Modbus tool, the charge power limit of the BYD-Logger or evcc. Only one of them may control the storage: switch the other one off. The fronius_modbus log gives hints (Settings → System → Logs). The hint exists from package 1.47.0 (update the blueprint). |
| Notification "discharging has been blocked for 6 hours" | Someone or something outside the package blocked discharging, or the block remained after a crash. Not intended: "Reset" in the card, or set the storage control mode to "auto" in fronius_modbus. Intended, e.g. while the car is charging: nothing to do. With "Manual mode" there is no message. From package 1.79.5 (update the blueprint). |
| The battery control shows "Helpers of the package missing" | As an admin: **Show** → **Create** ([Creating helpers in the card](#creating-helpers-in-the-card)). If your helpers come from the YAML file: copy the file from the package again and restart. Not wanted: ✕ or `helpers: false`. If the window says "already exists but is disabled": enable the helper again under Settings → Devices & services → Entities. |
| "The package's blueprint file could not be loaded" | `ha-byd-hvs-hvm-logger-blueprints.js` is missing next to the card. Via the Marketplace: download the package again. Copied by hand: copy all files from `dist/`, including this one. Then press "Update" again. |
| New feature missing after an update | Which version the browser runs is shown at the very bottom of "Battery info" in Battery cells ("Battery cells 0.36.0 · Package 1.49.0"; if the line is missing altogether, the card is older than 0.36.0). If it is old: reload the page, then Ctrl+F5 (Mac: Cmd+Shift+R, Safari: Option+Cmd+R); if that does not help, clear the browser cache ("cached images and files") or reset the frontend cache in the app. Resource entered by hand: raise the number after `?v=` – under the same address the browser kept the old version in a test even past Ctrl+F5. From package 1.49.0 on, Battery cells shows a yellow hint itself when the server already has a newer package version, and fetches it at the same time – then a normal reload is enough (only when the package is loaded through its single resource). From package 1.55.0 on, the **"Package"** button in Battery cells shows every card with its version in the browser and on the server; if it says "loaded more than once", the package is added twice – delete the extra entry in the resources. |
| Values update rarely | Polling interval too long (byd_hvs default 600 s) – choose 30–60 s with "⏱ Polling" (companion integration) or in the byd_hvs options. |
| "Lag" stays at "learning 0/100", shows "polled too rarely" or "reading too slow" | The battery values arrive too rarely, so the sensor learns nothing. The limit is 80 s; up to companion integration 1.4.1 it was 25 s ([more](#polling-for-the-module-lag)). Update the companion integration and set "⏱ Polling" in the card to 20 to 60 s. If it is already there: it only learns from current steps of 2 A or more at 30–90 % SOC, which takes days. |
| byd_hvs is "unavailable" now and then | A few times a day for about 20 to 40 seconds is normal from byd_hvs 0.9.0 on, after every failed poll with a polling interval of 30 seconds. With the default of 600 seconds it takes a little over 10 minutes ([what the automations do then](../fronius-gen24/README.en.md#if-the-byd-sensors-drop-out-briefly)). More often: the BMU accepts only one connection, so close Be Connect or a logger on a PC. |
| byd_hvs no longer reaches the battery at all (log: "Timeout polling BYD HVS …", during setup "Timeout connecting to the BYD battery"), although it answers a ping | First close Be Connect and every logger, check the address and wait a few minutes. If that changes nothing, restarting the battery can help: in one reported case only that did. Switch it off and on again exactly as the manual of your battery describes. While it is off, it does not supply backup power either. |
| Trend is empty | The key-figure sensors (step 5) collect from the moment they exist; older data with the data import (step 7). If `sensor.akku_schwachste_zelle_abweichung` does not exist at all: set up the companion integration from 0.9.0, or do step 5. If it is "unavailable" and Settings → Repairs shows "Key-figure sensors no longer deliver values": delete the sensor as described there. If the byd_hvs sensors "Modules" or "Towers" are disabled: enable them (the companion integration from 1.0.1 works without them and lists them under Repairs). |
| Data import: "This sensor has no long-term statistics yet" | The sensor must run for one full hour. Then read the files again. |
| Data import: the check does not match | Are the sensor, the column and the time zone of the files right? If the sensor shows something else than the file (e.g. only part of the PV), do not import it. |
| Data import was interrupted | Open the card again, press "Undo" under "Earlier imports" and start again. |
| "Play back a day" only 10 days | Set up the daily archive (step 7) and the companion integration (step 3). |
| Notification "Battery daily archive failed" | Read the text. "No module sensors" (Keine Modul-Sensoren): turn on the byd_hvs option **Aggregate cell data per module** (step 2). "The Home Assistant recorder is not running" (Der Recorder von Home Assistant läuft nicht): `recorder:` is turned off in `configuration.yaml` or the recorder does not start (Settings → System → Logs). With companion integration 1.0.0 or later SQLite, MariaDB/MySQL and PostgreSQL work; "nur mit der Standard-Datenbank SQLite möglich" (up to 0.11.0) or "nur SQLite wird unterstützt" (package script): update the companion integration to 1.0.0 and set "Write daily archive by" = Integration. Then press "Write daily archive now" (companion integration); on success the notification disappears. |
| Min/max colours missing | "⇕ Scale" → *Min/max per cell* → Today or 24 h. The choice is per device. |
| "BMS log" button missing | It comes with the companion integration (step 3). Both steps are needed: install it and add it under Devices & services; then reload the page. If it is not offered under "Add integration", restart Home Assistant once. From integration 0.2.0 it reads the log itself, the `bmslog` package (step 8) is then not needed. From 1.29.0 the battery info says so itself: yellow note at the bottom, admins only. |
| Battery info: note "Battery control … not switched on" | New view: the battery control helpers exist, but the battery card has no `control:`. Either add `control:` (see "What appears when" under [Everything in one view](#everything-in-one-view-new--classic)) or tell the card with `control: false` that you do not want the control here – then the note disappears. |
| New view: no battery control, no "Control" tab | The line `type: custom:reiter-neo-card` alone does not show them, not even after updates. Set up the Fronius part (step 9), then add `control:` and the `akku-steuerung-neo-card` tab – see "What appears when" under [Everything in one view](#everything-in-one-view-new--classic). If `control:` is already there and helpers are missing, battery control from 0.25.0 shows a yellow box at the top listing them. Added anew via "Add card", "Tabs Neo" ("Reiter Neo" before 1.36.0) fills in both itself from 1.29.0 if the helpers exist. From 1.43.0 easier: Edit card → tick "Control" under "Tabs". |
| BMS log: "No event list found" | The `bmslog` package has `--json-out /config/byd_hvs_logger/bmslog/ereignisse.json` on the sensor – is the file up to date? Then wait an hour or update the sensor. |
| Charge & hold: notification "Warning: the backup reserve was not set to … %" | The battery is then not held or, after the target was lowered, held too high; the notification says which. With a value above 95 % the inverter may not accept it: with the blueprint from package 1.30.0 this only happens if the "Highest backup reserve" was raised – set it back to 95 %. With an older blueprint: import it again. Otherwise check the web access of fronius_modbus (user/password) and whether the inverter can be reached. The automation retries every 15 minutes. If the notification says "Then change the target once more" (from 1.79.0, without grid charging or if only a few points are missing), it does not: change the target once more yourself. |
| Charge & hold: notification "The state of charge cannot be read …" (from 1.79.0) | It waited 3 minutes for the state of charge. At the start nothing is held then: start again once it is back. If a higher backup reserve was still set from holding before, it puts it back at once (from 1.79.1). Otherwise the notification says what applies. If it comes often: check the state-of-charge sensor in the automation, preferably use that of the inverter. |
| Charge & hold: notification "The start was interrupted …" (from 1.79.0) | Home Assistant or the automations were reloaded while the start was waiting for the state of charge. From 1.80.4 it also appears if one of your own actions fails at the start (see the log). The battery is not held: start again. |
| "Follow-down reserve": logbook "Warning: the memo was damaged …" (from 1.80.4) | The helper `input_text.akku_reserve_merker` was probably changed by hand. The automation has cleared it and keeps running. It no longer knows the previous reserve: set it by hand after switching off. |
| Notification "Battery daily archive failed": "Ladestand fehlt …" or "Leistung fehlt im Tagesarchiv" (state of charge or power missing, from companion integration 1.6.4) | The byd_hvs sensor named there does not exist, is disabled or cannot be identified clearly. Look it up in Home Assistant under Devices & services at the byd_hvs entry and enable it. The cell values of that day are saved. If the values appear within the next 9 days, the integration writes the day again. What was never recorded before enabling stays missing. |
| Notification "Battery daily archive failed": "index.json …" not readable or missing (from companion integration 1.6.4) | The index of the archive is damaged. The days themselves are still there, and nothing is overwritten. Restore the file `/config/byd_hvs_logger/archiv/index.json` from a Home Assistant backup, then press "Write daily archive now". If the notification appears only once, the file could not be read for a moment: nothing to do. |
| Charge & hold: button grey, "Backup reserve not found" | fronius_modbus needs web access (user/password of the Fronius web interface); only then does the backup reserve number exist. Under 2.0 with another inverter it reads "Not possible with SMA" from 1.69.0 (without admin rights and without fronius_modbus: "Backup reserve not found – Charge & hold does not switch"). |
| fronius_modbus: "Login failed for the selected Web API role", although the password is right | Very likely the GEN24 firmware is too old (reported with 1.37.6-1): update to 1.40.7-1 or later, set the password again in the inverter's web interface, restart the inverter and Home Assistant, then log in again. More on this, also on 1.42.9-1 and on running without web access, in the [Fronius file under "Requirements"](../fronius-gen24/README.en.md#requirements). |
| Charge brake does not act | It works only in battery mode "Automatic" and only at stage "Active". When charging from the grid, "gentle grid charging" is in charge. |
| Charge limit does not act | It only acts once the battery charges with at least 80 % of the limit, only in battery mode "Automatic", only at stage "Active" and, without "Always limit", only from the set state of charge. While the charge brake intervenes, it waits. |
| Schedule: "waiting – has the last charge & hold finished, …?" | Does the automation from `fronius_akku_zeitplan_en.yaml` exist and is it switched on? Is the backup reserve entered there and readable right now (fronius_modbus with web access)? If charge & hold has not yet restored its backup reserve or (from 1.79.0) lifted its discharge block, the schedule waits for that: check the inverter and fronius_modbus. |
| "Peak loads" or "Feed-in" part is missing | It appears as soon as `input_select.akku_lastspitzen` or `input_select.akku_einspeisen` exists. As an admin, in the card "Helpers of the package missing" → **Show** → **Create** ([how to](#creating-helpers-in-the-card)). If your helpers come from the YAML file: copy the file again and restart Home Assistant. |
| Peak loads: no bars | Does the automation from `fronius_akku_lastspitzen_en.yaml` exist and is it switched on? The first value comes after the first full quarter-hour. |
| Peak loads: "Cap peaks: automation missing" (up to 1.71.2: "No automation – switches nothing" although the peak loads automation exists) | "Cap peaks" needs a second automation, from `fronius_akku_netzziel_en.yaml` (Settings → Automations & scenes → Blueprints). Without it, the card only counts and limits grid charging. If you do not want capping, switch "Cap peaks" off in the card. |
| "Self-consumption" part is missing | It appears with `compact: true` or `self_consumption: true` if fronius_modbus with web access has the select "Self-consumption optimisation". |
| Follow-down reserve: "Inverter reserve not found" | As for charge & hold, fronius_modbus needs web access. Other inverters: set `reserve_follow: { reserve: number.… }` in the card – but do not set it to "Active" on Sungrow, SMA or GoodWe (see "Follow-down reserve"). |
| Follow-down reserve does not hold at the start value | Check the start value in the card (5 % after creating the helper). Stage "Active"? After switching on it takes 10 to 15 minutes. Up to 1.62.0 it did not hold at all if the battery fell below the start value during that time, or if the start value was set above the state of charge while running; the card kept showing "ready". Remedy: package 1.62.1 or later **and** "Update blueprints", or set the stage to "Off" and back to "Active" while the state of charge is already below the start value (it then holds after 10 to 15 minutes). Paused during charge & hold, the discharge brake, the calibration aid and "Charge from grid". Check the logbook "Akku Reserve nachführen". |
| Follow-down reserve: "reserve did not hold", or the reserve goes down every 15 minutes | The battery discharges despite the reserve. In the Home Assistant history, compare the inverter's state of charge (fronius_modbus "State of charge") with the "Backup reserve". **If the state of charge runs below the reserve,** the inverter does not hold it. First check whether backup power is set up at the inverter (PV Point or Full Backup): on one system without backup power a GEN24 did not hold the backup reserve (observed on one system, not proven). Then check that the storage control mode is `auto` and that no other automation changes the reserve or that mode. **If it stays at or above the reserve,** the automation uses a different sensor under "State of charge" that reads lower: enter the inverter's own one. Until this is settled, set the stage to "Off". Up to 1.61.6 there was no warning, the card kept showing "holding at …". |
| Battery balance: "No battery in the energy settings" | Settings → Dashboards → Energy. If that opens the Energy dashboard (newer Home Assistant versions), click the pencil at the top right (on a phone: ⋮ → "Edit dashboard"). Then, in the section "Home battery storage", click **Add battery system** and enter the meters for charging and discharging. The card calculates from the first month with statistics for it. |
| Timeline: "No forecast: the battery discharges, but the energy settings … show no discharge for it" or "Forecast estimated: on n of the last 14 days …" | Settings → Dashboards → Energy (if that opens the Energy dashboard: pencil at the top right, on a phone ⋮ → "Edit dashboard"), section "Home battery storage": is there a battery system with one meter each for discharging and charging? Not swapped, not the same one twice? Does the Energy dashboard show battery values for yesterday? Then reload the page. With new meters it takes a good week until there are enough days. |
| Battery balance: "No electricity prices" | Enter prices for import and export for the grid in the energy settings, or set `price_import` / `price_export` in the card. |
| Battery balance: too many or no forced recharges | Set `reserve` to the inverter's minimum state of charge (default 5 %). Counted from hourly values – two recharges in one hour can show as one. |
| Gentle grid charging does not act | Only with "Charge from grid" (storage control mode `charge_from_grid`) and stage "Active"; it never raises the power above that of the battery control. Check "Akku Sanftes Netzladen" in the logbook (newer: "Activity"). |

Questions, bugs, ideas: [issues on GitHub](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/issues).
