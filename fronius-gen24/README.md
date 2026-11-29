# Fronius GEN24 + BYD: Akku-Steuerung, Laden & Halten, Ladesperre, Vollladen, Lade-Bremse, Kalibrierhilfe und Entlade-Bremse

Sieben Automation-Blueprints und ein Helfer-Paket für eine BYD Battery-Box Premium HVS/HVM am Fronius GEN24 Plus.
Sie passen zur Karte `custom:akku-steuerung-card`.

| Teil | Datei | wofür |
|---|---|---|
| Helfer | `fronius-gen24/akku_steuerung_helfer.yaml` | Modus, Leistung, Ziel, Höchstdauer, Ende, Laden & Halten, Ladesperre, Vollladen und die Einstellungen der Lade-Bremse |
| Steuerung | `blueprints/automation/fronius_akku_steuerung.yaml` | Automatik / Laden aus Netz / Entladen mit Ziel-Ladestand und Höchstdauer, optional mit Sperre |
| Laden & Halten | `blueprints/automation/fronius_akku_laden_halten.yaml` | auf das Ziel laden und bis zu einer Uhrzeit halten (z. B. vor einer angekündigten Abschaltung); bei Stromausfall gibt der Wechselrichter selbst frei |
| Ladesperre (Modul nachrüsten) | `blueprints/automation/fronius_akku_ladesperre.yaml` | sperrt während Laden & Halten zusätzlich das Laden, damit der Ladestand beim Ziel bleibt – gestartet aus der Akku-Zellen-Karte („Akku-Info“ → „Modul nachrüsten …“); **ungetestet** |
| Vollladen-Wächter | `blueprints/automation/fronius_akku_vollladen.yaml` | sorgt dafür, dass der Akku regelmäßig einmal voll wird (Standard spätestens alle 14 Tage): erinnert oder lädt nachts aus dem Netz auf 100 % |
| Lade-Bremse | `blueprints/automation/fronius_akku_lade_bremse.yaml` | Zellschutz: senkt die PV-Ladeleistung, wenn die höchste Zelle zu hoch steigt |
| Lade-Bremse · Kalibrierhilfe | `blueprints/automation/fronius_akku_kalibrierhilfe.yaml` | begünstigt die SOC-Feinkalibrierung des BMS: begrenzt nachts bei niedrigem Ladestand das Entladen |
| Entlade-Bremse | `blueprints/automation/fronius_akku_entlade_bremse.yaml` | Schutz einer schwachen Zelle: hebt am Entladeende die Notstromreserve an, wenn die tiefste Zelle unter die Schwelle fällt |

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
  Die Notstromreserve ist dagegen eine Einstellung des Wechselrichters mit beschriebenem Verhalten. Die Ladesperre
  für „Modul nachrüsten“ (nächster Abschnitt) nutzt dagegen bewusst eine Modbus-Sperre – nur für die Tage bis zum
  Einbau eines Moduls.

**Ladesperre beim Halten (Modul nachrüsten)**

Für den Einbau oder Tausch eines BYD-Moduls muss der Akku bei 25–35 % stehen (BYD Service Guideline V1.5,
Abschnitte 2.7 und 3.2). Laden & Halten bringt ihn dorthin und hält ihn nach unten (Notstromreserve); tagsüber würde
PV ihn aber wieder über das Ziel laden. Die Automation aus `fronius_akku_ladesperre.yaml` sperrt deshalb zusätzlich das
Laden, solange Laden & Halten läuft und der Schalter „Akku Halten Ladesperre“ an ist.

- **Start** in der Akku-Zellen-Karte: „Akku-Info“ → „Modul nachrüsten …“ → „Anfahren und halten“ (nur für Admins).
  Die Karte merkt das bisherige Ziel (`input_number.akku_halten_ziel_vorher`), stellt Ziel und „Halten bis“ ein,
  schaltet die Ladesperre an und erst dann Laden & Halten.
- Liegt der Ladestand **unter** dem Ziel, lädt Laden & Halten wie gewohnt aus dem Netz (Leistung der Akku-Steuerung);
  währenddessen wird nicht gesperrt. Liegt er **darüber**, entlädt ihn nur der Hausverbrauch bis zur Reserve – das
  kann je nach Verbrauch Stunden dauern („Entladen“ ins Netz ist nicht eingebaut).
- **Sperre:** Speicher-Steuermodus `block_charging` von fronius_modbus – Laden 0 % (PV und Netz), Entladen frei.
  Gesetzt wird nur im Akku-Modus „Automatik“, bei jeder Änderung und alle 5 Minuten erneut (die Akku-Steuerung stellt
  z. B. am Ende von „Laden aus Netz“ selbst auf `auto`; nach einem Wechsel des Akku-Modus wartet die Sperre 15 s).
  Die Kalibrierhilfe schaltet nur aus `auto` heraus, die Lade-Bremse erst ab ihrer Startspannung (Standard 3,45 V) –
  bei einem Ziel um 30 % kommt die höchste Zelle nicht dorthin; beide lösen nur ihre eigenen Modi.
- **Ende** (Uhrzeit, Schalter aus, „Beenden“ in der Karte, Stromausfall erkannt, Laden & Halten nicht gestartet –
  gleich warum): Steuermodus zurück auf `auto`, aber nur, wenn er noch auf `block_charging` steht; Schalter
  „Ladesperre“ aus; Ziel-Ladestand zurück auf den alten Wert. Klappt das nicht, versucht es die Automation alle
  5 Minuten.
- Lädt der Akku trotz Sperre 5 Minuten lang (> 150 W), meldet die Automation das, und die Karte zeigt eine Warnung.
- **Grenzen, ehrlich:** fronius_modbus setzt keine Rückfallzeit für die Speichersteuerung. **Fällt Home Assistant aus,
  bleibt das Laden gesperrt**, bis jemand den Steuermodus wieder auf `auto` stellt (fronius_modbus, Fronius-App oder
  Raten zurücksetzen). Bei einem Stromausfall gibt der Wechselrichter über die Reserve nur das Entladen frei; ob er im
  Notstrom trotz Sperre aus PV lädt, steht nicht in der Fronius-Anleitung. Darum nur für die Tage bis zum Einbau
  verwenden, für Laden & Halten die Ausfall-Sensoren eintragen und vorher testen (Sicherheit, Punkt „Ladesperre“).

**Vollladen-Wächter**

Der Ladestand des BMS ist nach einem Vollladen am genauesten; dazwischen rechnet das BMS ihn über den Strom mit, und er
kann über Wochen abweichen (BYD: „The calculation of the state of charge is generally more precise if the battery
regularly sees full cycles“ – Service Guideline V1.5, Abschnitt 2.5). Im Sommer schafft das PV von selbst; im Winter
oft wochenlang nicht. Der Wächter aus `fronius_akku_vollladen.yaml`:

- merkt sich, wann der Ladestand des BMS zuletzt voll war (`input_datetime.akku_zuletzt_voll`; die Karten zeigen es an),
- prüft jede Nacht zur Prüfzeit (Standard 01:00), ob das länger her ist als eingestellt
  (`input_number.akku_vollladen_tage`, Standard 14 Tage – ein Erfahrungswert, BYD nennt keinen Abstand),
- Stufe **„Nur erinnern“**: Meldung, **„Aktiv“**: lädt über die Akku-Steuerung aus dem Netz auf 100 % („Laden aus Netz“,
  Ziel 100 %, eigene Leistung – Standard 1,5 kW – und Höchstdauer). Ziel, Leistung und Dauer der Akku-Steuerung werden
  vorher gemerkt (`input_text.akku_vollladen_merker`) und danach zurückgestellt, wenn sie noch auf den Werten des
  Wächters stehen.
- **Zellschutz:** Während „Laden aus Netz“ greift die Lade-Bremse nicht. Erreicht die höchste Zelle die Bremsspannung
  (Standard 3,45 V), senkt der Wächter die Ladeleistung auf eine Endleistung (Standard 500 W); über der
  Abbruchspannung (Standard 3,65 V – beim Vollladen steigt die höchste Zelle am Ende deutlich, gemessen bis 3,66 V)
  beendet er das Laden. Das BMS schützt die Zellen ohnehin selbst.
- **Ende:** sobald das BMS voll meldet (2 min über 99,5 %), wenn die Akku-Steuerung von sich aus endet (Ziel oder
  Höchstdauer), bei Abbruch oder wenn jemand den Modus umstellt. Ein neuer Versuch frühestens nach 3 Tagen, damit nicht
  jede Nacht aus dem Netz geladen wird, wenn es knapp nicht reicht.
- Nicht gestartet wird, wenn der Akku-Modus nicht „Automatik“ ist oder Laden & Halten läuft. Die Kalibrierhilfe
  möchte nachts einen niedrigen Ladestand – in Nächten mit Vollladen kommt sie nicht zum Zug.
- In der Akku-Steuerungs-Karte: Abschnitt **„Vollladen“** mit Stufe (Aus / Erinnern / Aktiv) und „zuletzt voll … ·
  fällig ab …“. Für „Aktiv“ fragt die Karte nach; sie nennt die Höchstmenge Netzstrom je Ladung.
- Nach einem Neustart von Home Assistant während des Ladens räumt der Wächter beim Ende trotzdem auf (Merker
  `input_boolean.akku_vollladen_eingriff`).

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

**Entlade-Bremse (Schutz der schwächsten Zelle)**

- Gedacht für einen Akku mit einer schwachen Zelle: Am Entladeende zieht die Last sie bis ≈ 2,85 V herunter (dort setzt
  das BMS den Ladestand auf 1 %), während die übrigen Zellen noch bei 3,1–3,2 V stehen.
- Sinkt die tiefste Zelle beim Entladen unter die Schwelle (Standard 3,00 V, mindestens 1 Minute) und liegt der
  Ladestand unter 25 %, hebt die Bremse die **Notstromreserve** auf den aktuellen Ladestand an (aufgerundet, mindestens
  5 %). Der Akku entlädt sich dann nicht weiter; das Haus nimmt den Rest aus dem Netz. Die bisherige Reserve merkt sie im
  Helfer „Akku Entlade-Bremse Merker“.
- Freigabe – die gemerkte Reserve wird zurückgeschrieben –, sobald der Ladestand wieder mindestens 3 Punkte über der
  gesetzten Reserve liegt (2 Minuten; bewusst nicht schon bei „Akku lädt“: unter dem Mindest-Ladestand lädt der
  Wechselrichter selbst aus dem Netz nach – ob auch bis zu einer angehobenen Reserve, ist nicht belegt), bei Stromausfall
  (Binärsensor Notstrom bzw. Netzstatus wie bei Laden & Halten), bei Akku-Modus ≠ „Automatik“ oder Stufe ≠ „Aktiv“.
  **Während Laden & Halten schreibt sie die Reserve nie**; hat Laden & Halten am Ende die von der Bremse gesetzte Reserve
  zurückgestellt, räumt die Bremse sie danach selbst auf (Takt 10 Minuten).
- **Ausnahme alle 14 Tage:** Ist die letzte Leer-Kalibrierung des BMS (Sensor „SOC-Sprung unten“ der Begleit-Integration
  ab 0.3.0) länger her, lässt die Bremse den Akku einmal bis leer laufen – sonst kalibriert das BMS seinen Ladestand unten
  nicht mehr, und die Kapazitäts-Messung in „Verlauf & Bericht“ bekommt keinen Leer-Punkt. Ohne den Sensor: keine Ausnahme.
- Nachgerechnet an einer HVS 12,8 mit schwachem Modul (10 Monate Tagesarchiv, diese Regel Nacht für Nacht): Bei 3,00 V
  hätte sie 8-mal gehalten (alle im November, nie über 16 % Ladestand), 7-mal hätte die 14-Tage-Ausnahme den Akku leer
  laufen lassen. Je Halten kamen höchstens ~0,3 kWh weniger aus dem Akku (zusammen ~1,4 kWh); 3-mal hätte sie
  verhindert, dass die schwache Zelle bis ≈ 2,85 V gezogen wird. Bei 2,95 V 6-mal gehalten, bei 3,05 V 12-mal.
- Bewusst **nicht** über die Speichersteuerung (`block_discharging`): Die hat keine Rückfallzeit – fiele Home Assistant
  aus, bliebe die Entladung auch im Notstrombetrieb gesperrt. Die Notstromreserve gilt laut Fronius im Notstrombetrieb
  nicht (wörtlich für die Reserve steht das nicht in der Anleitung – vor dem Ernstfall testen). Fällt HA aus, bleibt die
  angehobene Reserve stehen; der Akku wird nur nicht weiter entladen, nach dem Start räumt die Automation auf.
- **Mit der Kalibrierhilfe:** Die Kalibrierhilfe arbeitet oberhalb ihres Stoppwerts (HVS 3,14 V – dort liegen die
  Fenster der SOC-Feinkalibrierung) und gibt darunter frei; die Bremse greift erst unter ihrer Schwelle (3,00 V) und nie,
  solange die Kalibrierhilfe eingreift. Die Leer-Kalibrierung des BMS (≈ 2,85 V) erlaubt die 14-Tage-Ausnahme.
- **Hält die Reserve?** Entlädt der Akku trotz angehobener Reserve 5 Minuten weiter, schreibt die Bremse eine Warnung ins
  Logbuch. Hintergrund: Andere Automationen setzen mitunter die *Modbus-Speicherreserve* (MinRsvPct, z. B. ein Skript
  zum Zurücksetzen der Raten) – das ist eine andere Einstellung als die Notstromreserve; wie der Wechselrichter beide
  verrechnet, ist nicht belegt.
- Stufen „Aus“, „Nur beobachten“ (Logbuch-Eintrag, was sie tun würde) und „Aktiv“; die Karte zeigt die letzten zwei
  Einträge mit denen der Lade-Bremse.

## Voraussetzungen

- Fronius **GEN24 Plus** mit BYD Battery-Box HVS/HVM.
- HACS-Integration **fronius_modbus**; am Wechselrichter **Modbus TCP** eingeschaltet und die Steuerung über Modbus
  erlaubt (in der Fronius-Weboberfläche unter Kommunikation → Modbus; Bezeichnungen je nach Firmware-Stand).
  Für „Laden aus Netz“ muss das Laden der Batterie aus dem Netz am Wechselrichter gegebenenfalls erst erlaubt werden.
- HACS-Integration **byd_hvs** (Ladestand, Leistung, Zellnummern).
- Für die Lade-Bremse der Sensor `sensor.akku_hochste_zellspannung`, für Kalibrierhilfe und Entlade-Bremse
  `sensor.akku_tiefste_zellspannung` – beide aus `helfer/byd_akku_zellen.yaml`.
- Für die Entlade-Bremse wie bei Laden & Halten die Zahl „Notstromreserve“ (fronius_modbus mit Web-Zugang).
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
   Die Ladesperre (für „Modul nachrüsten“) ist optional und braucht Laden & Halten: Automation aus
   `fronius_akku_ladesperre.yaml`, Pflicht ist dort nur der „Speicher-Steuermodus“ von fronius_modbus.
   Der Vollladen-Wächter ist optional: Automation aus `fronius_akku_vollladen.yaml`; dort den **Leistungs-Helfer
   eintragen, den die Akku-Steuerung benutzt** (Vorgabe `input_number.akku_ladeleistung`). Zuerst Stufe „Nur erinnern“.
   Die Entlade-Bremse ist optional: Automation aus `fronius_akku_entlade_bremse.yaml`, Pflicht ist dort nur die Zahl
   „Notstromreserve“; als Ladestand denselben wie bei Laden & Halten und für die Ausfall-Erkennung dieselben Sensoren
   eintragen.
4. **Lade-Bremse, Kalibrierhilfe und Entlade-Bremse zuerst auf „Nur beobachten“** stellen (siehe Sicherheit).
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
   brake: true                 # Teil „Lade-Bremse“ mit den Helfern aus diesem Paket (Kalibrierhilfe und Entlade-
                               # Bremse erscheinen, sobald ihr Helfer existiert; brake: { calibration: false } bzw.
                               # { discharge: false } blendet sie aus)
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
     `hold: { reserve, backup, switch, until, before, block, block_marker }`, `hold: false` blendet den Teil aus.
     Läuft die Ladesperre („Modul nachrüsten“), steht im Status „Laden gesperrt (Modul nachrüsten)“.
   - **Vollladen** erscheint, sobald `input_select.akku_vollladen` existiert; `full: false` blendet den Teil aus,
     `full: { mode, last, days, active }` setzt andere Helfer.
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
- **Entlade-Bremse testen:** einige Nächte „Nur beobachten“ und im Logbuch („Akku Entlade-Bremse“) prüfen, wann sie
  bremsen würde. Für einen Probelauf von „Aktiv“ die Schwelle in der Automation kurz über die aktuelle tiefste Zelle
  setzen, während der Akku unter 25 % entlädt: Die Notstromreserve muss auf den Ladestand steigen und der Akku stehen
  bleiben. Dann das Skript zum Zurücksetzen der Raten (bzw. alles, was die Modbus-Speicherreserve auf 5 % setzt)
  einmal auslösen und prüfen, dass der Akku weiter steht. Mit Stufe „Aus“ muss die alte Reserve wieder stehen. Danach
  die Schwelle zurück auf 3,00 V.
- **Laden & Halten vor dem Ernstfall testen** – jeder Schritt einzeln, mit Blick auf die Karte:
  1. Halten ohne Laden: Ziel = aktueller Ladestand, „Halten bis“ in einer Stunde, starten. Die Karte zeigt
     „hält … %“; die Notstromreserve in der Fronius-Weboberfläche steht auf diesem Wert; der Akku entlädt nicht
     weiter, das Haus nimmt den Strom aus dem Netz. Danach beenden und prüfen, dass die alte Reserve wieder steht.
  2. Laden und Halten: Ziel 5–10 % über dem Ladestand, kurze Haltezeit.
  3. Stromausfall (nur, wer Notstrom eingerichtet hat und weiß, wie er sein Haus sicher vom Netz trennt – oder mit
     dem Installateur): während des Haltens das Netz trennen und prüfen, dass der Akku das Haus versorgt.
     Das ist der Teil, der „jedenfalls funktionieren“ muss; er hängt am Wechselrichter, nicht an Home Assistant.
- **Vollladen-Wächter testen:** zuerst ein paar Wochen „Nur erinnern“. Für einen Probelauf von „Aktiv“: den Helfer
  „Akku zuletzt voll“ auf ein Datum vor mehr als 14 Tagen stellen und die Prüfzeit der Automation auf in 5 Minuten;
  dann prüfen, dass „Laden aus Netz“ mit Ziel 100 % startet, und mit „Automatik“ abbrechen – Ziel, Leistung und Dauer
  müssen wieder auf den alten Werten stehen. Danach Prüfzeit zurückstellen.
- **Ladesperre testen** (bevor man sie für einen Modul-Einbau braucht), an einem Tag mit PV-Überschuss:
  1. In der Akku-Zellen-Karte „Modul nachrüsten“ das Ziel auf den aktuellen Ladestand stellen (gerundet), „Halten bis“
     in einer Stunde, „Anfahren und halten“ starten.
  2. Nach etwa einer Minute: Die Karte zeigt „✓ Laden gesperrt“, der Speicher-Steuermodus steht auf `block_charging`,
     und trotz PV-Überschuss lädt der Akku nicht (Überschuss geht ins Netz). Lädt er doch, kommt nach 5 Minuten die
     Warnung – dann wirkt die Sperre an diesem Wechselrichter nicht.
  3. „Beenden“: Steuermodus wieder `auto`, Notstromreserve und Ziel-Ladestand wieder auf den alten Werten, der Akku
     lädt wieder.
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
