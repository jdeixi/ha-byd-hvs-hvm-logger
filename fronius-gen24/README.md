# Fronius GEN24 + BYD: Akku-Steuerung, Laden & Halten, Ladesperre, Vollladen, Lade-Bremse, Lade-Grenze, Kalibrierhilfe, Entlade-Bremse, Sanftes Netzladen, Reserve nachführen, Zeitplan, Lastspitzen, Einspeisen, Winter-Schonung, Ausgleichs-Halten, Wochenbericht und Knöpfe in Meldungen

*English: [README.en.md](README.en.md)*

Siebzehn Automation-Blueprints und ein Helfer-Paket für eine BYD Battery-Box Premium HVS/HVM am Fronius GEN24 Plus.
Sie passen zur Karte `custom:akku-steuerung-card`.

| Teil | Datei | wofür |
|---|---|---|
| Helfer | `fronius-gen24/akku_steuerung_helfer.yaml` | Modus, Leistung, Ziel, Höchstdauer, Ende, Laden & Halten, Ladesperre, Vollladen und die Einstellungen der Lade-Bremse |
| Steuerung | `blueprints/automation/fronius_akku_steuerung.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_steuerung.yaml) | Automatik / Laden aus Netz / Entladen mit Ziel-Ladestand und Höchstdauer, optional mit Sperre |
| Laden & Halten | `blueprints/automation/fronius_akku_laden_halten.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_laden_halten.yaml) | auf das Ziel laden und bis zu einer Uhrzeit halten (z. B. vor einer angekündigten Abschaltung); bei Stromausfall gibt der Wechselrichter selbst frei |
| Ladesperre (Modul nachrüsten) | `blueprints/automation/fronius_akku_ladesperre.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_ladesperre.yaml) | sperrt während Laden & Halten zusätzlich das Laden, damit der Ladestand beim Ziel bleibt – gestartet aus der Akku-Zellen-Karte („Akku-Info“ → „Modul nachrüsten …“); **ungetestet** |
| Vollladen-Wächter | `blueprints/automation/fronius_akku_vollladen.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_vollladen.yaml) | sorgt dafür, dass der Akku regelmäßig einmal voll wird (Standard spätestens alle 14 Tage): erinnert oder lädt nachts oder tagsüber aus dem Netz auf 100 % |
| Lade-Bremse | `blueprints/automation/fronius_akku_lade_bremse.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lade_bremse.yaml) | Zellschutz: senkt die PV-Ladeleistung, wenn die höchste Zelle zu hoch steigt |
| Lade-Grenze | `blueprints/automation/fronius_akku_lade_grenze.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lade_grenze.yaml) | höchste Ladeleistung des Akkus beim Laden aus PV (z. B. 5 kW), ab einem Ladestand oder immer; was der Akku darüber nicht nimmt, geht ins Netz (ab Paket 1.53.0) |
| Sanftes Netzladen | `blueprints/automation/fronius_akku_netzladen_sanft.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzladen_sanft.yaml) | senkt beim Laden aus dem Netz die Leistung in zwei Stufen, bevor die höchste Zelle am Ende steil ansteigt; Nutzen noch nicht belegt |
| Lade-Bremse · Kalibrierhilfe | `blueprints/automation/fronius_akku_kalibrierhilfe.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_kalibrierhilfe.yaml) | begünstigt die SOC-Feinkalibrierung des BMS: begrenzt nachts bei niedrigem Ladestand das Entladen |
| Entlade-Bremse | `blueprints/automation/fronius_akku_entlade_bremse.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_entlade_bremse.yaml) | Schutz einer schwachen Zelle: hebt am Entladeende die Notstromreserve an, wenn die tiefste Zelle unter die Schwelle fällt |
| Reserve nachführen | `blueprints/automation/akku_reserve_nachfuehren.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_reserve_nachfuehren.yaml) | Winter: hält unter einem Startwert eine Reserve und senkt sie mit der Selbstentladung, damit der Wechselrichter nicht aus dem Netz nachlädt; auch für andere Wechselrichter, aber nicht für Sungrow, SMA und GoodWe; **ungetestet** |
| Zeitplan | `blueprints/automation/fronius_akku_zeitplan.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_zeitplan.yaml) | startet Laden & Halten zu festen Uhrzeiten, z. B. jede Nacht in den günstigen Stunden; Zeiten in der Karte einstellbar; einmal an einem GEN24 getestet |
| Lastspitzen | `blueprints/automation/fronius_akku_lastspitzen.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lastspitzen.yaml) | zeigt die höchste Viertelstunde Netzbezug je Monat und begrenzt auf Wunsch das Laden aus dem Netz; **das Begrenzen lief noch an keiner echten Anlage** |
| Spitzen kappen und Einspeisen | `blueprints/automation/fronius_akku_netzziel.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzziel.yaml) | holt bei fast leerem Akku gleichmäßig Strom aus dem Netz, damit der Akku Vorrat für große Verbraucher behält; speist im Sommer zu festen Zeiten aus dem Akku ein; **nur der Netzbezug ist kurz an einem GEN24 getestet** |
| Spitzen kappen ohne Web-Zugang | `blueprints/automation/fronius_akku_spitzen_modbus.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_spitzen_modbus.yaml) | experimentell: hält unter einem Vorrat das Entladen gesperrt und gibt es nur für Spitzen frei, nur über Modbus; bringt null bis wenige Euro im Jahr; **lief noch an keinem Wechselrichter** |
| Winter-Schonung | `blueprints/automation/fronius_akku_winter_schonung.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_winter_schonung.yaml) | Winter mit schwachem Modul: liegt der Akku fast leer und die tiefste Zelle viele Stunden unter der Schwelle, startet sie Laden & Halten (kurz auf 10 % laden und halten); Standard „Aus“; **lief noch an keiner echten Anlage** |
| Ausgleichs-Halten | `blueprints/automation/fronius_akku_ausgleich.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_ausgleich.yaml) | Turm mit einem Modul, das hinterherhinkt: lädt einmal über Laden & Halten auf 80 %, senkt auf 70 % und hält dort, damit das BMS ausgleicht; ein Durchgang je „Aktiv“; Standard „Aus“; **lief noch an keiner echten Anlage** |
| Wochenbericht | `blueprints/automation/akku_wochenbericht.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_wochenbericht.yaml) | einmal pro Woche eine Meldung, was die Automatiken getan haben, wie oft das BMS kalibriert und der Wechselrichter nachgeladen hat – nur, wenn etwas passiert ist; nicht nur für Fronius |
| Knöpfe in Meldungen | `blueprints/automation/akku_knoepfe.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_knoepfe.yaml) | führt „Heute nicht“ (Vollladen) und „Jetzt beenden“ (Laden & Halten) in Push-Meldungen der App aus; startet nie etwas |

**↗ importieren** öffnet den Import-Dialog im eigenen Home Assistant (über
[my.home-assistant.io](https://my.home-assistant.io)). Importierte Blueprints lassen sich später über ⋮ →
„Blueprint erneut importieren“ aktualisieren. Wer die Dateien schon von Hand kopiert hat, bleibt dabei – sonst gibt es
jeden Blueprint zweimal ([Updates](../docs/anleitung.md#updates-karten-kommen-von-selbst-blueprints-und-helfer-nicht)).
Am einfachsten geht das Aktualisieren in der Karte (ab 0.27.0), für importierte wie für kopierte Blueprints:
[Blueprints aktualisieren in der Karte](../docs/anleitung.md#blueprints-aktualisieren-in-der-karte).

## Was die Blueprints tun

**Akku-Steuerung (Modus, Ziel, Ende)**

- „Laden aus Netz“ → Speicher-Steuermodus `charge_from_grid`, Netz-Ladeleistung = eingestellte Leistung.
- „Entladen“ → `discharge_to_grid`, Netz-Entladeleistung = eingestellte Leistung.
- „Automatik“ → `auto`, danach optional eigene Aktionen (z. B. Raten zurücksetzen, siehe unten).
- Beim Start eines Modus: Ende = jetzt + Höchstdauer. Ziel erreicht (Laden ≥ Ziel, Entladen ≤ Ziel) oder Ende
  erreicht → zurück auf „Automatik“ und Meldung. Eine geänderte Leistung gilt sofort. Nach einem Neustart von
  Home Assistant wird ein inzwischen abgelaufener Modus beendet.
  In der Nacht der Zeitumstellung stimmt die Höchstdauer ab Paket 1.80.4, vorher lag sie bis zu 1 Stunde daneben. Fällt das Ende im
  Herbst in die zweite Stunde zwischen 2 und 3 Uhr, endet der Modus erst um 3 Uhr.
- **Prüfung (ab Paket 1.15.0):** Jeder Schreibbefehl an den Steuermodus wird kontrolliert und bei Bedarf bis zu
  fünfmal wiederholt (Pausen 10/20/30/40 s). Hintergrund: Am 01.12.2026 brach beim Zurückstellen auf `auto` die
  Modbus-Verbindung für einen Moment ab („ModbusConnectionError“); der Akku-Modus stand auf „Automatik“, der
  Wechselrichter lud aber mit `charge_from_grid` bis 100 % weiter und gab danach nichts mehr ans Haus ab. Dazu
  vergleicht die Automation **alle 5 Minuten** (und nach einem Neustart) Akku-Modus und Steuermodus: „Automatik“, aber
  `charge_from_grid`/`discharge_to_grid` → zurück auf `auto` (mit den eigenen Aktionen, z. B. Raten zurücksetzen);
  „Laden aus Netz“/„Entladen“, aber `auto` → Modus erneut setzen. Ab Paket 1.74.0 auch, wenn der Wechselrichter dabei auf
  dem entgegengesetzten Modus oder auf `block_discharging` steht. Nur, wenn der Akku-Modus seit 2 Minuten steht;
  andere Steuermodi (`block_charging` der Ladesperre, `pv_charge_limit` der Lade-Bremse, `discharge_limit` der
  Kalibrierhilfe und bei „Automatik“ `block_discharging` von Laden & Halten) bleiben unberührt. Verpasste Ziele oder Endzeiten beendet die Prüfung ebenfalls. Meldungen:
  „korrigiert“ bzw. „Achtung … ließ sich nicht stellen“ (bei längerem Ausfall höchstens alle 30 Minuten, im Logbuch
  jedes Mal). Im schlimmsten Fall lädt der Akku also ein paar Minuten zu lange statt bis 100 %. Steht der Wechselrichter nach
  den Versuchen auf einem Steuermodus, den die Prüfung nicht ändert, sagt die Meldung ab 1.74.0, dass man ihn selbst stellen muss.
  Ab Paket 1.79.5: Ist das Entladen bei „Automatik“ seit 6 Stunden gesperrt (`block_discharging`), ohne dass Laden & Halten oder
  „Spitzen kappen ohne Web-Zugang“ dahintersteht, kommt einmal eine Meldung. Gelöst wird die Sperre nicht, denn sie kann gewollt sein.
  Im Handbetrieb kommt nichts; nach einem Neustart oder Ausfall des Wechselrichters zählt die Zeit neu. Hat der Merker von „Spitzen
  kappen ohne Web-Zugang“ einen anderen Namen, ihn im Blueprint unter „Laden & Halten“ eintragen.
  Ab Paket 1.47.0: Steht der Steuermodus **gleich nach einer Korrektur** (bis 1 Minute) wieder auf dem alten Wert, kommt
  zusätzlich „Achtung: Der Speicher-Steuermodus stand gleich nach der Korrektur wieder auf …“ – meist schreibt dann ein
  zweites Programm über Modbus dazwischen (siehe „Nur eine Steuerung über Modbus“ unten); Hinweise gibt das Protokoll von
  fronius_modbus. Als Meldung bei der Prüfung nur zur vollen und halben Stunde, im Logbuch jedes Mal. Hintergrund: Bei
  einem Nutzer fiel `charge_from_grid` nach jeder Korrektur nach 9 s auf `auto` zurück; es kam nur alle 5 Minuten
  „korrigiert“.
  Ab Paket 1.44.6 ebenso die **Netz-Lade- bzw. Entladeleistung**: nach dem Schreiben kontrolliert, bis zu dreimal
  geschrieben und bei der Prüfung alle 5 Minuten neu geschrieben, wenn sie bei laufendem Modus auf 0 W oder über der
  eingestellten Leistung steht (Meldung „korrigiert“). Hintergrund: Am 10.12.2026 scheiterte beim Start von „Laden aus
  Netz“ nur das Schreiben der Leistung (wieder „ModbusConnectionError“, gleichzeitig schrieb eine andere Automation an
  den Wechselrichter) – er stand stundenlang auf `charge_from_grid` mit 0 W und lud nicht. Weniger als eingestellt
  bleibt stehen; das setzen „Sanftes Netzladen“ und „Lastspitzen“ absichtlich (nie unter 100 W).
  Auch das Schreiben der Notstromreserve (Laden & Halten, Web-Zugang) stört Modbus kurz: Am 01.12. schlug so das
  Zurückstellen auf `auto` fehl, im Test am 02.12. hing es 70 s. Laden & Halten wartet deshalb ab Paket 1.16.2, bis
  der Steuermodus passt (siehe dort).
  Ohne Wechselrichter durchspielen lassen sich beide Blueprints mit `dev/akku-steuerung/test_blueprint.py`
  (Akku-Steuerung, 34 Abläufe) und `dev/akku-steuerung/test_laden_halten.py` (Laden & Halten zusammen mit einer
  nachgebildeten Akku-Steuerung, 212 Abläufe); Python 3 mit jinja2 und pyyaml.
- **Mit Laden & Halten über die Entladesperre (ab Paket 1.38.0):** Endet „Laden aus Netz“ (Ziel oder Höchstdauer),
  während Laden & Halten über die Entladesperre hält, schreibt die Akku-Steuerung direkt `block_discharging` statt
  `auto` (bis zu 3 Versuche) und stellt erst danach den Akku-Modus auf „Automatik“. Die eigenen Aktionen nach `auto`
  (Raten zurücksetzen) laufen dann nicht – das macht Laden & Halten an seinem Ende. Bedingung: Schalter „Laden &
  Halten“ und Merker `input_boolean.akku_halten_sperre_eingriff` an, die Lade-Bremse greift nicht ein, der Steuermodus
  kennt `block_discharging`. Sonst, oder wenn die Sperre sich nicht setzen lässt, wie bisher über `auto`. Die Eingaben
  dafür stehen unter „Laden & Halten (optional)“; die Vorgaben passen zu den Helfern des Pakets.
- **Sperre (optional):** Sind Benutzer-IDs eingetragen, nimmt die Automation Änderungen aller anderen Benutzer zurück –
  an den Helfern und direkt am Steuermodus bzw. an der Netz-Lade-/Entladeleistung – und meldet das.
  Auf „Automatik“ stellen darf jeder. Änderungen durch Automationen und Integrationen sind immer erlaubt.
  Benutzer-ID: Einstellungen → Personen → Reiter Benutzer (erweiterter Modus) → Benutzer anklicken → „ID“.
  Nicht abgedeckt: Skripte, die jemand direkt ausführt.
- **Handbetrieb (ab Paket 1.56.0, optional):** Liegt der Helfer „Akku Handbetrieb bis“
  (`input_datetime.akku_handbetrieb_bis`) in der Zukunft, stellt die Prüfung alle 5 Minuten (und nach einem Neustart)
  Steuermodus und Netz-Lade-/Entladeleistung nicht zurück – zum Probieren von Hand, z. B. direkt in fronius_modbus. Ins
  Logbuch kommt höchstens alle 30 Minuten „Handbetrieb bis …: … nicht zurückgestellt“. Moduswechsel, Ziel und
  Höchstdauer gelten weiter; ist die Zeit um, korrigiert die nächste Prüfung wieder. Andere Automationen laufen weiter.
  Die Karte setzt den Helfer (Seite „Steuerung“ → „Handbetrieb“). Eingabe „Handbetrieb bis (optional)“; ohne den
  Helfer ändert sich nichts.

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
- Ist das Laden beendet, wird die Notstromreserve auf den erreichten Stand gesetzt (höchstens das Ziel und höchstens
  die „Höchste Notstromreserve“, Vorgabe 95 %) – ab Paket
  1.16.2 erst, wenn die Akku-Steuerung den Wechselrichter zurückgestellt hat (Eingabe „Speicher-Steuermodus“,
  höchstens 3 Minuten) und 20 s danach; ohne diese Eingabe nur nach 20 s. Grund: Reserve (Web-Zugang) und Steuermodus
  (Modbus) gleichzeitig stören den Wechselrichter – am 01.12.2026 blieb er so auf `charge_from_grid`. Dasselbe gilt
  beim Ende während des Ladens und beim Start aus „Entladen“. PV darf
  weiter darüber laden; die Lade-Bremse arbeitet in dieser Zeit normal, denn der Akku-Modus steht auf „Automatik“.
  **Während des Ladens aus dem Netz greift die Lade-Bremse nicht** (wie bei „Laden aus Netz“ immer) – dann schützt nur
  die gewählte Leistung; für ein Ziel von 100 % eine kleine Leistung wählen.
  Wird das Ziel während des Haltens angehoben, lädt sie noch einmal nach. Ließ sich die Reserve nicht anheben, versucht
  sie es alle 15 Minuten erneut; die Karte zeigt so lange eine Warnung. Ab Paket 1.79.0 versucht sie es auch, wenn eine Änderung
  des Ziels im Halten nicht ankam. Das sagt nur die Meldung, die Karte zeigt so lange „hält … %“ mit dem alten Wert. Steht die Reserve
  mehr als 1 Punkt über dem Ziel, wird sie gesenkt. Steht sie zu tief, wird sie angehoben, aber nur mit Netzladen und nur, wenn der Akku
  höchstens 5 Punkte unter dem Ziel oder mindestens 10 über der Reserve steht. Sonst sagt die Meldung, dass du das Ziel noch einmal
  ändern musst. Angehoben wird nie über den Ladestand und nie, solange er nicht lesbar ist. Zwei Folgen: Eine von Hand über das Ziel gestellte Reserve geht nach
  höchstens 15 Minuten zurück. Und lädt die Sonne nach einem vorzeitig beendeten Netzladen weiter, zieht das Halten bis zum Ziel mit.
- **Ladestand nicht lesbar (ab Paket 1.79.0):** Beim Start, am Ende des Ladens und wenn du das Ziel anhebst, wartet Laden & Halten bis zu
  3 Minuten auf ihn. Ein niedrigeres Ziel gilt sofort. Was du in dieser Zeit änderst (Ziel, „Halten bis“, „Entladen“), gilt. Bleibt er weg, startet es nicht, oder die Reserve
  bleibt, wie sie ist; die Meldung sagt, was du tun kannst. Vorher setzte es das Ziel selbst als Reserve, und der Akku lud aus dem Netz.
  Zeigt dein Ladestand-Sensor dauerhaft nichts an, startet Laden & Halten nur noch, wenn es über die Entladesperre und ohne Netzladen hält.
  Wird Home Assistant neu gestartet, während der Start wartet, meldet es „Der Start wurde unterbrochen“ und schaltet sich aus. Hast du
  gerade das Ziel angehoben, änderst du es nach dem Neustart noch einmal.
- **Eigene Aktionen, die scheitern (ab Paket 1.80.4):** Fehlt das Skript unter „Zusätzliche Aktionen nach dem Lösen der Entladesperre“ oder
  scheitert es, ist das Halten trotzdem beendet, und die Meldung kommt. Der Grund steht im Protokoll von Home Assistant. Die Aktionen laufen jetzt
  ganz am Ende und werden nach einem Fehler nicht wiederholt. Vorher endete das Halten über die Entladesperre dann nie, ohne Meldung.
- **Höchste Notstromreserve (ab Paket 1.30.0, Vorgabe 95 %):** Mehr schreibt Laden & Halten nie als Notstromreserve.
  Grund: Ein GEN24 hat im Dezember 2026 als Notstromreserve 30, 50 und 95 % angenommen und alles darüber abgelehnt
  (Fehler „default_range“); der Akku wurde dann nach dem Laden gar nicht gehalten.
  - Liegt das Ziel über 95 %, wird trotzdem bis zum Ziel geladen. Gehalten wird bei 95 %; der Akku entlädt sich danach
    bis dorthin. Die Meldungen sagen das („… bei 95 % (höchste Notstromreserve)“, „… entlädt sich noch bis 95 %“).
    Dasselbe gilt für „Nur halten“ bei einem Ladestand über 95 %.
  - Die Grenze steht in der Automation (Eingabe „Höchste Notstromreserve“, 50–100 %) und in der Karte unter
    „Feineinstellungen“ von Laden & Halten. Der Wert der Karte geht vor.
  - Zwei GEN24 lehnten mehr als 95 % ab, einer davon am 24.12.2026 schon 96 %. Ob das bei jedem so ist, ist nicht belegt. Nimmt
    der eigene Wechselrichter mehr an, die Grenze anheben. Scheitert dann ein Wert über 95 %, nennt die Meldung
    „Achtung: Die Notstromreserve wurde nicht auf … % gesetzt“ diese mögliche Ursache.
  - Die Karte weist bei einem Ziel über der Grenze darauf hin (Rückfrage vor dem Start, Detailansicht, Zeitfenster im
    Zeitplan), ohne den Start zu sperren.
  - **Wer aktualisiert:** Die Karte kommt über den Marketplace von selbst, der Blueprint nicht. Eine Automation aus
    dem Blueprint vor 1.30.0 kennt die Grenze nicht und hält bei einem abgelehnten Wert gar nicht. Darum den Blueprint
    `fronius_akku_laden_halten.yaml` neu importieren.
- **Meldungen:** Ohne eigene Aktion unter „Meldung“ stehen Fehler („Achtung …“, „nicht gestartet“) ab Paket 1.30.0
  als eigene Meldung in der Seitenleiste (`akku_laden_halten_fehler`, bei der Akku-Steuerung `akku_steuerung_fehler`)
  und bleiben, bis man sie schließt. Bisher ersetzte die nächste Meldung sie („Hält …“, „Beendet …“). Mit einer
  eigenen Aktion (z. B. Push) ändert sich nichts.
- „Entladen“ von Hand beendet Laden & Halten, solange geladen wird oder wenn es über die Entladesperre hält. Hält es über
  die Notstromreserve, entlädt der Akku bis zum Ziel, und es hält dort weiter.
- Ende – Uhrzeit „Halten bis“ erreicht, Schalter aus, „Entladen“ gewählt (siehe oben) oder Stromausfall erkannt (optional:
  Sensor „Backup-Modus“ an bzw. „Netzstatus“ von fronius_modbus `off_grid`/`off_grid_operating`, 30 s lang; **nicht**
  „Netzverbindung“ – die meldet `disconnected` auch bei vorhandenem Netz, wenn der Wechselrichter nachts nicht
  einspeist): Ein laufendes „Laden aus Netz“ wird beendet und
  die gemerkte Notstromreserve zurückgeschrieben. Gelingt das nicht (Wechselrichter nicht erreichbar), versucht es
  die Automation alle 15 Minuten und nach jedem Neustart erneut; die Karte zeigt so lange
  „Notstromreserve steht noch auf … %“. Danach entlädt der Wechselrichter erst nach ein paar Minuten wieder (im Test
  an einem GEN24 10.0 ~3 min, langsam steigend). War Home Assistant zur Endzeit aus, endet es
  beim Start. War nur die Automation gerade aus oder wurden die Automationen in dieser Minute neu geladen, endet es ab Paket 1.79.0 mit
  der nächsten 15-Minuten-Prüfung („Zeit abgelaufen, nachgeholt“); vorher lief es weiter, bis es jemand ausschaltete.
- Wieder eingeschaltet, während das Ende noch läuft (ab Paket 1.45.1): Der neue Start übernimmt, der gemerkte Wert
  von vorher bleibt. Bis 1.45.0 konnte Aus und gleich wieder Ein (innerhalb von etwa 20 s) Laden & Halten ausschalten
  und die Reserve oben lassen.
- „Halten bis“ wird auf höchstens 3 Tage begrenzt (einstellbar 1–14).
- Jede Nacht zur selben Uhrzeit: siehe „Zeitplan“ unten.
- Warum in der Vorgabe nicht „Entladen sperren“ (`block_discharging`): Wie sich die Modbus-Speichersteuerung im
  Notstrombetrieb verhält, steht nicht in der Fronius-Anleitung, und bei einem Ausfall von Home Assistant bliebe die
  Sperre stehen. Die Notstromreserve ist dagegen eine Einstellung des Wechselrichters mit beschriebenem Verhalten.
  Wer die Sperre trotzdem braucht, schaltet sie ein (nächster Abschnitt). Die Ladesperre für „Modul nachrüsten“
  (übernächster Abschnitt) nutzt ebenfalls eine Modbus-Sperre – nur für die Tage bis zum Einbau eines Moduls.

**Wahlweise: Halten über Entladesperre (ab Paket 1.33.0, Vorgabe aus)**

Für alle, denen die Notstromreserve nicht reicht: wenn über 95 % gehalten werden soll oder das Schreiben der Reserve
über den Web-Zugang stört. Laden & Halten hebt dann nicht die Notstromreserve an, sondern stellt den
Speicher-Steuermodus von fronius_modbus auf `block_discharging` (Entladen 0 %, Laden frei).

<img src="../docs/bilder/de/38-halten-entladesperre.png" width="420" alt="Laden & Halten hält über die Entladesperre, darunter die Feineinstellung">

- **Einschalten:** in der Karte unter „Feineinstellungen“ von Laden & Halten („Halten über Entladesperre (Modbus)“,
  ab Karte 0.29.0) oder in der Automation (Eingabe „Halten über Entladesperre (Modbus) statt Notstromreserve“). Der
  Wert der Karte geht vor. Gilt ab dem nächsten Start, nicht für ein laufendes Halten.
  Wer es nur in der Automation einschaltet, trägt in der Karte zusätzlich `hold: { discharge_block: true }` ein –
  sonst beschreibt die Rückfrage vor dem Start noch den Weg über die Notstromreserve (der Status danach stimmt immer).
- **Nur für einen Lauf (ab Paket 1.78.0, Karte 0.62.0):** Liegt das Ziel über der „Höchsten Notstromreserve“, fragt die Karte
  beim Start, ob dieser eine Lauf über die Entladesperre halten soll – gefragt werden nur Administratoren. Aus dem Netz nachgeladen
  wird dabei nicht, ohne Sonne sinkt der Ladestand langsam. Der nächste Start hält wieder über die Notstromreserve; steht die Sperre
  dann noch (der Wechselrichter war am Ende nicht erreichbar), löst er sie zuerst. Gelingt das nicht, startet er nicht und meldet es.
  Nicht gefragt wird, solange „Modul nachrüsten“ das Laden sperrt oder die Notstromreserve vom letzten Lauf noch nicht zurückgestellt ist; die Karte sagt das.
- **Braucht** in der Automation die Entität „Speicher-Steuermodus“ und den Helfer
  `input_boolean.akku_halten_sperre_eingriff` (neu in 1.33.0; die Karte bietet ihn unter „Helfer anlegen“ an). Die
  Zahl „Notstromreserve“ bleibt Pflicht-Eingabe der Automation, geschrieben wird sie bei dieser Methode nicht. Fehlt
  etwas, startet Laden & Halten nicht und meldet, was fehlt.
- **Ablauf:** Geladen wird wie bisher über die Akku-Steuerung. Am Ende stellt sie (ab Paket 1.38.0) den
  Wechselrichter direkt von `charge_from_grid` auf `block_discharging` – ohne den Umweg über `auto`, in dem der Akku bis
  Paket 1.37.0 rund 20 Sekunden ins Haus entladen konnte. Laden & Halten schreibt die Sperre danach noch einmal (das
  ändert nichts) und meldet „Hält …“. Mit einer Akku-Steuerung vor 1.38.0, wenn die Lade-Bremse eingreift oder die
  Sperre sich nicht direkt setzen lässt, geht es wie bisher: frühestens 20 s, nachdem die Akku-Steuerung den
  Wechselrichter auf `auto` zurückgestellt hat, schreibt Laden & Halten `block_discharging` (bis zu 5 Versuche). Alle 5 Minuten
  prüft sie die Sperre und setzt sie neu, wenn sie fehlt (Logbuch immer, Meldung zur vollen und halben Stunde) –
  nur nicht in den ersten 2 Minuten nach einem Wechsel des Akku-Modus oder einem Start von Home Assistant: So lange
  könnte die Akku-Steuerung noch schreiben, die Sperre kommt dann mit der nächsten Prüfung.
  Entlädt der Akku trotz angezeigter Sperre 5 Minuten lang (> 150 W), schreibt sie neu und warnt.
- **Ende** (Uhrzeit, Schalter aus, „Entladen“ gewählt, Stromausfall erkannt): Steuermodus zurück auf `auto` (bis zu
  5 Versuche), aber nur, wenn er noch auf der Sperre steht; danach die „Zusätzlichen Aktionen nach dem Lösen“. Steht
  er schon auf `auto`, schreibt die Automation einmal `auto` nach, damit keine Entlade-Rate von 0 % stehen bleibt.
  Gelingt das Lösen nicht, bleibt der Merker an, die Karte zeigt „die Entladesperre ist noch nicht gelöst“, und alle
  5 Minuten folgt ein neuer Versuch. Ab Paket 1.74.0 bleibt er auch an, solange der Wechselrichter bei „Automatik“ noch aus dem
  Netz lädt, höchstens 15 Minuten: Dann kann eine Sperre noch unterwegs sein. Die Karte zeigt nach einigen Minuten „Der Wechselrichter lädt weiter aus dem Netz“.
  Kommt die Sperre erst wenige Sekunden nach dem Ende an (bis etwa 10), wird sie ab Paket 1.79.0 ebenfalls gelöst. Eine noch spätere
  bliebe stehen; dann den Speicher-Steuermodus von Hand auf `auto` stellen. Ist der Merker nach dem Ende noch an, warten Zeitplan und
  Winter-Schonung mit dem Start (ab 1.79.0; vorher konnte Laden & Halten ihn ablehnen, und das Zeitfenster fiel aus).
- **Unterschied zur Notstromreserve:** Gehalten wird der Stand, der gerade da ist – es gibt kein Ziel als
  Untergrenze. PV und Netzladen dürfen weiter laden; entladen wird bis zum Ende gar nicht, auch nicht, was die Sonne
  inzwischen dazugeladen hat. Die Obergrenze von 95 % gilt nicht, die Notstromreserve wird nicht angefasst.
- **Gilt auch für Zeitplan und Winter-Schonung,** denn beide starten Laden & Halten. Bei der Winter-Schonung heißt
  das: Der Akku entlädt 24 Stunden lang gar nicht, statt nur nicht unter 10 %. Das Ausgleichs-Halten braucht dagegen die
  Notstromreserve (es entlädt ins Fenster): Mit der Entladesperre setzt es aus bzw. bricht gleich ab.
- **ACHTUNG, Stromausfall:** Wie sich die Sperre im Notstrombetrieb verhält, steht nicht in der Fronius-Anleitung und
  ist nicht getestet – schlimmstenfalls ist der Akku voll und das Haus dunkel. Sind unter „Stromausfall erkennen“
  Sensoren eingetragen, löst die Automation die Sperre sofort (ohne die 30 s Wartezeit); ohne Sensoren warnt die
  Startmeldung und die Karte. Läuft Home Assistant beim Ausfall nicht mehr, bleibt die Sperre stehen: fronius_modbus
  setzt keine Rückfallzeit. Mit der Rückfall-Option der Fronius-Integration sollte der Wechselrichter sie nach einer
  Stunde aufheben (siehe [Wenn Home Assistant ausfällt](#wenn-home-assistant-ausfällt)) – gemessen ist das nur fürs
  Netzladen. **Für angekündigte Abschaltungen deshalb weiter die Notstromreserve nehmen.**
- **Rückfallzeit, die niemand erneuert:** Ist die Fronius-Integration deaktiviert und steht ihre Stunde noch im
  Wechselrichter, hebt er die Sperre 60 Minuten nach dem Schreiben auf. Die Automation setzt sie innerhalb von
  5 Minuten neu; in dieser Zeit kann der Akku entladen.
- **Zusammenspiel:** Die Lade-Bremse geht vor: Solange sie eingreift (`pv_charge_limit`), ist die Entladesperre
  aufgehoben und Laden & Halten wartet. Löst sie sich, sperrt Laden & Halten ab Paket 1.47.1 nach 10 Sekunden wieder
  (Logbuch „Lade-Bremse gelöst – Entladesperre wieder gesetzt“, keine Meldung); vorher erst bei der nächsten
  5-Minuten-Prüfung, bis dahin durfte der Akku entladen. Wurde der Akku-Modus in den 2 Minuten davor gewechselt, bleibt
  es bei der 5-Minuten-Prüfung.
  Die Ladesperre (Modul nachrüsten) verträgt sich nicht damit, beide Sperren stehen im selben Steuermodus: Ist ihr
  Schalter beim Start an, hält Laden & Halten wie bisher über die Notstromreserve. Die Kalibrierhilfe pausiert
  während Laden & Halten ohnehin. Die Akku-Steuerung lässt die Sperre bei „Automatik“ unberührt; am Ende von
  „Laden aus Netz“ setzt sie sie ab Paket 1.38.0 selbst (siehe „Ablauf“).
- **In der Karte:** Status „hält bei … % bis … · Entladen gesperrt, Laden bleibt frei“; auf der Seite steht in
  der Kachel „Steuermodus“ „Entladen gesperrt“ mit Laden & Halten, und die Zeile zum Wechselrichter meldet die Sperre
  nicht als Eingriff von außen. Ob die Sperre steht, liest die Karte aus den drei optionalen Register-Sensoren, sonst
  (ab Karte 0.38.5) aus dem Speicher-Steuermodus von fronius_modbus (`block_discharging`, nur wenn es genau einen
  gibt); kennt sie keins von beiden, gilt die Sperre 4 Minuten nach dem Start als gesetzt. Status, Kachel und Kopf
  zeigen dabei dasselbe – bis 0.38.4 stand in der Kachel ohne die Register-Sensoren „Automatik“. Die Hinweise zur Obergrenze 95 % entfallen. Der Fahrplan rechnet weiter wie mit der
  Notstromreserve (Untergrenze); tatsächlich bleibt der Akku auf dem höchsten erreichten Stand.
- **Stand:** durchgespielt in der Simulation (`dev/akku-steuerung/test_laden_halten.py`, auch `test_blueprint.py`) und am
  Prüfstand. An einer echten Anlage lief es am 09.12.2026 einmal: aus dem Netz auf 30 % geladen, direkt von `charge_from_grid`
  auf `block_discharging` gewechselt (kein `auto` dazwischen), 68 Minuten gehalten (30,0 → 29,9 %), am Ende sauber gelöst. Dort
  noch nicht ausprobiert: Halten bei 100 %, die Lade-Bremse während der Sperre und ein Stromausfall. Vor dem ersten echten Einsatz
  testen (Sicherheit, Punkt „Halten über Entladesperre“).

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
- **Nicht zusammen mit „Halten über Entladesperre“** (ab Paket 1.33.0): Beide Sperren stehen im selben Steuermodus.
  Ist der Schalter „Ladesperre“ beim Start an, hält Laden & Halten deshalb wie bisher über die Notstromreserve. Läuft
  schon ein Halten über die Entladesperre, sperrt die Ladesperre das Laden nicht.
- **Ende** (Uhrzeit, Schalter aus, „Beenden“ in der Karte, Stromausfall erkannt, Laden & Halten nicht gestartet –
  gleich warum): Steuermodus zurück auf `auto`, aber nur, wenn er noch auf `block_charging` steht; Schalter
  „Ladesperre“ aus; Ziel-Ladestand zurück auf den alten Wert. Klappt das nicht oder ist der Steuermodus gerade nicht lesbar
  (ab Paket 1.79.0, vorher galt die Sperre dann als gelöst), versucht es die Automation alle
  5 Minuten. Wird gerade aus dem Netz geladen (etwa vom Vollladen) oder von Hand entladen, kommt das alte
  Ziel erst danach zurück (ab 1.61.4, beim „Entladen“ ab 1.61.5); die Sperre löst sich trotzdem sofort.
  Ab Paket 1.79.5 gehen Schalter und Ziel gleich beim Ende zurück, die Sperre löst sich rund 15 Sekunden danach. Startest du Laden & Halten
  in dieser Zeit neu, gilt nur, was du für den neuen Lauf gewählt hast. Vorher erbte er die Ladesperre, oder er verlor sie.
- **Startet Home Assistant beim Sperren neu** oder werden die Automationen dabei neu geladen, löst sich die Sperre nach dem Halten
  trotzdem (ab Paket 1.79.0; vorher konnte sie stehen bleiben, und der Akku lud nicht mehr). Ab 1.79.5 gilt das auch, wenn der Befehl
  zum Sperren verspätet ankommt und Home Assistant gleich nach dem Ende neu startet. Fehlt der Helfer „Akku Ladesperre Eingriff“, sperrt sie
  nicht und meldet das einmal. Steht das Laden schon vor dem Halten von
  Hand auf `block_charging`, übernimmt die Automation diese Sperre und löst sie am Ende mit.
- Lädt der Akku trotz Sperre 5 Minuten lang (> 150 W), meldet die Automation das, und die Karte zeigt eine Warnung.
- **Grenzen, ehrlich:** fronius_modbus setzt keine Rückfallzeit für die Speichersteuerung. **Fällt Home Assistant aus,
  bleibt das Laden gesperrt**, bis jemand den Steuermodus wieder auf `auto` stellt (fronius_modbus, Fronius-App oder
  Raten zurücksetzen). Mit der Rückfall-Option der Fronius-Integration sollte der Wechselrichter das Laden nach einer Stunde
  freigeben; PV lädt den Akku dann wieder über das Ziel hinaus (siehe [Wenn Home Assistant ausfällt](#wenn-home-assistant-ausfällt)).
  Bei einem Stromausfall gibt der Wechselrichter über die Reserve nur das Entladen frei; ob er im Notstrom trotz Sperre aus
  PV lädt, steht nicht in der Fronius-Anleitung. Darum nur für die Tage bis zum Einbau verwenden, für Laden & Halten die
  Ausfall-Sensoren eintragen und vorher testen (Sicherheit, Punkt „Ladesperre“).

**Vollladen-Wächter**

Der Ladestand des BMS ist nach einem Vollladen am genauesten; dazwischen rechnet das BMS ihn über den Strom mit, und er
kann über Wochen abweichen (BYD: „The calculation of the state of charge is generally more precise if the battery
regularly sees full cycles“ – Service Guideline V1.5, Abschnitt 2.5). Im Sommer schafft das PV von selbst; im Winter
oft wochenlang nicht. Der Wächter aus `fronius_akku_vollladen.yaml`:

- merkt sich, wann der Ladestand des BMS zuletzt voll war (`input_datetime.akku_zuletzt_voll`; die Karten zeigen es an).
  Ist der Helfer noch leer (neu angelegt: genau 00:00:00, die Karte zeigt „noch nicht bekannt – zählt ab jetzt“), trägt
  der Wächter spätestens 10 Minuten nach dem Anlegen der Automation die aktuelle Zeit ein und zählt ab dann. Einen
  Neustart von Home Assistant braucht es dafür nicht (bis Paket 1.25.0 schon: vorher blieb der Helfer leer, und das
  Vollladen wurde nie fällig),
- prüft täglich zur Prüfzeit (Standard 01:00, mit „Tagsüber“ am Vormittag – siehe unten), ob das länger her ist als eingestellt
  (`input_number.akku_vollladen_tage`, Standard 14 Tage – ein Erfahrungswert, BYD nennt keinen Abstand; ab Paket 1.70.0
  ab 1 Tag). Hat der Wächter selbst voll geladen, zählen die Tage ab dem Start dieser Ladung (ab Paket 1.70.0; vorher ab
  dem Ende – darum kam die nächste Ladung meist einen Tag später als eingestellt),
- Stufe **„Nur erinnern“**: Meldung, **„Aktiv“**: lädt über die Akku-Steuerung aus dem Netz auf 100 % („Laden aus Netz“,
  Ziel 100 %, eigene Leistung – Standard 1,5 kW – und Höchstdauer). Ziel, Leistung und Dauer der Akku-Steuerung werden
  vorher gemerkt (`input_text.akku_vollladen_merker`) und danach zurückgestellt, wenn sie noch auf den Werten des
  Wächters stehen. Ab Paket 1.79.4 auch dann, wenn der Start nicht klappt; sind die Werte nicht lesbar oder fehlt der Merker
  (mindestens 100 Zeichen), startet er nicht und meldet das. Lässt sich am Ende ein Wert nicht zurückstellen, nennt ihn
  die Meldung, und der Wächter versucht es alle 10 Minuten wieder, höchstens 12 Stunden lang.
- **Zellschutz:** Während „Laden aus Netz“ greift die Lade-Bremse nicht. Erreicht die höchste Zelle die Bremsspannung
  (Standard 3,45 V), senkt der Wächter die Ladeleistung auf eine Endleistung (Standard 500 W); über der
  Abbruchspannung (Standard 3,70 V, ab Paket 1.8.0; vorher 3,65 V) beendet er das Laden. Ab Paket 1.79.4 gilt das auch, wenn die Zelle
  schon vor dem Laden darüber lag. Ist der Akku-Modus kurz nicht lesbar, gilt das Laden ab Paket 1.80.4 erst nach 15 Minuten als beendet;
  bis dahin bleibt der Schutz aktiv. Das BMS schützt die Zellen ohnehin selbst. Steht **Sanftes Netzladen** auf „Aktiv“, senkt der
  Wächter nicht selbst – das übernimmt Sanftes Netzladen, früher und in zwei Stufen; den Abbruch behält der Wächter.
  Warum 3,70 V: Das BMS meldet „voll“ (Kalibrierung auf 100 %) erst bei einer höchsten Zelle von ≈ 3,65 V (191 Fälle,
  Median 3,652–3,655 V). Danach lädt der Wechselrichter in kurzen Stößen weiter; darin stieg die Zelle am 28./29.11. bis
  3,657 V (2,0 kW) bzw. 3,692 V (2,5 kW). Ein Abbruch bei 3,65 V läge genau an der Kalibriergrenze und könnte die
  Ladung beenden, bevor das BMS auf 100 % gezählt hat. Bei diesen beiden Ladungen hätte er nicht gegriffen (höchstens
  20–30 s am Stück darüber, der Abbruch braucht 1 Minute); mit kleiner Leistung ist das nicht gemessen. Wer seine
  Automation mit 3,65 V angelegt hat, stellt das Feld „Abbruch ab höchster Zelle“ dort auf 3,70 V.
- **Ende:** sobald das BMS voll meldet (2 min über 99,5 %), wenn die Akku-Steuerung von sich aus endet (Ziel oder
  Höchstdauer), bei Abbruch oder wenn jemand den Modus umstellt. Fehlen dem BMS dann höchstens 5 %, wartet die Meldung bis zu 3 Minuten
  auf seine 100 % (ab Paket 1.78.0; nicht, wenn ein Benutzer beendet hat): Der Wechselrichter zeigt sie oft einige Sekunden früher.
  Startet Home Assistant in diesen Minuten neu oder werden die Automationen neu geladen, kommt sie danach (ab Paket 1.78.1; vorher fiel sie aus): beim Start oder
  beim nächsten 10-Minuten-Takt, sobald der Ladestand wieder lesbar ist, und bei Bedarf wieder nach bis zu 3 Minuten. Ist nicht
  bekannt, ob das BMS inzwischen 100 % gemeldet hat, sagt sie das und nennt Ladestand und Zellspannung vom Ende. Nach 12 Stunden
  entfällt sie. Ist der Ladestand am Ende gar nicht lesbar, wartet die Meldung ab Paket 1.79.0, bis er wieder da ist, höchstens
  30 bis 40 Minuten; danach sagt sie, dass nicht bekannt ist, ob der Akku voll wurde. Wurde der Akku nicht voll, kommt ein neuer Versuch
  frühestens nach 3 Tagen, damit nicht jeden Tag aus dem Netz geladen wird, wenn es knapp nicht reicht (ab Paket 1.70.0
  nur dann; vorher auch nach einer erfolgreichen Ladung). Ab Paket 1.71.1 rechnen Zeitplan, Winter-Schonung,
  Ausgleichs-Halten und die Karte diese Sperre mit; vorher setzten sie in den Nächten dazwischen umsonst aus. Die Tage
  kommen aus den Feineinstellungen der Karte („Neuer Versuch frühestens nach“), sonst aus der Eingabe „Neuer Versuch des
  Vollladen-Wächters“ der drei Automationen (Vorgabe 3). Wer ihn nur in der Automation des Wächters geändert hat, stellt ihn
  am besten in der Karte ein – die Karte kennt nur diesen Wert.
- Nicht gestartet wird, wenn der Akku-Modus nicht „Automatik“ ist oder Laden & Halten läuft. Endet Laden & Halten bis zu
  5 Minuten nach der Prüfzeit, startet der Wächter danach (ab Paket 1.74.0) – etwa, wenn ein Zeitfenster genau dann aufhört. Die Kalibrierhilfe
  möchte nachts einen niedrigen Ladestand – in Nächten mit Vollladen kommt sie nicht zum Zug. Mit „Tagsüber“ (unten)
  lädt der Wächter erst nach ihrem Fenster, dann kommen beide am selben Tag zum Zug.
- In der Akku-Steuerungs-Karte: Abschnitt **„Vollladen“** mit Stufe (Aus / Erinnern / Aktiv) und „zuletzt voll … ·
  fällig ab …“. Für „Aktiv“ fragt die Karte nach; sie nennt die Höchstmenge Netzstrom je Ladung.
- **Nächste Ladung aussetzen** (ab Paket 1.26.0, bis 1.37.0 „Diese Nacht aussetzen“): Der Knopf in der Karte setzt
  den Helfer `input_datetime.akku_vollladen_aussetzen` auf 24 Stunden später, genau eine Prüfzeit fällt hinein. Bis dahin startet
  und erinnert der Wächter nicht, er schreibt nur „fällig …, ausgesetzt bis …“ ins Logbuch; „Doch nicht aussetzen“
  nimmt es zurück. Eine ausgesetzte Prüfzeit zählt nicht als Versuch, bei der nächsten geht es normal weiter. Der
  Zeitplan setzt wegen eines ausgesetzten Vollladens nicht mehr aus.
- **Vorankündigung** (ab Paket 1.26.0, nur „Aktiv“): Standard 3 Stunden vor der Prüfzeit kommt eine Meldung, wenn zu
  dieser Prüfzeit geladen wird – nur, wenn dann wirklich gestartet würde. Dann bleibt Zeit zum Aussetzen, in der
  Karte oder mit dem Knopf „Heute nicht“ in der Meldung (siehe „Knöpfe in Meldungen“ unten). Eingabe „Vorankündigung“,
  0 = aus. In der Meldung steht `{{ anlass }}` = `vorschau`. Läuft zu diesem Zeitpunkt gerade Laden & Halten (etwa ein
  Zeitfenster) oder „Laden aus Netz“, sagt die Meldung dazu, dass es bis zur Prüfzeit beendet sein muss (ab Paket 1.79.0; vorher
  kam dann keine). Keine kommt, wenn der Akku gerade aus dem Netz auf 100 % lädt (dann ist er zur Prüfzeit voll), und bei „Entladen“.
- **Nachts / Tagsüber** (ab Paket 1.38.0): Schalter in der Karte, Abschnitt „Vollladen“. Er schreibt die Prüfzeit in
  die Feineinstellungen (`input_text.akku_vollladen_werte`, Feld `u`): „Nachts“ 01:00, „Tagsüber“ 30 Minuten nach dem
  Ende des Fensters der Kalibrierhilfe (Feineinstellung „bis“, Standard 10:00 → 10:30; frühestens 10:30, spätestens
  17:00). Die Vorankündigung kommt dann am Morgen. Zeitplan und Winter-Schonung nehmen die neue Prüfzeit von selbst.
  **Nicht getestet:** Laden aus dem Netz am Tag, während PV erzeugt. Beim ersten Mal dabei sein und Ladeleistung,
  Netzbezug und Ende ansehen.
- **Eigene Uhrzeit** (ab Paket 1.70.0): Die Uhrzeit in derselben Zeile ist ein Feld; was dort steht, landet ebenso im Feld
  `u`. Der Wächter prüft jede Minute, jede Uhrzeit wirkt.
- Nach einem Neustart von Home Assistant während des Ladens räumt der Wächter beim Ende trotzdem auf (Merker
  `input_boolean.akku_vollladen_eingriff`).

**Lade-Bremse**

- Alle 30 s: Erreicht die höchste Zelle den Startwert (Standard 3,45 V), wird die PV-Ladebegrenzung auf 80 % der
  aktuellen Ladeleistung gesetzt (auf 100 W gerundet), dann weiter in 20-%-Schritten, nie unter die Mindestleistung
  (Standard 1,8 kW).
- Gelöst wird unter dem Freigabewert (Standard 3,37 V), wenn der Akku 10 Minuten nicht geladen hat, bei Stufe „Aus“ oder
  wenn der Akku-Modus nicht „Automatik“ ist: PV-Ladebegrenzung auf die Freigabeleistung
  (Standard 12 800 W; ab Paket 1.68.0 höchstens der Höchstwert der Zahl, also die Bezugsleistung des Akkus – ebenso die
  Kalibrierhilfe), Steuermodus zurück auf `auto`, danach optional eigene Aktionen.
- **Kein zu frühes Lösen** (ab Paket 1.74.0): Eine Wolke oder ein Ladestand ab 99,5 % löst die Bremse nicht mehr. Vorher fing sie
  nach einer Wolke mit hoher Leistung neu an, und bei vollem Akku griff sie nicht mehr ein, obwohl die höchste Zelle noch über dem
  Freigabewert lag. Bei vollem Akku senkt sie jetzt weiter, wenn die Zelle steigt. Solange sie eingreift, warten Entladesperre (Laden &
  Halten), Lade-Grenze und Kalibrierhilfe – bei vollem Akku und Sonne auch Stunden.
- Zellspannungen außerhalb von 2,5 bis 4,0 V und kurze Ausfälle des Sensors überspringt sie (ab 1.74.0). Fehlt der Wert
  15 Minuten lang, löst sie (bis Paket 1.78.1: 10 Minuten). Fällt nur die Akku-Leistung aus, zählt das nicht als „lädt nicht“.
  War der Wechselrichter nicht lesbar, zählen die 10 Minuten ohne Laden ab Paket 1.80.4 neu, sobald er wieder da ist. Vorher blieb die
  Begrenzung dann manchmal, bis die Zelle unter den Freigabewert fiel.
- Stufen: „Aus“, „Nur beobachten“ (nur Logbuch, kein Eingriff) und „Aktiv“. Jeder Schritt steht im Logbuch bei
  der Entität „Akku Lade-Bremse“ (mit Zellname wie `M4.16`, Spannung, Ladeleistung, Ladestand).
- Endet „Laden aus Netz“ oder „Entladen“, wartet sie höchstens 10 s, bis der Wechselrichter umgestellt ist, und begrenzt erst dann (ab
  Paket 1.79.1). Sonst höbe das spätere `auto` die Begrenzung bis zum nächsten Takt wieder auf.
- Wird der Wechselrichter von außen umgestellt, setzt sich die Bremse zurück.
- Mit der Lade-Grenze (ab Paket 1.53.0): Begrenzt sie gerade, gibt die Bremse beim Lösen an sie zurück – PV-Ladebegrenzung
  auf die Grenze, der Steuermodus bleibt `pv_charge_limit`, keine eigenen Aktionen.

**Lade-Grenze (höchste Ladeleistung des Akkus, ab Paket 1.53.0)**

- Der Akku lädt aus PV höchstens mit der eingestellten Leistung (Standard 5 kW) – ab einem Ladestand (Standard 80 %)
  oder mit „Immer begrenzen“ bei jedem Ladestand. Was er darüber nicht nimmt, geht ins Netz.
- Alle 30 s (zur Sekunde 15 und 45, nicht gleichzeitig mit der Lade-Bremse): Lädt der Akku mit mindestens 80 % der
  Grenze, stellt die Automation den Speicher-Steuermodus auf `pv_charge_limit` und die PV-Ladebegrenzung auf die Grenze.
  fronius_modbus setzt die Begrenzung beim Wählen erst aufs Maximum; die Automation schreibt danach die Grenze.
- Gelöst wird, wenn der Akku 2 Minuten nicht mehr lädt, der Ladestand 3 Punkte unter den Startwert fällt, bei
  Stromausfall oder Stufe „Aus“: PV-Ladebegrenzung aufs Maximum, Steuermodus zurück auf `auto`, danach optional eigene
  Aktionen (z. B. Raten zurücksetzen). Nachts und beim Entladen steht der Wechselrichter also auf `auto` – Kalibrierhilfe,
  Spitzen kappen und Einspeisen brauchen das.
- Nur im Akku-Modus „Automatik“ und nur fürs Laden aus PV. Laden aus dem Netz, Entladen, Ladesperre und Kalibrierhilfe
  haben Vorrang; danach greift die Grenze von selbst wieder. Hält Laden & Halten über die Entladesperre
  (`block_discharging`), bleibt die Grenze in der PV-Ladebegrenzung stehen – fronius_modbus lässt die Zahl dort zu; an
  einer echten Anlage noch nicht ausprobiert.
- Die Lade-Bremse hat Vorrang: Greift sie ein, schreibt die Lade-Grenze nichts; beim Lösen gibt die Bremse an sie
  zurück (Lade-Bremse ab Paket 1.53.0). Eine ältere oder selbst geschriebene Bremse stellt beim Lösen auf `auto` – dann
  greift die Grenze im nächsten Takt wieder, sobald der Akku nahe an ihr lädt.
- Jeder Schreibbefehl wird geprüft und bis zu dreimal wiederholt. Scheitert er trotzdem, steht „Achtung …“ im Logbuch und
  es kommt eine Meldung – höchstens alle 30 Minuten; der nächste Takt versucht es wieder.
- Stufen: „Aus“, „Nur beobachten“ (Logbuch „würde die Ladeleistung auf … begrenzen“ und „würde lösen“) und „Aktiv“.
  Grenze, Startwert und „Immer begrenzen“ stellt die Karte ein (Helfer `input_text.akku_lade_grenze_werte`,
  `{"p": 5000, "s": 80, "a": 0}`). Jeder Schritt steht im Logbuch bei „Akku Lade-Grenze“.
- **Mehrere Türme (ab Paket 1.63.0):** Mit „Grenze je Turm“ in der Karte (`"t": 1` im Helfer) gilt die Grenze je Turm;
  die Automation nimmt sie mal der Anzahl Türme aus dem Sensor im Eingang „Anzahl Türme“ (Standard `sensor.byd_towers`
  von byd_hvs; ohne gültigen Wert 1–4 gilt ein Turm, bei einem Ausfall bis 15 Minuten bleibt die Grenze, wie sie ist), höchstens bis zum Maximum der PV-Ladebegrenzung. Die Karte zeigt
  darunter, was ein Turm allein am Ladeende bekommt: Geht ein Turm vor dem anderen vom Link, bekommt der andere die ganze
  Leistung. Ohne den Schalter rechnet die Automation wie bisher.

**Lade-Bremse · Kalibrierhilfe (SOC-Feinkalibrierung)**

Das BYD-BMS rechnet seinen Ladestand (SOC) über den Strom mit und stellt ihn nur an bestimmten Punkten nach. Neben
dem Vollladen gibt es die **„SOC calibration fine“**: Läuft die tiefste Zelle bei kleinem Strom (höchstens ~1,9 A je
Turm, etwa 2 Stunden lang) durch ein Spannungsfenster, setzt das BMS den Ladestand auf einen festen Wert – bei 10–30 °C

| tiefste Zelle | SOC (HVS und HVM) | zweiter Satz, nur neuere HVM |
|---|---|---|
| 3150 mV | 9 % | – |
| 3180 mV | – | 8 % |
| 3190 mV | 18 % | – |
| 3200 mV | 22 % | – |
| 3220 mV | – | 18 % |
| 3235 mV | – | 20 % |

(±5 mV; aus den Parametertabellen von BYD, Register 288–359, im BMS-Log als „SOC calibration fine“.) Bei der HVM haben die
Tabellen 12.1, 13.1 und 14.1 in den Registern 432–503 einen zweiten Satz. Wann das BMS welchen nimmt, ist nicht belegt; vermutlich gilt
der erste beim Entladen und der zweite in Ruhe. Im Alltag kommt das alles selten zustande: Nachts zieht das Haus meist mehr als
1,9 A × Akkuspannung (bei einer HVS 12,8 rund 1 kW).

- Die Kalibrierhilfe begrenzt im Zeitfenster (Standard 02:00–10:00) und unter einem Ladestand (Standard 30 %) die
  Entladeleistung auf **Strom × Türme × Akkuspannung** (Standard 1,7 A je Turm, auf 100 W abgerundet) – Steuermodus
  `discharge_limit`, Zahl „Entladebegrenzung“ von fronius_modbus. Was das Haus mehr braucht, kommt so lange aus dem Netz.
- **Vollständiger Durchgang:** Ist sie mindestens 2 Stunden am Stück aktiv und fällt die tiefste Zelle danach unter
  „Durchgang fertig unter“ (3,14 V bei HVS und HVM; bis Paket 1.79.7 stand hier für die HVM 3,17 V) – oder hört der Akku von selbst auf zu entladen, weil die Reserve
  erreicht ist –, hatte das BMS seine Gelegenheit. Dann löst sie, merkt sich den
  Zeitpunkt in `input_datetime.akku_kalibrierhilfe_zuletzt`, meldet es (Aktion frei wählbar, Standard: Benachrichtigung
  in HA) und hilft frühestens nach der Pause (Standard 3 Tage) wieder. Ab Paket 1.79.0: Kommt die Leistung beim Beginn nicht
  am Wechselrichter an, schreibt sie sie 10 Minuten lang noch einmal; blieb das Entladen unbegrenzt, zählt der Durchgang nicht.
  Ab Paket 1.79.5 meldet sie das nach gut 10 Minuten einmal, über dieselbe Aktion: `anlass` ist dann „fehler“, nach einem
  vollständigen Durchgang „ende“.
  Nimmt der Wechselrichter schon das Umstellen nicht an, versucht sie es ab Paket 1.80.4 erst nach einer Stunde wieder.
- Gelöst wird außerdem am Ende des Zeitfensters, sobald der Akku lädt, bei Stufe ≠ „Aktiv“, bei Akku-Modus
  ≠ „Automatik“ und solange die Lade-Bremse eingreift; danach frühestens nach einer Stunde wieder. Begrenzt wird nur,
  wenn der Wechselrichter auf `auto` steht und der Akku gerade entlädt; ist der Wechselrichter nicht erreichbar, wartet sie.
  Zellspannungen außerhalb von 2,5 bis 4,0 V überspringt sie (ab Paket 1.74.0), sie zählen nicht als fertiger Durchgang.
- **Steht der Akku** vor Ablauf der 2 Stunden 10 Minuten lang, löst sie und zählt keinen Durchgang. Das kommt vor, wenn eine
  andere Automation die Reserve auf dem Ladestand hält (z. B. Reserve nachführen oder die Entlade-Bremse).
- **Während Laden & Halten pausiert sie:** Der Akku entlädt sich dann nicht, das BMS kann also nicht kalibrieren. Sie
  begrenzt nicht, löst einen laufenden Eingriff 5 Minuten nach dem Einschalten und zählt ihn nicht als Durchgang. Nach dem
  Ende wartet sie ebenfalls 5 Minuten. Eingabe „Schalter Laden & Halten“, vorbelegt mit `input_boolean.akku_laden_halten`.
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
  Helfer „Akku Entlade-Bremse Merker“ (mindestens 60 Zeichen). Fehlt er oder ist er zu kurz, bremst sie ab Paket 1.79.4 nicht und
  schreibt den Grund ins Logbuch; vorher blieb die Reserve oben.
- Freigabe – die gemerkte Reserve wird zurückgeschrieben –, sobald der Ladestand wieder mindestens 3 Punkte über der
  gesetzten Reserve liegt (2 Minuten; bewusst nicht schon bei „Akku lädt“: unter dem Mindest-Ladestand lädt der
  Wechselrichter selbst aus dem Netz nach – ob auch bis zu einer angehobenen Reserve, ist nicht belegt), bei Stromausfall
  (Binärsensor Notstrom bzw. Netzstatus wie bei Laden & Halten), bei Akku-Modus ≠ „Automatik“ oder Stufe ≠ „Aktiv“.
  **Während Laden & Halten schreibt sie die Reserve nie**; hat Laden & Halten am Ende die von der Bremse gesetzte Reserve
  zurückgestellt, räumt die Bremse sie danach selbst auf (Takt 10 Minuten). Schaltest du Laden & Halten schon beim Laden aus, wartet
  die Bremse ab Paket 1.79.0, bis es seine gemerkte Reserve zurückgeschrieben hat, höchstens 30 Minuten; vorher blieb deren Wert stehen.
- **Reserve im Eingriff umgestellt** (von dir oder einer fremden Automation)? Ab Paket 1.79.6 gilt der neue Wert als Ausgangswert: Ist die Zelle
  beim Entladen wieder zu tief, hebt die Bremse die Reserve nach 1 bis 11 Minuten neu an und stellt am Ende auf deinen Wert zurück. Im Logbuch
  steht dann „die Reserve wurde im Eingriff umgestellt“. Vorher bremste sie bis zum nächsten Laden nicht mehr. Soll der Akku trotzdem weiter
  entladen, stelle die Stufe auf „Aus“ oder „Beobachten“.
- **Ausnahme alle 14 Tage:** Ist die letzte Leer-Kalibrierung des BMS (Sensor „SOC-Sprung unten“ der Begleit-Integration
  ab 0.3.0) länger her, lässt die Bremse den Akku einmal bis leer laufen – sonst kalibriert das BMS seinen Ladestand unten
  nicht mehr, und die Kapazitäts-Messung in „Verlauf & Bericht“ bekommt keinen Leer-Punkt. Ohne den Sensor: keine Ausnahme.
- Nachgerechnet an einer HVS 12,8 mit schwachem Modul (10 Monate Tagesarchiv, diese Regel Nacht für Nacht): Bei 3,00 V
  hätte sie 8-mal gehalten (alle im November, nie über 16 % Ladestand), 7-mal hätte die 14-Tage-Ausnahme den Akku leer
  laufen lassen. Je Halten kamen höchstens ~0,3 kWh weniger aus dem Akku (zusammen ~1,4 kWh); 3-mal hätte sie
  verhindert, dass die schwache Zelle bis ≈ 2,85 V gezogen wird. Bei 2,95 V 6-mal gehalten, bei 3,05 V 12-mal.
- Bewusst **nicht** über die Speichersteuerung (`block_discharging`): Die hat von sich aus keine Rückfallzeit – fiele Home Assistant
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

**Sanftes Netzladen (Ende beim Laden aus dem Netz)**

- Während „Laden aus Netz“ greift die Lade-Bremse nicht – sie wirkt nur in „Automatik“. Ohne Eingriff läuft die
  eingestellte Leistung bis zum Ende: Die höchste Zelle steigt dann binnen ein, zwei Minuten von 3,45 auf über 3,6 V,
  und der Wechselrichter lädt in Stößen weiter (charging/holding), bis das BMS den Ladestand auf 100 % gezählt hat.
- `fronius_akku_netzladen_sanft.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzladen_sanft.yaml) senkt bei jeder Ladung über die Akku-Steuerung („Laden aus Netz“ mit Steuermodus
  `charge_from_grid` – auch beim Vollladen-Wächter und bei Laden & Halten) die **Netz-Ladeleistung** des
  Wechselrichters in zwei Stufen: ab einer höchsten Zelle von 3,40 V auf 1.200 W, ab 3,41 V auf 600 W (jeweils
  30 Sekunden lang). Die erreichte Stufe gilt bis zum Ende der Ladung – nach dem Senken sackt die Zellspannung etwas ab.
- Sie schreibt **nur die Netz-Ladeleistung und nur nach unten** (nie mehr als die Leistung der Akku-Steuerung). Die
  Leistung der Akku-Steuerung bleibt, wie sie ist, und gilt für die nächste Ladung. Schreibt die Akku-Steuerung
  zwischendurch eine höhere Leistung (z. B. weil jemand die Leistung ändert), senkt sie wieder. Sie beendet die Ladung nie
  selbst – Ziel und Höchstdauer bleiben bei der Akku-Steuerung; danach ist nichts zurückzustellen. Wird die Stufe während
  der Ladung auf „Aus“ oder „Nur beobachten“ gestellt, bekommt der Wechselrichter wieder die Leistung der Akku-Steuerung.
- Ist der Wechselrichter während der Ladung kurz nicht erreichbar oder startet Home Assistant neu, gilt die Stufe danach weiter (ab Paket 1.79.6).
  Vorher war sie vergessen: „Aus“ gab die Leistung dann nicht mehr zurück, und die Ladung lief bis zum Ende mit der gesenkten.
- **Nachgerechnet** (HVS 12,8, Tagesarchiv 25.01.–28.11.2026 in 2-Minuten-Schritten, BMS-Log): Bei drei Netzladungen mit
  1,4–2,0 kW kamen ab 3,40 V noch 210–235 Wh bis zum steilen Anstieg (höchste Zelle 3,50 V), ab 3,45 V nur 0–50 Wh –
  die 3,45 V des Vollladen-Wächters kommen zu spät. Bei höherer Leistung liegt die Zellspannung höher, 3,40 V kommt dann
  früher (über 2,6 kW etwa 1 kWh vorher). In den feinen HA-Werten (alle ~20 s) der Netzladungen vom 28.11. (2,0 kW) und
  29.11. (2,5 kW) hätte Stufe 1 etwa 7 Minuten und Stufe 2 etwa 3,5 Minuten vor dem steilen Anstieg gegriffen. Die
  Werte für Stufe 2 stützen sich sonst auf wenige Ladungen mit rund 1,2 kW und sind vorläufig.
- **Ob es den Zellen hilft, ist nicht belegt.** Das BMS meldet „voll“ (Kalibrierung auf 100 %) erst, wenn eine Zelle
  ≈ 3,65 V erreicht – in 191 Fällen im Median 3,652–3,655 V, bei jeder Ladeleistung gleich; auch die Zeit über 3,50 V
  hing nicht von der Leistung ab. Nach dem ersten Stopp lädt der Wechselrichter in drei, vier kurzen Stößen (20–30 s,
  dazwischen „holding“) mit **voller** Leistung weiter, bis das BMS auf 100 % gezählt hat. In diesen Stößen stieg die
  höchste Zelle am 28.11. mit 2,0 kW bis 3,657 V, am 29.11. mit 2,5 kW bis 3,692 V. Möglich sind also niedrigere
  Spitzen in den Stößen – belegt ist das erst mit einer begleiteten Ladung (siehe Sicherheit).
- **Dauer:** Die Ladung dauert länger – aus wenigen Ladungen berechnet bis zum steilen Anstieg bei 2,5 kW etwa
  10 Minuten, bei 4 kW bis etwa 40 Minuten mehr. Wie lange die Endphase bis 100 % mit 600 W dauert, ist noch nicht
  gemessen (mit voller Leistung zählte das BMS in etwa 10–12 Minuten auf 100 %). Die Höchstdauer der Akku-Steuerung wird beim Start fest gesetzt; bleiben beim Erreichen von Stufe 1
  weniger als 45 Minuten, steht ein Hinweis im Logbuch.
- **Mit dem Vollladen-Wächter:** Steht Sanftes Netzladen auf „Aktiv“, senkt der Wächter nicht mehr selbst (seine
  Endleistung ab 3,45 V); seinen Abbruch behält er.
- Stufen „Aus“, „Nur beobachten“ (Logbuch-Eintrag „würde senken …“, je Stufe einmal; die Stufe steht auch im Merker)
  und „Aktiv“; die Karte zeigt den Teil „Sanftes Netzladen“ unter der Lade-Bremse und die letzten zwei Einträge mit
  denen der Lade-Bremse.
- **Mehrere Türme (ab Paket 1.63.0):** Eingang „Leistung je Turm“ (oder in der Karte unter Feineinstellungen): Die
  Leistungen der beiden Stufen gelten dann je Turm und werden mit der Anzahl Türme malgenommen (Eingang „Anzahl Türme“,
  Standard `sensor.byd_towers`; ohne gültigen Wert ein Turm, eine schon erreichte Stufe behält ihre Leistung). Nie mehr als die Leistung der Akku-Steuerung.

**Reserve nachführen (Winter: Reserve halten ohne Nachladen aus dem Netz)**

Idee aus einer Anfrage: Wer im Winter wenig PV hat, möchte eine Reserve halten (z. B. 40 %) – aber ohne dass der
Wechselrichter sie aus dem Netz nachlädt. Genau das tut er nämlich, wenn der Ladestand durch den Eigenverbrauch des BMS
unter den eingestellten Mindestwert sinkt.

- **Beobachtet (Archiv 2026, GEN24 + BYD HVS, Mindestwert 5 %):** Fällt der Ladestand auf 3,0–3,2 %, lädt der
  Wechselrichter nachts mit ~415 W bis genau 5,0 % (20–30 Minuten, 125–210 Wh) – 2026 etwa zwölfmal. Der Ladestand sinkt
  ohne Entladen um rund 3 Punkte am Tag, unter 20 % ebenso wie zwischen 50 und 80 %. Von 40 % bis 5 % dauert es also rund
  12 Tage. Beim HVM sinkt er vermutlich langsamer, etwa 1,3 bis 1,8 Punkte am Tag, also 3 bis 4 Wochen – das ist nur ein Wert aus
  dem Forum von einer Anlage.
- **Nicht belegt:** welche Einstellung das Nachladen auslöst (Notstromreserve, SoC-Minimum im Batteriemanagement oder
  Modbus-Speicherreserve stehen hier alle auf 5 %) und ob die Schwelle bei höheren Werten auch gut 2 Punkte beträgt.
  Deshalb vor „Aktiv“ testen (siehe Sicherheit). Ist es die Modbus-Speicherreserve, setzt `script.reset_charging` sie
  auf 5 % zurück – dann passt die Notstromreserve als Hebel nicht.
- `akku_reserve_nachfuehren.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_reserve_nachfuehren.yaml) (alle 5 Minuten): Bis zum **Startwert** wird normal entladen. Liegt der Ladestand
  einen ganzen Punkt unter der Reserve, senkt HA sie auf die nächste ganze Zahl über dem Ladestand (je Lauf 1 Punkt, nie
  unter die **Untergrenze**). Die Reserve bleibt so knapp über dem Ladestand: Der Akku gibt nichts ans Haus ab und der
  Wechselrichter hat keinen Grund nachzuladen. Erreicht der Ladestand wieder den Startwert (PV), geht die Reserve auf
  den Startwert zurück. Jede Änderung erst nach 10 Minuten Bestätigung – ein einzelner falscher Wert ändert nichts;
  angehoben wird nie über den abgerundeten Ladestand. Liegt der Ladestand schon unter dem Startwert und wird noch nicht
  gehalten (nach dem Einschalten oder nach dem Höherstellen des Startwerts), geht die Reserve nach der Bestätigung einmal auf
  den Ladestand; bis dahin vergehen 10 bis 15 Minuten. Bis 1.62.0 unterblieb das, wenn der Ladestand erst in dieser Zeit unter
  den Startwert fiel oder der Startwert im Betrieb höher gestellt wurde. Ab Paket 1.30.0 stellt die Automation die Reserve außerdem nie
  über 95 % (Eingabe „Höchste Reserve“): Mehr hat ein GEN24 als Notstromreserve nicht angenommen. Das Zurückstellen
  der Reserve von vorher ist davon nicht berührt.
- **Nachgerechnet** (Modell mit Nachladen 1,9 Punkte unter der Reserve, 22 Fälle): 10 Tage Halten ohne Nachladen;
  ohne die Automation (Reserve fest 40 %) 14-mal Nachladen. Empfindlichkeit: Kein Nachladen, solange der
  Wechselrichter erst mehr als 1,2 Punkte unter der Reserve nachlädt – wenn die Automation seinen eigenen Ladestand
  liest. Weicht der verwendete Sensor bis 0,6 Punkte nach oben ab, braucht es 1,8. Beobachtet: gut 2. Deshalb als
  Ladestand den des Wechselrichters eintragen (fronius_modbus „Ladezustand“), nicht den von byd_hvs. Senkt man stattdessen auf den abgerundeten Ladestand, nimmt
  das Haus bei jedem Schritt fast einen Punkt – die Reserve wäre in einem Tag weg.
- **Zusammenspiel:** Pause, solange Laden & Halten läuft oder seine Reserve noch nicht zurückgestellt hat, solange die
  Entlade-Bremse die Reserve hält (deren Reserve kann der Wechselrichter dann nachladen – das gehört zur Bremse) und meist noch
  5 bis 15 Minuten nach dem Lösen, bis sie ihren gemerkten Wert gelöscht hat (ab Paket 1.79.0),
  (wird die Entlade-Bremse genau dann ausgeschaltet, endet die Pause ab Paket 1.80.4 nach etwa 30 Minuten; vorher blieb sie, bis die
  Bremse wieder lief)
  solange die Kalibrierhilfe eingreift und bei „Laden aus Netz“/„Entladen“. Im Notstrom entlädt der Wechselrichter ohne
  Rücksicht auf die Reserve; sie folgt dann ohne Bestätigungszeit nach unten (bis 5 Punkte je Lauf), damit er nach der
  Rückkehr des Netzes nicht bis zur alten Reserve nachlädt – danach wird einmal neu auf dem Ladestand gehalten. Ändert
  jemand die Reserve von Hand, übernimmt die Automation den Wert. „Aus“ stellt die Reserve von vorher zurück (höchstens
  auf den Ladestand).
- **Hält die Reserve? (ab 1.62.0, nur „Aktiv“)** Sinkt der Ladestand unter der Reserve um mindestens 2 Punkte in höchstens 2 Stunden und
  danach um mindestens einen weiteren Punkt in höchstens einer Stunde, steht „Achtung: Der Akku entlädt trotz Reserve weiter …“ im
  Logbuch, und es kommt eine Meldung (Eingabe „Meldung, wenn der Akku trotz Reserve entlädt“, ohne Änderung in der Seitenleiste; beim
  selben Halten höchstens alle 24 Stunden). Die Automation warnt nur: Sie senkt die Reserve weiter mit, denn bliebe sie stehen, könnte
  der Wechselrichter bis dorthin aus dem Netz nachladen. Gezählt wird nur unter der Reserve – was die Sonne darüber geladen hat, darf
  das Haus wieder verbrauchen. Was zu prüfen ist: [Wenn etwas nicht klappt](../docs/anleitung.md#wenn-etwas-nicht-klappt).
  Nachgerechnet an den Aufzeichnungen einer HVS (zehn Monate): kein Fehlalarm in Ruhe, jede der rund 300
  nachgestellten Entladungen erkannt. Entlädt der Akku langsamer als etwa 1 Punkt je
  Stunde, kommt keine Warnung.
- **Grenzen:** Solange die Reserve hält, wird der Akku nie leer – das BMS kalibriert seinen Ladestand unten nicht, die
  Kapazitäts-Messung in „Verlauf & Bericht“ bekommt keinen Leer-Punkt, und die Kalibrierhilfe kommt nicht zum Zug.
  Unter der Untergrenze lädt der Wechselrichter wie gewohnt nach.
- Stufen „Aus“, „Nur beobachten“ (rechnet die Reserve im Merker mit und schreibt „würde …“ ins Logbuch – der Akku
  entlädt dabei normal weiter, deshalb nur den ersten Schritt, jeden 5. Punkt und die Untergrenze) und „Aktiv“; die Karte zeigt den Teil „Reserve nachführen“ mit Startwert, Untergrenze
  und „hält bei … seit … · noch ~N Tage bis …“.
- Andere Wechselrichter: Der Blueprint braucht nur einen Ladestand-Sensor und eine Zahl-Entität für Mindest-Ladestand
  bzw. Reserve; Laden & Halten, Entlade-Bremse und Akku-Modus sind optional. An anderen Wechselrichtern nie getestet.
  **Bei Sungrow, SMA und GoodWe nicht auf „Aktiv“ stellen** (nur aus Herstellerunterlagen und Nutzerberichten, nicht
  selbst geprüft): Ein Sungrow lädt aus dem Netz nach, sobald der Ladestand unter der Reserve liegt – und die
  Automation hält die Reserve absichtlich bis gut 1 Punkt über dem Ladestand. SMA und GoodWe speichern Mindest-Ladestand
  und Reserve im Flash und sehen sie nicht zum laufenden Schreiben vor; die Automation schreibt beim HVS rund 3-mal am
  Tag. Nimmt der Wechselrichter den Wert nicht an, versucht sie es 30 Minuten lang alle 5 Minuten, danach einmal je
  Stunde (ab 1.62.6, vorher immer alle 5 Minuten). „Nur beobachten“ schreibt nichts in den Wechselrichter.

**Zeitplan (Laden & Halten nach Uhrzeit)**

Für Tarife mit festen günstigen Stunden. Die Automation aus `fronius_akku_zeitplan.yaml` startet Laden & Halten zur
eingestellten Uhrzeit und beendet es am Ende des Zeitfensters. Sie schreibt nie selbst in den Wechselrichter.

- **Zeiten einstellen** in der Karte, Abschnitt „Zeitplan“ → „Zeit hinzufügen“: Beginn, Ende, Wochentage (sie gelten für den
  Beginn) und entweder „Laden und halten“ bis zu einem Ziel oder „Nur halten“ (ohne Netzladen bleibt der Stand, der beim
  Beginn da ist). Höchstens 8 Zeiten, je mindestens 30 Minuten, ohne Überschneidung. Liegt ein Ziel über 95 %, wird ab
  1.30.0 bis zum Ziel geladen und bei 95 % gehalten (siehe „Höchste Notstromreserve“ bei Laden & Halten); die Karte
  weist darauf hin. Das gilt auch für „Nur halten“ bei einem Ladestand über 95 %.
- **Leistung und Höchstdauer** kommen aus der Akku-Steuerung. Reicht die Höchstdauer nicht bis zum Ziel, wird nur der
  erreichte Stand gehalten. Das Ziel der Akku-Steuerung steht danach wieder wie vorher (ab 1.61.2, sobald der Akku-Modus
  wieder „Automatik“ ist: Beginnt zum Ende des Zeitfensters das Vollladen, erst nach ihm).
- **Entschieden wird am Beginn jedes Zeitfensters genau einmal.** Der Zeitplan setzt aus, wenn der Akku-Modus nicht
  „Automatik“ ist, Laden & Halten schon läuft (auch aus „Modul nachrüsten“), der Vollladen-Wächter in dieser Zeit laden
  will, weniger als 15 Minuten übrig sind oder bei „Nur halten“ der Ladestand unter 10 % liegt. Die Prüfzeit des Wächters
  nimmt der Zeitplan aus dessen Feineinstellungen (auch nach „Nachts / Tagsüber“). Nur wer sie allein in der Automation
  des Wächters geändert hat, trägt sie auch im Zeitplan ein. Hat Laden & Halten seine Reserve noch nicht zurückgestellt oder seine
  Entladesperre noch nicht gelöst (ab Paket 1.79.0), wartet der Zeitplan mit der Entscheidung, bis es so weit ist.
- **Von Hand eingreifen:** Beendest du Laden & Halten, startet es im selben Zeitfenster nicht noch einmal. Verlängerst du
  „Halten bis“, bleibt deine Zeit. Nimmst du den Zeitplan während des Haltens von „Aktiv“ oder löschst die Zeit, endet
  auch das Halten.
- **Stufen** „Aus“, „Nur beobachten“ (schreibt nur ins Logbuch, was er tun würde) und „Aktiv“. Einträge stehen im Logbuch
  unter „Akku Zeitplan“.
- **Lohnt es sich?** Nur, wenn der Strom beim Laden deutlich billiger ist als beim Verbrauchen (Faustwert: mindestens 15 % –
  so viel geht beim Laden und Entladen ungefähr verloren).
- **Fällt Home Assistant beim Laden aus,** lädt der Wechselrichter weiter, im schlimmsten Fall bis 100 %, und der Akku
  versorgt das Haus erst wieder, wenn Home Assistant zurück ist. Mit der Rückfall-Option der Fronius-Integration endet das
  Laden nach rund einer Stunde (siehe [Wenn Home Assistant ausfällt](#wenn-home-assistant-ausfällt)).
- **Grenzen:** Wer jede Nacht hält, macht den Akku selten leer; das BMS gleicht seinen Ladestand dann unten kaum ab. Die
  Lade- oder Entladeleistung nur begrenzen kann der Zeitplan nicht.
- Keinen Zeitplan im Wechselrichter (Zeitabhängige Batteriesteuerung) gleichzeitig benutzen; er stört laut Wiki von
  fronius_modbus die Steuerung über Modbus.

Stand: 38 Abläufe in der Simulation (`dev/akku-steuerung/test_zeitplan.py`). Auf „Aktiv“ einmal an einem GEN24 10.0 getestet
(04.12.2026, 18:00–18:45): Der Akku lud mit 2.500 W von 24 auf 29 %, hielt diesen Stand bis zum Ende, danach standen
Notstromreserve und Ziel wieder wie vorher. Eine ganze Nacht, „nur halten“ und mehrere Zeiten liefen dort noch nicht. Die erste
Nacht bitte kontrollieren.

**Lastspitzen (höchste Viertelstunde im Monat)**

<img src="../docs/bilder/de/31-lastspitzen.png" width="420" alt="Lastspitzen in der Akku-Steuerungs-Karte">

Manche Netzbetreiber verrechnen die höchste Viertelstunde des Monats (Leistungspreis); in Österreich soll das je nach
Netzbetreiber ab 2027, spätestens 2028 kommen. Dafür gibt es drei Teile, jeder für sich nutzbar:

- **Monatsspitze:** Die Karte zeigt die höchste Viertelstunde Netzbezug der letzten zwölf Monate. Gezählt wird aus dem
  Bezugszähler, auch bei Stufe „Aus“. Fällt Home Assistant oder der Zähler aus, fehlt diese Viertelstunde.
- **Netzladen begrenzen:** Solange die Akku-Steuerung aus dem Netz lädt, bleiben Haus und Akku zusammen unter der
  **Obergrenze** aus der Karte (Standard 2 kW). Läuft im Haus viel, lädt der Akku langsamer. Das Laden dauert dadurch länger
  und kann an der Höchstdauer enden, bevor das Ziel erreicht ist. Was das Haus allein braucht, lässt sich nicht begrenzen; auch
  nicht, was der Wechselrichter von selbst nachlädt (z. B. unter der Notstromreserve).
- **Spitzen kappen** (Automation aus `fronius_akku_netzziel.yaml`): Ohne diesen Teil versorgt der Akku das Haus, bis er leer
  ist, und jeder große Verbraucher danach läuft voll aus dem Netz. Mit ihm kommen schon vorher einige hundert Watt gleichmäßig
  aus dem Netz, und der Akku behält Vorrat für die Spitzen. Drei Stufen, je leerer der Akku, desto mehr Netzbezug (Standard:
  unter 24 % 500 W, unter 15 % 1.200 W, unter 10 % 1.900 W), nur in den gewählten Monaten.

Gut zu wissen beim Kappen: Der Wechselrichter holt den eingestellten Netzbezug auch, wenn die Sonne scheint, und lädt damit den
Akku. Das kostet etwas mehr Strom. Es lohnt sich nur, wenn dein Netzbetreiber die höchste Viertelstunde verrechnet – vorher
nachrechnen.

**Spitzen kappen ohne Web-Zugang (experimentell, ab 1.79.0)**

„Spitzen kappen“ braucht das Kunden-Passwort des Wechselrichters. Diese Automation (`fronius_akku_spitzen_modbus.yaml`) kommt ohne aus,
sie stellt nur den Speicher-Steuermodus und die Entladebegrenzung um. Beides zugleich geht nicht, die Karte schaltet das andere aus.

- **So arbeitet sie:** Fällt der Ladestand unter den **Vorrat** (Standard 20 %), sperrt sie das Entladen. Das Haus läuft dann aus dem Netz,
  Laden bleibt möglich. Braucht das Haus mehr als die Obergrenze, gibt sie nach rund 40 Sekunden so viel frei, wie darüber liegt, in
  Stufen von 500 W. Liegt der Ladestand 3 Punkte über dem Vorrat, löst sie die Sperre.
- **Schon höher gewesen?** War in diesem Monat eine Viertelstunde höher als die Obergrenze, zählt sie statt der Obergrenze. Sie ist
  ohnehin zu bezahlen.
- **Was es bringt:** Ohne Leistungspreis nichts. Mit Leistungspreis gerechnet null bis wenige Euro im Jahr, weil im Winter mehr Strom aus
  dem Netz kommt. An einem Wechselrichter gelaufen ist sie noch nicht, nur in der Simulation und in einem Test-Home-Assistant.
- **Fällt Home Assistant aus, bleibt die Sperre stehen**, im Winter womöglich tagelang: Der Akku entlädt nicht, das Haus läuft aus dem Netz.
  Zurück geht es in der Karte mit „Alles zurücksetzen“ oder am Speicher-Steuermodus mit `auto`.
- **Nicht mit Notstrom verwenden:** Ob der Wechselrichter den Akku bei einem Stromausfall trotz Sperre freigibt, ist nicht geklärt. Mit
  eingetragenen Sensoren für den Stromausfall löst sie, aber nur, solange Home Assistant läuft.
- Akku-Modus, Laden & Halten, Lade-Bremse, Kalibrierhilfe und Handbetrieb haben Vorrang. Unter dem Vorrat startet die Kalibrierhilfe nicht.
  Der Akku wird seltener leer, das BMS kalibriert seinen Ladestand dann seltener.
- **Einschalten:** Automation aus dem Blueprint anlegen (Pflicht: Netzleistung, „Speicher-Steuermodus“, „Entladebegrenzung“), dann in der
  Karte unter „Lastspitzen“ den Schalter „Spitzen kappen ohne Web-Zugang“. Die Karte stellt die Stufe dabei auf „Beobachten“, damit greift
  auch „Netzladen begrenzen“ nicht mehr ein. Fehlt ihr Helfer, bietet die Karte ihn danach an. Ein paar Tage im Logbuch nachsehen („Akku
  Spitzen ohne Web“), dann selbst „Aktiv“ wählen.
- **Bevor du die Automation abschaltest oder löschst, und vor einem Umstieg auf 2.0:** den Schalter oder die Stufe ausschalten und vier
  Minuten warten, bis der Speicher-Steuermodus auf `auto` steht. In 2.0 gibt es diese Funktion nicht.

**Einspeisen**

<img src="../docs/bilder/de/32-einspeisen.png" width="420" alt="Einspeisen in der Akku-Steuerungs-Karte">

Speist in einem Zeitfenster mit fester Leistung aus dem Akku ins Netz ein, bis er den eingestellten Ladestand hat – gedacht für
Sommerabende, wenn der Akku am nächsten Tag sicher wieder voll wird. Beginn, Ende, Leistung, Ladestand und Monate stellst du in
der Karte ein; in der Automation lässt sich eine Sonnen-Vorhersage eintragen, dann speist sie nur ein, wenn morgen genug Sonne
kommt. Bei einem festen Einspeisetarif bringt das kein Geld, nur mit Preisen, die am Abend höher sind.

**Für Spitzen kappen und Einspeisen gilt:**

- Beide stellen die Eigenverbrauchs-Optimierung des Wechselrichters auf einen festen Wert am Netzanschluss. Einspeisen hat
  Vorrang. Am Ende steht sie wieder auf „Automatisch“.
- Sie setzen aus, solange Laden & Halten läuft, der Akku-Modus nicht „Automatik“ ist, eine andere Automatik den Steuermodus
  benutzt oder du unter „Eigenverbrauch“ selbst einen Zielwert eingestellt hast. Steht so ein Zielwert schon, bevor sie beginnen, melden
  sie nach 10 Minuten einmal, worauf sie warten (ab Paket 1.79.5).
- Stellst du während des Kappens oder Einspeisens den Eigenverbrauch von Hand um, pausieren sie nach drei Minuten. Weiter geht es,
  wenn du die Stufe neu einschaltest.
- Nach dem Schreiben kontrollieren sie den Zielwert. Bleibt er stehen (etwa auf 20 W) oder nimmt der Wechselrichter den Befehl
  nicht an, versuchen sie es nach etwa zwei Minuten wieder (ab Paket 1.44.7). Erst wenn der Wert steht, kommt „speist … ein“ bzw.
  „holt … aus dem Netz“ ins Logbuch. Nimmt der Wechselrichter beim ersten Schreiben einen etwas anderen Wert (z. B. 1.000 statt
  1.500 W), gilt das.
- **Fällt Home Assistant aus, bleibt der Wert im Wechselrichter stehen.** Beim Kappen lädt der Akku dann weiter aus dem Netz, im
  schlimmsten Fall bis er voll ist; beim Einspeisen entlädt er sich bis zur Notstromreserve. Die Rückfall-Option der
  Fronius-Integration hilft hier nicht. Zurück geht es in der Karte unter „Eigenverbrauch“ mit „Automatisch“.
- Bevor du die Automation abschaltest oder löschst: beide Stufen auf „Aus“ stellen und eine Minute warten.

Stand: 98 Abläufe in der Simulation (`dev/akku-steuerung/test_lastspitzen.py`). An einem GEN24 10.0 kurz getestet (04.12.2026,
15 Minuten mit 1.000 W Netzbezug): Der Bezug hielt sich bei 1.003 bis 1.015 W, der Überschuss lud den Akku. **Noch nicht an einer
echten Anlage getestet:** ob der Akku eine Spitze wirklich abfängt, das Einspeisen und das Begrenzen des Netzladens.

**Winter-Schonung (schwache Zelle nicht lange fast leer liegen lassen)**

Für den Winter mit wenig PV und einem schwachen Modul, aus `fronius_akku_winter_schonung.yaml` (ab Paket 1.26.0):

- **Ablauf:** Liegt der Ladestand bei höchstens 5 % und die tiefste Zelle unter 3,00 V, beginnt eine Zählung. Bleibt
  das 6 Stunden so, startet sie Laden & Halten: aus dem Netz auf 10 % laden und dort 24 Stunden halten. Danach steht das
  Ziel wieder wie vorher (beginnt genau dann das Vollladen oder „Entladen“ von Hand, erst danach, ab 1.61.5), und die Zählung beginnt von vorn.
  Steigt die Zelle vorher 0,02 V über die Schwelle oder der Ladestand über 6 %, endet die Zählung ohne Ladung. Sie steht im Merker `input_text.akku_winter_schonung_merker` und
  übersteht Neustarts. Alle Werte lassen sich in der Karte unter „Feineinstellungen“ ändern.
- **Schreibt nie selbst in den Wechselrichter:** Laden und Halten übernehmen Akku-Steuerung und Laden & Halten mit ihrer
  Leistung und Höchstdauer. Laden & Halten braucht dafür „Vorher aus dem Netz bis zum Ziel laden“ (Standard), sonst
  hält es nur.
- **Setzt aus,** wenn Laden & Halten schon läuft, der Akku-Modus nicht „Automatik“ ist, ein Stromausfall erkannt ist,
  die Kalibrierhilfe eingreift oder der Vollladen-Wächter in dieser Zeit ohnehin auf 100 % laden will. Ist die Entladesperre von
  Laden & Halten noch nicht gelöst, wartet sie (ab Paket 1.79.0). Beendest du Laden & Halten vorher, startet sie erst nach einer neuen Zählung wieder.
- **Stufen** „Aus“ (nach dem Anlegen), „Nur beobachten“ (schreibt ins Logbuch „würde laden …“) und „Aktiv“. In der Karte
  steht sie unter „Zellschutz“.
- **Warum:** Die Entlade-Bremse schützt die schwache Zelle nur beim Entladen. Liegt der Akku danach still, sinkt eine
  Zelle mit hoher Selbstentladung trotzdem weiter. Nachgerechnet an einer HVS mit schwachem Modul (stündliche
  Statistik, gut 10 Monate): Bei höchstens 5 % Ladestand lag die tiefste Zelle 2-mal mindestens 6 Stunden unter 3,00 V
  (im November und Dezember, einmal 18 Stunden bis 2,87 V). Je Ladung von 3 auf 10 % kommen etwa 7 % der Kapazität aus
  dem Netz (bei 12,8 kWh knapp 1 kWh).
- **Nicht belegt:** ob langes Liegen fast leer der schwachen Zelle schadet und ob 10 % dagegen genügen – das kann nur
  der Hersteller sagen. Wer einen Garantiefall offen hat, fragt vor „Aktiv“ den Hersteller oder Installateur.

Stand: 30 Abläufe in der Simulation (`dev/akku-steuerung/test_winter_schonung.py`), deutsch und englisch. **Lief noch an
keiner echten Anlage.**

**Ausgleichs-Halten (Akku einmal ins Ausgleichsfenster fahren und dort halten)**

Für einen Turm, in dem ein Modul der Ladung hinterherhinkt, aus `fronius_akku_ausgleich.yaml` (ab Paket 1.42.0):

- **Ablauf:** Zur Startzeit (Standard 17:00) und nur unter 45 % Ladestand startet es Laden & Halten: aus dem Netz auf das
  obere Ziel laden (Standard 80 %). Hält Laden & Halten dort, senkt es das Ziel aufs Fenster (Standard 70 %); das Haus
  entlädt den Akku hinein. Dort hält es bis zur Endzeit (Standard 12:00 am nächsten Tag). Danach steht das Ziel wieder wie
  vorher und die Stufe auf „Nur beobachten“: ein Durchgang je „Aktiv“. Wird am Ende gerade aus dem Netz geladen (etwa vom
  Vollladen), erst nach dem Laden (ab 1.61.3). „Entladen“ von Hand bricht den Durchgang ab und läuft bis zum Ziel des
  Haltens; Ziel und Stufe stehen erst danach wieder wie vorher (ab 1.61.5).
- **Warum von oben:** Beim Laden liegen die Zellen auf der flachen Stufe eng beisammen, beim Entladen weit auseinander. Nur
  von oben kommend steht das hinkende Modul schon unten und die anderen noch oben – dann gleicht das BMS passiv aus (es
  entlädt die höheren Zellen). Im Winter steht der Akku meist fast leer, dort gleicht es gar nicht aus.
- **Prüft nach Zellspannung:** 20 Minuten nach dem Erreichen des Fensters muss die tiefste Zelle über 3,21 V liegen und die
  Spreizung mindestens 25 mV betragen, sonst endet der Durchgang („Fenster verfehlt“; ein gesunder Akku endet damit
  sofort). Liegt die Spreizung 45 Minuten unter 20 mV, ist ausgeglichen.
- **Bricht ab** bei einer Zelle über 3,65 V, Ladestand über 85 %, tiefster Zelle unter 3,20 V im Halten, Stromausfall,
  anderem Akku-Modus, wenn Laden & Halten nach 6 Stunden noch nicht oben hält oder wenn es über die Entladesperre hält.
  Ändert jemand Ziel oder „Halten bis“ von Hand, hält es sich heraus und stellt nichts zurück.
  Sind die beiden nur kurz nicht lesbar, wartet es ab Paket 1.80.4 ab. Der Abbruch über 3,65 V gilt seither bis 4,0 V; vorher hielt es
  Werte ab 3,8 V für Messfehler.
- **Setzt aus,** wenn Laden & Halten schon läuft, der Akku-Modus nicht „Automatik“ ist, ein Stromausfall erkannt ist, die
  Kalibrierhilfe eingreift, der Vollladen-Wächter in dieser Zeit laden will oder in der Karte bei Laden & Halten „Halten
  über Entladesperre“ bzw. „nicht aus dem Netz laden“ eingestellt ist.
- **Schreibt nie selbst in den Wechselrichter:** Laden und Halten übernehmen Akku-Steuerung und Laden & Halten. Beendet
  Laden & Halten 10 Minuten nach „Halten bis“ nicht (etwa weil seine Automation fehlt), schaltet es den Schalter selbst aus.
- **Stufen** „Aus“ (nach dem Anlegen), „Nur beobachten“ (schreibt ins Logbuch „würde starten …“) und „Aktiv“; Helfer
  `input_select.akku_ausgleich` und `input_text.akku_ausgleich_merker` (bis 255 Zeichen) aus dem Helfer-Paket. In der
  Karte steht es unter „Zellschutz“. Zeiten und Grenzen stehen in der Automation (Eingaben). In der Karte ändern lassen sich
  nur „Ziel selbst suchen“ (ab 1.77.0, siehe unten) und ab 1.76.0 das Fenster (Feineinstellungen, Helfer
  `input_text.akku_ausgleich_werte`): 50 bis 80 % in ganzen Prozent, mindestens 5 % unter dem oberen Ziel. Bis 1.75 rundete die Automation auf 5 %. Im Zweifel etwas höher
  wählen: Liegt das Ziel zu tief, gleicht das BMS gar nicht mehr aus. Ist schon gesenkt, gilt eine Änderung erst beim nächsten
  Durchgang. Auch das obere Ziel bleibt während des Ladens so, wie es beim Start war.
- **Ziel selbst suchen (experimentell, ab 1.77.0):** Schalter in den Feineinstellungen der Karte oder Eingabe der Automation,
  Vorgabe aus. Statt auf ein festes Ziel zu senken, vergleicht die Automation beim Entladen jede Minute die Module (Mitte der
  Zellen je Modul). Liegt eines 3 Minuten lang mindestens 15 mV unter den anderen seines Turms, hält sie an, sobald der angezeigte
  Ladestand das nächste Mal fällt (abgerundet auf ganze Prozent), aber mindestens 5 % unter dem oberen Ziel. Findet sie bis 65 % nichts, endet der Durchgang („kein Fenster
  gefunden“). Abstand, Dauer und untere Grenze sind Eingaben der Automation.
  - **Abfrageintervall:** Ein einzelner Messwert reicht nie, es braucht danach einen zweiten. Am besten fragt byd_hvs alle
    30–60 s ab. Bei 10 Minuten (Vorgabe von byd_hvs) geht es auch, sie hält dann aber umso tiefer an, je mehr das Haus braucht: im
    Modell (12,8 kWh) bei 400 W um 1 bis 2 %, bei 1 kW um 1 bis 3 %, bei 2 kW um 2 bis 4 %, bei 3 kW um 3 bis 7 %. Darüber hält sie
    oft, ab etwa 4 kW immer erst an der unteren Grenze.
  - **Braucht** die Modul-Sensoren von byd_hvs mit den Zellspannungen (`sensor.byd_tower_1_module_1` …, Attribut
    `cell_voltages`) und mindestens zwei Module je Turm; heißen sie anders, das Präfix in der Automation eintragen.
  - **Lädt der Akku zwischendurch** (Sonne; `sensor.byd_power` unter −50 W), zählt der Abstand nicht, und danach erst wieder,
    wenn der Ladestand so tief ist wie vor dem Laden oder der Akku wieder am oberen Ziel war. Der Abstand liegt dann anders als
    beim Entladen von oben, und nur dafür passen die 15 mV. Die Automation merkt sich dafür den tiefsten Ladestand, darum gilt
    das auch, wenn Home Assistant beim Laden aus war; nur wenn der Akku dabei bis zum oberen Ziel kam, sieht sie das nicht und
    hält tiefer als nötig. Fehlt der Leistungs-Sensor, zählt nur der Ladestand.
  - **Angehalten wird nur, wenn der angezeigte Ladestand gerade gefallen ist.** Bleibt die Anzeige stehen, hält die Suche nicht an:
    Ein Ziel über dem echten Stand könnte den Akku aus dem Netz laden. Zeigt der Sensor nur ganze Prozent, hält sie darum im
    Modell bis 1 % tiefer an. Lädt der Akku gerade in der Minute, in der die Anzeige fällt, wartet sie auf die nächste Stufe.
  - **War die Automation eine Weile aus** (ab Paket 1.78.0), hält die Suche danach nicht gleich an, sondern erst, wenn die Anzeige das
    nächste Mal fällt; ebenso nach einem Sprung um mehr als 4 %. Nur wenn Home Assistant selbst neu gestartet ist und der Sensor dabei auf
    einem alten Wert stehen bleibt, kann das Ziel noch zu hoch liegen. Dann kann der Wechselrichter kurz aus dem Netz nachladen.
  - **Ein einzelner falscher Messwert:** Liegt er mehr als 3 % unter dem Ziel (bei der Suche: unter der unteren Grenze, etwa 0 %), zählt
    er im Durchgang erst, wenn er sich 15 Minuten lang nicht geändert hat. Springt der falsche Wert hin und her, zählt er auch danach
    nicht. Ein falscher Wert darüber kann die Suche tiefer halten lassen oder ohne Fund beenden,
    nie zu hoch. Stellt das BMS seinen Ladestand wirklich um so viel tiefer, endet die Suche deshalb frühestens nach 15 Minuten. Lädt der
    Wechselrichter dabei aus dem Netz nach, endet sie erst, wenn er die Reserve wieder erreicht hat. Bei „Nur beobachten“ wird nicht gefiltert, dort kann im Logbuch dann „kein Fenster
    gefunden“ stehen.
  - **Läuft die Anzeige dem Akku hinterher,** erkennt die Suche das nicht. Hinkt schon der Wert des BMS nach, rechnet in der Regel
    auch der Wechselrichter damit und lädt nicht nach. Hinkt er nur in Home Assistant nach (etwa ein geglätteter Sensor), liegt
    die Reserve über dem echten Stand: im Modell bei 10 Minuten Verzug und 2 kW um gut 2 %, dann kann er nachladen.
  - **Auch das feste Ziel gilt erst, wenn die Anzeige auf einen neuen Tiefststand fällt** – ob die Zellwerte fehlen oder jemand
    die Suche mitten im Durchgang ausschaltet. Hat der Akku zwischendurch geladen, hält er deshalb tiefer: bis 67 % entladen, von
    der Sonne auf 77 % geladen, dann hält er bei 66 statt 70 %.
  - **Sind die Zellwerte 15 Minuten lang nicht lesbar,** gilt ein festes Ziel: der mittlere der letzten drei gefundenen Werte
    (Helfer `input_text.akku_ausgleich_gelernt`), sonst das „Fenster“. Stehen sie in einem Turm 30 Minuten still, gelten sie als
    nicht lesbar. Aus dem Netz nachgeladen wird dafür nicht: Steht auch der Ladestand, bleibt das Ziel an der unteren Grenze.
    Gemerkte Werte zählen 60 Tage und nur für dasselbe obere Ziel; steht in der Automation der Sensor „BMS letzte Kalibrierung“
    der Begleit-Integration, auch nur bis zur nächsten Kalibrierung.
  - **„Nur beobachten“:** War der Akku am oberen Ziel und entlädt dann von selbst, steht im Logbuch „würde hier anhalten: Ziel
    … %“ oder „hätte bis 65 % kein Fenster gefunden“. Das zeigt vorab, ob die Suche am eigenen Akku etwas findet. Kam der Akku
    von 100 %, kann ein echter Durchgang anders ausfallen. Welcher Satz dort steht, entscheidet nur der Moment an der unteren
    Grenze: Waren die Zellwerte davor nicht lesbar oder war Home Assistant aus, heißt es trotzdem „kein Fenster gefunden“; fehlen
    sie nur in diesem Moment, „hätte nicht suchen können“.
  - **Nicht belegt:** Der Mehrertrag gegenüber einem festen Ziel ist nur gerechnet. 15 mV und 3 Minuten stammen aus den
    Aufzeichnungen einer Anlage. Gesucht wird ein hinkendes Modul; hinkt nur eine einzelne Zelle, findet die Suche nichts.
- **Belegt und nicht belegt:** An einer HVS mit einem hinkenden Modul glich das BMS im Fenster in Ruhe fast die ganze Zeit
  aus. Wie viel das am Rückstand ändert, ist nicht nachgemessen. Die Grenzen (3,21 V, 20–25 mV) sind aus Logs einer
  Firmware abgelesen, nicht vom Hersteller beschrieben. Jede Ladung über die Stufe startet beim BMS einen Ausgleichs-Block
  von etwa 5 Stunden, der einzelne Zellen einseitig treffen kann – darum wiederholt es sich nicht von selbst.

Stand: 224 Abläufe in der Simulation (`dev/akku-steuerung/test_ausgleich.py`), deutsch und englisch. **Lief noch an
keiner echten Anlage.**

**Wochenbericht**

Aus `akku_wochenbericht.yaml` (ab Paket 1.26.0, nicht nur für Fronius): einmal pro Woche (Standard Montag 09:00) eine
Meldung, was bei Akku und Steuerung passiert ist – nur, wenn etwas passiert ist:

- an wie vielen Tagen jede Automatik eingegriffen hat oder auf „Nur beobachten“ eingegriffen hätte, und Warnungen –
  dieselben Logbuch-Einträge, die der Prüfstand der Karte zeigt,
- wie oft das BMS selbst kalibriert hat (Sensor „BMS letzte Kalibrierung“ der Begleit-Integration, optional),
- wie oft der Wechselrichter den leeren Akku nachts aus dem Netz nachgeladen hat und was „Laden aus Netz“ geladen hat;
  mit einem Preis-Sensor auch etwa, was es gekostet hat. Die Mengen sind aus dem Ladestand geschätzt (Prozentpunkte ×
  Nennkapazität, ohne Ladeverluste). Lädt „Laden aus Netz“ tagsüber, zählt auch der Anteil der Sonne mit.

Gezählt wird laufend im Helfer `input_text.akku_wochenbericht_merker` (255 Zeichen), ab dem Anlegen der Automation; der
erste Bericht kann also weniger als eine Woche umfassen. Ohne Änderung erscheint der Bericht als Benachrichtigung in
Home Assistant. Mit „Link in der Meldung“ (z. B. `/lovelace/steuerung`) öffnet `{{ url }}` bzw. der Knopf „Prüfstand
öffnen“ (`{{ knoepfe }}`) die Karte. Stand: 14 Abläufe in der Simulation (`dev/akku-steuerung/test_wochenbericht.py`);
lief noch nicht in Home Assistant.

**Knöpfe in Meldungen**

Aus `akku_knoepfe.yaml` (ab Paket 1.26.0): führt die Knöpfe in Push-Meldungen der Home-Assistant-App aus.

- **„Heute nicht“** in der Vorankündigung des Vollladen-Wächters setzt genau diese Prüfzeit aus (wie „Nächste Ladung
  aussetzen“ in der Karte, aber nur bis eine Minute nach der Prüfzeit).
- **„Jetzt beenden“** in den Meldungen von Laden & Halten schaltet Laden & Halten aus: Ein laufendes Netzladen endet, die
  Reserve geht wie beim Knopf in der Karte zurück.
- **Feste Regeln:** Vom Sperrbildschirm lässt sich nur beenden oder aussetzen, nie etwas starten. Die Knöpfe wirken nur
  für die Personen, die in der Automation eingetragen sind (der Benutzer der App), ohne Eintrag für niemanden. „Jetzt
  beenden“ gilt höchstens 12 Stunden nach der Meldung, „Heute nicht“ nur bis zur angekündigten Prüfzeit.
- **Damit die Knöpfe erscheinen,** in Vollladen-Wächter und Laden & Halten unter „Meldung“ eine Push-Meldung der App
  eintragen (statt oder neben der Benachrichtigung in Home Assistant):
  ```yaml
  - action: notify.mobile_app_mein_handy
    data:
      title: "{{ title }}"
      message: "{{ message }}"
      data:
        actions: "{{ knoepfe }}"
        url: "{{ url }}"            # iOS: öffnet beim Antippen die Karte
        clickAction: "{{ url }}"    # Android
  ```
  `{{ url }}` ist nur gefüllt, wenn in der Automation „Link in der Meldung“ steht (Pfad der Seite mit der Karte, z. B.
  `/lovelace/steuerung`); die Karte öffnet dann gleich den passenden Abschnitt. Ab Paket 1.30.0 darf der Pfad auch auf
  einen Reiter zeigen (z. B. `/lovelace/pv#steuerung`): `?aks=…` steht dann vor dem `#`, wo die Karte es liest. Bisher
  hing es dahinter, und der Link öffnete nur die Seite.

Stand: 17 Prüfungen in der Simulation (`dev/akku-steuerung/test_knoepfe.py`); in der App noch nicht ausprobiert.

## Voraussetzungen

- Fronius **GEN24 Plus** mit BYD Battery-Box HVS/HVM. Den **Verto Plus** unterstützt fronius_modbus ebenfalls, mit diesem
  Paket ist er aber ungeprüft.
- Community-Integration **fronius_modbus** („Fronius Modbus“, [github.com/callifo/fronius_modbus](https://github.com/callifo/fronius_modbus)),
  getestet mit **1.4.2** – eine Vorabversion (Beta) ist nicht nötig. Sie steht im Katalog: Einstellungen → **Marketplace** →
  „Fronius Modbus“ suchen → **Installieren** (HACS: suchen → Herunterladen, danach Home Assistant neu starten), dann
  Einstellungen → Geräte & Dienste → Integration hinzufügen → „Fronius Modbus“. Versionen mit „b“ im Namen (z. B. 1.5.0b1)
  sind Vorabversionen. Nicht die eingebaute Integration „Fronius“: Sie reicht für dieses Paket nicht (ihr fehlen u. a. die Notstromreserve und die Einspeise-Regelung). Unter
  Einstellungen → Geräte & Dienste muss „Fronius Modbus“ stehen; „Fronius“ darf zusätzlich da sein. Am Wechselrichter
  **Modbus TCP** eingeschaltet und die Steuerung über Modbus erlaubt (in der Fronius-Weboberfläche unter Kommunikation → Modbus; Bezeichnungen je nach Firmware-Stand).
  Für „Laden aus Netz“ muss das Laden der Batterie aus dem Netz am Wechselrichter gegebenenfalls erst erlaubt werden.
  - **Noch die alte „Fronius Modbus“ von redpomodoro?** Nicht löschen, sondern [umsteigen](#umstieg-von-redpomodoro).
- Für den Web-Zugang von fronius_modbus: **Firmware des GEN24 ab 1.40.7-1.**
  - **Woran man es merkt:** Mit älterer Firmware (gemeldet mit 1.37.6-1) kommt „Anmeldung für die ausgewählte
    Web-API-Rolle fehlgeschlagen“, obwohl das Passwort in der Weboberfläche des Wechselrichters stimmt. Sehr wahrscheinlicher
    Grund: Die Anmeldung hat sich mit 1.38.6-1 geändert, und fronius_modbus 1.4.2 beherrscht nur die neue Art (im Code gelesen,
    nicht an einem Gerät geprüft). Unter 1.40.7-1 warnt fronius_modbus außerdem vor Ausfällen mit eingeschalteter Solar API.
  - **Abhilfe:** Firmware aktualisieren, das Passwort der gewählten Rolle (Kunde oder Techniker) in der Weboberfläche des
    Wechselrichters neu setzen, Wechselrichter und Home Assistant neu starten, dann in fronius_modbus neu anmelden. Das
    Update allein reichte nicht bei jedem.
  - **1.42.9-1:** Bei einigen fiel damit Modbus aus, bei anderen läuft es ohne Probleme
    ([Meldung bei fronius_modbus](https://github.com/callifo/fronius_modbus/issues/147)).
  - **Ohne Web-Zugang:** Als Rolle „Ohne Web-API (nur Modbus)“ wählen. Dann fehlen unter anderem die „Notstromreserve“, die
    „Eigenverbrauchs-Optimierung“ und die „Ziel-Einspeisung“, also alles, was unten „mit Web-Zugang“ verlangt.
- Community-Integration **byd_hvs** (Ladestand, Leistung, Zellnummern).
- Für Lade-Bremse und Sanftes Netzladen der Sensor `sensor.akku_hochste_zellspannung`, für Kalibrierhilfe und Entlade-Bremse
  `sensor.akku_tiefste_zellspannung` – beide legt die Begleit-Integration ab 0.9.0 selbst an (ohne sie: `helfer/byd_akku_zellen.yaml`,
  siehe [Anleitung Schritt 5](../docs/anleitung.md#5-kennzahl-sensoren)).
- Für die Lade-Grenze „Speicher-Steuermodus“ und „PV-Ladebegrenzung“ von fronius_modbus (dieselben wie bei der Lade-Bremse).
- Für die Entlade-Bremse und Reserve nachführen wie bei Laden & Halten die Zahl „Notstromreserve“ (fronius_modbus mit
  Web-Zugang) und vermutlich ebenso eingerichteter Notstrom: An einer Anlage ohne Notstrom hielt der GEN24 die
  Notstromreserve nicht, der Akku entlud darunter (beobachtet an einer Anlage, nicht belegt).
- Für die Kalibrierhilfe zusätzlich die Modi `discharge_limit` und `auto` sowie die Zahl „Entladebegrenzung“ von
  fronius_modbus.
- Für Laden & Halten: **Notstrom am Wechselrichter eingerichtet** (PV Point oder Full Backup – sonst hilft das Halten
  bei einem Ausfall nichts, und womöglich hält der Wechselrichter die Notstromreserve gar nicht, siehe oben) und fronius_modbus **mit Web-Zugang** (Benutzer/Passwort der Fronius-Weboberfläche in der
  Integration); nur dann gibt es die Zahl „Notstromreserve“ (Web-API `HYB_BACKUP_RESERVED`). Nicht verwechseln mit
  „Modbus Speicherreserve“ und „SoC-Minimum“.
- Für den Zeitplan, die Winter-Schonung und das Ausgleichs-Halten: Akku-Steuerung und Laden & Halten eingerichtet und
  einmal von Hand getestet; für die Winter-Schonung dazu `sensor.akku_tiefste_zellspannung`, fürs Ausgleichs-Halten die
  Kennzahl-Sensoren der Begleit-Integration (tiefste und höchste Zellspannung, Spreizung).
- Für die Knöpfe in Meldungen: die Home-Assistant-App (Companion App) auf dem Handy.
- Für Lastspitzen ein Zähler für den Netzbezug (kWh oder Wh) und die aktuelle Netzleistung, z. B. vom Fronius Smart Meter.
- Für Spitzen kappen und Einspeisen fronius_modbus **mit Web-Zugang** (Auswahl „Eigenverbrauchs-Optimierung“ und Zahl
  „Ziel-Einspeisung“). „Spitzen kappen ohne Web-Zugang“ braucht ihn nicht.
- Home Assistant ab 2024.10; fronius_modbus 1.4.2 selbst braucht 2026.9 oder neuer.

Tipp, unabhängig von den Blueprints: Für die Akku-Energie im Tagesarchiv (Kapazität, „Nutzbare Kapazität“) sind die
Energiezähler des GEN24 genauer als das BMS, das bei kleiner Last zu wenig Strom meldet. In der Begleit-Integration ab
0.5.0 als „Akku geladen/entladen – Energiezähler“ „Speicher-Ladeenergie gesamt“ und „Speicher-Entladeenergie gesamt“
von fronius_modbus eintragen (mit der Integration „SunSpec“ gehen auch `…_mppt_module_2_lifetime_energy` und
`…_mppt_module_3_lifetime_energy`; README, Schritt 7).

### Umstieg von redpomodoro

Hast du noch die alte Integration „Fronius Modbus“ von **redpomodoro** (letzte Fassung 0.1.9)? Dieses Paket braucht die von
callifo. Steig um, statt neu anzufangen, dann bleiben fast alle Entitäten und ihr Verlauf erhalten:

1. **Nicht löschen:** Lass die Integration unter Geräte & Dienste stehen, auch wenn sie nicht mehr lädt oder eine Meldung dich
   zum Löschen auffordert. Sonst können Entitäten und Verlauf verloren gehen.
2. Schalte eigene Automationen aus, die den Akku steuern. Läuft die alte Integration noch, stell außerdem „Storage Control
   Mode“ auf „Auto“, sonst läuft ein Laden oder eine Sperre während des Umstiegs weiter. Lädt sie nicht mehr, stell den
   „Speicher-Steuermodus“ gleich nach dem Umstieg auf „Automatisch“.
3. Mach eine Sicherung und bring Home Assistant auf 2026.9 oder neuer. Die alte Integration lädt danach nicht mehr, das ist
   normal. Installiere **keine** Fassung 0.3.x von „Fronius Modbus“ als Zwischenschritt: Dabei gehen die meisten alten
   Entitäten endgültig verloren.
4. Tausche die Integration aus. Der Weg hängt davon ab, welche Version Home Assistant jetzt hat:
   - **Ab 2026.11, im Marketplace:** Eine Reparatur-Meldung fordert dich auf, die alte zu deinstallieren. Mach das nicht. Lösche
     nur den Ordner `config/custom_components/fronius_modbus` (zum Beispiel mit einem Datei-Editor oder über Samba) und starte
     Home Assistant neu. Installiere dann im Marketplace „Fronius Modbus“ von callifo und starte noch einmal neu. Genauer
     steht es in [callifos Anleitung](https://github.com/callifo/fronius_modbus/wiki/Migration#switch-to-this-repository)
     (auf Englisch).
   - **2026.9 und 2026.10, in HACS:** Entferne zuerst das alte Repository. Verlangt HACS, vorher die Konfiguration der
     Integration zu löschen, wähle „Ignore“ (ignorieren) und bestätige danach das Entfernen. Lade dann „Fronius Modbus“ von
     callifo herunter und starte Home Assistant erst danach neu. Andersherum löscht HACS die neuen Dateien.

   Meldet Home Assistant zwischendurch „Integration fronius_modbus nicht gefunden“, wähle **nicht** „Vorherige Konfigurationen
   entfernen“: Das löscht den alten Eintrag. Füge „Fronius Modbus“ am Ende auch nicht neu hinzu, der alte Eintrag wird
   übernommen.
5. Home Assistant fragt danach nach der Anmeldung: Wähle die Rolle und gib das Passwort der Fronius-Weboberfläche ein (Firmware
   ab 1.40.7-1, siehe oben). Ohne Anmeldung fehlt unter anderem die „Notstromreserve“.
6. Wähle Sensoren mit neuer Entitäts-ID neu. Ihre alten Werte ziehen mit um. Es sind Leistung und Energiezähler der PV-Stränge:
   Aus MPPT1 wird „MPPT-Modul 0“, aus MPPT2 „MPPT-Modul 1“. Oft sind es auch Leistung und Energiezähler fürs Laden und Entladen
   des Akkus: wenn die Systemsprache von Home Assistant Deutsch ist, wenn du das Gerät des Wechselrichters umbenannt hast oder
   wenn du diesen Akku-Sensoren eigene Entitäts-IDs gegeben hast. Sieh hier nach:
   - **Einstellungen → Dashboards → Energie** (öffnet sich das Energie-Dashboard, oben rechts auf den Stift tippen, am Handy ⋮ → „Dashboard bearbeiten“). Mit den
     Zählern dort rechnen auch die Karten dieses Pakets.
   - **Einstellungen → Geräte & Dienste → BYD HVS/HVM Logger → Konfigurieren**, falls dort „Akku geladen – Energiezähler“ und
     „Akku entladen – Energiezähler“ eingetragen sind.
   - **Deine Dashboards, Automationen und Skripte.** Auch Optionen und Zustände heißen dort neu, zum Beispiel beim Steuermodus
     `charge_from_grid` statt „Charge from Grid“. „Storage power“ fällt weg, dafür gibt es Lade- und Entladeleistung einzeln.
     Schalte deine Automationen erst danach wieder ein.

**Schon gelöscht?** Lies [diesen Abschnitt](https://github.com/callifo/fronius_modbus/wiki/Migration#if-you-already-deleted-019) (auf
Englisch), bevor du neu einrichtest. Die alten Entitäten kommen nur beim ersten Einrichten zurück, und nur bis etwa 30 Tage nach
dem Löschen. **Schon über 0.3.x gegangen?** Dann lässt sich der Verlauf noch
[auf die neuen Entitäten kopieren](https://github.com/callifo/fronius_modbus/wiki/Migration#if-you-already-went-through-03x)
(auf Englisch).

Stand Dezember 2026, nach callifos Beschreibung und dem Quelltext. Wir haben den Umstieg nicht selbst ausprobiert.

## Einbau

1. **Helfer:** am einfachsten in der Karte (ab Akku-Steuerung 0.28.0): die Karte aus Schritt 5 aufs Dashboard, dann als
   Admin **„Helfer des Pakets fehlen“ → Ansehen → Anlegen** – ohne Datei und ohne Neustart
   ([Helfer anlegen in der Karte](../docs/anleitung.md#helfer-anlegen-in-der-karte)). Oder mit der Datei (bei **einem**
   Weg bleiben): `fronius-gen24/akku_steuerung_helfer.yaml` nach `/config/packages/` kopieren. In `configuration.yaml`:
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
   Konfiguration prüfen, Home Assistant neu starten. Danach den **Ziel-Ladestand** einmal einstellen (z. B. 100 %): Ein
   neuer Helfer aus der Datei steht auf dem kleinsten Wert 10 %, und „Laden aus Netz“ endete dann gleich wieder (Ziel
   erreicht). „Helfer anlegen“ in der Karte setzt ab Paket 1.43.3 selbst 100 %. Die höchste Zellspannung liefert die
   Begleit-Integration ab 0.9.0; ohne sie zusätzlich `helfer/byd_akku_zellen.yaml` einbauen.
2. **Blueprints:** am einfachsten mit den Links **↗ importieren** in der Tabelle oben (oder unter Einstellungen →
   Automationen & Szenen → Blueprints → „Blueprint importieren“ die GitHub-Adresse der Datei angeben). Wer lieber
   kopiert: die Dateien nach `/config/blueprints/automation/ha-byd-hvs-hvm-logger/` legen. Bei **einem** Weg bleiben,
   sonst gibt es den Blueprint zweimal. Updates: Die Karte zeigt, wenn ein Blueprint älter ist als das Paket, und
   aktualisiert ihn auf Knopfdruck
   ([Blueprints aktualisieren in der Karte](../docs/anleitung.md#blueprints-aktualisieren-in-der-karte)). Von Hand
   geht es weiter über „Blueprint erneut importieren“ bzw. neues Kopieren
   ([Updates](../docs/anleitung.md#updates-karten-kommen-von-selbst-blueprints-und-helfer-nicht)).
3. **Automationen anlegen:** Die beiden Grundlagen – **Akku-Steuerung** und **Laden & Halten** – legt ab
   Akku-Steuerung 0.30.0 die Karte an, samt Blueprint-Datei: Sind die Helfer da, zeigt sie Admins
   **„Einrichtung: Die Automation fehlt für …“ → Ansehen** – Entitäten des Wechselrichters prüfen, Vorschau, Anlegen.
   Die Automation der Akku-Steuerung entsteht ausgeschaltet; „Einschalten …“ ist ein eigener Schritt
   ([Einrichtung in der Karte](../docs/anleitung.md#einrichtung-in-der-karte)). Für alle anderen – oder wer es lieber
   von Hand macht: aus jedem Blueprint eine Automation erstellen. Pflicht sind nur die Entitäten von
   fronius_modbus (Speicher-Steuermodus, PV-Ladebegrenzung, Netz-Ladeleistung, Netz-Entladeleistung); der Rest hat
   Vorgaben, die zu den Helfern passen. Ältere Automationen, die dasselbe schalten, vorher abschalten.
   Die Kalibrierhilfe ist optional; wer sie nicht will, legt aus `fronius_akku_kalibrierhilfe.yaml` keine Automation an
   (ihre drei Helfer stören nicht – oder aus dem Helfer-Paket löschen).
   Laden & Halten ist ebenfalls optional: Automation aus `fronius_akku_laden_halten.yaml`, Pflicht ist dort nur die
   Zahl „Notstromreserve“; dazu den „Speicher-Steuermodus“ (empfohlen, derselbe wie in der Akku-Steuerung); für die
   Ausfall-Erkennung „Backup-Modus“ (Fronius-Integration) und/oder „Netzstatus“
   (fronius_modbus) eintragen. Vor dem ersten echten Einsatz testen (siehe Sicherheit).
   Wer über die Entladesperre halten will (ab Paket 1.33.0, siehe „Wahlweise: Halten über Entladesperre“), braucht dort
   den „Speicher-Steuermodus“ und den Helfer `input_boolean.akku_halten_sperre_eingriff`.
   Die Ladesperre (für „Modul nachrüsten“) ist optional und braucht Laden & Halten: Automation aus
   `fronius_akku_ladesperre.yaml`, Pflicht ist dort nur der „Speicher-Steuermodus“ von fronius_modbus.
   Der Vollladen-Wächter ist optional: Automation aus `fronius_akku_vollladen.yaml`; dort den **Leistungs-Helfer
   eintragen, den die Akku-Steuerung benutzt** (Vorgabe `input_number.akku_ladeleistung`). Zuerst Stufe „Nur erinnern“.
   Die Entlade-Bremse ist optional: Automation aus `fronius_akku_entlade_bremse.yaml`, Pflicht ist dort nur die Zahl
   „Notstromreserve“; als Ladestand denselben wie bei Laden & Halten und für die Ausfall-Erkennung dieselben Sensoren
   eintragen.
   Die Lade-Grenze ist optional: Automation aus `fronius_akku_lade_grenze.yaml`; Pflicht sind „Speicher-Steuermodus“ und
   „PV-Ladebegrenzung“ (dieselben wie bei der Lade-Bremse), für die Ausfall-Erkennung dieselben Sensoren wie bei Laden &
   Halten. Sie steht nach dem Anlegen auf „Aus“. Ab Paket 1.53.0 (Akku-Steuerung 0.41.0) legt sie auch die Karte an
   (Einrichtung, wie oben). Wer die Lade-Bremse nutzt, aktualisiert auch deren Blueprint (ab Paket 1.53.0 gibt sie beim
   Lösen an die Lade-Grenze zurück).
   Sanftes Netzladen ist optional: Automation aus `fronius_akku_netzladen_sanft.yaml`; Pflicht sind dort
   „Speicher-Steuermodus“ und „Netz-Ladeleistung“ von fronius_modbus (dieselben wie bei der Akku-Steuerung), dazu den
   **Leistungs-Helfer der Akku-Steuerung** eintragen (Vorgabe `input_number.akku_ladeleistung`).
   Reserve nachführen ist optional: Automation aus `akku_reserve_nachfuehren.yaml`, Pflicht ist dort nur die Zahl
   „Notstromreserve“; als Ladestand den des Wechselrichters (fronius_modbus „Ladezustand“). Wer ihn auch bei Laden & Halten einträgt, stellt
   Akku-Steuerung und Ausgleichs-Halten mit um. Den Startwert danach in der Karte einstellen (der Helfer steht nach dem Anlegen auf 5 %).
   Der Zeitplan ist optional und braucht Laden & Halten: Automation aus `fronius_akku_zeitplan.yaml`, Pflicht ist dort nur
   die Zahl „Notstromreserve“ (dieselbe wie bei Laden & Halten). Die Zeiten danach in der Karte einstellen.
   Lastspitzen ist optional: Automation aus `fronius_akku_lastspitzen.yaml`; Pflicht sind der Zähler für den Netzbezug, die
   Netzleistung, „Speicher-Steuermodus“ und „Netz-Ladeleistung“, dazu den **Leistungs-Helfer der Akku-Steuerung** eintragen.
   Spitzen kappen und Einspeisen sind optional: eine gemeinsame Automation aus `fronius_akku_netzziel.yaml`; Pflicht sind
   „Eigenverbrauchs-Optimierung“, „Ziel-Einspeisung“ und „Speicher-Steuermodus“. Alles Weitere stellst du in der Karte ein.
   Ohne Web-Zugang gibt es dafür eine experimentelle Automation aus `fronius_akku_spitzen_modbus.yaml`; Pflicht sind Netzleistung,
   „Speicher-Steuermodus“ und „Entladebegrenzung“. Vorher den Abschnitt „Spitzen kappen ohne Web-Zugang“ lesen.
   Die Winter-Schonung ist optional und braucht Laden & Halten: Automation aus `fronius_akku_winter_schonung.yaml`,
   Pflicht ist dort nur die Zahl „Notstromreserve“ (dieselbe wie bei Laden & Halten); für die Ausfall-Erkennung
   dieselben Sensoren eintragen. Sie steht nach dem Anlegen auf „Aus“.
   Das Ausgleichs-Halten ist optional und braucht Laden & Halten: Automation aus `fronius_akku_ausgleich.yaml`, Pflicht
   ist dort nur die Zahl „Notstromreserve“ (dieselbe wie bei Laden & Halten); als Ladestand denselben Sensor wie bei Laden & Halten
   und Akku-Steuerung und für die Ausfall-Erkennung dieselben Sensoren eintragen. Es steht nach dem Anlegen auf „Aus“.
   Wochenbericht (`akku_wochenbericht.yaml`) und Knöpfe in Meldungen (`akku_knoepfe.yaml`) sind optional. Beim
   Wochenbericht die Meldung und, falls vorhanden, einen Preis-Sensor eintragen; bei den Knöpfen die Personen, die sie
   benutzen dürfen.
4. **Lade-Bremse, Lade-Grenze, Sanftes Netzladen, Kalibrierhilfe, Entlade-Bremse, Reserve nachführen, Zeitplan, Lastspitzen und Einspeisen
   zuerst auf „Nur beobachten“** stellen (siehe Sicherheit).
   Die Winter-Schonung erst nach „Nur beobachten“ und einer Antwort des Herstellers auf „Aktiv“ stellen, das
   Ausgleichs-Halten erst nach einigen Tagen „Nur beobachten“.
   **Feineinstellungen** (ab Paket 1.23.0, optional): Mit den Text-Helfern „Akku … Werte“ aus dem Helfer-Paket
   (`input_text.akku_halten_werte`, `…_vollladen_werte`, `…_reserve_werte`, `…_netzladen_sanft_werte`, `…_entlade_bremse_werte`, `…_kalibrierhilfe_werte`, ab 1.26.0 `…_winter_schonung_werte`, ab 1.76.0 `…_ausgleich_werte`) lassen sich Werte, die sonst nur in der Automation
   stehen, in der Karte ändern. Wer die Helfer in der Oberfläche anlegt: Typ Text, Höchstlänge 120, Entitäts-IDs wie
   oben – oder den eigenen Helfer in der Automation unter „Feineinstellungen (Text, optional)“ auswählen.
5. **Karte** (Ressource `akku-steuerung-card.js` muss eingebunden sein). Über Dashboard → Karte hinzufügen →
   „Akku-Steuerung“ trägt die Karte ab 0.18.1 die Helfer dieses Pakets selbst ein (die Lade-Bremse, wenn ihr Helfer
   existiert – ab 0.28.0 auch, wenn es noch gar keine Helfer gibt). Bis 0.18.0 stand dort nur `mode_entity`, dann
   fehlten Regler, Ladestand und Lade-Bremse. Fehlen die Helfer aus Schritt 1, zeigt die Karte ab 0.25.0 oben einen
   gelben Kasten mit den fehlenden Helfern und einem Link auf diesen Abschnitt; ab 0.28.0 bietet sie Admins gleich
   darunter an, sie anzulegen. Ab 1.43.0 (Home Assistant ab 2024.11) zeigt „Karte bearbeiten“ ein Formular: Ansicht,
   Sprache, Nennkapazität, wer bedienen darf und welche Teile erscheinen. Eigene Helfer eines Teils bleiben dabei
   erhalten; alles andere bleibt YAML (im Fenster **Code-Editor anzeigen**). Von Hand:
   ```yaml
   type: custom:akku-steuerung-card
   mode_entity: input_select.akku_modus
   power_entity: input_number.akku_ladeleistung
   target_entity: input_number.akku_ziel_ladestand
   duration_entity: input_number.akku_hochstdauer
   end_entity: input_datetime.akku_steuerung_ende
   soc_entity: sensor.byd_state_of_charge
   capacity_kwh: 12.8          # Nennkapazität für C-Angabe und Fahrplan; ohne die Zeile aus byd_hvs (Typ × Module × Türme; ohne Sensor „Type“ aus der Zellzahl je Modul)
   # max_power_w: 10240        # nur bei Bedarf: Bezugsleistung des Akkus in W (sonst aus fronius_modbus, ohne die 12800)
   brake: true                 # Teil „Lade-Bremse“ mit den Helfern aus diesem Paket (Sanftes Netzladen, Kalibrierhilfe
                               # und Entlade-Bremse erscheinen, sobald ihr Helfer existiert; brake: { grid: false },
                               # { calibration: false } bzw. { discharge: false } blendet sie aus)
   # Reserve nachführen erscheint, sobald sein Helfer existiert (reserve_follow: false blendet es aus,
   # reserve_follow: { reserve: number.… } setzt die Reserve-Entität, sonst wird die Notstromreserve gesucht)
   # Zeitplan, Lastspitzen und Einspeisen erscheinen ebenso (schedule: false, peaks: false bzw. feed_in: false blendet sie aus)
   # self_consumption: true    # Teil „Eigenverbrauch“ (ab 0.16.0, mit compact Standard); false = aus
   modes: [Automatik, Laden aus Netz]   # „Entladen“ ausblenden, falls der Wechselrichter es nicht annimmt
   compact: true               # kurz: Kopf + je Automatik ein Chip; ein Chip öffnet das Fenster „Automatiken“ (ab 0.14.0)
   # review: { days: 10 }      # Prüfstand oben im Fenster (ab 0.15.0, mit compact Standard); review: false = aus
   # layout: page              # eigene Seite „Steuerung“ mit allen Funktionen (ab 0.18.0, statt compact)
   # timeline: false           # Fahrplan oben auf der Seite „Steuerung“ ausblenden (ab 0.22.0)
   # reset_all: false          # Knopf „Alles zurücksetzen“ unten auf der Seite „Steuerung“ ausblenden (ab 0.38.0)
   # manual_entity: false      # Handbetrieb ausblenden (ab 0.44.0; Standard input_datetime.akku_handbetrieb_bis)
   # capacity_test_entity: false  # „Kapazität messen“ ausblenden (ab 0.49.0; Standard input_text.akku_kapazitaet_test)
   # Winter-Schonung erscheint, sobald ihr Helfer existiert (ab 0.24.0; winter: false blendet sie aus)
   # Ausgleichs-Halten ebenso (ab 0.35.0; balance: false blendet es aus)
   # Lade-Grenze ebenso (ab 0.41.0; charge_cap: false blendet sie aus)
   # soc_decimals: 0           # Nachkommastellen des Ladestands oben (0–2); ohne Angabe ab 0.56.0 eine, wenn es Zehntel gibt
                               # (eigener soc_entity oder Turm-Sensor von byd_hvs bei einem Turm), sonst ganze Prozent
   reset_script: script.akku_raten_zuruecksetzen   # nur wenn selbst angelegt, siehe „Raten zurücksetzen“
   ```
   - `admin_only` (Standard `true`) blendet die Bedienung nur in der Karte für Nicht-Admins aus. Die eigentliche
     Sperre im Hintergrund ist die Liste der Benutzer-IDs im Steuerungs-Blueprint.
   - `blueprints: false` schaltet die Zeile „Blueprints älter als das Paket“ und das Fenster „Blueprints
     aktualisieren“ ab (sonst für Admins, siehe
     [Blueprints aktualisieren in der Karte](../docs/anleitung.md#blueprints-aktualisieren-in-der-karte)).
   - `helpers: false` schaltet die Zeile „Helfer des Pakets fehlen“ und das Fenster „Helfer anlegen“ ab (sonst für
     Admins, siehe [Helfer anlegen in der Karte](../docs/anleitung.md#helfer-anlegen-in-der-karte)).
   - `setup: false` schaltet die Zeile „Einrichtung: Die Automation fehlt für …“ und das Fenster „Einrichtung“ ab
     (sonst für Admins, ab 0.30.0, siehe
     [Einrichtung in der Karte](../docs/anleitung.md#einrichtung-in-der-karte); mit 2.0 ab 0.41.1 ohnehin aus).
   - Der Knopf „Zurücksetzen“ der Karte ruft `script.reset_charging` auf, wenn `reset_script` fehlt –
     dieses Skript gibt es nur, wenn man es selbst anlegt.
   - **Alles zurücksetzen** (ab 0.38.0, nur auf der Seite „Steuerung“, für Admins): beendet, was läuft, stellt jede Funktion
     auf „Aktiv“ auf „Aus“ (außer Lade-Bremse, Lade-Grenze und Entlade-Bremse) und den Wechselrichter zurück auf Automatik. Jede Funktion
     räumt selbst auf; hängt der Wechselrichter nach 5 Minuten noch, stellt die Karte Steuermodus und Optimierung auf
     „auto“ und ruft das Rücksetz-Skript (`reset_script`, sonst `script.reset_charging`, nur wenn es das gibt) – nie,
     solange eine Bremse eingreift, die Lade-Grenze begrenzt oder Notstrom ist. Mit der Integration „BYD HVS/HVM Manager“ (2.0) ab
     0.38.2 ausgeblendet; ab Paket 1.67.0 wieder da, sobald 2.0 selbst zurücksetzen kann. Mehr in der [Anleitung](../docs/anleitung.md#eigene-seite-steuerung).
   - **Handbetrieb** (ab 0.44.0, Seite „Steuerung“, für Admins): „1 h“ / „4 h“ / „Beenden“ setzen den Helfer
     `manual_entity` (Standard `input_datetime.akku_handbetrieb_bis`); so lange stellt die Automation Akku-Steuerung
     (Blueprint ab Paket 1.56.0) den Wechselrichter nicht zurück. Der Kasten nennt, was weiter eingreift; „Alles
     zurücksetzen“ beendet ihn. Ohne den Helfer ausgeblendet; mit 2.0 erscheint er ab Paket 1.57.0, sobald 2.0 seinen Helfer
     meldet.
   - **Kapazität messen** (ab 0.49.0, Paket 1.63.0, Seite „Steuerung“, für Admins): stellt für einen Test voll → leer →
     voll die störenden Stufen von „Aktiv“ auf „Beobachten“ (Vollladen auf „Erinnern“), merkt sie sich im Helfer
     `capacity_test_entity` (Standard `input_text.akku_kapazitaet_test`, „Helfer anlegen“) und stellt sie danach
     zurück. Schreibt nichts an Akku oder Wechselrichter. Mehr in der
     [Anleitung](../docs/anleitung.md#kapazität-messen-test-von-hand).
   - Optional für die Zeile „Wechselrichter: …“: `storctl_entity`, `outwrte_entity`, `inwrte_entity`
     (Sensoren für StorCtl_Mod, OutWRte, InWRte) und `charge_entity` / `discharge_entity` (Lade- und Entladeleistung
     des Speichers). Fehlen die beiden, nimmt die Karte ab 0.30.2 die Sensoren „Speicher Ladeleistung“ und „Speicher
     Entladeleistung“ von fronius_modbus, wenn es je genau einen gibt; sonst steht im Kopf kein Lade-Text (vorher
     stand dort immer „ruht“).
   - `max_power_w`: Bezugsleistung des Akkus in W (WChaMax). Mit ihr rechnet die Karte die Raten OutWRte/InWRte
     (Prozent) in kW um, z. B. „lädt zwangsweise mit bis zu 5,12 kW“. Ab 0.52.0 (Paket 1.68.0) nimmt sie ohne die Zeile
     den Höchstwert der Zahlen von fronius_modbus (PV-Ladebegrenzung, Entladebegrenzung, Netz-Lade-/Entladeleistung),
     ohne fronius_modbus 12800; bis 0.51.0 galt immer 12800. Die Zeile braucht es nur, wenn die Karte falsch rechnet.
     `max_power_w: 12800` gilt wie ohne Zeile (so stand sie bis Paket 1.67.0 als „Standard“ im Beispiel oben).
   - **Laden & Halten** erscheint, sobald der Helfer `input_boolean.akku_laden_halten` existiert: Knopf „Starten …“,
     Feld „Halten bis“ mit Schnellwahl +6/+12/+24 h, Status („lädt auf 90 % · hält danach bis …“, „hält 90 % bis …“).
     Die Notstromreserve wird gesucht (`number.…notstromreserve`); andere Entitäten mit
     `hold: { reserve, backup, switch, until, before, values, block, block_marker, discharge_marker, discharge_block }`,
     `hold: false` blendet den Teil aus.
     Läuft die Ladesperre („Modul nachrüsten“), steht im Status „Laden gesperrt (Modul nachrüsten)“. Hält Laden & Halten
     über die Entladesperre (ab 0.29.0), steht dort „hält bei … % bis … · Entladen gesperrt, Laden bleibt frei“;
     `discharge_block: true` nur setzen, wenn die Methode in der Automation statt in den Feineinstellungen eingeschaltet ist.
   - **Vollladen** erscheint, sobald `input_select.akku_vollladen` existiert; `full: false` blendet den Teil aus,
     `full: { mode, last, days, active }` setzt andere Helfer. Ab 0.23.0 mit „Nächste Ladung aussetzen“ (bis Paket 1.37.0 „Diese Nacht aussetzen“), sobald
     `input_datetime.akku_vollladen_aussetzen` existiert (`full: { skip }` setzt einen anderen Helfer).
   - **Winter-Schonung** (ab 0.24.0) erscheint unter „Zellschutz“, sobald `input_select.akku_winter_schonung` existiert;
     `winter: false` blendet sie aus, `winter: { mode, memo, values, cell_min }` setzt andere Entitäten.
   - **Ausgleichs-Halten** (ab 0.35.0) erscheint unter „Zellschutz“, sobald `input_select.akku_ausgleich` existiert;
     `balance: false` blendet es aus, `balance: { mode, memo }` setzt andere Entitäten. Fehlt die Automation „Laden &
     Halten“, steht dort „Keine Automation – schaltet nichts“.
   - **Lade-Grenze** (ab 0.41.0) erscheint unter „Zellschutz“, sobald `input_select.akku_lade_grenze` existiert: Regler
     „Höchstens“, Schalter „Immer begrenzen“ und Regler „Ab Ladestand“; `charge_cap: false` blendet sie aus,
     `charge_cap: { mode, values, memo }` setzt andere Helfer. Begrenzt sie gerade, steht im Kopf „Das Laden ist
     begrenzt“ und in der Kachel „Steuermodus“ „Laden höchstens …“ – nicht „von außen gesteuert“.
   - **Zeitplan** (ab 0.16.0) erscheint, sobald `input_select.akku_zeitplan` existiert; `schedule: false` blendet den Teil
     aus, `schedule: { mode, plan, memo }` setzt andere Helfer.
   - **Eigenverbrauch** (ab 0.16.0) erscheint mit `compact: true`, wenn fronius_modbus die Auswahl „Eigenverbrauchs-Optimierung“
     hat; `self_consumption: true` zeigt ihn auch ohne `compact`, `false` blendet ihn aus, `self_consumption: { mode, target }`
     setzt andere Entitäten. Siehe [Eigenverbrauch](#eigenverbrauch-eigener-zielwert-am-einspeisezähler).
   - **Lastspitzen** und **Einspeisen** (ab 0.17.0) erscheinen, sobald `input_select.akku_lastspitzen` bzw.
     `input_select.akku_einspeisen` existiert; `peaks: false` und `feed_in: false` blenden sie aus,
     `peaks: { mode, values, months, memo }` und `feed_in: { mode, values, memo }` setzen andere Helfer.
   - **Feineinstellungen** (ab 0.19.0, nur für Admins): aufklappbar am Ende von Laden & Halten, Vollladen, Reserve
     nachführen, Sanftes Netzladen, Entlade-Bremse, Kalibrierhilfe, Einspeisen, Winter-Schonung und Ausgleichs-Halten – Werte, die sonst nur in der
     Automation stehen (Prüfzeit, Leistungen, Spannungen, Tage …). Die Karte findet die Automation über ihren Stufen-Helfer, liest
     deren Eingaben und schreibt nur geänderte Werte in den JSON-Helfer der Automation; ohne Eintrag gilt die Eingabe.
     Braucht die Blueprints ab Paket 1.23.0 und die Text-Helfer (siehe Einbau, Schritt 4); sonst steht dort ein Hinweis.
     Ab 0.26.0 gibt es bei Laden & Halten zusätzlich „Höchste Notstromreserve“; die Zeile erscheint nur mit dem Blueprint
     ab Paket 1.30.0. Ab 0.29.0 kommt „Halten über Entladesperre (Modbus)“ dazu (Blueprint ab Paket 1.33.0).
     Das Fenster des Ausgleichs-Haltens gibt es dort ab 0.60.0 (Blueprint ab Paket 1.76.0), „Ziel selbst suchen
     (experimentell)“ ab 0.61.0 (Blueprint ab Paket 1.77.0).
   - **Kompaktansicht** (`compact: true`, ab 0.14.0): oben Ladestand, Status und Modus-Knöpfe, darunter je Automatik
     (Laden & Halten, Zeitplan, Vollladen, Reserve nachführen, Lade-Bremse, Sanftes Netzladen, Kalibrierhilfe, Entlade-Bremse, Lastspitzen, Einspeisen) ein
     Chip mit der Stufe – hervorgehoben, solange sie eingreift. Ein Chip öffnet das Fenster „Automatiken“ mit allen Teilen
     an dieser Stelle. Die Regler für Leistung, Ziel und Höchstdauer erscheinen erst nach „Laden aus Netz“. Am Handy
     füllt das Fenster den Bildschirm; das ✕ bleibt beim Scrollen oben und unter der Statusleiste (ab 0.14.1).
   - **In der neuen Ansicht** (ab Paket 1.17.0): dieselben Einstellungen unter `control:` der `akku-neo-card`, dann steht
     die Steuerung unter den Zellen – siehe [PV-Karten](../docs/pv-karten.md#alles-in-einer-ansicht-neu--klassisch).
   - **Prüfstand** (ab 0.21.0, vorher „Rückblick“; mit `compact: true` und `layout: page` Standard, sonst
     `review: true`): oben im Fenster „Automatiken“ bzw. auf der Seite „Steuerung“ je Automatik aus dem Logbuch eine
     Leiste der letzten 7 Tage (eingegriffen, hätte eingegriffen, Warnung, aus) und ein Urteil: „aus“, „prüfen“ (es gab
     Warnungen), „greift ein“, „bereit“ (aktiv, hat noch nicht eingegriffen), „schaltet nicht“ (steht auf „Aktiv“, aber
     niemand führt es aus) und „teilweise“ (nur eine Aufgabe von Lastspitzen läuft; beide ab 1.79.0), „entscheiden“ (hätte
     eingegriffen, beobachtet seit mindestens 3 Tagen), „sammelt noch“ oder „wartet“. Oben eine Zusammenfassung. Ein Tipp öffnet die Funktion mit einer
     Kurve: Ladestand und Notstromreserve der letzten 7 Tage mit Punkten für jeden Eingriff, bei Reserve nachführen auch
     die Reserve, die es auf „Aktiv“ gesetzt hätte. Gezählt werden Tage, nicht Meldungen (die Kalibrierhilfe meldet beim
     Beobachten stündlich); beim Vollladen zählen auch Tage, an denen sein Eingriffs-Merker an war.
     `review: { days: 14 }` nur, wenn der Recorder das Logbuch so lange aufhebt (Standard 10 Tage).
     Ab Paket 1.64.0 lässt sich eine erledigte Warnung je Automatik **quittieren**: Sie wird grau und zählt nicht mehr
     fürs Urteil und den Chip; eine neue Warnung ist wieder rot. Gemerkt in den HA-Benutzerdaten (je Benutzer, alle Geräte).
   - **Stellschrauben** (ab 0.21.0, Seite „Steuerung“): oben Steuermodus, Notstromreserve, Netz-Ladeleistung und Ziel
     am Zähler als Kacheln, jeweils mit der Funktion, die sie gerade hält; gelb, wenn sie von außen umgestellt wurden.
   - **Fahrplan** (ab 0.22.0, Seite „Steuerung“): Kurve von 12 Stunden zurück bis 24 Stunden voraus – Ladestand,
     Prognose aus Verbrauchsprofil und Solarprognose, Reserve, Sonne und die Eingriffe aus dem Prüfstand; darunter
     „Demnächst“ (Ende von Halten oder Laden, Zeitplan, fälliges Vollladen, wann die Reserve erreicht wird). Mit „Laden &
     Halten planen“ zieht man einen Punkt auf Ziel und „Halten bis“ (auch mit Pfeiltasten); die Karte zeigt Dauer, Menge
     aus dem Netz und, mit Strompreis in den Energie-Einstellungen, die Kosten. „Plan starten“ trägt die Werte ein und
     öffnet die Rückfrage von Laden & Halten – gestartet wird erst dort. Planen geht nur, wenn nichts lädt oder hält.
     `timeline: false` blendet den Fahrplan aus.
   - **Sprung aus Meldungen:** Steht in der Adresse der Seite `?aks=<Funktion>` (z. B. `?aks=full`, `?aks=hold`,
     `?aks=rev`; vor einem `#reiter`), öffnet die Karte gleich diese Funktion bzw. den Prüfstand – so nutzen es die
     Links der Meldungen.
   - **Seite „Steuerung“** (`layout: page`, ab 0.18.0, Paket 1.22.0): alle Funktionen nach Laden, Reserve, Zellschutz
     und Netz, je mit Zustand und Schalter; ein Tipp auf den Namen zeigt die Einstellungen, was die Funktion braucht und
     wofür sie Platz macht. Bequemer als eigener Reiter neben „Akku“ in der neuen Ansicht
     ([Anleitung](../docs/anleitung.md#eigene-seite-steuerung)).
   - Hinter dieser Zeile steht beim Laden die geschätzte Uhrzeit wie im Energiefluss („voll ~18:40“, bei „Laden aus
     Netz“ bis zum Ziel „80 % ~18:10“), beim Entladen „reicht bis ~06:30“ bis zur Reserve (`reserve: 5` oder
     `reserve_entity`). `eta: false` blendet sie aus.
   - **„Reicht bis“ ab Karte 0.13.1 genauer:** statt mit der jetzigen Leistung rechnet die Karte Stunde für Stunde mit
     dem Verbrauch je Uhrzeit (Median der letzten 14 Tage, wie die Sonnen-Vorschau) und der Solarprognose der
     Energie-Einstellungen; wie viel kWh ein Prozent ist, lernt sie aus den letzten Nächten. Deckt die PV am Morgen den
     Verbrauch, bevor die Reserve erreicht ist: „reicht bis zur Sonne (~08:40, noch 12 %)“. Mit echten Nächten
     nachgerechnet, allerdings mit der gemessenen PV statt der Prognose: „bis zur Sonne“ fast immer richtig, die
     Uhrzeit bis zur Reserve im Mittel ~1 h zu früh; mit der echten Prognose wird es ungenauer. Springt der Ladestand
     unten (schwache Zelle) oder lädt etwas aus dem Netz, stimmt sie nicht. `night: { forecast_factor:
     0.8 }` skaliert die Prognose (wenn sie im Winter zu hoch liegt), `night: false` rechnet wie bisher. Ohne
     Solarprognose in den Energie-Einstellungen bleibt es bei der alten Rechnung.

## Beispiel: Laden & Halten nach Uhrzeit

**Einfacher geht es mit dem Blueprint „Zeitplan“** (ab Paket 1.20.0, siehe oben): mehrere Zeiten, Wochentage und „Nur halten“
direkt in der Karte. Dieses Beispiel ist für alle, die lieber eine einzelne Automation haben. Nicht beides gleichzeitig benutzen.

Bei einem Tarif mit festen günstigen Stunden kann eine Automation Laden & Halten jede Nacht selbst starten: Sie lädt ab
23:02 Uhr aus dem Netz bis 60 %, hält den Stand bis 05:00 Uhr und stellt danach das bisherige Ziel zurück. Das lohnt
sich nur, wenn der Strom beim Laden deutlich billiger ist als beim Verbrauchen (Faustwert: mindestens 15 % – so viel geht
beim Laden und Entladen ungefähr verloren).

Voraussetzung: Akku-Steuerung und Laden & Halten sind eingerichtet und einmal von Hand getestet (Sicherheit, Punkt
„Laden & Halten“). Dann unter Einstellungen → Automationen & Szenen eine neue, leere Automation anlegen, über ⋮
„In YAML bearbeiten“ wählen, den Text einfügen und `at`, `ziel` und `bis` anpassen:

```yaml
alias: "Akku: Laden & Halten nach Uhrzeit"
mode: queued
variables:
  ziel: 60          # bis zu diesem Ladestand aus dem Netz laden (in %)
  bis: "05:00"      # so lange halten
triggers:
  - trigger: time
    at: "23:02:00"  # Start; ein paar Minuten nach der vollen Stunde
    id: start
  - trigger: state
    entity_id: input_boolean.akku_laden_halten
    from: "on"
    to: "off"
    id: ende
actions:
  - choose:
      # Start: nur aus „Automatik“, nur wenn nicht schon gehalten wird und kein Vollladen fällig ist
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
              {% set voll = 0 if voll[-8:] == '00:00:00' else as_timestamp(voll, 0) %}  {# 00:00:00 = noch nicht bekannt #}
              {% set m = states('input_text.akku_vollladen_merker') %}
              {% set v = (m | from_json).t | default(0) | float(0) if m.startswith('{') else 0 %}
              {% set fehl = v > 0 and voll < v - 60 %}  {# letzter Versuch des Wächters wurde nicht voll #}
              {% set voll = v if v > 0 and voll >= v - 60 and voll <= v + 46800 else voll %}  {# wie der Wächter: nach eigener Ladung ab deren Start #}
              {% set tage = states('input_number.akku_vollladen_tage') | float(14) %}
              {% set t = today_at('01:00') %}  {# Prüfzeit des Vollladen-Wächters #}
              {% set pruefung = as_timestamp(t if t > now() else t + timedelta(days=1)) %}
              {{ not (is_state('input_select.akku_vollladen', 'Aktiv') and voll > 0
                      and pruefung - voll >= tage * 86400 - 1800
                      and not (fehl and pruefung - v < 3 * 86400)) }}  {# nach einem Fehlversuch erst nach „Neuer Versuch“ (3 Tage) #}
        sequence:
          - action: input_number.set_value    # bisheriges Ziel merken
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
      # Ende (Uhrzeit, von Hand oder Stromausfall): Ziel wie vorher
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

- **Sie startet nicht,** wenn der Akku-Modus nicht „Automatik“ ist, Laden & Halten schon läuft oder der
  Vollladen-Wächter auf „Aktiv“ steht und bei seiner nächsten Prüfung ein Vollladen fällig ist (sonst käme er nicht zum
  Zug). Hat er eine andere Prüfzeit als 01:00 (auch mit „Tagsüber“: die Uhrzeit, die die Karte zeigt), sie auch hier in
  der Vorlage ändern.
- **Leistung und Höchstdauer** kommen aus der Akku-Steuerung. Die Höchstdauer muss für das Ziel reichen, sonst wird nur
  der bis dahin erreichte Stand gehalten.
- **Nur an bestimmten Tagen:** im Teil „Start“ unter `conditions` noch `- condition: time` mit
  `weekday: [mon, tue, wed, thu, fri]` ergänzen.
- **Abschalten:** die Automation ausschalten – aber nicht, während gerade gehalten wird, sonst kann das geänderte Ziel
  stehen bleiben.
- **Fällt Home Assistant beim Laden aus,** lädt der Wechselrichter weiter, im schlimmsten Fall bis 100 %, und der Akku
  versorgt das Haus erst wieder, wenn Home Assistant zurück ist. Mit der Rückfall-Option der Fronius-Integration endet das
  Laden nach rund einer Stunde (siehe [Wenn Home Assistant ausfällt](#wenn-home-assistant-ausfällt)).
- Keinen Zeitplan im Wechselrichter (Zeitabhängige Batteriesteuerung) gleichzeitig benutzen; er stört laut Wiki von
  fronius_modbus die Steuerung über Modbus.
- Wer jede Nacht hält, macht den Akku selten leer; das BMS gleicht seinen Ladestand dann unten kaum ab.
- Die Lade- oder Entladeleistung zu bestimmten Zeiten nur begrenzen kann dieses Beispiel nicht.

Stand: Ablauf mit dem Blueprint simuliert und von Home Assistant auf Gültigkeit geprüft, aber noch nicht an einer echten
Anlage gelaufen. Die erste Nacht bitte kontrollieren.

## Eigenverbrauch: eigener Zielwert am Einspeisezähler

Normalerweise regelt der GEN24 so, dass am Einspeisezähler 0 W stehen. Hat die Anlage einen zweiten Speicher, der ebenfalls auf
0 W regelt, arbeiten beide manchmal gegeneinander. Dann hilft es, einem von beiden ein paar Watt Einspeisung als Ziel zu geben.
Dafür gibt es ab Karte 0.16.0 den Teil „Eigenverbrauch“ – ohne Blueprint und ohne Helfer:

- **Automatisch:** Der Wechselrichter regelt selbst auf 0 W.
- **Eigener Zielwert:** 0 bis 200 W Einspeisung wählen → „Umstellen“. Nachts kommen diese Watt aus dem Akku; 20 W sind
  höchstens 0,5 kWh am Tag. Ohne zweiten Speicher bringt das meist nichts.
- Netzbezug als Ziel (negativer Wert) bietet dieser Teil nicht an: Der Akku könnte damit ohne Ende aus dem Netz laden. Steht im
  Wechselrichter schon so ein Wert, warnt die Karte. Nur „Spitzen kappen“ setzt ihn, und das überwacht die Automation.
- Der Wert bleibt im Wechselrichter stehen, auch wenn Home Assistant nicht läuft. Zurück geht es mit „Automatisch“.

Voraussetzung: fronius_modbus **mit Web-Zugang** und der Auswahl „Eigenverbrauchs-Optimierung“. Beim Umstellen gilt zuerst der
Wert, der im Wechselrichter gespeichert ist; die Karte stellt den gewählten gleich danach ein.
Nicht umstellen, während aus dem Netz geladen wird oder Laden & Halten gerade startet oder endet: Das Schreiben über den Web-Zugang
hat im Test mit der Notstromreserve Modbus bis zu 70 Sekunden gestört. Beim Eigenverbrauch fiel im Test nichts auf; während einer
Ladung ist es nicht getestet.

Stand: an einem GEN24 10.0 getestet (04.12.2026, 15 Minuten mit 20 W, Akku entlud mit rund 540 W): vorher im Mittel 4 W Netzbezug,
währenddessen 16 W Einspeisung, danach wieder 4 W Bezug. Mit einem zweiten Speicher ist es nicht getestet.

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

## Wenn Home Assistant ausfällt

Netzladen, Ladesperre, Lade-Bremse, Kalibrierhilfe und die Entladesperre von Laden & Halten setzen Grenzen über Modbus. Fällt Home Assistant aus, bleiben sie im
Wechselrichter stehen. Die **Fronius-Integration von Home Assistant** (nicht fronius_modbus) kann das seit Version 2026.11
abfangen: Einstellungen → Geräte & Dienste → Fronius → ⋮ → Neu konfigurieren → „Die Leistungs- und Akku-Begrenzungen
zurücksetzen, falls Home Assistant stoppt“. Standard ist aus.

- Der Wechselrichter lässt die Grenzen dann eine Stunde nach der letzten Übermittlung fallen. Solange Home Assistant läuft,
  sendet die Integration sie alle 15 Minuten neu.
- Getestet an einem GEN24 10.0 (Firmware 1.42.9-1): Netzladen mit 1.000 W endete rund 60 Minuten nach der letzten
  Übermittlung. Ladesperre, Entladesperre, Lade-Bremse und Kalibrierhilfe hängen am selben Register, gemessen ist es dort nicht.
- Voraussetzung: Die Fronius-Integration ist für denselben Wechselrichter eingerichtet, und die Steuerung über Modbus ist am
  Wechselrichter erlaubt.
- Der Schutz kann erst bis zu 20 Minuten nach Ladebeginn scharf sein.
- Nicht betroffen ist die Notstromreserve. Laden & Halten und die Entlade-Bremse halten den Akku also weiter (Laden & Halten
  nur, wenn es über die Notstromreserve hält und nicht über die Entladesperre). Auch der Zielwert von Spitzen kappen und
  Einspeisen bleibt stehen.
- Er greift nur, wenn Home Assistant oder die Fronius-Integration ausfällt. Hängt nur fronius_modbus oder die Automation, hält
  die Integration die Grenze weiter aufrecht.
- Die Fronius-Integration **nicht deaktivieren**, solange diese Option an ist. Die Stunde bleibt dann im Wechselrichter
  stehen, aber niemand erneuert sie mehr: Der Steuermodus springt 60 Minuten nach dem Schreiben auf „auto“ zurück, auch
  mitten im „Laden aus Netz“ (beobachtet im Dezember 2026 an einem GEN24 mit deaktivierter Fronius-Integration). Die
  Akku-Steuerung stellt ihn bei ihrer Prüfung alle 5 Minuten wieder her, Laden & Halten seine Entladesperre ebenso.
- Läuft Home Assistant wieder, setzt die Akku-Steuerung ein nicht beendetes „Laden aus Netz“ fort, bis Ziel oder Höchstdauer
  erreicht ist.

**Nach einem Absturz:** Home Assistant merkt sich Helfer nur alle 15 Minuten und beim normalen Beenden. Ab Paket 1.79.0 sichern die
Automationen ihren Stand deshalb gleich zu Beginn und, wo nötig, am Ende eines Eingriffs. Stürzt Home Assistant ab, wissen sie nach dem Neustart
noch, was sie am Wechselrichter geändert haben. Sie machen weiter und stellen es am Ende wie gewohnt zurück. Vorher konnten eine
angehobene Reserve, eine Ladegrenze oder eine Sperre stehen bleiben. Solange Home Assistant aus ist, bleibt am Wechselrichter alles, wie
es war; nur mit der Fronius-Option oben fallen die Grenzen über Modbus nach rund einer Stunde weg. Was du in der Karte einstellst, zum
Beispiel eine Stufe, sichert ab Paket 1.79.5 die Karte: 5 Sekunden nach der letzten Änderung und beim Verlassen der Seite. Kurz nach einem
Wechsel von Akku-Modus oder Laden & Halten kann das bis zu 4 Minuten dauern. Was du außerhalb der Karte änderst, kann weiter verloren
gehen: Sieh nach einem Absturz kurz nach.

## Wenn die BYD-Sensoren kurz ausfallen

Scheitert eine Abfrage des Akkus, meldet byd_hvs ab 0.9.0 alle seine Sensoren bis zur nächsten Abfrage „nicht verfügbar“: bei 30 Sekunden
Abfrageintervall rund 20 bis 40 Sekunden lang, bei der Vorgabe von byd_hvs (600 Sekunden) gut 10 Minuten. Nach einem Neustart von Home
Assistant dauert es bis etwa zweieinhalb Minuten. Ein paar solche Ausfälle am Tag sind normal. Ab Paket 1.79.0 gilt dann **höchstens
15 Minuten lang: Was läuft, läuft weiter, und nichts Neues beginnt.** Danach gilt der Wert als nicht lesbar.

| Funktion | Kurzer Ausfall | Länger als 15 Minuten |
|---|---|---|
| Lade-Grenze | Die Grenze bleibt stehen. | Sie wird gelöst. |
| Spitzen kappen, Einspeisen | Stufe, Leistung und eine Pause bleiben. | Es endet. |
| Spitzen kappen ohne Web-Zugang | Sperre oder Leistung bleibt. | Ohne Ladestand oder Netzleistung wird gelöst. Fehlt nur die Akku-Leistung, bleibt gesperrt, Spitzen werden nicht gekappt. |
| Sanftes Netzladen „je Turm“ | Eine erreichte Stufe behält ihre Leistung, eine neue wartet. | Eine erreichte Stufe behält ihre Leistung. |
| Lade-Bremse | Die Begrenzung bleibt, sie senkt nicht weiter. | Sie wird gelöst. |
| Kalibrierhilfe | Die Begrenzung bleibt. | Sie wird gelöst, der Durchgang zählt nicht. |
| Ausgleichs-Halten | Die Prüfung des Fensters und die Suche nach dem Ziel warten. | Das Fenster gilt als verfehlt, statt der Suche gilt das feste Ziel. |
| Laden & Halten | Es wartet bis zu 3 Minuten auf den Ladestand. Danach startet es nicht und meldet das. Beim Halten bleibt die Reserve, wie sie ist. | Wie nach 3 Minuten. |

Notstrom, Stufe „Aus“, ein anderer Akku-Modus und Laden & Halten wirken in dieser Zeit weiter sofort. Wer den Ladestand vom Wechselrichter
nimmt (`sensor.fronius_modbus_…`), merkt von diesen Ausfällen kaum etwas. Die Sensoren sind viel öfter weg? Dann hält meist ein zweites
Programm die Verbindung zur BMU offen, etwa Be Connect.

## Sicherheit

- **Erst beobachten:** Die Lade-Bremse einige Ladetage auf „Nur beobachten“ laufen lassen und im Logbuch prüfen,
  wann und wie weit sie bremsen würde. Erst dann „Aktiv“ wählen.
- **Nach jeder manuellen Steuerung** (Blueprint, Karte, Fronius-App oder direkt über fronius_modbus) prüfen, dass
  der Steuermodus wieder `auto` ist und die Raten auf 100 % stehen – sonst Raten zurücksetzen. Die Akku-Steuerung
  prüft das ab Paket 1.15.0 selbst alle 5 Minuten (siehe „Prüfung“ oben); Testlauf: bei „Automatik“ den Steuermodus
  von Hand auf `charge_from_grid` stellen – spätestens nach 5 Minuten muss er wieder `auto` sein, mit Meldung
  „Akku-Steuerung korrigiert“.
- **Nur eine Steuerung über Modbus:** Keine zweite Steuerung über Modbus gleichzeitig laufen lassen, z. B. die
  Ladeleistungsbegrenzung des BYD-Loggers oder die Akku-Steuerung von evcc. Sie schreiben dieselben Einstellungen des
  Wechselrichters wie fronius_modbus und überschreiben sich sonst gegenseitig. Dasselbe gilt für einen Zeitplan im
  Wechselrichter (Zeitabhängige Batteriesteuerung) – Ausnahme: der
  [Kapazitätstest von Hand](../docs/anleitung.md#kapazität-messen-test-von-hand), nur für dessen Entladung. Ab Paket
  1.47.0 warnt die Akku-Steuerung, wenn der Steuermodus gleich nach ihrer Korrektur wieder zurückfällt.
- **Entladen ins Netz** kann der Wechselrichter ablehnen (er fällt dann z. B. auf `pv_charge_limit` zurück).
  In dem Fall „Entladen“ in der Karte mit `modes` ausblenden.
- Die Lade-Bremse greift nur im Akku-Modus „Automatik“. Während „Laden aus Netz“ oder „Entladen“ bremst sie nicht;
  beim Laden aus dem Netz übernimmt das Sanftes Netzladen.
  Dasselbe gilt für die Kalibrierhilfe; sie wartet außerdem, solange die Lade-Bremse eingreift oder Laden & Halten läuft.
- Während die Kalibrierhilfe eingreift, kommt Hauslast über dem Grenzwert aus dem Netz – das kostet je Nacht ein paar
  hundert Wattstunden Netzbezug.
- **Entlade-Bremse testen:** einige Nächte „Nur beobachten“ und im Logbuch („Akku Entlade-Bremse“) prüfen, wann sie
  bremsen würde. Für einen Probelauf von „Aktiv“ die Schwelle in der Automation kurz über die aktuelle tiefste Zelle
  setzen, während der Akku unter 25 % entlädt: Die Notstromreserve muss auf den Ladestand steigen und der Akku stehen
  bleiben. Dann das Skript zum Zurücksetzen der Raten (bzw. alles, was die Modbus-Speicherreserve auf 5 % setzt)
  einmal auslösen und prüfen, dass der Akku weiter steht. Mit Stufe „Aus“ muss die alte Reserve wieder stehen. Danach
  die Schwelle zurück auf 3,00 V.
- **Sanftes Netzladen testen:** zuerst bei ein paar Netzladungen „Nur beobachten“ und im Logbuch („Akku Sanftes
  Netzladen“) prüfen, wann es senken würde. Für „Aktiv“ eine Netzladung begleiten, am besten ab etwa 75 % Ladestand
  (rund 3 kWh Netzstrom): Bei 3,40 V muss die Netz-Ladeleistung auf 1.200 W fallen, bei 3,41 V auf 600 W; die Leistung
  der Akku-Steuerung bleibt. Danach mit einer früheren Netzladung mit voller Leistung vergleichen: Spitze der höchsten
  Zelle, Minuten über 3,50 V, Zahl der Wechsel charging/holding (Verlauf in HA) und im BMS-Log die Spannung bei „Start
  end SOC calibration“ sowie die Zahl der Lade-Stöße bis 100 %.
- **Reserve nachführen testen:** zuerst einige Tage „Nur beobachten“ und das Logbuch („Akku Reserve nachführen“)
  ansehen. Den Hebel prüfen (kostet ein paar hundert Wh Netzstrom): nachts bei ruhendem Akku die Notstromreserve von
  Hand 3 Punkte über den Ladestand stellen. Lädt der Wechselrichter innerhalb von etwa 15 Minuten aus dem Netz nach, ist
  die Notstromreserve der richtige Hebel; danach sofort zurückstellen. Lädt er nicht nach, mit dem SoC-Minimum des
  Batteriemanagements wiederholen – dann passt diese Automation mit der Notstromreserve nicht. Für „Aktiv“: Startwert
  knapp unter den Ladestand stellen und am nächsten Tag prüfen, dass die Reserve mitgegangen ist und im Verlauf kein
  Laden aus dem Netz steht.
- **Laden & Halten vor dem Ernstfall testen** – jeder Schritt einzeln, mit Blick auf die Karte:
  1. Halten ohne Laden: Ziel = aktueller Ladestand, „Halten bis“ in einer Stunde, starten. Die Karte zeigt
     „hält … %“; die Notstromreserve in der Fronius-Weboberfläche steht auf diesem Wert; der Akku entlädt nicht
     weiter, das Haus nimmt den Strom aus dem Netz. Danach beenden und prüfen, dass die alte Reserve wieder steht.
  2. Laden und Halten: Ziel 5–10 % über dem Ladestand, kurze Haltezeit.
  3. Stromausfall (nur, wer Notstrom eingerichtet hat und weiß, wie er sein Haus sicher vom Netz trennt – oder mit
     dem Installateur): während des Haltens das Netz trennen und prüfen, dass der Akku das Haus versorgt.
     Das ist der Teil, der „jedenfalls funktionieren“ muss; er hängt am Wechselrichter, nicht an Home Assistant.
- **Halten über Entladesperre testen** (nur, wer es einschaltet) – bei Tag und mit Blick auf die Karte:
  1. Halten ohne Laden: Ziel = aktueller Ladestand, „Halten bis“ in 30 Minuten, starten. Die Karte zeigt
     „hält bei … % · Entladen gesperrt“, der Steuermodus von fronius_modbus steht auf `block_discharging`, der Akku
     entlädt nicht, das Haus nimmt den Strom aus dem Netz; die Notstromreserve bleibt, wie sie war.
  2. Beenden: Der Steuermodus steht wieder auf `auto`, die Raten auf 100 %, und der Akku entlädt wieder.
  3. Laden und Halten: Ziel 5–10 % über dem Ladestand, kurze Haltezeit. Gesperrt wird erst nach dem Laden – ab Paket
     1.38.0 direkt: Im Logbuch steht bei „Akku-Steuerung“ „Steuermodus direkt auf „block_discharging“ gestellt“, der
     Steuermodus springt von `charge_from_grid` gleich auf `block_discharging` (nie `auto` dazwischen), und die
     Akku-Leistung geht von Laden auf 0 W, ohne kurz zu entladen.
  4. Stromausfall: Was der Wechselrichter mit der Sperre im Notstrom tut, ist nicht getestet. Wer Notstrom
     eingerichtet hat, prüft es wie in Punkt 3 oben (Netz trennen, versorgt der Akku das Haus?) – einmal mit
     laufendem Home Assistant und eingetragenen Ausfall-Sensoren, einmal ohne. Bis dahin für angekündigte
     Abschaltungen die Notstromreserve nehmen.
- **Zeitplan testen:** zuerst ein paar Nächte „Nur beobachten“ und das Logbuch („Akku Zeitplan“) ansehen. Für „Aktiv“ abends
  eine Zeit anlegen, die in wenigen Minuten beginnt, 30 Minuten dauert und 5 % über dem Ladestand liegt: Laden & Halten muss von
  selbst starten und enden, danach stehen Ziel und Notstromreserve wieder wie vorher, der Steuermodus auf `auto`.
- **Spitzen kappen und Einspeisen testen:** zuerst ein paar Tage „Nur beobachten“ und das Logbuch („Akku Lastspitzen“, „Akku
  Einspeisen“) ansehen. Für „Aktiv“ beim Einspeisen ein Zeitfenster anlegen, das in wenigen Minuten beginnt, mit kleiner
  Leistung und einem Ladestand knapp unter dem aktuellen: Am Zähler muss die Einspeisung stehen, am Ende der Eigenverbrauch
  wieder auf „Automatisch“. Beim Kappen den Netzbezug am Zähler ansehen, sobald der Akku unter die erste Stufe fällt.
- **Vollladen-Wächter testen:** zuerst ein paar Wochen „Nur erinnern“. Für einen Probelauf von „Aktiv“: den Helfer
  „Akku zuletzt voll“ auf ein Datum vor mehr als 14 Tagen mit einer Uhrzeit ungleich 00:00 stellen (genau 00:00:00 heißt
  „noch nicht bekannt“, das ersetzt der Wächter nach spätestens 10 Minuten durch „jetzt“) und die Prüfzeit auf in 5
  Minuten (in der Karte unter Feineinstellungen; steht dort keine, in der Automation);
  dann prüfen, dass „Laden aus Netz“ mit Ziel 100 % startet, und mit „Automatik“ abbrechen – Ziel, Leistung und Dauer
  müssen wieder auf den alten Werten stehen. Danach Prüfzeit zurückstellen.
- **Winter-Schonung testen:** zuerst einige Nächte „Nur beobachten“ und das Logbuch („Akku Winter-Schonung“) ansehen, wann
  sie laden würde. Für „Aktiv“ eine Antwort des Herstellers abwarten. Zum Probelauf die Schwelle in den Feineinstellungen
  kurz über die tiefste Zelle stellen und „So lange tief“ auf 1 Stunde, während der Akku fast leer ist: Laden & Halten muss
  starten, auf 10 % laden und halten; danach Ziel und Notstromreserve wieder wie vorher. Danach die Werte zurückstellen.
- **Lade-Grenze testen:** zuerst einige sonnige Tage „Nur beobachten“ und das Logbuch („Akku Lade-Grenze“) ansehen.
  Für „Aktiv“ an einem sonnigen Vormittag, der Akku unter 100 %: Lädt er mit mehr als 80 % der Grenze, muss der
  Speicher-Steuermodus auf `pv_charge_limit` stehen und die PV-Ladebegrenzung auf der Grenze, der Akku lädt höchstens so
  viel. Lädt er 2 Minuten nicht mehr (abends), muss der Steuermodus wieder auf `auto` stehen.
- **Ausgleichs-Halten testen:** zuerst einige Tage „Nur beobachten“ und das Logbuch („Akku Ausgleichs-Halten“) ansehen:
  Zur Startzeit steht dort „würde starten …“ oder „würde aussetzen: …“. Für einen Durchgang „Aktiv“ wählen, wenn der
  Akku am Nachmittag unter 45 % liegt und bis zum nächsten Mittag niemand Laden & Halten braucht. Danach steht die Stufe
  wieder auf „Nur beobachten“, Ziel und Notstromreserve wie vorher. „Ziel selbst suchen“ zuerst mit „Nur beobachten“
  einschalten und warten, bis der Akku einmal von selbst durch 80 bis 65 % entlädt. Im Logbuch steht dann „würde hier
  anhalten …“ mit einem Ziel zwischen 65 und 75 % oder „hätte bis 65 % kein Fenster gefunden“ (kein Modul hinkt deutlich
  genug). Steht dort „hätte nicht suchen können“, waren die Zellwerte nicht lesbar: Präfix der Modul-Sensoren, Attribut
  `cell_voltages`, mindestens zwei Module je Turm und Werte nicht älter als 15 Minuten prüfen.
- **Knöpfe testen:** Laden & Halten kurz starten, in der Meldung am Handy „Jetzt beenden“ antippen – Laden & Halten muss
  enden. Mit einer anderen Person oder ohne Eintrag darf nichts passieren.
- **Ladesperre testen** (bevor man sie für einen Modul-Einbau braucht), an einem Tag mit PV-Überschuss:
  1. In der Akku-Zellen-Karte „Modul nachrüsten“ das Ziel auf den aktuellen Ladestand stellen (gerundet), „Halten bis“
     in einer Stunde, „Anfahren und halten“ starten.
  2. Nach etwa einer Minute: Die Karte zeigt „✓ Laden gesperrt“, der Speicher-Steuermodus steht auf `block_charging`,
     und trotz PV-Überschuss lädt der Akku nicht (Überschuss geht ins Netz). Lädt er doch, kommt nach 5 Minuten die
     Warnung – dann wirkt die Sperre an diesem Wechselrichter nicht.
  3. „Beenden“: Steuermodus wieder `auto`, Notstromreserve und Ziel-Ladestand wieder auf den alten Werten, der Akku
     lädt wieder.
- Die **Sperre** der Akku-Steuerung (erlaubte Benutzer-IDs) gilt nicht für den Schalter „Akku Laden & Halten“, den
  Zeitplan, die Winter-Schonung, das Ausgleichs-Halten, den Eigenverbrauch, Lastspitzen und Einspeisen: Wer sie schalten darf, kann den Akku auch aus dem Netz laden oder
  ins Netz entladen. In der Karte bedienen sie nur Admins (`admin_only`).
- Nach einem Stromausfall, den Home Assistant nicht mitbekommen hat (z. B. weil es selbst aus war), läuft das Halten
  bis „Halten bis“ weiter; der Wechselrichter kann dann bis zur Reserve aus dem Netz nachladen.
- Wie schnell der Wechselrichter von sich aus nachlädt, wenn der Ladestand unter die Notstromreserve fällt, steht
  nicht in der Anleitung (Forenberichte: er lädt aus dem Netz nach, wenn das erlaubt ist). Die Automation setzt die
  Reserve deshalb nie über den erreichten Ladestand.
- Der Zellname im Logbuch stammt aus der Zellnummer von Turm 1 (`sensor.byd_tower_1_voltage_max_cell_no`);
  bei mehreren Türmen kann die höchste Zelle in einem anderen Turm liegen.
- Einsatz auf eigene Verantwortung: Die Automationen schreiben Steuerregister des Wechselrichters.
