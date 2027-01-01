# Fronius GEN24 + BYD: battery control, charge & hold, charge block, full charge, charge brake, charge limit, calibration aid, discharge brake, gentle grid charging, follow-down reserve, schedule, peak loads, feed-in, winter care, balancing hold, weekly report and buttons in notifications

*Deutsch: [README.md](README.md)*

Seventeen automation blueprints and a helper package for a BYD Battery-Box Premium HVS/HVM on a Fronius GEN24 Plus.
They go with the card `custom:akku-steuerung-card`.

| Part | File | What for |
|---|---|---|
| Helpers | `fronius-gen24/akku_steuerung_helfer_en.yaml` | mode, power, target, maximum duration, end, charge & hold, charge block, full charge and the settings of the charge brake |
| Battery control | `blueprints/automation/fronius_akku_steuerung_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_steuerung_en.yaml) | automatic / charge from grid / discharge with target state of charge and maximum duration, optionally with a lock |
| Charge & hold | `blueprints/automation/fronius_akku_laden_halten_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_laden_halten_en.yaml) | charge to the target and hold until a given time (e.g. before an announced shutdown); in a power outage the inverter releases the battery by itself |
| Charge block (adding a module) | `blueprints/automation/fronius_akku_ladesperre_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_ladesperre_en.yaml) | additionally blocks charging during charge & hold so the state of charge stays at the target – started from the battery cells card ("Battery info" → "Add a module …"); **untested** |
| Full-charge guard | `blueprints/automation/fronius_akku_vollladen_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_vollladen_en.yaml) | makes sure the battery gets full regularly (default at least every 14 days): reminds you or charges from the grid to 100 % at night or during the day |
| Charge brake | `blueprints/automation/fronius_akku_lade_bremse_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lade_bremse_en.yaml) | cell protection: lowers the PV charging power when the highest cell gets too high |
| Charge limit | `blueprints/automation/fronius_akku_lade_grenze_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lade_grenze_en.yaml) | highest charging power of the battery when charging from PV (e.g. 5 kW), from a state of charge on or always; what the battery does not take above that goes to the grid (from package 1.53.0) |
| Gentle grid charging | `blueprints/automation/fronius_akku_netzladen_sanft_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzladen_sanft_en.yaml) | lowers the power in two steps when charging from the grid, before the highest cell rises steeply at the end; benefit not proven yet |
| Charge brake · calibration aid | `blueprints/automation/fronius_akku_kalibrierhilfe_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_kalibrierhilfe_en.yaml) | favours the SOC fine calibration of the BMS: limits discharging at night when the state of charge is low |
| Discharge brake | `blueprints/automation/fronius_akku_entlade_bremse_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_entlade_bremse_en.yaml) | protects a weak cell: raises the backup reserve at the end of discharging when the lowest cell drops below the threshold |
| Follow-down reserve | `blueprints/automation/akku_reserve_nachfuehren_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_reserve_nachfuehren_en.yaml) | winter: holds a reserve below a start value and lowers it with the self-discharge so the inverter does not recharge from the grid; also for other inverters, but not for Sungrow, SMA and GoodWe; **untested** |
| Schedule | `blueprints/automation/fronius_akku_zeitplan_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_zeitplan_en.yaml) | starts charge & hold at fixed times, e.g. every night in the cheap hours; the times are set in the card; tested once on a GEN24 |
| Peak loads | `blueprints/automation/fronius_akku_lastspitzen_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lastspitzen_en.yaml) | shows the highest quarter-hour of grid import per month and, if you want, limits charging from the grid; **the limiting has not run on a real system yet** |
| Cap peaks and feed-in | `blueprints/automation/fronius_akku_netzziel_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzziel_en.yaml) | draws power steadily from the grid when the battery is almost empty, so that the battery keeps some charge for large loads; feeds in from the battery at fixed times in summer; **only the grid draw was tested briefly on a GEN24** |
| Cap peaks without web access | `blueprints/automation/fronius_akku_spitzen_modbus_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_spitzen_modbus_en.yaml) | experimental: keeps discharging blocked below a set level and allows it only for peaks, via Modbus only; brings nothing to a few euros a year; **has not run on any inverter yet** |
| Winter care | `blueprints/automation/fronius_akku_winter_schonung_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_winter_schonung_en.yaml) | winter with a weak module: if the battery is almost empty and the lowest cell stays below the threshold for many hours, it starts charge & hold (briefly charge to 10 % and hold); default "Off"; **not yet run on a real system** |
| Balancing hold | `blueprints/automation/fronius_akku_ausgleich_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_ausgleich_en.yaml) | Tower with one module that lags behind: charges once via charge & hold to 80 %, lowers to 70 % and holds there so the BMS balances; one run per "Active"; default "Off"; **not yet run on a real system** |
| Weekly report | `blueprints/automation/akku_wochenbericht_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_wochenbericht_en.yaml) | once a week a message on what the automations did, how often the BMS calibrated and the inverter recharged – only if something happened; not only for Fronius |
| Buttons in notifications | `blueprints/automation/akku_knoepfe_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_knoepfe_en.yaml) | carries out "Not tonight" (full charge) and "Stop now" (charge & hold) in push notifications of the app; never starts anything |

**↗ import** opens the import dialog in your own Home Assistant (via
[my.home-assistant.io](https://my.home-assistant.io)). Imported blueprints can later be updated via ⋮ →
"Re-import blueprint". If you already copied the files by hand, stay with that – otherwise you get every blueprint
twice ([Updates](../docs/guide.md#updates-cards-arrive-by-themselves-blueprints-and-helpers-do-not)).
The easiest way to update is in the card (from 0.27.0), for imported and for copied blueprints alike:
[Updating blueprints in the card](../docs/guide.md#updating-blueprints-in-the-card).

**German option values.** The automations and the card check for fixed values, so these stay German in Home Assistant.
The card shows them in your language, and from package 1.75.0 the messages of the `…_en.yaml` files show them in English:

| Value in Home Assistant | Shown in English as |
|---|---|
| `Automatik` / `Laden aus Netz` / `Entladen` | Automatic / Charge from grid / Discharge |
| `Aus` / `Nur beobachten` / `Nur erinnern` / `Aktiv` | Off / Observe (only logs what it would do) / Remind (only sends a reminder) / Active |

The same goes for the entity IDs (e.g. `input_select.akku_modus`). The `…_en.yaml` files have exactly the same logic as
the German ones. You can swap them at any time: create a new automation from the other blueprint and delete the old one.

## What the blueprints do

**Battery control (mode, target, end)**

- "Charge from grid" → storage control mode `charge_from_grid`, grid charge power = the power you set.
- "Discharge" → `discharge_to_grid`, grid discharge power = the power you set.
- "Automatic" → `auto`, then optionally your own actions (e.g. reset the rates, see below).
- When a mode starts: end = now + maximum duration. Target reached (charging ≥ target, discharging ≤ target) or end
  reached → back to "Automatic" and a notification. A changed power applies immediately. After a restart of Home
  Assistant, a mode that has run out in the meantime is ended.
  On the night the clocks change, the maximum duration is right from package 1.80.4; before, it was off by up to 1 hour. If the end
  falls into the second hour between 2 and 3 a.m. in autumn, the mode only ends at 3 a.m.
- **Check (from package 1.15.0):** every write to the control mode is verified and repeated up to five times if needed
  (pauses 10/20/30/40 s). Background: on 1 December 2026 the Modbus connection dropped for a moment while switching back
  to `auto` ("ModbusConnectionError"); the battery mode was "Automatic", but the inverter kept charging with
  `charge_from_grid` up to 100 % and then gave nothing to the house. In addition, the automation compares battery mode
  and control mode **every 5 minutes** (and after a restart): "Automatic" but `charge_from_grid`/`discharge_to_grid` →
  back to `auto` (with your own actions, e.g. reset the rates); "Charge from grid"/"Discharge" but `auto` → set the mode
  again. From package 1.74.0 also if the inverter is on the opposite mode or on `block_discharging` instead. Only if the
  battery mode has been unchanged for 2 minutes; other control modes (`block_charging` of the charge block, `pv_charge_limit`
  of the charge brake, `discharge_limit` of the calibration aid and, on "Automatic", `block_discharging` of charge & hold)
  are left alone. The check also
  ends missed targets or end times. Notifications: "corrected" or "Warning … could not be set" (during a longer outage
  every 30 minutes at most, in the logbook every time). So in the worst case the battery charges a few minutes too long
  instead of up to 100 %. If the inverter is on a control mode after the attempts that the check does not change, the
  notification says from 1.74.0 that you have to set it yourself.
  From package 1.79.5: if discharging has been blocked for 6 hours on "Automatic" (`block_discharging`) without charge & hold or
  "Cap peaks without web access" being behind it, there is one notification. The block is not released, because it may be intended.
  In manual mode there is none; after a restart or an outage of the inverter the time starts again. If the flag of "Cap peaks
  without web access" has a different name, enter it in the blueprint under "Charge & hold".
  From package 1.47.0: if the control mode is back at the old value **right after a correction** (within 1 minute), there
  is also "Warning: right after the correction the storage control mode was back at …" – usually a second program is
  then writing via Modbus in between (see "Only one control via Modbus" below); the fronius_modbus log gives hints. As a
  notification at the check only on the hour and half hour, in the logbook every time. Background: for one user
  `charge_from_grid` fell back to `auto` 9 s after every correction; all that came was "corrected" every 5 minutes.
  From package 1.44.6 the same goes for the **grid charge or discharge power**: verified after writing, written up to
  three times, and written again by the check every 5 minutes if it is at 0 W or above the set power while a mode is
  running ("corrected" notification). Background: on 10 December 2026 only the write of the power failed when "charge
  from grid" started (again "ModbusConnectionError", another automation was writing to the inverter at the same time) –
  the inverter stayed on `charge_from_grid` with 0 W for hours and did not charge. Less than set is left as it is;
  gentle grid charging and peak loads set that on purpose (never below 100 W).
  Writing the backup reserve (charge & hold, web access) also disturbs Modbus for a short time: on 1 December this made
  the return to `auto` fail, in the test on 2 December it got stuck for 70 s. From package 1.16.2, charge & hold
  therefore waits until the control mode is right (see there).
  Both blueprints can be played through without an inverter with `dev/akku-steuerung/test_blueprint.py` (battery control,
  34 sequences) and `dev/akku-steuerung/test_laden_halten.py` (charge & hold together with a re-created battery control,
  212 sequences); Python 3 with jinja2 and pyyaml. `BP=<file>` tests another file, e.g. an English one.
- **With charge & hold via the discharge block (from package 1.38.0):** when "Charge from grid" ends (target or maximum
  duration) while charge & hold is holding via the discharge block, the battery control writes `block_discharging`
  directly instead of `auto` (up to 3 attempts) and only then sets the battery mode to "Automatic". Your own actions after
  `auto` (reset the rates) do not run then – charge & hold does that at its end. Condition: switch "charge & hold" and
  flag `input_boolean.akku_halten_sperre_eingriff` on, the charge brake is not intervening, the control mode knows
  `block_discharging`. Otherwise, or if the block cannot be set, it goes via `auto` as before. The inputs for this are
  under "Charge & hold (optional)"; the defaults match the package's helpers.
- **Lock (optional):** if user IDs are entered, the automation takes back changes by all other users – to the helpers and
  directly to the control mode or the grid charge/discharge power – and reports it. Anyone may switch to "Automatic".
  Changes by automations and integrations are always allowed.
  User ID: Settings → People → Users tab (advanced mode) → click the user → "ID".
  Not covered: scripts that someone runs directly.
- **Manual mode (from package 1.56.0, optional):** while the helper "Battery manual mode until"
  (`input_datetime.akku_handbetrieb_bis`) lies in the future, the check every 5 minutes (and after a restart) does not
  reset the control mode and the grid charge/discharge power – for trying things by hand, e.g. directly in
  fronius_modbus. The logbook gets "Manual mode until …: … not reset" at most every 30 minutes. Mode changes, target and
  maximum duration still apply; once the time is up, the next check corrects again. Other automations keep running. The
  card sets the helper ("Control" page → "Manual mode"). Input "Manual mode until (optional)"; without the helper nothing
  changes.

**Charge & hold (backup reserve)**

<img src="../docs/bilder/en/07-battery-control.png" width="420" alt="Battery control with charge & hold">

For when the grid operator announces a shutdown, or the battery should stay full until a certain time for another reason.
It is not held with a Modbus block but with the **reserve capacity (backup reserve)** that the inverter has built in.
According to the [Fronius manual (Symo GEN24)](https://manuals.fronius.com/html/4204260315/en-US.html), section battery
management, on the grid the battery does not discharge below the reserve capacity; in backup operation the minimum state
of charge you set does not apply and the battery discharges down to the minimum specified by the manufacturer. The reserve
is there exactly for backup power: **in a power outage the inverter releases the battery by itself – even if Home
Assistant is not running then.** The manual does not say this literally for the reserve capacity, so test it before you
rely on it (Safety, "Test charge & hold", step 3).

- Switch "Battery charge & hold" on (in the card: "Charge & hold" → choose "Hold until" → Start): the previous backup
  reserve is remembered (`input_number.akku_halten_reserve_vorher`).
- If the state of charge is below the target, the automation sets the battery mode to "Charge from grid" – the charging is
  done by the battery control as usual, with its power, its target and its maximum duration. Without grid charging
  (setting in the blueprint) it only holds what is there.
- When charging has finished, the backup reserve is set to the state of charge reached (at most the target and at most the
  "Highest backup reserve", default 95 %) – from package
  1.16.2 only when the battery control has set the inverter back (input "Storage control mode", at most 3 minutes) and
  20 s after that; without this input only after 20 s. Reason: reserve (web access) and control mode (Modbus) at the same
  time disturb the inverter – on 1 December 2026 it stayed on `charge_from_grid` that way. The same applies when it ends
  during charging and when it starts from "Discharge". PV may still charge above it; the charge brake works normally
  during this time because the battery mode is "Automatic".
  **While charging from the grid the charge brake does not act** (as always with "Charge from grid") – then only the power
  you chose protects the cells; choose a small power for a target of 100 %.
  If the target is raised while holding, it charges again. If the reserve could not be raised, it retries every 15 minutes;
  the card shows a warning until then. From package 1.79.0 it also retries when a change of the target did not get through while
  holding. Only the notification says so, the card keeps showing "holding … %" with the old value. If the reserve
  is more than 1 point above the target, it is lowered. If it is too low, it is raised, but only with grid charging and only if the battery
  is at most 5 points below the target or at least 10 above the reserve. Otherwise the notification tells you to change the target once
  more. It is never raised above the state of charge, and never while that cannot be read. Two consequences: a reserve you set above the target by hand goes back after
  15 minutes at most. And if the sun keeps charging after grid charging ended early, the hold follows up to the target.
- **State of charge not readable (from package 1.79.0):** at the start, at the end of charging and when you raise the target, charge & hold waits
  up to 3 minutes for it. A lower target applies at once. Whatever you change in that time (target, "Hold until", "Discharge") counts. If it stays away, charge & hold does not
  start, or the reserve stays as it is; the notification says what you can do. Before, it set the target itself as the reserve, and the battery
  charged from the grid. If your state-of-charge sensor permanently shows nothing, charge & hold only starts when it holds via the discharge
  block and without grid charging. If Home Assistant is restarted while the start is waiting, it reports "The start was interrupted" and switches itself
  off. If you had just raised the target, change it once more after the restart.
- **Own actions that fail (from package 1.80.4):** if the script under "Additional actions after releasing the discharge block" is missing or
  fails, holding still ends and the notification arrives. The reason is in the Home Assistant log. The actions now run at the very end and are
  not repeated after an error. Before, holding via the discharge block then never ended, without a notification.
- **Highest backup reserve (from package 1.30.0, default 95 %):** charge & hold never writes more than this as backup
  reserve. Reason: in December 2026 one GEN24 accepted 30, 50 and 95 % as backup reserve and rejected everything above
  (error "default_range"); the battery was then not held at all after charging.
  - If the target is above 95 %, the battery is still charged to the target. It is held at 95 %; afterwards it discharges
    down to that level. The notifications say so ("… at 95 % (highest backup reserve)", "… will still discharge to 95 %").
    The same applies to "Hold only" with a state of charge above 95 %.
  - The limit is set in the automation (input "Highest backup reserve", 50–100 %) and in the card under "Fine settings"
    of charge & hold. The card's value takes precedence.
  - Two GEN24 rejected more than 95 %, one of them already 96 % on 24 December 2026. Whether every GEN24 does is not proven.
    If your inverter accepts more, raise the limit. If a value above 95 % then fails, the notification "Warning: the
    backup reserve was not set to … %" names this possible cause.
  - The card points it out when a target is above the limit (confirmation before the start, detail view, time slot in the
    schedule) without blocking the start.
  - **What updates:** the card arrives by itself through the Marketplace, the blueprint does not. An automation from the
    blueprint before 1.30.0 does not know the limit and does not hold at all if the value is rejected. So import the
    blueprint `fronius_akku_laden_halten_en.yaml` again.
- **Notifications:** without an action of your own under "Notification", errors ("Warning …", "not started") appear as a
  separate notification in the sidebar from package 1.30.0 (`akku_laden_halten_fehler`, for the battery control
  `akku_steuerung_fehler`) and stay until you dismiss them. Before, the next notification replaced them ("Holding …",
  "ended …"). With an action of your own (e.g. push) nothing changes.
- "Discharge" by hand ends charge & hold while it is charging or if it holds via the discharge block. If it holds via the
  backup reserve, the battery discharges down to the target, and it goes on holding there.
- End – time "Hold until" reached, switch off, "Discharge" selected (see above) or power outage detected (optional: sensor "Backup
  mode" on, or "Grid status" of fronius_modbus `off_grid`/`off_grid_operating` for 30 s; **not** the grid connection
  sensor – it also reports `disconnected` with the grid present when the inverter does not feed in at night): a running
  "Charge from grid" is ended and the remembered backup reserve is written back. If that fails (inverter not reachable),
  the automation retries every 15 minutes and after every restart; the card shows "backup reserve still at … %" until then.
  After that it takes the inverter a few minutes to discharge again (in the test on a GEN24 10.0 ~3 min, rising slowly).
  If Home Assistant was off at the end time, it ends at the start. If only the automation was off at that moment, or the automations were
  reloaded in that minute, it ends with the next 15-minute check from package 1.79.0 ("time is up – missed, caught up"); before, it kept
  running until someone switched it off.
- Switched on again while the end is still running (from package 1.45.1): the new start takes over, the remembered
  value from before stays. Up to 1.45.0, off and on again (within about 20 s) could switch charge & hold off and leave
  the reserve up.
- "Hold until" is limited to 3 days at most (adjustable 1–14).
- Every night at the same time: see "Schedule" below.
- Why not "block discharging" (`block_discharging`) by default: the Fronius manual does not say how the Modbus storage
  control behaves in backup operation, and if Home Assistant failed the block would stay. The backup reserve, in contrast, is
  a setting of the inverter with described behaviour. If you need the block anyway, switch it on (next section). The charge
  block for "Add a module" (the section after that) uses a Modbus block as well – only for the days until a module is
  installed.

**Optional: hold via discharge block (from package 1.33.0, off by default)**

For everyone for whom the backup reserve is not enough: if the battery is to be held above 95 %, or if writing the reserve
through the web access causes trouble. Charge & hold then does not raise the backup reserve but sets the storage control
mode of fronius_modbus to `block_discharging` (discharging 0 %, charging free).

<img src="../docs/bilder/en/38-hold-discharge-block.png" width="420" alt="Charge & hold holding via the discharge block, with the fine setting below">

- **Switching it on:** in the card under "Fine settings" of charge & hold ("Hold via discharge block (Modbus)", from card
  0.29.0) or in the automation (input "Hold via discharge block (Modbus) instead of the backup reserve"). The card's value
  takes precedence. It applies from the next start, not to a hold that is already running.
  If you switch it on only in the automation, also add `hold: { discharge_block: true }` to the card – otherwise the
  confirmation before the start still describes the backup-reserve method (the status afterwards is always right).
- **For a single run only (from package 1.78.0, card 0.62.0):** if the target is above the "Highest backup reserve", the card asks
  at the start whether this one run should hold via the discharge block – only administrators are asked. It does not recharge from the
  grid while holding, so without sun the state of charge slowly drops. The next start holds via the backup reserve again; if the block
  is still set then (the inverter could not be reached at the end), it releases it first. If that fails, it does not start and says so.
  It does not ask while "Adding a module" blocks charging or while the backup reserve from the last run has not been restored yet; the card says so.
- **It needs** the entity "Storage control mode" in the automation and the helper
  `input_boolean.akku_halten_sperre_eingriff` (new in 1.33.0; the card offers it under "Create helpers"). The number
  "Backup reserve" remains a required input of the automation, but it is not written with this method. If something is
  missing, charge & hold does not start and says what is missing.
- **Sequence:** charging is done by the battery control as before. At the end it (from package 1.38.0) switches the
  inverter directly from `charge_from_grid` to `block_discharging` – without the detour via `auto`, during which the
  battery could discharge into the house for about 20 seconds up to package 1.37.0. Charge & hold then writes the block
  once more (this changes nothing) and reports "Holding …". With a battery control before 1.38.0, when the charge brake
  intervenes or the block cannot be set directly, it works as before: at the earliest 20 s after the battery control has
  set the inverter back to `auto`, charge & hold writes `block_discharging` (up to 5 attempts). Every 5 minutes it checks the block
  and sets it again if it is gone (always in the logbook, a notification on the hour and half hour) – except in the
  first 2 minutes after the battery mode changed or Home Assistant started: the battery control may still be writing
  then, and the block follows with the next check. If the battery
  discharges for 5 minutes although the block is shown (> 150 W), it writes it again and warns.
- **End** (time, switch off, "Discharge" chosen, power outage detected): control mode back to `auto` (up to 5 attempts), but
  only if it is still on the block; then the "Additional actions after releasing the discharge block". If it is already on
  `auto`, the automation writes `auto` once more so that no discharge rate of 0 % is left behind. If releasing fails, the
  flag stays on, the card shows "the discharge block has not been released yet", and a new attempt follows every 5 minutes.
  From package 1.74.0 it also stays on while the inverter is still charging from the grid on "Automatic", for up to 15 minutes: a
  block may still be on its way then. After a few minutes the card then shows "The inverter keeps charging from the grid".
  If the block arrives a few seconds after the end (up to about 10), it is lifted as well from package 1.79.0. If it arrives even later,
  it would stay; then set the storage control mode to `auto` by hand. If the flag is still on after the end, the schedule and winter care
  wait with their start (from 1.79.0; before, charge & hold could reject it, and the time slot was lost).
- **Difference from the backup reserve:** it holds whatever level the battery has – there is no target as a lower limit. PV
  and grid charging may still charge; nothing is discharged until the end, not even what the sun has added in the meantime.
  The 95 % ceiling does not apply, and the backup reserve is not touched.
- **It also applies to the schedule and to winter care,** because both start charge & hold. For winter care that means:
  the battery does not discharge at all for 24 hours, instead of merely not below 10 %. The balancing hold, however, needs
  the backup reserve (it discharges into the window): with the discharge block it skips or aborts right away.
- **CAUTION, power outage:** the Fronius manual does not say how the block behaves in backup operation, and it has not been
  tested – in the worst case the battery is full and the house is dark. If sensors are entered under "Detect a power
  outage", the automation releases the block immediately (without the 30 s wait); without sensors the start notification
  and the card warn. If Home Assistant is no longer running during the outage, the block stays: fronius_modbus sets no
  fallback time. With the fallback option of the Fronius integration the inverter should lift it after one hour (see
  [If Home Assistant fails](#if-home-assistant-fails)) – this has only been measured for grid charging. **So keep using the
  backup reserve for announced outages.**
- **A fallback time nobody renews:** if the Fronius integration is disabled and its hour is still in the inverter, the
  inverter lifts the block 60 minutes after it was written. The automation sets it again within 5 minutes; the battery can
  discharge during that time.
- **Interplay:** the charge brake comes first: while it intervenes (`pv_charge_limit`), the discharge block is lifted and
  charge & hold waits. Once the brake releases, charge & hold blocks again after 10 seconds from package 1.47.1 (logbook
  "charge brake released – discharge block set again", no notification); before, only at the next 5-minute check, and the
  battery could discharge until then. If the battery mode was changed in the 2 minutes before, it stays with the 5-minute
  check. The charge block (adding a module) does not go together with it, both blocks live in the same control mode: if its switch is
  on at the start, charge & hold holds via the backup reserve as before. The calibration aid pauses during charge & hold
  anyway. On "Automatic" the battery control leaves the block alone; at the end of "Charge from grid" it sets it itself
  from package 1.38.0 (see "Sequence").
- **In the card:** status "holding at … % until … · discharging blocked, charging stays possible"; on the page the tile
  "Control mode" says "Discharging blocked" with charge & hold, and the inverter line does not report the block as outside
  control. Whether the block is in place, the card reads from the three optional register sensors, otherwise (card
  0.38.5 or later) from the storage control mode of fronius_modbus (`block_discharging`, only if there is exactly one);
  if it knows neither, the block counts as set 4 minutes after the start. Status, tile and header show the same – up to
  0.38.4 the tile said "Automatic" without the register sensors. The notes about the 95 % ceiling are not shown. The timeline still calculates as with the backup reserve (a lower
  limit); in reality the battery stays at the highest level reached.
- **Status:** played through in the simulation (`dev/akku-steuerung/test_laden_halten.py`, also `test_blueprint.py`) and on the
  test bench. On a real system it ran once, on 9 December 2026: charged from the grid to 30 %, switched directly from
  `charge_from_grid` to `block_discharging` (no `auto` in between), held for 68 minutes (30.0 → 29.9 %) and released cleanly at the
  end. Not yet tried there: holding at 100 %, the charge brake during the block, and a power outage. Test it before the first real
  use (Safety, "Test holding via discharge block").

**Charge block while holding (adding a module)**

To install or replace a BYD module, the battery must be at 25–35 % (BYD Service Guideline V1.5, sections 2.7 and 3.2).
Charge & hold brings it there and holds it downwards (backup reserve); but during the day PV would charge it above the
target again. So the automation from `fronius_akku_ladesperre_en.yaml` additionally blocks charging while charge & hold is
running and the switch "Battery hold charge block" is on.

- **Start** in the battery cells card: "Battery info" → "Add a module …" → "Bring to target and hold" (admins only). The
  card remembers the previous target (`input_number.akku_halten_ziel_vorher`), sets target and "Hold until", switches the
  charge block on and only then charge & hold.
- If the state of charge is **below** the target, charge & hold charges from the grid as usual (power of the battery
  control); it does not block during that time. If it is **above**, only the consumption of the house discharges it down to
  the reserve – that can take hours depending on consumption (discharging to the grid is not built in).
- **Block:** storage control mode `block_charging` of fronius_modbus – charging 0 % (PV and grid), discharging free. It is
  only set in the battery mode "Automatic", at every change and again every 5 minutes (the battery control switches to
  `auto` by itself, e.g. at the end of "Charge from grid"; after a change of the battery mode the block waits 15 s). The
  calibration aid only switches away from `auto`, the charge brake only from its start voltage (default 3.45 V) – with a
  target around 30 % the highest cell does not get there; both only release their own modes.
- **Not together with "Hold via discharge block"** (from package 1.33.0): both blocks live in the same control mode. If the
  switch "charge block" is on at the start, charge & hold therefore holds via the backup reserve as before. If a hold via the
  discharge block is already running, the charge block does not block charging.
- **End** (time, switch off, "Stop" in the card, power outage detected, charge & hold not started – whatever the reason):
  control mode back to `auto`, but only if it is still `block_charging`; switch "charge block" off; target state of charge
  back to the old value. If that fails or the control mode cannot be read at that moment (from package 1.79.0; before, the block then
  counted as lifted), the automation retries every 5 minutes. If the battery is charging from the grid at
  that moment (e.g. by the full charge) or being discharged by hand, the old target only comes back afterwards (from 1.61.4,
  for "Discharge" from 1.61.5); the block is still lifted immediately.
  From package 1.79.5 the switch and the target go back right at the end, and the block is lifted about 15 seconds later. If you start
  charge & hold again in that time, only what you chose for the new run applies. Before, it inherited the charge block or lost it.
- **If Home Assistant restarts while the block is being set** or the automations are reloaded, the block is still lifted after the hold
  (from package 1.79.0; before, it could stay, and the battery no longer charged). From 1.79.5 this also holds if the command to block
  arrives late and Home Assistant restarts right after the end. If the helper "Battery charge block active" is missing, it does
  not block and says so once. If charging was already set to `block_charging` by hand
  before the hold, the automation takes over this block and lifts it at the end as well.
- If the battery charges for 5 minutes despite the block (> 150 W), the automation reports it and the card shows a warning.
- **Limits, honestly:** fronius_modbus sets no fallback time for the storage control. **If Home Assistant fails, charging
  stays blocked** until someone sets the control mode back to `auto` (fronius_modbus, Fronius app or reset the rates). With the
  fallback option of the Fronius integration, the inverter should release charging after one hour; PV then charges the battery
  beyond the target again (see [If Home Assistant fails](#if-home-assistant-fails)). In a power outage the reserve only makes
  the inverter release the discharging; the Fronius manual does not say whether it charges from PV in backup operation despite
  the block. So only use it for the days until the installation, enter the outage sensors for charge & hold and test it first
  (Safety, "Test the charge block").

**Full-charge guard**

The state of charge of the BMS is most accurate after a full charge; in between the BMS tracks it via the current, and it
can drift over weeks (BYD: "The calculation of the state of charge is generally more precise if the battery regularly sees
full cycles" – Service Guideline V1.5, section 2.5). In summer PV does this by itself; in winter often not for weeks. The
guard from `fronius_akku_vollladen_en.yaml`:

- remembers when the state of charge of the BMS was last full (`input_datetime.akku_zuletzt_voll`; the cards show it).
  If the helper is still empty (newly created: exactly 00:00:00, the card shows "not known yet – counting from now"), the
  guard enters the current time at most 10 minutes after the automation is created and counts from then. No restart of
  Home Assistant is needed for this (up to package 1.25.0 it was: until then the helper stayed empty and the full charge
  never became due),
- checks every day at the check time (default 01:00, with "During the day" in the morning – see below) whether that is longer ago than set
  (`input_number.akku_vollladen_tage`, default 14 days – an empirical value, BYD gives no interval; from package 1.70.0
  from 1 day). If the guard itself charged the battery full, the days count from the start of that charge (from package
  1.70.0; before from its end – so the next charge usually came one day later than set),
- stage **"Remind"**: notification, **"Active"**: charges from the grid to 100 % via the battery control ("Charge from
  grid", target 100 %, own power – default 1.5 kW – and maximum duration). Target, power and duration of the battery
  control are remembered before (`input_text.akku_vollladen_merker`) and restored afterwards if they are still at the
  guard's values. From package 1.79.4 also if the start fails; if the values cannot be read or the memory helper (at least 100
  characters) is missing, it does not start and tells you. If a value cannot be restored at the end, the message names it, and the
  guard tries again every 10 minutes, for up to 12 hours.
- **Cell protection:** during "Charge from grid" the charge brake does not act. When the highest cell reaches the brake
  voltage (default 3.45 V), the guard lowers the charging power to a final power (default 500 W); above the cut-off voltage
  (default 3.70 V, from package 1.8.0; before that 3.65 V) it ends the charging. From package 1.79.4 this also applies if the
  cell was already above it before charging. If the battery mode cannot be read for a moment, charging only counts as ended after 15 minutes
  (from package 1.80.4); the protection stays active until then. The BMS protects the cells itself anyway.
  If **gentle grid charging** is "Active", the guard does not lower the power itself – gentle grid charging does, earlier
  and in two steps; the guard keeps the cut-off.
  Why 3.70 V: the BMS only reports "full" (calibration to 100 %) at a highest cell of ≈ 3.65 V (191 cases, median
  3.652–3.655 V). After that the inverter keeps charging in short bursts; in these the cell rose to 3.657 V (2.0 kW) and
  3.692 V (2.5 kW) on 28/29 November. A cut-off at 3.65 V would be right at the calibration limit and could end the charge
  before the BMS has counted to 100 %. In those two charges it would not have acted (above it for 20–30 s in a row at most,
  the cut-off needs 1 minute); this has not been measured with a small power. If you created your automation with 3.65 V,
  set the field "Cut-off from highest cell" to 3.70 V.
- **End:** as soon as the BMS reports full (2 min above 99.5 %), when the battery control ends by itself (target or maximum
  duration), at a cut-off or when someone changes the mode. If the BMS is then at most 5 % short, the notification waits up to 3 minutes
  for its 100 % (from package 1.78.0; not if a user ended it): the inverter often shows them a few seconds earlier. If Home Assistant restarts
  in these minutes or the automations are reloaded, it follows afterwards (from package 1.78.1; before, it was lost): at the start or at the
  next 10-minute check, as soon as the state of charge can be read again, and if needed again after up to 3 minutes. If it is not known
  whether the BMS has reported 100 % in the meantime, it says so and gives the state of charge and cell voltage from the end. After
  12 hours it is dropped. If the state of charge cannot be read at all at the end, the notification waits from package 1.79.0 until it is
  back, for 30 to 40 minutes at most; then it says that it is not known whether the battery got full. If the battery did not get
  full, a new attempt follows after 3 days
  at the earliest, so that it does not charge from the grid every day when it just falls short (from package 1.70.0
  only then; before also after a successful charge). From package 1.71.1 the schedule, winter care, balancing hold and
  the card take this lock into account; before, they paused for nothing in the nights in between. The days come from
  the card's fine settings ("Try again after at least"), otherwise from the input "New attempt of the full-charge guard"
  of the three automations (default 3). If you changed it only in the guard's automation, best set it in the card – the
  card only knows that value.
- It does not start if the battery mode is not "Automatic" or charge & hold is running. If charge & hold ends up to 5 minutes
  after the check time, the guard starts after it (from package 1.74.0) – e.g. when a time window ends exactly then. The calibration aid wants a low
  state of charge at night – in nights with a full charge it does not get its turn. With "During the day" (below) the
  guard only charges after its window, so both get their turn on the same day.
- In the battery control card: section **"Full charge"** with the stage (Off / Remind / Active) and "last full … · due from
  …". The card asks before switching to "Active" and states the maximum amount of grid power per charge.
- **Skip next charge** (from package 1.26.0, up to 1.37.0 "Skip tonight"): the button in the card sets the helper
  `input_datetime.akku_vollladen_aussetzen` to 24 hours later, so exactly one check time falls within it. Until then the guard neither starts nor reminds; it only
  writes "due …, skipped until …" to the logbook. "Don't skip" takes it back. A skipped check time does not count as an
  attempt; at the next one it carries on as usual. The schedule no longer pauses because of a skipped full charge.
- **Advance notice** (from package 1.26.0, "Active" only): by default 3 hours before the check time a message comes if it
  will charge at this check time – only if it really would start then. That leaves time to skip it, in the card or with
  the button "Not tonight" in the message (see "Buttons in notifications" below). Input "Advance notice", 0 = off. In the
  message, `{{ anlass }}` is `vorschau`. If charge & hold (e.g. a time window) or "Charge from grid" is running at that
  moment, the message adds that it has to be finished by the check time (from package 1.79.0; before, there was no message). There is
  none while the battery is charging from the grid to 100 % (it is full by the check time then) or with "Discharge".
- **At night / During the day** (from package 1.38.0): switch in the card, section "Full charge". It writes the check
  time into the fine settings (`input_text.akku_vollladen_werte`, field `u`): "At night" 01:00, "During the day" 30
  minutes after the end of the calibration aid's window (fine setting "to", default 10:00 → 10:30; 10:30 at the earliest,
  17:00 at the latest). The advance notice then comes in the morning. The schedule and winter care follow the new check
  time by themselves. **Not tested:** charging from the grid during the day while PV is producing. Be there the first
  time and watch the charging power, grid import and the end.
- **Own time** (from package 1.70.0): the time in the same row is a field; what you enter there also goes into field `u`.
  The guard checks every minute, so any time works.
- After a restart of Home Assistant during charging, the guard still cleans up at the end (flag
  `input_boolean.akku_vollladen_eingriff`).

**Charge brake**

- Every 30 s: when the highest cell reaches the start value (default 3.45 V), the PV charge limit is set to 80 % of the
  current charging power (rounded to 100 W), then further in 20 % steps, never below the minimum power (default 1.8 kW).
- It releases below the release value (default 3.37 V), when the battery has not charged for 10 minutes, at stage "Off" or
  when the battery mode is not "Automatic": PV charge limit to the release power (default 12,800 W; from package
  1.68.0 at most the maximum of the number, i.e. the battery's reference power – the calibration aid does the same),
  control mode back to `auto`, then optionally your own actions.
- **No early release** (from package 1.74.0): a cloud or a state of charge from 99.5 % no longer releases the brake. Before, it
  started again with high power after a cloud, and with a full battery it no longer intervened, although the highest cell was still above
  the release value. With a full battery it now keeps lowering the power if the cell rises. While it intervenes, the discharge block
  (charge & hold), the charge limit and the calibration aid wait – with a full battery and sun even for hours.
- It skips cell voltages outside 2.5 to 4.0 V and short dropouts of the sensor (from 1.74.0). If the value is missing for
  15 minutes, it releases (up to package 1.78.1: 10 minutes). If only the battery power is missing, this does not count as "not charging".
  If the inverter could not be read, the 10 minutes without charging start again from package 1.80.4 as soon as it is back. Before, the
  limit sometimes stayed until the cell fell below the release value.
- Stages: "Off", "Observe" (logbook only, no intervention) and "Active". Every step is in the logbook at the entity
  "Battery charge brake" (with cell name such as `M4.16`, voltage, charging power, state of charge).
- When "Charge from grid" or "Discharge" ends, it waits at most 10 s until the inverter has been switched and only then sets its limit
  (from package 1.79.1). Otherwise the later `auto` would lift the limit until the next cycle.
- If the inverter is changed from outside, the brake resets itself.
- With the charge limit (from package 1.53.0): if it is limiting right now, the brake hands back to it when releasing – PV
  charge limit to the limit, the control mode stays `pv_charge_limit`, no own actions.

**Charge limit (highest charging power of the battery, from package 1.53.0)**

- The battery charges from PV at most with the set power (default 5 kW) – from a state of charge on (default 80 %) or,
  with "Always limit", at any state of charge. What it does not take above that goes to the grid.
- Every 30 s (at second 15 and 45, not at the same time as the charge brake): when the battery charges with at least 80 %
  of the limit, the automation sets the storage control mode to `pv_charge_limit` and the PV charge limit to the limit.
  fronius_modbus first sets the limit to the maximum when the mode is selected; the automation then writes the limit.
- It releases when the battery has not charged for 2 minutes, when the state of charge falls 3 points below the start
  value, during a power outage or at stage "Off": PV charge limit to the maximum, control mode back to `auto`, then
  optionally your own actions (e.g. reset the rates). So at night and while discharging the inverter is on `auto` – the
  calibration aid, capping peaks and feed-in need that.
- Only in the battery mode "Automatic" and only for charging from PV. Charging from the grid, discharging, the charge block
  and the calibration aid take precedence; afterwards the limit applies again by itself. While charge & hold holds via the
  discharge block (`block_discharging`), the limit stays in the PV charge limit – fronius_modbus allows the number there;
  not yet tried on a real system.
- The charge brake takes precedence: while it intervenes, the charge limit writes nothing; when releasing, the brake hands
  back to it (charge brake from package 1.53.0). An older or self-written brake sets `auto` when releasing – then the limit
  applies again in the next cycle as soon as the battery charges close to it.
- Every write is checked and repeated up to three times. If it still fails, "Warning …" is written to the logbook and a
  notification is sent – at most every 30 minutes; the next cycle tries again.
- Stages: "Off", "Observe" (logbook "would limit charging power to …" and "would release") and "Active". Limit, start value
  and "Always limit" are set in the card (helper `input_text.akku_lade_grenze_werte`, `{"p": 5000, "s": 80, "a": 0}`).
  Every step is in the logbook at "Battery charge limit".
- **Several towers (from package 1.63.0):** with "Limit per tower" in the card (`"t": 1` in the helper) the limit applies
  per tower; the automation multiplies it by the number of towers from the sensor in the input "Number of towers"
  (default `sensor.byd_towers` from byd_hvs; without a valid value 1–4 one tower applies; during a dropout of up to 15 minutes the limit stays as it is), at most up to the maximum of
  the PV charge limit. Below it the card shows what one tower alone gets at the end of charging: if one tower drops off
  the link before the other, the other gets the whole power. Without the switch the automation calculates as before.

**Charge brake · calibration aid (SOC fine calibration)**

The BYD BMS tracks its state of charge (SOC) via the current and only readjusts it at certain points. Besides the full
charge there is the **"SOC calibration fine"**: when the lowest cell passes through a voltage window at low current (at
most ~1.9 A per tower, for about 2 hours), the BMS sets the state of charge to a fixed value – at 10–30 °C

| lowest cell | SOC (HVS and HVM) | second set, newer HVM only |
|---|---|---|
| 3150 mV | 9 % | – |
| 3180 mV | – | 8 % |
| 3190 mV | 18 % | – |
| 3200 mV | 22 % | – |
| 3220 mV | – | 18 % |
| 3235 mV | – | 20 % |

(±5 mV; from BYD's parameter tables, registers 288–359, in the BMS log as "SOC calibration fine".) For the HVM, tables 12.1, 13.1
and 14.1 have a second set in registers 432–503. When the BMS uses which one is not proven; presumably the first applies while
discharging and the second at rest. In everyday use all this rarely happens: at night the house usually draws more than 1.9 A × battery
voltage (around 1 kW with an HVS 12.8).

- In the time window (default 02:00–10:00) and below a state of charge (default 30 %), the calibration aid limits the
  discharge power to **current × towers × battery voltage** (default 1.7 A per tower, rounded down to 100 W) – control mode
  `discharge_limit`, number "Discharge limit" of fronius_modbus. Whatever the house needs beyond that comes from the grid
  during this time.
- **Complete run:** if it is active for at least 2 hours in a row and the lowest cell then drops below "Run finished below"
  (3.14 V for HVS and HVM; up to package 1.79.7 this said 3.17 V for the HVM) – or the battery stops discharging by itself because the reserve has been reached –, the BMS has
  had its opportunity. Then it releases, remembers the time in `input_datetime.akku_kalibrierhilfe_zuletzt`, reports it
  (action of your choice, default: notification in HA) and helps again after the pause at the earliest (default 3 days).
  From package 1.79.0: if the power does not reach the inverter at the start, it writes it again for 10 minutes; if
  discharging stayed unlimited, the run does not count. From package 1.79.5 it reports this once after a good 10 minutes, via the
  same action: `anlass` is then "fehler", after a complete run "ende".
  If the inverter does not even accept the mode change, it only tries again after one hour (from package 1.80.4).
- It also releases at the end of the time window, as soon as the battery charges, at a stage other than "Active", in a
  battery mode other than "Automatic" and while the charge brake is intervening; after that again after one hour at the
  earliest. It only limits when the inverter is set to `auto` and the battery is discharging at that moment; if the inverter
  is not reachable, it waits. It skips cell voltages outside 2.5 to 4.0 V (from package 1.74.0); they do not count as a complete run.
- **If the battery stands still** for 10 minutes before the 2 hours are over, it releases and does not count a run. This
  happens when another automation holds the reserve at the state of charge (e.g. follow-down reserve or the discharge brake).
- **During charge & hold it pauses:** the battery does not discharge then, so the BMS cannot calibrate. It does not limit,
  releases a limit in progress 5 minutes after charge & hold was switched on and does not count it as a run. After the end
  it also waits 5 minutes. Input "Switch charge & hold", preset to `input_boolean.akku_laden_halten`.
- Stages as with the charge brake: "Off", "Observe" (one logbook entry per hour on what it would do) and "Active". Entries
  are in the logbook at the entity "Battery calibration aid"; the card shows the last two together with those of the charge
  brake.
- **Honestly:** this is an aid, not a command – the calibration of the BYD BMS cannot be triggered, only favoured. And
  **whether** the BMS calibrated is not visible to Home Assistant: byd_hvs does not provide the BMS log, and the reported
  state of charge does not change when it does. In half a year of logger data with 17 calibrations according to the BMS log
  (e.g. "5 → 22 %"), the reported SOC stayed unchanged every time and continued normally afterwards. You can look it up in
  BYD Be Connect or the BYD-Logger (event "SOC calibration fine"; the time there is UTC).
  If you have a cell that already drops below 2.9 V, better leave the aid off.

**Discharge brake (protects the weakest cell)**

- Meant for a battery with a weak cell: at the end of discharging the load pulls it down to ≈ 2.85 V (there the BMS sets
  the state of charge to 1 %), while the other cells are still at 3.1–3.2 V.
- If the lowest cell drops below the threshold while discharging (default 3.00 V, for at least 1 minute) and the state of
  charge is below 25 %, the brake raises the **backup reserve** to the current state of charge (rounded up, at least 5 %).
  The battery then stops discharging; the house takes the rest from the grid. It remembers the previous reserve in the
  helper "Battery discharge brake memory" (at least 60 characters). If it is missing or too short, the brake does not act from package
  1.79.4 and writes the reason to the logbook; before, the reserve stayed raised.
- Release – the remembered reserve is written back – as soon as the state of charge is at least 3 points above the reserve
  that was set (2 minutes; deliberately not as soon as "battery is charging": below the minimum state of charge the inverter
  recharges from the grid by itself – whether also up to a raised reserve is not proven), in a power outage (binary sensor
  backup power or grid status as in charge & hold), with a battery mode other than "Automatic" or a stage other than
  "Active". **During charge & hold it never writes the reserve**; if charge & hold restored the reserve set by the brake at
  its end, the brake cleans up afterwards by itself (every 10 minutes). If you switch charge & hold off while it is still charging, the brake
  waits from package 1.79.0 until charge & hold has written its remembered reserve back, for 30 minutes at most; before, the brake's value stayed.
- **Reserve changed while the brake is holding** (by you or another automation)? From package 1.79.6 the new value becomes the starting point: if
  the cell is too low again while discharging, the brake raises the reserve again after 1 to 11 minutes and restores your value at the end. The
  logbook then says "the reserve was changed while the brake was holding". Before, it did not brake again until the next charge. If the battery
  should keep discharging anyway, set the stage to "Off" or "Observe".
- **Exception every 14 days:** if the last empty calibration of the BMS (sensor "SOC jump at empty" of the companion
  integration 0.3.0 or later) is longer ago, the brake lets the battery run down to empty once – otherwise the BMS no longer
  calibrates its state of charge at the bottom, and the capacity measurement in "History & report" gets no empty point.
  Without the sensor: no exception.
- Recalculated on an HVS 12.8 with a weak module (10 months of daily archive, this rule night by night): at 3.00 V it would
  have held 8 times (all in November, never above 16 % state of charge), 7 times the 14-day exception would have let the
  battery run empty. Each hold cost at most ~0.3 kWh less from the battery (~1.4 kWh in total); 3 times it would have
  prevented the weak cell from being pulled down to ≈ 2.85 V. At 2.95 V held 6 times, at 3.05 V 12 times.
- Deliberately **not** via the storage control (`block_discharging`): that has no fallback time of its own – if Home Assistant failed,
  discharging would stay blocked even in backup operation. According to Fronius the backup reserve does not apply in backup
  operation (the manual does not say this literally for the reserve – test it before you rely on it). If HA fails, the raised
  reserve stays; the battery is just not discharged any further, and after the start the automation cleans up.
- **With the calibration aid:** the calibration aid works above its stop value (HVS 3.14 V – that is where the windows of
  the SOC fine calibration are) and releases below it; the brake only acts below its threshold (3.00 V) and never while the
  calibration aid is intervening. The 14-day exception allows the empty calibration of the BMS (≈ 2.85 V).
- **Does the reserve hold?** If the battery keeps discharging for 5 minutes despite the raised reserve, the brake writes a
  warning to the logbook. Background: other automations sometimes set the *Modbus storage reserve* (MinRsvPct, e.g. a script
  that resets the rates) – that is a different setting from the backup reserve; how the inverter combines the two is not
  proven.
- Stages "Off", "Observe" (logbook entry on what it would do) and "Active"; the card shows the last two entries with those
  of the charge brake.

**Gentle grid charging (end of charging from the grid)**

- During "Charge from grid" the charge brake does not act – it only works in "Automatic". Without intervention the power you
  set runs until the end: the highest cell then rises from 3.45 to above 3.6 V within a minute or two, and the inverter keeps
  charging in bursts (charging/holding) until the BMS has counted the state of charge to 100 %.
- `fronius_akku_netzladen_sanft_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzladen_sanft_en.yaml) lowers the **grid charge power** of the inverter in two steps at every charge via
  the battery control ("Charge from grid" with control mode `charge_from_grid` – also with the full-charge guard and charge
  & hold): from a highest cell of 3.40 V to 1,200 W, from 3.41 V to 600 W (each lasting for 30 seconds). The step reached
  applies until the end of the charge – after lowering, the cell voltage sags a little.
- It **only writes the grid charge power and only downwards** (never more than the power of the battery control). The power
  of the battery control stays as it is and applies to the next charge. If the battery control writes a higher power in
  between (e.g. because someone changes the power), it lowers it again. It never ends the charge itself – target and maximum
  duration stay with the battery control; afterwards there is nothing to restore. If the stage is set to "Off" or "Observe"
  during the charge, the inverter gets the power of the battery control again.
- If the inverter is briefly unreachable during the charge or Home Assistant restarts, the step still applies afterwards (from package 1.79.6).
  Before, it was forgotten: "Off" then no longer gave the power back, and the charge ran at the lowered power until the end.
- **Recalculated** (HVS 12.8, daily archive 25 January – 28 November 2026 in 2-minute steps, BMS log): in three grid charges
  with 1.4–2.0 kW there were still 210–235 Wh from 3.40 V until the steep rise (highest cell 3.50 V), from 3.45 V only
  0–50 Wh – the 3.45 V of the full-charge guard come too late. At higher power the cell voltage is higher, so 3.40 V comes
  earlier (above 2.6 kW about 1 kWh before). In the fine HA values (every ~20 s) of the grid charges of 28 November (2.0 kW)
  and 29 November (2.5 kW), step 1 would have acted about 7 minutes and step 2 about 3.5 minutes before the steep rise.
  Otherwise the values for step 2 are based on a few charges with around 1.2 kW and are preliminary.
- **Whether it helps the cells is not proven.** The BMS only reports "full" (calibration to 100 %) once a cell reaches
  ≈ 3.65 V – in 191 cases a median of 3.652–3.655 V, the same at any charging power; the time above 3.50 V did not depend on
  the power either. After the first stop the inverter continues in three or four short bursts (20–30 s, "holding" in between)
  at **full** power until the BMS has counted to 100 %. In these bursts the highest cell rose to 3.657 V with 2.0 kW on 28
  November and to 3.692 V with 2.5 kW on 29 November. So lower peaks in the bursts are possible – this will only be proven by
  an observed charge (see Safety).
- **Duration:** charging takes longer – calculated from a few charges, up to the steep rise about 10 minutes more at 2.5 kW
  and up to about 40 minutes more at 4 kW. How long the final phase to 100 % takes with 600 W has not been measured yet (at
  full power the BMS counted to 100 % in about 10–12 minutes). The maximum duration of the battery control is fixed at the
  start; if fewer than 45 minutes are left when step 1 is reached, there is a note in the logbook.
- **With the full-charge guard:** if gentle grid charging is "Active", the guard no longer lowers the power itself (its final
  power from 3.45 V); it keeps its cut-off.
- Stages "Off", "Observe" (logbook entry "would lower …", once per step; the step is also in the memory) and "Active"; the
  card shows the "Gentle grid charging" part below the charge brake and the last two entries with those of the charge brake.
- **Several towers (from package 1.63.0):** input "Power per tower" (or in the card under fine settings): the powers of
  both steps then apply per tower and are multiplied by the number of towers (input "Number of towers", default
  `sensor.byd_towers`; without a valid value one tower, a stage already reached keeps its power). Never more than the power of the battery control.

**Follow-down reserve (winter: hold a reserve without recharging from the grid)**

The idea came from a user request: with little PV in winter you may want to hold a reserve (e.g. 40 %) – but without the
inverter recharging it from the grid. That is exactly what it does when the state of charge drops below the minimum you set
because of the BMS's own consumption.

- **Observed (archive 2026, GEN24 + BYD HVS, minimum 5 %):** when the state of charge falls to 3.0–3.2 %, the inverter
  charges at night with ~415 W up to exactly 5.0 % (20–30 minutes, 125–210 Wh) – about twelve times in 2026. Without
  discharging, the state of charge drops by about 3 points a day, below 20 % as well as between 50 and 80 %. So from 40 % to 5 %
  takes about 12 days. On an HVM it probably drops more slowly, about 1.3 to 1.8 points a day, i.e. 3 to 4 weeks – this is only a
  figure from the forum, from one system.
- **Not proven:** which setting triggers the recharge (backup reserve, SoC minimum in the battery management or Modbus
  storage reserve are all at 5 % here) and whether the threshold is also a good 2 points at higher values. So test before
  choosing "Active" (see Safety). If it is the Modbus storage reserve, `script.reset_charging` resets it to 5 % – then the
  backup reserve is not the right lever.
- `akku_reserve_nachfuehren_en.yaml` [↗ import](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_reserve_nachfuehren_en.yaml) (every 5 minutes): down to the **start value** the battery discharges normally. If the
  state of charge is one full point below the reserve, HA lowers it to the next whole number above the state of charge (1
  point per run, never below the **lower limit**). The reserve thus stays just above the state of charge: the battery gives
  nothing to the house and the inverter has no reason to recharge. When the state of charge reaches the start value again
  (PV), the reserve returns to the start value. Every change only after 10 minutes of confirmation – a single wrong value
  changes nothing; the reserve is never raised above the rounded-down state of charge. If the state of charge is already below
  the start value and nothing is held yet (after switching on or after setting the start value higher), the reserve is raised once
  to the state of charge after the confirmation; until then 10 to 15 minutes pass. Up to 1.62.0 this did not happen if the state
  of charge only fell below the start value during that time, or if the start value was set higher while running. From package 1.30.0 the automation
  also never sets the reserve above 95 % (input "Highest reserve"): a GEN24 did not accept more as backup reserve.
  Restoring the previous reserve is not affected.
- **Recalculated** (model with recharging 1.9 points below the reserve, 22 cases): 10 days of holding without recharging;
  without the automation (reserve fixed at 40 %) 14 recharges. Sensitivity: no recharging as long as the inverter only
  recharges from more than 1.2 points below the reserve – if the automation reads the inverter's own state of charge. If the
  sensor used deviates upwards by up to 0.6 points, 1.8 are needed. Observed: a good 2. So enter the state of charge of the
  inverter (fronius_modbus "State of charge"), not that of byd_hvs. If you lowered it to the rounded-down state of charge
  instead, the house would take almost a full point at every step – the reserve would be gone in a day.
- **Interaction:** pause while charge & hold is running or has not restored its reserve yet, while the discharge brake holds
  the reserve (the inverter may then recharge up to it – that is part of the brake) and usually for another 5 to 15 minutes after it
  releases, until it has cleared its remembered value (from package 1.79.0; if the discharge brake is switched off at exactly that moment, the
  pause ends after about 30 minutes from package 1.80.4, before it lasted until the brake was running again), while the calibration aid is intervening
  and during "Charge from grid"/"Discharge". In backup operation the inverter discharges regardless of the reserve; the
  reserve then follows downwards without confirmation time (up to 5 points per run), so that the inverter does not recharge up
  to the old reserve when the grid returns – after that the state of charge is held once anew. If someone changes the reserve
  by hand, the automation adopts the value. "Off" restores the previous reserve (at most the state of charge).
- **Does the reserve hold? (from 1.62.0, "Active" only)** If the state of charge falls by at least 2 points within at most 2 hours while
  below the reserve, and then by at least one more point within at most one hour, the logbook says "Warning: the battery keeps discharging
  despite the reserve …" and you get a notification (input "Notification when the battery discharges despite the reserve", unchanged in the
  sidebar; at most every 24 hours during the same hold). The automation only warns: it keeps lowering the reserve, because if it stayed
  where it is, the inverter could recharge from the grid up to it. Only the drop below the reserve counts – what the sun charged above it,
  the house may use again. What to check: [Troubleshooting](../docs/guide.md#troubleshooting).
  Recalculated on ten months of recordings of one HVS: no false alarm at rest, each of the roughly 300 simulated
  discharges detected. If the battery discharges more slowly than
  about 1 point per hour, there is no warning.
- **Limits:** as long as the reserve holds, the battery never runs empty – the BMS does not calibrate its state of charge at
  the bottom, the capacity measurement in "History & report" gets no empty point, and the calibration aid does not get its
  turn. Below the lower limit the inverter recharges as usual.
- Stages "Off", "Observe" (calculates the reserve in its memory and writes "would …" to the logbook – the battery keeps
  discharging normally, so only the first step, every 5th point and the lower limit) and "Active"; the card shows the
  "Follow-down reserve" part with start value, lower limit and "holding at … since …".
- Other inverters: the blueprint only needs a state of charge sensor and a number entity for the minimum state of charge or
  reserve; charge & hold, discharge brake and battery mode are optional. Never tested on other inverters.
  **Do not set it to "Active" on Sungrow, SMA or GoodWe** (only from manufacturer documents and user reports, not checked
  ourselves): a Sungrow recharges from the grid as soon as the state of charge is below the reserve – and the automation
  deliberately keeps the reserve up to a good 1 point above the state of charge. SMA and GoodWe store the minimum state of
  charge and the reserve in flash and do not intend them for continuous writing; on an HVS the automation writes about
  3 times a day. If the inverter does not accept the value, it retries every 5 minutes for 30 minutes, then once an hour
  (from 1.62.6; before, always every 5 minutes). "Observe only" writes nothing to the inverter.

**Schedule (charge & hold at set times)**

For tariffs with fixed cheap hours. The automation from `fronius_akku_zeitplan_en.yaml` starts charge & hold at the time you set
and ends it at the end of the time slot. It never writes to the inverter itself.

- **Set the times** in the card, "Schedule" section → "Add time": start, end, weekdays (they apply to the start) and either
  "Charge and hold" up to a target or "Hold only" (no charging from the grid; the level at the start is kept). At most 8 times,
  each at least 30 minutes long, without overlaps. If a target is above 95 %, from 1.30.0 the battery is charged to the
  target and held at 95 % (see "Highest backup reserve" under charge & hold); the card points this out. The same applies to
  "Hold only" with a state of charge above 95 %.
- **Power and maximum duration** come from the battery control. If the maximum duration is too short for the target, only the
  level reached is held. Afterwards the target of the battery control is back at its old value (from 1.61.2, as soon as the
  battery mode is "Automatic" again: if the full charge starts at the end of the time slot, only after it).
- **It decides exactly once, at the start of each time slot.** The schedule skips the slot if the battery mode is not
  "Automatic", if charge & hold is already running (also from "Add a module"), if the full-charge guard wants to charge in that
  time, if less than 15 minutes are left, or with "Hold only" if the state of charge is below 10 %. The schedule takes the guard's
  check time from its fine settings (also after "At night / During the day"). Only if you changed it just in the guard's
  automation, enter it in the schedule, too. If charge & hold has not yet restored its reserve or not yet lifted its discharge
  block (from package 1.79.0), the schedule waits with the decision until that is done.
- **Stepping in by hand:** if you end charge & hold, it does not start again in the same time slot. If you extend "Hold until",
  your time stays. If you take the schedule off "Active" while it is holding, or delete the time, holding ends as well.
- **Stages** "Off", "Observe" (only writes to the logbook what it would do) and "Active". The entries are in the logbook under
  "Battery schedule".
- **Does it pay off?** Only if the electricity is clearly cheaper when charging than when you use it (rule of thumb: at least
  15 % – roughly what charging and discharging lose).
- **If Home Assistant fails while charging,** the inverter keeps charging, in the worst case up to 100 %, and the battery only
  supplies the house again once Home Assistant is back. With the fallback option of the Fronius integration, charging ends after
  about one hour (see [If Home Assistant fails](#if-home-assistant-fails)).
- **Limits:** if you hold every night, the battery rarely gets empty; the BMS then hardly corrects its state of charge at the
  bottom. The schedule cannot merely limit the charging or discharging power.
- Do not use a schedule in the inverter (time-dependent battery control) at the same time; according to the fronius_modbus wiki it
  interferes with the control via Modbus.

Status: 38 sequences in the simulation (`dev/akku-steuerung/test_zeitplan.py`). Tested once as "Active" on a GEN24 10.0
(4 December 2026, 18:00–18:45): the battery charged from 24 to 29 % with 2,500 W and held that level until the end; afterwards the
backup reserve and the target were back to their previous values. A whole night, "hold only" and several times have not run there
yet. Please check the first night.

**Peak loads (highest quarter-hour of the month)**

<img src="../docs/bilder/en/31-peak-loads.png" width="420" alt="Peak loads in the battery control card">

Some grid operators charge for the highest quarter-hour of the month (capacity charge); in Austria this is planned from 2027, by 2028
at the latest, depending on the grid operator. There are three parts for this, each usable on its own:

- **Monthly peak:** the card shows the highest quarter-hour of grid import for the last twelve months. It is counted from the import
  meter, even at stage "Off". If Home Assistant or the meter drops out, that quarter-hour is missing.
- **Limit grid charging:** while the battery control charges from the grid, house and battery together stay below the **limit** from
  the card (default 2 kW). If the house needs a lot, the battery charges more slowly. Charging therefore takes longer and can end at
  the maximum duration before the target is reached. What the house needs on its own cannot be limited; neither can what the inverter
  recharges by itself (e.g. below the backup reserve).
- **Cap peaks** (automation from `fronius_akku_netzziel_en.yaml`): without this part, the battery supplies the house until it is
  empty, and every large load after that runs entirely from the grid. With it, a few hundred watts already come steadily from the
  grid earlier, and the battery keeps some charge for the peaks. Three stages: the emptier the battery, the more grid import
  (default: below 24 % 500 W, below 15 % 1,200 W, below 10 % 1,900 W), only in the chosen months.

Good to know about capping: the inverter draws the set power from the grid even when the sun is shining, and charges the battery with
it. That costs a little more electricity. It only pays off if your grid operator charges for the highest quarter-hour – do the maths
first.

**Cap peaks without web access (experimental, from 1.79.0)**

"Cap peaks" needs the inverter's customer password. This automation (`fronius_akku_spitzen_modbus_en.yaml`) works without it, it only
changes the storage control mode and the discharge limit. You cannot use both at once, the card switches the other one off.

- **How it works:** if the state of charge falls below the level **kept for peaks** (default 20 %), it blocks discharging. The house then runs
  from the grid, charging stays possible. If the house needs more than the limit, it allows the part above it after about 40 seconds, in
  steps of 500 W. Once the state of charge is 3 points above the level, it lifts the block.
- **Already been higher?** If a quarter-hour this month was above the limit, it counts instead of the limit. You have to pay for it anyway.
- **What it brings:** nothing without a demand charge. With one, nothing to a few euros a year by calculation, because more power comes from
  the grid in winter. It has not run on an inverter yet, only in the simulation and in a test Home Assistant.
- **If Home Assistant fails, the block stays**, in winter possibly for days: the battery does not discharge and the house runs from the grid.
  To undo it, use "Reset everything" in the card or set the storage control mode to `auto`.
- **Do not use it with backup power:** whether the inverter releases the battery in a power cut despite the block is not known. With
  sensors for the power cut entered it lifts the block, but only while Home Assistant is running.
- Battery mode, charge & hold, charge brake, calibration aid and manual operation have priority. Below the level the calibration aid does not
  start. The battery runs empty less often, so the BMS calibrates its state of charge less often.
- **Switching it on:** create the automation from the blueprint (required: grid power, "Storage control mode", "Discharge limit"), then turn on
  "Cap peaks without web access" under "Peak loads" in the card. The card sets the stage to "Observe", so "Limit grid charging" does not
  intervene either. If its helper is missing, the card then offers to create it. Watch the logbook for a few days ("Akku Spitzen ohne
  Web"), then choose "Active" yourself.
- **Before you switch off or delete the automation, and before moving to 2.0:** turn the switch or the stage off and wait four minutes until
  the storage control mode is `auto`. 2.0 does not have this function.

**Feed-in**

<img src="../docs/bilder/en/32-feed-in.png" width="420" alt="Feed-in in the battery control card">

Feeds into the grid from the battery at a fixed power during a time slot until it has reached the set state of charge – meant for
summer evenings when the battery is sure to be full again the next day. You set start, end, power, state of charge and months in the
card; in the automation you can enter a solar forecast, then it only feeds in if enough sun is expected tomorrow. With a fixed feed-in
tariff this earns nothing, only with prices that are higher in the evening.

**For capping peaks and for feed-in:**

- Both set the inverter's self-consumption optimisation to a fixed value at the grid connection. Feed-in has priority. At the end it
  is back on "Automatic".
- They pause while charge & hold is running, the battery mode is not "Automatic", another automation is using the control mode or you
  have set your own target under "Self-consumption". If such a target is already set before they start, they report once after 10
  minutes what they are waiting for (from package 1.79.5).
- If you change self-consumption by hand while they are capping or feeding in, they pause after three minutes. They continue when you
  turn the stage on again.
- After writing, they check the target value. If it does not move (for example it stays at 20 W) or the inverter does not accept
  the command, they try again after about two minutes (from package 1.44.7). Only once the value is set does "feeds in …" or
  "draws … from the grid" go to the logbook. If the inverter takes a slightly different value on the first write (e.g. 1,000
  instead of 1,500 W), that counts.
- **If Home Assistant fails, the value stays in the inverter.** When capping, the battery then keeps charging from the grid, in the
  worst case until it is full; when feeding in, it discharges down to the backup reserve. The fallback option of the Fronius
  integration does not help here. "Automatic" under "Self-consumption" in the card takes it back.
- Before you switch off or delete the automation: set both stages to "Off" and wait one minute.

Status: 98 sequences in the simulation (`dev/akku-steuerung/test_lastspitzen.py`). Tested briefly on a GEN24 10.0 (4 December 2026,
15 minutes with 1,000 W of grid import): the import stayed at 1,003 to 1,015 W, the surplus charged the battery. **Not yet tested on a
real system:** whether the battery really absorbs a peak, the feed-in and the limiting of grid charging.

**Winter care (don't let a weak cell sit almost empty for long)**

For winter with little PV and a weak module, from `fronius_akku_winter_schonung_en.yaml` (from package 1.26.0):

- **How it works:** if the state of charge is at most 5 % and the lowest cell is below 3.00 V, a count starts. If that
  lasts 6 hours, it starts charge & hold: charge from the grid to 10 % and hold there for 24 hours. Afterwards the target
  is back as before (if the full charge or "Discharge" by hand starts right then, only afterwards, from 1.61.5) and the count starts again. If the cell rises 0.02 V above the threshold or the state of charge above
  6 % before that, the count ends without charging. It is kept in the memo `input_text.akku_winter_schonung_merker` and
  survives restarts. All values can be changed in the card under "Fine settings".
- **Never writes to the inverter itself:** charging and holding are done by the battery control and charge & hold with
  their power and maximum duration. Charge & hold needs "Charge from the grid up to the target first" (default) for this,
  otherwise it only holds.
- **Pauses** if charge & hold is already running, the battery mode is not "Automatic", an outage is detected, the
  calibration aid is intervening or the full-charge guard wants to charge to 100 % at that time anyway. If the discharge block of charge &
  hold has not been lifted yet, it waits (from package 1.79.0). If you end charge & hold early, it only starts again after a new count.
- **Stages** "Off" (after creation), "Observe" (writes "would charge …" to the logbook) and "Active". In the card it is
  under "Cell protection".
- **Why:** the discharge brake protects the weak cell only while discharging. If the battery then sits idle, a cell with
  high self-discharge keeps sinking. Recalculated on an HVS with a weak module (hourly statistics, just over 10 months):
  at a state of charge of at most 5 %, the lowest cell was below 3.00 V for at least 6 hours twice (in November and
  December, once for 18 hours down to 2.87 V). Each charge from 3 to 10 % takes about 7 % of the capacity from the grid
  (just under 1 kWh at 12.8 kWh).
- **Not proven:** whether sitting almost empty for a long time harms the weak cell and whether 10 % is enough – only the
  manufacturer can say. If you have a warranty claim open, ask the manufacturer or installer before "Active".

Status: 30 sequences in the simulation (`dev/akku-steuerung/test_winter_schonung.py`), German and English. **Not yet run on
a real system.**

**Balancing hold (take the battery into the balancing window once and hold it there)**

For a tower in which one module lags behind in charge, from `fronius_akku_ausgleich_en.yaml` (from package 1.42.0):

- **Sequence:** at the start time (default 17:00) and only below 45 % state of charge it starts charge & hold: charge from the
  grid to the upper target (default 80 %). Once charge & hold holds there, it lowers the target to the window (default 70 %);
  the house discharges the battery into it. It holds there until the end time (default 12:00 the next day). Afterwards the
  target is back as before and the stage on "Observe": one run per "Active". If the battery is charging from the grid at that
  moment (e.g. by the full charge), only after charging (from 1.61.3). "Discharge" by hand aborts the run and goes on down to
  the target of the hold; target and stage are only back as before after that (from 1.61.5).
- **Why from above:** while charging, the cells sit close together on the flat plateau; while discharging, they spread far
  apart. Only when coming from above is the lagging module already down while the others are still up – then the BMS
  balances passively (it discharges the higher cells). In winter the battery is mostly almost empty; there it does not
  balance at all.
- **Checks by cell voltage:** 20 minutes after reaching the window the lowest cell must be above 3.21 V and the spread at
  least 25 mV, otherwise the run ends ("window missed"; a healthy battery ends right there). If the spread stays below 20 mV
  for 45 minutes, it is balanced.
- **Aborts** at a cell above 3.65 V, a state of charge above 85 %, a lowest cell below 3.20 V while holding, a power
  outage, another battery mode, if charge & hold does not hold at the top after 6 hours or if it holds via the discharge
  block. If someone changes the target or "hold until" by hand, it stays out and restores nothing.
  If the two cannot be read for a moment, it waits (from package 1.80.4). The abort above 3.65 V now applies up to 4.0 V; before, it took
  values from 3.8 V for measuring errors.
- **Skips** if charge & hold is already running, the battery mode is not "Automatik", a power outage is detected, the
  calibration aid is intervening, the full-charge guard wants to charge during this time or charge & hold is set in the card
  to "hold via discharge block" or "do not charge from the grid".
- **Never writes to the inverter itself:** charging and holding are done by battery control and charge & hold. If charge &
  hold has not ended 10 minutes after "hold until" (e.g. because its automation is missing), it switches the switch off
  itself.
- **Stages** "Off" (after creation), "Observe" (writes "would start …" to the logbook) and "Active"; helpers
  `input_select.akku_ausgleich` and `input_text.akku_ausgleich_merker` (up to 255 characters) from the helper package. In
  the card it is under "Cell protection". Times and limits are in the automation (inputs). Only "Find the target by itself" (from
  1.77.0, see below) and, from 1.76.0, the window can also be changed in the card (fine settings, helper
  `input_text.akku_ausgleich_werte`): 50 to 80 % in whole percent, at least 5 % below the upper target. Up to 1.75 the automation rounded to 5 %. If in doubt, choose a little
  higher: if the target is too low, the BMS stops balancing altogether. Once lowered, a change takes effect from the next
  run. The upper target also stays as it was at the start while charging.
- **Find the target by itself (experimental, from 1.77.0):** switch in the fine settings of the card or input of the
  automation, off by default. Instead of lowering to a fixed target, the automation compares the modules every minute while
  discharging (median of the cells per module). If one lies at least 15 mV below the others of its tower for 3 minutes, it
  stops the next time the displayed state of charge drops (rounded down to whole percent), but at least 5 % below the upper target. If it finds nothing down to 65 %, the run
  ends ("no window found"). Gap, duration and lower limit are inputs of the automation.
  - **Polling interval:** a single reading is never enough, it takes a second one after it. Best let byd_hvs poll every
    30–60 s. Every 10 minutes (the default of byd_hvs) works too, but the more the house draws, the lower it stops: in the model
    (12.8 kWh) by 1 to 2 % at 400 W, 1 to 3 % at 1 kW, 2 to 4 % at 2 kW, 3 to 7 % at 3 kW. Above that it often stops only at the lower
    limit, from about 4 kW always.
  - **Needs** the module sensors of byd_hvs with the cell voltages (`sensor.byd_tower_1_module_1` …, attribute
    `cell_voltages`) and at least two modules per tower; if they are named differently, enter the prefix in the automation.
  - **If the battery charges in between** (sun; `sensor.byd_power` below −50 W), the gap does not count, and afterwards only once
    the state of charge is as low as before the charging, or the battery was back at the upper target. The gap then differs from
    discharging from the top, and the 15 mV only fit that case. For this the automation remembers the lowest state of charge, so
    it also works if Home Assistant was off during the charging; only if the battery reached the upper target in that time does
    it miss that and stops lower than necessary. Without the power sensor, only the state of charge counts.
  - **It only stops when the displayed state of charge has just dropped.** If the display stands still, the search does not stop:
    a target above the real state could charge the battery from the grid. If the sensor only shows whole percent, it therefore
    stops up to 1 % lower in the model. If the battery is charging in the very minute the display drops, it waits for the next step.
  - **If the automation was off for a while** (from package 1.78.0), the search does not stop right away afterwards but only the next time
    the display drops; the same applies after a jump of more than 4 %. Only if Home Assistant itself was restarted and the sensor stays at
    an old value can the target still be too high. The inverter may then briefly recharge from the grid.
  - **A single wrong reading:** if it is more than 3 % below the target (during the search: below the lower limit, such as 0 %), it only
    counts during a run once it has not changed for 15 minutes. A wrong value that keeps changing does not count after that
    either. A wrong value above that can make the search stop lower or end without a result, never too high. If the BMS really lowers its state of charge by that much, the search therefore ends after 15 minutes at the earliest. If the
    inverter recharges from the grid meanwhile, it ends only once the reserve has been reached again. With "Observe" nothing is filtered, so the logbook may then say "no window found".
  - **If the display lags behind the battery,** the search cannot tell. If the value of the BMS itself lags, the inverter usually
    works with the same value and does not recharge. If it only lags in Home Assistant (e.g. a smoothed sensor), the reserve is
    above the real state: in the model by a good 2 % with a 10-minute lag and 2 kW; then it may recharge.
  - **The fixed target also only applies once the display drops to a new low** – whether the cell values are missing or the search
    is switched off during a run. If the battery charged in between, it therefore holds lower: discharged to 67 %, charged to 77 %
    by the sun, it then holds at 66 instead of 70 %.
  - **If the cell values cannot be read for 15 minutes,** a fixed target applies: the middle one of the last three targets
    found (helper `input_text.akku_ausgleich_gelernt`), otherwise the "window". If they do not change in a tower for 30 minutes,
    they count as unreadable. The battery is not recharged from the grid for this: if the state of charge stands still as well,
    the target stays at the lower limit. Remembered values count for 60 days and only for the same upper target; if the sensor
    "BMS last calibration" of the companion integration is entered in the automation, also only until the next calibration.
  - **"Observe":** if the battery was at the upper target and then discharges by itself, the logbook says "would stop here:
    target … %" or "would have found no window down to 65 %". That shows in advance whether the search finds anything on your
    battery. If the battery came from 100 %, a real run may turn out differently. Which sentence appears depends only on the moment
    at the lower limit: if the cell values were unreadable before or Home Assistant was off, it still says "would have found no
    window"; if they are missing only at that moment, "would not have been able to search".
  - **Not proven:** the extra yield over a fixed target is only calculated. 15 mV and 3 minutes come from the recordings of
    one system. It looks for a lagging module; if only a single cell lags, the search finds nothing.
- **Proven and not proven:** on an HVS with one lagging module the BMS balanced almost all the time in the window at rest.
  How much that changes the gap has not been measured. The limits (3.21 V, 20–25 mV) are read from logs of one firmware and
  not described by the manufacturer. Every charge across the plateau starts a balancing block of about 5 hours in the BMS
  that can hit single cells one-sidedly – so it does not repeat by itself.

Status: 224 sequences in the simulation (`dev/akku-steuerung/test_ausgleich.py`), German and English. **Not yet run on a
real system.**

**Weekly report**

From `akku_wochenbericht_en.yaml` (from package 1.26.0, not only for Fronius): once a week (default Monday 09:00) a
message on what happened with the battery and its control – only if something happened:

- on how many days each automation intervened or would have intervened on "Observe", and warnings – the same logbook
  entries that the check-up of the card shows,
- how often the BMS calibrated itself (sensor "BMS last calibration" of the companion integration, optional),
- how often the inverter recharged the empty battery from the grid at night and what "Charge from grid" charged; with a
  price sensor also roughly what it cost. The amounts are estimated from the state of charge (percentage points × rated
  capacity, without charging losses). If "Charge from grid" runs in daytime, the solar share counts as well.

It counts continuously in the helper `input_text.akku_wochenbericht_merker` (255 characters), from the moment the
automation is created; the first report may cover less than a week. Unchanged, the report appears as a notification in
Home Assistant. With "Link in the notification" (e.g. `/lovelace/control`), `{{ url }}` or the button "Open check-up"
(`{{ knoepfe }}`) opens the card. Status: 14 sequences in the simulation (`dev/akku-steuerung/test_wochenbericht.py`); not
yet run in Home Assistant.

**Buttons in notifications**

From `akku_knoepfe_en.yaml` (from package 1.26.0): carries out the buttons in push notifications of the Home Assistant app.

- **"Not tonight"** in the advance notice of the full-charge guard skips exactly this check time (like "Skip next charge" in
  the card, but only until one minute after the check time).
- **"Stop now"** in the messages of charge & hold switches charge & hold off: grid charging in progress ends, and the
  reserve goes back as with the button in the card.
- **Fixed rules:** from the lock screen you can only stop or skip, never start anything. The buttons only work for the
  people entered in the automation (the user of the app), with no entry for nobody. "Stop now" is valid for at most 12
  hours after the message, "Not tonight" only until the announced check time.
- **To make the buttons appear,** enter a push notification of the app under "Message" in the full-charge guard and in
  charge & hold (instead of or next to the notification in Home Assistant):
  ```yaml
  - action: notify.mobile_app_my_phone
    data:
      title: "{{ title }}"
      message: "{{ message }}"
      data:
        actions: "{{ knoepfe }}"
        url: "{{ url }}"            # iOS: opens the card when tapped
        clickAction: "{{ url }}"    # Android
  ```
  `{{ url }}` is only filled if "Link in the notification" is set in the automation (path of the page with the card, e.g.
  `/lovelace/control`); the card then opens the matching section right away. From package 1.30.0 the path may also point
  to a tab (e.g. `/lovelace/pv#steuerung`): `?aks=…` is then placed before the `#`, where the card reads it. Before, it
  was appended after it and the link only opened the page.

Status: 17 checks in the simulation (`dev/akku-steuerung/test_knoepfe.py`); not yet tried in the app.

## Requirements

- Fronius **GEN24 Plus** with BYD Battery-Box HVS/HVM. fronius_modbus also supports the **Verto Plus**, but it is untested
  with this package.
- Community integration **fronius_modbus** ("Fronius Modbus", [github.com/callifo/fronius_modbus](https://github.com/callifo/fronius_modbus)),
  tested with **1.4.2** – no pre-release (beta) needed. It is in the catalogue: Settings → **Marketplace** →
  search for "Fronius Modbus" → **Install** (HACS: search → Download, then restart Home Assistant), then Settings →
  Devices & services → Add integration → "Fronius Modbus". Versions with a "b" in the name (e.g. 1.5.0b1) are
  pre-releases. Not the built-in "Fronius" integration: it is not enough for this package (it lacks, among other things, the backup reserve and feed-in control). Under
  Settings → Devices & services "Fronius Modbus" must be listed; "Fronius" may be there as well. **Modbus TCP** switched
  on at the inverter and control via Modbus allowed (in the
  Fronius web interface under Communication → Modbus; names depend on the firmware). For "Charge from grid", charging the
  battery from the grid may have to be allowed at the inverter first.
  - **Still using the old "Fronius Modbus" by redpomodoro?** Do not delete it; [switch over](#switching-from-redpomodoro) instead.
- For the web access of fronius_modbus: **GEN24 firmware 1.40.7-1 or later.**
  - **How to tell:** With older firmware (reported with 1.37.6-1) you get "Login failed for the selected Web API role",
    although the password is right in the inverter's web interface. Very likely reason: the login changed with 1.38.6-1, and
    fronius_modbus 1.4.2 only knows the new one (read in the code, not checked on a device). Below 1.40.7-1 fronius_modbus also
    warns about outages with the Solar API switched on.
  - **What to do:** update the firmware, set the password of the chosen role (customer or technician) again in the inverter's
    web interface, restart the inverter and Home Assistant, then log in again in fronius_modbus. The update alone was not
    enough for everyone.
  - **1.42.9-1:** Modbus failed with it for some, for others it runs without problems
    ([report at fronius_modbus](https://github.com/callifo/fronius_modbus/issues/147)).
  - **Without web access:** choose the role "Without the web API (Modbus only)". Then the "Backup reserve", the
    "Self-consumption optimisation" and the "Target feed-in" are missing, among others, so everything that needs "web access" below.
- Community integration **byd_hvs** (state of charge, power, cell numbers).
- For the charge brake and gentle grid charging the sensor `sensor.akku_hochste_zellspannung` (highest cell voltage), for the
  calibration aid and the discharge brake `sensor.akku_tiefste_zellspannung` (lowest cell voltage) – the companion
  integration creates both from 0.9.0 (without it: `helfer/byd_akku_zellen.yaml`, see
  [guide step 5](../docs/guide.md#5-key-figure-sensors)).
- For the charge limit, "Storage Control Mode" and "PV charge limit" of fronius_modbus (the same as for the charge brake).
- For the discharge brake and follow-down reserve, as for charge & hold, the number "Backup reserve" (fronius_modbus with web
  access) and probably backup power set up as well: on one system without backup power the GEN24 did not hold the backup
  reserve, the battery discharged below it (observed on one system, not proven).
- For the calibration aid also the modes `discharge_limit` and `auto` and the number "Discharge limit" of fronius_modbus.
- For charge & hold: **backup power set up at the inverter** (PV Point or Full Backup – otherwise holding does not help in an
  outage, and the inverter may not hold the backup reserve at all, see above) and fronius_modbus **with web access** (user/password of the Fronius web interface in the integration); only then
  does the number "Backup reserve" exist (web API `HYB_BACKUP_RESERVED`). Do not confuse it with "Modbus storage reserve" and
  "SoC Minimum".
- For the schedule, winter care and the balancing hold: battery control and charge & hold set up and tested once by hand;
  for winter care also `sensor.akku_tiefste_zellspannung`, for the balancing hold the key-figure sensors of the companion
  integration (lowest and highest cell voltage, spread).
- For the buttons in notifications: the Home Assistant app (companion app) on the phone.
- For peak loads a meter for the grid import (kWh or Wh) and the current grid power, e.g. from the Fronius Smart Meter.
- For capping peaks and feed-in fronius_modbus **with web access** (select "Self-consumption optimisation" and number "Target
  feed-in").
- Home Assistant 2024.10 or later; fronius_modbus 1.4.2 itself needs 2026.9 or newer.

Tip, independent of the blueprints: for the battery energy in the daily archive (capacity, "Usable capacity"), the energy
meters of the GEN24 are more accurate than the BMS, which reports too little current at low load. In the companion
integration 0.5.0 or later, enter "Storage charging lifetime energy" and "Storage discharging lifetime energy" of
fronius_modbus as the energy meters for battery charged/discharged (with the "SunSpec" integration,
`…_mppt_module_2_lifetime_energy` and `…_mppt_module_3_lifetime_energy` work too; README, step 7).

### Switching from redpomodoro

Do you still have the old "Fronius Modbus" integration by **redpomodoro** (last version 0.1.9)? This package needs the one by
callifo. If you switch over instead of starting from scratch, almost all entities and their history are kept:

1. **Do not delete it:** leave the integration under Devices & services, even if it no longer loads or a message asks you to
   delete it. Otherwise entities and history can be lost.
2. Switch off your own automations that control the battery. If the old integration still runs, also set "Storage Control
   Mode" to "Auto", otherwise charging or a block keeps running during the switch. If it no longer loads, set "Storage Control
   Mode" to "Auto" right after the switch.
3. Take a backup and update Home Assistant to 2026.9 or newer. The old integration no longer loads after that; this is normal.
   Do **not** install a 0.3.x version of "Fronius Modbus" in between: most of the old entities would be lost for good.
4. Swap the integration. The way depends on the version Home Assistant has now:
   - **2026.11 or newer, in the Marketplace:** a repair message asks you to uninstall the old one. Do not do that. Delete only
     the folder `config/custom_components/fronius_modbus` (for example with a file editor or via Samba) and restart Home
     Assistant. Then install "Fronius Modbus" by callifo in the Marketplace and restart once more. Details are in
     [callifo's guide](https://github.com/callifo/fronius_modbus/wiki/Migration#switch-to-this-repository).
   - **2026.9 and 2026.10, in HACS:** first remove the old repository. If HACS asks you to delete the configuration of the
     integration before that, choose "Ignore" and then confirm the removal. Then download "Fronius Modbus" by callifo and restart
     Home Assistant only after that. The other way round, HACS deletes the new files.

   If Home Assistant reports "Integration fronius_modbus not found" in between, do **not** choose "Remove previous
   configurations": that deletes the old entry. Do not add "Fronius Modbus" again at the end either; the old entry is taken
   over.
5. Home Assistant then asks you to log in: choose the role and enter the password of the Fronius web interface (firmware 1.40.7-1
   or later, see above). Without the login the "Backup reserve" is missing, among others.
6. Select sensors with a new entity ID again. Their old values move with them. These are the power sensors and energy counters of
   the PV strings: MPPT1 becomes "MPPT module 0", MPPT2 becomes "MPPT module 1". Often the power sensors and energy counters for
   charging and discharging the battery change too: if the system language of Home Assistant is German, if you renamed the inverter
   device, or if you gave these battery sensors entity IDs of your own. Check here:
   - **Settings → Dashboards → Energy** (if that opens the Energy dashboard, tap the pencil at the top right, on a phone ⋮ → "Edit dashboard"). The cards of this
     package calculate with the counters there as well.
   - **Settings → Devices & services → BYD HVS/HVM Logger → Configure**, if "Battery charged – energy counter" and "Battery
     discharged – energy counter" are set there.
   - **Your dashboards, automations and scripts.** Options and states have new names there too, for example `charge_from_grid`
     instead of "Charge from Grid" for the control mode. "Storage power" is gone; there are separate sensors for charging and
     discharging power. Only then switch your automations back on.

**Already deleted?** Read [this section](https://github.com/callifo/fronius_modbus/wiki/Migration#if-you-already-deleted-019)
before you set it up again. The old entities only come back at the first setup, and only until about 30 days after deleting.
**Already went through 0.3.x?** Then the history can still be
[copied to the new entities](https://github.com/callifo/fronius_modbus/wiki/Migration#if-you-already-went-through-03x).

As of December 2026, according to callifo's description and the source code. We have not tried the switch ourselves.

## Installation

1. **Helpers:** the easiest way is in the card (from battery control card 0.28.0): put the card from step 5 on the
   dashboard, then, as an admin, **"Helpers of the package missing" → Show → Create** – no file and no restart
   ([Creating helpers in the card](../docs/guide.md#creating-helpers-in-the-card)). Or with the file (stay with **one**
   way): copy `fronius-gen24/akku_steuerung_helfer_en.yaml` to `/config/packages/`. In `configuration.yaml`:
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
   Check the configuration, restart Home Assistant. Use either this file or the German one, not both. Then set the
   **target state of charge** once (e.g. 100 %): a new helper from the file starts at the lowest value 10 %, and "Charge
   from grid" would then end right away (target reached). "Create helpers" in the card sets 100 % itself from package
   1.43.3. The companion integration (0.9.0 or later) provides the highest cell voltage; without it also install
   `helfer/byd_akku_zellen.yaml`.
2. **Blueprints:** the easiest way is the **↗ import** links in the table above (or under Settings → Automations &
   scenes → Blueprints → "Import blueprint" enter the file's GitHub address). If you prefer copying: put the `…_en.yaml`
   files into `/config/blueprints/automation/ha-byd-hvs-hvm-logger/`. Stick to **one** way, otherwise you get the
   blueprint twice. Updates: the card shows when a blueprint is older than the package and updates it at the press of
   a button ([Updating blueprints in the card](../docs/guide.md#updating-blueprints-in-the-card)). By hand it still
   works with "Re-import blueprint" or by copying again
   ([Updates](../docs/guide.md#updates-cards-arrive-by-themselves-blueprints-and-helpers-do-not)).
3. **Create the automations:** the two basics – **battery control** and **charge & hold** – are created by the card
   from battery control card 0.30.0, blueprint file included: once the helpers exist, it shows admins
   **"Setup: the automation is missing for …" → Show** – check the entities of the inverter, preview, create. The
   automation for battery control is created switched off; "Switch on …" is a separate step
   ([Setup in the card](../docs/guide.md#setup-in-the-card)). For all others – or if you prefer to do it by hand:
   create one automation from each blueprint. Only the entities of fronius_modbus are required
   (storage control mode, PV charge limit, grid charge power, grid discharge power); the rest has defaults that match the
   helpers. Switch off older automations that control the same things first.
   - **Calibration aid** (optional): if you do not want it, do not create an automation from
     `fronius_akku_kalibrierhilfe_en.yaml` (its three helpers do no harm – or delete them from the helper package).
   - **Charge & hold** (optional): `fronius_akku_laden_halten_en.yaml`; only the number "Backup reserve" is required. Also
     enter the "Storage Control Mode" (recommended, the same one as in the battery control) and, for detecting an outage,
     "Backup mode" (Fronius integration) and/or "Grid status" (fronius_modbus). Test it before you use it for real (see
     Safety). If you want to hold via the discharge block (from package 1.33.0, see "Optional: hold via discharge block"),
     it needs the "Storage Control Mode" and the helper `input_boolean.akku_halten_sperre_eingriff`.
   - **Charge block** (for "Add a module", optional, needs charge & hold): `fronius_akku_ladesperre_en.yaml`; only the
     "Storage Control Mode" of fronius_modbus is required.
   - **Full-charge guard** (optional): `fronius_akku_vollladen_en.yaml`; enter the **power helper that the battery control
     uses** (default `input_number.akku_ladeleistung`). Start with the stage "Remind".
   - **Discharge brake** (optional): `fronius_akku_entlade_bremse_en.yaml`; only the number "Backup reserve" is required; use
     the same state of charge as for charge & hold and the same sensors for detecting an outage.
   - **Charge limit** (optional): `fronius_akku_lade_grenze_en.yaml`; required are "Storage Control Mode" and "PV charge
     limit" (the same as for the charge brake); enter the same sensors as for charge & hold for detecting an outage. It is
     "Off" after creation. From package 1.53.0 (battery control card 0.41.0) the card creates it too (setup, as above).
     If you use the charge brake, update its blueprint too (from package 1.53.0 it hands back to the charge limit when
     releasing).
   - **Gentle grid charging** (optional): `fronius_akku_netzladen_sanft_en.yaml`; required are "Storage Control Mode" and
     "Grid charge power" of fronius_modbus (the same as in the battery control); also enter the **power helper of the battery
     control** (default `input_number.akku_ladeleistung`).
   - **Follow-down reserve** (optional): `akku_reserve_nachfuehren_en.yaml`; only the number "Backup reserve" is required; use
     the state of charge of the inverter (fronius_modbus "State of charge"). If you also enter it in charge & hold, change battery
     control and balancing hold as well. Set the start value in the card afterwards (the helper is at 5 % after creation).
   - **Schedule** (optional, needs charge & hold): `fronius_akku_zeitplan_en.yaml`; only the number "Backup reserve" is required
     (the same as for charge & hold). Set the times in the card afterwards.
   - **Peak loads** (optional): `fronius_akku_lastspitzen_en.yaml`; required are the grid import meter, the grid power, "Storage
     control mode" and "Grid charge power"; also enter the **power helper of the battery control**.
   - **Cap peaks and feed-in** (optional, one automation for both): `fronius_akku_netzziel_en.yaml`; required are "Self-consumption
     optimisation", "Target feed-in" and "Storage control mode". Everything else is set in the card.
   - **Cap peaks without web access** (optional, experimental): `fronius_akku_spitzen_modbus_en.yaml`; required are the grid power,
     "Storage control mode" and "Discharge limit". Read the section "Cap peaks without web access" first.
   - **Winter care** (optional, needs charge & hold): `fronius_akku_winter_schonung_en.yaml`; only the number "Backup reserve"
     is required (the same as for charge & hold); enter the same sensors for detecting an outage. It is "Off" after creation.
   - **Balancing hold** (optional, needs charge & hold): `fronius_akku_ausgleich_en.yaml`; only the number "Backup reserve"
     is required (the same as for charge & hold); use the same state of charge sensor as for charge & hold and battery control, and
     the same sensors for detecting an outage. It is "Off" after creation.
   - **Weekly report** (`akku_wochenbericht_en.yaml`) and **buttons in notifications** (`akku_knoepfe_en.yaml`) are optional.
     For the weekly report enter the message and, if you have one, a price sensor; for the buttons the people who may use them.
4. Set **charge brake, charge limit, gentle grid charging, calibration aid, discharge brake, follow-down reserve, schedule, peak loads and feed-in to
   "Observe" first**
   (see Safety).
   Switch winter care to "Active" only after "Observe" and an answer from the manufacturer, the balancing hold only after
   a few days on "Observe".
   **Fine settings** (from package 1.23.0, optional): with the text helpers "Battery … settings" from the helper
   package (`input_text.akku_halten_werte`, `…_vollladen_werte`, `…_reserve_werte`, `…_netzladen_sanft_werte`, `…_entlade_bremse_werte`, `…_kalibrierhilfe_werte`, from 1.26.0 `…_winter_schonung_werte`, from 1.76.0 `…_ausgleich_werte`) values that
   otherwise exist only in the automation can be changed in the card. If you create the helpers in the UI: type text,
   maximum length 120, entity IDs as above (a name like "Battery full charge settings" gives a different ID: rename the
   entity ID afterwards) – or select your own helper in the automation under "Fine settings (text, optional)".
5. **Card** (the resource `akku-steuerung-card.js` must be included). Via dashboard → add card → "Akku-Steuerung" the
   card fills in the helpers of this package itself from 0.18.1 on (the charge brake if its helper exists – from 0.28.0
   also if there are no helpers at all yet). Up to 0.18.0 it only added `mode_entity`, and the sliders, state of charge
   and charge brake were missing. If the helpers from step 1 are missing, the card shows a yellow box at the top from
   0.25.0 on, with the missing helpers and a link to this section; from 0.28.0 it offers admins right below to create
   them. From 1.43.0 (Home Assistant 2024.11 or newer) "Edit card" shows a form: view, language, rated capacity, who may
   operate it and which parts appear. A part's own helpers are kept; everything else stays YAML (**Show code editor** in
   the window). By hand:
   ```yaml
   type: custom:akku-steuerung-card
   mode_entity: input_select.akku_modus
   power_entity: input_number.akku_ladeleistung
   target_entity: input_number.akku_ziel_ladestand
   duration_entity: input_number.akku_hochstdauer
   end_entity: input_datetime.akku_steuerung_ende
   soc_entity: sensor.byd_state_of_charge
   capacity_kwh: 12.8          # nominal capacity for the C value and the timeline; without the line from byd_hvs (type × modules × towers; without the "Type" sensor from the cells per module)
   # max_power_w: 10240        # only if needed: battery reference power in W (otherwise from fronius_modbus, without it 12800)
   brake: true                 # "Charge brake" part with the helpers of this package (gentle grid charging, calibration
                               # aid and discharge brake appear as soon as their helper exists; brake: { grid: false },
                               # { calibration: false } or { discharge: false } hides them)
   # Follow-down reserve appears as soon as its helper exists (reserve_follow: false hides it,
   # reserve_follow: { reserve: number.… } sets the reserve entity, otherwise the backup reserve is searched for)
   # Schedule, peak loads and feed-in appear in the same way (schedule: false, peaks: false or feed_in: false hides them)
   # self_consumption: true    # "Self-consumption" part (from 0.16.0, default with compact); false = off
   modes: [Automatik, Laden aus Netz]   # hides "Discharge" if the inverter does not accept it
   compact: true               # short: header + one chip per automation; a chip opens the "Automations" window
   # review: { days: 10 }      # check-up at the top of the window (default with compact); review: false = off
   # layout: page              # own "Control" page with every function (from 0.18.0, instead of compact)
   # timeline: false           # hide the timeline at the top of the "Control" page (from 0.22.0)
   # reset_all: false          # hide the "Reset everything" button at the bottom of the "Control" page (from 0.38.0)
   # manual_entity: false      # hide manual mode (from 0.44.0; default input_datetime.akku_handbetrieb_bis)
   # capacity_test_entity: false  # hide "Measure capacity" (from 0.49.0; default input_text.akku_kapazitaet_test)
   # winter care appears as soon as its helper exists (from 0.24.0; winter: false hides it)
   # balancing hold likewise (from 0.35.0; balance: false hides it)
   # charge limit likewise (from 0.41.0; charge_cap: false hides it)
   # soc_decimals: 0           # decimals of the state of charge at the top (0–2); without it, from 0.56.0, one if tenths are
                               # available (own soc_entity or byd_hvs tower sensor with one tower), otherwise whole percent
   reset_script: script.akku_raten_zuruecksetzen   # only if you created it, see "Reset the rates"
   ```
   - `admin_only` (default `true`) only hides the controls in the card for non-admins. The actual lock in the background is
     the list of user IDs in the battery control blueprint.
   - `blueprints: false` switches off the line "Blueprints older than the package" and the window "Update blueprints"
     (otherwise shown to admins, see
     [Updating blueprints in the card](../docs/guide.md#updating-blueprints-in-the-card)).
   - `helpers: false` switches off the line "Helpers of the package missing" and the window "Create helpers" (otherwise
     shown to admins, see [Creating helpers in the card](../docs/guide.md#creating-helpers-in-the-card)).
   - `setup: false` switches off the line "Setup: the automation is missing for …" and the window "Setup" (otherwise
     shown to admins, from 0.30.0, see [Setup in the card](../docs/guide.md#setup-in-the-card); with 2.0 from 0.41.1
     always off).
   - The "Reset" button of the card calls `script.reset_charging` if `reset_script` is missing – that script only exists if
     you create it yourself.
   - **Reset everything** (from 0.38.0, only on the "Control" page, for admins): ends whatever is running, sets every
     function on "Active" to "Off" (except charge brake, charge limit and discharge brake) and returns the inverter to automatic. Every
     function cleans up by itself; if the inverter is still stuck after 5 minutes, the card sets control mode and
     optimisation to "auto" and calls the reset script (`reset_script`, otherwise `script.reset_charging`, only if it
     exists) – never while a brake is intervening, the charge limit is limiting or during backup power. With the "BYD HVS/HVM
     Manager" integration (2.0) hidden from 0.38.2; back from package 1.67.0 as soon as 2.0 can run the reset itself. More in the [guide](../docs/guide.md#own-page-control).
   - **Manual mode** (from 0.44.0, "Control" page, for admins): "1 h" / "4 h" / "End" set the helper `manual_entity`
     (default `input_datetime.akku_handbetrieb_bis`); until then the battery control automation (blueprint from package
     1.56.0) does not reset the inverter. The box names what still intervenes; "Reset everything" ends it. Hidden
     without the helper; with 2.0 it appears from package 1.57.0 as soon as 2.0 reports its helper.
   - **Measure capacity** (from 0.49.0, package 1.63.0, "Control" page, for admins): for a test full → empty → full it
     sets the interfering stages from "Active" to "Observe" (full charge to "Remind"), remembers them in the helper
     `capacity_test_entity` (default `input_text.akku_kapazitaet_test`, "Create helpers") and restores them
     afterwards. Writes nothing to the battery or the inverter. More in the
     [guide](../docs/guide.md#measuring-capacity-manual-test).
   - Optional for the line "Inverter: …": `storctl_entity`, `outwrte_entity`, `inwrte_entity` (sensors for StorCtl_Mod,
     OutWRte, InWRte) and `charge_entity` / `discharge_entity` (storage charge and discharge power). Without the two,
     the card (0.30.2 or later) takes the storage charge and discharge power sensors of fronius_modbus if there is
     exactly one of each; otherwise the header shows no charging text (before, it always said "idle").
   - `max_power_w`: the battery's reference power in W (WChaMax). The card uses it to turn the rates OutWRte/InWRte
     (percent) into kW, e.g. "force charging with up to 5.12 kW". From 0.52.0 (package 1.68.0), without the line it
     takes the maximum of the fronius_modbus numbers (PV charge limit, discharge limit, grid charge/discharge power),
     without fronius_modbus 12800; up to 0.51.0 it was always 12800. You only need the line if the card gets it wrong.
     `max_power_w: 12800` counts as no line (up to package 1.67.0 it was in the example above as the "default").
   - **Charge & hold** appears as soon as the helper `input_boolean.akku_laden_halten` exists: button "Start …", field "Hold
     until" with quick choice +6/+12/+24 h, status ("charging to 90 % · then holding until …", "holding 90 % until …"). The
     backup reserve is searched for (`number.…backup_reserve` or `number.…notstromreserve`); other entities with
     `hold: { reserve, backup, switch, until, before, values, block, block_marker, discharge_marker, discharge_block }`,
     `hold: false` hides the part. While the charge block ("Add a module") is active, the status says "charging blocked
     (adding a module)". When charge & hold holds via the discharge block (from 0.29.0), it says "holding at … % until … ·
     discharging blocked, charging stays possible"; set `discharge_block: true` only if the method is switched on in the
     automation instead of in the fine settings.
   - **Full charge** appears as soon as `input_select.akku_vollladen` exists; `full: false` hides the part,
     `full: { mode, last, days, active }` sets other helpers. From 0.23.0 with "Skip next charge" (up to package 1.37.0 "Skip tonight") as soon as
     `input_datetime.akku_vollladen_aussetzen` exists (`full: { skip }` sets another helper).
   - **Winter care** (from 0.24.0) appears under "Cell protection" as soon as `input_select.akku_winter_schonung` exists;
     `winter: false` hides it, `winter: { mode, memo, values, cell_min }` sets other entities.
   - **Balancing hold** (from 0.35.0) appears under "Cell protection" as soon as `input_select.akku_ausgleich` exists;
     `balance: false` hides it, `balance: { mode, memo }` sets other entities. If the "charge & hold" automation is missing,
     it shows "No automation – switches nothing".
   - **Charge limit** (from 0.41.0) appears under "Cell protection" as soon as `input_select.akku_lade_grenze` exists:
     slider "At most", switch "Always limit" and slider "From SOC"; `charge_cap: false` hides it,
     `charge_cap: { mode, values, memo }` sets other helpers. While it is limiting, the header says "Charging is limited"
     and the "Control mode" tile "Charging at most …" – not "controlled from outside".
   - **Schedule** (from 0.16.0) appears as soon as `input_select.akku_zeitplan` exists; `schedule: false` hides the part,
     `schedule: { mode, plan, memo }` sets other helpers.
   - **Self-consumption** (from 0.16.0) appears with `compact: true` if fronius_modbus has the select "Self-consumption
     optimisation"; `self_consumption: true` shows it without `compact` as well, `false` hides it,
     `self_consumption: { mode, target }` sets other entities. See
     [Self-consumption](#self-consumption-your-own-target-at-the-grid-meter).
   - **Peak loads** and **feed-in** (from 0.17.0) appear as soon as `input_select.akku_lastspitzen` or
     `input_select.akku_einspeisen` exists; `peaks: false` and `feed_in: false` hide them,
     `peaks: { mode, values, months, memo }` and `feed_in: { mode, values, memo }` set other helpers.
   - **Fine settings** (from 0.19.0, admins only): expandable at the end of charge & hold, full charge, follow-down reserve,
     gentle grid charging, discharge brake, calibration aid, feed-in, winter care and balancing hold – values that otherwise exist only in the
     automation (check time, powers, voltages, days …). The card finds the automation through its stage helper, reads its
     inputs and writes only changed values to the automation's JSON helper; without an entry the input applies. Needs the
     blueprints from package 1.23.0 and the text helpers (see installation, step 4); otherwise it shows a hint.
     From 0.26.0 charge & hold also has "Highest backup reserve"; the row only appears with the blueprint from package
     1.30.0. From 0.29.0 there is also "Hold via discharge block (Modbus)" (blueprint from package 1.33.0).
     The window of the balancing hold is there from 0.60.0 (blueprint from package 1.76.0), "Find the target by itself
     (experimental)" from 0.61.0 (blueprint from package 1.77.0).
   - **Compact view** (`compact: true`): at the top state of charge, status and mode buttons, below one chip per automation
     (charge & hold, schedule, full charge, follow-down reserve, charge brake, gentle grid charging, calibration aid, discharge brake,
     peak loads, feed-in)
     with its stage – highlighted while it is intervening. A chip opens the "Automations" window at that part. The sliders
     for power, target and maximum duration only appear after "Charge from grid". On the phone the window fills the screen;
     the ✕ stays at the top while scrolling.
   - **In the new view** (from package 1.17.0): the same settings under `control:` of the `akku-neo-card`, then the control is
     below the cells – see the [guide](../docs/guide.md#everything-in-one-view-new--classic).
   - **Check-up** (from 0.21.0, formerly "Recap"; default with `compact: true` and `layout: page`, otherwise
     `review: true`): at the top of the "Automations" window or of the "Control" page, per automation from the logbook a
     bar of the last 7 days (stepped in, would have stepped in, warning, off) and a verdict: "off", "check" (there were
     warnings), "acting", "ready" (active, has not stepped in yet), "not switching" (set to "Active", but nothing carries it
     out) and "partly" (only one task of load peaks is running; both from 1.79.0), "decide" (would have stepped in, observing for at least 3 days),
     "collecting" or "waiting". A summary at the top. Tapping opens the function with a chart: state of charge and backup
     reserve of the last 7 days with a dot for every intervention; for the follow-down reserve also the reserve it would
     have set on "Active". It counts days, not messages (the calibration aid reports hourly while observing); for the full
     charge, days on which its flag was on count as well. `review: { days: 14 }` only if the recorder keeps the logbook
     that long (default 10 days). Messages of the English blueprints are recognised from package 1.18.0.
     From package 1.64.0 a warning that has been dealt with can be **acknowledged** per automation: it turns grey and no
     longer counts towards the verdict and the chip; a new warning is red again. Stored in the HA user data (per user, all
     devices).
   - **Settings at a glance** (from 0.21.0, "Control" page): control mode, backup reserve, grid charge power and grid
     target as tiles at the top, each with the function currently holding it; yellow if changed from outside.
   - **Timeline** (from 0.22.0, "Control" page): a chart from 12 hours back to 24 hours ahead – state of charge, forecast
     from consumption profile and solar forecast, reserve, sun and the interventions from the check-up; below it "Coming
     up" (end of holding or charging, schedule, full charge due, when the reserve is reached). With "Plan charge & hold"
     you drag a point to the target and "hold until" (arrow keys work too); the card shows duration, energy from the grid
     and, with an electricity price in the energy settings, the cost. "Start plan" enters the values and opens the
     confirmation of charge & hold – nothing starts before that. Planning is only possible when nothing charges or holds.
     `timeline: false` hides the timeline.
   - **Jump from messages:** if the page address contains `?aks=<function>` (e.g. `?aks=full`, `?aks=hold`, `?aks=rev`;
     before a `#tab`), the card opens that function or the check-up right away – the links in the messages use this.
   - **"Control" page** (`layout: page`, from 0.18.0, package 1.22.0): every function grouped into charging, reserve,
     cell protection and grid, each with its state and a switch; tapping a name shows its settings, what it needs and
     what it gives way to. Easiest as a tab of its own next to "Battery" in the new view
     ([guide](../docs/guide.md#own-page-control)).
   - Behind this line, while charging, is the estimated time ("full ~18:40", with "Charge from grid" until the target "80 %
     ~18:10"), while discharging "lasts until ~06:30" until the reserve (`reserve: 5` or `reserve_entity`). `eta: false` hides
     it.
   - **"Lasts until":** instead of using the present power, the card calculates hour by hour with the consumption per time of
     day (median of the last 14 days) and the solar forecast of the energy settings; it learns from the last nights how many
     kWh one percent is. If PV covers the consumption in the morning before the reserve is reached: "lasts until the sun
     (~08:40, 12 % left)". Recalculated with real nights, but with the measured PV instead of the forecast: "until the sun" was
     almost always right, the time until the reserve was ~1 h too early on average; with the real forecast it gets less
     accurate. If the state of charge jumps at the bottom (weak cell) or something charges from the grid, it is not right.
     `night: { forecast_factor: 0.8 }` scales the forecast (if it is too high in winter), `night: false` uses the simple
     calculation. Without a solar forecast in the energy settings the simple calculation is used.

## Example: charge & hold at a set time

**The "Schedule" blueprint is easier** (from package 1.20.0, see above): several times, weekdays and "Hold only" right in the card.
This example is for those who prefer a single automation. Do not use both at the same time.

With a tariff that has fixed cheap hours, an automation can start charge & hold by itself every night: it charges from the
grid to 60 % from 23:02, holds that level until 05:00 and then restores the previous target. This only pays off if the
electricity is clearly cheaper when charging than when you use it (rule of thumb: at least 15 % – roughly what charging and
discharging lose).

Required: the battery control and charge & hold are set up and were tested by hand once ("Test charge & hold" under Safety).
Then create a new, empty automation under Settings → Automations & scenes, choose "Edit in YAML" in the ⋮ menu, paste the text
and adapt `at`, `ziel` (target) and `bis` (until). The values `Automatik` and `Aktiv` stay German, as in the helpers:

```yaml
alias: "Battery: charge & hold at a set time"
mode: queued
variables:
  ziel: 60          # charge from the grid up to this state of charge (in %)
  bis: "05:00"      # hold until this time
triggers:
  - trigger: time
    at: "23:02:00"  # start; a few minutes past the full hour
    id: start
  - trigger: state
    entity_id: input_boolean.akku_laden_halten
    from: "on"
    to: "off"
    id: ende
actions:
  - choose:
      # Start: only from "Automatic", only if not already holding and no full charge is due
      - conditions:
          - condition: trigger
            id: start
          - condition: state
            entity_id: input_select.akku_modus
            state: Automatik
          - condition: state
            entity_id: input_boolean.akku_laden_halten
            state: "off"
          - condition: template
            value_template: >-
              {% set voll = states('input_datetime.akku_zuletzt_voll') %}
              {% set voll = 0 if voll[-8:] == '00:00:00' else as_timestamp(voll, 0) %}  {# 00:00:00 = not known yet #}
              {% set m = states('input_text.akku_vollladen_merker') %}
              {% set v = (m | from_json).t | default(0) | float(0) if m.startswith('{') else 0 %}
              {% set fehl = v > 0 and voll < v - 60 %}  {# the guard's last attempt did not get full #}
              {% set voll = v if v > 0 and voll >= v - 60 and voll <= v + 46800 else voll %}  {# like the guard: after its own charge from its start #}
              {% set tage = states('input_number.akku_vollladen_tage') | float(14) %}
              {% set t = today_at('01:00') %}  {# check time of the full-charge guard #}
              {% set pruefung = as_timestamp(t if t > now() else t + timedelta(days=1)) %}
              {{ not (is_state('input_select.akku_vollladen', 'Aktiv') and voll > 0
                      and pruefung - voll >= tage * 86400 - 1800
                      and not (fehl and pruefung - v < 3 * 86400)) }}  {# after a failed attempt only after "New attempt" (3 days) #}
        sequence:
          - action: input_number.set_value    # remember the previous target
            target:
              entity_id: input_number.akku_halten_ziel_vorher
            data:
              value: >-
                {% set alt = states('input_number.akku_halten_ziel_vorher') | float(0) %}
                {{ alt if alt >= 10 else states('input_number.akku_ziel_ladestand') | float(80) }}
          - action: input_number.set_value
            target:
              entity_id: input_number.akku_ziel_ladestand
            data:
              value: "{{ ziel }}"
          - action: input_datetime.set_datetime
            target:
              entity_id: input_datetime.akku_halten_bis
            data:
              timestamp: >-
                {% set t = today_at(bis) %}
                {{ as_timestamp(t if t > now() else t + timedelta(days=1)) }}
          - action: input_boolean.turn_on
            target:
              entity_id: input_boolean.akku_laden_halten
      # End (time reached, by hand or power outage): target as before
      - conditions:
          - condition: trigger
            id: ende
          - condition: numeric_state
            entity_id: input_number.akku_halten_ziel_vorher
            above: 9
        sequence:
          - action: input_number.set_value
            target:
              entity_id: input_number.akku_ziel_ladestand
            data:
              value: "{{ states('input_number.akku_halten_ziel_vorher') | float(80) }}"
          - action: input_number.set_value
            target:
              entity_id: input_number.akku_halten_ziel_vorher
            data:
              value: 0
```

- **It does not start** if the battery mode is not "Automatic", if charge & hold is already running, or if the full-charge
  guard is set to "Active" and a full charge is due at its next check (otherwise the guard would not get its turn). If its check
  time is not 01:00 (also with "During the day": the time the card shows), change it in the template here, too.
- **Power and maximum duration** come from the battery control. The maximum duration has to be long enough for the target,
  otherwise only the level reached by then is held.
- **Only on certain days:** add a condition `condition: time` with `weekday: [mon, tue, wed, thu, fri]` under
  `conditions` in the "Start" part.
- **Switching it off:** turn the automation off – but not while it is holding, otherwise the changed target may stay.
- **If Home Assistant fails while charging,** the inverter keeps charging, in the worst case up to 100 %, and the battery
  only supplies the house again once Home Assistant is back. With the fallback option of the Fronius integration, charging ends
  after about one hour (see [If Home Assistant fails](#if-home-assistant-fails)).
- Do not use a schedule in the inverter (time-dependent battery control) at the same time; according to the fronius_modbus
  wiki it interferes with the control via Modbus.
- If you hold every night, the battery rarely gets empty; the BMS then hardly corrects its state of charge at the bottom.
- This example cannot merely limit the charging or discharging power at certain times.

Status: the sequence was simulated with the blueprint and checked for validity by Home Assistant, but has not yet run on a real
system. Please check the first night.

## Self-consumption: your own target at the grid meter

Normally the GEN24 regulates to 0 W at the grid meter. If the system has a second storage unit that also regulates to 0 W, the two
sometimes work against each other. Then it helps to give one of them a few watts of feed-in as its target. From card 0.16.0 there is
the "Self-consumption" part for this – without a blueprint and without helpers:

- **Automatic:** the inverter regulates to 0 W by itself.
- **Own target:** choose 0 to 200 W of feed-in → "Change". At night these watts come from the battery; 20 W are at most 0.5 kWh a
  day. Without a second storage unit this usually brings nothing.
- This part does not offer grid draw as a target (negative value): the battery could keep charging from the grid with no end. If the
  inverter already has such a value, the card warns. Only "Cap peaks" sets one, supervised by its automation.
- The value stays in the inverter even if Home Assistant is not running. "Automatic" takes it back.

Required: fronius_modbus **with web access** and the select "Self-consumption optimisation". When you change it, the value stored in
the inverter applies first; the card sets the chosen one right after that.
Do not change it while charging from the grid or while charge & hold starts or ends: writing via web access disturbed Modbus for up
to 70 seconds in the test with the backup reserve. With self-consumption nothing stood out in the test; during a charge it has not been
tested.

Status: tested on a GEN24 10.0 (4 Dec 2026, 15 minutes at 20 W, battery discharging at about 540 W): 4 W of grid draw on average before,
16 W of feed-in during the test, 4 W of draw again afterwards. Not tested with a second storage unit.

## Reset the rates (GEN24)

After manual control, the charge/discharge rates (InWRte/OutWRte) of the GEN24 sometimes stay below 100 % even though the
control mode is `auto` again – then the battery does not charge or discharge as expected. The remedy is a script that sets the
rates to 100 %, entered in both blueprints under "Additional actions" and in the card as `reset_script`. Example with the Home
Assistant integration **Modbus** (its own `modbus:` hub to the inverter, in addition to fronius_modbus):

```yaml
script:
  akku_raten_zuruecksetzen:
    alias: Battery – reset rates
    sequence:
      - action: modbus.write_register   # StorCtl_Mod = 0 (no setpoint)
        data: { hub: <HUB>, slave: <ID>, address: 40348, value: 0 }
      - action: modbus.write_register   # OutWRte = 100.00 %
        data: { hub: <HUB>, slave: <ID>, address: 40355, value: 10000 }
      - action: modbus.write_register   # InWRte = 100.00 %
        data: { hub: <HUB>, slave: <ID>, address: 40356, value: 10000 }
```

Adapt `<HUB>` and `<ID>` (Modbus device address of the inverter). The addresses apply to storage model 124 in the register
format "int + SF" (counting from 0, as the Modbus integration expects) – compare them with the Modbus documentation of Fronius
before the first run.

## If Home Assistant fails

Grid charging, charge block, charge brake, calibration aid and the discharge block of charge & hold set limits via Modbus. If Home Assistant fails, they stay in the
inverter. Since version 2026.11, **Home Assistant's own Fronius integration** (not fronius_modbus) can catch this: Settings →
Devices & services → Fronius → ⋮ → Reconfigure → "Revert the power and battery limits if Home Assistant stops". It is off by
default.

- The inverter then drops the limits one hour after they were last sent. While Home Assistant is running, the integration sends
  them again every 15 minutes.
- Tested on a GEN24 10.0 (firmware 1.42.9-1): grid charging at 1,000 W ended about 60 minutes after the limit was last sent.
  Charge block, discharge block, charge brake and calibration aid depend on the same register, but this was not measured there.
- Requirement: the Fronius integration is set up for the same inverter, and control via Modbus is allowed on the inverter.
- It can take up to 20 minutes after charging starts until the protection is armed.
- The backup reserve is not affected. Charge & hold and the discharge brake keep holding the battery (charge & hold only if it
  holds via the backup reserve and not via the discharge block). The target value of capping peaks and feed-in stays as well.
- It only acts if Home Assistant or the Fronius integration fails. If only fronius_modbus or the automation hangs, the
  integration keeps the limit alive.
- **Do not disable** the Fronius integration while this option is on. The hour then stays in the inverter, but nobody
  renews it any more: the control mode jumps back to "auto" 60 minutes after it was written, even in the middle of
  "Charge from grid" (observed in December 2026 on a GEN24 with the Fronius integration disabled). The battery control
  restores it at its check every 5 minutes, and charge & hold does the same for its discharge block.
- Once Home Assistant is back, the battery control resumes an unfinished "Charge from grid" until the target or the maximum
  duration is reached.

**After a crash:** Home Assistant only saves helpers every 15 minutes and on a normal shutdown. From package 1.79.0 on, the automations
therefore save their state right at the start and, where needed, at the end of an intervention. If Home Assistant crashes, they still know after the
restart what they changed on the inverter. They carry on and undo it at the end as usual. Before, a raised reserve, a charge limit or a
block could stay in place. While Home Assistant is down, everything on the inverter stays as it was; only with the Fronius option above
are the limits set via Modbus dropped after about an hour. What you set in the card, for example a stage, is saved by the card from package
1.79.5 on: 5 seconds after the last change and when you leave the page. Shortly after a change of the battery mode or charge & hold this
can take up to 4 minutes. What you change outside the card can still be lost: have a quick look after a crash.

## If the BYD sensors drop out briefly

When a poll of the battery fails, byd_hvs from 0.9.0 on reports all its sensors as "unavailable" until the next poll: for about 20 to 40
seconds with a polling interval of 30 seconds, for a little over 10 minutes with the default of byd_hvs (600 seconds). After a restart of Home
Assistant it takes up to about two and a half minutes. A few of these per day are normal. From package 1.79.0 the rule is then, **for
15 minutes at most: what is running keeps running, and nothing new starts.** After that the value counts as not readable.

| Function | Short dropout | Longer than 15 minutes |
|---|---|---|
| Charge limit | The limit stays. | It is lifted. |
| Cap peaks, feed-in | Stage, power and a pause stay. | It ends. |
| Gentle grid charging "per tower" | A stage already reached keeps its power, a new one waits. | A stage already reached keeps its power. |
| Charge brake | The limit stays, it is not lowered any further. | It is lifted. |
| Calibration aid | The limit stays. | It is lifted, the run does not count. |
| Balancing hold | The check of the window and the search for the target wait. | The window counts as missed, the fixed target replaces the search. |
| Charge & hold | It waits up to 3 minutes for the state of charge. After that it does not start and says so. While holding, the reserve stays as it is. | As after 3 minutes. |

A power outage, stage "Off", another battery mode and charge & hold still act at once during this time. If you take the state of charge from
the inverter (`sensor.fronius_modbus_…`), you will hardly notice these dropouts. Are the sensors gone much more often? Then a second program
usually keeps the connection to the BMU open, for example Be Connect.

## Safety

- **Observe first:** run the charge brake on "Observe" for a few charging days and check in the logbook when and how far it
  would brake. Only then choose "Active".
- **After every manual control** (blueprint, card, Fronius app or directly via fronius_modbus) check that the control mode is
  `auto` again and the rates are at 100 % – otherwise reset the rates. The battery control checks this itself every 5 minutes
  from package 1.15.0 (see "Check" above); test run: with "Automatic", set the control mode to `charge_from_grid` by hand –
  after 5 minutes at the latest it must be `auto` again, with the notification "Battery control corrected".
- **Only one control via Modbus:** do not run a second control via Modbus at the same time, e.g. the charge power
  limit of the BYD-Logger or the battery control of evcc. They write the same inverter settings as fronius_modbus and
  would otherwise overwrite each other. The same applies to a schedule in the inverter (time-dependent battery control) –
  exception: the [manual capacity test](../docs/guide.md#measuring-capacity-manual-test), only for its discharge.
  From package 1.47.0 the battery control warns when the control mode falls back right after its correction.
- The inverter may refuse **discharging to the grid** (it then falls back to e.g. `pv_charge_limit`). In that case hide
  "Discharge" in the card with `modes`.
- The charge brake only acts in the battery mode "Automatic". During "Charge from grid" or "Discharge" it does not brake; when
  charging from the grid, gentle grid charging takes over.
  The same applies to the calibration aid; it also waits while the charge brake is intervening or charge & hold is running.
- While the calibration aid is intervening, house load above the limit comes from the grid – that costs a few hundred
  watt-hours of grid power per night.
- **Test the discharge brake:** a few nights on "Observe" and check in the logbook ("Battery discharge brake") when it would
  brake. For a trial run of "Active", set the threshold in the automation to just above the current lowest cell while the
  battery is discharging below 25 %: the backup reserve must rise to the state of charge and the battery must stop. Then trigger
  the script that resets the rates (or anything that sets the Modbus storage reserve to 5 %) once and check that the battery
  stays stopped. With the stage "Off" the old reserve must be back. Then set the threshold back to 3.00 V.
- **Test gentle grid charging:** first "Observe" for a few grid charges and check in the logbook ("Battery gentle grid
  charging") when it would lower the power. For "Active", watch one grid charge, best from about 75 % state of charge (around
  3 kWh of grid power): at 3.40 V the grid charge power must drop to 1,200 W, at 3.41 V to 600 W; the power of the battery
  control stays. Then compare with an earlier grid charge at full power: peak of the highest cell, minutes above 3.50 V, number
  of changes charging/holding (history in HA) and in the BMS log the voltage at "Start end SOC calibration" and the number of
  charging bursts to 100 %.
- **Test follow-down reserve:** first a few days on "Observe" and look at the logbook ("Battery follow-down reserve"). Check the
  lever (costs a few hundred Wh of grid power): at night, with the battery at rest, set the backup reserve by hand to 3 points
  above the state of charge. If the inverter recharges from the grid within about 15 minutes, the backup reserve is the right
  lever; then set it back immediately. If it does not recharge, repeat with the SoC minimum of the battery management – then this
  automation does not work with the backup reserve. For "Active": set the start value just below the state of charge and check the
  next day that the reserve has followed and the history shows no charging from the grid.
- **Test charge & hold before you rely on it** – each step on its own, watching the card:
  1. Hold without charging: target = current state of charge, "Hold until" in one hour, start. The card shows "holding … %"; the
     backup reserve in the Fronius web interface is at this value; the battery does not discharge any further, the house takes its
     power from the grid. Then end it and check that the old reserve is back.
  2. Charge and hold: target 5–10 % above the state of charge, short holding time.
  3. Power outage (only if you have backup power set up and know how to disconnect your house from the grid safely – or with your
     installer): disconnect the grid while holding and check that the battery supplies the house. This is the part that has to
     work in any case; it depends on the inverter, not on Home Assistant.
- **Test holding via discharge block** (only if you switch it on) – in daylight and with an eye on the card:
  1. Hold without charging: target = current state of charge, "Hold until" in 30 minutes, start. The card shows "holding at
     … % · discharging blocked", the storage control mode of fronius_modbus is on `block_discharging`, the battery does not
     discharge, the house takes its power from the grid; the backup reserve stays as it was.
  2. End it: the control mode is back on `auto`, the rates are at 100 %, and the battery discharges again.
  3. Charge and hold: target 5–10 % above the state of charge, short holding time. The block is only set after charging –
     from package 1.38.0 directly: the logbook shows "control mode set directly to “block_discharging”" for the battery
     control, the control mode jumps from `charge_from_grid` straight to `block_discharging` (never `auto` in between), and
     the battery power goes from charging to 0 W without discharging briefly.
  4. Power outage: what the inverter does with the block in backup operation has not been tested. If you have backup power
     set up, check it as in step 3 above (disconnect the grid: does the battery supply the house?) – once with Home
     Assistant running and outage sensors entered, once without. Until then use the backup reserve for announced outages.
- **Test the schedule:** first a few nights on "Observe" and look at the logbook ("Battery schedule"). For "Active", create a time in
  the evening that starts in a few minutes, lasts 30 minutes and is 5 % above the state of charge: charge & hold must start and end
  by itself; afterwards target and backup reserve are back at their old values and the control mode is `auto`.
- **Test capping peaks and feed-in:** first a few days on "Observe" and look at the logbook ("Battery peak loads", "Battery feed-in").
  For "Active" with feed-in, create a time slot that starts in a few minutes, with low power and a state of charge just below the
  current one: the meter must show the feed-in, and at the end self-consumption must be back on "Automatic". For capping, watch the
  grid import at the meter once the battery drops below the first stage.
- **Test the full-charge guard:** first a few weeks on "Remind". For a trial run of "Active": set the helper "Battery last full"
  to a date more than 14 days ago with a time other than 00:00 (exactly 00:00:00 means "not known yet", which the guard
  replaces with "now" within 10 minutes) and the check time to 5 minutes from now (in the card under fine settings; if none is set there, in the automation); then check that "Charge from grid"
  starts with target 100 %, and cancel with "Automatic" – target, power and duration must be back at the old values. Then set the
  check time back.
- **Test winter care:** first a few nights on "Observe" and look at the logbook ("Battery winter care") to see when it
  would charge. For "Active" wait for an answer from the manufacturer. For a trial run, set the threshold in the fine
  settings just above the lowest cell and "Low for" to 1 hour while the battery is almost empty: charge & hold must start,
  charge to 10 % and hold; afterwards target and backup reserve are back as before. Then set the values back.
- **Test the charge limit:** first a few sunny days on "Observe" and look at the logbook ("Battery charge limit"). For
  "Active" on a sunny morning with the battery below 100 %: when it charges with more than 80 % of the limit, the storage
  control mode must be `pv_charge_limit` and the PV charge limit at the limit; the battery charges at most that much. When
  it has not charged for 2 minutes (evening), the control mode must be back on `auto`.
- **Test the balancing hold:** first a few days on "Observe" and look at the logbook ("Battery balancing hold"): at the
  start time it says "would start …" or "would skip: …". For one run choose "Active" when the battery is below 45 % in the
  afternoon and nobody needs charge & hold until the next noon. Afterwards the stage is back on "Observe", target and backup
  reserve as before. Switch on "Find the target by itself" on "Observe" first and wait until the battery discharges
  through 80 to 65 % by itself once. The logbook then says "would stop here …" with a target between 65 and 75 %, or "would have
  found no window down to 65 %" (no module lags clearly enough). If it says "would not have been able to search", the cell values
  could not be read: check the prefix of the module sensors, the attribute `cell_voltages`, at least two modules per tower and
  values no older than 15 minutes.
- **Test the buttons:** start charge & hold briefly and tap "Stop now" in the message on the phone – charge & hold must end.
  With another person or no entry nothing may happen.
- **Test the charge block** (before you need it for installing a module), on a day with surplus PV:
  1. In the battery cells card under "Add a module", set the target to the current state of charge (rounded), "Hold until" in one
     hour, and start "Bring to target and hold".
  2. After about a minute: the card shows "✓ Charging blocked", the storage control mode is `block_charging`, and the battery does
     not charge despite the surplus PV (the surplus goes to the grid). If it does charge, the warning comes after 5 minutes – then
     the block has no effect on this inverter.
  3. "Stop": control mode `auto` again, backup reserve and target state of charge back at the old values, the battery charges again.
- The **lock** of the battery control (allowed user IDs) does not apply to the switch "Battery charge & hold", the schedule,
  winter care, the balancing hold, self-consumption, peak loads and feed-in: anyone who may switch them can also charge the battery from the grid or discharge it to
  the grid. In the card only admins can operate them (`admin_only`).
- After a power outage that Home Assistant did not notice (e.g. because it was off itself), holding continues until "Hold until"; the
  inverter can then recharge from the grid up to the reserve.
- The manual does not say how quickly the inverter recharges by itself when the state of charge drops below the backup reserve (forum
  reports: it recharges from the grid if that is allowed). That is why the automation never sets the reserve above the state of charge
  reached.
- The cell name in the logbook comes from the cell number of tower 1 (`sensor.byd_tower_1_voltage_max_cell_no`); with several towers
  the highest cell can be in another tower.
- Use at your own risk: the automations write control registers of the inverter.
