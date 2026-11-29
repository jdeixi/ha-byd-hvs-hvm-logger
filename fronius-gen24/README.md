# Fronius GEN24 + BYD: Akku-Steuerung, Laden & Halten, Lade-Bremse und Kalibrierhilfe

Vier Automation-Blueprints und ein Helfer-Paket für eine BYD Battery-Box Premium HVS/HVM am Fronius GEN24 Plus.
Sie passen zur Karte `custom:akku-steuerung-card`.

| Teil | Datei | wofür |
|---|---|---|
| Helfer | `fronius-gen24/akku_steuerung_helfer.yaml` | Modus, Leistung, Ziel, Höchstdauer, Ende, Laden & Halten und die Einstellungen der Lade-Bremse |
| Steuerung | `blueprints/automation/fronius_akku_steuerung.yaml` | Automatik / Laden aus Netz / Entladen mit Ziel-Ladestand und Höchstdauer, optional mit Sperre |
| Laden & Halten | `blueprints/automation/fronius_akku_laden_halten.yaml` | auf das Ziel laden und bis zu einer Uhrzeit halten (z. B. vor einer angekündigten Abschaltung); bei Stromausfall gibt der Wechselrichter selbst frei |
| Lade-Bremse | `blueprints/automation/fronius_akku_lade_bremse.yaml` | Zellschutz: senkt die PV-Ladeleistung, wenn die höchste Zelle zu hoch steigt |
| Lade-Bremse · Kalibrierhilfe | `blueprints/automation/fronius_akku_kalibrierhilfe.yaml` | begünstigt die SOC-Feinkalibrierung des BMS: begrenzt nachts bei niedrigem Ladestand das Entladen |

## Was die Blueprints tun

**Akku-Steuerung (Modus, Ziel, Ende)**

- „Laden aus Netz“ → Speicher-Steuermodus `charge_from_grid`, Netz-Ladeleistung = eingestellte Leistung.
- „Entladen“ → `discharge_to_grid`, Netz-Entladeleistung = eingestellte Leistung.
- „Automatik“ → `auto`, danach optional eigene Aktionen (z. B. Raten zurücksetzen, siehe unten).
- Beim Start eines Modus: Ende = jetzt + Höchstdauer. Ziel erreicht (Laden ≥ Ziel, Entladen ≤ Ziel) oder Ende
  erreicht → zurück auf „Automatik“ und Meldung. Eine geänderte Leistung gilt sofort. Nach einem Neustart von
  Home Assistant wird ein inzwischen abgelaufener Modus beendet.
- **Sperre (optional):** Sind Benutzer-IDs eingetragen, nimmt die Automation Änderungen aller anderen Benutzer zurück –
  an den Helfern und direkt am Steuermodus bzw. an der Netz-Lade-/Entladeleistung – und meldet das.
  Auf „Automatik“ stellen darf jeder. Änderungen durch Automationen und Integrationen sind immer erlaubt.
  Benutzer-ID: Einstellungen → Personen → Reiter Benutzer (erweiterter Modus) → Benutzer anklicken → „ID“.
  Nicht abgedeckt: Skripte, die jemand direkt ausführt.

**Laden & Halten (Notstromreserve)**

<img src="../docs/bilder/de/07-akku-steuerung.png" width="420" alt="Akku-Steuerung mit Laden & Halten">

Für den Fall, dass der Netzbetreiber eine Abschaltung ankündigt oder der Akku aus einem anderen Grund bis zu einem
Zeitpunkt voll bleiben soll. Gehalten wird nicht über eine Modbus-Sperre, sondern über die **Reservekapazität
(Notstromreserve)**, die der Wechselrichter von Haus aus hat. Laut
[Fronius-Anleitung (Symo GEN24)](https://manuals.fronius.com/html/4204260315/de.html), Abschnitt Batteriemanagement,
entlädt sich die Batterie im netzgekoppelten Betrieb nicht unter die Reservekapazität; im Notstrombetrieb gilt der
manuell eingestellte Mindest-Ladezustand nicht, die Batterie entlädt sich bis zum vom Hersteller vorgegebenen Minimum.
Die Reserve ist genau für den Notstrom da: **Bei einem Stromausfall gibt der Wechselrichter den Akku selbst frei –
auch wenn Home Assistant dann nicht läuft.** Wörtlich für die Reservekapazität steht das so nicht in der Anleitung;
darum vor dem Ernstfall testen (Sicherheit, Punkt 3).

- Schalter „Akku Laden & Halten“ an (in der Karte: „Laden & Halten“ → „Halten bis“ wählen → Starten): Die bisherige
  Notstromreserve wird gemerkt (`input_number.akku_halten_reserve_vorher`).
- Liegt der Ladestand unter dem Ziel, stellt die Automation den Akku-Modus auf „Laden aus Netz“ – das Laden übernimmt
  wie gewohnt die Akku-Steuerung mit ihrer Leistung, ihrem Ziel und ihrer Höchstdauer. Ohne Netzladen (Einstellung im
  Blueprint) wird nur gehalten, was da ist.
- Ist das Laden beendet, wird die Notstromreserve auf den erreichten Stand gesetzt (höchstens das Ziel). PV darf
  weiter darüber laden; die Lade-Bremse arbeitet in dieser Zeit normal, denn der Akku-Modus steht auf „Automatik“.
  **Während des Ladens aus dem Netz greift die Lade-Bremse nicht** (wie bei „Laden aus Netz“ immer) – dann schützt nur
  die gewählte Leistung; für ein Ziel von 100 % eine kleine Leistung wählen.
  Wird das Ziel während des Haltens angehoben, lädt sie noch einmal nach. Ließ sich die Reserve nicht anheben, versucht
  sie es alle 15 Minuten erneut; die Karte zeigt so lange eine Warnung.
- Ende – Uhrzeit „Halten bis“ erreicht, Schalter aus, „Entladen“ gewählt oder Stromausfall erkannt (optional:
  Sensor „Backup-Modus“ an bzw. „Netzstatus“ von fronius_modbus `off_grid`/`off_grid_operating`, 30 s lang; **nicht**
  „Netzverbindung“ – die meldet `disconnected` auch bei vorhandenem Netz, wenn der Wechselrichter nachts nicht
  einspeist): Ein laufendes „Laden aus Netz“ wird beendet und
  die gemerkte Notstromreserve zurückgeschrieben. Gelingt das nicht (Wechselrichter nicht erreichbar), versucht es
  die Automation alle 15 Minuten und nach jedem Neustart erneut; die Karte zeigt so lange
  „Notstromreserve steht noch auf … %“.
- „Halten bis“ wird auf höchstens 3 Tage begrenzt (einstellbar 1–14).
- Warum nicht „Entladen sperren“ (`block_discharging`): Wie sich die Modbus-Speichersteuerung im Notstrombetrieb
  verhält, steht nicht in der Fronius-Anleitung, und bei einem Ausfall von Home Assistant bliebe die Sperre stehen.
  Die Notstromreserve ist dagegen eine Einstellung des Wechselrichters mit beschriebenem Verhalten.

**Lade-Bremse**

- Alle 30 s: Erreicht die höchste Zelle den Startwert (Standard 3,45 V), wird die PV-Ladebegrenzung auf 80 % der
  aktuellen Ladeleistung gesetzt (auf 100 W gerundet), dann weiter in 20-%-Schritten, nie unter die Mindestleistung
  (Standard 1,8 kW).
- Gelöst wird unter dem Freigabewert (Standard 3,37 V), bei vollem Akku (≥ 99,5 %), wenn nicht mehr geladen wird,
  bei Stufe „Aus“ oder wenn der Akku-Modus nicht „Automatik“ ist: PV-Ladebegrenzung auf die Freigabeleistung
  (Standard 12 800 W), Steuermodus zurück auf `auto`, danach optional eigene Aktionen.
- Stufen: „Aus“, „Nur beobachten“ (nur Logbuch, kein Eingriff) und „Aktiv“. Jeder Schritt steht im Logbuch bei
  der Entität „Akku Lade-Bremse“ (mit Zellname wie `M4.16`, Spannung, Ladeleistung, Ladestand).
- Wird der Wechselrichter von außen umgestellt, setzt sich die Bremse zurück.

**Lade-Bremse · Kalibrierhilfe (SOC-Feinkalibrierung)**

Das BYD-BMS rechnet seinen Ladestand (SOC) über den Strom mit und stellt ihn nur an bestimmten Punkten nach. Neben
dem Vollladen gibt es die **„SOC calibration fine“**: Läuft die tiefste Zelle bei kleinem Strom (höchstens ~1,9 A je
Turm, etwa 2 Stunden lang) durch ein Spannungsfenster, setzt das BMS den Ladestand auf einen festen Wert – bei 10–30 °C

| tiefste Zelle | HVS → SOC | HVM → SOC |
|---|---|---|
| 3150 mV | 9 % | – |
| 3180 mV | – | 8 % |
| 3190 mV | 18 % | – |
| 3200 mV | 22 % | – |
| 3220 mV | – | 18 % |
| 3235 mV | – | 20 % |

(±5 mV; Werte aus den BMS-Registern 288–359, im BMS-Log als „SOC calibration fine“.) Im Alltag kommt das selten
zustande: Nachts zieht das Haus meist mehr als 1,9 A × Akkuspannung (bei einer HVS 12,8 rund 1 kW).

- Die Kalibrierhilfe begrenzt im Zeitfenster (Standard 02:00–10:00) und unter einem Ladestand (Standard 30 %) die
  Entladeleistung auf **Strom × Türme × Akkuspannung** (Standard 1,7 A je Turm, auf 100 W abgerundet) – Steuermodus
  `discharge_limit`, Zahl „Entladebegrenzung“ von fronius_modbus. Was das Haus mehr braucht, kommt so lange aus dem Netz.
- **Vollständiger Durchgang:** Ist sie mindestens 2 Stunden am Stück aktiv und fällt die tiefste Zelle danach unter
  „Durchgang fertig unter“ (HVS 3,14 V, HVM 3,17 V) – oder hört der Akku von selbst auf zu entladen, weil die Reserve
  erreicht ist –, hatte das BMS seine Gelegenheit. Dann löst sie, merkt sich den
  Zeitpunkt in `input_datetime.akku_kalibrierhilfe_zuletzt`, meldet es (Aktion frei wählbar, Standard: Benachrichtigung
  in HA) und hilft frühestens nach der Pause (Standard 3 Tage) wieder.
- Gelöst wird außerdem am Ende des Zeitfensters, sobald der Akku lädt, bei Stufe ≠ „Aktiv“, bei Akku-Modus
  ≠ „Automatik“ und solange die Lade-Bremse eingreift; danach frühestens nach einer Stunde wieder. Begrenzt wird nur,
  wenn der Wechselrichter auf `auto` steht; ist er gerade nicht erreichbar, wartet sie.
- Stufen wie bei der Lade-Bremse: „Aus“, „Nur beobachten“ (einmal je Stunde ein Logbuch-Eintrag, was sie tun würde)
  und „Aktiv“. Einträge stehen im Logbuch bei der Entität „Akku Kalibrierhilfe“; die Karte zeigt die letzten zwei
  zusammen mit denen der Lade-Bremse.
- **Ehrlich gesagt:** Das ist eine Hilfe, kein Befehl – die Kalibrierung lässt sich beim BYD-BMS nicht auslösen, nur
  begünstigen. Und **ob** das BMS kalibriert hat, sieht Home Assistant nicht: byd_hvs liefert das BMS-Log nicht, und
  der gemeldete Ladestand ändert sich dabei nicht. In einem halben Jahr Logger-Daten mit 17 Kalibrierungen laut
  BMS-Log (z. B. „5 → 22 %“) blieb der gemeldete SOC jedes Mal unverändert und lief danach normal weiter. Nachsehen
  lässt es sich in BYD Be Connect oder im BYD-Logger (Ereignis „SOC calibration fine“; die Zeit dort ist UTC).
  Wer eine Zelle hat, die schon unter 2,9 V fällt, lässt die Hilfe besser aus.

## Voraussetzungen

- Fronius **GEN24 Plus** mit BYD Battery-Box HVS/HVM.
- HACS-Integration **fronius_modbus**; am Wechselrichter **Modbus TCP** eingeschaltet und die Steuerung über Modbus
  erlaubt (in der Fronius-Weboberfläche unter Kommunikation → Modbus; Bezeichnungen je nach Firmware-Stand).
  Für „Laden aus Netz“ muss das Laden der Batterie aus dem Netz am Wechselrichter gegebenenfalls erst erlaubt werden.
- HACS-Integration **byd_hvs** (Ladestand, Leistung, Zellnummern).
- Für die Lade-Bremse der Sensor `sensor.akku_hochste_zellspannung`, für die Kalibrierhilfe
  `sensor.akku_tiefste_zellspannung` – beide aus `helfer/byd_akku_zellen.yaml`.
- Für die Kalibrierhilfe zusätzlich die Modi `discharge_limit` und `auto` sowie die Zahl „Entladebegrenzung“ von
  fronius_modbus.
- Für Laden & Halten: **Notstrom am Wechselrichter eingerichtet** (PV Point oder Full Backup – sonst hilft das Halten
  bei einem Ausfall nichts) und fronius_modbus **mit Web-Zugang** (Benutzer/Passwort der Fronius-Weboberfläche in der
  Integration); nur dann gibt es die Zahl „Notstromreserve“ (Web-API `HYB_BACKUP_RESERVED`). Nicht verwechseln mit
  „Modbus Speicherreserve“ und „SoC-Minimum“.
- Home Assistant ab 2024.10.

## Einbau

1. **Helfer:** `fronius-gen24/akku_steuerung_helfer.yaml` nach `/config/packages/` kopieren. In `configuration.yaml`:
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
   Konfiguration prüfen, Home Assistant neu starten. Zusätzlich `helfer/byd_akku_zellen.yaml` einbauen
   (liefert die höchste Zellspannung).
2. **Blueprints:** die Dateien nach `/config/blueprints/automation/ha-byd-hvs-hvm-logger/` kopieren, oder unter
   Einstellungen → Automationen & Szenen → Blueprints → „Blueprint importieren“ die Rohdatei-URL angeben.
3. **Automationen anlegen:** aus jedem Blueprint eine Automation erstellen. Pflicht sind nur die Entitäten von
   fronius_modbus (Speicher-Steuermodus, PV-Ladebegrenzung, Netz-Ladeleistung, Netz-Entladeleistung); der Rest hat
   Vorgaben, die zu den Helfern passen. Ältere Automationen, die dasselbe schalten, vorher abschalten.
   Die Kalibrierhilfe ist optional; wer sie nicht will, legt aus `fronius_akku_kalibrierhilfe.yaml` keine Automation an
   (ihre drei Helfer stören nicht – oder aus dem Helfer-Paket löschen).
   Laden & Halten ist ebenfalls optional: Automation aus `fronius_akku_laden_halten.yaml`, Pflicht ist dort nur die
   Zahl „Notstromreserve“; für die Ausfall-Erkennung „Backup-Modus“ (Fronius-Integration) und/oder „Netzstatus“
   (fronius_modbus) eintragen. Vor dem ersten echten Einsatz testen (siehe Sicherheit).
4. **Lade-Bremse und Kalibrierhilfe zuerst auf „Nur beobachten“** stellen (siehe Sicherheit).
5. **Karte** (Ressource `akku-steuerung-card.js` muss eingebunden sein):
   ```yaml
   type: custom:akku-steuerung-card
   mode_entity: input_select.akku_modus
   power_entity: input_number.akku_ladeleistung
   target_entity: input_number.akku_ziel_ladestand
   duration_entity: input_number.akku_hochstdauer
   end_entity: input_datetime.akku_steuerung_ende
   soc_entity: sensor.byd_state_of_charge
   capacity_kwh: 12.8          # Nennkapazität für die C-Angabe
   max_power_w: 12800
   brake: true                 # Teil „Lade-Bremse“ mit den Helfern aus diesem Paket (Kalibrierhilfe erscheint,
                               # sobald ihr Helfer existiert; brake: { calibration: false } blendet sie aus)
   modes: [Automatik, Laden aus Netz]   # „Entladen“ ausblenden, falls der Wechselrichter es nicht annimmt
   reset_script: script.akku_raten_zuruecksetzen   # siehe unten
   ```
   - `admin_only` (Standard `true`) blendet die Bedienung nur in der Karte für Nicht-Admins aus. Die eigentliche
     Sperre im Hintergrund ist die Liste der Benutzer-IDs im Steuerungs-Blueprint.
   - Der Knopf „Zurücksetzen“ der Karte ruft `script.reset_charging` auf, wenn `reset_script` fehlt –
     dieses Skript gibt es nur, wenn man es selbst anlegt.
   - Optional für die Zeile „Wechselrichter: …“: `storctl_entity`, `outwrte_entity`, `inwrte_entity`
     (Sensoren für StorCtl_Mod, OutWRte, InWRte) und `charge_entity` / `discharge_entity`.
   - **Laden & Halten** erscheint, sobald der Helfer `input_boolean.akku_laden_halten` existiert: Knopf „Starten …“,
     Feld „Halten bis“ mit Schnellwahl +6/+12/+24 h, Status („lädt auf 90 % · hält danach bis …“, „hält 90 % bis …“).
     Die Notstromreserve wird gesucht (`number.…notstromreserve`); andere Entitäten mit
     `hold: { reserve, backup, switch, until, before }`, `hold: false` blendet den Teil aus.
   - Hinter dieser Zeile steht beim Laden die geschätzte Uhrzeit wie im Energiefluss („voll ~18:40“, bei „Laden aus
     Netz“ bis zum Ziel „80 % ~18:10“), beim Entladen „reicht bis ~06:30“ bis zur Reserve (`reserve: 5` oder
     `reserve_entity`). `eta: false` blendet sie aus.

## Raten zurücksetzen (GEN24)

Nach manueller Steuerung bleiben beim GEN24 die Lade-/Entladeraten (InWRte/OutWRte) mitunter unter 100 % stehen,
auch wenn der Steuermodus wieder `auto` ist – dann lädt oder entlädt der Akku nicht wie erwartet. Abhilfe ist ein
Skript, das die Raten auf 100 % setzt, eingetragen in beiden Blueprints unter „Zusätzliche Aktionen“ und in der
Karte als `reset_script`. Beispiel mit der Home-Assistant-Integration **Modbus** (eigener `modbus:`-Hub zum
Wechselrichter, zusätzlich zu fronius_modbus):

```yaml
script:
  akku_raten_zuruecksetzen:
    alias: Akku – Raten zurücksetzen
    sequence:
      - action: modbus.write_register   # StorCtl_Mod = 0 (keine Vorgabe)
        data: { hub: <HUB>, slave: <ID>, address: 40348, value: 0 }
      - action: modbus.write_register   # OutWRte = 100,00 %
        data: { hub: <HUB>, slave: <ID>, address: 40355, value: 10000 }
      - action: modbus.write_register   # InWRte = 100,00 %
        data: { hub: <HUB>, slave: <ID>, address: 40356, value: 10000 }
```

`<HUB>` und `<ID>` (Modbus-Geräteadresse des Wechselrichters) anpassen. Die Adressen gelten für das
Speichermodell 124 im Registerformat „int + SF“ (Zählung ab 0, wie die Modbus-Integration sie erwartet) –
vor dem ersten Lauf mit der Modbus-Dokumentation von Fronius vergleichen.

## Sicherheit

- **Erst beobachten:** Die Lade-Bremse einige Ladetage auf „Nur beobachten“ laufen lassen und im Logbuch prüfen,
  wann und wie weit sie bremsen würde. Erst dann „Aktiv“ wählen.
- **Nach jeder manuellen Steuerung** (Blueprint, Karte, Fronius-App oder direkt über fronius_modbus) prüfen, dass
  der Steuermodus wieder `auto` ist und die Raten auf 100 % stehen – sonst Raten zurücksetzen.
- **Entladen ins Netz** kann der Wechselrichter ablehnen (er fällt dann z. B. auf `pv_charge_limit` zurück).
  In dem Fall „Entladen“ in der Karte mit `modes` ausblenden.
- Die Lade-Bremse greift nur im Akku-Modus „Automatik“. Während „Laden aus Netz“ oder „Entladen“ bremst sie nicht.
  Dasselbe gilt für die Kalibrierhilfe; sie wartet außerdem, solange die Lade-Bremse eingreift.
- Während die Kalibrierhilfe eingreift, kommt Hauslast über dem Grenzwert aus dem Netz – das kostet je Nacht ein paar
  hundert Wattstunden Netzbezug.
- **Laden & Halten vor dem Ernstfall testen** – jeder Schritt einzeln, mit Blick auf die Karte:
  1. Halten ohne Laden: Ziel = aktueller Ladestand, „Halten bis“ in einer Stunde, starten. Die Karte zeigt
     „hält … %“; die Notstromreserve in der Fronius-Weboberfläche steht auf diesem Wert; der Akku entlädt nicht
     weiter, das Haus nimmt den Strom aus dem Netz. Danach beenden und prüfen, dass die alte Reserve wieder steht.
  2. Laden und Halten: Ziel 5–10 % über dem Ladestand, kurze Haltezeit.
  3. Stromausfall (nur, wer Notstrom eingerichtet hat und weiß, wie er sein Haus sicher vom Netz trennt – oder mit
     dem Installateur): während des Haltens das Netz trennen und prüfen, dass der Akku das Haus versorgt.
     Das ist der Teil, der „jedenfalls funktionieren“ muss; er hängt am Wechselrichter, nicht an Home Assistant.
- Die **Sperre** der Akku-Steuerung (erlaubte Benutzer-IDs) gilt nicht für den Schalter „Akku Laden & Halten“: Wer ihn
  schalten darf, kann darüber auch „Laden aus Netz“ auslösen. In der Karte bedienen ihn nur Admins (`admin_only`).
- Nach einem Stromausfall, den Home Assistant nicht mitbekommen hat (z. B. weil es selbst aus war), läuft das Halten
  bis „Halten bis“ weiter; der Wechselrichter kann dann bis zur Reserve aus dem Netz nachladen.
- Wie schnell der Wechselrichter von sich aus nachlädt, wenn der Ladestand unter die Notstromreserve fällt, steht
  nicht in der Anleitung (Forenberichte: er lädt aus dem Netz nach, wenn das erlaubt ist). Die Automation setzt die
  Reserve deshalb nie über den erreichten Ladestand.
- Der Zellname im Logbuch stammt aus der Zellnummer von Turm 1 (`sensor.byd_tower_1_voltage_max_cell_no`);
  bei mehreren Türmen kann die höchste Zelle in einem anderen Turm liegen.
- Einsatz auf eigene Verantwortung: Die Automationen schreiben Steuerregister des Wechselrichters.
