# Änderungen

## Paket 1.4.1 (nur Anleitung und Bilder)
- README: Bilder auf dem aktuellen Stand (Akku-Info, Tag abspielen mit Tagesgrafik, Modul nachrüsten, Akku-Steuerung),
  Funktionsliste und englische Zusammenfassung ergänzt, Begleit-Integration in der Inhalt-Tabelle. Die Bilder kommen
  jetzt direkt aus `docs/bilder/` (der doppelte Ordner `images/` ist weg).
- Anleitung Deutsch/Englisch: alle Bilder neu; Skala-Grenzen in Volt und Kachel „SOC geschätzt“ beschrieben.
- Am Code ändert sich nichts (Akku-Zellen 0.15.0 wie in 1.4.0).

## Akku-Zellen 0.15.0 · Paket 1.4.0
- Neu: **„Modul nachrüsten …“** im Fenster „Akku-Info“ – zeigt, ob der Akku auf dem Stand steht, den BYD für ein neues
  oder getauschtes Modul verlangt (Service Guideline V1.5: 25–35 %, alle Module eines Turms ±5 %, neue Module ~30 %).
  Ziel-Ladestand einstellbar (z. B. aus der Tabelle der BYD-Anleitung), Turm wählbar, „Bereit zum Einbau“ bzw. wie
  weit noch zu entladen/laden ist (≈ kWh), Ruhe-Zustand, zuletzt voll geladen (Langzeitstatistik, sonst Tagesarchiv),
  Modulspannungen je Zelle und optional die gemessene Spannung des neuen Moduls als Gegenprobe. Steuert nichts.
  Ausblenden mit `retrofit: false`. Anleitung (Deutsch/Englisch) mit Bild.

## Akku-Zellen 0.14.4 · Paket 1.3.3
- Detailansicht am Handy: Beim Ziehen am Zeitschieber springt die Ansicht nicht mehr auf und ab. Die Min/Max-Zeile
  unter den Zellbalken („jetzt“ bzw. Uhrzeit) brach je nach Zeitpunkt mal ein-, mal zweizeilig um, ebenso die Werte
  der angetippten Zelle – beides hat jetzt eine feste Höhe.

## Akku-Zellen 0.14.3 · Paket 1.3.2
- Module bei fester Skala (z. B. „3,00–3,50 V“ oder „Tag“ beim Abspielen): Die kleinen Zahlen oben und unten an den
  Balken tragen jetzt die Einheit („3,50 V“ / „3,00 V“) und einen Hinweis „Skala oben/unten“ – vorher sahen sie wie
  ein Zellwert aus.
- Detailansicht: Kachel „SOC geschätzt“ bleibt einzeilig. Die Begründung (z. B. „nur in Ruhe …“, solange geladen oder
  entladen wird) ist gekürzt, der volle Text steht im Hinweis beim Überfahren – vorher wurde die Kachel dreizeilig und
  die Kennzahlen darunter sprangen.

## Akku-Zellen 0.14.2 · Paket 1.3.1
- Detailansicht: Der Zeitschieber springt am rechten Ende nicht mehr hin und her – der Knopf „Jetzt“ behält seinen
  Platz, auch wenn er gerade nicht gebraucht wird (vorher wurde der Schieber beim Erreichen von „jetzt“ breiter).

## Akku-Zellen 0.14.1 · Paket 1.3.0
- „Tag abspielen“: **Tagesgrafik wie im BYD-Logger** unter der Wiedergabe-Leiste – Leistung als rote Balken
  (linke Achse in W, − = Laden), Ladestand als grüne Linie (rechte Achse 0–100 %), Ausgleich als türkise Balken am
  unteren Rand, senkrechte Linie = Wiedergabe-Zeitpunkt. Antippen oder Ziehen in der Grafik setzt den Zeitpunkt.
  Nur sichtbar während der Wiedergabe; die Hauptansicht ohne Wiedergabe bleibt unverändert.
- Kennzahlen-Kacheln: zu lange Werte (z. B. „discharging 922 W“) brechen in zwei Zeilen um statt abgeschnitten zu
  werden. Alle 10 Kacheln in einer Reihe erst ab 1400 px Kartenbreite (vorher 900 px, da wurde auch auf Deutsch
  gekürzt); darunter 2 Reihen à 5.
- Anleitung (Deutsch und Englisch) und Bild „Tag abspielen“ mit der Tagesgrafik.

## Akku-Zellen 0.13.0 · Begleit-Integration · Paket 1.2.0
Nach der Prüfung für den HACS-Store (hacs/default#15165):
- Neu: **Begleit-Integration „BYD HVS/HVM Logger“** (eigenes Repository `jdeixi/ha-byd-hvs-hvm-logger-integration`,
  Domain `byd_hvs_logger`): Abfrageintervall, Tagesarchiv und BMS-Ereignisliste – Archiv und Liste nur mit Anmeldung.
- Akku-Zellen 0.13.0: „⏱ Abfrage“ stellt die Zahl-Entität „Abfrageintervall“ der Begleit-Integration (Aus, 10–60 s) –
  die Karte ändert die Optionen von byd_hvs **nicht mehr**. Ohne die Integration führt der Knopf zu den Optionen von
  byd_hvs. Tagesarchiv und BMS-Log kommen nur noch über die Integration (`/api/byd_hvs_logger/…`), nicht mehr aus
  `/local`.
- Akku-Zellen 0.13.0: Knopf **„Akku-Info“** neben „BMS-Log“ – alle Akku-Werte wie in der BMS-Tabelle des BYD-Loggers,
  je Turm eine Spalte (plus Gesamt), Module je Turm (bis 8, per Reiter), „Als Text kopieren“.
- BMS-Log: Begleit-Integration liest im gewählten Abstand (Standard 3 h); im Fenster „nächster Lesevorgang“ und
  „Jetzt lesen“. Die Automation des Pakets liest nur noch, wenn die Integration fehlt.
- Detailansicht: kein Ruckeln mehr beim Überfahren mit der Maus (neu gezeichnet wird nur bei geänderten Werten des
  Moduls), und ein gewählter Zeitpunkt springt beim Nachladen des 24-h-Verlaufs nicht mehr.
- Skripte schreiben nach `/config/byd_hvs_logger/` statt nach `/config/www/` (`akku_archiv.py` → `archiv/`,
  `byd_bmslog.py --json-out` → `bmslog/ereignisse.json`). **Umstieg:** Integration installieren,
  `/config/www/akku-archiv/*` nach `/config/byd_hvs_logger/archiv/` verschieben, Paketdateien und Skripte erneuern.

## BMS-Log: kürzere Läufe
- `byd_bmslog.py read` hört auf, sobald vorn Bekanntes kommt (meist 1–3 Seiten statt bis zu 25); steht der
  Lesezeiger des Akkus mitten im Log, endet der Lauf nach einer Seite. Beobachtet: Nach ~1,5 h ohne Anfrage beginnt
  der Akku wieder bei den neuesten Einträgen.

## Anleitung
- Neu: bebilderte Schritt-für-Schritt-Anleitung auf Deutsch (`docs/anleitung.md`) und Englisch (`docs/guide.md`) –
  Einrichten, Bedienen, Fehlersuche; Bilder im Dunkelmodus aus der Simulation (`docs/bilder/de|en`).

## Akku-Zellen 0.12.0
- Min/Max je Zelle auch in der Detailansicht eines Moduls: große Balken rot bis zum Tiefstwert, gelb bis zum
  gezeigten Wert (live oder Zeitpunkt am Schieber), grün bis zum Höchstwert, mit Legende und Zeitraum; Achse passt
  sich an. Antippen einer Zelle zeigt ihren Tiefst- und Höchstwert im Zeitraum.

## Akku-Steuerung 0.7.0 · Akku-Zellen 0.11.0 · Laden & Halten · BMS-Log-Fenster
- Neu: **Laden & Halten** (Blueprint `fronius_akku_laden_halten.yaml`, drei Helfer im Helfer-Paket): Akku auf das Ziel
  laden und bis zu einer Uhrzeit halten, z. B. vor einer angekündigten Abschaltung. Gehalten wird über die
  Notstromreserve des Wechselrichters (fronius_modbus, Web-API) – am Netz entlädt sich der Akku nicht darunter, bei
  Stromausfall gibt der Wechselrichter ihn selbst frei. Am Ende (Uhrzeit, Schalter aus, Stromausfall erkannt) wird die
  alte Reserve zurückgeschrieben, bei Bedarf alle 15 min erneut versucht.
- Akku-Steuerung 0.7.0: Teil „Laden & Halten“ (Starten, „Halten bis“ mit +6/+12/+24 h, Status); erscheint, sobald der
  Helfer existiert. Ohne ihn bleibt die Karte unverändert.
- Akku-Zellen 0.11.0: Knopf **„BMS-Log“** oben rechts öffnet das Ereignislog des Akkus (Überblick, Filter nach Art und
  Zeitraum, Rohbytes je Eintrag); erscheint, sobald `sensor.akku_letzte_kalibrierung_bms` existiert.
- BMS-Log: `byd_bmslog.py export` bzw. `--json-out` schreibt die Ereignisliste für das Fenster
  (`/config/www/byd-bmslog/ereignisse.json`); im Paket stündlich und nach jedem Lesen.

## Akku-Zellen 0.10.0 · Akku-Steuerung 0.6.2
- Akku-Zellen: Min/Max je Zelle wie im BYD-Logger – Balken rot bis zum Tiefstwert, gelb bis zum aktuellen Wert, grün
  bis zum Höchstwert; Zeitraum heute, 24 h oder seit Zurücksetzen (Skala-Menü), beim Abspielen der ganze Tag.
  Standard aus (`minmax`).
- Akku-Steuerung: geschätzte Uhrzeit hinter der Wechselrichter-Zeile wie im Energiefluss („voll ~18:40“, „80 % ~18:10“,
  „reicht bis ~06:30“).
- BMS-Log: Lesen in Häppchen mit Pausen, damit byd_hvs weiter abfragt; täglicher Lauf um 20:00 mit höchstens 25 Seiten
  (500 Einträge), am Log-Ende warten und vorn die neuen Einträge lesen; Sperre gegen doppelte Läufe.

## BMS-Ereignislog (neu, optional)
- `bmslog/byd_bmslog.py`: liest das Ereignislog **direkt aus dem Akku** (`read`, Port 8080) oder aus Exporten
  (`import`, `bmslog.xls` des BYD-Loggers) in eine SQLite-Datenbank – ohne Doppelte, mit Ortszeit, Korrektur der
  driftenden Akku-Uhr und entschlüsselten Feldern; `info` und `ha` (JSON für einen Sensor).
- `bmslog/bmslog_paket.yaml`: nächtliches Lesen in HA und `sensor.akku_letzte_kalibrierung_bms`.
- Akku-Steuerung 0.6.1: Die Kalibrierhilfe zeigt zusätzlich „laut BMS zuletzt kalibriert …“, wenn dieser Sensor existiert.

## Akku-Zellen 0.9.1
- Detailansicht am Handy: Kopfzeile mit ✕ rückt unter Statusleiste/Notch hervor (HA nutzt `viewport-fit=cover`) –
  vorher lag das ✕ am iPhone im Bereich der Statusleiste und ließ sich nicht antippen. Der untere Rand des
  Inhalts wird nicht mehr abgeschnitten (Handy und Desktop).

## Sprachen und Kalibrierhilfe
- Alle fünf Karten mehrsprachig: Deutsch (Standard), Englisch, Italienisch, Französisch, Spanisch, Portugiesisch,
  Tschechisch, Polnisch, Slowenisch, Kroatisch, Slowakisch, Niederländisch. Sprache von HA oder `language: xx`
  je Karte. Texte in `i18n/<karte>.i18n.json` (maschinell übersetzt, noch nicht von Muttersprachlern geprüft).
  Deutsch bleibt Wort für Wort wie bisher; neu nur „1 Zelle“ statt „1 Zellen“ in der Einzahl.
- Neu als Teil der Lade-Bremse: **Kalibrierhilfe** (Blueprint `fronius_akku_kalibrierhilfe.yaml`, drei Helfer im
  Helfer-Paket). Begrenzt nachts bei niedrigem Ladestand das Entladen, damit das BMS die SOC-Feinkalibrierung
  machen kann, und merkt sich den letzten vollständigen Durchgang. Die Akku-Steuerung zeigt sie unter der
  Lade-Bremse (Stufe, Status, letzter Durchgang), sobald ihr Helfer existiert.
- Lade-Bremse: Ist der Wechselrichter kurz nicht erreichbar, wartet sie mit dem Lösen, statt ihren Merker
  zurückzusetzen (sonst konnte die PV-Ladebegrenzung stehen bleiben).
- Sonnen-Vorschau: Vorgabe-Geräte mit `id: washer` / `id: dryer`; `after` nimmt Name oder id (alte Konfigurationen
  mit `after: Waschmaschine` gehen weiter).
- Versionen: Akku-Zellen 0.9.0 (0.9.1 s. o.), Akku-Steuerung 0.6.0, PV-Statistik 0.6.0, MPPT-Heatmap 0.6.0, Sonnen-Vorschau 0.4.0.

## Paket „HA BYD HVS/HVM Logger“
- Eine Lade-Datei `ha-byd-hvs-hvm-logger.js` lädt alle Karten: Akku-Zellen 0.8.0, Akku-Steuerung 0.4.0,
  PV-Statistik 0.5.0, MPPT-Heatmap 0.4.0, Sonnen-Vorschau 0.3.4.
- Neu im Paket: Tagesarchiv (`archiv/`), Fronius-GEN24-Teil (Steuerung + Lade-Bremse), PV-Karten,
  Sensor `sensor.akku_hochste_zellspannung`, Log-Importer mit `--archiv`. Lizenz MIT.

## MPPT-Heatmap 0.5.0
- `strings: auto` (Standard): Strings aus dem Energie-Dashboard, durchgezählt über alle Wechselrichter (bis 10 und mehr).
- Gruppen je Wechselrichter (aus dem Gerät des Sensors, `inverter_names`), Chips zum Aus-/Einblenden einzelner Strings.

## Akku-Zellen 0.8.0
- Skala der Zellbalken wählbar: Auto, Tag (fest beim Abspielen), 3,00–3,50 V, 2,70–3,75 V, Eigene (Doppelschieber);
  Hilfslinien bei 2,80 V und am Start der Lade-Bremse. Detailansicht und Verlauf folgen der Skala.
- Je Modul Modulspannung und BMS-SOC, dazu geschätzter Modul-SOC (nur in Ruhe und an den Enden der Kennlinie).
- Tagesarchiv mit mehreren Türmen (Format v2); „Tag abspielen“ am Handy sauber umbrochen.

## Akku-Steuerung 0.4.0
- Leistungen zusätzlich als C-Rate („2,2 kW (0,17 C)“), bezogen auf die Nennkapazität (`capacity_kwh` oder automatisch
  aus byd_hvs); Tooltip auch bezogen auf die Restkapazität (SoH).

## PV-Statistik 0.5.0 · MPPT-Heatmap 0.4.0 · Sonnen-Vorschau 0.3.4
- Währung aus den HA-Einstellungen statt fest „€“; „Jänner/Jän“ nur bei Land Österreich.
- Neutrale Texte statt Fronius/Solar.web; Statistik bleibt ohne Netzbezug nicht leer; Sonnen-Vorschau sagt,
  wenn keine Korrektur eingerichtet ist.

## 0.7.0 – Tag abspielen
- Wiedergabe-Leiste: Tag wählen (Heute, Vortage, Kalender), abspielen mit Schieber und Tempo. Karte, Kennzahlen,
  Trend-Markierung und Detailfenster zeigen dann den gewählten Zeitpunkt; ein Punkt im Trend öffnet seinen Tag.
- Daten aus dem HA-Verlauf (`history_days`, Standard 10) und optional aus einem Tagesarchiv (`archive`,
  Standard `/local/akku-archiv`, `false` = nur HA-Verlauf). `replay: false` blendet die Leiste aus.

## 0.6.0 – erste Fassung für andere
- BYD HVM (16 Zellen je Modul) und bis zu 3 Türme; Zellnamen bei mehreren Türmen „T2.M1.15“.
- Automatische Erkennung von Türmen, Modulen und Ausgleich (`sensor.byd_towers`, `sensor.byd_modules`,
  `sensor.byd_tower_<t>_module_<m>`, `sensor.byd_tower_<t>_balancing_status`) – `type: custom:akku-zellen-card` genügt.
- Fehlende `entities` werden mit `sensor.<prefix>_…` ergänzt; automatischer Titel „BYD HVS 12,8 kWh“.
- `watch` versteht auch „M1.15“, „T2.M1.15“ und „T2.47“.
- Detailansicht: Verlauf lädt nur den Turm des geöffneten Moduls; Wechsel zwischen Türmen mit ‹ ›.
- Ausgefallenes Modul blendet im Verlauf nur dieses Modul aus (vorher war der ganze Verlauf leer);
  Detailansicht eines Moduls ohne Daten zeigt keine Reste des vorigen Moduls mehr.
- Fehlender/deaktivierter Ausgleichssensor wird als „Ausgleich unbekannt (Sensor aus)“ angezeigt.
- Spalten je nach Modulzahl gleichmäßig verteilt (6 Module → 3+3 bzw. 6 in einer Reihe).
- `power_positive` jetzt standardmäßig `discharge`: byd_hvs liefert beim Entladen + und beim Laden − (vorher
  zeigte die Karte „lädt“ und „entlädt“ vertauscht).
- Sonst bleibt bei 1 Turm mit 5 Modulen (HVS 12,8) die Darstellung unverändert zu 0.5.0.

## 0.5.0
- Admin-Knopf „Abfrage“: Abfrageintervall von byd_hvs direkt in der Karte ändern.

## 0.4.0
- Detailansicht je Modul mit 24-h-Verlauf, Zeitschieber, Zellraster und Temperaturen.

## 0.3.x
- Ausgleich als Punkte oder Balken (umschaltbar, je Gerät gemerkt).

## 0.2.0
- Trend der schwächsten Zelle aus der Langzeitstatistik.

## 0.1.x
- Erste Fassung: Kennzahlen, alle Zellen je Modul, Ausgleich, beobachtete Zellen.
