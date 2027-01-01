# HA BYD HVS/HVM Logger

<!-- ha-marketplace:exclude-start -->
[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger)
[![HACS-Prüfung](https://img.shields.io/github/actions/workflow/status/jdeixi/ha-byd-hvs-hvm-logger/hacs.yml?branch=main&label=HACS-Pr%C3%BCfung&logo=github)](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/actions/workflows/hacs.yml)
[![Version](https://img.shields.io/github/v/release/jdeixi/ha-byd-hvs-hvm-logger?label=Version)](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/releases)
[![Downloads](https://img.shields.io/github/downloads/jdeixi/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js?label=downloads)](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/releases)
[![Home Assistant](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fmain%2Fhacs.json&query=%24.homeassistant&prefix=%E2%89%A5%20&label=Home%20Assistant&logo=homeassistant&logoColor=white&color=18BCF2)](hacs.json)
[![Lizenz](https://img.shields.io/github/license/jdeixi/ha-byd-hvs-hvm-logger?label=Lizenz)](LICENSE)
[![Sprachen: 12](https://img.shields.io/badge/Sprachen-12-blue)](#sprachen)
[![Spenden: PayPal](https://img.shields.io/badge/Spenden-PayPal-00457C?logo=paypal&logoColor=white)](https://paypal.me/jdeixi)
<!-- ha-marketplace:exclude-end -->

> **KI-Hinweis:** Der Code und die Anleitungen in diesem Repository wurden mit Claude (KI von Anthropic) geschrieben. Ich
> entscheide, was gebaut wird, und nutze es täglich mit meinem eigenen Akku.

Akku-Überwachung für Home Assistant – BYD Battery-Box Premium HVS / HVM (1–3 Türme).

**🌐 [English](README.md) · Deutsch** — **📖 Schritt-für-Schritt-Anleitung mit Bildern: [Deutsch](docs/anleitung.md) · [English](docs/guide.md)**

- **Akku-Zellen-Karte:** jede einzelne Zelle je Modul, Modulspannung und SOC, Ausgleich, Trend der schwächsten
  Zelle, Detailansicht mit 24-h-Verlauf, ganze Tage abspielen (mit Tagesgrafik wie im BYD-Logger), wählbare Skala,
  Min/Max je Zelle, Akku-Info (BMS-Tabelle), BMS-Ereignislog, Modul-Verlauf mit Zustandsbericht (für Installateur oder
  BYD), eine Hilfe zum Modul-Nachrüsten (mit Fronius GEN24 auch „Anfahren und halten“) und den Knopf „Paket“ für die
  Fehlersuche (alle Karten mit Version im Browser und auf dem Server)
- **Akku-Bilanz-Karte:** was der Akku in Euro bringt (je Monat und Jahr), sein Lebenslauf (Zyklen, Wirkungsgrad,
  nutzbare Kapazität, SoH, Zwangsnachladungen aus dem Netz) und ob er zur Anlage passt (Tage leer/voll, Rechnung mit
  anderer Größe) – aus der Energie-Statistik von HA, auch für andere Akkus; bei Hoch-/Niedertarif oder Stundenpreisen
  mit dem Bezugspreis jeder Stunde
- **Begleit-Integration** (eigenes Repository, empfohlen): Abfrageintervall, Tagesarchiv und BMS-Log – Daten nur mit
  Anmeldung
- **Kennzahl-Sensoren, Warn-Blueprint, Tagesarchiv**
- **Daten-Import:** alte Werte aus dem „BYD-Logger mit Ladeleistungsbegrenzung“ und aus Fronius Solar.web Premium
  übernehmen – im Browser, mit Vorschau und Rückweg
- optional für **Fronius GEN24**: Akku-Steuerung (Laden aus dem Netz mit Ziel und Endzeit), Laden & Halten (z. B. vor
  einer angekündigten Abschaltung; bei Stromausfall gibt der Wechselrichter frei), Ladesperre für den Modul-Einbau,
  Vollladen-Wächter (regelmäßig einmal auf 100 %), Lade-Bremse (Zellschutz), Lade-Grenze (höchste Ladeleistung aus PV), Kalibrierhilfe (SOC-Feinkalibrierung des BMS begünstigen), Entlade-Bremse (schützt eine schwache Zelle am Entladeende), Sanftes Netzladen (senkt beim Laden aus dem Netz gegen Ende die Leistung), Reserve nachführen (hält im Winter eine Reserve, ohne dass der Wechselrichter aus dem Netz nachlädt), Zeitplan (Laden & Halten zu festen Uhrzeiten), Lastspitzen (höchste Viertelstunde im Monat anzeigen und senken), Einspeisen (zu festen Zeiten aus dem Akku), Winter-Schonung (lässt eine schwache Zelle nicht lange fast leer liegen) und Ausgleichs-Halten (fährt den Akku einmal in ein Fenster, in dem das BMS ein hinkendes Modul ausgleicht); dazu ein Wochenbericht und Knöpfe in Push-Meldungen
- dazu drei **PV-Karten**: Statistik (Tag/Monat/Jahr/Gesamt), MPPT-Heatmap, Sonnen-Vorschau
- **neue Ansicht** mit allem in einer Karte (Statistik, Heatmap, Sonnen-Vorschau, Akku) und Umschalter **Neu | Klassisch**,
  ab 1.74.0 auch **[Neo 3](docs/anleitung.md#neo-3)**: Akku und Steuerung mit dem Ergebnis zuerst;
  mit der Akku-Steuerung auch ein Reiter **Steuerung**, der jede Funktion, ihre Einstellungen und Abhängigkeiten zeigt

Damit sieht man früh, wenn eine Zelle schwächer wird: Sie fällt bei leerem Akku unter die anderen,
die Spreizung wächst, und die übrigen Module werden auf sie heruntergeglichen.

![Übersicht HVS 12,8 kWh](docs/bilder/de/01-uebersicht.png)

| HVM mit 3 Türmen (Ausgleich als Balken) | Detailansicht eines Moduls mit 24-h-Verlauf |
|---|---|
| ![HVM 3 Türme](docs/bilder/de/09-hvm-3-tuerme.png) | ![Detailansicht](docs/bilder/de/02-detailansicht.png) |

| Tag abspielen mit Tagesgrafik | Akku-Info (wie die BMS-Tabelle des BYD-Loggers) |
|---|---|
| ![Tag abspielen](docs/bilder/de/03-tag-abspielen.png) | ![Akku-Info](docs/bilder/de/11-akku-info.png) |

| Min/Max je Zelle in der Detailansicht | BMS-Ereignislog (Knopf „BMS-Log“) |
|---|---|
| ![Min/Max je Zelle](docs/bilder/de/05-detail-min-max.png) | ![BMS-Log](docs/bilder/de/06-bms-log.png) |

| Modul nachrüsten oder tauschen | Modul-Verlauf & Zustandsbericht |
|---|---|
| ![Modul nachrüsten](docs/bilder/de/12-modul-nachruesten.png) | ![Verlauf & Bericht](docs/bilder/de/13-verlauf-bericht.png) |

| Verlauf: Ausgleich je Modul | Verlauf: nutzbare Kapazität zwischen leer und voll |
|---|---|
| ![Ausgleich](docs/bilder/de/14-verlauf-ausgleich.png) | ![Kapazität](docs/bilder/de/15-verlauf-kapazitaet.png) |

| Verlauf: schwächste Zellen eines Moduls | BMS-Log je Monat |
|---|---|
| ![Zellen](docs/bilder/de/16-verlauf-zellen.png) | ![BMS-Log je Monat](docs/bilder/de/20-bms-monate.png) |

| Akku-Bilanz: was der Akku in Euro bringt | Akku-Bilanz: Lebenslauf |
|---|---|
| ![Akku-Bilanz](docs/bilder/de/17-akku-bilanz.png) | ![Lebenslauf](docs/bilder/de/18-akku-lebenslauf.png) |

| Akku-Bilanz: Passt der Akku zur Anlage? | |
|---|---|
| ![Passt der Akku?](docs/bilder/de/19-akku-passt.png) | |

| Neue Ansicht: Statistik | Neue Ansicht: Akku |
|---|---|
| ![Neue Ansicht: Statistik](docs/bilder/de/23-neue-ansicht-statistik.png) | ![Neue Ansicht: Akku](docs/bilder/de/24-neue-ansicht-akku.png) |

| Akku-Steuerung mit Laden & Halten (Fronius GEN24) | Akku-Steuerung kompakt (Chips öffnen „Automatiken“) |
|---|---|
| ![Akku-Steuerung](docs/bilder/de/07-akku-steuerung.png) | ![Akku-Steuerung kompakt](docs/bilder/de/21-akku-steuerung-kompakt.png) |

<details><summary>Am Handy</summary>

<img src="docs/bilder/de/10-handy.png" width="300" alt="Handy-Ansicht">
</details>

<sub>Bilder aus der Simulation (keine echte Anlage), Home Assistant im Dunkelmodus.</sub>

*English: [README.md](README.md) · [step-by-step guide](docs/guide.md).*

## Schnellstart: in drei Stufen

Nach jeder Stufe kann man aufhören – alles bis dahin läuft für sich. Links mit ↗ springen direkt an die richtige Stelle
im eigenen Home Assistant (über [my.home-assistant.io](https://my.home-assistant.io); Links zum Marketplace gehen ab
Home Assistant 2026.11). Mit Bildern und allen Einzelheiten: [Anleitung](docs/anleitung.md).

**Welcher Wechselrichter?** Für Stufe 1 und 2 ist er egal: Sie brauchen nur den Akku über byd_hvs, Akku-Bilanz und
PV-Auswertung dazu das Energie-Dashboard von Home Assistant. Das ist am Code geprüft, mit anderen Wechselrichtern als
Fronius aber nie getestet. Nur Stufe 3 braucht einen Fronius GEN24.

**Stufe 1 · Anzeigen** – die Akku-Zellen-Karte mit allen Zellen, Detailansicht, Akku-Info und Akku-Bilanz

- [ ] Integration **byd_hvs** installieren ([↗ im Marketplace öffnen](https://my.home-assistant.io/redirect/marketplace_repository/?owner=bbr111&repository=byd_hvs)) und einrichten
      ([↗ Einrichtung starten](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs))
- [ ] in ihren Optionen **Zelldaten pro Modul aggregieren** einschalten, Abfrageintervall 30–60 s
      ([↗ byd_hvs öffnen](https://my.home-assistant.io/redirect/integration/?domain=byd_hvs)) – [Abschnitt 1](#1-voraussetzung-integration-byd_hvs)
- [ ] dieses Paket installieren: **„HA BYD HVS/HVM Logger – Karten“** ([↗ im Marketplace öffnen](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger)),
      danach den Browser neu laden – [Abschnitt 2](#2-karten-installieren)
- [ ] im Dashboard **Karte hinzufügen** → „Akku-Zellen (BYD HVS/HVM)“ – [Abschnitt 3](#3-karte-einrichten)
- [ ] oder gleich alles in einer Ansicht, ohne YAML (ab 1.31.0): Einstellungen → Dashboards → **Dashboard hinzufügen** →
      „BYD Akku“ – [Anleitung](docs/anleitung.md#alles-in-einer-ansicht-neu--klassisch)

**Stufe 2 · Mehr Daten** – Trend, Warnung aufs Handy, ältere Tage abspielen, BMS-Log, Verlauf & Bericht

- [ ] **Begleit-Integration** „BYD HVS/HVM Logger“ installieren (Marketplace → Suche „BYD HVS/HVM Logger“, Typ Integration) und einrichten
      ([↗ Einrichtung starten](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs_logger)) – [Abschnitt 2](#begleit-integration-byd-hvshvm-logger-empfohlen)
- [ ] **Kennzahl-Sensoren** für Trend und Warnung: kommen mit der Begleit-Integration ab 0.9.0 von selbst, sonst
      einbauen – [Abschnitt 4](#4-kennzahl-sensoren)
- [ ] **Warnung** als Blueprint [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_zellwarnung.yaml) und eine Automation daraus
      erstellen – [Abschnitt 5](#5-warnung-blueprint)
- [ ] wer mag: alte Daten übernehmen –
      [Abschnitt 6](#6-alte-daten-übernehmen-byd-logger-und-solarweb-optional)

**Stufe 3 · Steuern** – nur mit Fronius GEN24 Plus und fronius_modbus (Verto Plus ungeprüft)

- [ ] Helfer, Blueprints und Karte nach der [Fronius-Anleitung](fronius-gen24/README.md#einbau) einbauen

**Updates:** Der Marketplace aktualisiert nur die Karten (und für sich die Begleit-Integration). Blueprints und Helfer
bleiben auf dem alten Stand, bis man sie selbst erneuert –
[so geht es](docs/anleitung.md#updates-karten-kommen-von-selbst-blueprints-und-helfer-nicht). Bei den Blueprints hilft
die Karte Akku-Steuerung (ab 0.27.0): Sie zeigt, wenn einer älter ist als das Paket, und
[aktualisiert ihn auf Knopfdruck](docs/anleitung.md#blueprints-aktualisieren-in-der-karte). Fehlende Helfer der
Akku-Steuerung [legt sie ebenfalls an](docs/anleitung.md#helfer-anlegen-in-der-karte) (ab 0.28.0). Was nach einem Update
zu tun ist, sagt ab 1.35.2 die erste Zeile jedes Release-Textes ([Nach jedem Update](docs/anleitung.md#nach-jedem-update)).

**HA Container oder Core:** geht auch, ohne Add-ons – [was anders ist](docs/anleitung.md#ha-container-oder-core-ohne-add-ons).
**Entfernen:** [Alles wieder entfernen](docs/anleitung.md#alles-wieder-entfernen).

## Inhalt

| Teil | Datei | wofür |
|---|---|---|
| Begleit-Integration | eigenes Repository [ha-byd-hvs-hvm-logger-integration](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration) | Abfrageintervall, Tagesarchiv und BMS-Log mit Anmeldung, BMS-Log lesen, Sensoren für die Frühwarnung (Schritt 2) |
| Karten | `dist/ha-byd-hvs-hvm-logger.js` (lädt alle) | `akku-zellen-card`, `akku-steuerung-card`, `akku-bilanz-card`, `pv-statistik-card`, `mppt-heatmap-card`, `sonnen-vorschau-card`, `daten-import-card`; neue Ansicht: `reiter-neo-card`, `akku-neo-card`, `pv-statistik-neo-card`, `mppt-heatmap-neo-card`, `sonnen-vorschau-neo-card`; Dashboard zum Auswählen: „BYD Akku“ (`custom:byd-akku`, ab 1.31.0) |
| Sensoren | Begleit-Integration ab 0.9.0 – ohne sie `helfer/byd_akku_zellen.yaml` oder `helfer/UI-Helfer.md` | Spreizung, schwächste Zelle, tiefste und höchste Zellspannung |
| Warnung | `blueprints/automation/byd_akku_zellwarnung.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_zellwarnung.yaml) | Meldung bei zu tiefer Zelle, zu großer Spreizung oder BMS-Fehler |
| Frühwarnung | `blueprints/automation/byd_akku_fruehwarnung.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_fruehwarnung.yaml) | Meldung, wenn ein Modul schwächer wird, der Ladestand unten springt oder die nutzbare Kapazität sinkt (Begleit-Integration ab 0.3.0) |
| Daten-Import | Karte `daten-import-card` (für den BYD-Logger auch als Skript: `importer/byd_log_import.py`) | BYD-Logger-Tageslogs und Solar.web-Exporte → Langzeitstatistik und Tagesarchiv (Schritt 6) |
| Tagesarchiv | Begleit-Integration ab 0.4.0 oder `archiv/akku_archiv.py` + `archiv/akku_archiv_paket.yaml` | jede Nacht den Vortag für „Tag abspielen“ sichern; Kennzahlen für „Verlauf & Bericht“ und die Frühwarnung; auf Wunsch zusätzlich jede Abfrage als Tageslogs im Format des BYD-Loggers (Begleit-Integration ab 0.7.0, Schritt 7) |
| BMS-Log (optional) | Begleit-Integration ab 0.2.0 – oder `bmslog/byd_bmslog.py` + `bmslog/bmslog_paket.yaml` | Ereignislog des BMS direkt aus dem Akku in eine SQLite-Datenbank (von der Begleit-Integration selbst alle 3 h, sonst vom Skript täglich); Sensor „letzte SOC-Kalibrierung“, Fenster „BMS-Log“ in der Akku-Zellen-Karte |
| Fronius GEN24 | `fronius-gen24/` + `blueprints/automation/fronius_akku_*.yaml` | Akku-Steuerung, Laden & Halten, Ladesperre (Modul nachrüsten), Vollladen-Wächter, Lade-Bremse, Lade-Grenze, Kalibrierhilfe, Entlade-Bremse, Sanftes Netzladen, Zeitplan, Lastspitzen, Einspeisen, Winter-Schonung, Ausgleichs-Halten (nur GEN24 mit fronius_modbus); Reserve nachführen (`blueprints/automation/akku_reserve_nachfuehren.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_reserve_nachfuehren.yaml), jeder Wechselrichter mit Mindest-Ladestand als Zahl); Wochenbericht und Knöpfe in Meldungen (`akku_wochenbericht.yaml`, `akku_knoepfe.yaml`) |
| PV-Karten | `docs/pv-karten.md` | Statistik, MPPT-Heatmap, Sonnen-Vorschau; neue Ansicht mit Umschalter Neu / Klassisch und [Neo 3](docs/anleitung.md#neo-3) |

## 1. Voraussetzung: Integration byd_hvs

Die Karte liest die Werte der Community-Integration **byd_hvs** (BYD HVS/HVM/LVS Battery). Dort in den **Optionen**
([↗ byd_hvs öffnen](https://my.home-assistant.io/redirect/integration/?domain=byd_hvs)):

- **Zelldaten pro Modul aggregieren** (`aggregate_modules`) **einschalten** – sonst gibt es die Modul-Sensoren
  `sensor.byd_tower_<t>_module_<m>` mit den Zellspannungen nicht.
- **Abfrageintervall** setzen: Vorgabe sind 600 s; für die Karte sind 30–60 s sinnvoll (mindestens 10 s). Der
  experimentelle „Rückstand je Modul“ lernt am schnellsten mit „⏱ Abfrage“ auf 20 s (siehe Akku-Zellen).
- Die Einzelzell-Sensoren (je Zelle eine Entität) braucht die Karte **nicht** – wer sie nicht will,
  schaltet sie in den Optionen ab oder deaktiviert sie.
- **Ausgleich**: Den Sensor „Tower 1 Balancing Status“ (je Turm einer) unter Einstellungen → Geräte & Dienste →
  BYD → Entitäten **aktivieren** – er ist ab Werk deaktiviert. Ohne ihn zeigt die Karte „Ausgleich unbekannt“.
  Fehlt er in der allgemeinen Liste, dort unter Filter → Status den Haken bei „Aktiviert“ wegnehmen.

Hinweis: Die BMU des Akkus verträgt meist nur **eine** Verbindung gleichzeitig. Läuft daneben ein Logger
(z. B. der BYD-Logger am PC), stören sich beide bei kurzen Abständen eher – dann den Abstand vergrößern.

## 2. Karten installieren

Eine einzige Ressource lädt alle Karten: `ha-byd-hvs-hvm-logger.js`.

**Über den Marketplace (ab Home Assistant 2026.11):** Einstellungen → Marketplace → Suche **„BYD HVS/HVM Logger“** →
den Eintrag **„HA BYD HVS/HVM Logger – Karten“** öffnen ([↗ im Marketplace öffnen](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger); bis 1.29.0 hieß er ohne
„– Karten“) → **Installieren** → Browser neu laden. Die Ressource trägt der Marketplace selbst ein. Nur wenn die Karte
danach „custom element doesn't exist“ meldet: Einstellungen → Dashboards → ⋮ → Ressourcen ([↗ öffnen](https://my.home-assistant.io/redirect/lovelace_resources/)) →
`/local/community/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js`, Typ *JavaScript-Modul*.

**Über HACS (vor 2026.11):** HACS → Suche **„BYD HVS/HVM Logger“** (Typ *Dashboard*) → herunterladen. Die Ressource ist
`/hacsfiles/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js`. Wer HACS schon nutzt: Das Update auf 2026.11 übernimmt
alles von selbst in den Marketplace.

**Von Hand:** alle Dateien aus `dist/` (ab 1.53.0 hängen sie auch einzeln an jedem Release) nach `/config/www/ha-byd-hvs-hvm-logger/` kopieren und als Ressource
`/local/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js?v=1` (JavaScript-Modul) eintragen; die Zahl nach `?v=`
bei jedem Update erhöhen, damit Browser und App die neue Fassung laden.

### Begleit-Integration „BYD HVS/HVM Logger“ (empfohlen)

Eine kleine Integration in einem eigenen Repository: **[ha-byd-hvs-hvm-logger-integration](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration)** (Typ
*Integration*). Die Karten laufen ohne sie; mit ihr kommen dazu:

- **Abfrageintervall** einstellbar in der Karte („⏱ Abfrage“): Die Integration stößt byd_hvs im gewählten Abstand an
  (Aktion „Entität aktualisieren“) – **ohne die Einstellungen von byd_hvs zu ändern**. Ohne sie zeigt der Knopf nur den
  Weg zu den Optionen von byd_hvs.
- **Tagesarchiv** für „Tag abspielen“ (Schritt 7) und **BMS-Log-Fenster** (Schritt 8a): Die Daten liegen in
  `/config/byd_hvs_logger/` und gehen **nur mit Anmeldung** an die Karte. Unter `/config/www` liegt nichts – dort wäre
  alles ohne Anmeldung abrufbar.
- **BMS-Log lesen** (ab 0.2.0) direkt aus dem Akku, ohne Skript (Schritt 8a).
- **Tagesarchiv schreiben** (ab 0.4.0) jede Nacht selbst aus der HA-Datenbank, ohne Skript (Schritt 7).
- **Tageslogs im Format des BYD-Loggers** (ab 0.7.0, optional): jede Abfrage des Tages als Dateien in einem Ordner
  deiner Wahl, damit der feine Verlauf nicht nach 10 Tagen verloren geht (Schritt 7).
- **Sensoren für die Frühwarnung** (ab 0.3.0): „Schwächstes Modul“ (mV), „Nutzbare Kapazität“ (kWh) aus dem
  Tagesarchiv und „SOC-Sprung unten“ aus dem BMS-Log – mit Langzeitstatistik in HA und für den Blueprint
  `byd_akku_fruehwarnung.yaml` (Schritt 5).

Einbau: Einstellungen → Marketplace → Suche **„BYD HVS/HVM Logger“** → **„BYD HVS/HVM Logger – Begleit-Integration“**
(Typ Integration) öffnen → **Installieren** ([↗ im Marketplace öffnen](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger-integration)).
Findet die Suche sie nicht (seit 14.12.2026 im Katalog, der Marketplace liest ihn erst nach einigen Stunden neu):
**Über Link hinzufügen** → `https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration` → **Hinzufügen** → in der Liste öffnen → **Installieren**
(verlangt einmal die Verbindung mit einem GitHub-Konto). Danach bietet der Marketplace **Einrichten** an; von Hand: Einstellungen → Geräte & Dienste → Integration
hinzufügen → „BYD HVS/HVM Logger“ ([↗ Einrichtung starten](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs_logger); erscheint sie dort nicht: Home Assistant einmal
neu starten). Im letzten Fenster **keinen Bereich wählen**, sonst heißen die Sensoren anders
([warum](docs/anleitung.md#wenn-etwas-nicht-klappt)). Vor
2026.11: HACS → Suche „BYD HVS/HVM Logger“ (sonst ⋮ → Benutzerdefinierte Repositories → dieselbe Adresse, Typ
**Integration**) → herunterladen → HA neu starten.

Marketplace und HACS installieren nur die Karten. Kennzahl-Sensoren, Tagesarchiv und BMS-Log bringt die Begleit-Integration
mit; Helfer und die beiden Grund-Automationen der Akku-Steuerung legt ab Paket 1.33.0 die Karte an, die der Lade-Grenze
ab 1.53.0 (siehe Fronius-Teil).
Der Rest (übrige Blueprints, Importer, der Weg ohne Integration) kommt aus diesem Repository, wie in den folgenden
Schritten beschrieben; Blueprints lassen sich unter
Einstellungen → Automationen & Szenen → Blueprints → „Blueprint importieren“ direkt über die GitHub-Adresse der
Datei holen – oder mit den Links **↗ importieren** auf dieser Seite. Was ein Update mitbringt und was nicht:
[Updates](docs/anleitung.md#updates-karten-kommen-von-selbst-blueprints-und-helfer-nicht).

## 3. Karte einrichten

Kleinste Konfiguration – Türme, Module, Zellen und Ausgleich werden erkannt:

```yaml
type: custom:akku-zellen-card
```

Typisch mit beobachteten Zellen und Trend (braucht die Sensoren aus Schritt 4):

```yaml
type: custom:akku-zellen-card
title: Akku
watch: [15, "T2.M3.7"]
trend:
  entity: sensor.akku_schwachste_zelle_abweichung
  days: 90
```

| Schlüssel | Vorgabe | Bedeutung |
|---|---|---|
| `title` | „BYD HVS 12,8 kWh“ (aus Typ und Modulzahl) | Überschrift |
| `language` | `auto` | Sprache der Karte (siehe „Sprachen“); `auto` = Sprache von Home Assistant |
| `prefix` | `byd` | Anfang der Entitäts-IDs von byd_hvs (nur ändern, wenn umbenannt) |
| `watch` | – | beobachtete Zellen: Zahl = Zelle im Turm 1 (1…160), oder `"M1.15"`, `"T2.M1.15"`, `"T2.47"` |
| `warn_mv` / `alarm_mv` | 60 / 120 | ab so viel mV unter dem Median gelb / rot |
| `trend` | – | `{ entity, days }`: Tagesminimum eines Sensors aus der Langzeitstatistik (mV zum Median) |
| `scale` | `auto` | Skala der Zellbalken: `auto`, `day` (fest auf den abgespielten Tag) oder `[3.0, 3.5]` (Volt); auch in der Karte umschaltbar |
| `guides` | `[2.8]` + Lade-Bremse | Hilfslinien bei fester Skala (Volt); `false` = keine |
| `soc_decimals` | von selbst | Nachkommastellen des Ladestands (ab 1.72.0): von selbst eine, wenn es Zehntel gibt (bei einem Turm aus dessen Sensor), sonst ganze Prozent; `0`, `1` oder `2` legt es fest |
| `soc_estimate` | `true` | geschätzten Modul-SOC zeigen (siehe unten); `false` = aus |
| `balance_gain` | `true` | experimentell (ab 1.51.0): Zeile „Ausgleich ‹exp.› 30 T +1,8 Ah“ im Modulkasten, nur wenn der Sensor dazu aktiviert ist (siehe unten); `false` = trotzdem ausblenden |
| `module_lag` | `true` | experimentell (ab 1.52.0): Zeile „Rückstand ‹exp.› 1,0 Ah ±0,5“ im Modulkasten, nur wenn der Sensor „Rückstand je Modul (experimentell)“ aktiviert ist (siehe unten); `false` = trotzdem ausblenden |
| `minmax` | `off` | Min/Max je Zelle wie im BYD-Logger: Balken rot bis zum Tiefstwert, gelb bis jetzt, grün bis zum Höchstwert; `today` (seit Mitternacht), `24h`; auch im Skala-Menü umschaltbar (dort zusätzlich „Seit Zurücksetzen“); gilt auch in der Detailansicht; Tiefstwert / jetzt / Höchstwert unten einzeln schaltbar (ab 0.50.0, je Gerät gemerkt) |
| `info` | `true` | Knopf „Akku-Info“ oben rechts: alle Werte wie in der BMS-Tabelle des BYD-Loggers, je Turm eine Spalte, Module je Turm; `false` = aus |
| `paket` | `true` | Knopf „Paket“ ganz rechts (ab 1.55.0): alle Karten des Pakets mit Version im Browser und auf dem Server, Integrationen, Umgebung, „Für Fehlersuche kopieren“; oranger Punkt, wenn etwas nicht passt; `false` = aus |
| `retrofit` | `true` | Knopf „Modul nachrüsten …“ im Fenster „Akku-Info“: zeigt, ob der Akku im BYD-Fenster für ein neues Modul steht (25–35 %); mit den Fronius-Helfern dazu „Anfahren und halten“ (Admins). `false` = aus, `{ control: false }` = ohne Steuerteil; andere Helfer mit `{ hold, flag, marker, until, target, before, mode }` |
| `history` | `true` | Knopf „Verlauf & Bericht …“ im Fenster „Akku-Info“: Module und Zellen beim tiefsten Ladestand, Ausgleich und nutzbare Kapazität (aus dem Tagesarchiv), Zyklen (aus der Statistik, ab 0.46.0) und ein Zustandsbericht als HTML-Datei; `false` = aus |
| `history_marks` | – | eigene Markierungen in „Verlauf & Bericht“, z. B. `[{ date: 2026-12-05, text: Modul 1 getauscht }]`; Firmware-Updates, Seriennummer und Fehler kommen aus dem BMS-Log |
| `forced` | `{ reserve: 5 }` | Zwangsnachladungen markieren (der Wechselrichter lädt unter seinem Mindest-Ladestand aus dem Netz nach): rote Punkte in „Verlauf & Bericht“ (aus der Langzeitstatistik von Akku und Netz der Energie-Einstellungen), rote Bänder in der Tagesgrafik; `reserve` = Mindest-Ladestand in %; `false` = aus |
| `totals` | `energy` | Kacheln „rein / raus“ und „Wirkungsgrad“ (und „Akku-Info“): `energy` = Akku-Zähler der Energie-Einstellungen über die ganze Langzeitstatistik („seit …“), die BMU-Zähler stehen dann in „Akku-Info“; `bmu` = Zähler der BMU wie bis 0.22.0. Ohne Akku in den Energie-Einstellungen gelten ab 0.49.0 die Akku-Zähler aus den Optionen der Begleit-Integration (dieselben wie für die Kapazität), ohne diese die BMU-Zähler (Summe über die ganze Laufzeit des Akkus, „gesamt“). Ab 0.29.0 steht in „rein / raus“ groß der Tag – heute oder der Tag aus der Tag-Leiste, aus der Statistik derselben Zähler – und die Summe klein darunter („gesamt …“); ohne Statistik nur die Summe. Die BMU misst bei kleiner Last zu wenig Strom (an einer HVS 12,8 kWh 81,7 % statt rund 92 % Wirkungsgrad). Ab 0.35.0: Steht über die ganze Summe mehr raus als rein, zeigt „Wirkungsgrad“ „–“ mit Hinweis statt eines Werts über 100 % (ab 0.36.0 auch je Monat geprüft) |
| `energy_period` | `day` | was „rein / raus“ groß zeigt (ab 0.46.0): `day` = den Kalendertag, `cycle` = den letzten abgeschlossenen Zyklus von Tiefpunkt zu Tiefpunkt, klein den laufenden (alle Zyklen in „Verlauf & Bericht“ → Zyklen); beim Abspielen eines Tages immer den Tag |
| `battery` | Energie-Einstellungen | `{ charge, discharge }`: andere Statistik-IDs für Akku-Ladung und -Entladung (wie bei der Akku-Bilanz). Nötig, wenn in den Energie-Einstellungen mehrere Akkus stehen: Sonst zählt die Karte alle zusammen und sagt das ab 0.57.0 dazu. Ab 0.57.0 auch im Karten-Editor unter „Weitere Einstellungen“ → „Energiezähler dieses Akkus“ |
| `bilanz` | automatisch | Knopf „Bilanz“ oben rechts: die Akku-Bilanz (Abschnitt 3a) in einem Fenster; erscheint, wenn die Karte geladen ist (im Paket immer); `{ … }` = ihre Optionen, `false` = ausblenden |
| `steuerung` | – | Knopf „Steuerung“: die Akku-Steuerung (Abschnitt 8) mit diesen Optionen in einem Fenster, z. B. `{ mode_entity: input_select.akku_modus, …, compact: true }` |
| `bmslog` | automatisch | Knopf „BMS-Log“ oben rechts (Ereignislog des Akkus, siehe 8a); erscheint mit der Begleit-Integration, sobald `sensor.akku_letzte_kalibrierung_bms` existiert; `{ sensor }` für einen anderen Namen, `false` = aus |
| `balancing_style` | `dots` | Ausgleich als Punkt (`dots`) oder Streifen im Balken (`bars`); auch in der Karte umschaltbar |
| `power_positive` | `discharge` | Vorzeichen von `sensor.byd_power`: `discharge` (+ = entladen, so liefert es byd_hvs) oder `charge`; die Einheit (W, kW, MW) erkennt die Karte selbst (ab 1.74.0) |
| `poll_options` / `poll_min` | 10…60 / 10 | Auswahl im Admin-Knopf „Abfrage“ (dazu „Aus“); stellt die Begleit-Integration ein, nicht byd_hvs |
| `replay` | `true` | Wiedergabe-Leiste „Tag abspielen“; `false` blendet sie aus |
| `history_days` | 10 | so viele Tage hält der HA-Verlauf (`recorder: purge_keep_days`) – so weit reicht die Wiedergabe ohne Archiv |
| `archive` | automatisch | Tagesarchiv für ältere Tage – kommt von der Begleit-Integration (nur mit Anmeldung); ohne sie oder mit `false` nur HA-Verlauf |
| `entities` | `sensor.<prefix>_…` | einzelne Kennzahlen ersetzen: `soc, soh, power, voltage, temp_min, temp_max, charge_total, discharge_total, eta, error, min_cell_no, max_cell_no` – ab Paket 1.56.0 findet die Karte die Sensoren von byd_hvs auch unter anderer Entitäts-ID; nur nötig, wenn sie ganz anders heißen |
| `modules` + `balancing` | automatisch | nur 1 Turm, Sensoren von Hand: Liste der Modul-Sensoren und der Ausgleichssensor |
| `towers` | automatisch | mehrere Türme von Hand: `[{ modules: […], balancing: … }, …]` |

**Lesen der Karte**

- Balkenhöhe = Zellspannung, Farbe = Abweichung vom **Median aller Zellen** (grün normal, gelb ≥ 60 mV tiefer,
  rot ≥ 120 mV tiefer, blau ≥ 60 mV höher). Gestrichelte Linie = Median.
- Zellnamen: `M1.15` = Modul 1, Zelle 15; bei mehreren Türmen `T2.M1.15`. Zellnummern zählen je Turm –
  genau wie `min_cell_no` und der Ausgleich der Integration.
- Bei mehreren Türmen steht im **Turm-Kopf** auch die Spannung am Link (ab 1.40.0) und gelb „getrennt“, wenn sich ein
  Turm vom Bus abgekoppelt hat; beim Abspielen zeigt die Tagesgrafik den Ladestand je Turm (aus dem HA-Verlauf, ab 1.41.0
  auch aus dem Tagesarchiv für Tage, die ab dann geschrieben oder importiert werden; Integration ab 1.1.0).
- Türkis = Zelle wird gerade ausgeglichen (Bitmaske des BMS; Zeichen 0 des Hex-Werts = Zellen 1–4).
- Unter jedem Modulkopf: **Modulspannung** (Summe der Zellen) und **SOC vom BMS**. BYD liefert keinen SOC je
  Modul, nur für den ganzen Akku bzw. je Turm. Dazu kommt ein **geschätzter Modul-SOC „≈“**: BMS-SOC +
  (Modul-Ø − Median) ÷ Steigung der Ruhespannung – nur in Ruhe (mind. 10 min ohne Laden/Entladen) und nur
  unter 10 % (≈ 6 mV je %) bzw. über 95 % (≈ 3 mV je %). Dazwischen ist die Ruhespannung von LFP so flach
  (3,25–3,29 V zwischen 15 und 90 %), dass keine Schätzung möglich ist; die Karte nennt dann den Grund.
- **Experimentell – Zeile „Ausgleich ‹exp.› 30 T …“** (ab 1.51.0, braucht die Begleit-Integration ab 1.2.0 und das
  Tagesarchiv): wie viel ein Modul in 30 Tagen durch den Ausgleich gegenüber dem Median seines Turms aufgeholt hat
  (+) bzw. mehr ausgeglichen wurde (−), in Ah; Tooltip und Modul-Fenster zeigen auch 7 und 90 Tage. Gerechnet aus den
  Ausgleichsminuten im Tagesarchiv × 66 mA (an einer HVS gemessen, ±15 %; bei HVM nicht gemessen) – keine Messung,
  und wo ein Modul steht, sagt es nicht. Der Sensor „Ausgleich aufgeholt (experimentell)“ ist ab Werk **deaktiviert**;
  erst wer ihn aktiviert (Einstellungen → Geräte & Dienste → BYD HVS/HVM Logger → Entitäten → Sensor anklicken → ⚙ →
  **Aktivieren**, nach 30 Sekunden ist er da),
  bekommt die Zeile. Ohne ihn bleibt die Karte wie bisher; beim Abspielen eines Tages ist die Zeile aus.
- **Experimentell – Zeile „Rückstand ‹exp.› …“** (ab 1.52.0, braucht die Begleit-Integration ab 1.3.0): wie viel
  Ladung ein Modul weniger hat als der Median der Module seines Turms, mit Spanne – z. B. „1,0 Ah ±0,5“, innerhalb der
  Spanne „gleichauf“. **Gemessen** beim Laden an der kleinen Stufe der Zellspannung bei etwa 60 % (die Integration
  lernt dafür den Widerstand je Zelle selbst aus Stromsprüngen), dazwischen mit den Ausgleichsminuten weitergerechnet.
  **Am besten „⏱ Abfrage“ auf 20 s stellen.** Mit 30 bis 60 s lernt sie ab Begleit-Integration 1.5.0 auch, aber langsamer
  ([Tabelle in der Anleitung](docs/anleitung.md#abfrage-für-rückstand-je-modul)); bis 1.4.1 lernte sie dann nie etwas. Kommen die
  Werte seltener als alle 80 s, steht „Abfrage zu selten“ da (ab 1.61.6).
  Solange noch nichts gemessen ist, steht dort „lernt 47/100“ (Stromsprünge) oder „wartet“ (auf ein Laden durch etwa
  60 % mit höchstens 6 A); nach 6 Wochen ohne Messung „zu alt“. Ab 1.52.1 steht auch ohne Ergebnis etwas da: „noch
  offen“ (erster Lauf steht aus, etwa 3 Minuten nach dem Einschalten), „rechnet …“, „Fehler“ oder „keine Daten“, mit
  dem Grund im Tooltip. Der Tooltip und das Modul-Fenster nennen Messtag, Messwert und Spanne. Ab 1.60.0 (mit
  Begleit-Integration ab 1.4.0) steht dort auch der **Dauerverlust**: ob ein Modul jeden Tag mehr Ladung verliert als
  die übrigen, z. B. „Dauerverlust 35 mAh/Tag“, „kein Dauerverlust“ oder „lernt, Messungen über 6 von 21
  Tagen“. Er wird aus mindestens 5 Messungen über 21 Tage gelernt (oft dauert es länger) und dann mit eingerechnet. Es
  zählen die Tage zwischen der ersten und der letzten Messung, nicht die Kalendertage. Nur an einer HVS geprüft. Der Sensor „Rückstand je Modul (experimentell)“ ist ab Werk
  **deaktiviert** und wird wie oben aktiviert; erst dann lernt die Integration (stündlich, aus dem Recorder).
- **Skala** (Knopf unten): Auto (zeigt kleinste Unterschiede), Tag (fest beim Abspielen), 3,00–3,50 V,
  2,70–3,75 V oder eigener Bereich mit Doppelschieber. Bei fester Skala Hilfslinien bei 2,80 V und am Start der Lade-Bremse;
  oben und unten an den Balken stehen die Grenzen der Skala in Volt (keine Zellwerte).
- Schwache Zellen zeigen sich vor allem bei **leerem Akku** (Ladestand < 10 %): Dort weicht eine Zelle mit
  weniger Kapazität deutlich nach unten ab, bei vollem Akku kaum.
- Modul antippen → Detailansicht: große Balken mit Spannungsachse, 24-h-Verlauf (Band aller Zellen,
  schwächste/beobachtete/gewählte Zelle, Ladestand), Tag-Leiste („Letzte 24 h“, die letzten Tage, Kalender – frühere
  Tage direkt im Fenster), Zeitschieber, Zellraster, Temperaturen; ‹ › und Pfeiltasten wechseln das Modul. Bei mehreren Türmen bezieht sich die Detailansicht auf den Median des jeweiligen Turms.
- **Tag abspielen**: Leiste oben – Tag wählen (Heute, Vortage, Kalender) und abspielen. Karte, Kennzahlen,
  Trend-Markierung und Detailfenster zeigen dann diesen Zeitpunkt; ein Punkt im Trend öffnet seinen Tag.
  Darunter eine Tagesgrafik wie im BYD-Logger: Leistung (rot, − = Laden), Ladestand (grün) und Ausgleich (türkis) über
  0–24 Uhr; Antippen oder Ziehen in der Grafik springt zu diesem Zeitpunkt. Rot hinterlegt: Nachladungen bis zur
  Reserve (Zwangsnachladung, siehe `forced`).
  Ohne Archiv reicht die Wiedergabe so weit zurück, wie der HA-Verlauf Daten hält (meist 10 Tage); ältere Tage
  kommen aus dem Tagesarchiv (Schritt 7, braucht die Begleit-Integration).
- **Akku-Info** (Knopf oben rechts): eine Tabelle wie die BMS-Ansicht des BYD-Loggers – Seriennummer, Typ, SOC, SOH,
  Spannungen, Strom, Leistung, Umin/Umax mit Zelle, Uav/Udiff, Temperaturen, Energie und Wirkungsgrad (aus den
  Energie-Einstellungen, darunter laut BMU), Ausgleich, Firmware, Parameter-Tabelle (PT), Status; bei mehreren Türmen je Turm eine Spalte plus „Gesamt“. Darunter die Module (bis 8 je Turm) mit U, Umin/Umax,
  Uav/Udiff, Temperatur, Ausgleich und geschätztem SOC (nur wo die Spannung aussagekräftig ist); bei mehreren Türmen
  per Reiter. Ist in byd_hvs (ab 0.5.0) die Firmware-Prüfung eingeschaltet, steht in der Zeile Firmware auch, ob BYD eine
  neuere anbietet (ab 1.79.5) oder sie aktuell ist (ab 1.80.5, [Anleitung](docs/anleitung.md#neuere-firmware-von-byd-anzeigen)). „Als Text kopieren“ legt alles als Text in die Zwischenablage, z. B. für ein Forum. Fehlt die
  Begleit-Integration, steht unten für Admins ein gelber Hinweis mit Link auf die Anleitung (ab 1.29.0).
- **Paket** (Knopf ganz rechts, auch oben rechts in der Akku-Steuerung, ab 1.55.0): alle Karten des Pakets und die Blueprints mit Version im Browser und auf dem
  Server und Status (aktuell, alt, nicht eingebunden, mehrfach geladen), die Integrationen byd_hvs und Begleit-Integration
  mit Version, die Umgebung (HA-Version, Sprache, Browser, Admin, Lade-Datei oder einzelne Ressourcen, Akku-Typ) und
  „Für Fehlersuche kopieren“ – ohne Seriennummer, Adressen, Namen und Entitäts-IDs. Ein oranger Punkt am Knopf zeigt,
  dass etwas nicht passt.
- **Modul nachrüsten oder tauschen** (im Fenster „Akku-Info“): zeigt, ob der Akku im Fenster steht, das BYD für ein
  neues Modul verlangt (25–35 %, Module ±5 %), wie weit noch zu entladen/laden ist, ob in Ruhe, wann zuletzt voll
  geladen, und die Modulspannungen – auf Wunsch mit der gemessenen Spannung des neuen Moduls als Vergleich. Mit Fronius
  GEN24 (Laden & Halten + Ladesperre, Schritt 8) zusätzlich **„Anfahren und halten“**: Akku auf das Ziel bringen und
  bis zum Einbau dort halten – nach unten über die Notstromreserve, nach oben über eine Ladesperre (Modbus; fällt HA
  aus, bleibt sie stehen – ungetestet, erst testen).
- **Verlauf & Bericht** (im Fenster „Akku-Info“), fünf Ansichten mit 7/14/30/90/365 Tagen oder allem („Zyklen“ ohne
  „alle“) – die ersten vier brauchen das Tagesarchiv (Schritt 7), „Zyklen“ nur die Statistik von Home Assistant:
  - **Module:** je Tag der Abstand jedes Moduls zum Median seines Turms beim tiefsten Ladestand des Tages – Ø der
    Modulzellen und seine tiefste Zelle; dort zeigen sich schwache Module und Zellen. Tabelle Beginn → zuletzt →
    Änderung. Ein neues oder getauschtes Modul sollte sich an die anderen angleichen.
  - **Zellen:** je Zelle eines Moduls der Abstand zum Turm-Median beim tiefsten Ladestand, nur an vergleichbaren Tagen
    (Ladestand bis 10 %) – zeigt, welche Zellen nachlassen und seit wann; die schwächsten Zellen auch im Bericht.
  - **Ausgleich:** Minuten Balancing je Zelle und Tag je Modul. Das BMS gleicht die Zellen ab, die höher stehen – ein
    Modul, das kaum ausgeglichen wird, während die anderen viel ausgeglichen werden, steht tiefer.
  - **Kapazität:** gemessene Energie zwischen **leer** (tiefste Zelle ≈ 2,85 V, BMS setzt 1 %) und **voll** (höchste
    Zelle ≈ 3,65 V, BMS setzt 100 %) – das tatsächlich Nutzbare, neben Nennkapazität, Gesundheit (SoH) laut BMS und
    der Energie je 100 % der SOC-Anzeige. Dazu aus dem BMS-Log, wie viele Prozentpunkte der Ladestand an den Enden
    springt.
  - **Zyklen:** von Tiefpunkt zu Tiefpunkt des Akkus (dazwischen mindestens ein Fünftel der Nennkapazität geladen) –
    eine Wolke oder kurzes Netzladen zerteilen einen Zyklus nicht. Je Zyklus Anfang, Dauer, rein, raus, Wirkungsgrad
    (nur bei fast gleichem Ladestand), Ladestand und Ende; „!“ bei Lücke, Zählersprung oder mehr raus als rein.
  - **Markierungen** in allen Diagrammen: Firmware-Update, Seriennummer geändert, Fehler (BMS-Log) und eigene
    (`history_marks`); rote Punkte unten = Zwangsnachladungen aus dem Netz (`forced`).
  - **Zustandsbericht:** eine HTML-Datei mit aktuellen Werten, Modulen, den Diagrammen und Tabellen aller drei
    Ansichten, der Zell-Rangliste je Modul (welche Zellen am häufigsten die tiefste bzw. höchste waren),
    den Markierungen, dem Trend der schwächsten Zelle und der Zusammenfassung des BMS-Logs – im Browser
    öffnen und für Installateur oder BYD als PDF drucken; dazu „Als Text kopieren“. Im Fenster und im Bericht zeigt
    ein Kästchen beim Überfahren der Diagramme (am Handy: antippen oder mit dem Finger seitlich wischen) alle Werte des Tages; im Bericht erklären
    sich außerdem gepunktet unterstrichene Begriffe und die Tabellenzahlen in ihren Zeilen und Spalten (Überfahren oder Antippen).
- **BMS-Log** (Knopf oben rechts, nur mit Schritt 8a und der Begleit-Integration): Ereignislog des Akkus in einem Fenster – oben letzte
  SOC-Feinkalibrierung, letzter Fehler, Abweichung der Akku-Uhr, letzter Lesevorgang; darunter die Ereignisse nach
  Tagen, filterbar (Kalibrierung, Laden/Entladen, Ausgleich, Fehler, System) und nach Zeitraum (7/14/30/90 Tage, alles).
  Eintrag antippen zeigt die Rohbytes. Umschalter **„Monate“**: je Monat Feinkalibrierungen (Grobkalibrierungen in eigener Spalte, wenn es welche gab), Sprünge des Ladestands
  unten/oben (Anzahl · Ø Punkte), Ausgleich (Ø Minuten je Zelle und Tag aus dem Tagesarchiv), Fehler,
  Firmware-Updates und Einschalten – über das ganze Log.
- Admins sehen unten „⏱ Abfrage“: Abfrageintervall über die Begleit-Integration (Aus, 10–60 s); die Einstellungen von
  byd_hvs bleiben unverändert. Die Integration kann nur **häufiger** abfragen als byd_hvs selbst (dessen Vorgabe sind
  600 s); schneller als ~20 s geht es nicht, weil ein Auslesen ~9 s dauert. Ohne die Integration führt der Knopf zu
  den Optionen von byd_hvs.

## 3a. Akku-Bilanz-Karte (optional)

Was der Akku bringt, wie er altert und ob er zur Anlage passt – aus der Langzeitstatistik der Energie-Einstellungen
(Akku, Netz, Solar) und dem Ladestand. Am einfachsten über den Knopf **„Bilanz“** oben rechts in der Akku-Zellen-Karte
(Fenster, erscheint von selbst); oder als eigene Karte. Braucht keinen BYD-Akku (BYD-Werte wie BMU-Zähler und Typ kommen dazu, wenn
byd_hvs da ist); mit der Begleit-Integration zusätzlich die gemessene nutzbare Kapazität aus dem Tagesarchiv.

```yaml
type: custom:akku-bilanz-card
```

- **Bilanz:** je Monat (12, 24 oder alle) oder Jahr – gesparter Netzbezug (Entladung × Bezugspreis), entgangene
  Einspeisung (Ladung aus PV × Einspeisetarif), Ladung aus dem Netz (× Bezugspreis) und das Ergebnis. Preise je Tag
  wie bei der PV-Statistik (Preis-Sensoren der Energie-Einstellungen mit Attribut `tarife`, sonst der aktuelle Preis
  oder Festpreise; Preis-Sensoren dürfen auch in ct/kWh oder EUR/MWh stehen, Einspeisung ab 1.79.2, Bezug ab 1.79.3). Bei mehreren Netz-Zählern (z. B. Hoch-/Niedertarif, EDF Tempo) oder einem Preis-Sensor ohne
  `tarife` (z. B. Tibber, Nordpool) gilt der Bezugspreis je Stunde: aus der Kosten-Statistik, die Home Assistant je
  Netz-Zähler führt (Kosten ÷ kWh, also der damals gültige Preis), sonst aus dem Stundenmittel des Preis-Sensors (wenn
  er Langzeitstatistik hat), sonst geschätzt aus derselben Uhrzeit an ähnlichen Tagen (ab 1.80.6; bei Zählern mit Festpreis der heute eingetragene); Stunden ganz ohne Netzbezug nehmen
  bei mehreren Zählern den Zähler, der um diese Uhrzeit meist zählt und an diesem Tag auch gezählt hat (z. B. die
  Tempo-Farbe), sonst dieselbe Uhrzeit am nächsten ähnlichen Tag. Ein wechselnder Einspeisepreis (z. B. Börsenpreis) gilt ab 1.80.0 genauso je
  Stunde, aus der Vergütung, die Home Assistant je Einspeise-Zähler aufzeichnet. Eine Ladung zählt als Netzladung, wenn die PV sie in der Stunde nicht decken konnte.
- **Lebenslauf:** oben geladen, entladen, Vollzyklen (Entladung ÷ Nennkapazität) und Wirkungsgrad über die ganze
  Statistik („seit …“, aus den Akku-Zählern der Energie-Einstellungen; die BMU-Werte stehen als Hinweis darunter,
  `totals: bmu` zeigt oben wie bisher die BMU; mehr raus als rein: „–“ mit Hinweis statt über 100 %, auch je Monat geprüft); je Monat Zyklen, Energie, Wirkungsgrad (dieselben Zähler, um die
  Änderung des Ladestands bereinigt), gemessene nutzbare Kapazität, SoH und
  **Zwangsnachladungen**: Fällt der Ladestand mehr als einen Punkt unter den Mindest-Ladestand des Wechselrichters,
  lädt z. B. ein GEN24 mit ~415 W aus dem Netz bis dorthin nach (Zahl über dem Balken).
- **Passt der Akku?** Tage leer / voll / beides am selben Tag je Monat (beides = mehr Akku hätte geholfen),
  Ø Tageshub, und eine Rechnung über die Stundenwerte des letzten Jahres: wie viel Netzbezug und Geld ein Akku ohne,
  halb, 1,5- und doppelt so groß gebracht hätte – vereinfacht (nur PV-Überschuss laden, keine Leistungsgrenze), die
  Unterschiede sagen mehr als die absoluten Werte.

| Schlüssel | Vorgabe | Bedeutung |
|---|---|---|
| `title` | „Akku-Bilanz“ | Überschrift |
| `default_tab` | `euro` | Reiter beim Öffnen: `euro`, `life`, `fit` |
| `reserve` | `5` | Mindest-Ladestand des Wechselrichters (%), für Zwangsnachladungen; „leer“ = Tagesminimum ≤ `reserve` + 0,5 |
| `empty_soc` / `full_soc` | `5.5` / `99.5` | ab wann ein Tag als leer bzw. voll zählt (%) |
| `discharge_factor` | `1` | Anteil der Akku-Entladung, der im Haus ankommt – bei Zählern auf der Gleichstromseite (z. B. die Akku-Zähler eines Fronius) ~`0.95` |
| `price_import` / `price_export` | Energie-Einstellungen | Festpreise je kWh, gelten vor jedem Preis-Sensor (dann kein Preis je Stunde); `price_import_entity` / `price_export_entity` = andere Preis-Sensoren (ein Preis-Sensor mit Langzeitstatistik und ohne `tarife` gilt je Stunde, Einspeisung ab 1.80.0) |
| `soc` / `soh` | `sensor.<prefix>_state_of_charge` / `_state_of_health` | Ladestand (mit Langzeitstatistik) und Gesundheit – ab Paket 1.57.0 findet die Karte diese, die BMU-Zähler, Typ, Module und Türme von byd_hvs auch unter anderer Entitäts-ID (wie Akku-Zellen); nur angeben, wenn sie ganz anders heißen |
| `charge_total` / `discharge_total` | `sensor.<prefix>_charge_total` / `_discharge_total` | BMU-Zähler (Hinweis im Lebenslauf, mit `totals: bmu` die Lebensdauerwerte) |
| `totals` | `energy` | Lebensdauerwerte oben im Lebenslauf: `energy` = Akku-Zähler der Energie-Einstellungen (bzw. `battery`) über die ganze Statistik, `bmu` = BMU-Zähler wie bis 0.1.1; ohne Akku-Zähler die BMU |
| `capacity_kwh` | aus Typ × Module × Türme | Nennkapazität; bei mehreren Akkus in den Energie-Einstellungen die Größe aller zusammen, dann zeigt die Karte auch Vollzyklen je Monat |
| `battery` | Energie-Einstellungen | `{ charge, discharge }`: andere Statistik-IDs für Akku-Ladung und -Entladung. Nötig, wenn dort mehrere Akkus stehen und nur einer zählen soll; ist nur einer der zwei angegeben, kommt der andere von demselben Akku |
| `archive` | automatisch | `false` = gemessene Kapazität nicht aus dem Tagesarchiv laden |
| `prefix`, `language` | `byd`, `auto` | wie bei der Akku-Zellen-Karte |

Beim Öffnen lädt die Karte die Stundenwerte seit dem ersten Monat mit Akku-Energie in Abschnitten von drei Monaten
(einige Sekunden) und danach stündlich neu.

## 4. Kennzahl-Sensoren

Vier Sensoren über **alle Zellen aller Türme**:

| Sensor | Einheit | Bedeutung |
|---|---|---|
| `sensor.akku_zellen_spreizung` | mV | höchste − tiefste Zelle |
| `sensor.akku_schwachste_zelle_abweichung` | mV | tiefste Zelle − Median (negativ) – für den Trend in der Karte |
| `sensor.akku_tiefste_zellspannung` | V | tiefste Zellspannung |
| `sensor.akku_hochste_zellspannung` | V | höchste Zellspannung – für die Lade-Bremse (Schritt 8) |

**Mit der Begleit-Integration ab 0.9.0 kommen sie von selbst** – unter genau diesen Entitäts-IDs, ohne Datei und ohne
Neustart.

Ohne die Integration (oder mit einer älteren): entweder **als Paket** (`helfer/byd_akku_zellen.yaml` nach
`/config/packages/`, Anleitung in der Datei) oder **über die Oberfläche** als Template-Helfer (`helfer/UI-Helfer.md`).
Türme und Module kommen aus `sensor.byd_towers` / `sensor.byd_modules` – nichts anzupassen, beide müssen in byd_hvs
aktiv sein (die Begleit-Integration ab 1.0.1 kommt ohne sie aus und meldet unter „Reparaturen“, wenn sie fehlen).

Wer die Sensoren schon so hat, behält sie: Die Integration legt nichts doppelt an und fasst sie nicht an. Umsteigen
ist freiwillig, siehe [README der Integration](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration#kennzahl-sensoren-ab-090).

## 5. Warnung (Blueprint)

`blueprints/automation/byd_akku_zellwarnung.yaml` importieren (Einstellungen → Automationen → Blueprints →
Blueprint importieren, URL der Datei im Repository) und daraus eine Automation erstellen.

Vorgaben: Zelle < 2,80 V für 1 min, Spreizung > 350 mV für 10 min, BMS-Fehler für 2 min; höchstens alle 6 h
(Fehler immer). Ohne weitere Einstellung erscheint eine Meldung in der Seitenleiste. Push aufs Handy:
unter „Aktionen beim Auslösen“ z. B.

```yaml
- action: notify.mobile_app_mein_handy
  data:
    title: "{{ title }}"
    message: "{{ message }}"
    data:
      tag: akku-zellwarnung
      url: "{{ url }}"
```

Beispieltext: *„Zellen-Spreizung 380 mV, schwächste Zelle M1.15 (−170 mV zum Median).“*

Zur Schwelle: Unter Last am Entladeende ist die Spreizung kurzzeitig deutlich größer als in Ruhe. Bei einem
HVS mit gealterter Zelle hätten 250 mV in einem Monat 10 Meldungen ausgelöst, 350 mV keine.

**Frühwarnung** (`blueprints/automation/byd_akku_fruehwarnung.yaml`, braucht die Begleit-Integration ab 0.3.0 und das
Tagesarchiv ab 1.2.0): prüft einmal am Tag (Standard 09:00) und meldet höchstens alle 7 Tage, wenn

- das **schwächste Modul** unter −150 mV liegt (tiefste Zelle zum Turm-Median beim tiefsten Ladestand, Median der
  letzten 7 Tage mit Ladestand bis 10 % – gesunde Module −5 bis −20 mV) oder in 30 Tagen um mehr als 40 mV schlechter
  wird,
- der Ladestand bei „leer“ im Schnitt der letzten fünf Male um 10 oder mehr Prozentpunkte springt (BMS-Log, Schritt 8a),
- die **nutzbare Kapazität** unter 70 % der Nennkapazität fällt.

Gemeldet werden nur Werte der letzten 45 Tage. Jede Schwelle ist einstellbar und mit 0 abschaltbar. Meldung und Push wie bei der Zellwarnung (`{{ title }}`,
`{{ message }}`, `{{ url }}`).

## 6. Alte Daten übernehmen: BYD-Logger und Solar.web (optional)

Die Karte **Daten-Import** füllt die Langzeitstatistik von Home Assistant mit der Zeit davor. Sie braucht kein Python und
kein Token: Dateien auswählen, Vorschau ansehen, übernehmen.

```yaml
type: custom:daten-import-card
```

| Quelle | Dateien | was übernommen wird |
|---|---|---|
| **BYD-Logger** mit Ladeleistungsbegrenzung | Tageslogs wie `20260125_BYD_BMS1.log`, am besten gleich der ganze Ordner | die Sensoren aus Schritt 4, die Sensoren von byd_hvs (Ladestand, Leistung, Spannungen, Temperaturen) und das Tagesarchiv für „Tag abspielen“ (Begleit-Integration ab 0.6.0) |
| **Fronius Solar.web** Premium | Berichte als Excel mit 5-Minuten-Werten und allen Kanälen, am besten alle Jahre auf einmal | die Zähler der Energie-Einstellungen (PV je MPPT oder gesamt, Netzbezug, Einspeisung, Akku geladen und entladen) und der Ladestand |

![Daten-Import](docs/bilder/de/28-daten-import.png)

- **Erst die Vorschau:** Ohne „Übernehmen“ wird nichts geschrieben. Die Karte vergleicht die Dateien mit den Stunden, die
  Home Assistant selbst aufgezeichnet hat, und hakt nur an, was passt.
- **Eigene Werte bleiben:** Geschrieben werden nur Stunden, die fehlen; bei Zählern nur die Zeit vor dem ersten Wert. Ein
  zweiter Lauf ändert nichts.
- **Sicherung und Rückweg:** Vor dem Schreiben lädt der Browser eine Sicherung herunter. „Rückgängig machen“ auf der Karte
  nimmt einen Import wieder zurück, auch einen unterbrochenen.
- **Voraussetzungen:** Administrator-Konto, ein Browser am PC (die Home-Assistant-App kann die Sicherung nicht speichern; am Handy und in der App sagt die Karte das ab 1.36.0), Home
  Assistant **2026.11** oder neuer (die Vorschau geht auch vorher), und jeder Sensor muss schon eine volle Stunde laufen.
  Gerechnet wird im Browser; die Dateien verlassen dein Gerät nicht.
- **Reihenfolge:** Wer beides hat, übernimmt zuerst den BYD-Logger (genauerer Ladestand), dann Solar.web.
- **Grenzen:** Kosten in Euro werden nicht nachgetragen. Die Excel-Spalten erkennt die Karte auf Deutsch sicher; bei anderen
  Sprachen kann man sie von Hand auswählen.

Einstellungen (alle freiwillig): `language:` (12 Sprachen, sonst die von Home Assistant; ab 1.75.0, davor nur `de` und
`en`), `time_zone:` (Zeitzone der Dateien, sonst die von Home Assistant), `entities:` mit `spread`, `weak`, `lowest`,
`highest`, falls die Sensoren aus Schritt 4 anders heißen.

<details><summary>Für ältere Home-Assistant-Versionen oder ohne Browser: das Python-Skript <code>importer/byd_log_import.py</code></summary>

Es rechnet aus den Tageslogs Stundenwerte für die Sensoren aus Schritt 4 und schreibt sie in die Langzeitstatistik.

Voraussetzungen: Python 3.9+ (nur Standardbibliothek; unter Windows evtl. `pip install tzdata`), die drei
Sensoren laufen seit mindestens einer vollen Stunde, ein **langlebiges Zugriffstoken** (Profil → Sicherheit)
in einer Datei oder in der Umgebungsvariablen `HA_TOKEN`. Tageslogs mit Dezimalkomma (BYD-Logger auf deutschem
Windows) liest das Skript ab Paket 1.43.1 (vorher fielen alle Zeilen weg).

```bash
# 1. Probelauf – schreibt nichts, zeigt was passieren würde
python3 byd_log_import.py --logs "C:\BYD-Logger\Log" --url http://homeassistant.local:8123 --token-file ha_token.txt
# 2. übernehmen
python3 byd_log_import.py --logs "C:\BYD-Logger\Log" --url http://homeassistant.local:8123 --token-file ha_token.txt --apply
```

Sicherheit:
- Ohne `--apply` wird **nichts** geschrieben.
- Importiert werden nur Stunden **vor dem Anlegen des Sensors** (Zeitpunkt aus der Entitäten-Registry) –
  was Home Assistant selbst aufgezeichnet hat, bleibt unberührt.
- Stunden, die es schon gibt (z. B. vom letzten Lauf), werden übersprungen; ein zweiter Lauf ändert also nichts.
  `--overwrite` ersetzt sie (nur vor dem Anlegen des Sensors).
- Die doppelte Stunde beim Zurückstellen der Uhr (Log springt von 02:59 auf 02:00) wird richtig getrennt.
- Bei mehreren Türmen werden die BMS-Logs zeitlich zusammengeführt (±15 s); fehlt an einem Tag das Log
  eines Turms, wird der Tag ausgelassen.

Weitere Schalter: `--von/--bis` (Tage), `--bms 1,2` (nur diese Türme), `--tz` (Zeitzone der Log-Zeiten,
Vorgabe = Zeitzone von HA), `--spread/--weak/--lowest` (andere Sensor-IDs, leer = auslassen),
`--min-samples` (Messungen je Stunde, Vorgabe 30), `--offline --export datei.json` (nur rechnen, ohne HA),
`--archiv ORDNER` (zusätzlich das Tagesarchiv für „Tag abspielen“ schreiben – danach nach
`/config/byd_hvs_logger/archiv/` kopieren; Tage, die schon HA-Daten haben, bleiben unverändert).

</details>

## 7. Tagesarchiv für „Tag abspielen“ (optional)

Der HA-Verlauf hält meist nur 10 Tage. Damit man auch ältere Tage abspielen kann, sichert das Tagesarchiv jede Nacht
ab 00:20 den Vortag aus der HA-Datenbank (nur lesend) nach `/config/byd_hvs_logger/archiv/` – rund 0,8 MB je Tag und
Turm. Türme, Module und Zeitzone werden erkannt. Voraussetzung: die **Begleit-Integration** (Schritt 2) – sie liefert
das Archiv mit Anmeldung an die Karte. Ab Begleit-Integration 1.0.0 geht es mit jeder Datenbank von Home Assistant
(SQLite, MariaDB/MySQL, PostgreSQL): Sie liest über den Recorder von HA, ohne eigene Verbindung und ohne Passwort.
Vorher und mit dem Skript des Paketteils nur mit der Standard-Datenbank SQLite.

- **Mit der Begleit-Integration ab 0.4.0 (empfohlen):** Sie schreibt das Archiv selbst – kein Skript, kein YAML, kein
  Neustart. Einstellung „Tagesarchiv schreiben durch“ (Einstellungen → Geräte & Dienste → BYD HVS/HVM Logger →
  Konfigurieren) = **Integration**; das ist die Vorgabe, wenn der Paketteil unten nicht eingebaut ist. Knopf
  „Tagesarchiv jetzt schreiben“, Sensor „Tagesarchiv“ (neuester Tag – sollte gestern sein). War HA um 00:20 aus, holt
  sie es kurz nach dem Start nach; Fehler erscheinen als Meldung „Akku-Tagesarchiv fehlgeschlagen“.
- **Nachholen** (Knopf, nach einem Start, Skript mit `--catchup 9`) geht nur für Tage, die noch in der HA-Datenbank
  stehen: Bei kurzer Aufbewahrung (`recorder: purge_keep_days`, Standard 10) sind es entsprechend weniger.
- **Als Skript** (wie bis Paket 1.8.0): Einbau steht in `archiv/akku_archiv_paket.yaml` (Skript nach
  `/config/scripts/`, Paketdatei nach `/config/packages/`, HA neu starten). Steht die Integration auf „Integration“,
  tut diese Automation nichts.
- **Umstieg vom Skript:** in der Integration „Tagesarchiv schreiben durch“ auf „Integration“ stellen. Danach können
  `/config/scripts/akku_archiv.py` und `/config/packages/akku_archiv.yaml` weg (HA neu starten). Eine
  `akku_archiv.yaml` bis Paket 1.8.0 prüft das noch nicht – beim Umstieg gleich entfernen oder ersetzen, sonst schreiben
  um 00:20 beide.
- **Akku-Energie vom Wechselrichter (ab Begleit-Integration 0.5.0, empfohlen):** Das BMS kann bei kleiner Last zu
  wenig Strom melden. Gemessen an einer HVS 12,8 fehlten nachts bis ~0,08 A, übers Jahr ~7 % der Akku-Energie. Die
  Energiezähler des Wechselrichters sind genauer. Trägt man sie in der Integration ein („Akku geladen –
  Energiezähler“, „Akku entladen – Energiezähler“), kommen geladen/entladen, die Kapazitäts-Messungen und kWh je
  100 % aus deren Stundenstatistik. Innerhalb der Stunde wird nach dem Leistungsverlauf des BMS verteilt. Alle Tage im
  Archiv werden einmal neu gerechnet; die BMS-Werte bleiben zum Vergleich.
  - Fronius mit fronius_modbus: „Speicher-Ladeenergie gesamt“ (geladen, `…_speicher_ladeenergie_gesamt`) und
    „Speicher-Entladeenergie gesamt“ (entladen, `…_speicher_entladeenergie_gesamt`); den richtigen Kanal wählt
    fronius_modbus selbst. Wer zusätzlich die Integration „SunSpec“ hat, kann auch deren
    `…_mppt_module_2_lifetime_energy` und `…_mppt_module_3_lifetime_energy` nehmen (beim Symo GEN24 die Akku-„Strings“
    3 und 4). An einer Anlage verglichen, sind beide Paare Stunde für Stunde gleich.
  - Beim Speichern prüft die Integration die Zähler gegen das BMS (30 Tage). Erwartet: Verhältnis etwa 1,0–1,1 und kaum
    Energie in der Gegenrichtung; vertauschte oder falsche Sensoren lehnt sie ab.
  - Als Skript: `--energy-in <Sensor> --energy-out <Sensor>` in `args` bzw. im `shell_command`; `--energy-check` prüft nur.
- **Tageslogs im Format des BYD-Loggers (ab Begleit-Integration 0.7.0, optional; HVS mit 1–3 Türmen, mehrere ab 0.10.0):**
  Das Tagesarchiv merkt sich die
  Zellen alle 2 Minuten. Strom, Zählerstände und die einzelnen Temperaturen fehlen darin, und der feine Verlauf in HA
  ist nach etwa 10 Tagen weg. Trägt man in der Integration einen Ordner ein („Tageslogs – Ordner“), schreibt derselbe
  Nachtlauf den Vortag zusätzlich mit **jeder Abfrage** (etwa alle 20 s). Die Dateien sind aufgebaut wie die Tageslogs
  des „BYD-Logger mit Ladeleistungsbegrenzung“ (verglichen mit 301 Tagen echter Logs einer HVS 12,8). Der BYD-Logger
  lädt sie über „Logdatei laden“ → `JJJJMMTT_BATT.log` (getestet mit einem Tag einer HVS 12,8):
  - `JJJJMMTT_BATT.log` (nennt die beiden Datendateien), `JJJJMMTT_BYD_BMS1.log` (Ladestand, Leistung, Spannung,
    Strom, Temperatur min/max, Zell-Kennzahlen, Modul-Mittel, jede Zelle) und `JJJJMMTT_BYD_BMS1_SEC.log`
    (Ausgangsspannung, Zählerstände geladen/entladen, Ausgleich je Zelle).
  - Zusätzlich `JJJJMMTT_BYD_BMS1_HA.log` mit dem, was HA mehr weiß: jeder Temperaturfühler, SOH, Zustand und
    Fehlernummer des BMS, Nummer der tiefsten und höchsten Zelle. Gleiche Zeilen und Zeitstempel wie
    `…_BYD_BMS1.log`.
  - **Mehrere Türme (ab Begleit-Integration 0.10.0 / Paket 1.35.0):** HVS mit 2 oder 3 Türmen bekommen je Turm ein
    eigenes Paar `…_BYD_BMS2.log` / `…_BYD_BMS2_SEC.log` usw. (dazu `…_BYD_BMS2_HA.log`), aufgebaut wie bei einem Turm;
    Zellen und Module zählen je Turm ab 1, `BATT.log` nennt alle (`NUMBMS=2`). Alle Dateien eines Tages haben dieselben
    Zeitstempel – eine Zeile gibt es nur, wenn alle Türme vollständig sind. Die Leistung ist die der Anlage (in allen
    Dateien gleich), Spannung, Strom, Temperatur und Ausgangsspannung die des Turms (Sensoren `tower_<t>_…`). Vorlage
    waren Dateien des BYD-Loggers von einem HVS mit **2 Türmen**; 3 Türme sind daraus abgeleitet. **An einer echten
    Anlage mit 2 Türmen** werden die Tageslogs geschrieben und der BYD-Logger lädt sie; laut Rückmeldung passten die Werte
    eines Tages zu dessen eigenen Dateien (die Messungen liegen nur weiter auseinander). 3 Türme liefen noch an keiner echten Anlage (Entitäts-IDs für Turm 3 aus dem
    Namensmuster von byd_hvs erschlossen). Bei einem Turm ändert sich nichts.
  - **Ordner:** Es muss ihn geben; den vollständigen Pfad tippst du ein. Mit Home Assistant OS am besten eine in HA
    eingebundene Freigabe (Einstellungen → System → Speicher → Netzwerkspeicher hinzufügen, Verwendung „Freigabe“ →
    `/share/<Name>`). Mit Home Assistant Container (Docker) gibt es diesen Menüpunkt nicht: die Freigabe am Rechner
    einhängen, den Ordner dem Container als Volume geben (z. B. `/mnt/nas/akkulogs:/media/akkulogs`) und einen
    Unterordner aus Sicht des Containers eintragen (z. B. `/media/akkulogs/byd`). `/config/byd_hvs_logger/tage` legt die
    Integration selbst an; das landet aber in jeder HA-Sicherung (rund 6 MB je Tag, 2,2 GB im Jahr). Unter
    `/config/www` schreibt sie nicht.
  - **Ablauf:** Gleich nach dem Speichern kommen die letzten 9 Tage, danach jede Nacht ab 00:20 der Vortag. Der Knopf
    „Tageslogs von heute schreiben“ schreibt den laufenden Tag bis jetzt; der Nachtlauf ersetzt ihn durch den ganzen
    Tag. Ist der Ordner nicht erreichbar, erscheint die Meldung „Akku-Tagesarchiv fehlgeschlagen“ mit dem Grund. Die
    Integration versucht es dann stündlich neu und holt die Tage nach. Lag der Ordner zuletzt auf einem eingebundenen
    Netzwerkspeicher und ist der gerade nicht eingehängt, wird nichts geschrieben. Sonst landeten die Dateien auf der
    Platte von HA, und HA könnte die Freigabe erst wieder einhängen, wenn der Ordner leer ist.
  - **Vorhandene Dateien** anderer Herkunft (z. B. vom BYD-Logger selbst) werden nie überschrieben. Der Tag wird dann
    ausgelassen und im Ergebnis genannt. Was sie selbst geschrieben hat, merkt sich die Integration in
    `/config/byd_hvs_logger/archiv/tageslogs.json`.
  - **Unterschiede zum BYD-Logger:** HA fragt etwa alle 20 s ab, der Logger alle ~11 s; es sind also halb so viele
    Zeilen. Die Ausgleichs-Worte 11 und 12 stehen auf 0, FWA und FWB sind gleich (HA kennt nur den aktiven
    Firmware-Stand). Die Zeit ist Ortszeit ohne Zone, wie beim Logger. In der Kopfzeile steht die Seriennummer des
    Akkus, wie beim Logger: die Dateien nicht öffentlich teilen.
  - **Grenzen:** nur HVS mit 1–3 Türmen (für HVM/HVL fehlt eine Vorlage aus dem Logger; Türme mit verschieden vielen
    Modulen gehen nicht), nur wenn die Integration das Archiv schreibt (bis 0.11.0 nur SQLite). Nötig sind von byd_hvs die Sensoren Leistung, Strom, Akku-
    und Ausgangsspannung, Temperatur min/max und vom Turm `soc_diagnosis`, `min_cell_voltage_mv`,
    `max_cell_voltage_mv`, `charge_total`, `discharge_total`. Bei 2–3 Türmen statt Strom, Akku- und
    Ausgangsspannung und Temperatur der Anlage die des Turms: `tower_<t>_battery_voltage`, `tower_<t>_current`,
    `tower_<t>_temperature_min_cell`, `tower_<t>_temperature_max_cell`, `tower_<t>_output_voltage` (ob byd_hvs sie
    eingeschaltet anlegt, ist bei mehreren Türmen nicht geprüft). Fehlt einer, nennt ihn die Meldung.
  - Als Skript: `--logs ORDNER` in `args` bzw. im `shell_command` (je Lauf höchstens ~35 s, der Rest beim nächsten
    Lauf); `--logs-today` schreibt nur den laufenden Tag.

Wer ein älteres Archiv unter `/config/www/akku-archiv/` hat: nach `/config/byd_hvs_logger/archiv/` verschieben.

Für die Zeit vor HA: Der Daten-Import (Schritt 6) macht dasselbe aus den Logger-Tageslogs.

Ab Version 1.1.0 schreibt das Skript je Tag zusätzlich eine kleine Kennzahl je Modul in `index.json` (beim tiefsten
Ladestand des Tages: Ø und tiefste Zelle jedes Moduls zum Turm-Median) – die zeigt „Verlauf & Bericht“. Ab 1.2.0
außerdem Energie rein/raus, Ausgleich je Modul, die Zeitpunkte „leer“ und „voll“ und daraus die Messungen der
nutzbaren Kapazität – für „Verlauf & Bericht“ und die Sensoren der Begleit-Integration (Frühwarnung). Ab 1.3.0 je Tag
auch der Abstand jeder Zelle zum Turm-Median (Ansicht „Zellen“). Ältere
Archivtage rechnet es selbst nach, höchstens 25 s je Lauf.

## 8. Fronius GEN24: Akku-Steuerung, Laden & Halten, Ladesperre, Vollladen und Lade-Bremse (optional)

Nur für **Fronius Symo/Primo GEN24 Plus** mit der Community-Integration **fronius_modbus**. Anleitung in
[`fronius-gen24/README.md`](fronius-gen24/README.md):
- **Akku-Steuerung** (`custom:akku-steuerung-card` + Blueprint `fronius_akku_steuerung.yaml`): Laden aus dem Netz
  mit Leistung, Ziel-Ladestand und Höchstdauer; endet selbst und stellt auf Automatik zurück – mit Kontrolle,
  Wiederholung und einer Prüfung alle 5 Minuten, ob der Wechselrichter wirklich folgt. Leistungen auch in C
  („2,2 kW (0,17 C)“, bezogen auf die Nennkapazität). Kompakt (`compact: true`) mit Chips und Fenster „Automatiken“;
  oben darin der **Prüfstand** (bis 1.25 „Rückblick“): je Automatik aus dem Logbuch (neuer: „Aktivität“) eine Leiste der letzten 7 Tage, wann sie
  eingegriffen hat bzw. mit „Nur beobachten“ eingegriffen hätte, Warnungen und ein Urteil („greift ein“, „entscheiden“,
  „prüfen“ …) – hilft bei der Entscheidung, was auf „Aktiv“ soll; ein Tipp zeigt die Kurve mit jedem Eingriff. Ab 1.22.0
  auch als eigene Seite: Reiter **Steuerung** in der neuen Ansicht (oder `layout: page`) mit allen Funktionen nach
  Gruppen, ihren Einstellungen, was sie brauchen und wofür sie Platz machen ([Anleitung](docs/anleitung.md#eigene-seite-steuerung)).
  Ab 1.23.0 lassen sich dort auch die **Feineinstellungen** der Automationen ändern (Prüfzeit, Leistungen, Spannungen,
  Zeitfenster …), die vorher nur in der Automation standen. Ab 1.40.0 steht bei einer Funktion „Keine Automation –
  schaltet nichts“, wenn ihre Automation fehlt, aus oder nicht verfügbar ist (für Admins; ab 1.53.0 mit der Integration
  „BYD HVS/HVM Manager“ stattdessen, was 2.0 je Funktion tut, z. B. „In 2.0 aus“; ab 1.58.0 nimmt die Karte dort die
  Helfer, die 2.0 liest), ab 1.44.0 auch, wenn zwei
  Automationen derselben Funktion gleichzeitig an sind (sie schalten doppelt). Ab 1.45.0 steht ganz unten der Knopf
  **Alles zurücksetzen** (für Admins): beendet, was läuft, stellt jede Funktion auf „Aktiv“ auf „Aus“ (außer Lade-Bremse,
  Lade-Grenze und Entlade-Bremse) und den Wechselrichter zurück auf Automatik (ab 1.67.0 auch mit 2.0, das dann selbst zurücksetzt); ab 1.56.0 lässt der Kasten
  **Handbetrieb** darüber die Automation Akku-Steuerung den Wechselrichter 1 oder 4 Stunden lang nicht zurückstellen
  (zum Probieren von Hand; andere Automationen laufen weiter; ab 1.57.0 auch mit 2.0, wenn 2.0 seinen Helfer meldet). Ab 1.72.0 zeigt der Ladestand von selbst
  eine Kommastelle, wenn es Zehntel gibt (`soc_decimals: 0` = ganze Prozent). Ab 1.73.0 sagt die Karte „Würde aus dem Netz laden“, wenn
  die Akku-Steuerung von 2.0 nur beobachtet, und zeigt die Prüfzeit des Vollladens aus der Automation (beides für Admins). Ab 1.26.0 steht oben auf der
  Seite der **Fahrplan**: Ladestand der letzten 12 und Prognose der nächsten 24 Stunden mit Reserve, Sonne, Zeitplan und „Demnächst“;
  Laden & Halten lässt sich darin planen, indem man Ziel und „Halten bis“ mit dem Finger zieht. Daneben die
  Stellschrauben (Steuermodus, Notstromreserve, Netz-Ladeleistung, Ziel am Zähler), jeweils mit der Funktion, die sie hält.

  <img src="docs/bilder/de/33-steuerung-seite.png" width="620" alt="Die Seite „Steuerung“ mit allen Akku-Funktionen">
- **Laden & Halten** (Blueprint `fronius_akku_laden_halten.yaml`, optional): Akku auf das Ziel laden und bis zu einer
  Uhrzeit halten – z. B. wenn der Netzbetreiber eine Abschaltung ankündigt. Gehalten wird über die Notstromreserve
  des Wechselrichters: Am Netz entlädt sich der Akku nicht darunter, bei einem Stromausfall gibt der Wechselrichter
  ihn selbst frei – auch ohne Home Assistant (dafür ist die Reserve da). Danach stellt die Automation die alte
  Reserve wieder her. Gehalten wird bei höchstens 95 % (ab Paket 1.30.0, einstellbar): Mehr hat ein GEN24 als
  Notstromreserve abgelehnt. Liegt das Ziel darüber, wird bis zum Ziel geladen und bei 95 % gehalten. Braucht
  eingerichteten Notstrom und fronius_modbus mit Web-Zugang; vor dem Ernstfall testen
  (Anleitung in der Fronius-Datei).
  Wahlweise (ab Paket 1.33.0, Vorgabe aus) hält Laden & Halten stattdessen über die **Entladesperre** von
  fronius_modbus (`block_discharging`): Das geht auch über 95 %, gehalten wird der Stand, der gerade da ist, Laden
  bleibt frei. Wie sich der Wechselrichter damit bei Stromausfall verhält, ist nicht getestet – für angekündigte
  Abschaltungen weiter die Notstromreserve nehmen. Einschalten in den Feineinstellungen von Laden & Halten. Ab Paket
  1.38.0 setzt die Akku-Steuerung die Sperre am Ende des Ladens gleich selbst, ohne kurzes Entladen dazwischen;
  Einzelheiten in der Fronius-Datei („Wahlweise: Halten über Entladesperre“).

  <img src="docs/bilder/de/08-laden-halten-starten.png" width="420" alt="Laden & Halten starten">
- **Ladesperre** (Blueprint `fronius_akku_ladesperre.yaml`, optional, braucht Laden & Halten): sperrt beim Halten
  zusätzlich das Laden (`block_charging`), damit der Akku für den Einbau eines Moduls bei 25–35 % bleibt. Gestartet
  aus der Akku-Zellen-Karte („Modul nachrüsten …“). Anders als die Reserve eine Modbus-Sperre: fällt Home Assistant
  aus, bleibt das Laden gesperrt. Noch nicht an einer echten Anlage getestet.
- **Vollladen-Wächter** (Blueprint `fronius_akku_vollladen.yaml`, optional): Der Ladestand des BMS ist nach einem
  Vollladen am genauesten. War der Akku länger nicht voll als eingestellt (Standard 14 Tage), erinnert er („Nur
  erinnern“) oder lädt nachts aus dem Netz auf 100 % („Aktiv“) – mit kleiner Leistung, nur noch 500 W
  (einstellbar), sobald die höchste Zelle eine hohe Spannung hat, und Abbruch über 3,70 V (ist „Sanftes Netzladen“
  aktiv, übernimmt es das Senken); Ziel, Leistung und Dauer der Akku-Steuerung stellt er danach zurück. Abschnitt
  „Vollladen“ in der Akku-Steuerungs-Karte.
- **Lade-Bremse** (Blueprint `fronius_akku_lade_bremse.yaml`): erreicht die höchste Zelle beim Laden den
  Startwert (z. B. 3,45 V), senkt HA die PV-Ladeleistung in 20-%-Schritten, nie unter eine Mindestleistung – wie
  die Ladeleistungsbegrenzung des BYD-Loggers. Erst mit „Nur beobachten“ testen.
- **Lade-Grenze** (Blueprint `fronius_akku_lade_grenze.yaml`, optional, ab 1.53.0): der Akku lädt aus PV höchstens mit
  der eingestellten Leistung (z. B. 5 kW), ab einem Ladestand oder immer; was er darüber nicht nimmt, geht ins Netz. HA
  stellt den Wechselrichter dafür nur, solange der Akku nahe an der Grenze lädt, auf „PV-Ladebegrenzung“. Die
  Lade-Bremse hat Vorrang. Erst mit „Nur beobachten“ testen.
- **Kalibrierhilfe** (Teil der Lade-Bremse, Blueprint `fronius_akku_kalibrierhilfe.yaml`, optional): begrenzt nachts
  bei niedrigem Ladestand das Entladen auf wenige hundert Watt, damit das BMS seine **SOC-Feinkalibrierung**
  („SOC calibration fine“) machen kann, und merkt sich den letzten vollständigen Durchgang. Sie begünstigt die
  Kalibrierung, erzwingen lässt sie sich nicht, und ob sie stattfand, zeigt nur das BMS-Log – Einzelheiten und Grenzen
  in der Fronius-Anleitung.
- **Entlade-Bremse** (Blueprint `fronius_akku_entlade_bremse.yaml`, optional): Fällt die tiefste Zelle am Entladeende
  unter eine Schwelle (Standard 3,00 V), hebt HA die Notstromreserve auf den aktuellen Ladestand an – der Akku entlädt
  sich nicht weiter, bis der Ladestand wieder 3 Punkte darüber liegt; bei Stromausfall gibt sie sofort frei. Alle 14 Tage darf der Akku einmal bis
  leer laufen, damit das BMS unten kalibriert. Für eine schwache Zelle bis zum Tausch; an einem Akku mit schwachem Modul
  nachgerechnet: 8-mal gehalten in 10 Monaten (alle im November), je höchstens ~0,3 kWh. Erst mit „Nur beobachten“
  testen.
- **Sanftes Netzladen** (Blueprint `fronius_akku_netzladen_sanft.yaml`, optional): Beim Laden aus dem Netz
  (Akku-Steuerung, auch Vollladen-Wächter und Laden & Halten) senkt HA die Netz-Ladeleistung in zwei Stufen, kurz bevor
  die höchste Zelle am Ende steil ansteigt – Standard ab 3,40 V auf 1,2 kW, ab 3,41 V auf 0,6 kW. Schreibt nur nach
  unten und beendet die Ladung nie selbst. Nachgerechnet: ab 3,45 V wäre es zu spät. Ob es den Zellen hilft, ist nicht
  belegt – das BMS meldet „voll“ erst, wenn eine Zelle ≈ 3,65 V erreicht, bei jeder Leistung; möglich sind weniger
  Spitzen darüber und weniger Lade-Stöße am Ende. Die Ladung dauert länger: aus wenigen Ladungen berechnet etwa
  10–40 Minuten mehr bis zum steilen Anstieg; wie lange die Endphase bis 100 % mit 600 W dauert, ist noch nicht
  gemessen. Erst mit „Nur beobachten“ testen.
- **Reserve nachführen** (Blueprint `akku_reserve_nachfuehren.yaml`, optional, nicht nur für Fronius): für den Winter
  mit wenig PV. Unter dem Startwert (z. B. 40 %) entlädt der Akku nicht mehr; sinkt er durch den Eigenverbrauch des
  BMS, senkt HA die Reserve bzw. den Mindest-Ladestand des Wechselrichters Schritt für Schritt mit – knapp über dem
  Ladestand, bis zur Untergrenze (z. B. 5 %). So lädt der Wechselrichter nicht aus dem Netz nach (beobachtet an einem
  GEN24: gut 2 Punkte unter dem Mindestwert lädt er mit ~400 W bis dorthin). Lädt PV den Akku über den Startwert, geht
  die Reserve zurück. Welche Einstellung das Nachladen bei der eigenen Anlage auslöst, vorher testen; solange die
  Reserve hält, kalibriert das BMS unten nicht. Entlädt der Akku trotz Reserve, warnt die Automation (ab 1.62.0). Abschnitt „Reserve nachführen“ in der Akku-Steuerungs-Karte. Erst mit
  „Nur beobachten“ testen. An einem Fronius GEN24 entwickelt, an anderen Wechselrichtern nie getestet. **Bei Sungrow, SMA
  und GoodWe nicht auf „Aktiv“ stellen:** Ein Sungrow lädt aus dem Netz nach, sobald der Ladestand unter der Reserve liegt,
  und SMA und GoodWe sehen die Reserve nicht zum laufenden Schreiben vor (Flash-Speicher).
- **Zeitplan** (Blueprint `fronius_akku_zeitplan.yaml`, optional, braucht Laden & Halten): startet Laden & Halten zu festen
  Uhrzeiten, z. B. jede Nacht in den günstigen Stunden – laden und halten oder nur halten, je Wochentag. Die Zeiten stellst du
  in der Akku-Steuerungs-Karte ein. In der Simulation und einmal 45 Minuten an einem GEN24 getestet (laden, dann halten). Erst mit
  „Nur beobachten“ testen.

  <img src="docs/bilder/de/29-zeitplan.png" width="420" alt="Zeitplan in der Akku-Steuerungs-Karte">
- **Eigenverbrauch** (nur Karte, ab 0.16.0): statt 0 W am Einspeisezähler dauernd 0 bis 200 W Einspeisung halten – für Anlagen
  mit einem zweiten Speicher, der ebenfalls regelt. An einem GEN24 getestet, aber nicht mit einem zweiten Speicher.
- **Lastspitzen** (Blueprints `fronius_akku_lastspitzen.yaml` und `fronius_akku_netzziel.yaml`, optional): zeigt die höchste
  Viertelstunde Netzbezug je Monat, hält beim Laden aus dem Netz eine Obergrenze ein und kann Spitzen kappen – bei fast leerem
  Akku kommt dann gleichmäßig wenig Strom aus dem Netz, damit der Akku große Verbraucher abfängt. Nur sinnvoll, wenn der
  Netzbetreiber die höchste Viertelstunde verrechnet. Ab 1.79.0 gibt es eine experimentelle Variante ohne Web-Zugang
  (`fronius_akku_spitzen_modbus.yaml`), an keinem Wechselrichter getestet.

  <img src="docs/bilder/de/31-lastspitzen.png" width="420" alt="Lastspitzen in der Akku-Steuerungs-Karte">
- **Einspeisen** (Blueprint `fronius_akku_netzziel.yaml`, optional): speist zu festen Zeiten aus dem Akku ein, bis zu einem
  eingestellten Ladestand. In der Simulation getestet, noch an keiner echten Anlage; der Netzbezug beim Kappen lief 15 Minuten an
  einem GEN24. Erst mit „Nur beobachten“ testen.
- **Winter-Schonung** (Blueprint `fronius_akku_winter_schonung.yaml`, optional, braucht Laden & Halten, ab 1.26.0): für den
  Winter mit einem schwachen Modul. Liegt der Akku fast leer (höchstens 5 %) und die tiefste Zelle 6 Stunden unter 3,00 V,
  startet sie Laden & Halten: kurz auf 10 % laden und 24 Stunden halten. Die Entlade-Bremse schützt nur beim Entladen; liegt
  der Akku danach still, sinkt eine Zelle mit hoher Selbstentladung weiter. Ob das schadet und ob 10 % genügen, ist nicht
  belegt. Steht nach dem Anlegen auf „Aus“; erst „Nur beobachten“, „Aktiv“ nach Rücksprache mit dem Hersteller. Lief noch an
  keiner echten Anlage.
- **Ausgleichs-Halten** (Blueprint `fronius_akku_ausgleich.yaml`, optional, braucht Laden & Halten, ab 1.42.0): für einen
  Turm, in dem ein Modul der Ladung hinterherhinkt. Das BMS gleicht nur aus, wenn die Zellen weit genug auseinander stehen und
  die tiefste nicht zu tief liegt – im Winter fast nie. Die Automation lädt darum einmal aus dem Netz auf 80 %, senkt das Ziel
  auf 70 % (das Haus entlädt hinein) und hält dort bis zum nächsten Mittag. Sie prüft Zellspannung und Spreizung und endet
  gleich, wenn das Fenster nicht passt (ein gesunder Akku endet sofort). Ein Durchgang je „Aktiv“, danach steht sie auf „Nur
  beobachten“. Wie viel das am Rückstand ändert, ist nicht nachgemessen. Steht nach dem Anlegen auf „Aus“; erst „Nur
  beobachten“. Lief noch an keiner echten Anlage. Ab 1.77.0 kann sie das Ziel zwischen 65 und 75 % selbst suchen
  (experimentell, Vorgabe aus).
- **Vollladen aussetzen** (ab 1.26.0): „Nächste Ladung aussetzen“ in der Karte (Helfer `input_datetime.akku_vollladen_aussetzen`);
  auf „Aktiv“ kündigt der Vollladen-Wächter das Laden standardmäßig 3 Stunden vorher an.
- **Vollladen nachts oder tagsüber** (ab 1.38.0): Schalter „Nachts / Tagsüber“ in der Karte. „Tagsüber“ lädt 30 Minuten
  nach dem Ende der Kalibrierhilfe (Standard 10:30), so kommen beide am selben Tag zum Zug. Netzladen am Tag ist an keiner
  Anlage getestet.
- **Eigene Prüfzeit, ab 1 Tag** (ab 1.70.0): jede Prüfzeit direkt in der Zeile „Vollladen“; „spätestens alle … Tage“ ab
  1 Tag (Knopf „Ab 1 Tag erlauben“ für ältere Helfer mit 7–60).
- **Wochenbericht** (Blueprint `akku_wochenbericht.yaml`, optional, nicht nur für Fronius): einmal pro Woche, nur wenn etwas
  passiert ist: Eingriffe und Warnungen der Automatiken, Kalibrierungen des BMS, Nachladen und Netzladen (geschätzt in kWh,
  mit Preis-Sensor auch in Geld).
- **Knöpfe in Meldungen** (Blueprint `akku_knoepfe.yaml`, optional): „Heute nicht“ in der Vorankündigung des Vollladens und
  „Jetzt beenden“ bei Laden & Halten direkt in der Push-Meldung der App – nur für eingetragene Personen, startet nie etwas.

## 8a. BMS-Ereignislog in eine Datenbank (optional)

**Mit der Begleit-Integration ab 0.2.0 liest sie das Ereignislog selbst** (die Adresse des Akkus schlägt sie aus byd_hvs vor, ab 0.9.0 steht sie in ihren eigenen Einstellungen; dieselbe Logik wie das
Skript unten, Option „BMS-Log lesen durch: Integration“) und liefert den Sensor „BMS letzte Kalibrierung“ – dann muss von
diesem Abschnitt nichts eingerichtet werden. Ist der Paketteil noch eingebaut, beim Aktualisieren auch
`/config/scripts/byd_bmslog.py` ersetzen – sein stündlicher Sensor schreibt die Ereignisliste neu. Das Skript bleibt für Anlagen ohne die Integration, zum Einlesen von
Exporten des BYD-Loggers und um einmal den ganzen Verlauf zu lesen.

Das BMS führt ein eigenes Ereignislog: Laden/Entladen Start/Stopp, Zellausgleich, SOC-Kalibrierungen, Uhr stellen,
Fehler. `bmslog/byd_bmslog.py` schreibt es in eine SQLite-Datenbank (Standard `/config/byd_bmslog.db`) – **direkt aus
dem Akku** (wie BYD Be Connect, Port 8080) oder aus einem Export `bmslog.xls` des BYD-Loggers. Doppelte Einträge
werden erkannt; Exporte und direktes Lesen lassen sich mischen. Aus Be Connect geht nur die rohe Datei („Historical
Data“), die übersetzte („Historical Info“) enthält die Datenbytes nicht und wird abgelehnt.

```bash
python3 byd_bmslog.py read --host 192.168.1.50   # direkt aus dem Akku (Turm 1; mehrere Türme: --units 1,2,3)
python3 byd_bmslog.py import bmslog.xls          # Export einlesen (beliebig oft, auch ältere Exporte)
python3 byd_bmslog.py info                       # Zeitraum, Ereignisarten, letzte SOC-Feinkalibrierungen
python3 byd_bmslog.py ha                         # eine Zeile JSON für den Sensor
python3 byd_bmslog.py export                     # Ereignisliste für den Knopf „BMS-Log“ der Akku-Zellen-Karte
```

Nötig ist nur Python 3.9 oder neuer, unter Windows evtl. zusätzlich `pip install tzdata`.

- **Wie oft:** Mit der Begleit-Integration im eingestellten Abstand (Auswahl „BMS-Log lesen“: aus, 2, 3, 6, 12, 24 h;
  Standard **3 h**) – im BMS-Log-Fenster stehen der nächste Lesevorgang und für Admins „Jetzt lesen“. Kürzer als 2 h
  bringt meist nichts: Der Akku beginnt erst nach ~1,5 h Ruhe wieder bei den neuesten Einträgen. Ohne die Integration
  liest die Automation des Pakets täglich um 20:00.
- **In Home Assistant:** `bmslog/bmslog_paket.yaml` liest je Turm und Lauf höchstens 500 Einträge und liefert
  `sensor.akku_letzte_kalibrierung_bms` – Zeitpunkt der letzten SOC-Feinkalibrierung laut BMS, als Attribute SOC
  vorher/nachher, tiefste Zelle, Kalibrierungen der letzten 30 Tage, letzter Fehler, Versatz der Akku-Uhr,
  Ergebnis des letzten Laufs. Einbau steht in der Datei.
- **Ansehen:** Knopf „BMS-Log“ in der Akku-Zellen-Karte (braucht die **Begleit-Integration**, Schritt 2). Dafür schreibt
  das Skript (Option `--json-out`, im Paket schon gesetzt) stündlich und nach jedem Lesen
  `/config/byd_hvs_logger/bmslog/ereignisse.json`: alle Ereignisse der letzten 90 Tage, dazu Fein- und Grobkalibrierungen, Fehler,
  Ein/Aus und Firmware aus dem ganzen Log (~0,5 MB). Die Integration gibt sie nur mit Anmeldung an die Karte. Von Hand:
  `byd_bmslog.py export --days 90`. Eine ältere Liste unter `/config/www/byd-bmslog/` kann weg.
- **Nur so sieht man, ob das BMS kalibriert hat** (Ereignis „SOC calibration fine“) – der gemeldete SOC ändert sich
  dabei nicht. Passend dazu: Kalibrierhilfe (Schritt 8).
- **BMS schonen:** Das Akku-Steuergerät blättert bei jeder Anfrage 20 Einträge weiter in die Vergangenheit; nach einer
  längeren Pause (beobachtet: ~1,5 h ohne Anfrage) oder ~2 Minuten nach dem Ende des Logs beginnt es wieder bei den
  neuesten. Das Log reicht bis zur Inbetriebnahme zurück (gemessen: ~3000 Seiten nach gut vier Jahren). Ein täglicher
  Lauf liest darum nur, bis Bekanntes kommt (meist 1–3 Seiten, höchstens 25). Was dabei beim ersten Mal übrig bleibt, liest kein
  späterer Lauf nach. Den ganzen Verlauf
  einmalig: `byd_bmslog.py read --host … --pages 5000` (mit Häppchen viele Stunden).
- **byd_hvs wird nicht gestört:** Solange das Skript verbunden ist, kommt byd_hvs nicht an den Akku. Es liest deshalb in
  Häppchen (10 Seiten, dann 90 s Pause).
- **Uhr:** Die Zeiten im Log kommen von der Uhr des Akkus (UTC). Stellt sie niemand nach, driftet sie (bei der
  Entwicklung gemessen: 26 Minuten vor, ~14 s pro Tag). Beim direkten Lesen wird der Versatz gemessen und bei
  Einträgen der letzten 7 Tage herausgerechnet; gespeichert werden Original- und korrigierte Zeit. Wird die Uhr des Akkus gestellt
  (um mindestens eine Minute), stimmen ab 1.80.0 auch die Einträge von davor, die erst danach gelesen werden.
- Entschlüsselt werden nur geprüfte Felder: bei Laden/Entladen, Timing, Kalibrierungen, Vorladung und Fehlern SOC,
  SoH bzw. Ziel-SOC, Spannungen, Strom, höchste/tiefste Zelle und Temperaturen. Die Rohbytes bleiben immer erhalten.
  Die seltene Grobkalibrierung („SOC calibration rough“) erst ab 1.29.0 (Integration 0.7.1), geprüft an zwei HVM-Logs
  mit Be Connect; schon gespeicherte Einträge werden beim nächsten Start nachträglich entschlüsselt.
- **„Events additional info“** (Code 21, ab 1.31.0 / Integration 0.9.0): der Zusatzeintrag zu jedem „Events record“ –
  SOC, SoH, Akku- und Ausgangsspannung, Nummer der höchsten und tiefsten Zelle, des wärmsten und kältesten Fühlers
  (die Karte nennt das Modul dazu) und die anstehenden Warnungen des BMS. Geprüft mit Be Connect an 633 Einträgen
  zweier HVM-Türme; belegt sind die Warnungen Battery Over/Under Voltage und Cells Over/UnderVoltage, die übrigen
  stehen mit „?“. Schon gespeicherte Einträge werden beim nächsten Start nachträglich entschlüsselt.
- Ablauf des Lesens nach [sarnau/BYD-Battery-Box-Infos](https://github.com/sarnau/BYD-Battery-Box-Infos) und
  [redpomodoro/byd_battery_box](https://github.com/redpomodoro/byd_battery_box).

## 9. PV-Karten und neue Ansicht

Statistik, MPPT-Heatmap und Sonnen-Vorschau brauchen keinen BYD-Akku, nur das Energie-Dashboard von HA.
Konfiguration in [`docs/pv-karten.md`](docs/pv-karten.md). Ersparnis und Kosten rechnen mit den Preisen der
Energie-Einstellungen; bei mehreren Netz-Zählern (z. B. Hoch-/Niedertarif, EDF Tempo) oder einem Bezugspreis-Sensor
ohne `tarife` (z. B. Tibber, Nordpool) mit dem Bezugspreis jeder Stunde, genauso wie die Akku-Bilanz. Ersparnis = was
der Strom des Hauses ohne Anlage gekostet hätte − was der Netzbezug kostet; Strom, der aus dem Netz in den Akku geht,
zählt also nicht als Ersparnis (ab 1.27.1 auch in der Tagesansicht der neuen Ansicht, ab 1.29.0 auch in Summe und
Tagessumme der Heatmap).

**Neue Ansicht:** `type: custom:reiter-neo-card` zeigt Statistik, Heatmap, Sonnen-Vorschau und Akku in einer Karte mit
Reitern. Rechts oben schaltet jeder für sein Gerät zwischen **Neu** und **Klassisch** (den bisherigen Karten) um.
Bestehende Dashboards ändern sich dadurch nicht. Ab 1.74.0 gibt es dort auch **[Neo 3](docs/anleitung.md#neo-3)**, eine dritte Ansicht
für Akku und Steuerung; Vorgabe bleibt „Neu“. **Ohne YAML (ab 1.31.0):** dieselbe Ansicht als Dashboard **„BYD Akku“** – Einstellungen →
Dashboards → Dashboard hinzufügen → unter „Community-Dashboards“; es richtet sich bei jedem Öffnen selbst ein
([Anleitung](docs/anleitung.md#alles-in-einer-ansicht-neu--klassisch)). Einstellungen:
[`docs/pv-karten.md`](docs/pv-karten.md#alles-in-einer-ansicht-neu--klassisch). Mit der Akku-Steuerung bringt ein
weiterer Reiter **Steuerung** alle ihre Funktionen auf eine Seite ([Anleitung](docs/anleitung.md#eigene-seite-steuerung)).
Die eine Zeile zeigt nur, was ohne weitere Einrichtung da ist: Knopf „BMS-Log“ und der volle „Verlauf“ kommen erst mit der
Begleit-Integration (Schritt 2; ohne sie zeigt „Verlauf“ nur „Zyklen“), Akku-Steuerung und Reiter „Steuerung“ erst mit dem Fronius-Teil (Schritt 8) und eigenen
Einstellungen der Karte. Updates ändern daran nichts. Ab 1.29.0 trägt „Reiter Neo“ über „Karte hinzufügen“ die
Steuerung und ihren Reiter selbst ein, wenn die Helfer schon da sind; ab 1.30.0 auch den Trend, wenn es den
Kennzahl-Sensor gibt. Gibt es die Helfer, die Akku-Karte hat aber kein `control:`, steht das ab 1.30.0 in der Akku-Info
(Admins); `control: false` heißt „hier bewusst ohne Steuerung“. Ab 1.36.0 kommt der Reiter „Steuerung“ auch ohne die
Helfer mit, sobald es den Speicher-Steuermodus des Wechselrichters gibt; er nennt die fehlenden Helfer, Admins legen sie
dort an. Ab 1.39.0 bleibt das Fenster dabei offen, bis man es schließt, und die Helfer kommen in die Kategorie „BYD
Akku“. Übersicht: „Was erscheint wann“ in
[`docs/pv-karten.md`](docs/pv-karten.md#alles-in-einer-ansicht-neu--klassisch).

Ab 1.43.0 geht das Einstellen auch ohne YAML: **Karte bearbeiten** zeigt bei der Akku-Zellen-Karte, der Akku-Steuerung
und „Alles in einer Ansicht“ ein Formular, ebenso **Dashboard bearbeiten** beim Dashboard „BYD Akku“ (Home Assistant ab
2024.11). Dort kreuzt man etwa den Reiter „Steuerung“ an oder wählt den Trend-Sensor; geschrieben wird nur, was man
ändert.

## Sprachen

Alle Karten sprechen **Deutsch, Englisch, Italienisch, Französisch, Spanisch, Portugiesisch,
Tschechisch, Polnisch, Slowenisch, Kroatisch, Slowakisch und Niederländisch**. Sie nehmen die Sprache von Home
Assistant (Profil → Sprache); in Belgien gilt so Niederländisch bzw. Französisch. Festlegen je Karte mit
`language: en` (oder `de`, `it`, `fr`, `es`, `pt`, `cs`, `pl`, `sl`, `hr`, `sk`, `nl`). Alle anderen
Sprachen → Englisch (bis Paket 1.78.1 Deutsch).

- Zahlen, Datum und Uhrzeit folgen den Einstellungen von Home Assistant.
- Werte von Helfern, auf die Automationen prüfen („Automatik“, „Nur beobachten“ …), bleiben in HA deutsch;
  übersetzt wird nur ihre Anzeige: in der Karte, ab Paket 1.75.0 auch in den Meldungen der englischen Blueprints.
  Logbuch-Einträge und Meldungen schreibt die Automation: deutsch, mit den Blueprints `…_en.yaml` englisch.
- Die Übersetzungen sind maschinell erstellt und noch nicht von Muttersprachlern geprüft – Verbesserungen gern als
  Issue oder Pull Request (Texte in `i18n/<karte>.i18n.json`).
- Auf Englisch gibt es auch die Blueprints (`…_en.yaml`, gleiche Logik), die [Fronius-Anleitung](fronius-gen24/README.en.md),
  das [README](README.md) und die [Schritt-für-Schritt-Anleitung](docs/guide.md). Importer, Archiv- und BMS-Log-Skript und
  PV-Karten-Doku sind (noch) nur deutsch.

## Grenzen / getestet

- Getestet an einer HVS 12,8 kWh (1 Turm, 5 Module) mit byd_hvs 0.5.x und Home Assistant 2026.11.
- HVM und 2–3 Türme: mit nachgebauten Zuständen der Integration getestet (Testseite). Ein Nutzer meldet, dass eine HVM 27,6 kWh
  mit 2 Türmen richtig angezeigt wird; 3 Türme liefen noch an keiner echten Anlage. Rückmeldungen willkommen.
- Daten-Import: mit echten Daten einer Anlage nachgerechnet (10 Monate BYD-Logger, 3 Jahre Solar.web); Schreiben, zweiter
  Lauf und Rückweg in einem Test-Home-Assistant mit künstlichen Daten. Mehrere Türme, mehrere Wechselrichter und englische
  Solar.web-Exporte nur mit künstlichen Daten – Rückmeldungen willkommen.
- Log-Importer und Tagesarchiv mit mehreren Türmen: mit künstlich erzeugten Logs bzw. einer künstlichen
  HA-Datenbank getestet, nicht mit echten.
- Fronius-Teil: an einem Symo GEN24 10.0 Plus mit fronius_modbus entwickelt; Entladen ins Netz nimmt der
  Wechselrichter dort nicht an (Einstellung im Wechselrichter/Installateur). Die Blueprints Akku-Steuerung,
  Laden & Halten, Kalibrierhilfe, Zeitplan, Lastspitzen und Einspeisen lassen sich ohne Wechselrichter durchspielen:
  `dev/akku-steuerung/test_blueprint.py`, `test_laden_halten.py`, `test_kalibrierhilfe.py`, `test_zeitplan.py` und
  `test_lastspitzen.py` (Python 3 mit
  jinja2 und pyyaml), auch mit Modbus-Ausfällen. `test_vollladen.py` prüft, ab wann der Vollladen-Wächter zählt
  („zuletzt voll“), Aussetzen und Vorankündigung; `test_winter_schonung.py`, `test_wochenbericht.py` und
  `test_knoepfe.py` spielen die Blueprints von 1.26.0 durch, `test_ausgleich.py` das Ausgleichs-Halten (1.42.0).
  Die Lade-Grenze (1.53.0) lief in einem Test-Home-Assistant (2026.12 und 2024.11) mit nachgebautem Wechselrichter
  (Steuermodus, PV-Ladebegrenzung, verlorene Schreibbefehle), an einer echten Anlage noch nicht.
- Englische Blueprints: automatisch mit den deutschen verglichen, Akku-Steuerung, Laden & Halten, Zeitplan, Lastspitzen,
  Vollladen-Wächter, Winter-Schonung, Ausgleichs-Halten, Wochenbericht und Knöpfe dazu in der Simulation; im laufenden Home Assistant noch nicht getestet.
- Neue Ansicht: an einer Anlage (HVS, 1 Turm) im Einsatz; HVM mit 3 Türmen, andere Sprachen und 12-Stunden-Uhr mit der
  Simulation getestet.
- LVS: sollte funktionieren, ungetestet.
- `sensor.byd_power` ist bei byd_hvs beim Entladen positiv und beim Laden negativ (an einer HVS geprüft);
  für andere Leistungssensoren `power_positive: charge` setzen. Karten und Blueprints rechnen kW und MW ab 1.74.0 selbst um,
  Tagesarchiv und Tageslogs ab Begleit-Integration 1.6.0 oder Archiv-Skript 1.8.1. Temperaturen in °F oder K rechnen sie
  ab Begleit-Integration 1.6.2 oder Archiv-Skript 1.9.0 in °C um.
- Akku-Bilanz: Rechnungen mit dem Statistik-Abzug einer Anlage (GEN24 + HVS 12,8 kWh) geprüft, die Karte selbst
  bisher nur mit der Simulation der Testseite. Andere Wechselrichter (AC-gekoppelte Akkus, andere Zähler): Rückmeldungen
  willkommen.

## Lizenz

MIT – © 2026 jdeixi, siehe [LICENSE](LICENSE). Ohne Gewähr: Steuerung und Lade-Bremse greifen in den
Wechselrichter ein – auf eigene Verantwortung.
